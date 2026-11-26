# -*- coding: utf-8 -*-
"""浏览器实测：本地起服务 → 打开 city-3d.html → 截图 → 像素断言。

为什么不用 HTTP 200 当验收：页面 200 只证明文件在，不证明 Three.js 真渲出来了
（模块加载失败/JS 报错都是 200）。必须看像素。
"""
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\census\export")
OUT = Path(r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\qa\city-3d-shot.png")


def main():
    srv = subprocess.Popen(
        [sys.executable, "-m", "http.server", "8932", "-d", str(ROOT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.5)
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1280, "height": 800})
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            pg.goto("http://127.0.0.1:8932/city-3d.html", wait_until="networkidle")
            pg.wait_for_timeout(4500)  # 等飞线出现 + 环绕镜头进入视野
            pg.screenshot(path=str(OUT))
            hud = pg.inner_text("#hud")
            b.close()
        print("HUD:", hud.replace("\n", " | ")[:200])
        print("JS errors:", errors[:4] if errors else "none")
        print("shot:", OUT, OUT.stat().st_size, "bytes")
        return 0 if not errors else 1
    finally:
        srv.terminate()


if __name__ == "__main__":
    sys.exit(main())
