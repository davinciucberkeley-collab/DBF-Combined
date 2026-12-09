# T-182 report: fixes for the T-178 hangar review

Hangar branch `design/concept-a-reborn/build-sequence-mode`, two new commits on top of 55f9f0b, nothing pushed. M1 (branch and trailer rules) was left to the conductor. Both new commits carry the two required trailers.

Commits: `abafb93` core (index.py plus tests/test_index_encoding.py); `8df27c5` viewer (viewer/ plus the two node tests).

| Id | What was done | Test that covers it |
|---|---|---|
| M2 | `viewer/ui/build_steps.js`: the view saved when the Build tab opens (hidden parts, selection) is kept in `live.held` (`holdView`), reused if the open tab re-renders, restored on leave (hidden parts and selection), dropped on design switch. Timers were already cleared by `live.stop` / `stop()`; checked in the browser. Commit 8df27c5. | `tests/viewer_build_steps.mjs` (holdView) and `T182_data/browser_check.py`: before the fix 126 parts stayed hidden after refresh + leave and the selection was lost; after, 5 hidden (the user's) and selection restored |
| M3 | `viewer/ui/bom_lines.js`: `num()` guard; `money` shows "-" for non-numbers; `linesFromBom` keeps only numeric qty / price (else null, so unpriced and out of the total); tolerates null items, non-array `items`, non-array `component_ids`, string `verified`. Header "n of m lines priced" already counted this. `fmt` in bom.js already guards null/NaN. 8df27c5 | `tests/viewer_bom_lines.mjs`; browser with a mocked bom file (string price, string qty): page renders, "1 of 61 lines priced: $5.00", cost cell "-"; before the fix the page showed the error box |
| M4 | `core/hangar/index.py` (~lines 237-249): bom and build written with `encoding="utf-8", newline="\n"`. The build text is still read as text (UTF-8), so CRLF in a Windows checkout becomes LF. Neighbouring writes (scorecard, rows, mass, parts, mechanisms, fea) use `write_text(dumps(...))`; `dumps` is ASCII-only, so only the CRLF-on-Windows part applies to them; left alone (not added by this branch). abafb93 | `tests/test_index_encoding.py` (non-ASCII build text and BOM, no `\r`); failed before |
| m1 | Same loop in `design_entry`: bom and build wrapped in try/except like mechanisms / fea. abafb93 | `test_bad_bom_or_build_block_does_not_lose_the_design` |
| m2 | `build_steps.js` `infoBits()`: `Array.isArray` for `electrical_edges`, numeric guard for `travel_mm`, `worst_mm`. 8df27c5 | viewer_build_steps.mjs |
| m3 | Dead `url` field removed from `bom_lines.js` (nothing read it). 8df27c5 | viewer_bom_lines.mjs (existing + new) |
| m4 | `viewer/README.md`: index entry keys now list `rows, parts, bom, build`; `<id>.bom.json` and `<id>.build.json` contracts; BOM wording fixed; Build tab described. 8df27c5 | read only |
| m5 | Steps with travel 0 say "No interference found in the CAD check (nothing is swept in this step)". 8df27c5 | viewer_build_steps.mjs |
| m6 | `index.html` / `app.js`: `role="tab"` and `aria-selected` on the three side tabs (kept in sync on click); scrubber `aria-label`. 8df27c5 | browser check (3 tabs, exactly one selected) |
| m7 | NOT done: the exporter and `out/build-sequence-a.json` are in DBF-Combined, outside the files I may edit. | - |
| m8 | NOT done: `T170_report.md` is in DBF-Combined, outside my files. | - |
| m9 | Dead CSS (`.bom th.sortable`, `.bom tr.has-parts`, `.bom tr.active`) removed; stale comments fixed (bom_lines.js, designs.js, build_steps.js 1.2 s); selection restored on leave (see M2); `clearBomLines()` called from the early return in bom.js. 8df27c5 | browser check for selection; the store clear is not tested separately |
| Sugg 1 | Done with m9 (dead CSS). | - |
| Sugg 2-4 | Not done (optional, I stopped to report): the T8.budget regex vs `budget_usd`, the `sidetab` event, the rows-only fallback. | - |
| error_entry lacks bom / build keys | Not changed; viewer treats missing as falsy. | - |

## Commands and results
- `node --check` on build_steps.js, bom_lines.js, bom.js, app.js, designs.js: all ok.
- `.venv/Scripts/python.exe -m pytest tests/test_index_encoding.py tests/test_index_bom.py tests/test_index_build.py tests/test_viewer_bom_lines.py tests/test_viewer_build_steps.py tests/test_build_index_design.py -q`: 19 passed, 1 deselected (before the fixes the 3 new core tests and the 2 node tests failed).
- Headless Edge, own `http.server` on port 8791 (stopped at the end; 8770 not used), `T182_data/browser_check.py`: before `browser_check_before.out` (M2 FAIL with 126 hidden, M3 FAIL, tab roles FAIL); after `browser_check_after.out`: ALL OK. It covers the M2 re-render case, selection restore, refresh with the tab closed, Play then leave (timer stops), design switch to c172-rc while playing, the M3 mocked file, BOM 57 rows / total 1408.12, Build 77 rows, Scorecard, c172-rc BOM and scorecard with no error box, 0 page errors.

## Not checked
- The full hangar pytest suite and the slow tests (only the six files above; one test in the full suite, `test_gates.py ... concept-a-reborn`, was already failing before this work per the review).
- `plane build-index` end to end (not run, by instruction); the Studio hashed-file path.
- T-177 overflow at 1280 / 1920 / 375 px after the CSS removal (only 1500 px in my run).
- Keyboard Space on rows; dark theme; other browsers.
- The commits were not split from the older 7 (M1).
