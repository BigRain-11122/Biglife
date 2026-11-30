# -*- coding: utf-8 -*-
"""prompt 成本拆分探针：prefill 与 decode 各占多少。

为什么需要：2026-11-26 的 A/B 实验（人设在前 vs 共享前缀在前）只差 9%，
且第三次复测快了 2 倍，说明结果被预热/cache 顺序污染。原理上还有一层问题：
泵是**一次性并发发出整批**，同批请求同时开始 prefill，没有任何一条先去建立
prefix cache，所以「共享前缀」对同批请求本来就无从命中。

真正该先回答的问题是：一条真实产线的 prompt 里，prefill 到底占多少时间？
- prefill 占比大 -> 优化 prompt 结构/长度有意义
- decode 占比大   -> prompt 结构白改，只能提槽数或降 num_predict

ollama /api/generate 的非流式响应自带这四个字段，直接读即可，不用推算：
  prompt_eval_count / prompt_eval_duration / eval_count / eval_duration
（duration 单位纳秒）

用法：
  python -X utf8 Tools/prompt_cost_probe.py            # 短/中/长三档各一次
  python -X utf8 Tools/prompt_cost_probe.py --conc 4   # 并发 4 条，看 prefill 是否被摊薄
"""
import argparse
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
URL = "http://127.0.0.1:11434/api/generate"
MODEL = os.environ.get("BIGLIFE_MODEL", "qwen3.5:9b")

# 真实产线 prompt 的三段典型体量：人设+实况（独有）、禁令清单（共用）、
# 母题/关系/口癖（半共用）。这里用字符量级模拟，不求逐字一致。
HEAD = ("你的卡面人设：居民 C-%05d，女·29 岁，防火墙巡林员，性格较真。"
        "今日实况：街区事件若干，天气晴，此刻午后。")
UNIQUE_TAIL = "请写一条 60-90 字的年轮，写手上正在做的一件具体小事，带一个具体人名和一个数字。"
SHARED = ("【硬约束·锚定律从严】年轮中提及的具体事必须逐字来自事件清单；只可截取清单原文"
          "短语，不得改写事实，不得添加清单之外的任何具体事（时间/人名/事件名）；泛泛的日常"
          "动作（开档、收摊、出摊）不算具体事；提及天气只许描述此刻实况亲历；只有喂入天气串"
          "明确含雨才许提及雨；严禁提及月色/星光等天体；严禁对红绿灯状态做断言；严禁出现"
          "开盘/收盘等场次词；严禁写内部编号；称呼别人一律用名字或外号；带上你自己语言风格"
          "里的说法；禁结尾感悟句；禁无对象的动作清单；禁比喻收尾；默认不写天气。")
MOTIF = ("【街区日常母题·素材库不是今日新闻】这条街长期就有的生活底子：早市收摊时塑料布"
         "被风掀起、三轮车链条响、楼道里晒的被子、巷口修鞋摊的锥子、公共水龙头滴水。")


def one(prompt, tag, num_predict=90):
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "think": False,
                       "options": {"num_predict": num_predict, "temperature": 0.9}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        j = json.loads(r.read().decode("utf-8"))
    wall = time.time() - t0
    # 纳秒 -> 秒；字段缺失时给 0，绝不拿 0 当「很快」下结论（见 summarize 的守卫）
    pf_n = j.get("prompt_eval_count") or 0
    pf_s = (j.get("prompt_eval_duration") or 0) / 1e9
    de_n = j.get("eval_count") or 0
    de_s = (j.get("eval_duration") or 0) / 1e9
    return {"tag": tag, "wall": wall, "chars": len(prompt),
            "pf_n": pf_n, "pf_s": pf_s, "de_n": de_n, "de_s": de_s,
            "load_s": (j.get("load_duration") or 0) / 1e9}


def row(r):
    tot = r["pf_s"] + r["de_s"]
    share = (100.0 * r["pf_s"] / tot) if tot > 0 else float("nan")
    return ("%-10s %5d 字  prefill %5d tok %6.2fs (%5.1f%%)  decode %4d tok %6.2fs"
            "  wall %5.2fs  load %4.2fs"
            % (r["tag"], r["chars"], r["pf_n"], r["pf_s"], share,
               r["de_n"], r["de_s"], r["wall"], r["load_s"]))


def summarize(rows):
    pf = sum(r["pf_s"] for r in rows)
    de = sum(r["de_s"] for r in rows)
    tot = pf + de
    if tot <= 0:
        print("\n!! prefill/decode 计时字段全为 0 —— 该 ollama 版本不返回拆分计时，"
              "本探针无法下结论（不要用 wall 时间硬推算）。")
        return
    print("\n合计：prefill %.2fs / decode %.2fs → prefill 占 %.1f%%" % (pf, de, 100.0 * pf / tot))
    if 100.0 * pf / tot >= 35:
        print("结论：prefill 占比显著，值得优化 prompt 结构或长度。")
    else:
        print("结论：decode 主导，改 prompt 结构（共享前缀）收益有限；"
              "提速只能靠加并行槽或降 num_predict。")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conc", type=int, default=1)
    args = ap.parse_args()

    # 预热：让模型驻留，避免把 load_duration 算进成本
    one("预热：说一个字。", "warm", num_predict=8)

    cases = []
    for i in range(max(1, args.conc)):
        # 每条都带唯一前缀，强制冷 prefill（否则同 prompt 命中 cache 会把 prefill 测成 0）
        uq = "居民编号 C-%05d，性格与处境各不相同：" % (i * 7919 + 1)
        short = uq + HEAD % (i * 7919 + 1) + UNIQUE_TAIL
        mid = uq + HEAD % (i * 7919 + 1) + MOTIF * 2 + SHARED * 2 + UNIQUE_TAIL
        long_ = uq + HEAD % (i * 7919 + 1) + MOTIF * 4 + SHARED * 6 + UNIQUE_TAIL
        cases.append((short, "short-%d" % i))
        cases.append((mid, "mid-%d" % i))
        cases.append((long_, "long-%d" % i))

    if args.conc <= 1:
        rows = [one(p, t) for p, t in cases]
    else:
        with ThreadPoolExecutor(max_workers=args.conc) as ex:
            rows = list(ex.map(lambda pt: one(*pt), cases))

    for r in rows:
        print(row(r))
    summarize(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
