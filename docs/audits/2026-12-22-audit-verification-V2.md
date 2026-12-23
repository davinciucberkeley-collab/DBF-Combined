# Verification V2: audit lanes E2 (structures) and E4 (avionics, tests) (T-295, AM-451)

Date 2026-12-22. Reviewer: Opus 5.6, independent of the lanes. Design state D-288. I tried to break each finding from the primary source.
Nothing in the design was changed. `A/` = `redesign/qp/A/`, `V2/` = `A/mechanism/out/T286_data/V2/`. EST = estimate, CALC = my arithmetic. All web pages were read on 2026-12-22.

**Result, 44 findings: 21 confirmed, 20 confirmed with a correction, 0 wrong, 3 not checked.** No finding is false. Seven proposed fixes would not work, or would cause a new fault, as written:

| Finding | Fix as written | Correct fix |
|---|---|---|
| **E4-1** | `AHRS_ORIENTATION 4`, arrow aft | The arrow cannot point aft on the drawn board. Arrow to the **left wing tip, `AHRS_ORIENTATION 6`** |
| E4-5 | TP-1 fail line 0.850 | **0.855**. At 0.850 three claims fail |
| E4-10 | Servo endpoints 1260 / 1740 | **1280 / 1720**. A fast servo reaches the stop with 1260 / 1740 |
| E2-1 | XPS pad of 150-250 mm2 | At the data-sheet minimum the XPS in the BOM needs **361-375 mm2**, more than the shoe plate |
| E2-4 | Hub bore 10.0 mm | 10.0 mm leaves no glue gap on a 10 mm tube. **Measured tube OD + 0.2 mm** |
| E2-8 | 1.19 kg, accept 2.9-3.8 mm | It still rejects good arms. **0.90 kg, accept 2.9 mm or less** |
| E4-6 / E2-12 | E4 deletes TP-12, E2 adds a test to it | Keep TP-12, re-specified on the 25x23 tube |

## 1. Checks re-run

| Command | Result |
|---|---|
| `python -I tools/ledger_audit.py` | exit 0; 126 requirements, 294 tasks, 0 errors (`V2/ledger_audit.txt`) |
| `python -I redesign/qp/A/bom_a.py` | exit 0; total 1,983.71, margin 16.29; 11 of 58 lines unverified; margin -57.68 with +30 % on them (`V2/bom_a.txt`) |
| `python -I redesign/qp/A/schedule_a.py` | exit 0; slack +2 d; -13 d at p 0.60; -2 d at hours x1.25 (`V2/schedule_a.txt`) |
| `python -I redesign/qp/A/bench/bench_analysis.py --selftest` | 23 PASS, 2 FAIL, 3 NOT RUN; limits are the MN2212 at 1.47 kg |
| `V2/derate_sweep.py` (the repo's own claim functions) | 0 fails at derate 0.855; 3 at 0.850; cruise also fails at 0.840 |
| `V2/flutter_v2.py` (my own bisection on the repo model) | least damping 8.91e-4 N m s/rad (E2: 8.85e-4) |
| `V2/pad_foam.py` (bounds, no simulation) | under E2-1 |

Not run, by instruction: SITL, landing, FE, vibration. I did not run `run_all.py` or the CAD gates, because they rewrite tracked files.

## 2. Lane E2

### E2-1  No foam that meets the landing pad specification has been identified
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:**
  - `A/structures/landing_a.py` is an elastic ramp, a flat plateau and a permanent set: a crushable foam, not a rubbery one.
  - 37.5 N on 12 x 15 mm is 208 kPa (CALC). TEST-PLAN-O4B.md l.86-88 accepts only 37.5-39.0 N, zeta 0.02-0.05, 22 mm.
  - I opened https://www.foamorder.com/material-safety/closed-cell-foam. The two tables read 9 / 15 / 17 and 18 / 28 / 30 psi, then 5 / 9 / 10 and 13 / 21 / 24 psi, as E2 says. The page does not name the material of either table.
  - BOM T7 and T8 both link to the same Amazon search for EVA foam (`A/BOM-A.csv` l.48-49), although T8 is called PE.
- **Correction (XPS option):**
  - The foam in the BOM is FOAMULAR 150 (R01, `BOM-A.csv` l.23). Its data sheet gives **15 psi (104 kPa) minimum** at yield or 10 % (ASTM D1621; https://owenscorning.com/dms/23513, October 2025). E2 assumed 150-250 kPa.
  - At 104 kPa the pad needs 361-375 mm2. The shoe plate is 21 x 15 = 315 mm2 (`A/cad/amodel/electrical.py:1562`).
  - FOAMULAR NGX 250 is 25 psi (172 kPa) minimum (https://www.owenscorning.com/dms/43522). That needs 218-227 mm2 and fits, but it is not in the BOM.
  - These are minimums. The real board may be stronger, so measure it first.
  - "Near-flat plateau" is not proven. XPS is closed-cell and 22 mm on a 33 mm pad is 67 % strain. If the trapped gas stays in, the stress at 22 mm is up to 3.1 times the start value, about 63 N per foot (`V2/pad_foam.txt`). The frame was checked for 41-56 N.
  - The R01 sheet is 25.4 mm thick and the pad is 33 mm. It must be laminated from two layers, or cut with the load in the sheet plane, which the data sheet does not cover.
- **Fix check:** Steps 1, 3, 4 and 5 are right. Step 4 (judge the measured curve in the landing model) is the important one, because it removes the unreachable box. Change step 2 to: "XPS is a candidate. Measure the full force-stroke curve to 22 mm on a 33 mm laminated block, then size the area." Side effects: a pad over 315 mm2 needs a bigger shoe plate, a CAD change and the 3-D gates. Crushed XPS does not recover, so inspect it after every landing and carry spares. Re-run: landing (10 cases) and load-path rows with the measured curve.
- **Severity:** BLOCKER for buying T7 and T8 only. MAJOR for the design. It should not hold the rest of the order.

### E2-2  The balance-strip tabs are the elevon stops, and they cannot carry the stop load
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** `A/cad/amodel/wing.py` draws two 6 x 1.2 mm tabs and bosses that touch the tab at 21 deg. The build text says "the tab touches the boss (stop)". Section modulus 6 x 1.2^2 / 6 = 1.44 mm3. Stall 56.9 N x 9.155 mm = 0.521 N m, half per tab. That is 181 MPa at the hinge line and 175 MPa at the root (E2). Allowable 20 MPa EST. The gust case, 2.3 MPa in the butt joint, also reproduces.
- **Correction:** The load only appears if the servo is told to go past the stop. Two things do that today: the endpoints in A.param (E4-10) and test TP-18, which orders it. With correct endpoints, normal flight never loads the tab this way. The weak butt joint in a gust stays a real fault without any stall.
- **Fix check:** Option A works on strength (94 MPa, 136 factored, CALC agrees). It is not complete:
  - A 4 mm deep plate stands 1.4 mm further out on each face than the 1.2 mm tab. The bosses and all four lens caps must grow by about that much (`cap_env()` builds the cap from the tab outline). That is a bigger bump on the wing.
  - Simplest order of work: (1) correct the endpoints; (2) make TP-18 stall the servo against a fixture on the horn, not on the tab; (3) then do option A for the gust and fault case.
  - Re-run: 3-D gates, flutter with the new tab mass, `run_all.py`.
- **Severity:** MAJOR.

### E2-3  A hinge damper that meets the written pass line can still flutter
- **Verdict:** CONFIRMED WITH CORRECTION (the test method; the numbers stand).
- **How I tested it:** Own bisection on the repo model (`V2/flutter_v2.txt`): least damping 8.91e-4. At the written hot line 4.0e-4 flutter starts at 22.0 m/s, and at 7.1e-4 at 26.5 m/s. The requirement is 28.8. At 1.2e-3 it starts at 32.0 m/s. With the old elevon (9.6 g, 15.6 g lead) 7.1e-4 is stable, which confirms the cause. Lines read at `A/proofs/claims_a2_struct.py:38` and `claims_a0_base.py:150`.
- **Fix check:** The band 2.0e-3 to 3.6e-3 at 25 C and at least 1.2e-3 at 50 C is right (8.91e-4 x 1.35 = 1.20e-3; / 0.6 = 2.0e-3). A 10 % heavier elevon is still stable at 1.2e-3 (my run). The test needs three changes:
  - 2 g and 4 g are too light. 2 g at 50 mm is 9.8e-4 N m. A tape hinge with 0.01 N m/rad of spring stops that within 0.1 rad. Use about **10 g and 20 g** (1.5 and 3.0 rad/s expected).
  - Two weights cancel the spring only if both speeds are read at the same angle. Read both as the elevon passes neutral.
  - The number clashes with E4-13. Use one sheet, **TP-22 hinge damper**, for this test and the cold torque test. TP-21 is the yaw test.
- **Severity:** MAJOR.

### E2-4  The build guide tells the shop to bore the hub 2 mm too large
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** `A/cad/a_build_steps.py:188` and `:192` say 12 and 14 mm bores and 16 mm across flats. `wing.py:108` and `:691-698` give a 10x8 arm, a 12 mm doubler and 14 mm across flats. I opened `A/drawings/out/CGE-001.png`: its feature table has 10.00 and 12.00 mm bores, its title text still says 16 mm across flats, its mass is 43.3 g. Cage sum with four 14.96 g cups is 238.9 g (CALC).
- **Correction:** Boring exactly 10.0 and 12.0 mm leaves no glue gap. The repo allows 0.1 mm per side at the cup and the doubler (10.2 mm bore, `wing.py:696`, `:1447`). `a_build_steps.py:192` itself says bond-fit diameters are open until coupon C-5.
- The 17.00 mm "bridge bore" is only the widest point of the 0.5 mm rounded mouth (`wing.py:712`, `:1417`). The bore is 16 mm. Relabel it; do not change it.
- **Fix check:** Write "finish-ream to the measured tube OD + 0.2 mm (about 10.2 mm; 12.2 mm over s 11..32); final value from TP-4". Drill the TP-4 sleeves the same. At 12.2 mm the wall at the flats is 0.9 mm, below the 1.0 mm of D-220, so either make the flats 14.2 mm or accept 0.9 with a check. Regenerate the drawings and guide, re-run the 3-D gates.
- **Severity:** MAJOR.

### E2-5  The elevon tests TP-15 to TP-18 describe the old elevon and miss the stall torque
- **Verdict:** CONFIRMED.
- **How I tested it:** TEST-PLAN l.336-339 says "tape-skinned", 1.28 deg and 0.161 N m. `linkage_loads_check.json` has 0.863 deg and the glass cell.
- **Fix check:** Right and complete, with one addition: TP-18 must not stall against the balance tab until E2-2 is fixed. I did not trace the source of the new 0.166 N m step.
- **Severity:** MAJOR.

### E2-6  The lead strip is specified at two different masses
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** The step has both 10.0 g and "15.6 g +- 0.3 g, total 16.1 g". 106 x 10 x 1.3 mm = 15.6 g, and 6.4 x 106 x 1.3 mm = 10.0 g (CALC). BOM R11 is 1.3 mm sheet.
- **Fix check:** Works. The clearance worry is smaller than E2 says. The strip grows 0.23 mm per face, not 0.47. It is also shorter: its front corner rises 8.9 mm at 21 deg instead of 9.3 mm (CALC). `cap_env()` regenerates the caps from the strip outline. Re-run the collision gate with E2-2.
- **Severity:** MAJOR.

### E2-7  Four motor-cup claims judge a joint that is no longer in the aircraft
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** `A/proofs/claims_a2_struct.py:83-86` reads values from `A/structures/arm_cup_checks.md`, which models M2.5 screws on 19 x 16 mm. The build uses four M3 with nyloc at 12 mm from the axes (`a_build_steps.py`, step B1a). `:89` still uses a PETG endurance value for the 6061 hub.
- **Correction:** 0.70 is not the final number. After the last cup change the FE gives **0.66** against 20 MPa, and **0.75 EST** against the 9.5 MPa layer strength. The layer value was scaled, not run (`A/mechanism/out/T115_cup_fea.md:124-125`). Quote both.
- **Fix check:** Right. The PETG now sits under the **nut**, not a screw head, so compute CUP-HEADPULL for an M3 nyloc. My check: 22 N per screw in the 30 N strike on about 17 mm2, about 1.3 MPa. The blade stop gives 2.4 MPa. Both pass.
- **Severity:** MAJOR for the claims. The part looks sound.

### E2-8  The arm acceptance tests would reject good arms
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** Cantilever, 10x8 tube, 0.246 m, 108-123 g at the tip, E 61-90 GPa: 26.8-34.7 Hz with a perfectly rigid root. The guide says stop below 32 Hz (`A/BUILD-GUIDE-A.md:2739`). FE arm modes run 23-34 Hz (`A/structures/structures_run.md` s4).
- **Correction:** The static fix fails for the same reason as the old text. At 11.7 N a rigid root gives 3.28 mm at E 61, 2.86 mm at E 70 and 2.23 mm at E 90 (CALC). E2's window of 2.9-3.8 mm would reject the two stiffer, better arms.
- **Fix check:** Keep the 0.90 kg weight and make it one-sided: **2.9 mm or less** (equal to 3.8 mm at 11.7 N). Below 1.6 mm, re-check the clamp. The tap window 23-35 Hz with four arms within 8 % is right.
- **Severity:** MAJOR.

### E2-9  The tape hinge holds the elevon on, and it has no product, claim or test
- **Verdict:** CONFIRMED.
- **How I tested it:** `a_build_steps.py:80` says "product and thickness -". BOM R05 is a $10 EST lump that also covers epoxy and fasteners. No hinge-strength claim in `A/proofs/out/CHAIN.md`. 56.9 N / 310 mm = 0.18 N/mm (CALC).
- **Fix check:** Right and complete. Do the hinge pull at the horn before the damper is bonded. Both E2-3 and TP-22 need the hinge spring to be small.
- **Severity:** MAJOR.

### E2 minor findings and notes

| Finding | Verdict | How I tested it, and any correction | Severity |
|---|---|---|---|
| E2-10 thread locker on PETG | CONFIRMED | Opened the Loctite 243 sheet (https://datasheets.tdx.henkel.com/LOCTITE-243-SG-en_GL.pdf); the quote is there. Steps at `a_build_steps.py:304`, `:621-627` call for it | MINOR |
| E2-11 no motor-base temperature limit | CONFIRMED | TEST-PLAN l.60 "HDT not read". 55 C EST is a fair stop until the filament sheet is read | MINOR |
| E2-12 fin rib torsion has no test | CONFIRMED WITH CORRECTION | TP-12 uses the old 14x12 tube. **E4-6 wants TP-12 deleted: do not.** Re-specify it as this $0 proof on the 25x23 offcut (0.569 m left) | MINOR |
| E2-13 clevis details | CONFIRMED | `a_build_steps.py:656` presses a separate pin that is not what is bought | MINOR |
| E2-14 straps, pack can slide | CONFIRMED | BOM says 1 + 1 spare, CAD has two on the aircraft. 273 g x 29 mm / 1.979 kg = 4.0 mm, so the CG goes to 23.5 mm, ahead of the 26 mm limit. Tray lip geometry not checked | MINOR; the slide is worth fixing before first transition |
| E2-15 servo count | CONFIRMED | `a_build_steps.py:590` "3 x", BOM M01 qty 2 | MINOR |
| E2-16 foam checks use old loads | CONFIRMED | Lane S1 finds the same MS -0.04 (`A/mechanism/out/T293_report.md`, S1-2). Retire the claim | MINOR |
| E2-17 stale flutter note | CONFIRMED | Note says 28.5 (`claims_a2_struct.py:53`), value is 30 (`CHAIN.md:1903`) | MINOR |
| E2-18 coupons may not be runnable | CONFIRMED WITH CORRECTION | The loads quoted (2.6-3.5 kN) are superseded. The current TP-4 line is 4.47 MPa, **5.40 kN** x (1 + u) (TEST-PLAN l.221). On a 10 mm tube the same stress is 4.5 kN (CALC). The need for a frame is greater than E2 says | MAJOR if no frame or lever rig is found by mid January |
| E2-19 wind tips the parked aircraft | CONFIRMED WITH CORRECTION | Arithmetic is right. Cd 2.0 is for an infinitely long plate. For this wing about 1.2 is the usual textbook value (no source opened), so tipping is near 9.7 m/s, above the 8 m/s survival gust. Keep the parking rule; use Cd 1.2-1.3 in the claim | NOTE |
| E2-20 no transport cradle | not checked | - | - |
| E2-21 cold servo factor counted twice | CONFIRMED | `CHAIN.md:449` divides by 1.5 and then the limit is 1.5. Real torque is 2.3 times the cold load. 1.544 x 7.77 / 8 = 1.500 | NOTE |
| E2-22 fin bond peel | not checked | - | - |
| E2-23 FC vibration on EST pads | CONFIRMED | `A/mechanism/out/D286_sims/REPORT.md` lists it as not re-run and mass independent | NOTE |
| E2-24 no fatigue check | not checked | - | - |

## 3. Lane E4

### E4-1  The build guide mounts the flight controller backwards for the parameter it loads
- **Verdict:** CONFIRMED WITH CORRECTION. **The fault is real. The proposed value 4 is also wrong for the board as drawn.**
- **How I tested it:**
  - `A/A.param:330` is 0. `a_build_steps.py:725` and five nearby lines say arrow aft. The two conflict, as E4 says.
  - Origin: the K09-L text was "arrow -x (cruise nose), AHRS_ORIENTATION 0" (`redesign/team/F3/avn_data.py:49`). Concept A changed the words to "aft" and kept the 0.
  - Holybro's pinout photo and dimension drawing (https://docs.holybro.com/autopilot/kakute-h743-wing/pinout and /dimensions) show the arrow along the **45 mm** side. The battery pads, GPS and I2C sockets are on the short edge behind the arrow. M1-M8 are along the right side.
  - The CAD lays the 45 mm side along the **span** (`electrical.py:624-627`). So the arrow can only point at a wing tip. "Aft" is not possible.
  - The CAD puts the battery pads on the inboard short edge (`electrical.py:789`, y -50 mm). The arrow is opposite, so it points outboard, to the **left wing tip**.
  - ArduPilot Plane 4.7.3 source: value 6 is yaw 270 (`rotations.h`), and that rotation sends the board's forward axis to body left (`vector3.cpp:60-62`).
  - The tailsitter guide says to set orientation for fixed-wing flight (https://ardupilot.org/plane/docs/guide-tailsitter.html), so no pitch rotation is added.
- **Correct value, by where the arrow points (board flat on the wing, arrow side up):**

| Arrow points to | AHRS_ORIENTATION |
|---|---|
| Leading edge | 0 |
| Right wing tip | 2 |
| Trailing edge | 4 |
| **Left wing tip (board as drawn)** | **6** |

- **What each wrong value does:** with 0 or 4 on this board, roll is read as pitch and pitch as roll. The aircraft is lost at first lift-off.
- **Fix check:** E4's option A fails twice: the board cannot go in that way, and turning it so the 45 mm side runs fore-aft would overlap the ESC by about 2.5 mm (CALC). Do this instead:
  1. `A.param:330` -> `AHRS_ORIENTATION,6`.
  2. `a_build_steps.py:710, 712, 717, 725, 728, 783`: "arrow toward the left wing tip (outboard), AHRS_ORIENTATION 6 = yaw 270". Regenerate the guide.
  3. Redraw the FC pads. The CAD has S5, S6 and the ESC signals on the aft edge and GPS / I2C on the front edge. The real board has neither. With value 6 the battery, GPS and I2C leads arrive on the correct inboard edge; only the ESC and servo signals move to the leading-edge side. Update the wire lengths and re-run the 3-D gates.
  4. Keep E4's two hand tests. **They decide the value, not this table.** Raise the leading edge: horizon shows nose up. Drop the right wing: horizon shows right roll. The elevons oppose both.
  - `INS_POS1` does not change. No simulation needs a re-run, but the runners skip this parameter, so no simulation can ever catch it.
- **Severity:** BLOCKER for first power-up. $0. It does not change the order.

### E4-2  Parts the avionics build needs are not in the BOM
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** Read the RMRC pages. The FC includes a "JST-GH Wire Harness Set for CAN, GPS, and I2C Peripherals" and a capacitor. The receiver includes a CRSF wire. The ESC includes a capacitor, an XT30 lead and a 30 mm signal cable. The airspeed kit includes a 15 cm lead. BOM has only 18 AWG and 12 AWG wire. FC price today $134.17 against 129.01. The WM150 is XT60.
- **Correction:** The GPS lead is mostly solved by the FC harness set (its length against the 0.150 m route is not stated). The receiver lead is supplied. Still missing: ESC signal wire (5 x 0.134 m), airspeed extension (4 x 0.621 m), servo extension, and probably one XT60 half. I did not re-read the charger price.
- **Fix check:** Right. Ask for scrap wire first. About 4 m of 26-28 AWG is enough (CALC).
- **Severity:** MAJOR. A few dollars of wire does not block the order.

### E4-3  The receiver is wired to a pad that is not a normal serial port
- **Verdict:** CONFIRMED WITH CORRECTION. **It is worse than stated: no stick control at all.**
- **How I tested it:** Board file at Plane 4.7.3, `hwdef.dat:113-120`: R6 is a timer input unless `BRD_ALT_CONFIG` is 1. The board page says that input takes all protocols "except CRSF/ELRS and SRXL2 which require a true UART connection" (https://ardupilot.org/plane/docs/common-kakuteh7wing.html). In the source the CRSF backend has no pulse decoder.
- **Fix check:** R5 / T5, `SERIAL5_PROTOCOL,23`, `SERIAL6_PROTOCOL,-1` is right. Prefer it to `BRD_ALT_CONFIG,1`: ArduPilot asks for a port with DMA for ELRS (https://ardupilot.org/plane/docs/common-tbs-rc.html) and serial 6 has none. On the flight board R5 and T5 are not next to each other, so name both pads in the step and draw them.
- **Severity:** MAJOR. $0; it would show at first bench power-up.

### E4-4  The go/no-go tool judges the wrong motor and the wrong mass
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** Read and ran `A/bench/bench_analysis.py`. Mass 1.47, 13 A, Kv 780. Thrust lines 533 / 1,035 / 828 gf reproduce.
- **Correction:** The tool picks its test from the motor name (l.124). An X2216 log goes to the old X2212 lines (l.186-197): 1,100 gf, 25 A, 872 gf. So the false "13 A" fail happens only if the log is labelled MN2212. The real problem is that **the tool never computes the derate** for the X2216, and 1,100 gf is only 0.77 of the model. A bad motor would pass.
- **Fix check:** Right, plus two items: compute the derate and judge it with the E4-5 lines, and drop the need for a 100 % throttle row, because TEST-PLAN l.236 forbids more than 94 %.
- **Severity:** MAJOR.

### E4-5  The TP-1 pass line is stale
- **Verdict:** CONFIRMED WITH CORRECTION (0.850 is wrong).
- **How I tested it:** `V2/derate_sweep.txt`:

| Derate | Predicted mass 1.979 kg | Mass +3 % |
|---|---|---|
| 0.889 | all pass | cruise 202.9 s, passes (201.6 needed) |
| 0.880 | all pass | cruise 199.7 s, fails |
| **0.855** | **all pass** (window mass 1.988 kg, cruise 205.5 s) | fails |
| 0.850 | **3 claims fail** (window mass 1.977 kg) | fails |
| 0.840 | cruise fails too (199.8 s) | fails |

- **Fix check:** Pass at 0.889 or more. From 0.855 to 0.889, pass only if the weighed mass is at or below the predicted mass; the team reviews it. Below 0.855, fail. 0.889 is still the line that survives +3 % mass, so keep it. The stall claim fails at +3 % mass whatever the derate is.
- **Severity:** MAJOR.

### E4-6  Coupon tests have no time in the schedule, and some have no equipment
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** `A/schedule_a.py` has 12 h for TP-1 / TP-2 and no coupon hours. TEST-PLAN lists the rest with their own durations.
- **Correction:** Do not delete TP-12 (E2-12). TP-4 needs 4.5-5.4 kN, not a small rig (E2-18).
- **Fix check:** The rest is right. TP-6 is already withdrawn. `structures_run.md` still relies on TP-10b for one spar mode, so read E2-23 before dropping any TP-10b step.
- **Severity:** MAJOR.

### E4-7  The order plan still assumes a December order
- **Verdict:** CONFIRMED. `A/SCHEDULE-A.md:39-41` still says 1-11 and 7-22 December. A 7-day lead before 15 January gives Friday 8 January. I did not re-read stock.
- **Fix check:** Right. Add two things to the first order: signal wire if the team has none, and the pad foam chosen under E2-1.
- **Severity:** MAJOR.

### E4-8  No concept A flight card, checklist or battery sheet
- **Verdict:** CONFIRMED. `redesign/team/H3/BATTERY-PROCEDURE.md:44-45` says LiHV, 4.35 V per cell, and `A/REQUIREMENTS-A.md:62` points to it. `FLIGHT-CARD.md` is the K09-L card (0.81 spin cap, 17.4 V, 5 m/s wind). I did not check the legal rows.
- **Fix check:** Right. Put the stop line in the battery sheet first. It is one edit, and overcharging this pack is a fire risk.
- **Severity:** MAJOR. The 4.35 V line alone is a safety fault for the first charge.

### E4-9  Failsafes were never simulated on this aircraft
- **Verdict:** CONFIRMED WITH CORRECTION (now partly out of date).
- **How I tested it:** The old runs are dated 2026-11-15. Bank 39.5 deg and stall 15.7 m/s at 40 m radius reproduce. Since then lane S1 ran low battery and radio loss in cruise and hover at 1.9788 kg, plus one low-battery run with the fence on. All landed (`A/mechanism/out/T293_report.md`).
- **Still not simulated:** an actual fence breach, all failsafes on together, and the 72 A limiter. I did not check the critical-battery action.
- **Fix check:** Cut the requested round to those cases. S1-1 matters here: two entries peaked at 118.9 and 126.5 m, above the 110 m fence, so a fence breach is likely in real use.
- **Severity:** MAJOR until a fence breach has been run.

### E4-10  First power-up can drive the servos into the elevon stops
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** `A.param:46-51` gives about 44 deg of arm and 39-41 deg of elevon against a 21 deg stop. 20 deg of elevon needs 21.6 deg of arm (CALC).
- **Correction:** At 98 deg per 1000 us (the top of the quoted tolerance), 1260 / 1740 gives 21.8 deg of elevon and hits the stop. Use **1280 / 1720** (16.7-20.0 deg). I did not find the "90 +/- 8 deg" figure on the seller page myself.
- **Fix check:** The rod-off first power-up is right and matters more than the numbers. This also removes most of E2-2's load.
- **Severity:** MAJOR.

### E4-11  The battery connector has the pins on the pack side
- **Verdict:** CONFIRMED. `electrical.py:601, 979, 1119` and `a_build_steps.py:804-811` put the XT90 male on the pack. RMRC names the gender by the bullet, so "male" means bare pins. A connector reference says the female goes on the battery to prevent short circuits (https://components101.com/connectors/xt90-battery-connector), which gives E4 the source it lacked.
- **Fix check:** Right. The count stays 3 + 3. Also swap `ORDER-1.csv` text and the CAD names.
- **Severity:** MAJOR.

### E4-12  Firmware is not pinned, and in 4.7.3 the second notch can load wrong
- **Verdict:** CONFIRMED WITH CORRECTION (lower severity).
- **How I tested it:** `Parameters.cpp` and `HarmonicNotchFilter.cpp` at 4.7.3 show the two sets of defaults, and a value equal to the current default is not saved. PR 34251 and the 4.7.4-beta1 notes agree.
- **Correction:** With `REF 0` the notch stays at 120 Hz whatever the mode says. The only effect is one extra notch at 240 Hz, about 3 deg of phase at 35 Hz (EST). `A.param:249` already says to load the file twice and reboot.
- **Fix check:** Right. `INS_HNTC2_REF,0` is already the default and does no harm. The read-back step is the useful part.
- **Severity:** MINOR.

### E4-13  Tests for hover yaw and cold damper torque are missing
- **Verdict:** CONFIRMED WITH CORRECTION. No yaw, damper or fluid test in TEST-PLAN (text search). Merge the damper sheet with E2-3's test as TP-22, with both lines: the damping band of E2-3 and a cold torque of 0.0536 N m or less.
- **Fix check:** Right. Note E2-21: the cold servo claim counts its factor twice, so a small miss on cold torque is not dangerous. Do not change to thinner fluid without checking E2-3's lower line.
- **Severity:** MAJOR.

### E4 minor findings and notes

| Finding | Verdict | How I tested it, and any correction | Severity |
|---|---|---|---|
| E4-14 TP-11 stall line | CONFIRMED | 17.95 x sqrt(0.75 / 0.70) = 18.58 m/s. Needed CLmax 0.746 and 0.768 at +3 % | MINOR |
| E4-15 ESC type | CONFIRMED | `SRV_Channels.cpp:209-214`: 2 is BLHeli_S. RMRC lists BLHeli_S J-H-40. `RCOutput.cpp` times type 2 differently | MINOR. One digit, $0; fix it with E4-1 |
| E4-16 spin-cap step after a bad reading | CONFIRMED | `spin_cap.lua` returns before `last_ms` is updated; l.63 is the line to change. 2.5 s x 0.02 = 0.05, more than the 0.049 step. The fix works | MINOR |
| E4-17 TEST-PLAN contradicts itself | CONFIRMED | l.254-257 and `SCHEDULE-A.md:44, 47` | MINOR |
| E4-18 capacitor, motor table | CONFIRMED | Capacitor is in the ESC kit, and the FC kit has one too. I derived the motor table again from quad X with the belly as hover front: same result, same test order | MINOR |
| E4-19 stale requirement rows | CONFIRMED | Checked A-U1, A-P8a, A-P11, A-P17, A-P25 and the eight "no evidence" rows. None of the eight has a claim or test | MINOR |
| E4-20 small items | CONFIRMED | hwdef tags outputs 1, 3, 5, 7; README says 5-8; the ArduPilot page says 1-8. 36.36 against 36.6. Charger discharge power not checked | NOTE |

## 4. What the lanes missed

1. **The flight controller in the CAD is not the real board.** Holybro's drawing shows two 45 x 30 x 1.6 mm boards 7 mm apart, 2.2 mm holes and **14.6 +/- 0.1 mm** overall. The CAD draws one board and keeps 13.5 mm clear (`electrical.py:777`). GPS, I2C and CAN are JST-GH sockets, not pads. This breaks the "CAD looks like the real aircraft" rule, and the cover clearance is 1.1 mm less than assumed. Fix with E4-1, then run the 3-D gates.
2. **TP-18 would break the elevon stop it is meant to prove** (E2-2 with E2-5). Fixture first.
3. **Two lanes use the test number TP-21 for different tests.** Yaw = TP-21, damper = TP-22.
4. **E2-12 and E4-6 contradict each other on TP-12.** Keep it, re-specified.
5. **E4-1, E4-3, E4-10 and E4-15 are all in one file, `A.param`.** Fix them in one edit and read every value back on the bench before props go on.

## 5. Not checked

- E2-20, E2-22, E2-24. The legal rows of E4-8. Stock and prices, except the FC.
- Which way the maker prints the arrow on the board you receive. Photos only: look at the part on arrival.
- XPS behaviour past 10 % strain. No measured curve was found. My numbers in E2-1 are bounds.
- The 0.166 N m step in E2-5 and the servo's deg-per-us figure in E4-10.
- Nothing was simulated or built.

## 6. Process and simpler options

- No `plans/agent-log.jsonl` exists, so agent, model and step records cannot be scored. Both lanes report the same gap.
- I launched no agents and changed no tracked file. Two CAD files that were modified when I started (`A/cad/out/_job.json`, `report.json`) are clean now; another lane did that.
- Simpler: correct endpoints plus a fixture for TP-18 remove most of the reason for a stronger stop tab. One damper sheet instead of two. One `A.param` edit instead of four.
- Can be removed: TP-6, the bidirectional DShot plan, and the claims about joints that no longer exist (E2-7, E2-16).
