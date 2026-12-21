import sys
from playwright.sync_api import sync_playwright
PORT = sys.argv[1]; OUT = sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    errs = []; ok = True
    def chk(name, c):
        global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name)
    for w in (1280, 1500, 1920, 375):
        pg = b.new_page(viewport={"width": w, "height": 900}); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d=concept-a-reborn"); pg.wait_for_selector("[data-ready='1']", timeout=120000, state="attached")
        pg.click('[data-testid="tab-bom"]'); pg.wait_for_timeout(500)
        r = pg.evaluate("""() => { const P = document.querySelector('#bom-panel'); const cs = getComputedStyle(P);
          const right = P.getBoundingClientRect().left + P.clientWidth - parseFloat(cs.paddingRight) + 0.5; let worst = -1e9, n = 0;
          const rows = [...document.querySelectorAll('[data-testid=bomline-row]')];
          for (const row of rows) for (const e of [row, ...row.querySelectorAll('*')]) { const x = e.getBoundingClientRect().right; worst = Math.max(worst, x - right); }
          return { n: rows.length, over: worst, sw: P.scrollWidth, cw: P.clientWidth, pw: P.getBoundingClientRect().width, vis: P.getBoundingClientRect().width > 0,
                   head: document.querySelector('[data-testid=bomline-summary]').textContent }; }""")
        print(w, r)
        chk(f"{w} rows 57", r["n"] == 57); chk(f"{w} no overflow", r["over"] <= 0.5); chk(f"{w} no hscroll", r["sw"] <= r["cw"]); chk(f"{w} total", "1408.12" in r["head"])
        pg.screenshot(path=f"{OUT}/bom_{w}.png")
        if w == 1500:
            row = pg.locator('[data-testid="bomline-row"].has-parts').first
            row.click(); pg.wait_for_timeout(400)
            st = pg.evaluate("() => window.planeViewer.vp.state().selection.length")
            chk("click selects parts", st > 0); print("selected", st)
            row.click(); pg.wait_for_timeout(200); chk("second click opens", "open" in row.get_attribute("class"))
            pg.click('[data-testid="bomline-sort-cost"]'); pg.wait_for_timeout(200)
            chk("sort cost", pg.locator('[data-testid=bomline-cost]').first.inner_text() != "-")
            pg.click('[data-testid="tab-scorecard"]'); pg.wait_for_timeout(300); chk("scorecard renders", pg.locator('#scorecard').inner_text().strip() != "")
            pg.click('[data-testid="tab-build"]'); pg.wait_for_timeout(300); chk("build renders", pg.locator('[data-testid=build-row]').count() > 0)
            pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d=c172-rc"); pg.reload(); pg.wait_for_selector("[data-ready='1']", timeout=120000, state="attached")
            pg.click('[data-testid="tab-bom"]'); pg.wait_for_timeout(500); print("c172 bom rows", pg.locator('[data-testid=bomline-row]').count())
            pg.screenshot(path=f"{OUT}/c172_bom.png")
        pg.close()
    chk("0 page errors", not errs); print(errs)
    print("ALL OK" if ok else "SOME FAIL")
