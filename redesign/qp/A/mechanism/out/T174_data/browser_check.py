"""Headless check of the Build tab with an installed Edge/Chrome (nothing installed). Run from dbf-hangar with the .venv python; serve viewer/ on 8765 first."""
import json
import sys
from playwright.sync_api import sync_playwright

seq = json.load(open("designs/concept-a-reborn/build-sequence.json"))
steps = seq["steps"]


def expect(k):  # same rule as stateAt in viewer/ui/build_steps.js, written independently
    run = "main"
    runs = []
    for s in steps:
        if s["component_ids"]:
            run = s["run"]
        runs.append(run)
    vis = set()
    for j in range(k + 1):
        if runs[j] == runs[k]:
            vis |= set(s for s in steps[j]["component_ids"])
    return vis, set(steps[k]["component_ids"])


with sync_playwright() as p:
    b = None
    for ch in ("msedge", "chrome"):
        try:
            b = p.chromium.launch(channel=ch, headless=True, args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"]); print("browser", ch); break
        except Exception as e:
            print("no", ch, str(e)[:80])
    if not b:
        sys.exit(3)
    pg = b.new_page(viewport={"width": 1400, "height": 900}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/#m=designs&d=concept-a-reborn"); pg.wait_for_selector("[data-ready='1']", timeout=120000, state="attached")
    tab = pg.locator('[data-testid="tab-build"]')
    print("build tab visible:", tab.is_visible())
    tab.click()
    print("rows:", pg.locator('[data-testid="build-row"]').count(), "| head:", pg.inner_text('[data-testid="build-head"]'))
    print("bench tags:", pg.locator('[data-testid="build-tag"]:text-is("bench")').count(), "no-parts tags:", pg.locator('[data-testid="build-tag"]:text-is("no parts")').count())
    ok = True
    for n in (1, 20, 77, 3, 25, 30, 40):  # 3 = D-202 bench step, 25 = a marker-free main step, 40 = main
        pg.locator('[data-testid="build-row"]').nth(n - 1).click(); pg.wait_for_timeout(400)
        vis, hi = expect(n - 1)
        got = pg.evaluate("() => { const s = window.planeViewer.vp.state(); return { visible: s.visible, selection: s.selection, all: s.all.length }; }")
        gv, gs = set(got["visible"]), set(got["selection"])
        # model ids that are in the step file; the expectation can only be checked against ids the model has
        exp_v = {i for i in vis}
        match = gv == exp_v and gs == hi
        ok &= match
        print(f"step {n}: {steps[n-1]['id']} kind {steps[n-1]['kind']} run {steps[n-1]['run']} | visible got {len(gv)} expected {len(exp_v)} | selected got {len(gs)} expected {len(hi)} | model parts {got['all']} | match {match} | head: {pg.inner_text('[data-testid=build-head]')}")
    # play: one tick advances, then pause
    pg.locator('[data-testid="build-row"]').nth(0).click()
    pg.select_option('[data-testid="build-speed"]', '2'); pg.click('[data-testid="build-play"]'); pg.wait_for_timeout(1800); pg.click('[data-testid="build-play"]')
    print("after play ~1.8 s at 2x:", pg.inner_text('[data-testid=build-head]'), "| button:", pg.inner_text('[data-testid=build-play]'))
    pg.click('[data-testid="build-next"]'); print("after next:", pg.inner_text('[data-testid=build-head]'))
    pg.click('[data-testid="build-prev"]'); pg.click('[data-testid="build-prev"]'); print("after prev x2:", pg.inner_text('[data-testid=build-head]'))
    # leaving the tab gives the full model back
    pg.click('[data-testid="tab-scorecard"]'); pg.wait_for_timeout(300)
    got = pg.evaluate("() => { const s = window.planeViewer.vp.state(); return { hidden: s.hidden.length, sel: s.selection.length }; }")
    print("after leaving the tab: hidden", got["hidden"], "selected", got["sel"]); ok &= got["hidden"] == 0
    # another design: no tab, no errors
    for did in ("c172-rc",):
        pg.goto("about:blank"); pg.goto(f"http://127.0.0.1:8765/#m=designs&d={did}"); pg.wait_for_selector("[data-ready='1']", timeout=120000, state="attached")
        print(did, "build tab visible:", pg.locator('[data-testid="tab-build"]').is_visible(), "| scorecard visible:", pg.is_visible("#scorecard"))
    print("ALL MATCH" if ok else "MISMATCH")
    print("page errors", errs)
    b.close()
