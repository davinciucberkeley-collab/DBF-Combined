"""Headless check with an installed Edge/Chrome (no install). Run from dbf-hangar with .venv python; serve viewer/ on 8765 first."""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = None
    for ch in ("msedge", "chrome"):
        try:
            b = p.chromium.launch(channel=ch, headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"]); print("browser", ch); break
        except Exception as e:
            print("no", ch, str(e)[:80])
    if not b: sys.exit(3)
    pg = b.new_page(viewport={"width": 1400, "height": 900}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    for did in ("concept-a-reborn", "c172-rc"):
        pg.goto("about:blank"); pg.goto(f"http://127.0.0.1:8765/#m=designs&d={did}"); pg.wait_for_selector("[data-ready='1']", timeout=90000, state="attached")
        pg.click('[data-testid="tab-bom"]')
        print(did, "lines", pg.locator('[data-testid="bomline-row"]').count(), "parts rows", pg.locator('[data-testid="bom-row"]').count(), "summary:", pg.inner_text('[data-testid="bomline-summary"]') if pg.locator('[data-testid="bomline-summary"]').count() else None)
        if pg.locator('[data-testid="bomline-row"].has-parts').count():
            pg.locator('[data-testid="bomline-row"].has-parts').first.click(); pg.wait_for_timeout(500)
            print(" selection after line click:", pg.get_attribute("#inspector", "data-id"), "| inspector bom:", pg.locator('[data-testid="inspector-bom"]').count())
    pg.goto("about:blank"); pg.goto("http://127.0.0.1:8765/#m=designs&d=concept-a-reborn"); pg.wait_for_selector("[data-ready='1']", timeout=90000, state="attached")
    row = pg.locator('li.part-row[data-id="prp-001-ll"] > .row-main')
    print("tree rows for prp-001-ll:", row.count())
    if row.count():
        row.first.dispatch_event('click'); pg.wait_for_timeout(500)
        print("inspector:", pg.get_attribute("#inspector", "data-id"), "| bom text:", pg.inner_text('[data-testid="inspector-bom"]') if pg.locator('[data-testid="inspector-bom"]').count() else None)
        pg.click('[data-testid="inspector-bom"] a'); pg.wait_for_timeout(500)
        print("bom tab visible:", pg.is_visible('[data-testid="bom-panel"]'), "active line:", pg.get_attribute('[data-testid="bomline-row"].active', "data-line"))
    print("page errors", errs); b.close()
