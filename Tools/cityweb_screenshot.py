# -*- coding: utf-8 -*-
"""CityWeb 融合验收：file:// 打开 → 断言居民层 → 点进城区拍近景。

两级判据：
  L0 全局：window.CITY_DATA.residents=32、window.__CITY_RESIDENTS__.pillars=32
  近景：点城区中心后，立柱/弧线肉眼可辨（截图 + 迭代读图）
"""
import sys
from pathlib import Path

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
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto((DIST / "index.html").as_uri(), wait_until="load")
        pg.wait_for_timeout(4500)
        info = pg.evaluate("""() => ({
            live: !!window.CITY_DATA,
            residents: (window.CITY_DATA?.residents || []).length,
            echoes: (window.CITY_DATA?.echoes || []).length,
            probe: window.__CITY_RESIDENTS__ || null,
        })""")
        pg.screenshot(path=str(QA / "cityweb-L0.png"))
        # 点三城中的一座（画面左下区域）拉近
        pg.mouse.click(430, 560)
        pg.wait_for_timeout(4200)
        pg.screenshot(path=str(QA / "cityweb-L2.png"))
        b.close()
    print("info:", info)
    print("errors:", errs[:5] if errs else "none")
    probe = info.get("probe") or {}
    ok = (info["live"] and info["residents"] == 32
          and probe.get("figures") == 32 and probe.get("arcs", 0) > 0
          and not errs)
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
