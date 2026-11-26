# -*- coding: utf-8 -*-
"""city_bridge_export.py — BigLife ⇄ 硅基城市 的桥（BigLife 侧导出面）。

正身契约=集团级 `cph4/city-foundation.md`（共用技术底座 v1）：一个字段只有一个
写入者，本文件是「挂牌席名册 + 年轮摘要 + 外观 + 行为层」的唯一写入者；城市侧
（FluxVerse/CityWeb）只读、只负责把 place 映射成 3D 坐标。

设计：
  - 名册=residents-street.json 的 32 席（id 固定；Unity City3D 退役后这份名册是
    仅存的资产，未被 retire 提交删除）。
  - 每个 id 导出：今日年轮 1 条 + 观察流传播边 + 目标真实进度 + 外观六 hex
    + 行为层 place/act/act_label/with（来自 Tools/city_agents.py 的行动闭环）。
  - 判据同源律：年轮/观察/目标全部复用既有唯一权威实现，本文件不自带第二套解析。
  - 挂进 pump 收尾面（city_agents 之后、viz_export 同批），零人工触发。

用法：python -X utf8 Tools/city_bridge_export.py [--check]
"""
import argparse
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import goals as gl  # noqa: E402
import evolve_citizen as ec  # noqa: E402

# 2026-11-26：Unity City3D 已退役（FluxVerse 0f1490e4），桥数据宿主迁至
# world-public/（verify 门后晋升面同族）；32 席名册仍读旧工程的 git 落盘件
# （residents-street.json 未被 retire 提交删除，是仅存的资产）。CityWeb 的
# export-city-data.ps1 从这里读。
FV = r"D:\FluxGroup\gaming\FluxVerse"
STREET = os.path.join(FV, "world-public", "residents-street.json")
OUT = os.path.join(FV, "world-public", "city-bridge.json")
VIZ = os.path.join(CO, "census", "export", "city-viz.json")
ECHO = os.path.join(CO, "state", "echo-feed.jsonl")
REG = os.path.join(CO, "census", "registry")
MAX_ECHO = 20


def _rings_by_cid(ids):
    """今日年轮按 id 直读卡面（唯一权威=_ring_block 判据）。

    2026-11-26 首跑实锚：city-viz.samples 只抽 84 条（12×7 街区），
    32 席街面 id 大多不在其中 → rings=0 假空。年轮必须按 id 回源，
    不能用可视化抽样面（抽样面≠全集，判据同源律的又一面）。
    """
    today = datetime.date.today().isoformat()
    out = {}
    for cid in ids:
        p = ec.find_card(cid)
        if not p:
            continue
        try:
            t = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        i = t.find("**年轮**")
        if i < 0:
            continue
        rest = t[i + len("**年轮**"):]
        end = len(rest)
        for s in ("**进化**", "**反思**", "**溯源**"):
            k = rest.find(s)
            if 0 <= k < end:
                end = k
        for line in rest[:end].splitlines():
            m = re.match(r"- %s \u300c(.*)\u300d \[\u951a\]" % re.escape(today), line)
            if m:
                out[cid] = m.group(1)
                break
    return out


def _district_of(cid):
    """居民子区 = registry 文件夹名（GM/QT/MD/NS/OR/RV/anchors）。

    2026-11-26 实锚：观察流边遍布全城 1 万人，32 席挂牌里两头恰好在名单中的
    极少 → CityWeb 画不出弧（arcs=0）。补 district 后可视化可退化画「城区→
    城区」传播弧——语义仍真（GAME 城的事传到 QUANT 城），且不依赖挂牌与否。
    判据同源：文件夹名与 today-rings.district 同一来源。
    """
    p = ec.find_card(cid) if cid else None
    return os.path.basename(os.path.dirname(p)) if p else ""


def _echo_edges():
    out = []
    try:
        with open(ECHO, encoding="utf-8", errors="replace") as f:
            for line in f:
                if len(out) >= MAX_ECHO:
                    break
                line = line.strip()
                if not line:
                    continue
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                owner, by = e.get("owner"), e.get("by")
                out.append({"owner": owner, "by": by,
                            "owner_d": _district_of(owner),
                            "by_d": _district_of(by),
                            "day": e.get("day"), "frag": (e.get("frag") or "")[:40]})
    except OSError:
        pass
    return out


def _card_text(cid):
    p = ec.find_card(cid)
    if not p:
        return ""
    try:
        return open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def _goal_progress(cid):
    if not gl.is_pilot(cid):
        return None
    today = datetime.date.today()
    g = gl.goal_of(cid, today.strftime("%Y-%m"), today.day)
    if not g:
        return None
    k, total = gl.progress_of(cid, today.strftime("%Y-%m"), _card_text(cid),
                              g["steps_total"])
    return {"token": g["goal_token"], "done": k, "total": total}


def _agents_now(fv_dir):
    """读 city_agents.py 产出的行动闭环，取最后一拍的位置/动作。

    缺失 -> {} —— 桥数据字节不变（零漂移律：城市侧读不到就不画行为层，
    绝不拿占位动作冒充"居民在动"）。
    """
    p = os.path.join(fv_dir, "agent-loop.json")
    try:
        j = json.load(open(p, encoding="utf-8"))
        tl = j.get("timeline") or []
        if not tl:
            return {}, int(j.get("turns") or 0)
        last = tl[-1].get("agents") or {}
        return last, int(j.get("turns") or 0)
    except (OSError, ValueError):
        return {}, 0


def build():
    street = json.load(open(STREET, encoding="utf-8"))
    ids = [s.get("id") for s in street.get("slots", [])]
    rings = _rings_by_cid(ids)
    echoes = _echo_edges()
    now_place, turns = _agents_now(os.path.dirname(OUT))
    slots = []
    for s in street.get("slots", []):
        cid = s.get("id")
        a = now_place.get(cid) or {}
        slots.append({
            "slot": s.get("slot"), "id": cid, "name": s.get("name"),
            "district": s.get("district"), "profession": s.get("profession"),
            "ring": rings.get(cid, "")[:160],
            "goal": _goal_progress(cid),
            # 2026-11-26：行为层（位置/动作/同伴）来自 city_agents.py 的行动闭环。
            # 城市侧只负责把 place 映射成 3D 坐标——语义在 BigLife，几何在 CityWeb。
            "place": a.get("place") or "",
            "act": a.get("act") or "",
            "act_label": a.get("label") or "",
            "with": a.get("with") or "",
            # 2026-11-26 CEO「居民形象加入 three.js 生成，每个人都要有自己的特征」：
            # 外形特征**全部来自卡面契约**（街面名册的六 hex 换装位 + 性别/年龄/
            # 发型/瞳型），three.js 侧只按数据搭几何体，不做随机脸——随机脸等于
            # 没有特征（看一眼认不出是谁）。
            "gender": s.get("gender"), "age": s.get("age"),
            "hair_part": s.get("hairPart"), "eye_part": s.get("eyePart"),
            "skin_c": s.get("skinC"), "hair_c": s.get("hairC"),
            "cloth_c": s.get("clothC"), "pant_c": s.get("pantC"),
            "badge_c": s.get("badgeC"), "eye_c": s.get("eyeC"),
            "faction": s.get("faction"), "axis": s.get("axis"),
        })
    payload = {
        "protocol": "biglife-city-bridge/0.1",
        "day": datetime.date.today().isoformat(),
        "updated": datetime.datetime.now().isoformat(timespec="seconds"),
        "slots": slots,
        "echoes": echoes,
        "stats": {"ring_slots": sum(1 for x in slots if x["ring"]),
                  "goal_slots": sum(1 for x in slots if x["goal"]),
                  "echo_edges": len(echoes)},
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    return payload, street


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    payload, street = build()
    n = len(street.get("slots", []))
    ok_ids = all(x["id"] for x in payload["slots"])
    if a.check:
        ok = len(payload["slots"]) == n and ok_ids
        print("bridge_check: slots=%d/%d ids_ok=%s rings=%d goals=%d echoes=%d size=%.1fKB"
              % (len(payload["slots"]), n, ok_ids, payload["stats"]["ring_slots"],
                 payload["stats"]["goal_slots"], payload["stats"]["echo_edges"],
                 os.path.getsize(OUT) / 1024))
        return 0 if ok else 1
    print("city-bridge.json: slots=%d rings=%d goals=%d echoes=%d"
          % (len(payload["slots"]), payload["stats"]["ring_slots"],
             payload["stats"]["goal_slots"], payload["stats"]["echo_edges"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
