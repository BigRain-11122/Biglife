# -*- coding: utf-8 -*-
"""viz_export.py — 硅基城市可视化数据导出器（闭环的「泵」侧）。

设计（CEO 2026-11-26 令「设计实际可以循环的，然后用 Three.js 做硅基城市」）：
  - **闭环数据面只有一个文件**：census/export/city-viz.json。
    产线每批年轮落盘 → 本工具聚合（街区计数 / 居民坐标 / 今日年轮 / 观察流边）→
    可视化端 fetch 同一文件。谁写谁读，单一事实源，没有第二套口径（判据同源律）。
  - 坐标：**确定性**——cid 哈希到街区内的稳定网格位（同一居民永远在同一栋楼），
    不随数据刷新漂移，否则镜头里的城市每分钟换位置。
  - 体量控制：飞线只保留最近 200 条观察边；年轮每街区抽 12 条，整包 < 1.5MB。

用法：python -X utf8 Tools/viz_export.py [--check]
回执挂进 work_scheduler：年轮面跑完自动重建（零人工）。
"""
import argparse
import datetime
import hashlib
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REG = os.path.join(CO, "census", "registry")
TODAY = os.path.join(CO, "census", "export", "today-rings.jsonl")
BUS = os.path.join(CO, "state", "observations.jsonl")
OUT = os.path.join(CO, "census", "export", "city-viz.json")

import observation_bus as ob  # noqa: E402
import evolve_citizen as ec   # noqa: E402 - 城区口径同源

# 街区布局（5 城区 7 子区）：圆环上的中心点，子区半径 22
ZONES = {
    ("gaming", "GM"): (-60, 0), ("gaming", "MD"): (-60, -60),
    ("quant", "QT"): (60, -20), ("quant", "OR"): (100, -70),
    ("social", "NS"): (60, 60), ("social", "RV"): (110, 40),
    ("meta", "anchors"): (0, 90),
}
ZONE_COLOR = {"gaming": 0xff8c5c, "quant": 0x4c9aff, "social": 0x9d7bff, "meta": 0xffd166}
RINGS_PER_ZONE = 12
MAX_FLIGHTS = 200


def _h(s):
    return int(hashlib.md5(s.encode("utf-8")).hexdigest()[:8], 16)


def _pos(cid, zone):
    """cid → 街区内稳定网格位（3 列螺旋网格，jitter 用哈希，永不漂移）。"""
    zc = ZONES.get(zone, (0, 0))
    k = _h("pos|" + cid)
    ring, idx = (k >> 9) % 6, k % 32
    rr = 6 + ring * 3.2
    ang = idx * (6.28318 / 32) + (k >> 4) % 10 * 0.06
    return (round(zc[0] + rr * __import__("math").cos(ang), 2),
            round(zc[0] * 0.0 + zc[1] + rr * __import__("math").sin(ang), 2),
            round(2.0 + (k % 7), 1))  # z 即楼高（2..9，视觉块感）


# 子区 → 城区（子区=registry 文件夹名，与 today-rings.district 同源——判据同源律：
# 不许从卡面再解析一份「城区」文本，两套口径必然漂移）
SUB2ZONE = {"GM": "gaming", "MD": "gaming", "QT": "quant", "OR": "quant",
            "NS": "social", "RV": "social", "anchors": "meta"}


def build():
    today = datetime.date.today().isoformat()
    rings = defaultdict(list)
    with open(TODAY, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("date") != today:
                continue
            sub = r.get("district") or "?"
            rings[(SUB2ZONE.get(sub, "meta"), sub)].append(r)

    blocks, lights, samples = [], [], []
    for (zone, sub), rows in sorted(rings.items()):
        zc = ZONES.get((zone, sub), (0, 0))
        blocks.append({"id": sub, "zone": zone, "x": zc[0], "y": zc[1],
                       "n": len(rows),
                       "color": ZONE_COLOR.get(zone, 0xcccccc)})
        for r in rows[:RINGS_PER_ZONE]:
            cid = r["cid"]
            lights.append({"cid": cid, "sub": sub, "pos": _pos(cid, (zone, sub))})
            samples.append({"cid": cid, "name": r.get("name"), "sub": sub,
                            "ring": (r.get("ring") or "")[:140]})
    # 全城居民位（含未写年轮的，用 registry 总集，保证城市是满的）
    # 子区 = registry 文件夹名（与 today-rings.district 同源），不再从卡面解析。
    lights_map = {l["cid"] for l in lights}
    n_extra = 0
    for sub_dir, _, fs in os.walk(REG):
        sub = os.path.basename(sub_dir)
        zone = SUB2ZONE.get(sub, "meta")
        for f in fs:
            if not (f.startswith("C-") and f.endswith(".md")):
                continue
            cid = f[:-3]
            if cid in lights_map:
                continue
            lights.append({"cid": cid, "sub": sub, "pos": _pos(cid, (zone, sub))})
            n_extra += 1

    # 飞线：**回执流的真实有向边**（A 的事被 B 引用 → A 指向 B 的传播弧）。
    # 2026-11-26 调研定谳：用 QuadraticBezier 起拱（three-globe Arcs 同款思路），
    # 数据更新带生灭动画即可，不需要引组件。无真实边的日子退化为观察流文本。
    flights = []
    pos_map = {l["cid"]: l["pos"] for l in lights}
    try:
        with open(os.path.join(CO, "state", "echo-feed.jsonl"), encoding="utf-8",
                  errors="replace") as f:
            for line in f:
                if len(flights) >= MAX_FLIGHTS:
                    break
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                a, b = pos_map.get(e.get("owner")), pos_map.get(e.get("by"))
                if a and b:
                    flights.append({"from": e.get("owner"), "to": e.get("by"),
                                    "day": e.get("day"), "frag": (e.get("frag") or "")[:40]})
    except OSError:
        pass
    # 观察流兜底（回执为空的日子，飞线用观察者自身，无向）
    if not flights:
        for r in ob.load(days=3):
            if r.get("cid") in pos_map and len(flights) < MAX_FLIGHTS:
                flights.append({"from": r.get("cid"), "to": None, "day": r.get("day"),
                                "frag": (r.get("text") or "")[:40]})

    payload = {
        "day": today,
        "updated": datetime.datetime.now().isoformat(timespec="seconds"),
        "zones": [{"zone": z, "color": c} for z, c in ZONE_COLOR.items()],
        "blocks": blocks, "lights": lights, "samples": samples,
        "flights": flights, "extra_citizens": n_extra,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    return payload


def _zone_of(cid):
    """观察总线口径的 zone（gaming/quant/...）。"""
    return (ob.load(days=1) and "") or ""


def _zone_pair(cid, text):
    """卡面 → (zone, sub)：用与产线同源的 citizen_zone。"""
    zone_full = ec.citizen_zone(text) or "meta"
    sub = _sub_of_card(text)
    zone = {"gaming": "gaming", "quant": "quant", "social": "social",
            "meta": "meta"}.get(zone_full, "meta")
    if (zone, sub) not in ZONES:
        sub = "anchors" if zone == "meta" else {"gaming": "GM", "quant": "QT",
                                                "social": "NS"}[zone]
    return zone, sub


def _sub_of_card(text):
    import re
    m = re.search(r"\*\*城区\*\*\s*([^\s｜\n]+)", text)
    return (m.group(1).strip() if m else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    p = build()
    if a.check:
        # 断言：坐标确定性（同 cid 两次构建位置一致）+ 单一输出文件存在
        p2 = build()
        a1 = {l["cid"]: l["pos"] for l in p["lights"]}
        ok = all(a1[l["cid"]] == l["pos"] for l in p2["lights"][:200])
        print("viz_check: determinism=%s blocks=%d lights=%d flights=%d size=%.0fKB"
              % (ok, len(p["blocks"]), len(p["lights"]), len(p["flights"]),
                 os.path.getsize(OUT) / 1024))
        return 0 if ok else 1
    print("city-viz.json: blocks=%d lights=%d(+%d) flights=%d samples=%d"
          % (len(p["blocks"]), len(p["lights"]), p["extra_citizens"],
             len(p["flights"]), len(p["samples"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
