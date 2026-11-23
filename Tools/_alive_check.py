# -*- coding: utf-8 -*-
"""活人感体检：按设计目标逐项打分（今日新环，全量）。"""
import os
import re

REG = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\census\registry"
RING = re.compile(r"^- 2026-11-20 「(.+?)」", re.M)
REL = re.compile(r"\*\*关系\*\*\s*(.+?)(?:\n|$)")
NAME = re.compile(r"C-\d{5}\s+([^\s；。（），、]+)")
FRICTION = ("没办成", "没成", "卡住", "卡在", "差", "黄了", "白跑", "撂", "拖", "还没", "不肯")
DIALOG = re.compile(r"「[^」]{2,}」|“[^”]{2,}”")
THING = re.compile(r"(刀|壶|秤|绳|钉|布|纸|盒|锅|碗|鞋|伞|窗|门|锁|线|笔|筐|秤杆|算盘|架子|抽屉)")

n = hit_rel = hit_fric = hit_dlg = hit_thing = 0
lens = []
for root, _, fs in os.walk(REG):
    for f in fs:
        if not (f.startswith("C-") and f.endswith(".md")):
            continue
        try:
            t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        m = RING.search(t)
        if not m:
            continue
        s = m.group(1)
        n += 1
        lens.append(len(s))
        names = set(NAME.findall(REL.search(t).group(1))) if REL.search(t) else set()
        if names and any(x in s for x in names):
            hit_rel += 1
        if any(w in s for w in FRICTION):
            hit_fric += 1
        if DIALOG.search(s):
            hit_dlg += 1
        if THING.search(s):
            hit_thing += 1

def pct(x):
    return 100.0 * x / max(1, n)

print("样本 %d 条（今日全量）" % n)
print("  提到自己的熟人 : %5.1f%%   (目标 ≥50%%)" % pct(hit_rel))
print("  有摩擦/没办成   : %5.1f%%   (目标 ≥65%%)" % pct(hit_fric))
print("  含真对话        : %5.1f%%   (目标 ≥20%%)" % pct(hit_dlg))
print("  有具体物件      : %5.1f%%   (目标 ≥85%%)" % pct(hit_thing))
print("  平均长度        : %.1f 字" % (sum(lens) / max(1, len(lens))))
