# -*- coding: utf-8 -*-
"""echo_feed.py — 回执式记忆：B 引用了 A，A 下次能看到「我那天做的事被谁提了」。

T-20261126-04（CEO 2026-11-25「往更智能化的方向」+「居民智能体也要能互相交互」）。
观察总线已实现「看见」（A 写的事 → B 引用）；缺的是**回执**——A 自己永远不知道
自己被谁提过，交互是单向的，关系没有来回。

设计（刻意做小、零漂移优先）：
  - 扫描：近 N 天年轮里逐字引用了总线原句前 12 字的，算一条回执
    （与 interaction_audit 的「严格引用」同一判据——不许两套口径）。
  - 存储：state/echo-feed.jsonl，每行 {day, owner, by, frag}（谁的事被谁引用）。
  - 读取：按 owner 聚合，给提示词喂「你那天做的 X，被街坊 Y 提了一嘴」，
    hash(owner+day) 定序每 3 天喂一次（防复读闸），**可选不强制**（11-23 律）。
  - 失败一律零漂移：文件坏/模块缺 → "" → 提示词与旧版逐字相同。

用法：
  python -X utf8 Tools/echo_feed.py --scan          # 扫描并落回执
  python -X utf8 Tools/echo_feed.py --stats
  python -X utf8 Tools/echo_feed.py --block C-00010
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import observation_bus as ob  # noqa: E402
import evolve_citizen as ec   # noqa: E402 - 城区口径必须同源（判据同源律）

REG = os.path.join(CO, "census", "registry")
ECHO = os.path.join(CO, "state", "echo-feed.jsonl")
LOOKBACK_DAYS = 3
FRAG = 12
FEED_EVERY = 3

D = re.compile(r"^- (\d{4}-\d{2}-\d{2}) ")
RING_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) \u300c(.*)\u300d \[\u951a\]", re.M)


def _rings(days, today=None):
    today = today or datetime.date.today()
    lo = (today - datetime.timedelta(days=max(0, days - 1))).isoformat()
    out = []
    for root, _, fs in os.walk(REG):
        for f in fs:
            if not (f.startswith("C-") and f.endswith(".md")):
                continue
            try:
                t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read()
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
            zone = ec.citizen_zone(t)
            for line in rest[:end].splitlines():
                m = D.match(line)
                if not m or m.group(1) < lo:
                    continue
                seg = line[m.end():]
                if "」 [锚]" in seg:
                    seg = seg[:seg.index("」 [锚]")]
                out.append((f[:-3], zone, m.group(1), seg.lstrip("\u300c")))
    return out


def scan(days=LOOKBACK_DAYS, path=None, today=None):
    """扫出所有回执：谁的原句被谁引用。与 interaction_audit 严格引用同判据。"""
    path = path or ECHO
    bus_by_zone = defaultdict(list)
    for r in ob.load(days=days, today=today):
        bus_by_zone[(r.get("zone") or "").strip()].append(r)
    echoes = []
    for cid, zone, day, txt in _rings(days, today):
        for r in bus_by_zone.get(zone, ()):
            src = r.get("cid")
            frag = (r.get("text") or "")[:FRAG]
            if src == cid or len(frag) < 8:
                continue
            if frag in txt:
                echoes.append({"day": day, "owner": src, "by": cid, "frag": frag})
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for e in echoes:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return echoes


def load(path=None):
    path = path or ECHO
    out = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        return []
    return out


def _h(s):
    return int(hashlib.md5(s.encode("utf-8")).hexdigest()[:8], 16)


def block_for(cid, path=None, today=None):
    """给被引用者的提示词块。无回执/未到喂日 -> ""（零漂移）。"""
    today = today or datetime.date.today().isoformat()
    mine = [e for e in load(path) if e.get("owner") == cid and e.get("by")]
    if not mine:
        return ""
    if _h("echo|%s|%s" % (cid, today)) % FEED_EVERY != 0:
        return ""
    lines = []
    seen = set()
    for e in mine[:4]:
        key = (e.get("by"), e.get("frag"))
        if key in seen:
            continue
        seen.add(key)
        # 2026-11-25 首跑实锚：总线 frag 是**引用者的年轮正文**（含「我把/案头那」
        # 这类第一人称），直接写「你做的『我把…』」语义错位。回执只保留**动作与
        # 物件**（去掉引号里的主语开头），并一律以「ta 写到你」落句。
        frag = (e.get("frag") or "")[:12]
        lines.append("  · %s 的年轮里写到你（「%s…」）" % (e.get("by"), frag))
    if not lines:
        return ""
    return ("【有人提起你】前几天的事，街坊里有人在年轮里提到过与你相关的情形（**可以顺势回应，"
            "也可以不写**；不许编造对方说了什么原话，不许写成你们已经约好什么事；若要回应，"
            "只许写你自己此刻手上的反应——收摊时多留了一份、把那件东西又擦了一遍，这类）：\n"
            + "\n".join(lines) + "\n")


def stats(path=None):
    es = load(path)
    by_owner = defaultdict(set)
    for e in es:
        by_owner[e.get("owner")].add(e.get("by"))
    print("回执总数 %d 条 / 被提及的居民 %d 人" % (len(es), len(by_owner)))
    top = sorted(by_owner.items(), key=lambda kv: -len(kv[1]))[:8]
    for o, by in top:
        print("  %-10s 被 %d 位街坊提过" % (o, len(by)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--days", type=int, default=LOOKBACK_DAYS)
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--block")
    ap.add_argument("--path", default=None)
    a = ap.parse_args()
    if a.scan:
        es = scan(a.days, a.path)
        print("扫描完成：回执 %d 条 -> %s" % (len(es), a.path or ECHO))
        return 0
    if a.stats:
        stats(a.path)
        return 0
    if a.block:
        print(block_for(a.block, a.path) or "（无回执 / 未到喂日）")
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
