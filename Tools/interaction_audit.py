# -*- coding: utf-8 -*-
"""interaction_audit.py — 居民之间「真的互相看见了吗」的度量。

为什么不能只看关系字段：卡面写「棋友」只是登记，不是互动。真正的互动判据是
**同一街区里，A 今天写的事，几天内出现在 B 的年轮里**（逐字 10 字以上重合）。

四项：
  1. 观察总线规模（近 3 天）
  2. 跨卡引用率：年轮里出现**别人**（同城区）近 3 天年轮的连续 ≥10 字
  3. 扩散度：被 ≥3 个不同居民引用的「街区事件」条数
  4. 双向率：A 引用 B 且 B 也引用 A 的对数

用法：
  python -X utf8 Tools/interaction_audit.py
  python -X utf8 Tools/interaction_audit.py --json
"""
import argparse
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

import observation_bus as ob  # noqa: E402
import evolve_citizen as ec  # noqa: E402 - 城区口径必须与写入端同源

REG = os.path.join(CO, "census", "registry")
D = re.compile(r"^- (\d{4}-\d{2}-\d{2}) ")
NGRAM = 10
MAX_DF = 5   # 一个 10-gram 最多出现在几张卡上才算「具体事」（超过=模板句）


def rings(days=3):
    """近 N 天每条年轮：(cid, zone, day, text)。"""
    today = datetime.date.today()
    lo = (today - datetime.timedelta(days=days - 1)).isoformat()
    out = []
    for root, _, fs in os.walk(REG):
        for f in fs:
            if not (f.startswith("C-") and f.endswith(".md")):
                continue
            try:
                t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            i = t.find("**年轮**")
            if i < 0:
                continue
            rest = t[i + len("**年轮**"):]
            end = len(rest)
            for s in ("**进化**", "**反思**", "**溯源**"):
                k = rest.find(s)
                if 0 <= k < end:
                    end = k
            zone = ec.citizen_zone(t)   # 与观察总线写入端同一口径，否则两边永远对不上
            for line in rest[:end].splitlines():
                m = D.match(line)
                if not m or m.group(1) < lo:
                    continue
                seg = line[m.end():]
                if "」 [锚]" in seg:
                    seg = seg[:seg.index("」 [锚]")]
                out.append((f[:-3], zone, m.group(1), seg.lstrip("\u300c")))
    return out


def audit(days=3):
    rs = rings(days)
    by_zone = defaultdict(list)
    for cid, zone, day, txt in rs:
        by_zone[zone].append((cid, day, txt))

    # 同城区 10-gram 索引：gram -> {cid}
    # 2026-11-25 首跑教训：不过滤时引用率 44%——那不是互动，是**模板句**
    # （「风一阵紧一阵」这类全城共用短语）。只有出现在 ≤MAX_DF 张卡上的
    # 10-gram 才算「真的听说了某件具体事」，否则量的是模板不是交互。
    idx = defaultdict(set)
    for zone, items in by_zone.items():
        for cid, day, txt in items:
            for i in range(len(txt) - NGRAM + 1):
                idx[(zone, txt[i:i + NGRAM])].add(cid)
    idx = {k: v for k, v in idx.items() if len(v) <= MAX_DF}

    cited = defaultdict(set)      # 被谁引用：owner -> {引用者}
    edge = set()                  # (引用者, 被引用者)
    refs = 0
    for zone, items in by_zone.items():
        for cid, day, txt in items:
            hits = set()
            for i in range(len(txt) - NGRAM + 1):
                for owner in idx.get((zone, txt[i:i + NGRAM]), ()):
                    if owner != cid:
                        hits.add(owner)
            if hits:
                refs += 1
                for o in hits:
                    cited[o].add(cid)
                    edge.add((cid, o))

    n = len(rs)
    spread = sum(1 for o, vs in cited.items() if len(vs) >= 3)
    two_way = sum(1 for a, b in edge if (b, a) in edge) // 2

    # 严格引用：**观察总线里的原句片段**（前 12 字）出现在同城区别人的年轮里。
    # 10-gram 重合只说明「用词撞了」（共用一套母题库），说明不了「听说了这件事」；
    # 只有逐字引用总线原句才算跨居民传播 —— 这一项才是「互相交互」的真判据。
    bus_by_zone = defaultdict(list)
    bus_all = ob.load(days=days)
    for r in bus_all:
        bus_by_zone[(r.get("zone") or "").strip()].append(r)
    strict = 0
    strict_cited = set()
    for cid, zone, day, txt in rs:
        for r in bus_by_zone.get(zone, ()):
            if r.get("cid") == cid or len(r.get("text") or "") < 8:
                continue
            if r["text"][:12] and r["text"][:12] in txt:
                strict += 1
                strict_cited.add(r["cid"])
                break

    out = {
        "days": days,
        "rings": n,
        "zones": len(by_zone),
        "bus": len(bus_all),
        "referencing_rings": refs,
        "ref_rate_pct": round(100.0 * refs / max(1, n), 2),
        "strict_refs": strict,
        "strict_pct": round(100.0 * strict / max(1, n), 2),
        "strict_cited": len(strict_cited),
        "edges": len(edge),
        "two_way_pairs": two_way,
        "two_way_pct": round(100.0 * 2 * two_way / max(1, len(edge)), 1),
        "spread_events_ge3": spread,
        "cited_residents": len(cited),
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=3)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = audit(a.days)
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
        return 0
    print("近 %d 天：年轮 %d 条 / 城区 %d 个 / 观察总线 %d 条"
          % (r["days"], r["rings"], r["zones"], r["bus"]))
    print("  跨卡引用率      %6.2f%%  （%d 条年轮引用了同街区别人的事·含用词撞车）"
          % (r["ref_rate_pct"], r["referencing_rings"]))
    print("  严格引用率      %6.2f%%  （%d 条逐字引用了观察总线原句·真传播）"
          % (r["strict_pct"], r["strict_refs"]))
    print("  被引用的居民    %6d 人（严格口径 %d 人）"
          % (r["cited_residents"], r["strict_cited"]))
    print("  引用边 / 双向对 %6d / %d  （双向率 %.1f%%）"
          % (r["edges"], r["two_way_pairs"], r["two_way_pct"]))
    print("  扩散事件(≥3人)  %6d 条" % r["spread_events_ge3"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
