# -*- coding: utf-8 -*-
"""共享前缀实验：验证 ollama prefix cache 对产线的真实收益。

背景：2026-11-26 压测发现「完全相同的 prompt 并发」比「各不相同」快约 5 倍
（conc=8：3.7s vs 7.7s）——ollama 的 prefix cache 命中了整个 prefill。
产线 prompt 结构里，**禁令清单/城市背景是所有人共用的长文本**（约 2-4k 字符），
若把它放在 prompt **最前面**，所有人的请求共享前缀 → cache 命中 → prefill 大降。

本实验对比三种形态（同样 4 并发、同样长 prompt 体量）：
  A 各不相同（现状：人设在前，禁令在后）
  B 共享前缀在前 + 各自后缀（拟改结构）
输出每条耗时与总吞吐，给出是否值得改结构的结论。
"""
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
URL = "http://127.0.0.1:11434/api/generate"
MODEL = os.environ.get("BIGLIFE_MODEL", "qwen3.5:9b")

SHARED = ("【硬约束·锚定律从严】年轮中提及的具体事必须逐字来自事件清单；只可截取清单原文"
          "短语，不得改写事实，不得添加清单之外的任何具体事（时间/人名/事件名）；泛泛的日常"
          "动作（开档、收摊、出摊）不算具体事；提及天气只许描述此刻实况亲历；只有喂入天气串"
          "明确含雨才许提及雨；严禁提及月色/星光等天体；严禁对红绿灯状态做断言；严禁出现"
          "开盘/收盘等场次词；严禁写内部编号；称呼别人一律用名字或外号；带上你自己语言风格"
          "里的说法；禁结尾感悟句；禁无对象的动作清单；禁比喻收尾；默认不写天气。" * 12)
UNIQUE = ("你的卡面人设：居民 %05d，%s，职业%s，性格%s。今日实况：街区事件若干，"
          "天气晴，此刻午后。请写一条 60-90 字的年轮，写手上正在做的一件具体小事，"
          "带一个具体人名和一个数字。")


def gen(prompt, tag):
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "think": False,
                       "options": {"num_predict": 90, "temperature": 0.9}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            j = json.loads(r.read().decode("utf-8"))
        return time.time() - t0, j.get("eval_count", 0)
    except Exception:  # noqa: BLE001
        return time.time() - t0, 0


def run(name, build, conc=4):
    prompts = [build(i) for i in range(conc)]
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=conc) as ex:
        res = list(ex.map(lambda p: gen(p, name), prompts))
    el = time.time() - t0
    tok = sum(r[1] for r in res)
    print("%-28s %d 条 %.1fs  每条 %.2fs  %d tok  %.0f tok/s  → %.0f 条/小时"
          % (name, conc, el, el / conc, tok, tok / max(0.1, el), 3600.0 * conc / el))
    return el / conc


def main():
    def uniq_only(i):
        return UNIQUE % (i * 7919, "女·29 岁", "防火墙巡林员", "较真") + SHARED

    def shared_first(i):
        return SHARED + UNIQUE % (i * 7919, "女·29 岁", "防火墙巡林员", "较真")

    # 预热让模型驻留
    gen(UNIQUE % (1, "女·29 岁", "摊主", "扛事"), "warm")
    a = run("A 各自不同（人设在前）", uniq_only)
    time.sleep(1)
    b = run("B 共享前缀在前", shared_first)
    time.sleep(1)
    a2 = run("A 复测", uniq_only)
    print("")
    print("结论：B/A = %.2fx（>1.2x 说明共享前缀值得改 prompt 结构）" % (a2 / max(0.01, b)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
