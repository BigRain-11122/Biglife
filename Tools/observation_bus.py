# -*- coding: utf-8 -*-
"""observation_bus.py — 居民之间的「看见」通道（互相互动的读取面）。

为什么要有它（CEO 2026-11-25「居民智能体也要能互相交互」）：
  现在每个居民的年轮是**只对自己说话**——同一条街上谁做了什么，别人看不见。
  城市看起来像一万人各自写日记，不像一座城。真正的互动不是「关系字段里写着棋友」，
  而是**我今天做的事，明天被同街区的人看见、记住、并且引用**。

设计（刻意做小）：
  - 写入：每条落环后追加一行 `{ts, day, cid, zone, text}`（原子追加，一个文件）。
  - 读取：按**同城区 + 近 N 天 + 排除自己**取样，用 `hash(cid+day)` 定序，
    所以同一个居民当天多次重生成，看到的街上事是**同一批**（否则重生成会漂移）。
  - 措辞：可选，不是必答。2026-11-23 的教训是「必须写没办成的事」把成功率打到
    18%——这里只在提示词里给素材，不给强制要求，闸的面一个字不动。

用法：
  python -X utf8 Tools/observation_bus.py --stats
  python -X utf8 Tools/observation_bus.py --block C-00010
"""
import argparse
import datetime
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
BUS = os.path.join(CO, "state", "observations.jsonl")
LOOKBACK_DAYS = 3
MAX_ITEMS = 2
MAX_CHARS = 46


def _day(ts):
    return (ts or "")[:10]


def append(cid, zone, text, day=None, path=None):
    """追加一条观察。失败不抛（观察面绝不能阻断产线）。"""
    path = path or BUS
    if not cid or not (text or "").strip():
        return False
    rec = {"ts": datetime.datetime.now().isoformat(timespec="seconds"),
           "day": day or datetime.date.today().isoformat(),
           "cid": cid, "zone": (zone or "").strip(), "text": text.strip()[:120]}
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return True
    except OSError:
        return False


def load(path=None, days=LOOKBACK_DAYS, today=None):
    """读近 N 天的观察（含今天）。坏行跳过，绝不因一行坏数据停线。"""
    path = path or BUS
    today = today or datetime.date.today()
    lo = (today - datetime.timedelta(days=max(0, days - 1))).isoformat()
    out = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if _day(r.get("day")) >= lo and r.get("cid"):
                    out.append(r)
    except OSError:
        return []
    return out


def sample(cid, zone, pool, k=MAX_ITEMS):
    """确定性取样：同一 (cid, 当天) 永远取同一批，重生成不漂移。"""
    if not zone or not pool:
        return []
    same = [r for r in pool if (r.get("zone") or "") == zone and r.get("cid") != cid]
    if not same:
        return []
    same.sort(key=lambda r: (r.get("day") or "", r.get("cid") or ""))
    seed = int(hashlib.md5(("obs|%s|%s" % (cid, datetime.date.today().isoformat()))
                           .encode("utf-8")).hexdigest()[:8], 16)
    start = seed % len(same)
    picked = []
    for i in range(len(same)):
        r = same[(start + i) % len(same)]
        if r["text"] not in {p["text"] for p in picked}:
            picked.append(r)
        if len(picked) >= k:
            break
    return picked


def block_for(cid, zone, path=None, today=None):
    """给提示词用的「街上看见」块。无同街区素材 -> ""（零漂移）。"""
    picked = sample(cid, zone, load(path, today=today))
    if not picked:
        return ""
    lines = []
    for r in picked:
        t = r["text"]
        if len(t) > MAX_CHARS:
            t = t[:MAX_CHARS].rstrip("，；、")
        name = r.get("cid") or "街坊"
        lines.append("  · %s：%s" % (name, t))
    return ("【街上看见】同一条街这两天有人做过这些事（**可以挑一件写进去，也可以不写**；"
            "要写就必须逐字引用其中的具体动作或物件，不许改写、不许安到别人头上、"
            "也不许写成你在替他们做事）：\n" + "\n".join(lines) + "\n")


def stats(path=None):
    pool = load(path, days=3650)
    by_zone, by_day = {}, {}
    for r in pool:
        by_zone[r.get("zone") or "?"] = by_zone.get(r.get("zone") or "?", 0) + 1
        by_day[_day(r.get("day"))] = by_day.get(_day(r.get("day")), 0) + 1
    print("观察总数 %d   城区 %d 个" % (len(pool), len(by_zone)))
    for z, n in sorted(by_zone.items(), key=lambda kv: -kv[1])[:8]:
        print("  %-14s %5d" % (z, n))
    print("最近 5 天：")
    for d in sorted(by_day, reverse=True)[:5]:
        print("  %s  %d" % (d, by_day[d]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--block")
    ap.add_argument("--zone", default="")
    ap.add_argument("--path", default=None)
    a = ap.parse_args()
    if a.block:
        print(block_for(a.block, a.zone, a.path) or "（同街区近 3 天无观察）")
        return 0
    stats(a.path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
