# Verification V3: hangar findings H1, H2a and H2b (T-295, AM-451)

Date 2026-12-22. Verifier: a fresh reviewer (Opus 5.6). Nothing was fixed. No simulation was run.
Raw outputs: `redesign/qp/A/mechanism/out/T286_data/V3/` (called `V3/` below). Hangar paths are relative to `dbf-hangar-audit` (main, 378d740). Proof, CAD and BOM paths are relative to `redesign/qp/A/`.
Scratch copy: hangar main from `git archive` plus `H2a/hangar_trial.patch`.

## 1. Summary

43 findings checked: **32 CONFIRMED, 11 CORRECTED, 0 WRONG, 0 NOT CHECKABLE.** H2a's comparison table and recipe (2 more rows below) are also confirmed.
Every finding is a real problem. The corrections are about causes only partly named (H1-2, H1-3), fixes that would not work as written, and numbers that are off.
The hangar will not be fully green after all fixes. At least one hidden problem becomes a visible FAIL: the hover yaw row (section 5).

## 2. Findings

| Id | Verdict | What I checked myself | Correction or caveat |
|---|---|---|---|
| H1-2 | CORRECTED | Recomputed with the hangar's own `strip_planform` (`V3/whatif.txt`, `strip21.txt`, `slot.txt`); re-ran validate with all masses scaled to 1978.8 g (`validate_scaled.txt`) | Mass gap and stall FAIL are right. The dropped "centre strip" is the wing core nose, not the trailing-edge strip. See 3.1 |
| H1-3 | CORRECTED | `checks.py:1190-1210`, `T145_data/np_d280.txt`, `aero_s5010.py:78`; margins recomputed (`np_cg_box.txt`) | The missing propellers explain about 6 mm of the 13.3 mm, not all of it. See 3.2 |
| H1-4 | CONFIRMED | `gates/sourcing.py:99-116`; ages recomputed from the dates | 14 aged and 11 never verified = 25 today |
| H1-5 | CONFIRMED | `calcs/concept_a.py:93` against `claims_a1_flight.py:78-80`; patched run | Same as H2a-1, H2b-3 |
| H1-6 | CONFIRMED | `dbf_claims.py:25`; claim check after the full recipe: 0 WARN | Same as H2a-2, H2a-3 |
| H1-7 | CORRECTED | Put our CAD wire routes through the gate's 5 mm rule (`wires.txt`, `wires_cover.txt`) | Routes alone fix none of the 15 rows. See 3.3 |
| H1-8 | CORRECTED | Same scripts as H1-2; `dbf.py:564` | The cause is right. The core change must bridge the slot at y 23 mm. The WARN stays at -2.9 %. See 3.1 |
| H1-9 | CORRECTED | 35.7 g and 29.3 g recomputed; `cad/amodel/electrical.py:1627-1763` | The masses per wire do exist. See 3.4 |
| H1-10 | CONFIRMED | `dbf.py:78`, `dbf_blocks.py:21`, `parts-a.csv` | |
| H1-11 | CONFIRMED | `_dbf_dump.py:59`, `a_assembly_plan.py:113`, `interfaces.json` | Dropping `SPAR_BENCH` breaks `tests/test_build_index_design.py:288-295`: 48 stages become 44. Change the test in the same pull request |
| H1-12 | CORRECTED | Turned the props and called the gate's own box code (`park_obb.txt`): 393.4 x 498.0 x 950.0 mm, fits | The conclusion is right. Without props I get 393.4 x 492.2 x 950, not 474 |
| H1-13 | CONFIRMED | `gates/mechanisms.py:507-510`, `dbf.py:614-615`; `four_bar` is in the schema | The fix is not built, so new rows may appear |
| H1-14 | CONFIRMED | `baseline_patched.txt`; CI installs the `aero` extra (`validate.yml`) | Install it here before the baseline refresh, or the refresh is refused (section 6, item 8) |
| H1-15 | CORRECTED | Counted the rows; ran three "not checked" gates with the missing data added (`yaw_after_fix.txt`) | Installing aerosandbox does not close `T3.dynamic_modes`. Two rows turn FAIL when the data is added. See 3.5 |
| H2a-1 | CONFIRMED | Claim check on the patched copy; three older designs still 93 PASS | |
| H2a-2 | CONFIRMED | Did step 1 on a scratch copy as written: `run_all.py` exit 0, 110 claims, 0 failing | All cited lines are right. More places to update: see 3.6 |
| H2a-3 | CONFIRMED | Same run: CL-A-CG-TRIM-AFT = 27.59 mm. `pack_g` feeds only this claim and `davinci_verify_a.py:58-59` | |
| H2a-4 | CONFIRMED | `claims/graph.py:266-281`; own test (`patch_probes.txt`) | The fix covers only half the hole. See section 4, defect 3 |
| H2a-5 | CONFIRMED | `calcs/__init__.py:13`; count goes 40 + 58 to 30 + 68 on main | |
| H2a-6 | CONFIRMED | 52 / 58 / 4 recounted; `gen_params_a.py` 203, 209, 258, 268 against the D286 report | |
| H2a-7 | CORRECTED | Listed all 29 `DOC` ratings against our interfaces (`ratings18.txt`): 18 do not match | The pass check is wrong. See 3.7 |
| H2a-8 | CORRECTED | Read the patch; compared with H1-2 | `mtow_g` = 1979 makes `T3.mass` pass by construction. See section 4, defect 1 |
| H2a-9 | CONFIRMED | R `claims.yaml:493` and `:4193` hold 161.7 | |
| H2a-10 | CONFIRMED | Ran `bom_a.py` with the prices changed: $1,994.90, margin $5.10; with S2, $1,997.11, margin $2.89 | I did not open the seller pages |
| H2a-11 | CONFIRMED | Counted on `parts-a.csv`: 20 parts lose the link | The line is `dbf.py:78`, not 80 |
| H2a-12 | CONFIRMED | As H1-11 | Prefer H1's fix (leave out `SPAR_BENCH`). "First time only" leaves stage A2 empty |
| H2a-13 | CONFIRMED | Patched run shows "awaits planned test T-A-HORN-RIB" | The new text makes 4 baseline rows "not in baseline". See section 4, defect 4 |
| H2a-14 | CONFIRMED | Set `DBF_COMBINED` to the scratch source and ran two of the files: 2 failed, 68 passed, 1 skipped (`pytest_env_dbf.txt`) | The failures are the frozen counts (93 claims against 110), as H2a says |
| H2a-15 | CONFIRMED | `cli.py:370,372` | |
| H2a section 3 | CONFIRMED | Re-ran `compare_calcs.py M`: output identical | |
| H2a section 4 | CONFIRMED | Ran the claims part of the recipe end to end (`claims_endtoend.txt`): exact text, exit 1 | Pull request 1 must land before the data: on the old core the new claims give 3 FAIL and 9 SKIP |
| H2b-1 | CORRECTED | Dates recomputed; CI run 51034014811 read | The table says 13 dated lines fail by 12-23. It is 16. The text below the table is right (3 + 8 + 3 + 2) |
| H2b-2 | CONFIRMED | `import-report.json:11` | |
| H2b-3 | CONFIRMED | As H1-5 | |
| H2b-4 | CONFIRMED | "1,982.94" 4 times and "1,983.71" 0 times in all three `xp/index.html`; `graph.js` has no 141.7 | |
| H2b-5 | CONFIRMED | User path in 30 files of `redesign/site/assets/sims3d`, 0 in the hangar copies | |
| H2b-6 | CONFIRMED | Read the reel in M, H and V | |
| H2b-7 | CONFIRMED | `index.json` 2026-12-16T10:55; 816 PASS, 38 FAIL, 250 SKIP; $1,408.30 | |
| H2b-8 | CONFIRMED | `budget.py:35-79`, `bom.js:16-18` | |
| H2b-9 | CORRECTED | `design.py:116-118`; counted the flags in H2b's own index | 4 of the 250 rows are already marked `not_applicable`. Fix (a) is not needed |
| H2b-10 | CONFIRMED | The table covers all 48 FAIL rows (2+1+15+1+2+2+25) | It leaves out the 15 WARN rows and the rows that turn FAIL later (section 5) |
| H2b-11 | CONFIRMED | Nightly run at 378d740: all 6 test shards passed, and they run every mark (`validate.yml:92`) | I did not repeat the 8-minute local run |
| H2b-12 | CONFIRMED | `app.html` 428, 483, 1250, 1255 | |
| H2b-13 | CONFIRMED | Ahead / behind counts recomputed | |
| H2b-14 | CONFIRMED | Both designs have the same name, "Concept A, scaled quad tailsitter flying wing (D-182)"; 1,273 g; FAIL in tiers 2, 3, 7, 8 | Worse than stated: the list shows the same name twice |

## 3. Corrections in full

### 3.1 H1-2 and H1-8: mass, wing area and stall

| Wing area used, at 1978.8 g | Area m2 | Stall m/s | Limit 13.85 |
|---|---|---|---|
| Hangar today | 0.2108 | 14.30 | FAIL |
| plus the fixed trailing strips WNG-015-L/R and WNG-016 | 0.2236 | 13.89 | FAIL by 0.3 % |
| plus the wing skin WNG-011 | 0.2260 | 13.82 | PASS by 0.2 % |
| Our formula | 0.2262 | 13.81 | PASS by 0.3 % |

- **Right fact:** strip 21 lies at y = 23 mm. The hangar drops the front 60 mm of the wing core there, because a 7 mm slot for the centre node cuts it off. WNG-016 is not involved.
- **Right fix:** let the planform include the skin WNG-011 and the fixed strips. The skin bridges the slot. Do not raise `strip_gap_tolerance_mm`: all designs share it.
- **Order:** the mass change and the area change must go in together. With the mass alone, `T3.stall` fails. It is the only row that changes status (`validate_scaled.txt`).
- **`mtow_g`:** use 2163 g (CL-A-WINDOW-MASS), as H1 says. Only `T3.mass` reads it (`checks.py:1117`), so nothing else moves.
- **The planform WARN stays.** The declared rectangle is 0.2328 m2 and the drawn wing 0.2260 m2, -2.9 % against a 1 % limit. The difference is the gap at the elevon ends. The rectangle format cannot describe it.
- **Pass check:** `T3.mass` reads "1979 g vs MTOW 2163 g"; `T3.stall` PASS near 13.82 m/s; the planform WARN shows 950 mm on both sides.

### 3.2 H1-3: static margin
- **Right fact:** the neutral points are 59.2 mm (hangar) and 45.9 mm (ours). The 13.3 mm gap has three parts: 3.9 mm wing method (quarter chord against our lattice model), 3.3 mm viscous shift, about 6.1 mm propellers.
- **Effect:** H1's fix (propeller term plus the pack 29 mm aft) passes, but at 11.4 to 13.3 %, not the 7.7 % H1 expects. Ours is 7.5 % at 27.59 mm.
- **Right fix:** H1's fix, and say in the row that the wing method reads about 7 mm further aft than ours. Do not tune it to 7.7 %.
- **Pass check:** 11 to 14 % MAC, inside the 5 to 15 % band, with the propeller term shown in the message.

### 3.3 H1-7: wiring
I tested our 15 CAD routes against every part as an envelope. That is the best case for `route`.

| Case | Rows that pass |
|---|---|
| Routes and enclosing parts only | 0 of 15 (worst point 5.2 to 15.9 mm outside, limit 5) |
| Also counting the inside of the bay cover as enclosed | 12 of 15 |

- **Right fact:** the core change for a closed cover is required, not optional.
- **The other 3:** hrn-bat (vendor pack leads) is really outside, 6.2 mm. E-HRN-01 and E-HRN-14 fail only because the gate starts at the centre of the part and not at the connector.
- **Right fix:** (1) the importer emits `waypoints` and `route`; (2) core counts a closed cover as enclosed; (3) core starts the test at the first waypoint; (4) `exposed_ok` with a length limit on hrn-bat only. H1's list of ten `exposed_ok` wires is not needed.
- **Pass check:** 14 rows PASS without `exposed_ok`.
- **Caveat:** I used the convex hull of the cover, which is slightly generous.

### 3.4 H1-9: harness mass
- **Right fact:** `HRN_ITEMS` in `cad/amodel/electrical.py` already splits the 87.1 g by wire, with CAD lengths and grams per metre (EST). The largest items are 45.2 g (phase leads in the four arms) and 24.5 g (battery path).
- **Right fix:** emit those items as located masses. The 45.2 g on the arms alone is more than the 35.7 g that must move.
- **Pass check:** `hrn-001` at most 3 % and all lumped masses at most 5 %.

### 3.5 H1-15: rows that are not checked
- **`T3.dynamic_modes`:** with aerosandbox installed it says "no main wing found among declared lifting_surface components" (`gates/dynamics.py:49`). It needs the same core change as `T3.spar_bending`: accept `component.planform`.
- **Yaw:** with the H1-1 cant fix and the spin data added, the ratio is 1.24 against 1.5: **FAIL**. Without the cant fix it is 0.18.
- **`T3.endurance`:** PASS for any cruise lift-to-drag ratio above about 3.3 (33.2 Wh usable).
- **`T7.electrical_rating`:** the pack passes. A battery harness declared as 12 AWG FAILs: 44 A allowed against 75 A or more (4 x 18.66 A, CL-A-MOTOR-I). See section 6, item 2.

### 3.6 H2a-2: more places that name the retired claims
- Text "114 claims": `docs/DEMO-INDEX.md:5,45`, `docs/integration/team-handoffs.md:51`, `redesign/site/app.html`. It becomes 110.
- Generated: `redesign/site/proofs/data/*`, `redesign/site/data/viewer-data.*`. Rebuild with `tools/refresh.py`.
- `tools/design_loop/adapter_concept_a.py:42` is a prefix rule and still matches CL-A-STALL-PRED. Leave it.
- If the `explain_a.py` entries stay, `run_all.py` prints a warning only.

### 3.7 H2a-7: joint ratings
- **Right fact:** without the wrong ratings, the 18 `T2.joint_rf` rows go from PASS to "not checked", because the new rating is derived. "T2 rows still PASS" cannot be the pass check.
- **Right pass check:** no sourced rating names a part that is not in the joint; `T2.joint_rf` "rating derived" rises from 119 to about 137; no new FAIL.
- The fix is right and honest. It makes the screen look worse.

## 4. Patch review (`H2a/hangar_trial.patch`)

| Check | Result |
|---|---|
| Applies on 378d740 | yes, clean |
| The 4 test files it touches | 132 passed, 7 skipped |
| Full `pytest -q` | 16 failed, 2,012 passed, 19 skipped, 27.5 minutes (`pytest_patched_full.txt`). The same 16 fail on an unpatched scratch copy (`pytest_16_unpatched.txt`). They fail because `aerosandbox` is not installed here and the scratch copy is not a git repository. **None comes from the patch** |
| Claim check, concept-a-reborn on main data | 0 FAIL, 12 WARN, 5 SKIP: same rows as before |
| Claim check, three older designs | 93 PASS each, same as before |
| Full `plane import dbf` (22 minutes) | not repeated |

Defects. Lines are in the patched files.

1. **`core/hangar/importers/dbf.py:517`** writes `mtow_g` = predicted mass. `T3.mass` then compares a number with itself once H1-2 is done. Write 1000 x CL-A-WINDOW-MASS (2163 g).
2. **`core/hangar/importers/dbf_blocks.py:43`** keeps any older "verified" record, even one that came from our own earlier import. If we set a line back to "unverified", the hangar keeps the old price and still shows it as verified (`patch_probes.txt`: new price 20.00, kept 10.99). No line does this today. Fix: ignore held records whose `by` starts with "DBF-Combined BOM-A.csv".
3. **`core/hangar/claims/graph.py:266`** reads the limit from another claim but drops its "confirmed" flag. A claim can still PASS against a limit that is only proposed (`patch_probes.txt`). 10 claims in concept-a-reborn take their limit from another claim. Fix: treat an unconfirmed limit like an unconfirmed input.
4. **`core/hangar/claims/graph.py:290`** changes the text of the 4 coupon rows. The baseline key contains that text, so `plane baseline check` lists 4 new rows as "not in baseline" (`baseline_patched.txt`). Update those 4 entries in `baseline.json` in the same pull request. This is a rename, not a new failure.
5. **`core/hangar/importers/dbf.py:519`** has a comment that still says cruise_ms 17.
6. The patch does not contain H2a-7 or H2a-12. H2a says so.

## 5. What still shows red after all fixes

| Row | State after the fixes | Honest? |
|---|---|---|
| `T3.control_authority` yaw | FAIL, 1.24 against 1.5 (hidden as "not checked" today) | Partly. The low yaw authority is real. The hangar uses the pitch and roll wind moment for yaw, which is too severe. Decide the yaw wind model and limit; do not hide the row |
| `T8.bom.verified` | FAIL for each of the 11 never-verified lines until it has a real page or quote; any line fails again after 30 days | Yes |
| `T7.electrical_rating` battery harness | FAIL if 12 AWG is declared, else "not checked" | Partly. No proof claim covers the wire size (section 6, item 2) |
| `T7.assembly.touch` | FAIL until core accepts a joint that is seated but not bonded | No. Tool limit |
| `T3.stall` | PASS by 0.2 %; FAIL if the wing area fix is left out | Yes. The thin margin is real; TP-11 measures it |
| `T3.planform_matches_geometry` | WARN, -2.9 % | No. Format limit |
| `T6.undriven`, 2 rows | WARN until the importer emits the elevon linkage | Yes |
| `T2.joint_rf` | not checked: about 137 derived and 31 with no rating | Yes. Needs data sheets or pull tests |
| `T2.joint_load`, `T2.sim_drop_loads` | not checked: 37 each | Yes, same reason |
| `T1.kinematic_link` | 10 not checked until the linkage is emitted | Yes |
| `T2.fea_strength`, `T3.spar_bending`, `T3.dynamic_modes` | 1 each not checked | Yes. The first needs a stress run, the other two a core change |
| 4 coupon claims | not checked until TP-16 to TP-18 | Yes |
| 4 "not applicable" rows | correct as they are | Yes |
| "Rejected" badge | stays | Yes. It needs zero "not checked" rows |

The realistic target is "0 unexplained FAIL". "Accepted" is not possible before the coupon tests.

## 6. Missed by the first pass

1. **The yaw row fails even after the cant fix.** Evidence: `yaw_after_fix.txt`, 1.281 N m against a wind moment of 1.036 N m, limit ratio 1.5. Cause: `discipline.py:189-272` uses one wind moment for all axes. Fix: compute a yaw wind moment. Owner: hangar core; the limit is a Dillon and Tristan decision.
2. **No claim covers the main battery wire.** Evidence: "AWG" does not appear in `proofs/claims_a*.py` or `gen_params_a.py`. The hangar allows 12 AWG 55 x 0.8 = 44 A steady; peak is 4 x 18.66 = 75 A. Hover current is lower and peaks are short, so this may be fine, but it is not shown. Fix: add a claim with the steady and peak current of E-HRN-12 and -15. Owner: DBF-Combined source.
3. **The hangar tests only harnesses that touch the pack.** Evidence: `discipline.py:443-445`. Our own 12 AWG pairs E-HRN-12 and -15 are never tested, and the thin balance lead E-HRN-14 would be tested at full motor current. Fix: a `current_a` field per harness. Owner: hangar core.
4. **A claim can pass against an unconfirmed limit.** Section 4, defect 3. Owner: hangar core.
5. **Our own old prices can outlive a downgrade.** Section 4, defect 2. Owner: hangar core.
6. **Pull request 1 turns the baseline check red by 4 rows** unless `baseline.json` changes with it. Section 4, defect 4. Owner: hangar designs data.
7. **An old comment in `A.param:67`** says the peak pack current is 41 A (4 x 10.3 A, the old motor). The current claim gives 75 A at 18.66 A per motor. The limiter `Q_M_BAT_CURR_MAX` is 72 A. Check whether it cuts thrust in the thrust-to-weight cases. Owner: DBF-Combined source. Confidence: low on the effect, because 18.66 A is winding current.

8. **The baseline cannot be refreshed on this laptop yet.** `plane baseline update` refuses to write while `aerosandbox` is missing: "schema or tier errors are never baselined" (`pytest_patched_full.txt:340`). Fix: install the `aero` extra in the hangar's Python before the `baseline.json` step of the recipe. Owner: local setup.

## 7. Not covered

- H1-1 (another lane). I used its cant fix only to see what the yaw row would say.
- The full `plane import dbf` with the final patch.
- Seller pages. Prices were taken from the hangar records and lane P1.
- Any core change I propose. Only the numbers behind it were computed.
- `T7.electrical_rating` and `T3.endurance` were run with trial values (12 AWG, 24 A per motor, lift-to-drag 7).
- The baseline check was run without the `--base-ref` option that CI uses.
- The viewer pages were not opened in a browser.
- The raw logs in `V3/` contain this laptop's user path. Strip it before they are committed to a public repository (same issue as H2b-5).

## Process

- Role: one reviewer, launched by the conductor for T-295. No agents were launched.
- Criteria: the T-295 brief; CLAUDE.md working rules; `docs/reference/REVIEW-STYLE.md`; hangar `standards/operations.yaml`, `design-standards.yaml` and `gate-thresholds.yaml`.
- `plans/agent-log.jsonl` does not exist in this repo (`LOCAL.md`), so there is no agent log to score.
- Clean-up check: `git status` in DBF-Combined and the four hangar checkouts shows the same tracked changes as before I started (`status_before.txt`, `status_after.txt`). I wrote only this report, `V3/`, and two scratch copies (`hg-v3`, `hg-v3-base`), which can be deleted.
