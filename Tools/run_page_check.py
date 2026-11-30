# -*- coding: utf-8 -*-
"""运行总览页验收：file:// 打开 → 断言关键读数 → 截图。"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = Path(r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\census\export\run.html")
OUT = Path(r"C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\qa\run-page.png")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1280, "height": 1000})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(PAGE.as_uri(), wait_until="load")
        pg.wait_for_timeout(1200)
        txt = pg.inner_text("body")
        cards = pg.eval_on_selector_all(".card .n", "els => els.map(e => e.innerText)")
        links = pg.eval_on_selector_all("a.btn", "els => els.map(e => e.getAttribute('href'))")
        pg.screenshot(path=str(OUT), full_page=True)
        b.close()
    print("cards:", cards)
    print("links:", links)
    print("has rings text:", "最新年轮" in txt)
    print("errors:", errs[:3] if errs else "none")
    ok = (len(cards) >= 7 and all(links) and "最新年轮" in txt and not errs)
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
