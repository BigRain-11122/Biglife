# -*- coding: utf-8 -*-
"""修「**年轮**- 2026-…」标题被首条年轮接上的一行形态。

后果：所有按行匹配的判定（add_ring 同日幂等、_ringed_today、reconcile 覆盖率、
ring_score 取样）都看不见这些环 → 同一张卡一天被反复重写、覆盖率被高估。

修法：只把「**年轮**- 」改成「**年轮**\n- 」，不动任何文字。
用法：python -X utf8 Tools/fix_ring_title_glue.py [--dry-run]
回滚：state/ring-title-glue-backup.json
"""
import json
import os
import sys

CO = os.environ.get("BIGLIFE_ROOT") or r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife"
BACKUP = os.path.join(CO, "state", "ring-title-glue-backup.json")
OLD = "**年轮**- "
NEW = "**年轮**\n- "

dry = "--dry-run" in sys.argv
fixed = 0
backup = {}
for base in ("registry", "anchors"):
    for root, _, fs in os.walk(os.path.join(CO, "census", base)):
        for f in fs:
            if not (f.startswith("C-") and f.endswith(".md")):
                continue
            p = os.path.join(root, f)
            try:
                t = open(p, encoding="utf-8").read()
            except OSError:
                continue
            if OLD not in t:
                continue
            fixed += 1
            backup[f[:-3]] = t.count(OLD)
            if dry:
                continue
            try:
                with open(p, "w", encoding="utf-8", newline="") as fh:
                    fh.write(t.replace(OLD, NEW))
            except OSError:
                backup.pop(f[:-3], None)
if not dry and backup:
    try:
        with open(BACKUP, "w", encoding="utf-8") as fh:
            json.dump(backup, fh, ensure_ascii=False, indent=1)
    except OSError:
        pass
print("修复 %d 张卡%s" % (fixed, "（dry-run）" if dry else "，回滚档 ring-title-glue-backup.json"))
