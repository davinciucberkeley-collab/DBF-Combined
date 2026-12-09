import sys, json
from playwright.sync_api import sync_playwright
PORT, OUT, DATA = sys.argv[1], sys.argv[2], sys.argv[3]
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
claims = json.load(open(f"{DATA}/concept-a-reborn.claims.json", encoding="utf-8"))["claims"]
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    errs = []
    pg = b.new_page(viewport={"width": 1500, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d=concept-a-reborn")
    pg.wait_for_selector('li.part-row[data-id="pwr-001"]', timeout=120000, state="attached")
    pg.evaluate("document.querySelector('li.part-row[data-id=\"pwr-001\"] > .row-main').click()")
    pg.wait_for_selector('[data-testid="part-claim"]', timeout=30000)
    n = pg.locator('[data-testid="part-claim"]').count(); want = [c for c in claims if "pwr-001" in c["parts"]]
    chk(f"claims listed == {len(want)}", n == len(want))
    cells = pg.locator('[data-testid="part-claim-numbers"]'); print("cells:", cells.count())
    chk("every claim row has numbers", cells.count() == sum(1 for c in want if c["value"] is not None or c["limit"]))
    first = pg.locator('[data-testid="part-claim"]').first.inner_text(); print(repr(first))
    chk("first shows value/limit/margin", "value" in first and "limit" in first and "margin" in first)
    pg.evaluate("document.querySelector('.part-claims').scrollIntoView({block:'start'})"); pg.wait_for_timeout(300)
    pg.screenshot(path=f"{OUT}/claims_1500.png")
    pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d=c172-rc"); pg.reload()
    pg.wait_for_selector('li.part-row', timeout=120000, state="attached")
    chk("c172-rc loads parts", pg.locator('li.part-row').count() > 0)
    chk("0 page errors", not errs); print(errs)
    print("ALL OK" if ok else "SOME FAIL")
