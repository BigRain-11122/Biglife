# -*- coding: utf-8 -*-
"""当前进度快照。"""
import collections
import os
import re

CO = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife"
LOG = os.path.join(CO, "state", "resident-loop.log")
REG = os.path.join(CO, "census", "registry")
OUT = os.path.join(CO, "state", "_now.md")

pat = re.compile(r"^\[(2026-11-2\d) \d{2}:\d{2}:\d{2}\] pump batch \d+: wrote=(\d+) due=(\S+) rc=(-?\d+) (\d+)s")
per, rate = collections.OrderedDict(), collections.OrderedDict()
for ln in open(LOG, encoding="utf-8", errors="replace"):
    m = pat.match(ln)
    if not m:
        continue
    day = m.group(1)
    per[day] = per.get(day, 0) + int(m.group(2))
    r = rate.setdefault(day, [0, 0])
    r[0] += int(m.group(2))
    try:
        r[1] += int(m.group(3))
    except ValueError:
        pass

# 修复后的成功率：只看 2026-11-23 11:05 之后
fix = re.compile(r"^\[2026-11-23 (\d{2}:\d{2}):\d{2}\] pump batch \d+: wrote=(\d+) due=(\S+)")
W = D = 0
for ln in open(LOG, encoding="utf-8", errors="replace"):
    m = fix.match(ln)
    if not m or m.group(1) < "11:05":
        continue
    W += int(m.group(2))
    try:
        D += int(m.group(3))
    except ValueError:
        pass

NOW = re.compile(r"现状：(.+?)(?:\n|$)")
IDEA = re.compile(r"\*\*思想\*\*\s*(.+?)(?:\n|$)")
days = ("2026-11-23",)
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

L = ["当前进度", ""]
for d in per:
    r = rate[d]
    L.append("%s  产出 %5d 条 ｜ 成功率 %.0f%%" % (d, per[d], 100.0 * r[0] / max(1, r[1])))
L.append("")
L.append("11-23 覆盖率：%d / %d = %.1f%%" % (cov["2026-11-23"], tot, 100.0 * cov["2026-11-23"] / max(1, tot)))
L.append("修复后（11:05 起）成功率：%.0f%%（%d/%d）" % (100.0 * W / max(1, D), W, D))
L.append("重写进度：现状唯一句 %d（旧池 123）｜ 思想唯一句 %d（旧池 511）" % (len(nows), len(ideas)))
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(OUT)
