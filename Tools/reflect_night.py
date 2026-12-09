# -*- coding: utf-8 -*-
"""reflect_night.py - 夜间把本地模型排满：反思面连跑，跑干后接相遇/池轮。

Why（CEO 2026-11-30「我下班了，本地大模型开始排满硅基世界居民智能体的生成，
要以后能用上」）：当天年轮（ring）已 100% 覆盖，泵的 due 池为 0，窗口空转；
设计上余量应转给反思/相遇/池轮。work_scheduler 的当日配额（reflect 900）是节奏
不是质量闸（质量闸在 evolve 内部 reflect_violations），今晚按令放开到跑干为止。

纪律：
- 不动 produce_pump / iteration_loop 的任何逻辑；只用现成 CLI。
- 与泵并发安全：evolve 以 .codely-cli/tmp/evolve.lock 做跨实例互斥（O_EXCL），
  拿不到锁就退避重试，绝不改锁。
- 只认 "OK reflect" 才算成功（防假绿：stdout 含关键词但没落盘的同族坑）。
- 连续 12 次失败（含锁冲突）或到点（默认 07:30）或到量即收工，写一行汇总。

用法：
  python -X utf8 Tools/reflect_night.py --until 07:30 --max 6000
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
STATE = os.path.join(CO, "state")
PY = sys.executable
NO_WINDOW = 0x08000000 if os.name == "nt" else 0
OK_RE = re.compile(r"OK reflect (C-\d+)")
NO_CAND_RE = re.compile(r"no .*(due|candidate)|reflect.*(none|empty)", re.I)


def log(path, line):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write("[%s] %s\n" % (ts, line))
    except OSError:
        pass


def run(cmd, timeout):
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout, cwd=CO, env=env,
                           creationflags=NO_WINDOW)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--until", default="07:30", help="收工时刻 HH:MM（次日）")
    ap.add_argument("--max", type=int, default=6000)
    ap.add_argument("--log", default=os.path.join(STATE, "reflect-night.log"))
    a = ap.parse_args()

    hh, mm = [int(x) for x in a.until.split(":")]
    now = datetime.datetime.now()
    stop = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if stop <= now:
        stop += datetime.timedelta(days=1)

    log(a.log, "=== night start: until %s, max %d ===" % (stop.strftime("%m-%d %H:%M"), a.max))

    done = tried = fails = 0
    streak = 0
    phase = "reflect"
    t0 = time.time()

    while done < a.max:
        if datetime.datetime.now() >= stop:
            log(a.log, "stop: until reached")
            break
        if phase == "reflect":
            rc, out = run([PY, "-X", "utf8", os.path.join(HERE, "evolve_citizen.py"),
                           "--reflect", "--via", "BigLife-NightReflect"], timeout=300)
            m = OK_RE.search(out)
            tried += 1
            if m:
                done += 1
                streak = 0
                if done % 25 == 0:
                    log(a.log, "ok=%d tried=%d elapsed=%dm" % (done, tried, int((time.time() - t0) / 60)))
                continue
            # 没出 OK：区分「没候选了」与「暂时失败」
            streak += 1
            fails += 1
            if NO_CAND_RE.search(out) and streak >= 3:
                log(a.log, "reflect dry (%d): switching to meet/pool" % streak)
                phase = "sched"
                streak = 0
                continue
            if streak >= 12:
                log(a.log, "stop: %d consecutive failures; tail=%s"
                    % (streak, " ".join(out.split())[-200:]))
                break
            time.sleep(min(30, 3 * streak))
            continue
        # phase == sched: 相遇/池轮，由 work_scheduler 自己按配额收口
        rc, out = run([PY, "-X", "utf8", os.path.join(HERE, "work_scheduler.py"),
                       "--run-next", "--skip-rings"], timeout=2000)
        head = " ".join(out.split())[-220:]
        log(a.log, "sched rc=%d %s" % (rc, head))
        if "NO-WORK" in out:
            log(a.log, "stop: all faces exhausted")
            break
        if rc != 0:
            streak += 1
            if streak >= 6:
                log(a.log, "stop: sched failing x%d" % streak)
                break
            time.sleep(20)
        else:
            streak = 0
            done += 1

    log(a.log, "=== night done: ok=%d tried=%d fails=%d in %dm ==="
        % (done, tried, fails, int((time.time() - t0) / 60)))
    print("NIGHT ok=%d tried=%d fails=%d" % (done, tried, fails))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
