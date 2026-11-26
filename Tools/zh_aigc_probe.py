# -*- coding: utf-8 -*-
"""外部中文 AIGC 检测（直接用现成轮子，不自己造）。

来源：HuggingFace `mokawa3018/cmj-chinese-aigc-text-detector`
（BERT 中文 text-classification，apache-2.0，约 900 downloads；选中理由见
docs/RESEARCH-20261126-tools.md）。本机已有 torch 2.11 + transformers 5.17。

用途：给批次做**第三方 AI 味读数**，与自建判据（起手熵/天气率/动作密度）互相印证。
两条纪律：
  1. 它只是信号，不是判据——分数低不等于写得好，分数高也不等于必须重写；
  2. 首次运行要下模型（数百 MB），失败就如实报错，不许拿"没跑"当"通过"。

用法：
  python -X utf8 Tools/zh_aigc_probe.py qa/review-batch-20261126b.json qa/review-batch-20261126A.json
"""
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MODEL = os.environ.get("ZH_AIGC_MODEL", "mokawa3018/cmj-chinese-aigc-text-detector")


def ai_prob(res):
    """把 pipeline 输出统一成"AI 类概率"。不同模型标签名不一样，按名找、找不到按序猜。"""
    if isinstance(res, list):
        res = res[0] if res else {}
    lab = str(res.get("label", "")).lower()
    sc = float(res.get("score") or 0.0)
    if any(k in lab for k in ("ai", "机器", "fake", "generated", "label_1", "1")):
        return sc
    if any(k in lab for k in ("human", "人", "real", "label_0", "0")):
        return 1.0 - sc
    return sc


def main():
    paths = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not paths:
        print(__doc__)
        return 2
    from transformers import pipeline
    print("loading %s ..." % MODEL, flush=True)
    clf = pipeline("text-classification", model=MODEL, truncation=True, max_length=256)
    print("model ready\n", flush=True)

    rows = []
    for p in paths:
        js = json.load(io.open(p, encoding="utf-8"))
        texts = [r["ring"] for r in js if r.get("ring")]
        if not texts:
            continue
        raw = clf(texts)
        probs = [ai_prob(r) for r in raw]
        rows.append((os.path.basename(p), len(texts), probs, raw[0]))
        print("%-34s n=%2d  AI概率 均值 %.3f  中位 %.3f  最高 %.3f"
              % (os.path.basename(p), len(texts),
                 sum(probs) / len(probs), sorted(probs)[len(probs) // 2], max(probs)))
    if rows:
        print("\n首条原始输出样例（确认标签方向，别把 human 当 ai）:")
        print("  ", rows[0][3])
        print("\n判读纪律：这是第三方信号，只用来和自建指标互相印证；"
              "单条分数不构成重写指令。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
