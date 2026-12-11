# T-170 report: BOM and budget view in the dbf-hangar viewer (stage 1)

Branch `design/concept-a-reborn/bom-budget-mode` in dbf-hangar, from `design/concept-a-reborn/reimport-d283` (87f188d). Not pushed, no PR.
Commits (author Dillon Alcouffe, trailer Co-Authored-By Claude Fable 5.2): `6345bf9` viewer code and viewer/README.md; `c324da0` tests.

## Outcome: partly built, blocked on prices by a core change
The prices, quantities, item names and ship groups of the BOM do NOT reach the viewer data. The view is built and works for what does arrive, and it is ready to show prices as soon as core writes them.

## Home chosen
The existing BOM tab (`viewer/ui/bom.js`), no new mode. The tab already is "the BOM" and the merge audit named it as the home. A new helper file `viewer/ui/bom_lines.js` holds the line table; the old parts-and-mass table stays below it unchanged (existing test selectors `bom-row`, `bom-total` still match it).

## What was built (dbf-hangar)
- `viewer/ui/bom_lines.js` (new): `linesFromRows`, `budgetFromRows`, `linesFromBom`, `buildLines`, `goodsTotal` (pure, node-testable) and `renderBomLines` (table). Columns: line id, item, qty, unit, line cost (sortable, unknown last), group, verified or estimate, part count. Click or Enter on a line focuses its parts in the 3-D view (`vp.main.focusParts`). Unknown values show "-".
- `viewer/ui/bom.js`: calls it (signature now `renderBom(ctx,d,parts,mass,rowsJson,bomJson)`), adds a "Parts and mass" heading.
- `viewer/modes/designs.js`: loads `d.rows` (already cached by the scorecard) and, if present, `d.bom`.
- `viewer/ui/inspector.js`: a selected part shows "BOM line <id>" links; clicking opens the BOM tab on that line.
- `viewer/style.css` (2 rules), `viewer/README.md` (one paragraph).
- `tests/viewer_bom_lines.mjs` + `tests/test_viewer_bom_lines.py` (fixture tests of the helpers, via node).

## Data fields used
- From `<id>.rows.json`, tier 8: `T8.bom.verified.<line id>` rows (status PASS or WARN gives verified or estimate; `parts[].id` = the line's component_ids; `details` text) and `T8.budget` (`details` "BOM total $X within budget $Y"; parsed with a regex, so brittle).
- Optional `<id>.bom.json` named by index entry `bom`: `items[].{id, qty, unit_cost_usd, supplier, part_number, component_ids, verified}` (the plane.yaml `bom.items` shape). Nothing writes it today; tested with a fixture only.

## What is missing, where it is dropped, smallest core change (described, not made)
Missing: qty, unit_cost_usd, supplier (ship group), part_number (item text), url, verified date and by (only inside a sentence), spares/flag. Also no tax, shipping, FAA or reserve: they are not in plane.yaml at all (bom_block in dbf_blocks.py:18-41 imports only the CSV lines). The budget limit (`requirements.budget_usd` 2000) is in plane.yaml but reaches the viewer only inside the T8.budget sentence.
Dropped at: `core/hangar/index.py` `design_entry` (about lines 235-262): it writes glb, scorecard, rows, mass, parts, mechanisms, fea and an entry with no BOM key; `parts_json` (index.py:39) carries no BOM data.
Smallest change: in `design_entry`, if `design.data.get("bom")`, write `<fid>.bom.json` = `{"budget_usd": requirements.budget_usd, "items": bom.items}` and set `entry["bom"] = f"{fid}.bom.json"` (about 6 lines; also add `bom` to the data contract in viewer/README.md). The viewer reads `items` today; reading `budget_usd` from that file instead of the sentence is a 3-line follow-up. Tax, shipping, FAA and reserve would need new fields in plane.yaml and the importer (bom_a.py totals), a separate decision.
Because prices are missing, "goods total computed from the lines shown" cannot be done on live data. With only rows.json the view shows the goods total taken from the T8.budget check and labels it "from the T8 budget check ... goods only, no tax, shipping or reserve". With a bom file it computes the total from the lines and labels it "goods only, N of M lines priced". No 2,000 or 1,982.74 is hard-coded.

## Part link
Lines do carry part ids (component_ids, via the T8 row parts), so both directions work. concept-a-reborn: 24 of 57 lines have parts; the others show "-" (BOM lines for consumables with no CAD part).

## Verification (all run 2026-12-09)
- `plane build-index --out viewer/data` (.venv/Scripts/plane.exe): finished, produced concept-a-reborn, concept-a, c172-rc files (viewer/data is git-ignored, not committed).
- `node --check` on bom_lines.js, bom.js, inspector.js, designs.js, tests/viewer_bom_lines.mjs: all OK.
- `node tests/viewer_bom_lines.mjs`: ok. `.venv/Scripts/python.exe -m pytest tests/test_viewer_bom_lines.py`: 1 passed.
- Real data (T170_data/check_real_data.out): concept-a-reborn 57 lines, 24 with parts, 46 verified, 0 priced; T8.budget parse gives total 1408.12, limit 2000, PASS. The goods total computed from lines is 0 because no prices arrive, so the 1408.12 match is the check's number, NOT a line sum. A line-sum check was only done on the fixture (4 x 2.50 = 10.00; 12.50 total).
- Other designs: concept-a 42 lines, budget 1262.5; c172-rc 17 lines, no budget row, shows "Goods total and budget limit: -"; no errors.
- Browser: Microsoft Edge via the installed playwright (headless, no install; `T170_data/browser_check.py`, output `browser_check.out`): BOM tab renders 57 lines and the old 139-row parts table for concept-a-reborn, 17 and 53 for c172-rc; clicking a line selects its parts; selecting prp-001-ll shows "BOM line p01"; clicking that opens the BOM tab with p01 active; 0 page errors. The sort-by-cost header was not clicked in the browser (no prices to sort; sort logic covered only by reading, not run).
- Existing slow browser tests (`pytest -m slow tests/test_viewer_model.py -k tabs_switch`) SKIPPED: playwright Chromium is not installed (I did not install it). So the existing BOM-tab test `test_tabs_switch_scorecard_and_bom` was not run; its selectors are unchanged. The local http.server on port 8765 was stopped.

## Reviewer: look first at
1. `viewer/ui/bom_lines.js` (new, 93 lines), especially the `T8.budget` regex (budgetFromRows) and the `d.bom` contract.
2. The core change above (the real unblock), which is Tristan's code.
3. Run the existing slow viewer tests where Chromium is installed (CI) to confirm the BOM tab test still passes.
