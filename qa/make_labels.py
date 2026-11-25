# -*- coding: utf-8 -*-
"""人工标注（2026-11-25 金标集 24 条）。

标注口径见 eval_gold.py 头注；rel 未做盲标（需卡面关系段，非本样本可独立核验），
故只对 fric / dlg / thing 三项计 P/R。
"""
import json
import os
import sys

QA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(QA))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# cid: (fric, dlg, thing)
LABELS = {
    "C-02408": (1, 0, 1),  # 架子又晃了/卡在垫圈
    "C-06152": (0, 0, 1),  # 铜扣、铁皮壳
    "C-06917": (1, 0, 1),  # 老许把线头扯短了
    "C-10067": (1, 0, 1),  # 细活还得再等会儿
    "C-04356": (0, 0, 1),  # 铜扣、图纸
    "C-08617": (1, 0, 1),  # 数据流又堵了、他先走了
    "C-07200": (1, 0, 1),  # 案子没办成、缺口还在
    "C-05022": (0, 0, 1),  # 茶壶、灯；冒号转述不算对白
    "C-00892": (1, 0, 1),  # 铁盒盖还是没严、手又缩回
    "C-00824": (1, 0, 1),  # 不肯挪窝、账扯不清
    "C-07622": (1, 0, 1),  # 扳手拔不动；"没救了" 单方一句不算对白
    "C-06888": (1, 0, 1),  # 发涩、这单还没递出去
    "C-02330": (1, 1, 1),  # 真来回对白（两句引号）
    "C-05098": (0, 0, 1),  # 钳子（词表漏）
    "C-09204": (1, 0, 1),  # 灶台歪了个角、活计缓了
    "C-07787": (1, 0, 1),  # 灯芯该换了、刚摸到胶布
    "C-00218": (1, 0, 1),  # 肩上还压着、先停手
    "C-04257": (0, 0, 1),  # 记账式，无摩擦
    "C-07494": (1, 0, 1),  # 活计算是断了；磁带（词表漏）
    "C-08866": (1, 0, 1),  # 退两份、铁掌待补（词表漏）
    "C-08186": (1, 0, 1),  # 还是歇了火
    "C-06579": (1, 0, 1),  # 摊子刮歪、还得去
    "C-02628": (1, 0, 1),  # 指尖碰上空档
    "C-06462": (1, 0, 1),  # 卡在起步；铁掌（词表漏）
}

src = os.path.join(QA, "gold-20261125.jsonl")
rows = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
out = []
for r in rows:
    f, d, t = LABELS[r["cid"]]
    out.append({"cid": r["cid"], "det": r["det"],
                "human": {"fric": bool(f), "dlg": bool(d), "thing": bool(t)}})
dst = os.path.join(QA, "gold-20261125.labels.json")
with open(dst, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("标注写入 %s（%d 条，三项）" % (dst, len(out)))
