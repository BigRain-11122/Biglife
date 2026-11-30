# -*- coding: utf-8 -*-
"""硅基居民：产出与优化进度统计（一次扫盘，全指标）。"""
import collections
import os
import re

REG = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\census\registry"
OUT = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\state\_stats.md"

RING = re.compile(r"^- (\d{4}-\d{2}-\d{2}) 「(.+?)」", re.M)
NOW = re.compile(r"现状：(.+?)(?:\n|$)")
IDEA = re.compile(r"\*\*思想\*\*\s*(.+?)(?:\n|$)")
REF = re.compile(r"^- \d{4}-\d{2}-\d{2} 「.+?」[^\n]*反思", re.M)
MEET = re.compile(r"^- \d{4}-\d{2}-\d{2} 「与 (C-\d{5}) 相遇", re.M)
REL = re.compile(r"\*\*关系\*\*\s*(.+?)(?:\n|$)")
TODAY = "2026-11-20"

tot = rings = today_n = refl = meets = 0
nows, ideas, rels = collections.Counter(), collections.Counter(), collections.Counter()
per_person = collections.Counter()

for root, _, fs in os.walk(REG):
    for f in fs:
        if not (f.startswith("C-") and f.endswith(".md")):
            continue
        try:
            t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        tot += 1
        ds = RING.findall(t)
        rings += len(ds)
        per_person[len(ds)] += 1
        if any(d == TODAY for d, _ in ds):
            today_n += 1
        m = NOW.search(t)
        if m:
            nows[m.group(1).strip()] += 1
        m = IDEA.search(t)
        if m:
            ideas[m.group(1).strip()] += 1
        n = len(REF.findall(t))
        refl += n
        meets += len(MEET.findall(t))
        m = REL.search(t)
        if m:
            for seg in m.group(1).split("；"):
                rels[seg.strip()[:6]] += 1

def uniq(c):
    tot_n = sum(c.values())
    return len(c), tot_n, (100.0 * (tot_n - len(c)) / max(1, tot_n))

lines = []
lines.append("# 硅基居民 · 产出与优化统计（%s）" % TODAY)
lines.append("")
lines.append("## 一、规模")
lines.append("| 项 | 值 |")
lines.append("|---|---|")
lines.append("| 居民 | %d |" % tot)
lines.append("| 全库年轮 | %d 条 |" % rings)
lines.append("| 人均年轮 | %.2f 圈 |" % (rings / max(1, tot)))
lines.append("| 今日有环 | %d（%.1f%%） |" % (today_n, 100.0 * today_n / max(1, tot)))
lines.append("| 今日缺口 | %d 人 |" % (tot - today_n))
lines.append("| 反思 | %d 条 |" % refl)
lines.append("| 相遇（单向计数） | %d 处 |" % meets)
lines.append("")
lines.append("## 二、优化进度（重写是否真生效）")
lines.append("| 字段 | 唯一句 | 有值份数 | 重复占比 | 判定 |")
lines.append("|---|---|---|---|---|")
for name, c, base in (("现状", nows, 123), ("思想", ideas, 511)):
    u, n, dup = uniq(c)
    verdict = "已重写（唯一句远超旧池 %d）" % base if u > base * 1.5 else "仍是旧池（%d 句）" % base
    lines.append("| %s | %d | %d | %.1f%% | %s |" % (name, u, n, dup, verdict))
lines.append("")
lines.append("## 三、年轮分布（每人几圈）")
lines.append("| 圈数 | 人数 |")
lines.append("|---|---|")
for k in sorted(per_person)[:12]:
    lines.append("| %d | %d |" % (k, per_person[k]))
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(OUT)
