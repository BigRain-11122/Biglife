# -*- coding: utf-8 -*-
"""用**当前**检测器重算金标集 det，再和人工标注对齐算 P/R（修前/修后用同一份标注）。"""
import json
import os
import sys

QA = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(QA)
sys.path.insert(0, os.path.join(CO, "Tools"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import alive_score as asc  # noqa: E402

gold = [json.loads(l) for l in open(os.path.join(QA, "gold-20261125.jsonl"), encoding="utf-8") if l.strip()]
lab = {r["cid"]: r["human"] for r in
       json.load(open(os.path.join(QA, "gold-20261125.labels.json"), encoding="utf-8"))}

rows = []
for g in gold:
    t = g["text"]
    rows.append({"cid": g["cid"],
                 "det": {"fric": any(w in t for w in asc.FRICTION),
                         "dlg": bool(asc.DIALOG.search(t)),
                         "thing": bool(asc.THING.search(t))},
                 "human": lab[g["cid"]]})

out = os.path.join(QA, "gold-20261125.labels.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

print("指标 | TP | FP | FN | TN | 精确率 | 召回率 |   F1")
print("-----|----|----|----|----|--------|--------|------")
for k in ("fric", "dlg", "thing"):
    tp = sum(1 for r in rows if r["det"][k] and r["human"][k])
    fp = sum(1 for r in rows if r["det"][k] and not r["human"][k])
    fn = sum(1 for r in rows if not r["det"][k] and r["human"][k])
    tn = sum(1 for r in rows if not r["det"][k] and not r["human"][k])
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    print("%-4s | %2d | %2d | %2d | %2d | %5.1f%% | %5.1f%% | %5.1f%%"
          % (k, tp, fp, fn, tn, 100 * prec, 100 * rec, 100 * f1))
