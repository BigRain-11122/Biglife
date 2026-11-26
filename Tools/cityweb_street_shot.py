# -*- coding: utf-8 -*-
"""居民街景取证：调 window.__CITY_STREET__ 把镜头放到居民身旁，连拍 4 位。

判据：每张图能看到人形（头/身/腿分离）+ 底部居民卡（姓名/职业/年轮）+
不同居民剪影不同（人工看，附裁切放大）。
"""
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

DIST = Path(r"D:\FluxGroup\gaming\FluxVerse\CityWeb\dist")
QA = Path(r"D:\FluxGroup\gaming\FluxVerse\CityWeb\qa")


def main():
    QA.mkdir(parents=True, exist_ok=True)
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1280, "height": 820})
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto((DIST / "index.html").as_uri(), wait_until="load")
        pg.wait_for_timeout(4000)
        shots = []
        for i in range(4):
            pg.evaluate(f"() => window.__CITY_STREET__ && window.__CITY_STREET__({i})")
            pg.wait_for_timeout(2400)
            f = QA / f"cityweb-street-{i}.png"
            pg.screenshot(path=str(f))
            shots.append(f)
        cards = pg.evaluate("() => { const e = document.getElementById('cw-resident'); "
                            "return e ? {shown: e.style.display, text: e.innerText.slice(0,80)} : null }")
        b.close()
    # 裁中心放大看人形
    for f in shots:
        im = Image.open(f)
        w, h = im.size
        box = (int(w * 0.34), int(h * 0.28), int(w * 0.70), int(h * 0.86))
        im.crop(box).resize(((box[2]-box[0])*2, (box[3]-box[1])*2), Image.LANCZOS) \
          .save(f.with_name(f.stem + "-zoom.png"))
    print("resident card:", cards)
    print("errors:", errs[:3] if errs else "none")
    return 0 if cards and cards.get("shown") == "block" and not errs else 1


if __name__ == "__main__":
    sys.exit(main())
