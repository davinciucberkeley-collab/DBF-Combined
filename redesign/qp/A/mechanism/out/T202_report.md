# T-202 report: V07 price from Dillon's page reads (2026-12-09)

Outcome: DONE. Nothing committed or pushed, no web request, sim, film render; redesign/site/reel/ and ../dbf-hangar untouched; no order placed.

Source: Dillon's own reads of five vendor pages 2026-12-09 (AM-226): B03 $9.99 in stock; V07 $23.97 in stock; S1 $10.19 in stock; S2 $5.37 in stock; R12 $10.99 still on back order. Only V07 changed (23.99 -> 23.97). B03, S1, S2, R12 prices unchanged (confirmed). R12 still on back order (lead time vs go/no-go still open).

## Before / after (`python -I redesign/qp/A/bom_a.py`, T202_data/bom_a_after.txt)
| Figure | Before (T-189) | After |
|---|---|---|
| Goods | 1,408.32 | 1,408.30 |
| Tax | 144.35 | 144.35 |
| Spend | 1,634.49 | 1,634.47 |
| Total | 1,982.96 | 1,982.94 |
| Margin | 17.04 | 17.06 |
| One-aircraft reserve (2,000 - spend) | 365.51 | 365.53 |
| +30 % unverified margin | -56.93 | -56.91 |
| Order 1 goods / tax / ship / total | 820.26 / 84.08 / 21.42 / 925.76 | 820.24 / 84.07 / 21.42 / 925.73 |
Order 1 contains V07 (O1-17); computed with the T-189 formulas (goods, x0.1025, ship unchanged), file lines edited, build_order1.py not run.

## Files hand-edited
- redesign/qp/A/BOM-A.csv (5 lines: V07 price; date_checked 2026-12-09 and appended note on B03, V07, S1, S2, R12; LF endings kept; diff is exactly 5 lines)
- redesign/qp/A/ORDER-1.csv (V07 line price/date, B03 line date, three TOTAL rows, note)
- redesign/params/CHANGE-LOG.md (D-285 appended)
- CLAUDE.md, README.md (lines 18, 27, 164), redesign/qp/A/MANUFACTURING-STRATEGY.md (update note), redesign/qp/A/SCHEDULE-A.md (O1 row), docs/session-state.md (line 18), docs/integration/team-handoffs.md (line 87, appended since-D-285 figures), redesign/site/sync_status_a.py (two Order 1 rows)
Regenerated (not hand-edited): redesign/qp/A/out/mfg_strategy.json (mfg_strategy_build.py; check_mfg_strategy.py PASS, 58 lines, goods 1408.30), params-A.json, proofs out files and claims.a3_program.json, viewer-data, a-sheet.svg, bibliography, site pages (app.html, index.html, site.js, viewer.js, proofs/app.js), tools/refresh_stamps.json.

## Verification
- run_all.py: rc 0, fails 0 (T202_data/run_all.txt); CL-A-COST-TOTAL 1983 (margin +1 %), CL-A-COST-MARGIN30 -56.91, CL-A-COST-BUDGET 2057, same class as before. No limit or input tuned.
- refresh sequence (T202_data/refresh.log): refresh, cache_tags (2 updated), refresh, --check.
- ledger_audit: 0 errors (126 requirements, 202 tasks).
- grep of tracked files for 1,982.96 / 1982.96 / 17.04 / 1,408.32 / 1,634.49 / 365.51 / 925.76: no live statement remains. Left on purpose (dated or "was" history): CHANGE-LOG D-284 row, T189 report and data, T184/T196 data and reports, docs/audits/2026-12-10-T186-T197-review.md, docs/overnight-log-2026-12-09.md, docs/task-ledger.md, knowledge/*, and the "was 1,982.96 / 925.76 after T-189" phrases in CLAUDE.md line 43, session-state.md line 18, MANUFACTURING-STRATEGY.md line 5, SCHEDULE-A.md line 39, team-handoffs.md line 87. MANUFACTURING-STRATEGY.md body is the T-122 state, covered by its update note. .claude/session-state.precompact.md and .claude/work-queue.json still show old totals (.claude/ is hook-protected, not edited; flag for owner). README "+30 %" 2,104.91 figure was already stale before this task (flagged by T-189).

## Stale
`refresh --check`: film (manual, 80 min, inputs changed since 2026-12-09 10:58) and explorer (downstream of film) stale. Not rendered, not accepted. The film shows the BOM only if it contains the totals; Dillon's go is needed to re-render.
