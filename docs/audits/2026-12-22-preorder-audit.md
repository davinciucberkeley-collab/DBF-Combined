# Pre-order audit of concept A at D-288: all findings and the fix list (T-286, AM-450, AM-451)

Date 2026-12-22. Conductor: Claude (Fable 5.2). **Nothing was fixed.** No design, CAD, BOM, parameter or hangar file was changed. Nothing was committed, pushed or ordered. EST = estimate. `A/` = `redesign/qp/A/`.

This file is the index and the order of work. The full evidence, file lines and pass checks are in the lane reports below. Where a double-check report corrects a lane report, **the double-check wins**, and the fix written here is already the corrected one.

| Lane | Report (`docs/audits/2026-12-22-...`) | Double-check (Opus 5.6, extra-high effort) |
|---|---|---|
| E1 flight physics | `audit-E1-flight-physics.md` | `audit-verification-V1.md` |
| E2 structures, landing, vibration, elevon | `audit-E2-structures.md` | `audit-verification-V2.md` |
| E3 CAD, drawings, build guide, BOM | `audit-E3-cad-build.md` | `audit-verification-V4.md` |
| E4 avionics, parameters, tests, schedule | `audit-E4-avionics-tests.md` | `audit-verification-V2.md` |
| H1 hangar validate and baseline rows | `audit-H1-hangar-validate.md` | H1-1 in V1, the rest in `audit-verification-V3.md` |
| H2a hangar claims, calculations, importer | `audit-H2a-hangar-claims.md` (trial patch `A/mechanism/out/T286_data/H2a/hangar_trial.patch`) | `audit-verification-V3.md` |
| H2b hangar tests, pull request checks, viewer | `audit-H2b-hangar-tests-viewer.md` | `audit-verification-V3.md` |
| S1 stale simulations, re-run | `A/mechanism/out/T293_report.md`, outputs `A/mechanism/out/T293_sims/` | `audit-verification-V4.md` |
| P1 seller pages | `seller-pages-1.md`, `-2.md`, `-3.md`, `-4-conductor.md` | `audit-verification-V4.md` |

Raw outputs of every lane: `A/mechanism/out/T286_data/<lane>/`.

## 1. Verdict

**The design is not ready to order, and the shop paperwork is not ready to build from.**

- The proof chain still reports 0 of 114 claims failing (re-run twice today). That result means less than it reads. The chain re-computes stored numbers. It cannot see a wrong input, a wrong sign in the CAD or a wrong line in the build guide. Most findings below are of those kinds.
- The double-check tested 164 findings in four batches and found **none false** (V1: 18. V2: 44. V3: 43. V4: 59). It corrected 57 of them, mostly the proposed fix value or the stated cause, and could not check 9. It added 22 problems the first pass missed. Section 5 gives the verdict per finding.
- Most fixes cost $0. Two do not: the cruise shortfall (1.1 row 1) and the budget (1.1 row 3).

### 1.1 Settle before money is spent

| # | Problem | Evidence in short | Findings |
|---|---|---|---|
| 1 | **Cruise drag is about four times the figure in the parameters.** Cruise time probably fails | Parameters: drag area 0.0081 m2. Two independent build-ups from the CAD: 0.024 / 0.034 / 0.042 m2 (low / middle / high). The arm tubes alone are 0.0078 m2. Cruise time at the middle value: about 180 s against the 201.6 s need (range 149 to 213 s) | E1-1, E1-7, E1-8 |
| 2 | **Hover power is not measured, and published tests disagree** | The 0.93 thrust factor is above the Alabama test of this propeller (0.847 to 0.865 at hover rpm). Cruise margin at the repo drag runs from +20.6 % (UIUC data) to -7.0 % (Alabama measured watts). One bench test of one motor and propeller closes it | E1-2, E4-5, E4-4 |
| 3 | **The budget does not fit in practice** | Today's total is $1,991.90 of $2,000 (margin $8.10) after three price changes. That holds only with free shipping at the largest seller and without the items missing from the BOM (signal wire, fasteners, consumables). Middle case: $38 over (EST) before removals | E3-2, E4-2, E3-15, E3-16, seller pages |
| 4 | **The flight pack is sold out**, and five lines are on backorder | W01 "Sold Out" at $54.99 (browser read 18:30). Radio (Charcoal), GPS, 18650 cells, LiPo bags, thin CA, damper fluid on backorder. The largest seller holds a whole order for one backordered line | seller pages, V4-M3 |
| 5 | **No foam on the BOM meets the landing pad window** | TP-3 accepts 37.5 to 39.0 N per foot, flat over 22 mm. T7 and T8 link to one EVA search page. The XPS already on the BOM is too weak at its data-sheet minimum for the present shoe plate | E2-1 |
| 6 | **The car trunk has never been measured** (hard constraint) | The 1.2 x 0.5 x 0.4 m box is an assumption. The packed aircraft is 0.95 x 0.494 x 0.394 m. The fit claim divides a rounded 0.50 by 0.50 and cannot fail | E3-1, H1-12 |

### 1.2 Settle before the part is made or the aircraft is powered (all $0 or near)

| # | Problem | Findings |
|---|---|---|
| 7 | **All four motor cups are canted the same way in the CAD.** As drawn the aircraft has 1.64 N m of yaw moment in hover against at most 0.29 N m of authority. The simulator alternates the cant, so no simulation shows it. Flip UR and LL | H1-1 |
| 8 | **Flight-controller file `A/A.param`:** board orientation wrong (roll and pitch swapped at first lift-off), receiver on a pad that cannot read it (no stick control), servo endpoints drive the elevons into their stops, ESC type wrong | E4-1, E4-3, E4-10, E4-15 |
| 9 | **Print file `CGE-003-LL.stl` has no motor bolt holes and no wire hole** | V1-A |
| 10 | **Shop text that would scrap a part:** hub bores written for the old 12 mm arms, spar cut list 900 mm for a 950 mm spar, hub drawing shows 17.00 mm for a 16 mm bore, elevon balance lead given as 10.0 g and 15.6 g in one step | E2-4 = E3-4, E3-5, E3-7, E2-6 = E3-6 |
| 11 | **Battery sheet says 4.35 V per cell** (it is the old aircraft's LiHV sheet). This pack is 4.20 V. Fire risk at the first charge | E4-8 |
| 12 | **The transition entry window does not fit under the 110 m altitude fence from a 50 m start.** +4.4 % thrust breaches it. A breach in the pitch-over raises pitch use to 0.76 to 0.84 against 0.60 | S1-1, V4-M1, V4-M2 |
| 13 | **Hinge damper pass line is too low.** A damper that passes the written line can flutter at 22 to 26.5 m/s against 28.8 | E2-3 |
| 14 | **Low-battery run-out in 4 m/s wind breaks the fence claim** by 2.4 m at the 150 m racetrack leg | S1-9 |

### 1.3 Checked and found sound

- Proof chain: 114 claims, 0 failing, every stored number re-computes (`run_all.py`, twice, no tracked file changed).
- CAD collision gate re-run today: PASS, 626 bodies, 137 parts, 3 poses, worst 0.034 mm against 0.05. Sequence and exported-model gates: stored results apply (no geometry change since D-279).
- Part masses add to 1,714.24 g, equal to `cad_mass.json`. BOM and Order 1 arithmetic re-added by hand: correct.
- 35 of the 36 hangar calculations give our numbers to 1e-9. The one that differs is the old mass formula.
- Re-run at 1.9788 kg and passing: FC vibration on all 432 tasks (25.11 at 6,000 rpm, 25.56 below it, against 30 m/s2), landing traces (worst 18.71 mm against 22), low battery and radio loss in hover and cruise, full chain with the 15 s hold (pitch use 0.50), take-off and landing in 3 to 5 m/s wind, elevon linkage sweep, bridge torsion (thinner: 11 %).
- Hangar pull requests 24 and 25: all checks green.

## 2. Decisions only Dillon can make

| # | Decision | Options | Recommendation |
|---|---|---|---|
| D1 | Cruise shortfall (E1-1) | (a) fin fillets and arm fairings, chord 20 mm or less: about 231 s at the repo hover power; neither alone is enough (197 / 208 s). (b) re-derive the mission need, as D-288 did for the hover hold. (c) a larger pack (money and mass). | Put the honest drag in the parameters and adopt (a) in the CAD in the same change. Hold the final mission numbers until D2's bench test gives hover watts. If that test lands near the worst published figure, (a) is still short (188 to 193 s) and (b) is needed as well |
| D2 | Bench-test one motor and propeller before buying the rest (E1-2) | Order the TP-1 set first (motor, propellers, ESC, one pack, charger, watt meter, scale), or order everything at once | Order the TP-1 set first. It is in Order 1 anyway. Hold airframe materials until TP-1 and D1 are settled |
| D3 | Budget (section 4 of V4) | Drop foam T8 (+$27.22) and T7 (+$26.23). Say what the team or Jacobs already has (solder, tapes, gloves, IPA, scale, caliper, IR thermometer). Borrow the anemometer G05 (+$14.32). Standard 10x8 tube for R16 (+$13.49, after a stiffness check) | Drop T8 now and T7 unless the crush test needs it. Read the real shipping rate at the RMRC checkout without paying |
| D4 | Flight pack W01 sold out | Wait for restock, or approve a second source. Limits proposed by V4: 270 g +- 10 g, no larger than 107 x 33 x 46 mm, XT60 | Read the two candidate pages by hand (section 6). Any other pack needs the CG, tray and cruise claims re-run |
| D5 | Radio V01 | Charcoal (backorder, January) or Crush Blue (in stock, same $76.99) | Crush Blue |
| D6 | Damper fluid R12 (back order, no date) | Wait, or Losi 40,000 cSt at $14.99 (bottle size and shipping not stated) | Same viscosity only. Do not change viscosity without E2-3's new lower line |
| D7 | Measure the car trunk (E3-1) | Opening width and height, floor length and width, height under the lid | Tape a 0.95 x 0.50 x 0.40 m cardboard frame and try it in the car first |
| D8 | Transition start height (S1-1) and racetrack leg (S1-9) | 50 m to 35 m start; 150 m leg to 120 m (5.2 % margin) or 140 m (1.1 %) | 35 m and 120 m, after judging the recovery height. Both need new runs (D9) |
| D9 | A simulation round for the implementing agent | Needed after the fixes: hub FE with the corrected cant; roll and pitch sets with the corrected elevon model; transition from 35 m with the fence on; fence breach and all failsafes on together; low battery from a 120 m leg in wind from four directions | Approve one round, run once, at the end of the source fixes |
| D10 | Hangar target (H2b-9) | "0 FAIL, every unchecked row explained" is reachable. The "accepted" badge is not, before the coupon tests are done | Take the first. Ask Tristan about hiding the old hand-imported `concept-a` design (H2b-14) |
| D11 | Battery connector gender (E3-10 = E4-11) | Sockets on the packs (usual practice), pins on the aircraft | Sockets on the packs; copy the half already on the packs when they arrive |
| D12 | Legal steps (E4-8) | FAA registration, TRUST, Remote ID module ($44.09 if the field is not a FRIA) | Decide the field first; the module is not in the BOM |
| D13 | Jacobs and test equipment (E3-26, E2-18) | One email: Onyx printing, foam on the ShopBot, carbon in the waterjet and its kerf, consumables, and a force frame for 4.5 to 5.4 kN coupon tests | Send before ordering T2 and R03 |
| D14 | Spare servo (E2-15) | BOM buys 2; the guide says 3 | A servo failure stops flying; the crash reserve holds one |
| D15 | Records | Commit and push the audit files | Your go. Before any commit, the laptop user path must be stripped from 47 raw output files under `A/mechanism/out/T286_data/` and `T293_sims/`, or those folders left out |

## 3. Fix list, in the order to implement

For the implementing agent. Each line names the finding; read the lane report and its double-check for file lines and pass checks. Subtract before adding: several fixes are removals.

**Order matters in three places.** (1) Make every text edit in `A/cad/a_build_steps.py` before running the 45 minute build-sequence gate, because any edit there marks it stale (`tools/refresh.py:106`). (2) Do all geometry changes of WP-2 together, then run the three gates once. (3) Changing the drag input alone turns CL-A-CRUISE-AVAIL into a FAIL; change it together with the design answer of D1.

### WP-1 Flight-controller file and script (`A/A.param`, `A/sitl/spin_cap.lua`), one edit

| Change | Finding |
|---|---|
| `AHRS_ORIENTATION` 0 to **6** (yaw 270: arrow to the left wing tip, the only way the board fits as drawn). Not 4. The two props-off tilt tests decide the value, not the table | E4-1 (V2) |
| Receiver to pads R5 / T5: `SERIAL5_PROTOCOL,23`, `SERIAL6_PROTOCOL,-1`. Name both pads in the build step | E4-3 |
| `SERVO5/6_MIN/MAX` to **1280 / 1720** as start values (not 1260 / 1740). First power-up with the pushrods off | E4-10 (V2) |
| `SERVO_DSHOT_ESC` 1 to 2 (BLHeli_S) | E4-15 |
| Pin the firmware version in the file header. Read back the second-notch values after the double load | E4-12 |
| State the flight values of `BATT_MONITOR`, `THR_FAILSAFE`, `FENCE_ENABLE` (the D-286 runs had all three off) | E4-9 |
| `spin_cap.lua` l.63: update `last_ms` before the early return, so the cap cannot step after a held bad reading | E4-16 |
| `THR_MAX`: recompute after the drag is settled, level speed at most 19.2 m/s. Do not lower it before | E1-7 |
| Comment at `A.param:67` says 41 A peak (old motor). Peak is 4 x 18.66 = 75 A against the 72 A limiter `Q_M_BAT_CURR_MAX`: check whether the limiter cuts thrust in the thrust-to-weight cases | V3-7 |

### WP-2 CAD geometry, one batch, then the gates once

| Change | Finding |
|---|---|
| `A/cad/amodel/common.py` `motor_R`: `CSENSE = {'UR': -1, 'LL': -1, 'UL': 1, 'LR': 1}`. Put the cant angle and lean direction per station on drawing CGE-003 and in the four guide steps. New claim: sum of cant yaw moments within +-0.002 m per N. Check the sign in `structures_a.py`, `fea_arm_cup_ilay.py`, `fea_arm_t115cup.py`, `cad/wire_inventory.py`, `structures/fea_hub.py:18, 335-345` | H1-1 (V1) |
| Flight controller drawn as the real board: two 45 x 30 x 1.6 mm boards 7 mm apart, 14.6 mm tall, JST-GH sockets; pads moved for orientation 6; wire lengths updated. Cover clearance is 1.1 mm less than assumed | V2 missed 1, E4-1 |
| Balance lead: set `BAL_L`, `BAL_T` (`wing.py:430`) to the strip bought: 6.4 x 1.3 x 106 mm, or 7.0 x 1.19 x 106 mm from three layers of 1/64 in sheet. 10.0 g either way. Not 112 mm long, not 1/16 in sheet | E2-6 = E3-6 (V4) |
| Elevon stop: after the endpoints (WP-1) and the TP-18 fixture (WP-6), carbon plate on edge for the stop tab; bosses and the four caps grow about 1.4 mm | E2-2 (V2) |
| Pack tray: travel aft of today's 29 mm stop, and a block against the pack sliding forward | E1-5, V1-B, E2-14 |
| Fairings, if D1 takes them: fin fillets and arm fairings of 20 mm chord or less | E1-1 |
| Wing skin: no tape under the glass. Basic mass falls about 21.5 g and the flying CG moves forward 0.75 to 1.2 mm (to 26.3 to 26.8 mm; forward limit about 26 mm EST). Do it with the tray change | E3-8 (V4) |
| Cove strip redrawn 3 x 1 mm as bought | E3-17 |
| Lumped harness mass split into located masses (move at least 35.7 g out of HRN-001) | H1-9 |
| Export the print files again; add a test that the four cups have equal volume. Look at WNG-009 left / right (0.6 % apart) and the four HRN-004 conduits | V1-A |
| Battery connector: words and part names only, no geometry (`electrical.py` lines listed in V4) | E3-10 = E4-11 |
| Then, once: `collide_a.py`, `collide_glb_a.py`, `a_assembly.py`, `cad_mass.py`, `wire_inventory.py` before the wire table (E3-24), drawings, guide, `parts-a.csv`, STEP read-me (E3-25) | |

### WP-3 Shop text and drawings (no geometry)

| Change | Finding |
|---|---|
| Hub text: the string table in V4 section 3 (`a_build_steps.py:188-192`, `wing.py:756, 1049, 1407, 1469`, `parts_links_a.py:38`, BOM T1 note). Final ream size = measured tube OD + 0.2 mm, set by coupon TP-4. At 12.2 mm the wall at the flats is 0.9 mm against 1.0 (D-220): decide | E2-4 = E3-4 |
| `make_build_guide_a.py:171`: typed 900 to `m.B * 1e3`; add the spar row to `check_build_guide_stock.py` | E3-5 |
| `make_drawings_a.py:95`: print the longest constant radius of a revolved cut; CGE-001 then shows 16.00 with R 0.5 at the mouth | E3-7 |
| Step C2: one weight only, 10.0 +- 0.3 g, 10.5 g with tabs (`a_build_steps.py:452-465`) | E3-6 |
| Step A1: glass on bare foam, tape only on the tips after cure; split the weigh check | E3-8 |
| Right servo lead needs a 110 mm extension (text says 75 and 74); airspeed lead needs about 500 mm more | E3-9 |
| Props: B1b becomes "dry-fit, mark, take off and bag"; final fit in E7 after the motor-direction check | E3-11 (V4) |
| `parts_links_a.py:38`: delete the general CGE-002 entry; other map errors as listed | E3-12 |
| Weights in the guide from the part table (hub 43.3, cup 14.96, clamp 6.34, tray 13.3, centre node 36.3, plug 1.42 g; cage sum 239.0 g) | E3-21 (V4) |
| Bay cover 0.4 mm everywhere; pusher is a wood dowel of 600 mm or more; Vx bench step before E3b; dry-mark before each tube cut; "R14 price not found" deleted | E3-19, E3-20, E3-22, E3-23, V4-M5 |
| Thread locker off the printed PETG steps; clevis step text; servo count; ESC capacitor and motor-to-output table | E2-10, E2-13, E2-15, E4-18 |
| Before Jacobs reopens: true solids for CGE-006 and 8 other open parts, DXF outlines for the waterjet parts, tolerances on bonded bores, FIN-003 and FIN-005 drawing faults | E3-13 (V4) |
| Carbon sheet: start the DXF from `T286_data/V4/nest_v4_layout_mm.json` (all 19 parts fit at 1.6 mm gap); TP-13 coupons from another laminate | E3-3 (V4) |

### WP-4 Proof-chain inputs and claims (`A/proofs/`)

| Change | Finding |
|---|---|
| Drag build-up per part in `gen_params_a.py`, coefficients with sources (V1 table), same CD0 in `sitl/a_aero.py`; together with D1 | E1-1 |
| Planning thrust factor 0.855 hover / 0.89 full throttle until TP-1; then the measured values and measured watts | E1-2 |
| Retire the four claims at the old 1.47 kg reference mass (CL-A-TW-FRESH-GATE, CL-A-TW-SAG-GATE, CL-A-WINDOW-GATE, CL-A-STALL) and CALC-A-TW-GATE: lines in H2a-2. 110 claims after | H2a-2, H1-6 |
| `gen_params_a.py:145` `pack_g` 270 to 273.4 | H2a-3 |
| Stored simulation values to the newest reviewed round (landing 20.52 mm, lean 28.5 deg, roll 61.8 deg/s) | E1-9, H2a-6 |
| CL-A-SM from the flown CG (7.50 %; 6.31 % at neutral point 43.0) | E1-6 |
| New CG rule: added mass may sit 16 to 52 mm aft of the leading edge with the pack fixed, up to 81 mm with the pack moved; weigh-and-balance gates in the guide | E1-5, S1-4 |
| Motor-cup claims re-based on the M3 and nyloc joint; hub-wall fatigue on 6061 | E2-7 |
| Retire CL-A-FOAM-SPAR-BOND (not a load path since D-226; do not write "fails": +0.08 at today's thrust). Servo-stall margin 0.51, cap peel 0.19 | S1-2 (V4), E2-16 |
| Flutter inputs: wing mass from the CAD (263.4 g, not 185.1) and stiffness per span zone. Half-filled damper case is 29.0 against 28.8 m/s without skin stiffness, 46.5 with it. Keep the twist test | S1-3 (V4) |
| Bridge torsion 5.16 N m, 26.7 against 30 MPa | S1-7 |
| Damper line: 2.0e-3 to 3.6e-3 N m s/rad at 25 C, at least 1.2e-3 at 50 C (`claims_a2_struct.py:38`, `claims_a0_base.py:150`); stale note at `:53` | E2-3, E2-17 |
| Fence claim: `runout_m` 94 to 110.2, `fence_m` 250 to 240, `leg_m` per D8 (`gen_params_a.py:179, 190, 191`) | S1-9 (V4) |
| A-P3 pass line gains "peak altitude 100 m or less, no fence event" | S1-1, V4-M1 |
| Trunk limit into `gen_params_a.py:129` after D7; unrounded packed depth | E3-1 |
| New claim for the main battery wire: steady and peak current of E-HRN-12 and -15 against the 12 AWG rating (75 A peak) | V3-2 |
| Small: yaw script propeller position and inertia, plant constants from the parameters, APC table note, old numbers in documents, mission script, `structures_a.py` thrust 13.08 to 11.70 N and mass formula, staleness targets in `tools/refresh.py` | E1-11 to E1-15, V4-M6, S1-8 |

### WP-5 Simulator plant, then the simulation round (needs D9)

| Change | Finding |
|---|---|
| Elevon model in `sitl/a_aero.py`: remove the double count; roll arm **0.148 m** (not 0.195), or a separate roll coefficient 0.20 | E1-3 (V1) |
| `CM0` +0.008 to -0.007, together with the elevon fix (alone it pushes trim to 10.3 deg) | E1-4 |
| Inertia at the flying pack position; pitch gain margin with that and the grown mass is 2.014 against 2.0 on the 8 worst tasks (+0.7 %). Treat 5 % lower pitch rate gains as part of the fix, then re-run the full grid | S1-5 (V4) |
| `sitl/run_fwd.py:97-100` still uses the old 0.90 cap | V4-M1 |
| Landing cases at 0.65 m/s side speed | S1-6 |
| Runs: see D9 | E4-9, S1-1, S1-9 |

### WP-6 Test plan, bench tool, schedule

| Change | Finding |
|---|---|
| TP-1 lines: thrust factor 0.889 or more passes; 0.855 to 0.889 passes only if the weighed mass is at or below the predicted mass; below 0.855 fails. Record thrust, volts, amps, rpm at 533 and 549 gf. The watts line waits for the drag | E4-5 (V2), E1-8 |
| `bench/bench_analysis.py`: 1.9788 kg, X2216; compute the thrust factor; drop the 100 % throttle row | E4-4 (V2) |
| Arm acceptance: tap 23 to 35 Hz, four arms within 8 %; static 0.90 kg, 2.9 mm or less | E2-8 (V2) |
| TP-21 hover yaw. TP-22 hinge damper: damping band of E2-3 with 10 g and 20 g weights read at neutral, and cold torque 0.0536 N m or less | E4-13, E2-3 (V2) |
| TP-15 to TP-18 rewritten for the glass elevon; TP-18 stalls against a fixture on the horn, not the tab | E2-5, V2 missed 2 |
| TP-12 kept and re-specified on the 25x23 tube. R09 row and its uses removed | E2-12, E3-14 (V2) |
| TP-3: measure the force-stroke curve of candidate foams to 22 mm on a 33 mm block; judge the measured curve in `landing_a.py` | E2-1 (V2) |
| Hinge tape: product, claim (0.18 N/mm) and a pull test | E2-9 |
| TP-11 stall line to the value the claim needs (0.746, 0.768 at mass +3 %) | E4-14 |
| "Measure on arrival" table for every estimated size; motor-base temperature stop 55 C EST | E3-17, E2-11 |
| CG: "pack where the balance reads 26 to 30.35 mm" (`TEST-PLAN-O4B.md:362-366`, `a_build_steps.py:863, 867`) | S1-4, E1-5 |
| Coupon hours in `schedule_a.py`; order dates (last order about Fri 2027-01-08); contradictions at l.254-257 | E4-6, E4-7, E4-17 |

### WP-7 Flight documents (none exist for concept A)

Flight card, pre-flight checklist, battery sheet (4.20 V per cell), with: cant direction check with props off (V1-C), script loaded and cap logged as a no-fly item (E1-16), transition height and wind limits (S1-1, S1-6), parking rule in wind (E2-19), props parked before packing (H1-12), rib and pad check after each landing (E2-24). Findings E4-8, E4-19.

### WP-8 BOM and order files

| Change | Finding |
|---|---|
| Prices: V03 134.17, W02 68.33, R15 48.73. Total $1,991.90, margin $8.10 | seller pages (V4) |
| Product links for the 14 lines that point to a search, category or wrong page; V06 has none. Rule in `bom_a.py`: no `verified` line without a product link | E3-16 |
| Delete T8; T7 becomes "TP-3 landing pad foam", unverified; delete R09; R13 O-rings only | E3-2, E2-1, E3-14 |
| Add: signal wire ($3.37 read), R05 to $20 EST with its contents listed, one consumables line for what nobody has, XT60 half if needed | E3-2, E4-2 |
| RMRC shipping from a checkout read; R15 shipping from the seller's quote after 2027-01-04 | E3-15 |
| Straps: 2 on the aircraft, 0 spare | E2-14, E3-23 |
| Regenerate `MANUFACTURING-STRATEGY.md` and `ORDER-1.csv` after the prices | E3-18 |

### WP-9 Hangar: see section 4

### WP-10 On arrival and on the bench (no agent can do these)

Weigh motors and mounts (W-1). Measure every EST size (E3-17). Look at the arrow on the real flight controller (E4-1). TP-1 with watts (E1-2). Foam crush curves (E2-1). Damper test (E2-3). Wing twist test (S1-3). Coupon tests TP-4, TP-5, TP-13 to TP-18.

## 4. The hangar: path to no failures

**Today** (hangar main 378d740, design `concept-a-reborn`, an import from before D-286):

| Check | Result today |
|---|---|
| `plane design validate` | 48 FAIL, 15 WARN, 250 not checked, 806 PASS |
| `plane claim check` | 0 FAIL, 12 WARN, 5 SKIP (the 0 is a coincidence: main puts 1.979 kg where the old 1.47 kg gate belongs) |
| `plane baseline check` | 12 regressions; the nightly run on main is red |
| Viewer | badge "rejected"; 8 groups under "needs fixing"; old numbers (cruise 203.4 s, $1,982.94) |

The 48 FAIL rows are: 25 BOM lines not verified in the last 30 days (14 aged, 11 never verified), 15 wires "outside the airframe", 2 lumped masses, 2 bought parts without a BOM line, 2 assembly rows, 1 static margin, 1 transport box.

**Reachable target: no unexplained FAIL.** The "accepted" badge needs zero "not checked" rows and is not reachable before the coupon tests (D10). Do not clear a row by adding it to `baseline.json` or by an exemption.

**One warning first.** Fixing the hangar honestly makes some rows look worse before they look better: the hover yaw row turns from "not checked" to FAIL (1.24 against 1.5) even after the cant fix, 18 joint rows go from PASS to "not checked" when wrong ratings are removed, and the stall row passes by only 0.2 % once the real mass is used.

### Order of work

| Step | Where | What | Findings |
|---|---|---|---|
| H-0 | DBF-Combined | The source fixes of section 3 in one commit: 110 claims, 0 failing; BOM lines re-read in the order week, with date, method and evidence per line | H2a-2, H2a-3, H2a-6, H2a-10, H1-4 |
| H-1 | Pull request 1 to Tristan, claims core (about 15 lines) | `mass_pred(basic, gf, over, gate=None)`; a claim whose limit has no value is PROPOSED, not PASS; **an unconfirmed limit is treated like an unconfirmed input**; `stored_result` mark on four functions; remove the `P:req.mass_gate_kg` map; coupon SKIP text names its test, **and the 4 matching entries in `baseline.json` change in the same pull request**. Start from `H2a/hangar_trial.patch` (applies clean; its 4 test files pass; the 16 failures of the full suite also fail without it) | H2a-1, H2a-2, H2a-4, H2a-5, H2a-13; V3 patch defects 3, 4 |
| H-2 | Pull request 2, importer | From the patch: BOM id pattern `BOM ([A-Z]\d{1,2})\b` (`dbf.py:78`, `dbf_blocks.py:21`); skip BOM rows with quantity 0; thrust 11.54 N and span from the source; description from the parameters; stage notes and tools from the build steps. **Change in the patch:** `mtow_g` = 1000 x CL-A-WINDOW-MASS (2163 g), not the predicted mass; keep a newer hangar price record only if it did not come from our own earlier import. **Not in the patch, to add:** leave out `SPAR_BENCH` (and change `tests/test_build_index_design.py:288-295`: 48 stages become 44); delete the 18 joint ratings that describe other joints (`dbf_ratings.py:128-153`) and store the part pair with the rest; emit wire `waypoints` and `route`; emit the per-wire harness masses that already exist in `cad/amodel/electrical.py` `HRN_ITEMS`; emit the two elevon four-bar linkages; pack at the flying position; carry by / date / method / evidence of each BOM read | H2a-7, H2a-8, H2a-11, H2a-12, H1-7 to H1-13; V3 patch defects 1, 2 |
| H-3 | Pull requests to Tristan, core gates (he decides each) | (a) Mass: growth and overrun fields so the weight rows use 1,978.8 g, **together with** a planform that includes the skin WNG-011 and the fixed strips; with the mass alone `T3.stall` fails. Do not raise `strip_gap_tolerance_mm`. (b) Static margin: propeller term and the flying CG; expect 11 to 14 %, not our 7.5 %, because the hangar's wing method reads about 7 mm further aft. (c) Wiring: a closed cover counts as enclosed; start at the first waypoint; `exposed_ok` with a length limit on the pack leads only. (d) Transport: props at their parked angle (393.4 x 498.0 x 950 mm fits). (e) Assembly: a "seated, not bonded" relation. (f) Yaw: a yaw wind moment of its own, and a limit agreed by Dillon and Tristan. (g) Budget view: tax, shipping and reserve, or a "goods only" label. (h) BOM age rows warn in the nightly check instead of failing it. (i) `component.planform` accepted by the spar and dynamic-mode gates. (j) A current per harness | H1-2, H1-3, H1-7, H1-8, H1-11, H1-12, H1-15, H2b-1, H2b-8; V3 missed 1, 3 |
| H-4 | Pull request, designs data only | Throw away the waiting D-286 re-import. From the new main: `plane import dbf --dbf-root <DBF-Combined> --concept A --id concept-a-reborn`, then `plane claim import-dbf <DBF-Combined> A designs/concept-a-reborn`. Pass: the claim check prints only the 4 coupon SKIPs. Refresh `baseline.json` last, never to absorb a failure. Install the hangar's `aero` extra first: the refresh is refused without it | H2a-9, H2b-2, H2b-3, H1-14; V3 missed 8 |
| H-5 | Hangar viewer, our branch | First strip the laptop user path in `redesign/site/make_hangar_sections.py` (30 flight files). Then regenerate the copied Explorer sections, correct four dates in `redesign/site/app.html`, rebuild the local `viewer/data` | H2b-4, H2b-5, H2b-7, H2b-12 |
| H-6 | Tristan / Dillon | Merge pull requests 24 (reel numbers) and 25. Hide the old hand-imported `concept-a` (the list shows the same name twice). Drop the superseded local branches | H2b-6, H2b-13, H2b-14 |

### What stays red after all of it, and whether that is honest

| Row | State after the fixes | Honest? |
|---|---|---|
| `T3.control_authority` yaw | FAIL 1.24 against 1.5 in the hangar's present model | Partly. Low yaw authority is real (our own claim has 3.8 % margin; test TP-21). The hangar uses the pitch and roll wind moment for yaw, which is too severe. Decide the model and limit (H-3 f); do not hide the row |
| `T8.bom.verified` | FAIL for each of the 11 never-verified lines until it has a real page or quote; any line fails again 30 days after its read | Yes |
| `T7.electrical_rating`, battery harness | FAIL if 12 AWG is declared (44 A steady allowed, 75 A peak), else not checked | Partly. No proof claim covers the wire size: add one (WP-4) |
| `T7.assembly.touch` | FAIL until H-3 e | No: tool limit |
| `T3.stall` | PASS by 0.2 % | Yes. TP-11 measures it |
| `T3.planform_matches_geometry` | WARN, -2.9 % | No: the rectangle format cannot describe the elevon end gaps |
| `T2.joint_rf` (about 137 derived, 31 without a rating), `T2.joint_load` and `T2.sim_drop_loads` (37 each) | not checked | Yes. They need data sheets or pull tests |
| `T1.kinematic_link` (10), `T6.undriven` (2 WARN) | until the linkage is emitted (H-2) | Yes |
| `T2.fea_strength`, `T3.spar_bending`, `T3.dynamic_modes` | 1 each not checked | Yes |
| 4 coupon claims | SKIP until TP-16 to TP-18 | Yes |
| "Rejected" badge | stays | Yes, by the present rule |

## 5. All findings

Severity is the one after the double-check. "Check" column: C = confirmed, C* = confirmed with a correction (the fix here is the corrected one), NC = not checked by the verifier. Owner: SRC = DBF-Combined source, CAD = source with a geometry change (gates), TEST = bench or flight test, DIL = Dillon, HC = hangar core pull request for Tristan, HD = hangar designs data, HV = hangar viewer on our branch.

### 5.1 E1 flight physics (V1)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| E1-1 | BLOCKER | Drag area 0.0081 m2 in the parameters; CAD build-up 0.024 to 0.042 | WP-4 with D1 | SRC, CAD, DIL | C* |
| E1-2 | BLOCKER | Thrust factor 0.93 above published tests; hover watts unmeasured | TP-1 first, judge watts (D2) | TEST, DIL | C* |
| E1-3 | MAJOR | Simulator elevon 2.0 times too weak in pitch, 3.0 in roll | WP-5, roll arm 0.148 m | SRC | C* |
| E1-4 | MAJOR | Section pitching moment +0.008, should be about -0.007 | WP-5, with E1-3 | SRC | C* |
| E1-5 | MAJOR | No CG for the 1.979 kg aircraft; can pass either limit | WP-4 rule, WP-2 tray, WP-6 | SRC, CAD, TEST | C* |
| E1-6 | MINOR | Static-margin claim at a CG not flown | WP-4 | SRC | C |
| E1-7 | MINOR (MAJOR with fairings) | THR_MAX 68 derived for the old motor | WP-1, after the drag | SRC | C* |
| E1-8 | MAJOR | TP-1 lines stale; hover not judged | WP-6 | SRC | C |
| E1-9 | MINOR | Stored simulation values older than the D-286 round | WP-4 | SRC | C |
| E1-10 | MINOR | Measured section CLmax exists (UIUC 1.137 / 1.165) | Cite; range 0.75 to 0.91; keep 0.75 until TP-11 | SRC | C |
| E1-11 | MINOR | Yaw-stability script: old propeller position, unscaled inertia (Cn_beta 0.1876 to 0.1765) | WP-4 | SRC | C |
| E1-12 | MINOR | Plant and claims use different constants | WP-4 | SRC | C |
| E1-13 | MINOR | APC table note wrong | WP-4 | SRC | C |
| E1-14 | MINOR | Old numbers in current documents | E1 section 5 list | SRC | NC |
| E1-15 | MINOR | Mission script does not reproduce the mission document | Delete the mission part | SRC | C |
| E1-16 | MINOR | Flying without the spin-cap script is outside the numbers | WP-7 no-fly item | SRC | C |
| E1-17 | NOTE | Cruise power scaling is a fit | Use the polar after E1-1 | SRC | C |

### 5.2 E2 structures (V2)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| E2-1 | BLOCKER for T7 / T8 only | No foam meets the TP-3 pad window | WP-6, WP-8; a pad over 315 mm2 needs a bigger shoe plate and the gates | TEST, SRC | C* |
| E2-2 | MAJOR | Balance tabs are the elevon stops: 175 to 181 MPa at servo stall against 20 MPa EST | Endpoints, fixture, then carbon plate (WP-2) | CAD | C* |
| E2-3 | MAJOR | Damper pass line 7.1e-4 too low; the model needs 8.9e-4 | WP-4, WP-6 | SRC, TEST | C* |
| E2-4 | MAJOR | Hub bore text for the old arms (= E3-4) | WP-3 | SRC | C* |
| E2-5 | MAJOR | TP-15 to TP-18 describe the old elevon | WP-6 | SRC | C |
| E2-6 | MAJOR | Lead strip at two masses (= E3-6) | WP-2, WP-3 | CAD | C* |
| E2-7 | MAJOR | Four cup claims model a joint no longer in the aircraft | WP-4 | SRC | C* |
| E2-8 | MAJOR | Arm tap window 32 to 50 Hz would reject good arms | WP-6 | SRC | C* |
| E2-9 | MAJOR | Tape hinge has no product, claim or test | WP-6 | SRC, TEST | C |
| E2-10 | MINOR | Thread locker on printed PETG | WP-3 | SRC | C |
| E2-11 | MINOR | Motor-base temperature test has no limit | WP-6 | SRC | C |
| E2-12 | MINOR | Fin rib torsion strength has no test | Keep TP-12, re-specified | SRC, TEST | C* |
| E2-13 | MINOR | Clevis details unknown | Measure on arrival | TEST | C |
| E2-14 | MINOR | Two straps used, none spare; pack can slide forward (CG to 23.5 mm) | WP-2, WP-8 | CAD, SRC | C |
| E2-15 | MINOR | Servo count 3 in the guide, 2 bought | D14 | DIL | C |
| E2-16 | MINOR | Foam checks use old loads | = S1-2 | SRC | C |
| E2-17 | MINOR | Stale flutter note | WP-4 | SRC | C |
| E2-18 | MAJOR if no frame by mid January | Coupons need 4.5 to 5.4 kN | D13 | DIL | C* |
| E2-19 | NOTE | Parked aircraft tips in wind near 9.7 m/s | WP-7 | SRC | C* |
| E2-20 | MINOR | No transport cradle | Cradle from core offcuts, elevon locks | SRC | NC |
| E2-21 | NOTE | Cold-servo factor counted twice; needs the 8 V rail | None | - | C |
| E2-22 | NOTE | Fin bond peel rows outside the pass list | - | - | NC |
| E2-23 | NOTE | FC vibration rests on two unmeasured pad properties | TP-10b step 7b | TEST | C |
| E2-24 | NOTE | No fatigue check for the fin rib or bonds | WP-7 | SRC | NC |

### 5.3 E3 CAD, build guide, BOM (V4)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| E3-1 | BLOCKER | Car trunk not measured | D7, WP-4 | DIL | C* |
| E3-2 | BLOCKER | Wire, fasteners and consumables missing; lump sums too small | WP-8, D3 | DIL, SRC | C* |
| E3-3 | MAJOR | One carbon sheet: tight nest, no coupons | WP-3 | SRC | C* |
| E3-4 | MAJOR | Hub machining text for 12 mm arms | WP-3 | SRC | C* |
| E3-5 | MAJOR | Spar cut list 50 mm short | WP-3 | SRC | C |
| E3-6 | MAJOR | Balance step gives two weights | WP-2, WP-3 | SRC, CAD | C* |
| E3-7 | MAJOR | Drawing CGE-001 shows 17.00 for a 16 mm bore | WP-3 | SRC | C |
| E3-8 | MAJOR | Tape first, then glass over it; tape mass counted | WP-2, WP-3 | SRC, CAD | C* |
| E3-9 | MAJOR | Servo and airspeed leads shorter than their routes | WP-3, WP-8 | SRC | C |
| E3-10 | MAJOR | Bare pins on the packs | D11, WP-2 | SRC, DIL | C* |
| E3-11 | MAJOR | Props fitted before every bench power-up | WP-3 | SRC | C* |
| E3-12 | MAJOR | CAD-to-BOM map points the arms at the wrong tube | WP-3 | SRC | C |
| E3-13 | MAJOR | Shop files not ready for machining (9 open solids, no DXF, drawing faults) | WP-3 | SRC | C* |
| E3-14 | MAJOR | TP-12 needs a tube that is not bought | WP-6 (keep TP-12, re-specified; delete R09) | SRC | C |
| E3-15 | MAJOR | Shipping for the largest seller assumed $0 | D3, WP-8 | DIL | C |
| E3-16 | MAJOR | 14 BOM lines link to a page that is not the product | WP-8 | SRC | C* |
| E3-17 | MAJOR | Several drawn parts use estimated sizes | WP-2, WP-6 | SRC, TEST | C |
| E3-18 | MAJOR | Old money figures in MANUFACTURING-STRATEGY.md | WP-8 | SRC | C |
| E3-19 | MINOR | Bay cover thickness has three values | WP-3 | SRC | C |
| E3-20 | MINOR | Spar-plug pusher cannot be made from the offcut | WP-3 (dowel) | SRC | C* |
| E3-21 | MINOR | Old weights and names in the guide | WP-3 | SRC | C* |
| E3-22 | MINOR | Vx voltage measured before anything is powered | WP-3 | SRC | C |
| E3-23 | MINOR | No second try on tubes, wire or straps | WP-3, WP-8 | SRC | C |
| E3-24 | MINOR | Wire inventory not regenerated with the CAD | WP-2 | SRC | C |
| E3-25 | MINOR | STEP folder text one state behind | WP-2 | SRC | C |
| E3-26 | NOTE | Jacobs assumptions not confirmed | D13 | DIL | C |
| E3-27 | NOTE | Things that could be removed | D3 | DIL | C |

### 5.4 E4 avionics, tests, schedule (V2)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| E4-1 | BLOCKER for first power-up | Board orientation parameter and guide disagree; both wrong for the board as drawn | WP-1 (value 6), WP-2 | SRC, CAD, TEST | C* |
| E4-2 | MAJOR | ESC signal wire, airspeed and servo extensions, one XT60 half not in the BOM | WP-8 | SRC | C* |
| E4-3 | MAJOR | Receiver on a pad that is not a serial port: no stick control | WP-1 | SRC | C* |
| E4-4 | MAJOR | Go / no-go tool judges the old motor and mass, and never computes the thrust factor | WP-6 | SRC | C* |
| E4-5 | MAJOR | TP-1 pass line stale | WP-6 (0.855, not 0.850) | SRC | C* |
| E4-6 | MAJOR | Coupon tests have no schedule time; some have no equipment | WP-6, D13 | SRC, DIL | C* |
| E4-7 | MAJOR | Order plan still assumes December | WP-6 | SRC | C |
| E4-8 | MAJOR | No flight card, checklist or battery sheet; old sheet says 4.35 V; legal steps not recorded | WP-7, D12 | SRC, DIL | C |
| E4-9 | MAJOR | Failsafes: low battery and radio loss now run and pass (S1); fence breach, all failsafes together and the 72 A limiter are not | WP-5 | SRC | C* |
| E4-10 | MAJOR | Servo endpoints drive the elevons into the stops | WP-1 | SRC | C* |
| E4-11 | MAJOR | Pins on the pack side (= E3-10) | D11 | SRC | C |
| E4-12 | MINOR | Firmware not pinned; second notch can load a 240 Hz default | WP-1 | SRC | C* |
| E4-13 | MAJOR | No test for hover yaw (3.8 % margin) or cold damper torque (2.9 %) | WP-6 | SRC, TEST | C* |
| E4-14 | MINOR | TP-11 stall line does not match the claim | WP-6 | SRC | C |
| E4-15 | MINOR | ESC type parameter wrong | WP-1 | SRC | C |
| E4-16 | MINOR | Spin-cap script can step after a long bad reading | WP-1 | SRC | C |
| E4-17 | MINOR | TEST-PLAN contradicts itself | WP-6 | SRC | C |
| E4-18 | MINOR | Guide lacks the ESC capacitor and motor-to-output table | WP-3 | SRC | C |
| E4-19 | MINOR | Requirement rows with old values; 8 rows with no claim or test | WP-7 | SRC | C |
| E4-20 | NOTE | Small items | E4 report | SRC | C |

### 5.5 S1 stale simulations, re-run at 1.9788 kg (V4)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| S1-1 | MAJOR | +4.4 % entry thrust breaches the 110 m fence (111.0 m); +-5 % window peaks near 115.5 m EST | D8: start at 35 m; pass line "peak 100 m or less, no fence event" at r 1.36, 1.40, 1.47 | DIL, SRC | C* |
| S1-2 | MAJOR | Foam-at-spar claim uses an old load and is no longer a load path | Retire it (WP-4) | SRC | C* |
| S1-3 | MAJOR | Flutter checks use a wing 78 g lighter than the CAD wing and no skin stiffness | WP-4 | SRC, TEST | C* |
| S1-4 | MAJOR | Growth mass in estimated parts puts the CG at 32.8 to 33.4 mm at the aft stop (limit 30.75) | = E1-5 | SRC, TEST | C* |
| S1-5 | MINOR | Pitch inertia in the plant 2 to 4 % high. With the pack aft and the predicted mass in the FE model the lowest pitch gain margin is 2.014 against 2.0 (8 worst tasks; roll 2.080) | WP-5 | SRC | C |
| S1-6 | MINOR | Touchdown side speed 0.63 m/s against 0.5 assumed; stroke 20.95 mm at 0.65 (4.8 % margin) | WP-5 | SRC | C |
| S1-7 | MINOR | Bridge torsion margin 11 %, stored 24 % | WP-4 | SRC | C |
| S1-8 | MINOR | Staleness check does not watch these inputs | WP-4 | SRC | C |
| S1-9 | MAJOR | Low-battery run-out in wind: fence bound 242.4 m against 240 at the 150 m leg | D8, WP-4 | DIL, SRC | C* |

The last run finished after the double-check read the report: gain margin with the grown mass, the D-282 roll gains and the pack aft, 8 worst tasks, lowest pitch 2.014, roll 2.080, yaw 2.1 (`T293_sims/gm_inertia_grow_t293.txt`). The verifier's estimate was 2.03.

### 5.6 Seller pages (V4)

| Line | Result | Action | Check |
|---|---|---|---|
| V03 flight controller | $129.01 to $134.17, 4 left | BOM | C |
| W02 charger | $63.34 to $68.33, in stock | BOM | C |
| R15 tube (Carbonwebshop) | EUR 45.58 = $48.73; seller closed to 2027-01-03; US shipping by quote | BOM; quote | C* |
| W01 flight pack | $54.99, **Sold Out** (browser read) | D4 | NC (page refused the verifier) |
| V01 radio | Charcoal backorder; Crush Blue in stock, same price | D5 | C |
| V04 GPS, V06 cells, W03 bags, R07 thin CA | backorder | Order plan; RMRC holds whole orders | C |
| R12 damper fluid | Back Order, no date | D6 | C |
| P01 motors | $22.99, in stock (was backorder) | Update note | C |
| W08, W11 | 4 and 8 left | Order early | C |
| R05, R11, R13, W09, G02 | allowances too small or unproven | WP-8 | C* |
| W05, V06, R07, R10, R14, R16, T5, T4, T12, six Amazon lines | link is not a product page | WP-8 | C* |
| Hinge tape (DuBro 916) | unavailable | E2-9 | C |
| Ten Amazon lines, three Zoro lines | not readable by any tool | Section 6 | NC |

### 5.7 Added by the double-check

| Id | Severity | Problem | Fix | Owner |
|---|---|---|---|---|
| V1-A | BLOCKER for printing | `CGE-003-LL.stl` has no holes (volume 12,092.9 against 11,801.5 mm3) | WP-2; until then print UR four times | SRC |
| V1-B | MAJOR | No pack travel left to move the CG aft | WP-2 | CAD |
| V1-C | MINOR | Nothing checks the cant direction on the finished aircraft | WP-7 | SRC |
| V2-1 | MAJOR | The flight controller in the CAD is not the real board | WP-2 | CAD |
| V2-2 | MAJOR | TP-18 would break the stop it is meant to prove | WP-6 | SRC |
| V2-3 | MINOR | Two lanes used TP-21 for different tests | TP-21 yaw, TP-22 damper | SRC |
| V4-M1 | MAJOR | Entry window does not fit under the fence (usable +-2.8 % against +-5 %) | D8 | DIL, SRC |
| V4-M2 | MAJOR | A fence breach during transition raises pitch use to 0.76 to 0.84 | D8, "no fence event" | SRC |
| V4-M3 | MAJOR | No second source for the flight pack | D4 | DIL |
| V4-M4 | MINOR | A price change on reserve lines counts more than once ($1 on a pack costs $3.31 of margin) | Use when judging quotes | - |
| V4-M5 | MINOR | Cut list still says "R14, price not found" | WP-3 | SRC |
| V4-M6 | MINOR | `structures_a.py` still uses 13.08 N per motor | WP-4 | SRC |

### 5.8 Hangar lanes

#### H1 validate and baseline rows (H1-1 in V1, the rest in V3)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| H1-1 | BLOCKER | All four motor cups canted the same way: 1.64 N m hover yaw as drawn | WP-2: flip UR and LL | CAD | C |
| H1-2 | MAJOR | Hangar mass 1,714 g (CAD parts) against our 1,978.8 g; the real mass exposes a stall FAIL | H-3 a, with the wing area in the same change; `mtow_g` 2163 | HC, HD | C* |
| H1-3 | MAJOR | Static margin 16.4 %: neutral point 59.2 against 45.9 mm (3.9 wing method, 3.3 viscous, 6.1 propellers), CG at the forward stop | H-3 b, H-2 | HC, HD | C* |
| H1-4 | MAJOR | 25 BOM lines not verified within 30 days (14 aged, 11 never) | H-0, H-2 | SRC, HD | C |
| H1-5 | MAJOR | Old mass formula in the hangar | H-1 | HC | C |
| H1-6 | MAJOR | Claims at the retired 1.47 kg mass recompute at 1.979 kg | WP-4, H-1 | SRC, HC | C |
| H1-7 | MAJOR | 15 wiring rows "leave the envelopes" | H-2 and H-3 c; routes alone fix 0 of 15, with the cover 12, with the start point 14 | HC, HD | C* |
| H1-8 | MAJOR | Importer types old values (span 900 mm, thrust 8.81 N, old motor text) | H-2; the planform WARN stays at -2.9 % | HC | C* |
| H1-9 | MINOR | Lumped harness mass 87.1 g over the point-mass caps | H-2: emit the per-wire masses that exist (45.2 g on the arms) | HC | C* |
| H1-10 | MINOR | Two bought parts "have no BOM line": one-digit BOM ids not matched | H-2 | HC | C |
| H1-11 | MINOR | Assembly rows: spar placed twice; damper rotor "touches nothing" | H-2, H-3 e | HC | C |
| H1-12 | MINOR | Packed aircraft "does not fit": props drawn at one angle | H-3 d; WP-7 "park the props" | HC, SRC | C* |
| H1-13 | MINOR | Elevon joints undriven; linkage not checked | H-2; may expose new rows | HC | C |
| H1-14 | MINOR | Baseline regressions are ageing BOM dates and a missing package | H-4 | HD | C |
| H1-15 | NOTE | Rows not checked, and the data each needs | H-3 i; two rows turn FAIL when the data is added (yaw, 12 AWG harness) | HC, HD | C* |

#### H2a claims, calculations, importer (V3)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| H2a-1 | MAJOR | `mass_pred` is the old formula: 3 FAIL and 5 SKIP on a current import | H-1 | HC | C |
| H2a-2 | MAJOR | Importer swaps the retired 1.47 kg for 1.979 kg: 4 WARN | WP-4 (retire four claims), H-1. Also "114 claims" text in `docs/DEMO-INDEX.md`, `docs/integration/team-handoffs.md`, `redesign/site/app.html` | SRC, HC | C |
| H2a-3 | MINOR | Our pack mass 270 g; the CAD pack is 273.4 g | WP-4 | SRC | C |
| H2a-4 | MAJOR | A claim whose limit cannot be computed shows PASS | H-1, widened to unconfirmed limits | HC | C |
| H2a-5 | MAJOR | Ten claims counted as recomputed only read stored results | H-1 | HC | C |
| H2a-6 | MAJOR | 58 of 114 claims only read; some stored values are old | WP-4; do not port more before ordering | SRC | C |
| H2a-7 | MAJOR | 18 "sourced" joint ratings describe other joints | H-2. The 18 rows go from PASS to "not checked": that is the honest state | HC | C* |
| H2a-8 | MAJOR | Importer gaps behind each hand edit | H-2, with `mtow_g` 2163 | HC | C* |
| H2a-9 | MAJOR | The waiting re-import is at D-286 | H-4: discard it | HD | C |
| H2a-10 | MAJOR | The hangar held newer prices than our BOM | WP-8 | SRC | C |
| H2a-11 | MINOR | BOM id pattern misses one-digit ids (20 parts lose the link) | H-2 | HC | C |
| H2a-12 | MINOR | Spar duplicated in the assembly | H-2: leave out `SPAR_BENCH` | HC | C |
| H2a-13 | NOTE | Four coupon claims stay SKIP and say what they wait for | H-1 with the baseline rename | HC | C |
| H2a-14 | MINOR | Hangar tests against our source never run (typed path of another laptop) | Later pull request | HC | C |
| H2a-15 | NOTE | Small items (file encoding; two unused calculations) | H-2 | HC | C |

#### H2b tests, pull request checks, viewer (V3)

| Id | Severity | Problem | Fix | Owner | Check |
|---|---|---|---|---|---|
| H2b-1 | MAJOR | Hangar main is red every night: BOM reads age past 30 days (16 dated lines fail by 12-23) | H-0, H-3 h | SRC, HC | C* |
| H2b-2 | MAJOR | Committed concept A is an old import; viewer shows old numbers | H-4 | HD | C |
| H2b-3 | MAJOR | The waiting re-import adds 3 FAILs and is out of date | H-1, H-4 | HC, HD | C |
| H2b-4 | MAJOR | Copied Explorer sections stale in all three checkouts | H-5 | HV | C |
| H2b-5 | MAJOR | Re-running the section script puts a laptop user path into 30 public files | H-5, first | SRC | C |
| H2b-6 | MAJOR | Team reel on main shows old numbers | H-6: merge pull request 24 | Tristan | C |
| H2b-7 | MAJOR | Local viewer data is 6 days old | H-5 | local | C |
| H2b-8 | MAJOR | Budget view reads as if $578.84 were left and two airframes fit | H-3 g | HC | C |
| H2b-9 | MAJOR | "Rejected" badge cannot turn to "accepted" with the present rules | D10 | DIL | C* |
| H2b-10 | MAJOR | What must be true for each red mark (summary) | this section | - | C |
| H2b-11 | NOTE | The "known" failing swept-pose test passes on main | None | - | C |
| H2b-12 | MINOR | Four leftover dates in `redesign/site/app.html` | H-5 | SRC | C |
| H2b-13 | MINOR | Open and superseded hangar branches | H-6 | DIL | C |
| H2b-14 | NOTE | Old `concept-a` listed under the same name | H-6 | DIL | C |

#### Added by V3

| Id | Severity | Problem | Fix | Owner |
|---|---|---|---|---|
| V3-1 | MAJOR | The hangar yaw row fails after the cant fix (1.281 N m against a 1.036 N m wind moment, limit ratio 1.5) | H-3 f | HC, DIL |
| V3-2 | MAJOR | No proof claim covers the main battery wire (12 AWG; 75 A peak) | New claim with steady and peak current of E-HRN-12 and -15 | SRC |
| V3-3 | MINOR | The hangar tests only harnesses that touch the pack | H-3 j | HC |
| V3-4 | MAJOR | A claim can pass against an unconfirmed limit | H-1 | HC |
| V3-5 | MINOR | Our own old price can outlive a downgrade to "unverified" | H-2 | HC |
| V3-6 | MINOR | Pull request 1 turns the baseline check red by 4 renamed rows | H-1 | HD |
| V3-7 | MINOR | `A.param:67` comment says 41 A peak (old motor); peak is 75 A against the 72 A limiter. Check whether the limiter cuts thrust in the thrust-to-weight cases | WP-1 | SRC |
| V3-8 | MINOR | The baseline cannot be refreshed on this laptop until `aerosandbox` is installed | H-4 | local |

## 6. Hand-read list

No tool could read these today (Amazon and Zoro refuse automated reads; RaceDayQuads refused the verifier). Open each in a browser in the order week. URLs: V4 section 5.

- **W01** flight pack (RaceDayQuads): sold out at 18:30 today; read again. Second-source candidates: the same pack at GetFPV, a GNB 2800 mAh 4S 100C pack.
- **Zoro:** T1 ($43.29), T11 ($33.69), S1 ($10.19).
- **Amazon:** V07, B03, T2, S2 (product pages); R03, G05, T6, T9 (the BOM has a search page; candidate products are listed in V4, not opened); T7, T8 (skip if dropped).
- **Local store:** R01 foam, T10 rod. **G02:** choose the four products first.

## 7. Limits of this audit

- No flight simulation, FE sweep or gate was run by the verifiers. The S1 lane ran the simulations; the E3 lane ran the CAD gate. The build-sequence gate (45 minutes) and the exported-model gate (stopped at 30 minutes) rest on stored results.
- The drag build-up uses published coefficients and estimates, not a test. The largest open number is a round tube behind a flat plate (the fins).
- Hover watts, foam curves, damper constant, skin stiffness and pad properties are unmeasured until parts arrive.
- Not checked by any verifier: E1-14, E2-20, E2-22, E2-24, the legal rows of E4-8, the exchange rate, and the seller pages named in V4 section 7.
- The repo has no agent log (hooks not adopted, `LOCAL.md`), so agent process could not be scored.

## 8. Process

- Standard: Agent Standard v0.2. Skill: `superpowers:dispatching-parallel-agents` for the launch.
- Agents: 5 scouts on Sonnet (H1, H2b, three seller-page scouts), 5 reviewers on Opus (H2a, E1, E2, E3, E4), 1 builder on Opus for the simulation re-runs (AM-450), 4 fresh reviewers on Opus 5.6 at extra-high effort for the double-check (AM-451). 15 in all. Three stopped at their turn limit and were resumed once (H1, S1, H2b).
- The conductor read the hangar viewer, three seller pages and the cant geometry first-hand (`A/mechanism/out/T286_data/conductor/`, `viewer/`, `seller-pages-4-conductor.md`).
- Left on disk for a decision: the audit checkout `../dbf-hangar-audit` (clean, hangar main 378d740) and scratch hangar copies under the session scratch folder (they can be deleted).
- Tracked files: unchanged by the audit, checked with `git status` in DBF-Combined and the four hangar checkouts after the last agent finished. The only modified tracked files are the records (`docs/spec-amendments.md`, its seal, `docs/task-ledger.md`, `docs/session-log.md`, `docs/session-state.md`).
