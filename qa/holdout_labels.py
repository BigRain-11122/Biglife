# -*- coding: utf-8 -*-
"""留出集人工标注（2026-11-24，种子 777，16 条，未参与调参）。"""
import json
import os

QA = os.path.dirname(os.path.abspath(__file__))
LABELS = {
    "C-05189": (1, 0, 1),
    "C-04354": (1, 0, 1),
    "C-02612": (1, 1, 1),
    "C-02935": (1, 0, 1),
    "C-09470": (1, 1, 1),
    "C-09371": (1, 0, 1),
    "C-00032": (1, 0, 1),
    "C-00570": (1, 0, 1),  # 没拆快 / 话咽回肚里
    "C-00282": (0, 0, 1),
    "C-01624": (1, 0, 1),
    "C-00174": (0, 0, 1),
    "C-03561": (1, 1, 1),
    "C-01043": (1, 0, 1),  # 单段引号+转述 → 不算对白
    "C-04879": (0, 0, 1),
    "C-04143": (1, 0, 1),
    "C-10006": (1, 0, 1),
}
rows = []
for line in open(os.path.join(QA, "gold-20261124.jsonl"), encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    g = json.loads(line)
    f, d, t = LABELS[g["cid"]]
    rows.append({"cid": g["cid"], "det": g["det"],
                 "human": {"fric": bool(f), "dlg": bool(d), "thing": bool(t)}})
dst = os.path.join(QA, "gold-20261124.labels.json")
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(rows, fh, ensure_ascii=False, indent=1)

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
