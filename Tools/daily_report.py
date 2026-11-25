# -*- coding: utf-8 -*-
"""全量真实数据统计：按日产量 / 覆盖率 / 活人感 / 批成功率 / 拒稿。

只读卡面与日志，任何数字都可复算。
用法：python -X utf8 Tools/_report.py [天数=8]
"""
import datetime
import json
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import alive_score as asc  # noqa: E402

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 8
REG = os.path.join(CO, "census", "registry")
LOG = os.path.join(CO, "state", "resident-loop.log")
REFUSALS = os.path.join(CO, "state", "ring-refusals.jsonl")
SEAT = os.path.join(CO, "state", "seat-exit.jsonl")

D = re.compile(r"^- (\d{4}-\d{2}-\d{2}) ")
REL = asc.REL
NAME = asc.NAME
FRIC = asc.FRICTION
DLG = asc.DIALOG
THING = asc.THING


def blocks(text):
    """(年轮块, 反思块)：与 evolve_citizen._ring_block 同口径。"""
    def cut(marker, stops):
        i = text.find(marker)
        if i < 0:
            return ""
        rest = text[i + len(marker):]
        end = len(rest)
        for s in stops:
            k = rest.find(s)
            if 0 <= k < end:
                end = k
        return rest[:end]
    return (cut("**年轮**", ("**进化**", "**反思**", "**溯源**")),
            cut("**反思**", ("**进化**", "**溯源**", "**年轮**")))


def entries(block):
    out = []
    for line in block.splitlines():
        m = D.match(line)
        if not m:
            continue
        rest = line[m.end():]
        if "」 [锚]" in rest:
            rest = rest[:rest.index("」 [锚]")]
        out.append((m.group(1), rest.lstrip("\u300c")))
    return out


ring_day = defaultdict(list)      # day -> [text]
refl_day = defaultdict(int)
cards_total = 0
cards_any_ring = 0
for root, _, fs in os.walk(REG):
    for f in fs:
        if not (f.startswith("C-") and f.endswith(".md")):
            continue
        cards_total += 1
        try:
            t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        rb, fb = blocks(t)
        re_ = entries(rb)
        if re_:
            cards_any_ring += 1
        for day, txt in re_:
            ring_day[day].append(txt)
        for day, _ in entries(fb):
            refl_day[day] += 1

# 日志：批次与吞吐
batch = defaultdict(lambda: {"n": 0, "w": 0, "d": 0})
pat = re.compile(r"^\[(\d{4}-\d{2}-\d{2}) [\d:]+\] pump batch \d+: wrote=(\d+) due=(\d+|None) rc=(\d+)")
if os.path.exists(LOG):
    with open(LOG, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = pat.match(line)
            if not m:
                continue
            day, w, d, rc = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
            b = batch[day]
            b["n"] += 1
            b["w"] += w
            b["d"] += 0 if d == "None" else int(d)

# 拒稿
ref = defaultdict(int)
if os.path.exists(REFUSALS):
    with open(REFUSALS, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                ref[json.loads(line).get("ts", "")[:10]] += 1
            except ValueError:
                pass

seat = defaultdict(lambda: defaultdict(int))
if os.path.exists(SEAT):
    with open(SEAT, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                o = json.loads(line)
            except ValueError:
                continue
            d = o.get("at", "")[:10]
            for k, v in (o.get("reasons") or {}).items():
                seat[d][k] += v

days = sorted(set(list(ring_day) + list(batch)), reverse=True)[:DAYS]
print("人口（registry 卡数）=%d  有过年轮的卡=%d" % (cards_total, cards_any_ring))
print("")
print("日 期        | 年轮 | 覆盖  | 反思 | 长度 | 摩擦 | 对话 | 物件 | 熟人 | 批次 | 写入/应写 | 成功率 | 拒稿")
print("-------------|------|-------|------|------|------|------|------|------|------|-----------|--------|-----")
for d in days:
    rs = ring_day.get(d, [])
    n = len(rs)
    cov = 100.0 * n / max(1, cards_total)
    avg = sum(len(x) for x in rs) / max(1, n)
    f = 100.0 * sum(1 for x in rs if any(w in x for w in FRIC)) / max(1, n)
    g = 100.0 * sum(1 for x in rs if DLG.search(x)) / max(1, n)
    th = 100.0 * sum(1 for x in rs if THING.search(x)) / max(1, n)
    b = batch.get(d) or {"n": 0, "w": 0, "d": 0}
    rate = (100.0 * b["w"] / b["d"]) if b["d"] else 0
    print("%s | %4d | %5.1f%% | %4d | %4.0f | %4.1f%% | %4.1f%% | %4.1f%% |  —  | %4d | %5d/%-4d | %5.1f%% | %4d"
          % (d, n, cov, refl_day.get(d, 0), avg, f, g, th, b["n"], b["w"], b["d"], rate, ref.get(d, 0)))

print("")
print("=== 席位退出原因（今日，来自 state/seat-exit.jsonl）===")
today = datetime.date.today().isoformat()
if seat.get(today):
    for k, v in sorted(seat[today].items(), key=lambda kv: -kv[1]):
        print("  %-22s %d" % (k, v))
else:
    print("  （无记录）")
