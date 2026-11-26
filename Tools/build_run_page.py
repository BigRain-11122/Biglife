# -*- coding: utf-8 -*-
"""build_run_page.py — 生成「运行总览页」census/export/run.html（file:// 双击即开）。

为什么单独做这一页：CEO 2026-11-26「创建一个运行页面让我看看」。
现有两个面各管一段——city-3d.html 是 3D 场景、CityWeb 是观赏型城市——缺一个
**一屏看懂产线在不在跑**的入口。本页零依赖（纯 HTML+CSS+内联数据快照），
每 60 秒自重载取新快照，且给两个 3D 面的直达链接。

数据全部来自盘上真实文件（判据同源）：today-rings.jsonl / resident-loop.log /
city-viz.json / preflight.json / seat-exit.jsonl。
"""
import datetime
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TODAY = os.path.join(CO, "census", "export", "today-rings.jsonl")
LOG = os.path.join(CO, "state", "resident-loop.log")
VIZ = os.path.join(CO, "census", "export", "city-viz.json")
PRE = os.path.join(CO, "state", "preflight.json")
SEAT = os.path.join(CO, "state", "seat-exit.jsonl")
OUT = os.path.join(CO, "census", "export", "run.html")
CITY3D = os.path.join(CO, "census", "export", "city-3d.html")
CITYWEB = r"D:\FluxGroup\gaming\FluxVerse\CityWeb\dist\index.html"


def _json(path):
    try:
        with io.open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def snapshot():
    today = datetime.date.today().isoformat()
    rings, samples = 0, []
    seen = set()
    try:
        with io.open(TODAY, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("date") != today:
                    continue
                rings += 1
                cid = r.get("cid") or ""
                # 2026-11-26 实锚：同一 cid 今日可能有多条（重渲染/反思），
                # 不去重会让「最新年轮」变成一个人的 9 条独白——千人千面看不见。
                if len(samples) < 9 and cid not in seen:
                    seen.add(cid)
                    samples.append((r.get("name") or cid, r.get("ring") or ""))
    except OSError:
        pass

    # 最近一轮泵
    last_done, last_batch, succ = "", "", ""
    try:
        with io.open(LOG, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()[-400:]
        for ln in reversed(lines):
            if not last_done and "pump done" in ln:
                last_done = ln.strip()
            if not last_batch and "pump batch" in ln:
                last_batch = ln.strip()
            if last_done and last_batch:
                break
        wrote = [int(m.group(1)) for m in
                 (re.search(r"pump batch \d+: wrote=(\d+) due=(\d+)", x) for x in lines)
                 if m]
        dues = [int(m.group(2)) for m in
                (re.search(r"pump batch \d+: wrote=(\d+) due=(\d+)", x) for x in lines)
                if m]
        if sum(dues):
            succ = "%.1f%%" % (100.0 * sum(wrote) / sum(dues))
    except OSError:
        pass

    viz = _json(VIZ)
    pre = _json(PRE)
    seat = {}
    try:
        with io.open(SEAT, encoding="utf-8", errors="replace") as f:
            for ln in list(f)[-40:]:
                try:
                    o = json.loads(ln)
                except ValueError:
                    continue
                if (o.get("at") or "")[:10] == today:
                    for k, v in (o.get("reasons") or {}).items():
                        seat[k] = seat.get(k, 0) + v
    except OSError:
        pass

    return {
        "day": today, "rings": rings, "samples": samples,
        "last_done": last_done, "last_batch": last_batch, "succ": succ,
        "blocks": len(viz.get("blocks") or []),
        "citizens": len(viz.get("lights") or []),
        "flights": len(viz.get("flights") or []),
        "preflight": pre.get("verdict", "-"), "bridge": pre.get("bridge", "-"),
        "seat": seat,
    }


TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>硅基城市 · 运行总览</title>
<style>
 body{{margin:0;background:#080b12;color:#dbe7f7;font-family:"Microsoft YaHei",sans-serif}}
 .wrap{{max-width:1180px;margin:0 auto;padding:26px 20px 60px}}
 h1{{font-size:21px;margin:0 0 4px}} .sub{{color:#7e93b8;font-size:12.5px;margin-bottom:20px}}
 .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:12px;margin-bottom:22px}}
 .card{{background:#0e1524;border:1px solid #1d2a44;border-radius:10px;padding:14px 16px}}
 .card .n{{font-size:26px;font-weight:700;color:#ffd166;line-height:1.15}}
 .card .l{{font-size:12px;color:#8aa0c4;margin-top:5px}}
 .card.ok .n{{color:#4ade80}} .card.warn .n{{color:#ff8c5c}}
 .row{{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:22px}}
 .btn{{flex:1;min-width:240px;display:block;padding:16px 18px;border-radius:10px;text-decoration:none;
       background:linear-gradient(135deg,#14243c,#0e1727);border:1px solid #2a3f63;color:#cfe3ff}}
 .btn b{{display:block;font-size:15px;margin-bottom:5px;color:#fff}}
 .btn span{{font-size:12px;color:#8aa0c4}}
 .btn:hover{{border-color:#4c9aff}}
 h2{{font-size:14px;color:#9db4d8;margin:22px 0 10px;font-weight:600}}
 .ring{{background:#0e1524;border-left:3px solid #2a3f63;border-radius:6px;padding:10px 13px;margin-bottom:8px;font-size:13px;line-height:1.65}}
 .ring b{{color:#ffd166;font-weight:600}}
 .mono{{font-family:Consolas,monospace;font-size:11.5px;color:#7e93b8;word-break:break-all}}
 .seat{{display:flex;gap:14px;flex-wrap:wrap;font-size:12.5px;color:#9db4d8}}
</style></head><body><div class="wrap">
<h1>硅基城市 · 运行总览</h1>
<div class="sub">{day} ｜ 本页每 60 秒自动刷新 ｜ 数据全部读自盘上真实文件</div>

<div class="grid">
  <div class="card"><div class="n">{rings}</div><div class="l">今日年轮条数</div></div>
  <div class="card"><div class="n">{citizens}</div><div class="l">城市居民点</div></div>
  <div class="card"><div class="n">{blocks}</div><div class="l">街区</div></div>
  <div class="card"><div class="n">{flights}</div><div class="l">观察流传播边</div></div>
  <div class="card {succ_cls}"><div class="n">{succ}</div><div class="l">近批成功率</div></div>
  <div class="card {pre_cls}"><div class="n">{preflight}</div><div class="l">每日自检</div></div>
  <div class="card {br_cls}"><div class="n">{bridge}</div><div class="l">城市融合桥</div></div>
</div>

<div class="row">
  <a class="btn" href="city-3d.html"><b>打开 3D 城市（产线仪表盘）</b>
    <span>本地 Three.js · 万级居民光点 · 观察飞线 · 点击看年轮</span></a>
  <a class="btn" href="file:///{cityweb}"><b>打开 CityWeb（观赏城市）</b>
    <span>three.js 三城 + 32 席挂牌居民年轮立柱（file:// 直开）</span></a>
</div>

<h2>最新年轮（今日）</h2>
{rings_html}

<h2>引擎状态</h2>
<div class="mono">{last_batch}<br>{last_done}</div>

<h2>席位退出原因（今日累计）</h2>
<div class="seat">{seat_html}</div>
</div>
<script>setTimeout(function(){{location.reload()}}, 60000);</script>
</body></html>
"""


def build():
    s = snapshot()
    rings_html = "".join(
        '<div class="ring"><b>%s</b>　%s</div>' % (n or "?", (r or "")[:150])
        for n, r in s["samples"]) or '<div class="ring">（今日暂无年轮）</div>'
    seat_html = "".join("<span>%s <b>%d</b></span>" % (k, v)
                        for k, v in sorted(s["seat"].items(), key=lambda kv: -kv[1])) or "（无记录）"
    succ_cls = "ok" if s["succ"] and float(s["succ"].rstrip("%")) >= 85 else "warn"
    html = TPL.format(
        day=s["day"], rings=s["rings"], citizens=s["citizens"], blocks=s["blocks"],
        flights=s["flights"], succ=s["succ"] or "-", succ_cls=succ_cls,
        preflight=s["preflight"], pre_cls="ok" if s["preflight"] == "PASS" else "warn",
        bridge=s["bridge"], br_cls="ok" if s["bridge"] == "PASS" else "warn",
        rings_html=rings_html,
        last_batch=s["last_batch"] or "（无批次记录）",
        last_done=s["last_done"] or "",
        seat_html=seat_html,
        cityweb=CITYWEB.replace("\\", "/"),
    )
    io.open(OUT, "w", encoding="utf-8", newline="\n").write(html)
    return s


def main():
    s = build()
    print("run.html: rings=%d citizens=%d blocks=%d flights=%d succ=%s pre=%s bridge=%s"
          % (s["rings"], s["citizens"], s["blocks"], s["flights"], s["succ"] or "-",
             s["preflight"], s["bridge"]))
    print("out:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
