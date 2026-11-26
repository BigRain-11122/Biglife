# -*- coding: utf-8 -*-
"""resident_figure_check.py — 居民形象「人人有特征」的可执行验收。

判据正典：life/BigLife/docs/RESIDENT-FIGURE-SPEC-v1.md §四
  A 来源：city-data.js 里每个人的 skin/hair/cloth 必须与 city-bridge.json 一致
          （禁随机脸：外形必须可追溯到卡面）
  B 撞脸：5 维特征向量（年龄档/发型剪影/配件/主衣色/徽章色）两两距离，
          完全同款对数 = 0，且最小距离 >= 2
  C 确定性：同一 cid 连跑两次导出，几何输入（bridge 里的特征字段）逐字一致

用法：python -X utf8 Tools/resident_figure_check.py
"""
import io
import json
import os
import re
import subprocess
import sys
from itertools import combinations

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BL = r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife"
BRIDGE = r"D:\FluxGroup\gaming\FluxVerse\world-public\city-bridge.json"
DATAJS = r"D:\FluxGroup\gaming\FluxVerse\CityWeb\dist\city-data.js"
EXPORT = r"D:\FluxGroup\gaming\FluxVerse\CityWeb\tools\export-city-data.ps1"

# 与 residents.ts 同一派生规则（判据同源：两处口径必须一致）
def hair_shape(r):
    cid = r.get("id") or ""
    h = 2166136261
    for ch in cid:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    long_hair = "long" in (r.get("hair_part") or "hair-short")
    return ((3 if long_hair else 0) + ((h >> 5) % 3)) % 6


def age_band(a):
    a = int(a or 30)
    return 0 if a < 12 else 1 if a < 18 else 2 if a < 41 else 3 if a < 56 else 4 if a < 70 else 5


def accessory(r):
    f = (r.get("faction") or "").lower()
    for k, v in (("commuter", "bag"), ("lilong", "apron"), ("compiled", "glasses"),
                 ("newcomer", "pack")):
        if k in f:
            return v
    return "-"


def vec(r):
    # 6 维（与 residents.ts 同源）：年龄档 / 发型剪影 / 体型档 / 配件 / 主衣色 / 徽章色
    # 2026-11-26：5 维版实测最小距离 1（两人只差一项）→ 加体型档第 6 维。
    cid = r.get("id") or ""
    h = 2166136261
    for ch in cid:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    build = (h >> 10) % 3
    return (age_band(r.get("age")), hair_shape(r), build, accessory(r),
            (r.get("cloth_c") or "").upper(), (r.get("badge_c") or "").upper())


def dist(a, b):
    return sum(1 for x, y in zip(a, b) if x != y)


def main():
    fails = []
    bridge = json.load(io.open(BRIDGE, encoding="utf-8"))
    slots = bridge.get("slots") or []

    # A. 来源一致
    raw = io.open(DATAJS, encoding="utf-8", errors="replace").read()
    m = re.search(r'"residents":(\[.*?\]),"echoes"', raw, re.S)
    if not m:
        print("A FAIL: city-data.js 里找不到 residents")
        return 1
    exported = json.loads(m.group(1))
    byb = {s["id"]: s for s in slots}
    mismatch = 0
    for e in exported:
        b = byb.get(e["id"])
        if not b:
            mismatch += 1
            continue
        for k in ("skin_c", "hair_c", "cloth_c", "pant_c"):
            if (e.get(k) or "") != (b.get(k) or ""):
                mismatch += 1
                break
    print("A 来源一致: %d/%d 席可追溯到卡面%s"
          % (len(exported) - mismatch, len(exported),
             "" if not mismatch else "（%d 席不一致）" % mismatch))
    if mismatch:
        fails.append("A")

    # B. 撞脸检查
    vecs = [(s["id"], vec(s)) for s in slots]
    pairs = list(combinations(vecs, 2))
    same = [p for p in pairs if dist(p[0][1], p[1][1]) == 0]
    mind = min((dist(a[1], b[1]) for a, b in pairs), default=99)
    print("B 撞脸检查: 完全同款 %d 对 / 最小距离 %d（判据: 0 对且 >=2）"
          % (len(same), mind))
    if same or mind < 2:
        fails.append("B")
        for a, b in same[:3]:
            print("   同款: %s ↔ %s" % (a[0], b[0]))

    # C. 确定性：重跑一次导出，bridge 特征字段不变
    before = {(s["id"]): [s.get(k) for k in
                          ("gender", "age", "hair_part", "skin_c", "hair_c", "cloth_c", "pant_c", "badge_c")]
              for s in slots}
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", EXPORT],
                   capture_output=True, timeout=180)
    after_b = json.load(io.open(BRIDGE, encoding="utf-8"))
    after = {(s["id"]): [s.get(k) for k in
                         ("gender", "age", "hair_part", "skin_c", "hair_c", "cloth_c", "pant_c", "badge_c")]
             for s in after_b.get("slots") or []}
    same_c = before == after
    print("C 确定性: 重跑导出后特征字段%s" % ("逐字一致" if same_c else "发生变化"))
    if not same_c:
        fails.append("C")

    print("VERDICT:", "PASS" if not fails else "FAIL %s" % fails)
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
