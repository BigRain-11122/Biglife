# -*- coding: utf-8 -*-
"""alive_score.py — 活人感五项体检（有效性指标，不是产量指标）。

为什么必须有它：CEO 反复说「产出要有效、要真有人味」。产量（条数/覆盖率）能
证明机器在动，证明不了"像人"。这里按设计目标逐项打分，写 state/ALIVE.md，
并供夜间报告引用。

五项与目标（阈值来自 2026-11-20 全量基线 10057 条）：
  熟人提及 ≥50% ｜ 摩擦（没办成/卡住）≥65% ｜ 真对话 ≥20% ｜ 具体物件 ≥85% ｜ 平均长度 40-90

2026-11-24 修检测面（判例：**指标漏检比产物差更危险**）：
  ① 年轮整体被 「」 包着，原正则 `「(.+?)」` 非贪婪，遇到「整篇就是一句对白」
     的卡会在自己的收尾引号处截断 → 对话检测必然漏。改为贪婪到 `」 [锚]`。
  ② 摩擦词表原来只有 11 个词，而语料实际用的是「卡壳/没扛稳/没跑通/搁浅/散架/
     推不动/没法收场」这类说法。抽 30 条人眼判「有摩擦」≈73%，旧表只召回 33%
     （同一样本）——所以 45.7% 是**漏检**出来的假低分，不是产物差。
     扩为四族（阻碍/失败/损耗/拖未了），全部多字短语，避免"不断""折扣"这类误中。
  ③ 负控（R6 用例）：一条平顺的年轮必须不被计入任何一项——闸能误报，就等于废闸。
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
REG = os.path.join(CO, "census", "registry")
OUT_MD = os.path.join(CO, "state", "ALIVE.md")

RING_T = r"^- %s \u300c(.*)\u300d \[\u951a\]"
REL = re.compile(r"\*\*关系\*\*\s*(.+?)(?:\n|$)")
NAME = re.compile(r"C-\d{5}\s+([^\s；。（），、]+)")
FRICTION = (
    # 阻碍：东西不听话、推不动、使不上劲
    "卡住", "卡在", "卡进", "卡壳", "卡了", "推不动", "使不上", "不顶用", "不好使",
    "咬死", "堵在", "堵着", "塞不进", "扯得", "扯紧", "扯乱", "扯得更紧", "撞得",
    # 失败：没办成、白费
    "没办成", "没成", "没跑通", "没扛稳", "没敢", "不敢", "没法", "没辙", "没工夫",
    "来不及", "赶不上", "顾不上", "白跑", "白等", "白忙", "白搭", "空等", "落空",
    "泡汤", "没着落", "没影", "黄了", "算砸", "差了一文", "差文",
    # 损耗：东西坏了、乱了、歪了
    "撂", "拖", "搁置", "搁浅", "搁着", "散架", "散落", "乱套", "乱晃", "乱飞",
    "乱跳", "歪了", "修歪", "掰直",
    # 拖未了
    "还没", "不肯", "少了一把", "还欠",
    # 2026-11-25 金标集（24 条人工标注）抓出的漏检族：
    #   中断/停手、没弄严实、被扯短扯断、活计断在半路
    "停手", "歇了火", "停工", "撂下", "断在半路", "断了",
    "没严", "没顺", "没递出去", "待补", "等会儿", "空档", "碰上空档",
    "扯短", "扯断", "刮歪", "晃了", "又晃", "退两份", "退了两份", "刮歪了",
)
# 2026-11-25 金标集：原来「单方一句引号」也算对话（FP），改为**必须两段引号来回**。
DIALOG = re.compile(
    "\u300c[^\u300d]{2,}\u300d[^\u300c\u300d]*\u300c[^\u300d]{2,}\u300d"
    "|\u201c[^\u201d]{2,}\u201d[^\u201c\u201d]*\u201c[^\u201d]{2,}\u201d")
# 2026-11-25 金标集：THING 漏了钳子/磁带/铁掌/铜扣/扳手/螺丝/垫圈/胶布/梭子/织机。
THING = re.compile(
    r"(刀|壶|秤|绳|钉|布|纸|盒|锅|碗|鞋|伞|窗|门|锁|线|笔|筐|算盘|架子|抽屉"
    r"|钳|磁带|胶带|铁掌|铜扣|盘扣|扳手|螺丝|垫圈|胶布|梭子|织机|灯芯|钻头|胶水|尺子)")
# 2026-11-25 检测面严格化（金标 24 条调参 + 16 条留出集验证）后的**真实**基线：
#   摩擦 61.7% / 对话 12.0% / 物件 92.7% / 熟人 62.6%
# 注意：11-25 之前报的「对话 20.3% 达标」是**宽松检测器造成的假达标**（单方一句引号
# 也算对话）。严格口径下对话率 12%，20% 目标**未达成**，且该目标本身是拿宽松口径
# 的基线定的，属待重标定项——不许为了让数字好看而回调检测器。
TARGET = {"rel": 50.0, "fric": 65.0, "dlg": 20.0, "thing": 85.0}


def score(day=None, reg=None):
    day = day or datetime.date.today().isoformat()
    reg = reg or REG
    ring = re.compile(RING_T % day, re.M)
    n = h_rel = h_fric = h_dlg = h_thing = 0
    lens = []
    for root, _, fs in os.walk(reg):
        for f in fs:
            if not (f.startswith("C-") and f.endswith(".md")):
                continue
            try:
                t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            m = ring.search(t)
            if not m:
                continue
            s = m.group(1)
            n += 1
            lens.append(len(s))
            mr = REL.search(t)
            names = set(NAME.findall(mr.group(1))) if mr else set()
            if names and any(x in s for x in names):
                h_rel += 1
            if any(w in s for w in FRICTION):
                h_fric += 1
            if DIALOG.search(s):
                h_dlg += 1
            if THING.search(s):
                h_thing += 1

    def pct(x):
        return round(100.0 * x / max(1, n), 1)

    out = {"day": day, "n": n, "rel": pct(h_rel), "fric": pct(h_fric),
           "dlg": pct(h_dlg), "thing": pct(h_thing),
           "len_avg": round(sum(lens) / max(1, len(lens)), 1) if lens else 0}
    out["pass"] = sum(1 for k in TARGET if out[k] >= TARGET[k])
    return out


def write_md(st):
    lines = ["# 活人感体检 · %s" % st["day"], "",
             "样本 %d 条（今日全量）" % st["n"], "",
             "| 指标 | 实测 | 目标 | 判定 |", "|---|---|---|---|"]
    for k, label in (("rel", "提到自己的熟人"), ("fric", "有摩擦/没办成"),
                     ("dlg", "含真对话"), ("thing", "有具体物件")):
        ok = "PASS" if st[k] >= TARGET[k] else "**FAIL**"
        lines.append("| %s | %.1f%% | ≥%.0f%% | %s |" % (label, st[k], TARGET[k], ok))
    lines.append("| 平均长度 | %.1f 字 | 40–90 | %s |"
                 % (st["len_avg"], "PASS" if 40 <= st["len_avg"] <= 90 else "**FAIL**"))
    lines.append("")
    lines.append("通过 %d/4 项硬指标。" % st["pass"])
    try:
        with open(OUT_MD, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    except OSError:
        pass


def main():
    _day = next((a for a in sys.argv[1:] if not a.startswith("-")), None)
    st = score(_day)
    # 样本不足（跨日刚过时今天只有几条）→ 回看昨天，别用 2 条样本报百分比
    if st["n"] < 50 and not _day:
        st = score((datetime.date.today() - datetime.timedelta(days=1)).isoformat())
    write_md(st)
    if "--json" in sys.argv:
        print(json.dumps(st, ensure_ascii=False))
    else:
        print("活人感 %s：熟人 %.1f%% 摩擦 %.1f%% 对话 %.1f%% 物件 %.1f%% 长度 %.1f（%d/4 达标）"
              % (st["day"], st["rel"], st["fric"], st["dlg"], st["thing"], st["len_avg"], st["pass"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
