# T-190 report: BOM mode shows verified or estimate per line (local draft, nothing pushed)

Repo dbf-hangar, branch `std/dillon-bom-verified`, from origin/main 7343caf. Tree clean. Evidence: `T190_data/`.

## What changed
- 5781a5c (core + tests): `core/hangar/budget.py` `summarize` copies each item's `verified` record unchanged into its row (null when absent) and adds `verified_count` and `unverified_count` (plain counts). A missing, non-numeric, negative or boolean `unit_cost_usd` or `qty` makes the row unpriced (listed in `unpriced`, cost 0) instead of raising TypeError. New `_ok_number` helper. Tests: `tests/test_budget_verified.py` (2 tests; failed before with TypeError, pass after).
- 7a6adc6 (viewer + tests): `viewer/lib.js` exports pure `verifiedMark(record)`; `viewer/modes/bom.js` adds a "Verified" column (existing `badge PASS` style for verified, muted "-" otherwise; the title gives date, method, who), a summary item "n of m lines verified" (`bom-verified-count`), data-testid `bom-verified` on each marker; all existing test ids kept. `viewer/README.md` bom.json contract line updated. Test: `tests/test_bom_verified_js.py` (node, skipped if node is missing).

## Decision: missing record
The schema (`bom_verified`, items.verified optional) and gate T8 say only "not verified" for an absent record; nothing calls it an estimate. So rows without a record show "-" (title "No verification record"), and the core count is named `unverified_count`, not `estimate_count`. If the owner wants the word "estimate", it is one string in `verifiedMark`.

## Data contract (bom.json)
Existing keys unchanged; added: `verified_count`, `unverified_count`; each row gains `verified`: `{by, date, method, evidence?}` or null. Old bom.json without these still renders (viewer falls back to counting rows, checked with a mocked file).

## Results
- New tests, test_build_index_design.py (pinned numbers) and related: 18 passed (`test_output_focused.txt`).
- Totals identical origin/main vs branch for concept-a-reborn (1418.57, MVP 1418.57, left 581.43, attempts 2, 55 rows; 40 verified, 15 not) and c172-rc (0.0, 17 unpriced) (`totals_*.txt`).
- Fast suite `-m "not slow"`: 13 failed, 1973 passed, 17 skipped (`fast_suite_branch.txt`). The same 13 ids fail on an origin/main worktree (`failing_ids_on_origin_main.txt`): 7 in test_baseline.py, test_design_propose::test_stale_baseline_note_real, 2 in test_overlay_baselines.py, 3 test_gates tiers_0_5_unchanged (c172-rc, concept-a, concept-a-reborn). Pre-existing, none caused by this change.
- `node --check` on lib.js and bom.js: ok.
- Headless Edge, own server port 8791 serving a COPY of viewer/ with data built to a temp folder from this branch (viewer/data is stale, so not used); server stopped, no listener left, temp folders and worktree removed: totals as pinned, "40 of 55 lines verified", 55 markers (40 badges), title "verified 2026-11-21, by browser, checked by ...", mocked unpriced row leaves the mode working with the error box, old-schema json shows "0 of 55", c172-rc loads (0 of 17), 0 page errors. Screenshot `T190_data/bom_1500.png` read: layout fine.

## Look first
`budget.py` the `_ok_number` branch (a bad qty with a valid price is now unpriced; before it raised), then `bom.js` markCell.

## Not checked
- The repo's own playwright BOM test (test_viewer_model.py, slow) was skipped: its Chromium is not installed (Edge was used instead). Existing mocked rows have no `verified`, which the viewer handles, but that test was not run.
- The JS node test was not run against the pre-change lib.js (it would fail on the missing export by construction).
- Dark theme and the 375 px width not viewed.
- A bad value reaching bom.json is also a schema violation; whether the gate should reject it is outside this change.
- Verified-record dates were not checked against the 'max age' gate.

## Agree with the repo owner before a PR
The "-" versus "estimate" wording; the `unverified_count` name; that a bad qty is treated as unpriced; the 13 pre-existing failures on main.
