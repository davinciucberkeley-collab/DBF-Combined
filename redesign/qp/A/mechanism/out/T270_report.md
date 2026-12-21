# T-270 report: V02 price 22.83 -> 23.53 (2026-12-21)

Outcome: DONE. Nothing committed or staged; no refresh.py, sim, film or CAD run. Source: RMRC page read by the conductor 2026-12-21 ($23.53, In Stock), https://www.readymaderc.com/products/details/85670-radiomaster-rp3-expresslrs-2-4ghz-nano-receiver-v2 . Precedent: T-189 / D-284, T-202 / D-285.

## Before / after
| Figure | Before | After | Source |
|---|---|---|---|
| V02 unit | 22.83 | 23.53 | page read |
| Goods | 1,408.30 | 1,409.00 | bom_a.py (T270_data/bom_a.txt) |
| Tax | 144.35 | 144.42 | bom_a.py |
| Spend | 1,634.47 | 1,635.24 | bom_a.py |
| Total | 1,982.94 | 1,983.71 | bom_a.py |
| Margin to 2,000 | 17.06 | 16.29 | bom_a.py |
| One-aircraft reserve (2,000 - spend) | 365.53 | 364.76 | arithmetic on bom_a.py spend |
| +30 % unverified total / margin | 2,056.91 / -56.91 | 2,057.68 / -57.68 | bom_a.py (information only) |
| Order 1 goods / tax / total | 820.24 / 84.07 / 925.73 | 820.94 / 84.15 / 926.51 | ORDER-1.csv TOTAL rows hand-edited with the T-189 formula (goods, x0.1025, shipping 21.42 unchanged); build_order1.py not run |
| CL-A-COST-TOTAL | 1,983 USD | 1,984 USD, margin +1 % | T270_data/run_all.txt line 107 |

run_all.py: rc 0, 114 claims, fails 0 (T270_data/run_all.txt). ledger_audit: 0 errors.

## Files changed
BOM-A.csv (V02 row), ORDER-1.csv (O1-15, TOTAL rows), redesign/params/CHANGE-LOG.md (D-287 appended), CLAUDE.md, README.md (lines 18, 164), redesign/SHOWCASE.md, redesign/qp/A/MANUFACTURING-STRATEGY.md (update note), redesign/qp/A/SCHEDULE-A.md (O1 row), docs/session-state.md (lines 21, 26, 32), redesign/site/sync_status_a.py (two Order 1 rows), redesign/site/app.html (hand-edited BOM figures; sync_bom_a.py not run), plus run_all outputs: params-A.json, proofs/claims.a3_program.json, proofs/out/{CHAIN.md,READABLE.md,graph.js,graph.json,readable.js}. New: T270_data/bom_a.txt, run_all.txt, this report.

## Historical, left
docs/spec-amendments.md (lines 3875 etc.), docs/task-ledger.md (T-184 row), docs/integration/team-handoffs.md:87, docs/DEMO-INDEX.md:61, knowledge/**, docs/audits/**, mechanism/out/T*_report.md and T*_data, earlier CHANGE-LOG rows, MANUFACTURING-STRATEGY.md body (356.91 / 1,643.09 T-122 state, covered by update notes), archive/**, .claude/session-state.precompact.md and .claude/work-queue.json (.claude is protected; work-queue item "Carry the receiver price into the BOM" and "Order 1 ($925.73)" need the conductor's update), tools/opencae-studio 56.91 (unrelated).

## Not done
tools/refresh.py not run (conductor): generated outputs (viewer-data, a-sheet.svg, build guide, status, bibliography, index.html, Explorer) are stale for the new totals; app.html was hand-edited and refresh's sync_bom_a.py should reproduce it. App.html line "BOM, current ... qp/A/bom_a.py, 2026-12-05" date label left unchanged.
