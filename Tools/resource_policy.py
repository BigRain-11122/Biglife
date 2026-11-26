# -*- coding: utf-8 -*-
"""resource_policy.py — 按 CEO 授权决定占多少算力。

CEO 2026-11-20：「节假日和周末你可以全天占用，工作日晚上」+「我说下班了你就可以
全面满负荷」。三条规则按优先级：

1. **手动满负荷开关**（最高优先）：state/full-load.flag 里写一个到期时间
   （ISO 时间）。CEO 说「我下班了」时由会话写入「次日 09:00」，期间一律 full；
   说「我要工作/我要打游戏」时删掉该文件立即降档。
2. 节假日（state/holidays.txt，一行一个 YYYY-MM-DD）→ full
3. 周末 → full；工作日 19:00–09:00 → full；工作日 09:00–19:00 → shared

档位返回 conc / 重写张数 / 重写分片数。
"""
from __future__ import annotations

import datetime
import os

CO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOLIDAYS = os.path.join(CO, "state", "holidays.txt")
OVERRIDE = os.path.join(CO, "state", "full-load.flag")

FULL = {"conc": 6, "rq_limit": 60, "rq_shards": 3}
# 2026-11-26 CEO「提高训练强度和频率」：夜窗 FULL 档 conc 6→8、重写额度 60→90。
# 依据：GPU 实测 99% util / 31% mem / 90W（算力远未喂饱，瓶颈是请求并发）；
# OLLAMA_NUM_PARALLEL=2 是单服务并行槽，8 段靠分片进程排队喂满。刹车仍是
# 四道资源保留闸（VRAM/内存/swap/CPU），撞闸 resource_policy 自动回落。
FULL_HIGH = {"conc": 8, "rq_limit": 90, "rq_shards": 4}
# 2026-11-23 CEO 更正：「不是只跑轻量——**只要不触发 swap 硬盘狂读，内存/GPU/CPU
# 留 10-20% 就好**」。所以真正的刹车不是时钟，是**资源保留量**：
#   VRAM  ≤85%（BIGLIFE_VRAM_LIMIT，留 ~1.8GB）
#   内存  可用 ≥15%            （resident_loop 的内存闸）
#   swap  Pages Output 中位数≈0（三采样，防瞬时尖峰误杀）
#    CPU   ≤85%（留给工作与游戏开发）
# 时间档只决定"同时跑几段"，不再决定"跑不跑"。
# 2026-11-26 实测（CEO「尽可能并行生成」）：白天 conc 2→4。
# 依据不是"想多占"，而是**GPU 在一轮里只有约 20% 时间在算**——每席的闸检查/写盘
# 阶段两条推理槽都空着。ollama 只有 2 个有效并行槽（实测 conc=3/4/8 墙钟正好是
# conc=1 的 2/3/4 倍 = 请求在排队），所以把并发提到 4 是**加深队列**去填这些空隙，
# 聚合解码仍在 100 tok/s 的显存带宽天花板上，不增加 GPU 功耗。
# 同形实测（2 子进程各 4 席 vs 4 子进程各 2 席，同样 8 席、8/8 落环）：
#   18.1s → 13.5s，单轮 1593 → 2133 条/小时。四道资源闸原样保留，撞闸自动回落。
SHARED = {"conc": 4, "rq_limit": 12, "rq_shards": 1}   # 白天：4 段、慢速重写



def _holidays():
    out = set()
    try:
        with open(HOLIDAYS, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if len(ln) >= 10:
                    out.add(ln[:10])
    except OSError:
        pass
    return out


def _override_active(now):
    """CEO 下班开关：文件存在且未过期 = 满负荷。"""
    if not os.path.exists(OVERRIDE):
        return False
    try:
        raw = open(OVERRIDE, encoding="utf-8").read().strip()
    except OSError:
        return True
    if not raw:
        return True
    try:
        return now < datetime.datetime.fromisoformat(raw)
    except ValueError:
        return True


def mode(now=None):
    now = now or datetime.datetime.now()
    if _override_active(now):
        return "full"
    if now.date().isoformat() in _holidays():
        return "full"
    if now.weekday() >= 5:
        return "full"
    return "full" if (now.hour >= 19 or now.hour < 9) else "shared"


def limits(now=None):
    if mode(now) == "full":
        return FULL_HIGH
    return SHARED


def set_offwork(until=None):
    """CEO 说「下班了」时调用：写入满负荷并返回到期时间。"""
    if until is None:
        n = datetime.datetime.now()
        d = n + datetime.timedelta(days=1)
        until = datetime.datetime(d.year, d.month, d.day, 9, 0)
        while until.weekday() >= 5:                       # 撞周末就顺延到周一 09:00
            until += datetime.timedelta(days=1)
            until = until.replace(hour=9, minute=0)
    os.makedirs(os.path.dirname(OVERRIDE), exist_ok=True)
    with open(OVERRIDE, "w", encoding="utf-8") as fh:
        fh.write(until.isoformat(timespec="minutes"))
    return until


def clear_offwork():
    try:
        os.remove(OVERRIDE)
    except OSError:
        pass


if __name__ == "__main__":
    print("mode=%s %s" % (mode(), limits()))
