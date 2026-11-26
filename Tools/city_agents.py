# -*- coding: utf-8 -*-
"""city_agents.py — 居民在城市里的行动闭环（位置 → 决策 → 行动 → 相遇 → 记忆）。

为什么要有这一支：现在的居民只有"独白"（一天一条年轮文本），城市里的形象是
站着不动的贴纸。真正的智能体行为需要四件事同时成立：
  ① 有一个可变的**世界状态**（我在哪、那儿有谁、那儿发生了什么）
  ② 每一拍做一次**决策**（不是随机飘，而是由职业/关系/当前处境约束）
  ③ 行动产生**可验证的副作用**（换地点、与某人相遇、留下事件）
  ④ 副作用回灌**记忆/关系**，影响下一拍与下一天

本支只做"位置层"：地点是字符串（城市侧自己映射到 3D 坐标，见 CITY-AGENT-BRIDGE），
所以 BigLife 不需要知道几何，CityWeb 不需要知道语义。

判据纪律：
  - 全程确定性（hash(cid|day|turn)），同一天重跑逐字一致 —— 否则动画会跳、闸会飘；
  - 相遇必须双向（同一拍同一地点），单方记录视为 bug，--check 会抓；
  - 关系只从卡面 `**关系**` 块里取真实邻居，不凭空造人（造人就等于编造人设）。

用法：
  python -X utf8 Tools/city_agents.py --day 2026-11-26            # 跑一天 8 拍
  python -X utf8 Tools/city_agents.py --day 2026-11-26 --check    # 双跑一致性 + 不变量
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(CO, "census", "registry")
STATE = os.path.join(CO, "state")
AGDIR = os.path.join(STATE, "agents")
FV_OUT = os.environ.get("FV_AGENT_OUT") or r"D:\FluxGroup\gaming\FluxVerse\world-public"

# 每个子区的 4 个常去地点 + 全城广场。地点=行为层的空间键，几何由城市侧映射。
DISTRICT_PLACES = {
    "GM": ("自家摊", "料市", "街口", "茶铺"),
    "MD": ("工位", "料市", "门口", "茶铺"),
    "QT": ("巡边站", "机房", "街口", "茶铺"),
    "OR": ("工作间", "料市", "街口", "茶铺"),
    "NS": ("铺面", "灶间", "街口", "茶铺"),
    "RV": ("摊位", "码头", "街口", "茶铺"),
    "anchors": ("厅里", "档案间", "街口", "茶铺"),
}
PLAZA = ("广场",)

# 地点名表=底座席唯一写入（cph4/city-foundation/places.json）。这里读它，
# 读不到才用内置表——两边各存一份必然漂移（判据同源律）。
PLACES_JSON = os.path.join(os.path.dirname(os.path.dirname(CO)),
                           "cph4", "city-foundation", "places.json")


def _load_places():
    try:
        j = json.load(io.open(PLACES_JSON, encoding="utf-8"))
        return (dict(j.get("districts") or {}), tuple(j.get("plaza") or PLAZA),
                tuple(j.get("fallback") or ("街口", "料市", "茶铺", "家门口")))
    except (OSError, ValueError):
        return dict(DISTRICT_PLACES), PLAZA, ("街口", "料市", "茶铺", "家门口")


_DISTRICTS, _PLAZA, _FALLBACK = _load_places()

# 职业 → 动作词表（只按职业关键词分类，不新造人设事实）
ROLE_VERBS = (
    (("巡林", "巡边", "巡"), ("巡边", "查线", "回站")),
    (("摊", "市", "贩", "卖"), ("出摊", "补货", "看摊")),
    (("木", "匠", "工", "修"), ("做工", "修件", "下料")),
    (("厨", "灶", "食", "面"), ("开火", "备料", "收灶")),
    (("账", "税", "算", "金", "quant", "核算"), ("对账", "核数", "记账")),
    (("林", "园", "种"), ("浇水", "清枝", "巡园")),
)


def h(*parts):
    return int(hashlib.md5("|".join(parts).encode("utf-8")).hexdigest()[:8], 16)


def places_for(district):
    # 未登记的子区（桥里有、卡面缺失的居民可能 district 为空）也要有 4 个常去地，
    # 否则下面的下标会越界（实测 IndexError：只回 3 个地点时 ps[3] 炸）。
    base = _DISTRICTS.get(district) or _FALLBACK
    return tuple(base) + _PLAZA


def verbs_for(prof):
    p = prof or ""
    for keys, verbs in ROLE_VERBS:
        if any(k in p for k in keys):
            return verbs
    return ("干活", "清点", "收尾")


def read_card(path):
    """卡面真格式：`# C-02503 · 盛星野` + `**职业** 防火墙巡林员：…` + `**关系** …`。"""
    t = io.open(path, encoding="utf-8", errors="replace").read()
    name = ""
    m = re.search(r"^#\s*C-\d{5}\s*·\s*(.+?)\s*$", t, re.M)
    if m:
        name = m.group(1).strip()
    prof = ""
    m = re.search(r"^\*\*职业\*\*\s*(.+)$", t, re.M)
    if m:
        prof = re.split(r"[：:（(]", m.group(1).strip())[0].strip()
    rel = ""
    i = t.find("**关系**")
    if i >= 0:
        rel = t[i + len("**关系**"):].split("\n")[0].strip()
    return name, prof, rel


def load_agents(scope, bridge_slots):
    """bridge 档 = 挂牌居民 + 他们卡面里真实存在的邻居（一跳）。

    为什么要带上邻居：相遇必须发生在两个人之间，只跑 32 个挂牌居民时，他们卡面里
    的邻居大多不在集合内，于是永远见不到面（实测 meets=0）。带上邻居后相遇才是
    真实关系面驱动，而不是随机配对人。

    挂牌但**卡面缺失**的居民（实测 C-00001：桥名册里有、census 里没有）用桥自身的
    字段补进集合——数据来自桥，不算编造；否则契约闸会一直红（slot-not-in-agents）。
    """
    allc = {}
    for dp, _, fs in os.walk(REG):
        d = os.path.basename(dp)
        for f in fs:
            if not (f.startswith("C-") and f.endswith(".md")):
                continue
            cid = f[:-3]
            name, prof, rel = read_card(os.path.join(dp, f))
            if not name:
                continue
            mates = [m for m in re.findall(r"C-\d{5}", rel) if m != cid]
            allc[cid] = {"id": cid, "name": name, "prof": prof, "district": d,
                         "mates": mates}
    if scope == "all":
        return allc
    bridge_ids = set(bridge_slots)
    keep = set(bridge_ids)
    for cid in list(bridge_ids):
        ag = allc.get(cid)
        if ag:
            keep.update(m for m in ag["mates"] if m in allc)
    out = {k: v for k, v in allc.items() if k in keep}
    for cid in bridge_ids:
        if cid in out:
            continue
        s = bridge_slots.get(cid) or {}
        out[cid] = {"id": cid, "name": s.get("name") or cid,
                    "prof": s.get("profession") or "", "district": s.get("district") or "",
                    "mates": []}
    return out


def decide(ag, day, turn, occupancy):
    """一拍决策：返回 (place, act, label, with_id)。

    注意：这里**不决定相遇**。相遇是落位之后由同地点共现判定的（见 simulate），
    否则"我走到他刚才在的地方"会被误记成见了面。
    """
    cid = ag["id"]
    ps = places_for(ag["district"])
    home = ps[0]
    n = h(cid, day, str(turn))

    # ① 开工拍：第 0/3 拍固定回常去地，保证有"上班"这个骨架
    if turn % 4 in (0, 3):
        v = verbs_for(ag["prof"])
        return home, "work", v[n % len(v)], ""

    # ② 去找真实邻居：去他的常去地（在不在那儿要看落位，不预设）
    if ag["mates"] and n % 4 == 1:
        tgt = ag["mates"][n % len(ag["mates"])]
        their = occupancy.get(tgt)
        dst = their["home"] if isinstance(their, dict) else ps[1]
        return dst, "seek", "找", tgt

    # ③ 一般移动
    if n % 5 == 0:
        return PLAZA[0], "rest", "歇脚", ""
    v = verbs_for(ag["prof"])
    return ps[1 + (n >> 3) % 3], "move", v[(n >> 6) % len(v)], ""


def simulate(agents, day, turns):
    order = sorted(agents)
    home = {cid: {"home": places_for(agents[cid]["district"])[0]} for cid in order}
    pos = {cid: home[cid]["home"] for cid in order}
    events, timeline = [], []
    for turn in range(turns):
        snap = {}
        for cid in order:
            place, act, label, with_id = decide(agents[cid], day, turn,
                                                {k: home[k] for k in home})
            pos[cid] = place
            snap[cid] = {"place": place, "act": act, "label": label, "with": ""}
        # 落位后判相遇：同地点 >=2 人，按关系面决定"搭不搭话"。
        # 同处一地 ≠ 见了面：93 人挤 15 个地点时，若不设门槛会变成人人每拍都在相遇
        # （实测 352 次/8 拍）。真邻居（卡面关系块互指）才大概率搭话，陌生人极低。
        spots = {}
        for cid in order:
            spots.setdefault(snap[cid]["place"], []).append(cid)
        paired = set()
        meets = 0
        for place, group in sorted(spots.items()):
            if len(group) < 2:
                continue
            group = sorted(group, key=lambda c: h(c, day, str(turn), "meet"))
            i = 0
            while i + 1 < len(group):
                a, b = group[i], group[i + 1]
                i += 2
                if a in paired or b in paired:
                    continue
                mates = b in agents[a]["mates"] or a in agents[b]["mates"]
                pct = h(a, b, day, str(turn), "engage") % 100
                if pct >= (85 if mates else 3):
                    continue
                paired.add(a)
                paired.add(b)
                snap[a]["with"], snap[b]["with"] = b, a
                events.append({"turn": turn, "type": "MEET", "a": a, "b": b,
                               "place": place, "mates": bool(mates)})
                meets += 1
        for cid in order:
            s = snap[cid]
            if not s["with"]:
                events.append({"turn": turn, "type": "ACT", "id": cid,
                               "place": s["place"], "act": s["act"],
                               "label": s["label"]})
        timeline.append({"turn": turn, "agents": snap})
    return {"day": day, "turns": turns, "timeline": timeline, "events": events}


def check(sim, agents):
    """不变量：相遇互指、地点合法、每人每拍都有位置。

    相遇只写一条规范化记录（a<b），所以"双向"要查两个人的 with 字段互指，
    而不是查两条事件——查两条会永远 FAIL，那是判据写错不是数据错（2026-11-26 实锚）。
    """
    bad = []
    seen_pairs = set()
    for e in sim["events"]:
        if e["type"] != "MEET":
            continue
        t, a, b = e["turn"], e["a"], e["b"]
        key = (t, min(a, b), max(a, b))
        if key in seen_pairs:
            bad.append("同拍同对重复记录 %s<->%s @turn%d" % (a, b, t))
        seen_pairs.add(key)
        snap = sim["timeline"][t]["agents"]
        if snap.get(a, {}).get("with") != b or snap.get(b, {}).get("with") != a:
            bad.append("meet 未互指 %s<->%s @turn%d" % (a, b, t))
        if snap.get(a, {}).get("place") != snap.get(b, {}).get("place"):
            bad.append("meet 不同地点 %s<->%s @turn%d" % (a, b, t))
    # 地点合法（与 places.json 同源）
    legal = {p for ps in _DISTRICTS.values() for p in ps} | set(_PLAZA) | set(_FALLBACK)
    for snap in sim["timeline"]:
        for cid, s in snap["agents"].items():
            if s["place"] not in legal:
                bad.append("非法地点 %s:%s" % (cid, s["place"]))
    # 覆盖：每个 agent 每拍都有记录
    for snap in sim["timeline"]:
        if set(snap["agents"]) != set(agents):
            bad.append("拍 %d 缺人" % snap["turn"])
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", default=None)
    ap.add_argument("--turns", type=int, default=8)
    ap.add_argument("--scope", choices=("bridge", "all"), default="bridge")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    day = a.day or __import__("datetime").date.today().isoformat()

    bridge_slots = {}
    bp = os.path.join(FV_OUT, "city-bridge.json")
    if os.path.exists(bp):
        j = json.load(io.open(bp, encoding="utf-8"))
        bridge_slots = {s["id"]: s for s in (j.get("slots") or []) if s.get("id")}

    agents = load_agents(a.scope, bridge_slots)
    if not agents:
        print("no agents (bridge slots empty?)")
        return 1
    sim = simulate(agents, day, a.turns)
    bad = check(sim, agents)
    print("agents=%d turns=%d events=%d meets=%d"
          % (len(agents), a.turns, len(sim["events"]),
             sum(1 for e in sim["events"] if e["type"] == "MEET")))

    if a.check:
        sim2 = simulate(agents, day, a.turns)
        if json.dumps(sim, ensure_ascii=False, sort_keys=True) != \
           json.dumps(sim2, ensure_ascii=False, sort_keys=True):
            bad.append("双跑不一致（确定性被破坏）")
        print("check:", "PASS" if not bad else "FAIL")
        for b in bad[:6]:
            print("  -", b)
        if bad:
            return 1

    os.makedirs(AGDIR, exist_ok=True)
    out = {"protocol": "biglife-agent-loop-v1", "day": day, "turns": a.turns,
           "agents": {k: {"name": v["name"], "district": v["district"],
                          "prof": v["prof"]} for k, v in agents.items()},
           "timeline": sim["timeline"], "events": sim["events"]}
    p = os.path.join(AGDIR, "agent-loop-%s.json" % day)
    io.open(p, "w", encoding="utf-8", newline="\n").write(
        json.dumps(out, ensure_ascii=False, indent=1))

    # 相遇台账（2026-11-26 记忆闭环的输入面）：一条相遇 -> 两行，各自视角。
    # 年轮提示词读它，才有机会写出"今天碰到过谁"；不写就是记忆环断的。
    ep = os.path.join(AGDIR, "encounters-%s.jsonl" % day)
    lines = []
    for e in sim["events"]:
        if e["type"] != "MEET":
            continue
        a_id, b_id = e["a"], e["b"]
        for me, other in ((a_id, b_id), (b_id, a_id)):
            snap = sim["timeline"][e["turn"]]["agents"][other]
            lines.append(json.dumps({
                "day": day, "turn": e["turn"], "cid": me, "other": other,
                "other_name": (agents.get(other) or {}).get("name") or other,
                "place": e["place"], "other_act": snap.get("label") or "",
                "mates": bool(e.get("mates")),
            }, ensure_ascii=False))
    io.open(ep, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + ("\n" if lines else ""))
    print("encounters: %d 行 -> %s" % (len(lines), os.path.basename(ep)))

    # 城市侧消费件（城市只读；缺目录则不写，不影响 BigLife 自身）
    if os.path.isdir(FV_OUT):
        q = os.path.join(FV_OUT, "agent-loop.json")
        io.open(q, "w", encoding="utf-8", newline="\n").write(
            json.dumps(out, ensure_ascii=False, indent=1))
        print("from", len(agents), "agents; wrote", q)
    print("wrote", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
