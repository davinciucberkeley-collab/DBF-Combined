# T-288 H2b: hangar tests, pull request checks, and what the viewer shows for concept A (2026-12-22)

Scope: find and diagnose only. Nothing was fixed. No tracked file was changed.
Raw outputs: `redesign/qp/A/mechanism/out/T286_data/H2b/` (called `H2b/` below).
Checkouts: (M) `dbf-hangar-audit` at 378d740, (V) `dbf-hangar` at 3c3df4d (PR 24), (H) `dbf-hangar-homefix` at 1456504 (PR 25). "R" = the uncommitted re-import in `dbf-hangar-reimport`.

## 1. Checks run

| Check | Result | Raw output |
|---|---|---|
| `pytest` on concept A test files, `-m "" -n 4` | Aborted: one xdist worker died ("node down"), then the runner crashed. Not a test result. | `H2b/pytest_concept_a.log` |
| `pytest tests/test_concept_a_param.py::test_no_swept_pose_failures_remain -m "" -n 0` | 1 passed, 466 s | `H2b/pytest_swept.log` |
| Same files one at a time, `-n 0` | see table below | `H2b/pytest_by_file.txt`, `H2b/pytest_<name>.log` |
| `gh run list / pr list / pr checks 24, 25 / run view --log-failed` | main nightly red; both pull requests green | `H2b/ci_main_51034014811_failed.log` |
| `plane build-index --out H2b/index_main --design concept-a-reborn` with (M) | built; 806 PASS, 48 FAIL, 250 SKIP, 15 WARN | `H2b/index_main/`, `H2b/index_main_summary.txt`, `H2b/skips_main.txt` |
| Same code on a scratch copy of R | 806 PASS, 51 FAIL, 254 SKIP, 8 WARN | `H2b/index_reimport/`, `H2b/index_reimport_summary.txt` |
| R with `mass_pred` patched in memory only | 814 PASS, 48 FAIL, 249 SKIP, 8 WARN | `H2b/try_mass_fix.py`, `.log` |
| Number scan of viewer copies in M, V, H | stale numbers found | `H2b/numbers_{M,V,H}.txt` (script stops early on one character; the lines quoted below were read from its output or with `H2b/ctx.py`) |
| `make_hangar_sections.py` into a scratch folder, diffed with V `viewer/xp` | 36 files differ (6 stale, 30 flight files) | `H2b/make_hangar_sections_scratch.txt`, `H2b/xp_gen_vs_V.txt` |
| BOM verification dates per line | 13 dated lines fail by 2026-12-23 and more later | `H2b/bom_ages.py` |

Test files run one at a time on (M), `-m "" -n 0`. No failing assertion was seen in any of them.

| File `tests/test_<name>.py` | Result |
|---|---|
| concept_a_reimport | 5 passed |
| concept_a_rules | 13 passed |
| calcs_concept_a | 50 passed, 1 skipped |
| import_dbf_reimport | 15 passed, 2 skipped |
| import_dbf_v2 | 15 passed, 3 skipped |
| importer_pinch_pairs | 15 passed |
| concept_a_param (swept-pose test deselected, run alone above) | 8 passed, then stopped by my 1500 s time limit (rc 124); the rest did not finish |
| claims | 47 passed, 1 skipped |
| parts_json | 6 passed |
| viewer_static | 1 passed, 12 skipped (the browser tests) |
| build_index_design | 18 passed |
| tools_js | 21 passed |
| pose_pockets | 6 passed |
| set_interference_pairs | 4 passed (finished after the hand-back) |
| interfaces | 9 passed, 2 skipped (same) |
| screws | 8 passed (same) |
| cut_pockets | 12 passed (same) |

## 2. Findings, most serious first

No BLOCKER in this lane. (H1 reports a design BLOCKER, the motor cant; see `2026-12-22-audit-H1-hangar-validate.md` H1-1.)

### H2b-1  Hangar main is red every night: BOM price checks age past 30 days
- Severity: MAJOR.
- Evidence: scheduled `validate` run 51034014811 (2026-12-22, sha 378d740): jobs `baseline (ubuntu-latest)`, `baseline (windows-latest)`, `full-run` failed; all 6 `validate` shards passed. The log lists 11 rows `T8.bom.verified.{r03,r10,r15,t12,t2,t3,t4,t6,t7,t8,t9}` as "not in baseline". Run 50784361556 (12-21) failed on 8 of them. 12-19 and 12-20 passed. Ours: yes, all in `concept-a-reborn`.
- Cause: `standards/gate-thresholds.yaml:34-37` allows 30 days. The design carries the dates of the a77e7de4 import. Dated lines start failing: w04 12-15, w05 12-16, r14 12-18, 8 lines 12-21, 3 lines 12-22, t1 and t11 12-23, v06 and w11 12-30, 6 lines 01-08, 22 lines 01-18 (`H2b/bom_ages.py`). So the job stays red and gets worse.
- Fix (two parts):
  1. Data: after the seller re-read, put the new dates in `redesign/qp/A/BOM-A.csv`, re-import (H2b-3). Re-run `plane baseline check concept-a-reborn`. Pass: no `T8.bom.verified` row for a re-read line.
  2. Lasting (hangar core pull request, Tristan decides): a row that fails only because time passed should not fail the nightly baseline. For example `plane baseline check` reports `T8.bom.verified.*` age rows as warnings, as the test at `tests/test_concept_a_param.py` already filters them. Without this, any design goes red 30 days after its last read.
  - Do not add these rows to `baseline.json`. That hides real staleness.
- Owner: DBF-Combined source + hangar designs data; hangar core (pull request).
- Confidence: high (CI log and dates read). The 11 lines with no verification at all are in the baseline; H1-4 covers them.

### H2b-2  The hangar's committed concept A is an old import; the viewer shows old numbers
- Severity: MAJOR.
- Evidence: `designs/concept-a-reborn/import-report.json:11` commit a77e7de4 (M). Built data (M): tier 9 SKIP; claims 73 PASS, 10 STALE, 5 PROPOSED of 88 part claims; cruise 203.4 s (`CL-A-CRUISE-AVAIL`, shown "to re-check"), not 231.6 s; 12 WARN rows "stored X, recomputes to Y".
- Cause: no re-import has been merged since D-277.
- Fix: do not commit R as it is. Re-import from the DBF-Combined commit that holds the audit fixes, after H2b-3's core change. Pass: tier 9 has no FAIL, only the 4 coupon SKIPs; `CL-A-CRUISE-AVAIL` shows 231.6 s (or the then-current value).
- Owner: hangar designs data.
- Confidence: high.

### H2b-3  The waiting re-import (R) adds 3 FAILs and is already out of date
- Severity: MAJOR.
- Evidence: R is 4 modified files, 0 commits, in `dbf-hangar-reimport` (branch `design/concept-a-reborn/reimport-d286`). Its `import-report.json` commit is 1b61b32, before 54a66da9 (D-288). R's `claims.yaml:493` and `:4193` hold hover 161.7 s; current is 141.7 s. Built R: 3 FAIL `T9.claim.CL-A-MASS-PRED / MASS-GATE-ROOM / MASS-USER`: `mass_pred() missing 1 required positional argument: 'gate'`; 9 tier 9 SKIPs. On the home page the mass figure then falls back to "Modelled parts 1,714 g" and the badge reads "1 of 88 part claims failing".
- Cause: `core/hangar/calcs/concept_a.py:93-94` still computes `basic * gf + over * gate`. DBF-Combined `redesign/qp/A/proofs/claims_a1_flight.py:78-80` computes `basic * gf / (1 - over)` (D-286). Same finding as H1-5 and H2a-1.
- Fix (hangar core pull request): replace with
  `def mass_pred(basic, gf, over, gate=None): return basic * gf / (1 - over) if gate is None else basic * gf + over * gate`
  Then re-import from current DBF-Combined and refresh the baseline. Keep the old branch for the golden tests (`tests/test_calcs_concept_a.py`).
- Pass check: tried in memory on R: the 3 FAILs go, tier 9 keeps only `HORN-RIB-COUPON`, `HORN-STALL-STEP`, `ELEVON-TORSION-COUPON`, `HORN-STALL-BENCH` as SKIP. `STALL-PRED` computes too. 4 stored-value WARNs and the CG WARN remain (H2a-2, H2a-3).
- Owner: hangar core (pull request) then hangar designs data.
- Confidence: high for the formula. The golden tests were not run against the patch.

### H2b-4  The copied Explorer sections (simulations, proof chain, decision story) are stale in all three checkouts
- Severity: MAJOR.
- Evidence (V; M and H hold the same numbers or older):
  - `viewer/xp/index.html:216`: "203.4 s EST ... margin +0.88 %". Current 231.6 s, +14.9 %.
  - `viewer/xp/index.html:176, 212, 221, 231`: "$1,982.94". Current $1,983.71. Line 212 also "Order 1 $925.73", current $926.51.
  - `viewer/xp/index.html:213`: proof build dated 2026-12-09, D-286.
  - `viewer/xp/proofs/data/graph.js` and `readable.js`: cruise 203.36 s, hover 161.7 s, no 141.7 s, no D-288.
  - `proofs/app.js`, `site.js`, `viewer.js` differ only in cache tags.
  - Right in V: mass 1.979 kg, stall 17.95 vs 18, 0 of 114 claims.
- Cause: `redesign/site/make_hangar_sections.py` was last run at 9157cb07 (`PROVENANCE.md:146-149`). PR 24 added dark plots only.
- Fix: first do H2b-5. Then, after the Explorer is rebuilt for the audit fixes, run
  `python -I redesign/site/make_hangar_sections.py <worktree of a hangar branch>/viewer`
  and update the commit hash in the hangar `PROVENANCE.md:146-149`. Do not edit `xp/` by hand. The script deletes `xp/` first, so check that the three `*-dark.png` plots from PR 24 are still there (they are in the scratch output: the only differences from V are the 6 text files and 30 flight files).
- Pass check: `grep -c "1,982.94" viewer/xp/index.html` gives 0; `graph.js` contains 141.7 and 231.62; no user path (H2b-5).
- Owner: hangar viewer (our branch).
- Confidence: high (generator output diffed).

### H2b-5  Re-running the section script puts a local Windows user path back into 30 public files
- Severity: MAJOR.
- Evidence: scratch output: 30 of the `xp/assets/sims3d/flight_*.json` files hold `meta.setup.cfg.cmd_file` with `C:\Users\<name>\...`. V and M: 0. DBF-Combined `redesign/site/assets/sims3d/` also holds it in 30 files. `PROVENANCE.md:148` says the hangar strip was a one-off script and a re-run "brings it back".
- Cause: the generator copies `assets/sims3d` unchanged.
- Fix: in `make_hangar_sections.py`, after the `TREES` copy, load each `OUT/assets/sims3d/*.json`, delete `meta.setup.cfg.cmd_file` if present, write it back in the same compact form. Better also strip it at the source in `redesign/qp/A/sims3d/` export (DBF-Combined's own public page carries it).
- Pass check: `grep -rlE "Users[\\/]" <viewer>/xp/assets/sims3d` returns nothing.
- Owner: DBF-Combined source.
- Confidence: high.

### H2b-6  Team reel on hangar main shows old numbers; the fix waits in pull request 24
- Severity: MAJOR.
- Evidence: M `viewer/reel/index.html:180` "203.4 against 201.6 s, +0.88 %", `:187` "12 claims", `:197-204` "$1,982.94 ... $17" and "$1,634.47 + $365.53", `:220` "$925.73". (H) has the same old reel. (V) is current: 11 claims, $1,983.71, $1,635.24 + $364.76, $926.51.
- Cause: PR 24 is not merged.
- Fix: merge PR 24 (Tristan). It is MERGEABLE, CLEAN, all checks green, no review yet. PR 25 touches other files.
- Pass check: hangar main `viewer/reel/index.html` shows $1,983.71.
- Owner: Dillon / Tristan.
- Confidence: high. The screenshot pictures inside the reel were not inspected.

### H2b-7  Dillon's local copy shows 6-day-old built data
- Severity: MAJOR.
- Evidence: (V) `viewer/data/index.json` `generated_at` 2026-12-16T10:55Z: 816 PASS, 38 FAIL, 250 SKIP; BOM total $1,408.30. A fresh build gives 48 FAIL and $1,421.16.
- Cause: `viewer/data/` is a git-ignored build output; nothing rebuilds it on the laptop.
- Fix: after the changes, in (V): `plane build-index --out viewer/data`. Pass check: `generated_at` is today and the FAIL count matches the public site. The public Pages site is built from main daily and is not affected.
- Owner: local setup.
- Confidence: high.

### H2b-8  The hangar budget view reads as if $578.84 were left and two airframes fit
- Severity: MAJOR.
- Evidence: built BOM data (M): total $1,421.16, "Left under cap $578.84", "Build attempts 2" (`viewer/modes/bom.js:16-18`); home figure "Goods, before tax $1,421 of $2,000". Ours: $1,983.71 of $2,000, margin $16.29, two airframes do not fit (`redesign/qp/A/bom_a.py:25-32`, `MANUFACTURING-STRATEGY.md`).
- Cause: `core/hangar/budget.py:35-79` `summarize` adds priced lines only: no 10.25 % tax, shipping, FAA fee or crash reserve. `attempts = 1 + floor(remaining / consumable)`.
- Fix (hangar core pull request): let a design give tax rate, shipping/fees and reserve (the importer can fill them from `bom_a.py`), and compute remaining and attempts from the full total. Smaller fix if refused: label the BOM page "goods only, before tax, shipping and reserve" and drop "Left under cap" and "Build attempts".
- Pass check: BOM page total $1,983.71 and left $16.29, or no "left"/"attempts" figures.
- Owner: hangar core (pull request).
- Confidence: high on what is shown.

### H2b-9  The "rejected" badge cannot turn to "accepted" with the current rules
- Severity: MAJOR (decision needed).
- Evidence: `core/hangar/design.py:116-118`: accepted only if no row is FAIL and no row is SKIP unless `not_applicable`. (M) has 250 such SKIPs, 0 marked not_applicable (`H2b/skips_main.txt`): 150 `T2.joint_rf` (rating derived, not sourced), 37 `T2.joint_load` + 37 `T2.sim_drop_loads` (placeholder ratings), 10 `T1.kinematic_link`, 1 `T2.fea_strength` (17 printed parts, no stress result), 9 `T3`, 1 `T7.electrical_rating` (no `max_current_a`), 5 `T9` (4 coupons need built hardware; STALL-PRED).
- Cause: the badge is `card.accepted` (`index.py:305`, `viewer/app.js:129-130`). The `status` text "designed" is separate.
- Fix: Dillon and Tristan decide the target. "0 FAIL, every SKIP explained" is reachable. "accepted" is not, before coupons are tested. If it is wanted: (a) core pull request: rows whose message says "not applicable" (cruise_stall_ratio, tail_volume, trim, wing_loading) set `not_applicable`; (b) data: `propulsion.prop_diameter_mm`, `max_current_a`, `flight.transition_speed_mps`, sourced joint ratings, run `plane fea concept-a-reborn --all`; (c) coupons stay SKIP until tested.
- Owner: Dillon decision; then hangar core and designs data.
- Confidence: high on the rule and counts. I did not check each rating.

### H2b-10  What must be true for each remaining red mark (M)
- Severity: MAJOR (summary; causes and exact fixes are in H1 and H2a, not repeated here).

| Viewer shows | Passes when | See |
|---|---|---|
| Badge "rejected" (list, header, Compare) | H2b-9 | |
| T1 point_mass_location, 2 rows | each lumped mass at most 3 % of mass, all together at most 5 % | H1-9 |
| T3 static_margin 16.4 % | hangar margin within 5 to 15 % of MAC (`design-standards.yaml:75-79`) | H1-3 |
| T7 wiring, 15 rows | each segment within 5 mm of an envelope, or `exposed_ok` with a reason | H1-7 |
| T7 transport | each group fits `[1200, 500, 400]` mm (`plane.yaml:25`); now 438 > 400 on one side | H1-12 (prop park angle) |
| T7 assembly.once, assembly.touch | each part added once; wng-010 attached to something already there | H1-11, H2a-12 |
| T8 bom.line avn-007, avn-012 | each bought part has a BOM line | H1-10, H2a-11 |
| T8 bom.verified, 25 rows today | each line has `verified` no older than 30 days | H2b-1, H1-4 |
| Home "Part claims failing 0 of 88, 15 not confirmed" | every part claim computes PASS or FAIL (STALE and PROPOSED count as not confirmed, `home.js:126-127`) | H2b-2, H2b-3; the 4 coupons stay "not confirmed" |
| Home "Predicted mass 1,979 g, to re-check" | `CL-A-MASS-PRED` computes PASS (`home.js:132`) | H2b-3 |
| Limits page tags "inputs changed" / "proposed" | same | H2b-2 |
| Stress mode: 17 parts "not run" | stored `plane fea` results that match the part hash (`modes/stress.js:12-17`) | H2b-9 |
| Scorecard mass 1,714 g | not a failure: it is the CAD parts without growth and build overrun | H1-2 |

With 1,714 g against 1,979 g predicted, the weight-based checks run on the wrong mass (H1-2).

### H2b-11  The "known" failing swept-pose test does not fail on current main
- Severity: NOTE.
- Evidence: passed alone at 378d740 (466 s). The nightly full run on the same sha passed all 6 test shards. It did fail at the head of pull request 23 on BOM age rows (`docs/audits/2026-12-20-R3-records-review.md:32`); the test now excludes `T8.bom.verified.` rows. Local hangar `main` is 501 commits behind `origin/main`, so a run from it would use old code.
- `concept-a-param` is not our design. It is the hangar's parameter-driven copy of its own `concept-a` hand import (`PROVENANCE.md:137`), and the baseline job skips it as archived. It says nothing about interference in our CAD. There is no swept-pose interference to fix from this test.
- The test needs about 8 minutes and large memory. In my 4-worker run one worker died. Run it with `-n 0`.
- Fix: none.

### H2b-12  Leftover dates in our Explorer source
- Severity: MINOR.
- Evidence: `redesign/site/app.html:428` (generated `xp/index.html:176`) "now $1,983.71 (bom_a.py, 2026-12-09)" and `:483` (`:231`) "$16.29 left (2026-12-09)": that total is from D-287, 2026-12-21. `:1250` "2026-12-09 (D-286)" and `:1255` "0 FAIL of 114 as of 2026-12-09 (D-286)" sit next to a 2026-12-21 D-288 statement at `:1251`.
- Fix: change those four dates to 2026-12-21 (D-288), then `tools/refresh.py` and H2b-4.
- Owner: DBF-Combined source.
- Confidence: high.

### H2b-13  Open hangar branches
- Severity: MINOR.

| Branch | State (vs origin/main 378d740) | What it needs |
|---|---|---|
| `std/dillon-sims-dark-plots` (PR 24) | 4 ahead, 0 behind, green | review and merge |
| `std/dillon-home-load-message` (PR 25) | 13 ahead, 0 behind, green | review and merge |
| `design/concept-a-reborn/reimport-d286` | 0 commits; 4 uncommitted files | redo per H2b-3; then commit, push, pull request |
| `.../reimport-d284` (local) | 4 ahead, 166 behind | superseded by a new import; drop after it merges. Its two `mtow_g` commits and the 11.7 N thrust commit should be checked against the new import (H2a-8) |
| `.../reimport-d274`, `.../concept-a-reborn-import-dbf-combined` (local) | 3 ahead / 367 behind; 6 ahead / 498 behind | superseded; drop |
| `.../bom-budget-mode`, `.../build-sequence-mode` (local) | 3 and 9 ahead, 364 behind | superseded: main already has `viewer/modes/bom.js` and `build.js`; drop |

Dropping local branches is Dillon's call.

### H2b-14  The older `concept-a` design is also listed and tagged "Concept A"
- Severity: NOTE.
- Evidence: (V) built index: `concept-a`, status designed, not archived, 1,273 g, tiers 2, 3, 7, 8 FAIL. `viewer/tools.js` gives it the Concept A extras too.
- Fix: if "every concept A failure" includes it, ask Tristan to set it `status: retired` (hidden unless `?archived=1`). It is the hangar's hand import, not our design.
- Owner: Dillon decision.

## 3. Checked and found sound
- Pull requests 24 and 25: every check passes (two skipped jobs are the Pages build and deploy, expected on a branch).
- Pages deploy on main: green (last 2026-12-22T23:43Z).
- All 6 unit test shards in the 2026-12-22 nightly full run: passed. The only red is the baseline job.
- Reel in (V): $1,983.71, $16, $1,635.24 + $364.76, $926.51, 11 claims under 5 %, stall 17.95 vs 18, mass 1.979 kg, 0 of 114.
- Home 3-D model `viewer/reel/assets/concept-a.opt.glb` and `viewer/xp/assets/concept-a.opt.glb` have the same hash as DBF-Combined `redesign/site/assets/concept-a.opt.glb`.
- Default design is `concept-a-reborn` (`viewer/tools.js`).
- Committed (V) and (M) flight files carry no user path.

## 4. Not covered
- The last tests of `test_concept_a_param.py` (cut off at 1500 s). Re-run without a time limit.
- Other files that mention concept A and were not started here: `airfoil_names, archived_designs, bench, cad_overlay_guard, cli_startup, design_blank, design_edit, discipline_gates, expressions, fea, fea_hash, gates, geom_kernel, lazy_mass, pdl, pdl12, pdledit_text, placement_planform_ratings, seed, select_tests, spar_bending, studio, u440_types_cost, ux_errors, yamlfast, adapters`. The nightly full run on the same sha passed them.
- Browser behaviour: no page was opened. What the viewer shows is read from the code and the built JSON.
- `viewer/film` and `viewer/pictures` stream media from the DBF-Combined Pages site; that media was not checked.
- Teammates' branch views (`plane build-branches`) were not built.
- Numbers inside images (reel screenshots, plots) were not read.
- Local run had no `aerosandbox`, so `T3.dynamic_modes` shows SKIP locally; CI installs it.
