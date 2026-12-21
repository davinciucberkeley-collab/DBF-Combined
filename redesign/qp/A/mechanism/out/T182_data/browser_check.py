"""T-182 headless Edge check. Usage: python browser_check.py PORT OUTDIR  (http.server serving dbf-hangar/viewer)."""
import json, sys
from playwright.sync_api import sync_playwright
PORT = sys.argv[1]
ok = True
def chk(name, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name)
HID = "() => window.planeViewer.vp.state().hidden.length"
SEL = "() => window.planeViewer.vp.state().selection"
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    errs = []
    def page(url="concept-a-reborn", route=None):
        pg = b.new_page(viewport={"width": 1500, "height": 900}); pg.on("pageerror", lambda e: errs.append(str(e)))
        if route: route(pg)
        pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d={url}"); pg.wait_for_selector("[data-ready='1']", timeout=120000, state="attached"); return pg
    # M2: re-render with the Build tab open, then leave
    pg = page()
    ids = pg.evaluate("() => [...window.planeViewer.vp.ids]")
    pg.evaluate("(a) => window.planeViewer.vp.setHidden(a, true)", ids[:5])
    pg.evaluate("(a) => window.planeViewer.vp.select(a)", [ids[7]])
    h0 = pg.evaluate(HID); s0 = pg.evaluate(SEL); chk("before: 5 hidden, 1 selected", h0 == 5 and s0 == [ids[7]])
    pg.click('[data-testid="tab-build"]'); pg.wait_for_timeout(400)
    chk("build hides parts", pg.evaluate(HID) > 100)
    pg.locator('[data-testid=build-row]').nth(9).click(); pg.wait_for_timeout(200)
    pg.evaluate("() => window.planeViewer.refresh()"); pg.wait_for_selector("[data-ready='1']", timeout=120000, state="attached"); pg.wait_for_timeout(1500)
    chk("build still open after refresh", pg.locator('[data-testid=tab-build]').get_attribute("class").find("active") >= 0)
    pg.click('[data-testid="tab-scorecard"]'); pg.wait_for_timeout(400)
    hid = pg.evaluate(HID); print("hidden after leave:", hid, "selection:", pg.evaluate(SEL))
    chk("M2 re-render then leave: the 5 hidden before are the only ones hidden", hid == 5)
    chk("M2 selection restored", pg.evaluate(SEL) == [ids[7]])
    # a second refresh with the tab closed does not change anything
    pg.evaluate("() => window.planeViewer.refresh()"); pg.wait_for_selector("[data-ready='1']", timeout=120000, state="attached"); pg.wait_for_timeout(800)
    chk("refresh with tab closed keeps 5 hidden", pg.evaluate(HID) == 5)
    # plain open and leave, and timers: Play then leave, the step must not advance
    pg.click('[data-testid="tab-build"]'); pg.wait_for_timeout(300); pg.click('[data-testid="build-play"]'); pg.wait_for_timeout(300)
    pg.click('[data-testid="tab-scorecard"]'); head = pg.locator('[data-testid=build-head]').inner_text(); pg.wait_for_timeout(2500)
    chk("timer stopped on leave", pg.locator('[data-testid=build-head]').inner_text() == head)
    chk("plain open/leave restores 5 hidden and selection", pg.evaluate(HID) == 5 and pg.evaluate(SEL) == [ids[7]])
    # design switch while playing: timer cleared, no errors
    pg.click('[data-testid="tab-build"]'); pg.click('[data-testid="build-play"]'); pg.wait_for_timeout(200)
    pg.click('#design-picker'); pg.click('.design-item[data-id="c172-rc"]'); pg.wait_for_timeout(3000)
    chk("switch to c172-rc: build tab hidden", pg.locator('[data-testid=tab-build]').is_hidden())
    pg.close()
    # M3: mocked bom file with bad types
    bad = {"budget_usd": 2000, "items": [{"id": "a", "qty": 2, "unit_cost_usd": "12.5", "part_number": "str price"},
           {"id": "b", "qty": "3", "unit_cost_usd": 4}, {"id": "c", "qty": 1, "unit_cost_usd": 5, "part_number": "ok"}, {"id": "d"}]}
    def mock(pg_):
        pg_.route("**/data/concept-a-reborn.bom.json", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(bad)))
    pg = page(route=mock); pg.click('[data-testid="tab-bom"]'); pg.wait_for_timeout(500)
    try: pg.wait_for_selector('[data-testid=bomline-summary]', timeout=8000, state="attached")
    except Exception: pass
    has = pg.locator('[data-testid=bomline-summary]').count() > 0
    head = pg.locator('[data-testid=bomline-summary]').inner_text() if has else "(page error: " + pg.locator("#mode-designs").inner_text()[:80] + ")"; print(head.replace("\n", " | "))
    chk("M3 renders with bad price", pg.locator('[data-testid=bomline-row]').count() >= 4 and "error" not in pg.locator("#mode-designs").inner_text().lower()[:200])
    chk("M3 header 1 of n priced, total 5.00", "1 of" in head and "$5.00" in head)
    chk("M3 bad cells show -", has and pg.locator('[data-line=a] [data-testid=bomline-cost]').inner_text() == "-")
    pg.close()
    # tabs for concept-a-reborn, c172-rc
    pg = page()
    pg.click('[data-testid="tab-bom"]'); pg.wait_for_timeout(400); chk("BOM 57 rows", pg.locator('[data-testid=bomline-row]').count() == 57)
    chk("BOM total", "1408.12" in pg.locator('[data-testid=bomline-summary]').inner_text())
    pg.click('[data-testid="tab-build"]'); pg.wait_for_timeout(300); chk("Build 77 rows", pg.locator('[data-testid=build-row]').count() == 77)
    pg.click('[data-testid="tab-scorecard"]'); pg.wait_for_timeout(300); chk("Scorecard renders", pg.locator('#scorecard').inner_text().strip() != "")
    chk("tab buttons carry role=tab and one aria-selected", pg.locator('#side-tabs [role=tab]').count() == 3 and pg.locator('#side-tabs [aria-selected=true]').count() == 1)
    pg.close()
    pg = page("c172-rc"); pg.click('[data-testid="tab-bom"]'); pg.wait_for_timeout(400)
    chk("c172-rc BOM renders, Build hidden", pg.locator('[data-testid=bomline-row]').count() > 0 and pg.locator('[data-testid=tab-build]').is_hidden())
    pg.click('[data-testid="tab-scorecard"]'); pg.wait_for_timeout(300); chk("c172-rc scorecard", pg.locator('#scorecard').inner_text().strip() != "")
    chk("c172-rc no error box", pg.locator(".errbox").count() == 0); pg.close()
    chk("0 page errors", not errs); print(errs)
    print("ALL OK" if ok else "SOME FAIL")
