"""Reel fallback checks (AM-271). usage: python fallback_check.py PORT  (Python with playwright, Edge channel)
A: the 3-D model never arrives; the reader is on slide 6 when the 9 s wait ends -> the fallback flight clip must start.
B: build cut stage-03.mp4 fails to load -> after stage 2 ends the slide must go on to stage 4."""
import sys, time, json
from playwright.sync_api import sync_playwright
port = sys.argv[1]; url = f"http://127.0.0.1:{port}/reel/"
def goto_slide(pg, sid):
    for _ in range(14):
        if pg.evaluate("(document.querySelector('.slide.on')||{}).id") == sid: return True
        pg.keyboard.press("ArrowRight"); time.sleep(0.9)
    return False
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--autoplay-policy=no-user-gesture-required"])
    # A
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.route("**/*.glb", lambda r: None)          # never answered: the model load hangs
    t0 = time.time(); pg.goto(url, wait_until="domcontentloaded")
    ok = goto_slide(pg, "s6")
    q = "(()=>{const v=document.querySelector('#s6 video');return {cls:document.documentElement.className,src:v.getAttribute('src'),paused:v.paused,t:+v.currentTime.toFixed(1),vis:getComputedStyle(v).visibility}})()"
    a1 = pg.evaluate(q); t1 = time.time() - t0
    time.sleep(max(0, 12.5 - (time.time() - t0))); a2 = pg.evaluate(q); t2 = time.time() - t0
    print("A reached s6:", ok); print("A at %.1f s:" % t1, json.dumps(a1)); print("A at %.1f s:" % t2, json.dumps(a2))
    print("A", "PASS" if (a2["cls"].find("try3d") < 0 and not a2["paused"] and a2["t"] > 0 and a2["vis"] == "visible") else "FAIL")
    pg.close()
    # B
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.route("**/clips/stage-03.mp4", lambda r: r.abort())
    pg.goto(url, wait_until="domcontentloaded"); time.sleep(3)
    ok = goto_slide(pg, "s8"); seen = []
    for _ in range(26):
        s = pg.evaluate("document.getElementById('stagecap').textContent.slice(0,8)+'|'+(document.getElementById('buildvid').getAttribute('src')||'-')")
        if not seen or seen[-1] != s: seen.append(s)
        time.sleep(1)
    print("B reached s8:", ok); print("B sequence:", seen)
    caps = [x.split('|')[0] for x in seen]
    print("B", "PASS" if ("Stage 2:" in caps and "Stage 4:" in caps and caps.index("Stage 4:") > caps.index("Stage 2:")) else "FAIL")
    b.close()
