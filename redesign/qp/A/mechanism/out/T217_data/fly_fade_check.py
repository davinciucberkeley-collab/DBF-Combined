"""Reel slide 6: frames of the first half second of the flight shot (AM-284). usage: python fly_fade_check.py URL TAG OUTDIR
Goes to slide 5, steps to slide 6 and saves a crop of the aircraft every ~0.12 s; also frames near the loop end (13.3-14.3 s)."""
import sys, time
from playwright.sync_api import sync_playwright
url, tag, out = sys.argv[1:4]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--autoplay-policy=no-user-gesture-required"])
    pg = b.new_page(viewport={"width": 1280, "height": 720}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(url, wait_until="domcontentloaded"); time.sleep(10)
    for _ in range(12):
        if pg.evaluate("(document.querySelector('.slide.on')||{}).id") == "s5": break
        pg.keyboard.press("ArrowRight"); time.sleep(1.2)
    pg.keyboard.press("ArrowRight"); t0 = time.time()
    clip = {"x": 400, "y": 200, "width": 480, "height": 300}
    for i in range(6):
        pg.screenshot(path=f"{out}/{tag}_start_{i}.png", clip=clip); print(tag, "start", i, "%.2f s" % (time.time() - t0))
    time.sleep(max(0, 13.2 - (time.time() - t0)))
    for i in range(6):
        pg.screenshot(path=f"{out}/{tag}_wrap_{i}.png", clip=clip); print(tag, "wrap", i, "%.2f s" % (time.time() - t0))
    print("errors:", errs); b.close()
