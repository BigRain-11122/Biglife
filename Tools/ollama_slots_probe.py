# -*- coding: utf-8 -*-
"""ollama 真实并行槽探测（解码侧，不看 prefill）。

为什么要单独一支：serve 是别的用户起的，命令行/日志都读不到 --parallel；
而 prompt 压测混着 prefill（1246 tok 要 0.27s）和产线抢卡，数字在 22-67 tok/s
之间乱跳，判不出槽数。

测法：短 prompt（prefill < 50ms 可忽略）+ 固定 num_predict=48 + 每条唯一前缀
（防 prefix cache）+ 每档重复 3 次取**最小**墙钟（最小值的噪声最低）。
判据：聚合吞吐 tok/s 在哪个并发数停止增长，天花板就是有效槽数 P：
  tok/s(4) ≈ tok/s(2)  -> P=2
  tok/s(4) ≈ 2×tok/s(2) -> P=4

用法：python -X utf8 Tools/ollama_slots_probe.py [--reps 3] [--np 48]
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
BASE = "写一句话，描述修伞摊上正在发生的一件小事，别超过 20 字。"


def one(i, npred, tag):
    uniq = "第%d号居民，编号%05d：" % (i, i * 7919 + 13)
    body = json.dumps({"model": MODEL, "prompt": uniq + BASE, "stream": False, "think": False,
                       "options": {"num_predict": npred, "temperature": 0.9}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        j = json.loads(r.read().decode("utf-8"))
    return time.time() - t0, (j.get("eval_count") or 0)


def trial(conc, npred):
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=conc) as ex:
        res = list(ex.map(lambda i: one(i, npred, "c%d" % conc), range(conc)))
    el = time.time() - t0
    tok = sum(r[1] for r in res)
    return el, tok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--np", type=int, default=48)
    a = ap.parse_args()

    one(0, 8, "warm")          # 让模型驻留，别把 load 算进去
    time.sleep(0.5)

    rows = []
    for conc in (1, 2, 3, 4, 6, 8):
        best = None
        for _ in range(a.reps):
            el, tok = trial(conc, a.np)
            if best is None or el < best[0]:
                best = (el, tok)
        el, tok = best
        rows.append((conc, el, tok, tok / max(0.05, el)))
        print("conc=%d  最快 %.2fs  产出 %d tok  → %.0f tok/s（每并发 %.1f tok/s）"
              % (conc, el, tok, tok / max(0.05, el), tok / max(0.05, el) / conc))

    base = rows[0][3]
    print("\n相对 conc=1 的聚合吞吐倍数：")
    for conc, _, _, tps in rows:
        print("  conc=%d  %.2fx" % (conc, tps / base))

    # 天花板判定：从哪一档开始，再加并发吞吐不再涨 15% 以上
    plateau = None
    for k in range(1, len(rows)):
        prev, cur = rows[k - 1][3], rows[k][3]
        if cur / max(0.1, prev) < 1.15:
            plateau = rows[k - 1][0]
            break
    if plateau is None:
        plateau = rows[-1][0]
    print("\n有效并行槽估计：≈ %d（吞吐在此封顶）" % plateau)
    return 0


if __name__ == "__main__":
    sys.exit(main())
