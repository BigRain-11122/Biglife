# -*- coding: utf-8 -*-
"""批次群审的量化页：同一把尺子量多批，全部复用产线既有判据（判据同源律）。

复用面（禁止自带一份正则，两处口径必然漂移）：
  - alive_score.FRICTION / DIALOG / THING  → 摩擦、对白、物件三面
  - review_batch_stats 的起手/天气/撞车统计 → 同质面
新增面：
  - 起手熵（2 字前缀的香农熵，bits）：熵低=起手集中，比"唯一率"更能看出塌陷
  - 动作密度（每 10 字的动词候选数，用 alive_score 的 THING 与常见动作字代理）

用法：
  python -X utf8 Tools/review_panel.py qa/a.json qa/b.json
  python -X utf8 Tools/review_panel.py qa/a.json --md qa/panel.md
"""
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import alive_score as A  # noqa: E402
import review_batch_stats as S  # noqa: E402

ACTION = re.compile(r"[抓捏拧撬撬拆卸装搬递推拉拽拎抬放搁挪塞拔插剪钉敲钻磨擦揩抹擦洗晾晒收拢"
                    r"掀捂捻缝补垫压按摇扫刷挑拣数核记念走跑蹲站坐靠倚拗折掐兜掏按]")
# 句长突跳（burstiness）：抄自 harshaneel/humanize（650★ MIT）Lever 2 的阈值，
# 按中文一个字≈英文一个词折算：
#   ① 每 150 字至少有一句 ≤6 词 → 中文：68 字的年轮里至少一句 ≤6 字；
#   ② 不许连续三句长度相差 ≤5 词 → 中文：不许连续三句长度相差 ≤5 字。
SENT = re.compile(r"[^。！？…]+[。！？…]*")


def burstiness(text):
    """返回 (句数, 最长句, 最短句, 是否含短句, 三连同长命中数)。"""
    sents = [s.strip() for s in SENT.findall(text or "") if s.strip()]
    if not sents:
        return 0, 0, 0, False, 0
    lens = [len(s) for s in sents]
    has_short = min(lens) <= 6
    flat3 = 0
    for i in range(len(lens) - 2):
        w = lens[i:i + 3]
        if max(w) - min(w) <= 5:
            flat3 += 1
    return len(lens), max(lens), min(lens), has_short, flat3


def entropy(counter, total):
    if total <= 0:
        return 0.0
    h = 0.0
    for c in counter.values():
        p = c / float(total)
        h -= p * math.log(p, 2)
    return h


def measure(rows):
    rings = [r["ring"] for r in rows if r.get("ring")]
    n = len(rings)
    if not n:
        return None
    fric = sum(1 for t in rings if any(w in t for w in A.FRICTION))
    dlg = sum(1 for t in rings if A.DIALOG.search(t))
    thing = sum(1 for t in rings if A.THING.search(t))
    act = sum(len(ACTION.findall(t)) for t in rings)
    head = {}
    for t in rings:
        k = S.norm(t)[:2]
        head[k] = head.get(k, 0) + 1
    templ = sum(1 for t in rings if S.norm(t)[:2] in S.OPEN_TEMPLATE)
    wx = sum(1 for t in rings if any(w in t for w in S.WEATHER))
    motif = {}
    for m in S.MOTIFS:
        c = sum(1 for t in rings if m in t)
        if c >= 3:
            motif[m] = c
    # burstiness 面（humanize Lever 2：每 150 词一句 ≤6 词、禁连续三句长度相差 ≤5）
    bs = [burstiness(t) for t in rings]
    short_ok = sum(1 for b in bs if b[3])
    flat3 = sum(b[4] for b in bs)
    return {
        "n": n,
        "fric": 100.0 * fric / n,
        "dlg": 100.0 * dlg / n,
        "thing": 100.0 * thing / n,
        "act_per10": act / float(sum(len(t) for t in rings)) * 10,
        "template": 100.0 * templ / n,
        "weather": 100.0 * wx / n,
        "head_entropy": entropy(head, n),
        "head_max": max(head.items(), key=lambda kv: kv[1]),
        "len_avg": sum(len(t) for t in rings) / float(n),
        "short_ok": 100.0 * short_ok / n,
        "flat3": flat3 / float(n),
        "motif": sorted(motif.items(), key=lambda kv: -kv[1]),
        "motif_top": (max(motif.items(), key=lambda kv: kv[1])[0] + "×%d"
                      % max(motif.values())) if motif else "无",
    }


COLS = ("n", "template", "head_entropy", "weather", "fric", "dlg", "thing",
        "act_per10", "len_avg")


def fmt_row(tag, m):
    return ("| %s | %d | %.0f%% | %.2f | %.0f%% | %.0f%% | %.0f%% | %.0f%% | %.1f | %.0f | %.0f%% | %.1f | %s |"
            % (tag, m["n"], m["template"], m["head_entropy"], m["weather"], m["fric"],
               m["dlg"], m["thing"], m["act_per10"], m["len_avg"], m["short_ok"],
               m["flat3"], m["motif_top"]))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    md = None
    if "--md" in sys.argv:
        i = sys.argv.index("--md")
        md = sys.argv[i + 1] if i + 1 < len(sys.argv) else None
        if md in args:
            args.remove(md)
    out = ["| 批次 | n | 模板起手 | 起手熵 | 含天气 | 摩擦 | 对白 | 物件 | 动作/10字 | 字数 | 短句率 | 三连同长 | 撞车意象 |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for p in args:
        rows = json.load(io.open(p, encoding="utf-8"))
        m = measure(rows)
        if not m:
            continue
        out.append(fmt_row(os.path.basename(p), m))
        print(fmt_row(os.path.basename(p), m))
    text = "\n".join(out)
    print("")
    print(text)
    if md:
        io.open(md, "w", encoding="utf-8").write(text + "\n")
        print("\nwritten", md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
