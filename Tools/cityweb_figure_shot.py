# -*- coding: utf-8 -*-
"""居民形象近景取证：拉近镜头拍 32 人的可辨剪影。

镜头路径：L0 → 点城区(L1) → 滚轮拉近 → 截图 → 中心裁切放大。
判据：能看到人形（头/身/腿分离），且同屏至少 4 种不同剪影。
"""
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

DIST = Path(r"D:\FluxGroup\gaming\FluxVerse\CityWeb\dist")
QA = Path(r"D:\FluxGroup\gaming\FluxVerse\CityWeb\qa")


def main():
    QA.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto((DIST / "index.html").as_uri(), wait_until="load")
        pg.wait_for_timeout(4000)
        # 点左下城区 → L1
        pg.mouse.click(430, 560)
        pg.wait_for_timeout(3000)
        # 滚轮拉近（OrbitControls dolly）
        for _ in range(3):
            pg.mouse.wheel(0, -320)
            pg.wait_for_timeout(120)
        pg.wait_for_timeout(1500)
        shot = QA / "cityweb-figure-close.png"
        pg.screenshot(path=str(shot))
        probe = pg.evaluate("() => window.__CITY_RESIDENTS__ || null")
        b.close()

    # 中心裁切放大（看清人形细节）
    im = Image.open(shot)
    w, h = im.size
    box = (int(w * 0.30), int(h * 0.22), int(w * 0.86), int(h * 0.82))
    im.crop(box).resize((int((box[2] - box[0]) * 1.6), int((box[3] - box[1]) * 1.6)),
                        Image.LANCZOS).save(QA / "cityweb-figure-zoom.png")
    print("probe:", probe)
    print("errors:", errs[:3] if errs else "none")
    print("shots:", shot.name, "cityweb-figure-zoom.png")
    return 0 if probe and probe.get("figures") == 32 else 1


if __name__ == "__main__":
    sys.exit(main())
