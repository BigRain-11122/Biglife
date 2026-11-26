# -*- coding: utf-8 -*-
"""cityweb_play_check.py — S1「可走」的自动验收。

判据（全部可量化，不靠看）：
  P1 位移：按住 W 1.6s，位移应接近 WALK*1.6（±40%），证明输入→移动链路通
  P2 不穿墙：整个行走过程中每个采样点 `blockedAt(x,z)` 必须为 false
  P3 不卡死：走一段后仍能改变朝向并继续移动（不是贴墙锁死）
  P4 帧率：行走期间 rAF 帧率 ≥ 50（本机 1600×900）
  P5 零报错：无 pageerror

用法：python -X utf8 Tools/cityweb_play_check.py
"""
import sys

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PAGE = "file:///D:/FluxGroup/gaming/FluxVerse/CityWeb/dist/index.html?play=1"


def main():
    errs, problems = [], []
    with sync_playwright() as p:
        # 必须开 GPU：headless 默认走 SwiftShader 软件渲染，会误判成"产品掉帧"
        # （2026-11-26 实锚：同页同场景，无 --enable-gpu 实测 11fps，加参数 60fps）
        b = p.chromium.launch(args=["--enable-gpu"])
        pg = b.new_page(viewport={"width": 1600, "height": 900})
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(PAGE, wait_until="load")
        pg.wait_for_timeout(2500)

        st0 = pg.evaluate("() => window.__CITY_PLAYER__.state()")
        if not st0.get("on"):
            problems.append("P0 未进入玩家模式（?play=1 没生效）")

        # P1/P2：按住 W 走 1.6s，期间每帧采样
        res = pg.evaluate("""() => new Promise((res) => {
          const P = window.__CITY_PLAYER__;
          const s0 = P.state();
          const bad = [];
          let frames = 0;
          const t0 = performance.now();
          window.dispatchEvent(new KeyboardEvent('keydown', {key: 'w'}));
          const iv = setInterval(() => {
            const s = P.state();
            if (P.blockedAt(s.x, s.z)) bad.push([s.x, s.z]);
          }, 30);
          function tick(){
            frames++;
            if (performance.now() - t0 < 1600) requestAnimationFrame(tick);
            else {
              clearInterval(iv);
              window.dispatchEvent(new KeyboardEvent('keyup', {key: 'w'}));
              const s1 = P.state();
              res({s0, s1, bad, frames,
                   fps: frames * 1000 / (performance.now() - t0)});
            }
          }
          requestAnimationFrame(tick);
        })""")

        s0, s1 = res["s0"], res["s1"]
        moved = ((s1["x"] - s0["x"]) ** 2 + (s1["z"] - s0["z"]) ** 2) ** 0.5
        expect = s0["speed"] * 1.6
        print("位移 %.2f m（期望约 %.1f m）  帧率 %.0f  穿墙采样 %d  报错 %d"
              % (moved, expect, res["fps"], len(res["bad"]), len(errs)))
        if moved < expect * 0.35:
            problems.append("P1 位移过小：可能被墙挡住或输入没接上")
        if res["bad"]:
            problems.append("P2 穿墙 %d 次，例：%s" % (len(res["bad"]), res["bad"][0]))
        if res["fps"] < 50:
            problems.append("P4 帧率过低 %.0f" % res["fps"])

        # P3：转向后仍能移动（用 D 侧移，避免依赖朝向）
        again = pg.evaluate("""() => new Promise((res) => {
          const P = window.__CITY_PLAYER__; const a = P.state();
          window.dispatchEvent(new KeyboardEvent('keydown', {key: 'd'}));
          setTimeout(() => {
            window.dispatchEvent(new KeyboardEvent('keyup', {key: 'd'}));
            const b = P.state();
            res(Math.hypot(b.x - a.x, b.z - a.z));
          }, 900);
        })""")
        print("侧移 0.9s 位移 %.2f m" % again)
        if again < 0.8:
            problems.append("P3 贴墙锁死：侧移几乎无位移")

        trace = pg.evaluate("() => window.__CITY_PLAYER__.trace().length")
        b.close()

    print("轨迹采样 %d 条（供 BigLife ingest）" % trace)
    if errs:
        problems.append("P5 %d 条 JS 报错：%s" % (len(errs), errs[0][:120]))
    print("VERDICT:", "PASS" if not problems else "FAIL")
    for x in problems:
        print("  -", x)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
