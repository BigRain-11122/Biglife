# -*- coding: utf-8 -*-
"""cityweb_motion_check.py — 证明「居民按拍回放真的在动」。

为什么要单独验：我们自己的规矩是禁装饰性动画（每个动画必须对应一次真实行为）。
所以不能只看"页面能开"——要隔一拍采样坐标，确认(a)有人在动、(b)动的是拍次换的
那一批、(c)动完停在 scene 里而不是飘走。

用法： python -X utf8 Tools/cityweb_motion_check.py [--gap 16]
"""
import argparse
import json
import os
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PAGE = r"file:///D:/FluxGroup/gaming/FluxVerse/CityWeb/dist/index.html"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gap", type=int, default=16, help="两次采样间隔秒（一拍=14s）")
    a = ap.parse_args()
    errs = []
    with sync_playwright() as p:
        # 必须开 GPU：headless 默认软件渲染会把 rAF 限速，dt 被封顶后内部时钟远慢于
        # 真实时间，回放看起来"不动"（2026-11-26 实锚：同一页 18s 只走了 1.8s 时钟）
        b = p.chromium.launch(args=["--enable-gpu"])
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(PAGE, wait_until="load")
        pg.wait_for_timeout(3000)
        info = pg.evaluate("() => window.__CITY_RESIDENTS__ ? {f: window.__CITY_RESIDENTS__.figures, s: window.__CITY_RESIDENTS__.slots} : null")
        p0 = pg.evaluate("() => window.__CITY_RESIDENTS__.positions()")
        t0 = pg.evaluate("() => window.__CITY_RESIDENTS__.turn()")
        pg.wait_for_timeout(a.gap * 1000)
        p1 = pg.evaluate("() => window.__CITY_RESIDENTS__.positions()")
        t1 = pg.evaluate("() => window.__CITY_RESIDENTS__.turn()")
        b.close()

    moved = sum(1 for x, y in zip(p0, p1) if x != y)
    dist = [((y[0] - x[0]) ** 2 + (y[1] - x[1]) ** 2) ** 0.5 for x, y in zip(p0, p1)]
    # 判据校准（2026-11-26 实锚）：居民站位于半径 86 的环带上，两地点间的**弦长上限**
    # 约 172；所以单拍位移到位后应在 172 以内。超过 200 = 瞬移/坐标算错。
    # 早先把 >120 判成越界是错的——那只是跨街区正常走动（实测最大 155.3）。
    far = sum(1 for d in dist if d > 200)
    oob = sum(1 for x, z in p1 if abs(x) > 6000 or abs(z) > 6000)
    print("figures=%s slots=%s  turn %s -> %s  位移人数 %d/%d  最大位移 %.1f  异常位移 %d  出界 %d"
          % (info and info["f"], info and info["s"], t0, t1, moved, len(p0),
             max(dist) if dist else 0.0, far, oob))
    print("js errors:", errs or "none")
    ok = bool(p0) and moved > 0 and far == 0 and oob == 0 and not errs and t1 != t0
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
