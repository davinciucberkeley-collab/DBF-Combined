# T-266 hangar re-import at 1b61b327 (D-286), LOCAL, NOT COMMITTED (2026-12-21)

Outcome: import done and main's held values re-applied, but NOT committed: the branch breaks 3 claims and 1 test that pass on origin/main, caused by hangar core lagging the D-286 mass formula (a core change, outside a designs-only PR). Nothing pushed, main untouched. Raw outputs: `T266_data/`.

## Where
Worktree `C:\Users\dillo\Downloads\Berkeley\Fall\Capstone\dbf-hangar-reimport`, branch `design/concept-a-reborn/reimport-d286` created from origin/main 378d740 (fetched). Working tree holds 4 modified files in `designs/concept-a-reborn/` (CHANGELOG.yaml, claims.yaml, import-report.json, plane.yaml), uncommitted. Meshes unchanged.
Runner: venv python of the main checkout with `PYTHONPATH=<worktree>/core` (the installed package points at the main checkout's core/; verified `hangar.__file__` resolves to the worktree). `plane` = `python -c "from hangar.cli import main; ..."` with that PYTHONPATH, cwd = worktree.

## Commands (all exit 0 unless noted)
1. `plane import dbf --dbf-root ../DBF-Combined --concept A --id concept-a-reborn` (source HEAD 1b61b327)
2. `plane claim import-dbf ../DBF-Combined A designs/concept-a-reborn` (115 claims, 209 parameters)
3. Re-applying what main holds and the importer overwrote, each by `plane design set` (script, about 200 logged edits in CHANGELOG.yaml, why text starts "T-266"): remove bom r09 (importer emits qty 0); requirements.mtow_g 1979 (importer 1470); max_thrust_n 11.7 on prp-001-ll/lr/ul/ur (importer 8.81); description (main's text with D-283 to D-286: 1.9788 kg predicted, stall 17.95 vs 18); unit_cost_usd w02 68.33, v02 23.53, v03 134.17, s2 7.38 and s2 url (main's 2026-12-18 vendor reads, W36-S1, U20.15; source BOM-A.csv has 63.34 / 22.83 / 129.01 / 5.37); the W36-S1 2026-12-18 verified records on 22 lines (by/date/method/evidence); build stage note on 48 steps and tool on 47 steps (main's U20.1-5 text; source a_build_steps.py changed only the E7 check text since a77e7de4, which the stage note does not carry). Source wins and is kept for: b03 url (amazon dp B09K7G51KJ), verified dates on v07 / b03 / s1 (2026-12-09), sha strings. After this, a structural diff against main shows only those source-newer items plus the sha strings.
4. `plane design validate`, `plane claim check`, `plane bom cost`, `plane baseline check` on origin/main state (before) and on the branch (after): `T266_data/main_*.txt`, `branch_*.txt`.
5. pytest (venv python, PYTHONPATH as above).

## Before / after
| Item | origin/main | branch |
|---|---|---|
| claims in claims.yaml | 115 | 115 |
| claim check STALE (printed as WARN) | 12 | 5 |
| claim check FAIL | 0 | 3 |
| claim check SKIP | 5 | 9 |
| claim check PASS | note line unchanged "40 PASS recomputed, 58 PASS read from source" on both (the line is printed on both runs; per-claim PASS not separately counted) | same note line |
| validate FAIL / WARN / PASS | 45 / 15 / 809 (246 not checked, 4 n/a) | 48 / 8 / 809 (250 not checked, 4 n/a) |
| validate FAIL rows added | | CL-A-MASS-PRED, CL-A-MASS-GATE-ROOM, CL-A-MASS-USER (only these 3) |
| hangar mass (T3.mass) | 1714 g vs MTOW 1979 g PASS | same |
| `plane bom cost` | $1421.16, 57 lines, 11 unverified | $1421.16, 57 lines, 11 unverified (goods only; team total $1,982.94 is from bom_a.py, not checked in the hangar) |
| baseline check | Known 290 (FAIL 45, SKIP 245), Regressions 9, Improvements 1 | Known 297 (FAIL 48, SKIP 249), Regressions 20, Improvements 5; baseline.json NOT refreshed |

## Claim check FAIL (3) and SKIP (9), cause
- CL-A-MASS-PRED, CL-A-MASS-GATE-ROOM, CL-A-MASS-USER FAIL: `TypeError: mass_pred() missing 1 required positional argument: 'gate'`. D-286 / AM-230 changed the formula to m = basic x growth / (1 - overrun) and dropped the `gate` input; hangar `core/hangar/calcs/concept_a.py` `mass_pred(basic, gf, over, gate)` still returns basic*gf + over*gate. Fix is Tristan's core change (new formula, no gate argument). Main passes only because its claims.yaml is the D-283 snapshot (stored 1.9625 kg, recomputes 1.9788 as WARN).
- CL-A-TW-FRESH-PRED, CL-A-TW-SAG-PRED, CL-A-WINDOW-PRED, CL-A-CRUISE-AVAIL, CL-A-STALL-PRED SKIP: input CL-A-MASS-PRED has no confirmed value (cascade of the 3 FAILs; these were WARN/recomputed on main).
- CL-A-HORN-RIB-COUPON, CL-A-HORN-STALL-STEP, CL-A-ELEVON-TORSION-COUPON, CL-A-HORN-STALL-BENCH SKIP: no calculation, proposed not verified (same 4 on main).
- CL-A-WINDOW-MASS-STATIC is not skipped (no `window_mass_static` skip appears on either side).
- The remaining 5 WARN (CL-A-CG-TRIM-AFT, CL-A-TW-FRESH-GATE, CL-A-TW-SAG-GATE, CL-A-WINDOW-GATE, CL-A-STALL): stored value differs from the hangar recompute (also WARN on main).

CALC-A-STALL-PRED: now `function: stall` (was `stall_pred`). On the branch CL-A-STALL-PRED is still SKIPPED, but for a different reason: its input CL-A-MASS-PRED fails (above). On main it is SKIPPED with "calc function 'stall_pred' is not registered". Once `mass_pred` is fixed in core it should run (not verified, not run).

## Validate FAIL (48), causes
45 as on main: 22 T8.bom.verified (age over 30 days, e.g. w04 37 days by BOM-A.csv @ 1b61b327), 2 T1.point_mass_location (hrn-001 87.1 g = 5.1 % limit 3 %; total 115.0 g = 6.7 % limit 5 %), T3.static_margin (16.4 % MAC, NP 59 mm, CG 22 mm vs 5-15 %, hangar method), T8.bom.line avn-007 / avn-012, T7.wiring rows, others as on main (not individually re-diagnosed; the FAIL lists differ only by the 3 new rows). T3.mass PASS (1714 g vs 1979 g).

## Tests
Full `-k "concept_a or design or import"` run exceeds the 10 minute limit (killed at 590 s, exit 124, about 25 % done, one F seen: test_claims_json_carries_graph_numbers). Narrowed to the files that reference concept-a: `tests/test_build_index_design.py tests/test_claims.py tests/test_concept_a_reimport.py`.
- origin/main (changes stashed): 69 passed, 1 skipped, 1 deselected.
- branch: 1 failed, 68 passed, 1 skipped, 1 deselected. FAILED `tests/test_build_index_design.py::test_claims_json_carries_graph_numbers`: `c["limit"]` is None for CL-A-MASS-PRED (TypeError at line 249) because the claim now fails. Passes on main, fails on branch.

## Why not committed
Passing test and 0 failing claims on main become 1 failing test and 3 failing claims on the branch, and fixing it needs a hangar `core/` change that a designs-only commit may not carry. Not tuned around.

## Not checked
Other test files (about 75 % of the filtered run never completed; test_calcs_concept_a, test_import_dbf_*, test_design_edit, test_gates, test_discipline_gates etc. not run to completion); viewer; baseline.json refresh (not run, would hide the regressions); PROVENANCE.md row (outside designs/); the stage text for step 49 (unchanged); per-claim PASS count; whether the 5 source-newer BOM dates / b03 url have been verified against vendor pages.

## Options for Dillon / Tristan
(a) Tristan updates `mass_pred` in core to the D-286 formula, then commit this working tree as is; (b) keep the old claims.yaml (D-283) on main and re-import only plane.yaml parts, which would leave claims stale.
