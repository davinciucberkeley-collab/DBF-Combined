import sys
from playwright.sync_api import sync_playwright
PORT, OUT = sys.argv[1], sys.argv[2]
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    errs = []
    pg = b.new_page(viewport={"width": 1500, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d=concept-a-reborn")
    pg.wait_for_selector('[data-testid="design-links"]', timeout=120000)
    a = pg.locator('a[data-testid="design-link"]')
    chk("one real link", a.count() == 1)
    chk("href https Explorer", a.first.get_attribute("href") == "https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/")
    chk("target _blank", a.first.get_attribute("target") == "_blank"); chk("rel noopener", a.first.get_attribute("rel") == "noopener")
    t = pg.locator('[data-testid="design-link-text"]'); chk("javascript: shown as text, no anchor", t.count() == 1 and pg.locator('a[href^="javascript"]').count() == 0)
    print(pg.inner_text('[data-testid="design-links"]'))
    pg.screenshot(path=f"{OUT}/links_1500.png")
    pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d=c172-rc"); pg.reload()
    pg.wait_for_selector('li.part-row', timeout=120000, state="attached")
    chk("c172-rc loads, no links row", pg.locator('[data-testid="design-links"]').count() == 0)
    chk("0 page errors", not errs); print(errs)
    print("ALL OK" if ok else "SOME FAIL")
