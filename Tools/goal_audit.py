# -*- coding: utf-8 -*-
"""goal_audit.py — 目标系统「计划 vs 真实」对账（零 LLM）。

为什么要它：`goals.goal_of` 的 steps_done 是 `min(当月已过天数, 总步数)`，纯日历
派生 = 计划态；真实进度在 `goals.progress_of`（按卡面年轮与目标 token 的 2-gram
重合算天数）。两个口径**必须同时报出来**，否则「计划走完 5 步」会被当成「做完了」，
又是一种假绿。

输出：计划推进率 / 真实参与率 / 平均真实步数 / 已达成人数 / 计划-真实落差。
用法：python -X utf8 Tools/goal_audit.py [--json]
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import goals as gl  # noqa: E402

REG = os.path.join(CO, "census", "registry")


def _all_cards():
    for root, _, fs in os.walk(REG):
        for f in fs:
            if f.startswith("C-") and f.endswith(".md"):
                yield f[:-3], os.path.join(root, f)


def audit(month=None, day=None):
    today = datetime.date.today()
    month = month or today.strftime("%Y-%m")
    day = day or today.day
    pilots = planned_done = real_step = real_done = 0
    steps_sum = 0
    for cid, path in _all_cards():
        if not gl.is_pilot(cid):
            continue
        pilots += 1
        g = gl.goal_of(cid, month, day)
        if not g:
            continue
        if g["phase"] == "done":
            planned_done += 1
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        k, total = gl.progress_of(cid, month, text, g["steps_total"])
        steps_sum += k
        if k > 0:
            real_step += 1
        if k >= total:
            real_done += 1
    p = max(1, pilots)
    return {
        "month": month, "day": day, "pilots": pilots,
        "planned_done": planned_done,
        "planned_done_pct": round(100.0 * planned_done / p, 1),
        "engaged": real_step,
        "engage_pct": round(100.0 * real_step / p, 1),
        "avg_real_steps": round(1.0 * steps_sum / p, 2),
        "real_done": real_done,
        "real_done_pct": round(100.0 * real_done / p, 1),
    }


def main():
    r = audit()
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False))
        return 0
    print("%s（第 %d 天）目标对账：试点 %d 人" % (r["month"], r["day"], r["pilots"]))
    print("  计划态（纯日历）已走完步数：%d 人（%.1f%%）" % (r["planned_done"], r["planned_done_pct"]))
    print("  真实参与（年轮写到目标）：    %d 人（%.1f%%）" % (r["engaged"], r["engage_pct"]))
    print("  人均真实步数：               %.2f" % r["avg_real_steps"])
    print("  真实达成：                   %d 人（%.1f%%）" % (r["real_done"], r["real_done_pct"]))
    gap = r["planned_done_pct"] - r["real_done_pct"]
    print("  计划-真实落差：              %.1f pp  %s" % (gap, "（落差 >30pp = 目标只是日历，不是行为）" if gap > 30 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
