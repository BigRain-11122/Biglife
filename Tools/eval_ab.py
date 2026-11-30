# -*- coding: utf-8 -*-
"""A/B 显著性检验：两个日期的活人感四指标，用两比例 z 检验判断差异是真信号还是噪声。

为什么需要它（2026-11-25 CEO「用实际的测试去测，不要闭门造车」）：
  11-24 我把体式权重重配后报「对话率 15.9% → 20.3% 达标」，但**没有做显著性检验**——
  两个百分比差 4.4 个点，样本 1 万时可能显著，样本 200 时就是噪声。没有 p 值的对比
  等于没有对比，闭门造车正是从「看着涨了」开始的。

用法：
  python -X utf8 Tools/eval_ab.py 2026-11-24 2026-11-25
  python -X utf8 Tools/eval_ab.py A B --json
"""
import datetime
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import alive_score as asc  # noqa: E402

REG = os.path.join(CO, "census", "registry")
D = re.compile(r"^- (\d{4}-\d{2}-\d{2}) ")


def rings_of(day):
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
            block = rest[:end]
            mr = asc.REL.search(t)
            names = set(asc.NAME.findall(mr.group(1))) if mr else set()
            for line in block.splitlines():
                m = D.match(line)
                if not m or m.group(1) != day:
                    continue
                seg = line[m.end():]
                if "」 [锚]" in seg:
                    seg = seg[:seg.index("」 [锚]")]
                out.append((seg.lstrip("\u300c"), names))
    return out


def two_prop(k1, n1, k2, n2):
    """两比例 z 检验（双尾），返回 (diff_pp, z, p)。"""
    if not n1 or not n2:
        return 0.0, 0.0, 1.0
    p1, p2 = k1 / n1, k2 / n2
    pool = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return (p2 - p1) * 100, 0.0, 1.0
    z = (p2 - p1) / se
    p = math.erfc(abs(z) / math.sqrt(2))
    return (p2 - p1) * 100, z, p


def measure(day):
    rs = rings_of(day)
    n = len(rs)
    k = {
        "rel": sum(1 for s, nm in rs if nm and any(x in s for x in nm)),
        "fric": sum(1 for s, _ in rs if any(w in s for w in asc.FRICTION)),
        "dlg": sum(1 for s, _ in rs if asc.DIALOG.search(s)),
        "thing": sum(1 for s, _ in rs if asc.THING.search(s)),
    }
    return n, k


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if len(args) != 2:
        print(__doc__)
        return 2
    a, b = args
    na, ka = measure(a)
    nb, kb = measure(b)
    print("A = %s（n=%d）   B = %s（n=%d）" % (a, na, b, nb))
    print("")
    print("指标   |   A 值  |   B 值  |  差值(pp) |    z    |    p     | 判定(α=0.05)")
    print("-------|---------|---------|-----------|---------|----------|------------")
    out = {}
    for key, label in (("rel", "熟人"), ("fric", "摩擦"), ("dlg", "对话"), ("thing", "物件")):
        p1 = 100.0 * ka[key] / max(1, na)
        p2 = 100.0 * kb[key] / max(1, nb)
        diff, z, p = two_prop(ka[key], na, kb[key], nb)
        verdict = "显著" if p < 0.05 else "不显著"
        if abs(diff) < 1.0:
            verdict = "无实际差异"
        print("%-6s | %6.1f%% | %6.1f%% | %+8.1f  | %+7.2f | %8.2e | %s"
              % (label, p1, p2, diff, z, p, verdict))
        out[key] = {"a_pct": round(p1, 1), "b_pct": round(p2, 1),
                    "diff_pp": round(diff, 1), "z": round(z, 2), "p": p, "verdict": verdict}
    if "--json" in sys.argv:
        print(json.dumps({"a": a, "b": b, "na": na, "nb": nb, "metrics": out},
                         ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
