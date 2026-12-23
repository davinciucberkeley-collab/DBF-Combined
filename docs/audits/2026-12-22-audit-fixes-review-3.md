# Audit fixes, review 3 (T-309, batch 3: proof chain, scripts, requirements)

Date 2026-12-22. Fresh reviewer; nothing was fixed. Judged with `git diff HEAD` against the double-checks V1 to V4. `A/` = `redesign/qp/A/`, `CHAIN` = `A/proofs/out/CHAIN.md`, `T293` = `A/mechanism/out/T293_report.md`.

**Result: 0 BLOCKER, 6 MAJOR, 6 MINOR, 5 NOTE.** The stored numbers match their sources and no value that waits for Dillon was changed. The main fault: five claims show a pass, or no warning, while a known worse case fails, may fail or passes by 0.7 %, and `CHAIN.md` does not say so (D1 to D5).

## 1. Validators

| Command | Output |
|---|---|
| `python -I redesign/qp/A/proofs/run_all.py` | exit 0; 113 claims, 0 failing; 618 nodes, 1,309 edges; every stored number re-computes; 4 coupon claims have a limit but no value, so they are not judged |
| `python -I tools/ledger_audit.py` | 126 requirements, 309 tasks, 0 errors |
| `python -I redesign/qp/A/bom_a.py` | total 1,991.90, margin 8.10; G7 FAIL (information only) |
| 3-D gates | not run (not allowed in this task) |

## 2. Findings judged

| Finding | Verdict | Evidence |
|---|---|---|
| H1-6 / H2a-2 four claims at 1.47 kg retired | PASS | All four passed before (3.06, 2.70, 23.8 %, 15.47 m/s). The harder claims at 1.9788 kg stay (2.274, 2.008, 9.42 %, 17.95). D-273 retired that mass. Nothing hidden |
| E2-16 / S1-2 foam bond retired | PARTLY | Reason is true: slip fit, not bonded (`A/cad/amodel/wing.py:131`), not a load path (`A/structures/structures_a.py:150`). No failure is hidden: the -0.04 in `T293` S1-2 used the old 13.08 N per motor; at 11.70 N it is about +0.08 (V4 line 86). But the retirement is told only in a code comment (`claims_a2_struct.py:121`). See D11 |
| E2-7 motor-cup claims | PASS | 7.33, 14.45 and 0.33 match V2 and `T115_cup_fea.md`. The merged claim keeps the lower value. No old value failed. Basis is in the titles (CHAIN:624, 633, 642) |
| S1-3 wing flutter 32.5 to 91.1 | PASS | CHAIN:565 says fins off, spar and tape only is 25.9, below the 28.8 line, and that the twist test decides. On the old basis with the CAD wing mass this claim would FAIL |
| S1-3 / E2-17 half-filled damper 29.0 | FAIL | No limit, and "0.7 % above the line" is not supported. See D1 |
| E4-6 schedule without coupon tests | PASS | CHAIN:176, 1690 say F01 moves to 2 Mar and slack is -11 d. `schedule_a.py` prints the same. With them, three claims would FAIL |
| V3 / T-297 battery wire | PARTLY | Values right. The peak claim does not say 64.9 A is above the 44 A steady rating (CHAIN:1892). See D6 |
| H1-1 cant sum | PASS | Own sum: 0.0808 m per N per motor, 0.323 with one lean direction, 0 as now drawn. Directions are right for the propeller spins. As drawn before it would FAIL 0.002 |
| E1-5 added-mass CG window | PASS | Own result 15.72 / 51.24 / 81.21 mm |
| E1-6 static margin at the flown CG | PASS | Own result 7.47 % (neutral point 45.9), 6.29 % (43.0) |
| E1-11 Cn_beta 0.1765 | PASS | Script re-run gives 0.17652; propeller part by hand -0.0346 |
| S1-7 bridge torsion | PASS | Own result 26.74 of 30 MPa at 5.16 N m |
| E1-9 stored simulation values | PASS | Each value opened in its source and equal: landing 20.52, roll 61.8 / 1.47, lean 28.5, motor output 0.802, pitch 0.50, rib 0.028, elevon flutter 36.5 / 39.5 / 41.0, foam 0.51 / 0.19 |
| S1-5 gain margin 2.01 to 2.06 | FAIL | Claims still show 2.13 only. See D2 |
| S1-9 run-out in wind | PARTLY | Value rightly left for D8, but the failing case is not stated. See D3 |
| E1-1 cruise drag | PARTLY | Value rightly left for D1, but the failing case is not stated. See D4 |
| S1-1 / V4-M1 altitude fence | PARTLY | `REQUIREMENTS-A.md:27` says the line is not met; the claim does not. See D5 |
| E1-12, E1-13, E1-15, V4-M6 | PASS | Vendor rows in `prop_a.py`; constants recorded, not changed; old blocks deleted; 11.70 N at `structures_a.py:124` |
| E3-24, S1-8 `tools/refresh.py` | PASS | `wire_table` now runs `wire_inventory.py` first; new manual target `design_checks` |
| E1-14, E4-19 old numbers | PARTLY | See D7 to D10 |
| H2a-3 pack mass 273.4 g | PASS | CG 27.587 mm, limit 30.75 |

**Values that wait for a decision: none changed.** Compared old and new `params-A.json` and `A.param`: cruise_w_ref 179.9, derate 0.93, leg_m 150, runout_m 94, fence_m 250, fence bound 240, box_limit_m, sched.start 16 Feb, gates, p_fly and hover_s are equal; THR_MAX 68 is not in the diff.

**Claim count reconciles:** 114 - 4 (1.47 kg) - 1 (foam bond) - 1 (cup plate, merged) + 1 (cant) + 2 (added mass) + 2 (wire) = 113. No limit was changed on any claim that stayed. Retired ids remain only in records and in generated site copies that wait for a refresh.

**Battery wire, own numbers:** hover 21.95 A (claim 22.07), peak 64.4 A (64.86), drop 0.205 V, rise 18.9 K in 10 s. At the measured 384 W hover input, hover is 27.2 A, still under 44.

**Requirements spot check:** 31 values in `REQUIREMENTS-A.md` and `MISSION.md` compared; faults are in D7 to D9. Rows whose requirement text changed in substance:
- New condition: A-P3 (peak altitude 100 m or less, no fence event).
- Looser or dropped: A-P11 (90 deg/s to 60 deg in 1.7 s), A-P13 (landing 20 to 22 mm), A-P8 (cap line to full output), A-P8a (15 deg turbulence test and the 3 m/s fallback dropped), A-P10 (mode placement now information), A-P16 (the 1.25 connector factor is no longer written).
- Other: A-D2, A-D3, A-P1, A-P4, A-P6, A-P17, A-P24 (fence 240 m), A-P25 (hard mount to soft mount).

Most follow decisions D-255 to D-288. I found no decision for the two drops in A-P8a and A-P16. The conductor should confirm them.

## 3. Defects

### MAJOR

**D1. The half-filled damper is not shown to be above the flutter line.** `CL-A-FLUTTER-HALF`, `claims_a2_struct.py:51-54`, CHAIN:1947.
- 29.0 is the first speed on a 0.5 m/s grid where the elevon is unstable (`A/structures/fixes2_run.py:38, 46-51`). The last stable step is 28.5, so the onset is between 28.5 and 29.0. The line is 28.8.
- A point check at five hinge stiffnesses reproduced 29.0. Straight-line interpolation at 0.11 N m/rad gives about 28.75, under the line.
- Fix: put in `how`: "Onset is between 28.5 and 29.0 m/s (0.5 m/s grid) on spar and tape stiffness only, so it is not shown to clear the 28.8 line. With the calculated skin stiffness it is 46.5. The wing twist test decides." Delete "0.7 % above" from `note`. E2-17 asked for a 28.8 limit: do not add it until a finer grid is run.

**D2. Gain margin claims leave out the lower result.** `CL-A-VIB-GM` and `-SHIFT`, CHAIN:371, 381; `REQUIREMENTS-A.md:43`.
- They show 2.13 (+6 %). `T293:86` gives 2.062 with the pack at the aft stop, and `T293:88` gives **2.014** (+0.7 %) with the predicted mass as well. V4 confirms S1-5 and estimates about 2.03.
- Fix: start `how` with "Refined run with the pack aft and the predicted mass: 2.014 (pitch), 0.7 % above the limit (T293 S1-5)." Say the same in row A-P10.

**D3. The fence claim passes, but the only wind run fails it.** `CL-A-FENCE`, `claims_a1_flight.py:328-329`, CHAIN:1298-1301.
- With the simulated run-out of 110.2 m the result is 75 + 57.2 + 110.2 = 242.4 m against 240: FAIL. CHAIN quotes 110.2 but not the failure.
- The text also says "fence 250 m with FENCE_MARGIN 10 m". `A.param:337` sets the radius to 240.
- Fix: `how` = "Racetrack leg 150 m, FENCE_RADIUS 240. Run-out 94 m is EST. With the 110.2 m seen in one 4 m/s wind run the bound is 242.4 m and this claim FAILS; waits for decision D8."

**D4. The cruise claim does not say it fails on the audit's drag.** `CL-A-CRUISE-AVAIL`, `claims_a1_flight.py:325-327`, CHAIN:59.
- It shows 231.6 s (+15 %) and says only that drag waits for D1. V1 (`2026-12-22-audit-verification-V1.md:96`) gives 180 s for middle drag, 11 % short of 201.6.
- Fix: add "With the double-check's middle drag the time is about 180 s and this claim FAILS (V1, E1-1)."

**D5. The entry-window claim does not mention the altitude fence.** `CL-A-WINDOW-PRED`, CHAIN:1337.
- It shows 9.4 % against 5 %. V4 (section 6, M1) finds the 110 m fence is reached at entry ratio 1.406 from a 51 m start, so only 1.33 to 1.406 is usable: about +-2.8 %, a FAIL. `T293:90` measured 111.0 m at 1.42.
- Fix: add to `how`: "Thrust limits only. Under the 110 m altitude fence only about +-2.8 % is usable from a 50 m start, which FAILS 5 % (V4 M1); waits for decisions D8 / D9."

**D6. Warnings were written where the chain does not print them.** `CHAIN.md` and `READABLE.md` print `how` but not the claim field `note`. The builder report says these points are "stated in the claim". Only the web proof page shows them (`redesign/site/proofs/app.js:611`).
- `CL-A-REVERSAL`: the 2-D result is 26.7 m/s, below the 28.8 line (`claims_a2_struct.py:75`), while CHAIN:583 shows 33.8, CHECKED.
- `CL-A-WIRE-BATT-PEAK`: say that 64.9 A is above the 44 A steady rating and that no short-time rating was found.
- `CL-A-CANT-YAW-SUM`: all four motors reversed together also gives 0.
- Fix: move these sentences into `how`, or print `note` in `redesign/proofs/build_graph.py`. The second also covers every other claim.

### MINOR

**D7. `REQUIREMENTS-A.md:46` (A-P13)** still gives wing flutter 32.5 m/s and 30 m/s with a half-filled damper. Fix: "91.1 m/s with the calculated skin, 25.9 without it (fins off); half-filled damper between 28.5 and 29.0".

**D8. `REQUIREMENTS-A.md:48` (A-P15)** keeps 0.209 /rad in the requirement cell and says the claim is "still 0.188, to be updated". The claim is 0.1765. Fix: delete the bracketed D-260 numbers and that remark.

**D9. Other cells in `REQUIREMENTS-A.md`.**
- l.71 A-P24: 220 m (20 m margin) should be 226.2 m (13.8 m).
- l.10 A-U1: cite `CL-A-COST-TOTAL`; `CL-A-COST-BUDGET` is the +30 % information claim.
- l.12 A-U3: evidence is "none", but `CL-A-BOX-FIT` exists.
- l.40 A-P8: cites the 1.881 kg run; the 1.9788 kg run is the source now.
- l.28 A-P4: 27.53 mm is the simulated CG; the chain gives 27.59.

**D10. Old numbers beside new counts.**
- `redesign/site/app.html:465` says the chain still stores 20.35 mm: false now, delete.
- `app.html:464, 473, 1303-1309` and `docs/DEMO-INDEX.md:5, 59`: BOM 1,983.71 / 16.29 should be 1,991.90 / 8.10. `DEMO-INDEX.md:5` is headed "Current figures".
- `docs/integration/team-handoffs.md:49`: test plan "356 lines" is now 276; re-count the TP numbers.

**D11. The foam bond retirement is not visible in the chain.** Fix: one sentence in `how` of `CL-A-FOAM-CAP-PEEL`: "The foam-to-spar bond claim was retired: slip fit, not a load path since D-226." Do not write that it failed (V4 line 162).

**D12. The battery wire length comes from an old file.** `wire12_loop_m` 0.614 m is read from `A/cad/out/wire_inventory.json`, last written 2 Dec. Fix: run `wire_inventory.py` before the final chain run. The claim has 50 % margin, so the verdict will not move.

### NOTE

- N1. `claims_a2_struct.py:62` says "min over kd / nom / hi"; hi was not run.
- N2. `CL-A-DIVERGENCE` still asks for a torsion coupon with GJ >= 2 N m2. The twist test now needs about 109 N m2 (`TEST-PLAN-O4B.md:123`). Point it at that test.
- N3. The added-mass window uses the 30.75 mm hard limit. At the 30.35 mm operating limit the edges are 48.2 and 78.2 mm. `TEST-PLAN-O4B.md:260` says 16 to 52; the chain says 15.7 to 51.2.
- N4. Copper resistivity and heat capacity are recalled values but cite `SRC-A-CADELEC`. Mark them as recalled.
- N5. `README.md:18, 162` still shows 1,983.71 and 20.35 mm. Outside this batch.

## 4. Process and suggestions

- `plans/agent-log.jsonl` does not exist, so agents, models and steps cannot be scored (already known).
- Both builder reports list their open points, and T-307a did say that E2-17's limit was not added. The miss is D6: "stated in the claim" was not checked in the printed chain.
- Could be simpler: print `note` once in the builder instead of moving text claim by claim. Compare each motor's lean with its propeller spin, so the cant claim also catches all four reversed.
- Could be removed: `A/mission_gate_a.py` (no script imports it; re-point `SRC-A-MGATE` first); one of `CL-A-MS-ARM` / `CL-A-MS-ARM-BLADE` (duplicates); the long history in the three vibration `how` texts, which buries the current result.

## 5. Not checked

- The simulations, finite-element runs and flutter sweeps behind the stored values. I compared the stored value with its report or output file only.
- D1 rests on the grid step in the code plus my five-point check of the stored equations. It is not a new sweep, and it did not cover all hinge stiffnesses.
- `tools/davinci_verify_a.py` against DaVinci, the hangar side of the new calculations, and the rendered site pages.
- The 44 A wire rating: no data sheet was opened by anyone.
- Last decimals: the CAD is still being edited and `cad_mass.json` is one step old. Re-run the chain after the mass export.
