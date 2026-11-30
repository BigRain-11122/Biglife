# -*- coding: utf-8 -*-
"""周末+今日产出与重写进度（一次性）。"""
import collections
import os
import re

LOG = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\state\resident-loop.log"
REG = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\census\registry"
OUT = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\state\_wk.md"

pat = re.compile(r"^\[(2026-11-2[123]) \d{2}:\d{2}:\d{2}\] pump batch \d+: wrote=(\d+)")
per_day = collections.Counter()
for ln in open(LOG, encoding="utf-8", errors="replace"):
    m = pat.match(ln)
    if m:
        per_day[m.group(1)] += int(m.group(2))

NOW = re.compile(r"现状：(.+?)(?:\n|$)")
IDEA = re.compile(r"\*\*思想\*\*\s*(.+?)(?:\n|$)")
days = ("2026-11-21", "2026-11-22", "2026-11-23")
cov = {d: 0 for d in days}
tot = 0
nows, ideas = collections.Counter(), collections.Counter()
for root, _, fs in os.walk(REG):
    for f in fs:
        if not (f.startswith("C-") and f.endswith(".md")):
            continue
        try:
            t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        tot += 1
        for d in days:
            if re.search(r"^- %s 「" % d, t, re.M):
                cov[d] += 1
        m = NOW.search(t)
        if m:
            nows[m.group(1).strip()] += 1
        m = IDEA.search(t)
        if m:
            ideas[m.group(1).strip()] += 1

lines = ["周末与今日产出", ""]
for d in days:
    lines.append("%s  产出 %5d 条 ｜ 有环 %5d / %d (%.1f%%)"
                 % (d, per_day.get(d, 0), cov[d], tot, 100.0 * cov[d] / max(1, tot)))
lines.append("")
lines.append("全库年轮人均：见 _stats.md")
lines.append("重写：现状唯一句 %d ｜ 思想唯一句 %d（旧池 123 / 511）" % (len(nows), len(ideas)))
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(OUT)
