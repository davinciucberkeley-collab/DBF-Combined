import sys, json
from playwright.sync_api import sync_playwright
PORT, OUT = sys.argv[1], sys.argv[2]
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    errs = []
    pg = b.new_page(viewport={"width": 1500, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(f"http://127.0.0.1:{PORT}/#m=bom&d=concept-a-reborn"); pg.wait_for_selector('#mode-bom[data-ready="1"]', timeout=120000, state="attached")
    t = lambda i: pg.inner_text(f'[data-testid="{i}"]').strip()
    chk("total 1,418.57", t("bom-total") == "$1,418.57"); chk("cap 2,000", t("bom-cap") == "$2,000.00"); chk("remaining", t("bom-remaining") == "$581.43")
    chk("attempts 2", t("bom-attempts") == "2"); chk("MVP", t("bom-mvp") == "$1,418.57")
    print("count text:", t("bom-verified-count")); chk("40 of 55", t("bom-verified-count") == "40 of 55 lines verified")
    chk("55 rows", pg.locator('[data-testid="bom-row"]').count() == 55)
    chk("55 markers", pg.locator('[data-testid="bom-verified"]').count() == 55)
    chk("40 verified badges", pg.locator('span.badge[data-testid="bom-verified"]').count() == 40)
    ttl = pg.locator('span.badge[data-testid="bom-verified"]').first.get_attribute("title"); print("title:", ttl); chk("title has date+method", "20" in ttl and "by " in ttl)
    pg.screenshot(path=f"{OUT}/bom_1500.png")
    # mocked bad price row + old json without counts
    bom = json.load(open(sys.argv[3], encoding="utf-8"))
    r = bom["rows"][0]; r["unit_cost_usd"] = None; r["cost_usd"] = 0; bom["unpriced"] = [r["id"]]
    for k in ("verified_count", "unverified_count"): bom.pop(k)
    for rr in bom["rows"]: rr.pop("verified", None)
    pg2 = b.new_page(viewport={"width": 1500, "height": 1000}); pg2.on("pageerror", lambda e: errs.append(str(e)))
    pg2.route("**/data/concept-a-reborn.bom.json", lambda route: route.fulfill(json=bom))
    pg2.goto(f"http://127.0.0.1:{PORT}/#m=bom&d=concept-a-reborn"); pg2.wait_for_selector('#mode-bom[data-ready="1"]', timeout=120000, state="attached")
    chk("mock: rows render", pg2.locator('[data-testid="bom-row"]').count() == 55)
    chk("mock: errbox lists unpriced", r["id"] in pg2.inner_text(".errbox"))
    chk("mock: old json 0 of 55", pg2.inner_text('[data-testid="bom-verified-count"]').strip() == "0 of 55 lines verified")
    pg2.close()
    pg.goto(f"http://127.0.0.1:{PORT}/#m=bom&d=c172-rc"); pg.reload(); pg.wait_for_selector('#mode-bom[data-ready="1"]', timeout=120000, state="attached")
    chk("c172 loads, 17 rows", pg.locator('[data-testid="bom-row"]').count() == 17)
    print("c172 count:", t("bom-verified-count"))
    chk("0 page errors", not errs); print(errs)
    print("ALL OK" if ok else "SOME FAIL")
