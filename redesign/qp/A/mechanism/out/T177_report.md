# T-177 report: BOM lines fit the side panel

Commit 55f9f0b on design/concept-a-reborn/build-sequence-mode (not pushed).

## What changed
- viewer/ui/bom_lines.js (renderBomLines, lines ~65-100): the 8-column table is now a list of two-line rows. Line 1: id, item (cut with an ellipsis, full text on hover), line cost right-aligned. Line 2 (muted): qty x unit price, supplier, verified/estimate flag, part count. Click focuses the line's parts; a second click on the active row opens it (full item text). Sort is two buttons (Line, Line cost). Missing values show "-". Test ids kept: bomline-table, bomline-body, bomline-row, bomline-cost, bomline-sort-id, bomline-sort-cost, bomline-summary, bomline-goods, bomline-budget.
- viewer/style.css (appended block, T-177): .bl rows, tabular figures, existing variables only. Other tabs untouched; the "Parts and mass" table (bom-row) is unchanged.
## Before / after
Before: at 1500 px the panel is ~339 px; only Line, Item, Qty, Unit, part of Line cost visible, item wrapped to 4 lines. After: every value visible, one row is about 46 px; no horizontal scroll.
## Checks
- node --check viewer/ui/bom_lines.js: ok.
- pytest (4 files): 7 passed.
- T177_data/browser_check.py (Edge, own http.server on 8791, stopped after): widths 1280, 1500, 1920, 375 each: 57 rows, no element right edge past panel inner edge, scrollWidth <= clientWidth, header contains 1408.12. At 1500: click selects 4 parts, second click opens, sort by cost works, Scorecard and Build tabs render, c172-rc BOM shows 17 rows; 0 page errors. Output: ALL OK.
- Screenshots T177_data/bom_1280/1500/1920/375.png and c172_bom.png; I looked at 1500 and 375 (readable; long items cut with an ellipsis).
## Not checked
Screenshots 1280, 1920 and c172 only by the numeric overflow test, not by eye; dark theme; keyboard Enter path; the other pytest suites (e.g. test_viewer_model.py browser test); panel width on Linux/Mac fonts. At 375 the page layout stacks and the panel sits far down (existing behaviour).
