import sys, json
from playwright.sync_api import sync_playwright
PORT, OUT, DATA = sys.argv[1], sys.argv[2], sys.argv[3]
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
def load(d): return json.load(open(f"{DATA}/{d}.parts.json", encoding="utf-8"))
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
    errs = []
    pg = b.new_page(viewport={"width": 1500, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)))
    for design, pid, shot in (("concept-a-reborn", "wng-009-r", "joints_a_1500.png"), ("c172-rc", None, "joints_b_1500.png")):
        pj = load(design)
        if pid is None:
            pid = next(a["child"] for a in pj["attachments"] if a.get("method"))
        want = [a for a in pj["attachments"] if pid in (a["parent"], a["child"])]
        pg.goto(f"http://127.0.0.1:{PORT}/#m=designs&d={design}"); pg.reload()
        pg.wait_for_selector(f'li.part-row[data-id="{pid}"]', timeout=120000, state="attached")
        pg.evaluate(f"document.querySelector('li.part-row[data-id=\"{pid}\"] > .row-main').click()")
        pg.wait_for_selector('[data-testid="part-joint"]', timeout=30000)
        n = pg.locator('[data-testid="part-joint"]').count()
        chk(f"{design} {pid}: {len(want)} joints listed", n == len(want))
        labels = pg.locator('[data-testid="joint-label"]').all_inner_texts()
        chk("labels match", sorted(labels) == sorted(a["label"] for a in want))
        txt = pg.locator('[data-testid="part-joints"]').inner_text(); print(repr(txt[:300]))
        for key in ("method", "connection"):
            expect = sum(1 for a in want if a.get(key))
            chk(f"joint-{key} cells == {expect}", pg.locator(f'[data-testid="joint-{key}"]').count() == expect)
        expect = sum(1 for a in want if a.get("rated_load_n") is not None)
        chk(f"joint-rating cells == {expect}", pg.locator('[data-testid="joint-rating"]').count() == expect)
        if want[0].get("rated_load_n") is not None:
            chk("rating text has N and basis", f'{want[0]["rated_load_n"]} N' in txt and (want[0].get("rating_basis") or "") in txt)
        pg.evaluate("document.querySelector('.part-joints').scrollIntoView({block:'start'})"); pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/{shot}")
    chk("0 page errors", not errs); print(errs)
    print("ALL OK" if ok else "SOME FAIL")
