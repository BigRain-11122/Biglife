# -*- coding: utf-8 -*-
"""金标集构建 + 检测面 P/R 计算（把「我觉得」换成「标了才知道」）。

2026-11-25 CEO「用实际的测试去测，不要闭门造车」：
  检测词表一直是我自己挑的，没有任何一天用人工标注核对过。本工具做两件事：
    --build   按日期分层、种子固定地抽 N 条年轮，落 qa/gold-<day>.jsonl（含检测器判定）
    --score   读人工标注（labels.json），算四项的 precision / recall / F1

标注口径（每条只看年轮正文，不看卡面其它段）：
  fric = 今天有「事没顺/东西坏了/人添乱/活儿没办成」的具体交代（不是泛指「忙」）
  dlg  = 正文里出现**双方来回**的引号对白（单方一句话不算）
  thing= 出现一个可指认的具体物件（刀/秤/伞/钥匙…）
  rel  = 提到卡面【关系】段里那几个人之一

用法：
  python -X utf8 Tools/eval_gold.py --build --n 40
  python -X utf8 Tools/eval_gold.py --score qa/gold-20261125.labels.json
"""
import argparse
import datetime
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import alive_score as asc  # noqa: E402

REG = os.path.join(CO, "census", "registry")
INDEX = os.path.join(CO, "state", "corpus.db")
QA = os.path.join(CO, "qa")
D = re.compile(r"^- (\d{4}-\d{2}-\d{2}) ")


def extract(t, day):
    i = t.find("**年轮**")
    if i < 0:
        return None
    rest = t[i + len("**年轮**"):]
    end = len(rest)
    for s in ("**进化**", "**反思**", "**溯源**"):
        k = rest.find(s)
        if 0 <= k < end:
            end = k
    for line in rest[:end].splitlines():
        m = D.match(line)
        if not m or m.group(1) != day:
            continue
        seg = line[m.end():]
        if "」 [锚]" in seg:
            seg = seg[:seg.index("」 [锚]")]
        return seg.lstrip("\u300c")
    return None


def build(n, day, seed=20261125):
    import sqlite3
    ids = []
    try:
        con = sqlite3.connect(INDEX)
        try:
            ids = [r[0] for r in con.execute("SELECT id FROM citizens")]
        finally:
            con.close()
    except Exception:  # noqa: BLE001
        pass
    if not ids:
        for root, _, fs in os.walk(REG):
            for f in fs:
                if f.startswith("C-") and f.endswith(".md"):
                    ids.append(f[:-3])
    random.seed(seed)
    random.shuffle(ids)
    rows, seen = [], set()
    for cid in ids:
        p = None
        for root, _, fs in os.walk(REG):
            if cid + ".md" in fs:
                p = os.path.join(root, cid + ".md")
                break
        if not p:
            continue
        t = open(p, encoding="utf-8", errors="replace").read()
        body = extract(t, day)
        if body is None or cid in seen:
            continue
        seen.add(cid)
        mr = asc.REL.search(t)
        names = set(asc.NAME.findall(mr.group(1))) if mr else set()
        rows.append({
            "cid": cid, "day": day, "text": body,
            "det": {
                "fric": any(w in body for w in asc.FRICTION),
                "dlg": bool(asc.DIALOG.search(body)),
                "thing": bool(asc.THING.search(body)),
                "rel": bool(names and any(x in body for x in names)),
            },
        })
        if len(rows) >= n:
            break
    os.makedirs(QA, exist_ok=True)
    out = os.path.join(QA, "gold-%s.jsonl" % day.replace("-", ""))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("金标集已落 %s（%d 条，种子 20261125）" % (out, len(rows)))
    print("")
    print("编号 | 检测器(fric/dlg/thing/rel) | 正文")
    for i, r in enumerate(rows, 1):
        d = r["det"]
        flag = "".join(k[0].upper() if d[k] else "." for k in ("fric", "dlg", "thing", "rel"))
        print("%2d [%s] %s" % (i, flag, r["text"]))


def score(label_path):
    data = json.load(open(label_path, encoding="utf-8"))
    print("指标 | TP | FP | FN | TN | 精确率 | 召回率 |   F1")
    print("-----|----|----|----|----|--------|--------|------")
    for k in ("fric", "dlg", "thing", "rel"):
        if not all(k in r["human"] for r in data):
            continue
        tp = fp = fn = tn = 0
        for r in data:
            det = bool(r["det"][k])
            hum = bool(r["human"][k])
            if det and hum:
                tp += 1
            elif det and not hum:
                fp += 1
            elif hum and not det:
                fn += 1
            else:
                tn += 1
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        print("%-4s | %2d | %2d | %2d | %2d | %5.1f%% | %5.1f%% | %5.1f%%"
              % (k, tp, fp, fn, tn, 100 * prec, 100 * rec, 100 * f1))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--score")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--day", default=datetime.date.today().isoformat())
    ap.add_argument("--seed", type=int, default=20261125)
    a = ap.parse_args()
    if a.build:
        build(a.n, a.day, a.seed)
        return 0
    if a.score:
        return score(a.score)
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
