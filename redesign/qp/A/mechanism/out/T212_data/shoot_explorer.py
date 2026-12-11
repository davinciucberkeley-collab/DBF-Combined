"""Retake the Explorer screenshot used on reel slide 5 (AM-271). Same page, viewport, theme and crop as
T192_data/shoot_tools.js (app.html#aircraft, 1440 x 900, dark, clip x 240 y 255 w 890 h 645).
usage: python shoot_explorer.py PORT OUT.png   (run with a Python that has playwright; Edge channel)"""
import sys, time
from playwright.sync_api import sync_playwright
port, out = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 900}, color_scheme="dark")
    pg.add_init_script("try { localStorage.setItem('k09l.theme', 'dark'); } catch (e) {}")
    def fix(route):
        r = route.fetch(); h = dict(r.headers); h["content-type"] = "text/html; charset=utf-8"; route.fulfill(response=r, headers=h)
    pg.route("**/*.html", fix)
    pg.on("pageerror", lambda e: print("ERR", e))
    pg.goto(f"http://127.0.0.1:{port}/app.html#aircraft"); time.sleep(8)
    print(ascii(pg.evaluate("document.querySelector('[aria-label=\"Model status\"], .status, main')?.innerText.slice(0, 400)")))
    pg.screenshot(path=out, clip={"x": 240, "y": 255, "width": 890, "height": 645})
    b.close()
