# -*- coding: utf-8 -*-
"""批次体检：给一批年轮算「起手同质 / 天气依赖 / 意象撞车 / 对白 / 长度」。

为什么单独一支：改提示词前后要能用**同一把尺子**对比，否则又是一次凭感觉调参。
判据全部是确定性字符串统计（零 LLM、零随机），同输入双跑逐字一致。

用法：
  python -X utf8 Tools/review_batch_stats.py qa/review-batch-20261126b.json
  python -X utf8 Tools/review_batch_stats.py A.json B.json      # 两批并排
"""
import io
import json
import re
import sys

# 模板起手词：模型抄骨架时最常逐字留下的那几个（实测 2026-11-26 批次 78% 中招）
OPEN_TEMPLATE = ("案头", "手头", "才搁", "刚把", "正把", "摊上", "刚才", "手上",
                 "手里", "方才", "这半", "活计", "东西", "我把", "我把手")
# 母题意象：街区素材库里最容易塌成一个的几样
MOTIFS = ("烂叶", "秤盘", "卖菜", "塑料布", "老许", "铜扣", "胶带", "胶条", "秤杆",
          "门帘", "窗纸", "巷口", "大婶", "阿婆")
WEATHER = ("风", "雨", "雪", "雾", "日头", "太阳")
DIALOG_PAIR = re.compile(r"[「“][^」”]{2,}[」”][^「“」”]*[「“][^」”]{2,}[」”]")
DIALOG_ANY = re.compile(r"[「“][^」”]{2,}[」”]")


def norm(s):
    return re.sub(r"\s+", "", s or "")


def load(paths):
    rows = []
    for p in paths:
        j = json.load(io.open(p, encoding="utf-8"))
        for r in j:
            if r.get("ring"):
                r["_src"] = p
                rows.append(r)
    return rows


def stats(rows):
    n = len(rows)
    if not n:
        return None
    heads = {}
    for r in rows:
        k = norm(r["ring"])[:6]
        heads[k] = heads.get(k, 0) + 1
    templ = sum(1 for r in rows if norm(r["ring"])[:2] in OPEN_TEMPLATE)
    wind = sum(1 for r in rows if any(w in r["ring"] for w in WEATHER))
    pair = sum(1 for r in rows if DIALOG_PAIR.search(r["ring"]))
    anyq = sum(1 for r in rows if DIALOG_ANY.search(r["ring"]))
    lens = [len(r["ring"]) for r in rows]
    motifs = {}
    for m in MOTIFS:
        c = sum(1 for r in rows if m in r["ring"])
        if c >= 3:
            motifs[m] = c
    return {
        "n": n,
        "heads": sorted(heads.items(), key=lambda kv: -kv[1])[:5],
        "head_unique": len(heads) / float(n),
        "template_open": templ,
        "weather": wind,
        "dialog_pair": pair,
        "dialog_any": anyq,
        "len_avg": sum(lens) / float(n),
        "motif_hot": motifs,
    }


def show(tag, s):
    n = s["n"]
    pct = lambda k: 100.0 * s[k] / n
    print("== %s（%d 条）==" % (tag, n))
    print("  起手唯一率 %.0f%%   模板起手 %d 条 (%.0f%%)"
          % (s["head_unique"] * 100, s["template_open"], pct("template_open")))
    print("  含天气 %d (%.0f%%)   双段对白 %d (%.0f%%)   任一对白 %d (%.0f%%)"
          % (s["weather"], pct("weather"), s["dialog_pair"], pct("dialog_pair"),
             s["dialog_any"], pct("dialog_any")))
    print("  平均字数 %.0f" % s["len_avg"])
    print("  高频起手:", ", ".join("%s×%d" % (k, v) for k, v in s["heads"]))
    if s["motif_hot"]:
        print("  撞车意象:", ", ".join("%s×%d" % (k, v) for k, v in s["motif_hot"].items()))
    else:
        print("  撞车意象: 无（>=3 次）")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    paths = sys.argv[1:]
    rows = load(paths)
    if len(paths) == 1:
        show(paths[0], stats(rows))
        return 0
    # 多批：按文件分组并排
    for p in paths:
        sub = [r for r in rows if r["_src"] == p]
        show(p, stats(sub))
        print("")
    return 0


if __name__ == "__main__":
    sys.exit(main())
