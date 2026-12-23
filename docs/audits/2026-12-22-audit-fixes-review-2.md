# Review of the audit fixes, batch 2 (T-309): T-303, T-304, T-305, T-306

Date 2026-12-22. Fresh reviewer (Opus). `A/` = `redesign/qp/A/`. PLAN = `A/TEST-PLAN-O4B.md`, TOOL = `A/bench/bench_analysis.py`, CARD / PRE / BATT = `A/flight/FLIGHT-CARD-A.md`, `PREFLIGHT-A.md`, `BATTERY-SHEET-A.md`. V1 to V4 = the double-check reports of today. CALC = my arithmetic.
Criteria (per `docs/reference/agent-standard/LOCAL.md`): the finding text in V1 to V4, `A/REQUIREMENTS-A.md`, `CLAUDE.md`. I changed nothing but this file.

**Result: 42 rows: 27 PASS, 14 PARTLY, 1 FAIL. Defects: 1 BLOCKER, 5 MAJOR, 17 MINOR, 7 NOTE.**

## 1. Checks run

| Check | Result |
|---|---|
| `python -I A/bom_a.py` | exit 0; goods 1,417.79, spend 1,644.93, reserve 346.97, total 1,991.90, margin 8.10 |
| `python -I tools/check_mfg_strategy.py` | exit 0; 57 lines, 13 scenarios |
| `python -I A/schedule_a.py` | exit 0; slack -11 d |
| `python -I tools/ledger_audit.py` | exit 0; 126 requirements, 309 tasks, 0 errors |
| `bench_analysis.py --selftest` | exit 0; all three cases ok |
| My 25 synthetic logs, BOM re-add, link-rule test, damper model | sections 2 and 3 |

## 2. Findings, one by one

| Finding | Result | Evidence |
|---|---|---|
| **T-303** | | |
| E4-4 tool on the current design | PARTLY | Mass 1.9788, 533 / 549 gf, 24.94 A come from `params-A.json` (TOOL:20-32). But the prop name used in the plan gives a false FAIL (M1) |
| E4-5 derate lines (tool) | PASS | Prop named `9x45MR`: factor 0.93 exit 0; 0.744 exit 1; 0.87 without mass exit 2; 0.87 at 1.95 kg PASS; 0.87 at 2.05 kg FAIL; 0.84 FAIL also with a light mass; no sag rows exit 2. Table at 10,209 rpm: 1,151.0 gf; `prop_a.py` 1,153.8 (0.24 % apart, interpolation only) |
| Density correction | PASS | Same motor at 35 C / 1000 hPa and at 15 C: 0.930 both times |
| E1-8, E1-2 record rows | PASS | Watts printed as INFO, no pass line (TOOL:146-154) |
| E2-8 arms (tool) | PASS | One arm at 20 Hz: FAIL on that arm and on the spread; 3.2 mm FAIL; 1.4 mm "check the clamp" |
| **T-304** | | |
| E4-5, E1-8 TP-1 | PARTLY | Lines right (PLAN:66-71). Step 7b compares with model values for another throttle (M2) |
| E2-8 arms (plan) | PASS | PLAN:81 |
| E2-1 TP-3 foam | PARTLY | Curve to 22 mm is there; load-path rows, damping and pad size are lost (M3) |
| E2-18, E3-14 TP-4 / TP-5 | PASS | 4.47 MPa x pi x 10 x 32 = 4.49 kN (CALC); frame is an open item with a date (PLAN:264) |
| E4-14 TP-11 | PASS | 0.746 and 0.768 reproduce with S 0.2262, rho 1.20 (CALC). Thin band 4 % kept |
| E2-12 TP-12 | PASS | 26 N m / 0.30 m = 87 N, inside the 98 N scale |
| E2-5 TP-15 to 18 | PARTLY | Numbers right, 0.166 marked "source open". Coupon clamp distance lost (m6) |
| E2-2 TP-18 fixture | PASS | PLAN:133 |
| E2-9 hinge tape | PARTLY | Test right (PLAN:135). "Hinge tape edges down" is not in the preflight list (m9) |
| E4-13 TP-21 yaw | PASS | PLAN:138, same lines as A-P7 |
| **E2-3 TP-22 damper** | **FAIL** | The pass lines are right. The method, taken from V2, cannot fail a bad damper (B1) |
| E2-11 55 C stop | PARTLY | In the plan (PLAN:71); the tool still judges 80 C and has no motor-base column (m1) |
| E3-17 measure on arrival | PASS | PLAN:213-233 covers the E3-17 list and the brief's items |
| E1-5, S1-4 CG rule | PASS | PLAN:251-254: 16 to 52 mm, up to 81 mm, as V1 says |
| E4-17 contradictions | PARTLY | Plan and schedule agree now. The `ORDER-1.csv` O1-22 part was not done (m14) |
| S1-3 wing twist | PASS | 1.96 x 0.348 / 109.36 = 0.357 deg (CALC); source `T084_data/cell_props.txt` read |
| E4-6 coupon hours | PASS | 8 days x 6 h = 48 h; 125 h in all; F01 2 Mar; slack -11 d. All reproduce |
| E4-7 order dates | PARTLY | 8 Jan is there. The split into an in-stock RMRC order is missing (m12) |
| E2-20 transport cradle | PARTLY | Named in the T-304 brief. Not in the plan, not in the report (m13) |
| **T-305** | | |
| E4-8 documents | PARTLY | Three documents and the stop line exist, the link resolves. Ammo-can vent (M4) and pack re-plug step (M5) missing. TP-2 has no kill-switch or radio-loss step (m11) |
| V1-C cant check | PASS | PRE:12-15 matches the conductor's table |
| E1-16 no script = no-fly | PASS | CARD limits row 2, PRE section B |
| S1-1, V4-M1 no transition until D8 | PASS | CARD header and OPEN line |
| V4-M2, E4-9 fence breach | PARTLY | The card says "not simulated"; an altitude breach was (m8) |
| S1-6 side drift | PASS | CARD, 0.5 m/s |
| E2-19, H1-12 parking | PASS | PRE parking section; 393.4 x 498.0 x 950 mm as V3 |
| E2-24 rib check | PASS | CARD after landing |
| Limits against sources | PASS | 2.163, 1.971, 30.75, 17.95, 231.6 s, 141.7 s against `CHAIN.md` / `params-A.json`; fence, battery and servo values against `A.param` |
| **T-306** | | |
| V03, W02, R15 prices | PASS | 134.17 / 68.33 / 48.73, as the seller reports. No other amount, quantity or shipping group changed; R09 removed |
| Totals | PASS | Re-added by hand script: goods 1,417.79; Order 1 831.09 + 85.19 + 21.42 = 937.70 |
| E3-16 links | PASS | V06, W05, R07, R10, R14, R16, T5 equal the report links; six search lines `unverified`; every changed link traced |
| Verified rule | PASS | Exit 1 for empty, dash, `/s?k=`, `search`, `?q=`, `/collections/`. Gap: see n1 |
| E3-15, E3-21 (R14), E3-23 (W08), E2-14, T1 note | PASS | `bom_a.py:3`, BOM R14, W08, T1 |
| E3-10 / E4-11 connector words | PASS | BOM W01, W10, ORDER-1 O1-11, BATT connector section |
| E3-18 strategy text | PARTLY | Money figures all reproduce. Stale words left (m15) |
| `ORDER-1.csv` against BOM | PARTLY | Price, qty, status, link and date agree on all 24 lines. Three "why" texts are stale (m14) |
| Seller reports, other fixes | PARTLY | V04 connector note not corrected (m16) |

## 3. Defects

### BLOCKER

**B1. TP-22 passes an almost empty damper (PLAN:140-149).** Do not use the test as written.
- Expected speeds are right: 10 g and 20 g at 50 mm on c 3.3e-3 give 1.49 and 2.97 rad/s (CALC).
- The lines do not follow from the method when c is low. The elevon and the weight are still speeding up at neutral. I integrated the motion from the 21 deg stop (elevon 1.974e-5 kg m2 from `T293_report.md`, lead 10.5 g at 20 mm, weight at 50 mm; hinge vertical, no thread friction, speed read at neutral):

| True c, N m s/rad | c read with 10 g and 20 g | Room line (2.0e-3 to 3.6e-3) | Warm line (1.2e-3 or more) |
|---|---|---|---|
| 0 (no fluid) | 3.8e-3 | fails, by 5 % only | **passes** |
| 0.4e-3 | 2.6e-3 | **passes** | **passes** |
| 0.8e-3 (V2: flutter below 0.89e-3) | 2.15e-3 | **passes** | **passes** |
| 1.2e-3 | 2.00e-3 | **passes** | passes, right |
| 2.0e-3 | 2.23e-3 | passes, right | passes, right |
| 3.3e-3 | 3.31e-3 | passes, right | passes, right |

- Nothing reads below 2.0e-3, so the warm line can never fail and the lower room line cannot either.
- The thread over a rod adds friction in proportion to the weight. Two weights do not cancel it. For a quarter turn c reads 17 % high at friction 0.1 and 37 % high at 0.2 (CALC). This is the unsafe direction.
- 60 fps is too slow: 20 g crosses +-10 deg in 4 to 8 frames. One frame of error is +-27 to 48 % on c. The band itself is only +-29 %. 240 fps gives +-7 to 12 %.
- **Exact fix.** Replace the method text with: "Wing level, hinge line horizontal. Hang the weight straight down from the elevon, 50 mm behind the hinge; no rod. Let go from the stop. Film at 240 fps and time the pass from 10 deg before neutral to 10 deg after it. Use three weights in equal steps: 5, 10, 15 g at room temperature; 3, 6, 9 g warm. c = (torque 2 - torque 1) / (speed 2 - speed 1). Then work out the step ratio = (speed 3 - speed 2) / (speed 2 - speed 1). **A step ratio below 0.85 at room temperature, or below 0.75 warm, is a fail: the damper is too weak.** Cold: 10 g and 20 g."
- Why it works (CALC, with an own-weight moment of -0.5 to +1.0 mN m and a hinge spring of 0 to 0.005 N m/rad, both assumed):

| True c | Room, 5 / 10 / 15 g: c read, step ratio | Warm, 3 / 6 / 9 g: c read, step ratio |
|---|---|---|
| 0 | 1.4 to 3.6e-3, 0.50 to 0.56: fail | 0.8 to 2.3e-3, 0.53 to 0.63: fail |
| 0.8e-3 | 1.1 to 1.4e-3, 0.57 to 0.64: fail | 0.6 to 1.05e-3, 0.57 to 0.78: fail |
| 1.2e-3 | 1.2 to 1.5e-3, 0.68 to 0.76: fail, right | 0.9 to 1.3e-3, 0.76 to 0.93: on the line |
| 1.6e-3 | 1.45 to 1.7e-3, 0.79 to 0.88: fail, right | 1.2 to 1.6e-3, 0.85 to 0.98: pass |
| 2.0e-3 | 1.8 to 2.05e-3, 0.89 to 0.95: on the line | 1.6 to 2.0e-3, 0.87 to 1.00: pass |
| 3.3e-3 | 3.1 to 3.3e-3, 0.98 to 1.00: pass | |

- Before the first real use, run it once on a dry damper. It must fail.

### MAJOR

**M1. The go / no-go tool fails a good motor if the prop is written as the plan writes it (TOOL:128).** It looks for `9X45MR`. The plan, BOM and the tool's own title say "9x4.5MR". My good log with "9x4.5MR" or "APC 9x4.5MR" gave FAIL, exit 1. Fix: `ok = "X2216" in key[0].upper() and "9X45MR" in key[1].upper().replace(".", "")`, and use "9x4.5MR" in the self-test.

**M2. TP-1 step 7b rejects a good motor (PLAN:46).** The step was changed from "full stick with the scheduled cap" to 94 % output. The model values beside it still belong to 93.1 % and 100 %. `prop_a.py`, one motor alone on the stand: 10,517 rpm at 14.92 V and 94 %, against the 10,895 quoted: -3.5 %, outside the 3 % line. On a fresh pack at 94 % it gives 11,669 rpm, against the 11,667 limit, also at PLAN:69. Fix: quote 10,520 rpm for the sagged pack; run the fresh pack at 93 % output (11,577 at 93.1 %, the scheduled cap); state "one motor alone, EST".

**M3. TP-3 lost what it needs to judge the foam (PLAN:83-92).**
- The load-path rows are gone from the pass line (E2-1 fix step 4, V2 "re-run load-path rows"). A stiff foam can pass landing and break the frame. Add: "every x2.23 load-path row >= 1.0 with the measured curve; peak foot force over 56 N is a fail until those rows are re-run".
- The damping ratio is no longer measured. The landing model needs it (`landing_a.py:84`, `zeta`). Add: "from the drops, fit the damping".
- The pad section is gone. Add: "12 x 15 mm, or the area chosen".
- `landing_a.py` cannot read a measured curve today (it takes only `Fp`, `s_y`, `s_max`, `zeta`). Name this as an open code task before TP-3.

**M4. The battery sheet stores LiPo packs in a metal ammo can without saying to remove the rubber seal (BATT:23, BATT:36).** The K09-L sheet says "rubber gasket removed (vents, does not pressurise)" (`BATTERY-PROCEDURE.md:16`, `:58`). A sealed can with a burning pack can burst. Fix: "ammo can (W04) **with its rubber gasket removed, so it vents**" in both places.

**M5. The preflight list has no step to plug the pack in again (PRE sections B to D).** B is done with the pack in and props off. C fits props with the pack unplugged. D goes straight to "arm". The flight controller has then restarted, so script, GPS, home and fence are unchecked, and a crew would plug in with the aircraft upright and props on. Fix, first lines of D: "Aircraft lying level, everyone clear of the props: plug the pack. Wait for level horizon, 'spin_cap.lua loaded', the cap text, GPS fix, home, fence, and more than 16.0 V. Then stand it on its feet."

### MINOR

| # | Where | Defect | Fix |
|---|---|---|---|
| m1 | PLAN:60, TOOL | "It judges the lines below" is not true. The tool does not check rpm <= 11,667, current within 10 %, or the 55 C base. It judges can temperature at 80 C, and the data sheet has no base column | Add column `base_c` and the three checks, or write "check these three by hand" |
| m2 | PLAN:60 | No `--mass`, and no word on the `condition` names (`sag`, `fresh`, `hold`, `arm`). The T-303 report asked for this | Add both to step 6 |
| m3 | PLAN:67 | 14.7 A and 13.5 A are motor current. The watt meter shows pack current, 6 % lower at 94 % | Add "motor A = meter A / throttle" |
| m4 | TOOL load, report | A log whose `run` cells are blank, or an empty log, gives "0 PASS, 0 FAIL" and exit 0 | Exit 2 when no row is read |
| m5 | PLAN:108 | TP-5 has no load number, so it cannot be judged | Compute the 10x8 arm load before the test and write it in; name an owner |
| m6 | PLAN:131 | TP-16 lost "clamps 50 mm each side of the rib; pull along the chord through the clevis pin" | Put it back |
| m7 | PLAN:111, 117, 253 | Small steps lost: TP-7 lines x (1 + u); TP-9 "test grass with the pad set into the grass"; "if the CG cannot reach 26 mm inside 2.163 kg, stop and re-open A-P4" | Put them back, one phrase each |
| m8 | CARD "Failsafes" | "Not simulated: fence breach". `T293_report.md` S1-1 ran three height breaches: RTL, the change to CRUISE refused; V4 M2 gives pitch use up to 0.84 against 0.60 | "Height breach during the transition was simulated: RTL, mode change refused, pitch use over the limit. Not simulated: radius breach, breach in hover" |
| m9 | PRE section C | Missing: hinge tape edges down (E2-9); the 8 FC pad bond lines and 2 loops each flight day (PLAN:163) | Add two boxes |
| m10 | CARD "Low battery" | True in cruise only. In hover it is QLAND at once. It lands where it triggered, not at home | "Cruise: circles down to 50 m where it is, then QLAND. Hover: QLAND at once" |
| m11 | PLAN TP-2 | The V2-confirmed E4-8 fix asks for kill switch <= 1 s and radio-loss steps in TP-2. `ORDER-1.csv` O1-13 says TP-2 does it. Neither the T-304 nor the T-305 report did it | Add one row to TP-2, props off |
| m12 | `SCHEDULE-A.md` O1 | Shows $926.51, now $937.70. The E4-7 fix "in-stock RMRC lines in their own order" is missing | Correct both |
| m13 | PLAN | E2-20 (cradle from core offcuts, elevon locks, $0, before the first field trip) was skipped without a word | Add one line, or say who owns it |
| m14 | `ORDER-1.csv` | O1-22 still says "K-type probes" (the item has none) and "before 15 Dec"; O1-24 "before 18 Dec"; O1-13 does not say Backorder to Jan 2027; O1-04 points to a deleted plan section | Correct the four "why" texts |
| m15 | `MANUFACTURING-STRATEGY.md:46, 92, 98, 104` | R16 "EST, unverified" (it is verified); "logger missing" (it is the FC); "Order 1b (Dec)"; "bought in Dec". The generator also says "(Dec)" | Correct the words |
| m16 | BOM V04 note | Says JST-SH on the "Kakute Wing Mini"; the H743-Wing uses JST-GH (seller-pages-1, item 4) | Correct the note |
| m17 | BATT | From the K09-L model, lost and still needed: cell spread at full charge and the quarantine rule (0.05 V), arrival check, a second person at every charge, warm pack not charged | Add four short lines |

### NOTE

- n1. `bom_a.py` rule lets `amazon.com/s?i=..&k=..` and a bare home page through. Use `"/s?"` instead of `"/s?k="`.
- n2. PRE does the motor test only after repairs. A-P20 says before every flight. Move the box to section B.
- n3. CARD wind row says "RCMC1 basis". A student cannot use that. Say which reading to take: the field anemometer, 4 m/s mean.
- n4. PLAN:207 (TP-20) still tells the 1.918 kg story (194.2 s). Keep only the pass and fail lines.
- n5. Schedule: TP-10b (0.5 d) comes after the build and may already sit inside the 12 h of checks. At most 3 h double; no other double count found. The 6 h a day is the builder's estimate and is labelled. Wing twist and arm tests are not counted either; the text names only TP-12 to 18, 21 and 22.
- n6. `params-A.json` still holds the old APC rows at 13,000 and 14,000 rpm (18.433 N against 18.507 in `prop_a.py`). Run the generator.
- n7. The damper lines 7.1e-4 and 4.0e-4 are still in `claims_a2_struct.py:38` and `claims_a0_base.py:150`. They contradict PLAN TP-22. The T-307a brief (item 10) has this; check it when that task reports.

## 4. Old plan against new plan, by section

| Old section | In the new plan |
|---|---|
| s0, s1 tables, s2.1, s2.2, s2.5, s2.6, s4, s5, T-082, T-083c | Replaced by current sheets or history. Nothing needed is lost except m5 to m7 |
| s2.0 spin cap | Kept; 7b broken by the edit (M2); 7d without the bench supply is right (E4-17) |
| s2.3 and re-spec TP-3 | Losses in M3. The 36 mm pad fallback is gone too: keep one line, with "re-check A-P9 tip-over if the pad grows" |
| s2.4 TP-4, root fitting coupons, TP-8, TP-13, TP-14 | Kept |
| s2.7, s2.8 TP-7, TP-9 | m7 |
| TP-10b, TP-19, W-1 | Kept in full |
| TP-2 | Rail line is stricter, 7.8 V (E2-21). Sensor check to 80 A is gone: compare the meter during the 72 A run |
| Flight settings | Kept, shorter; m7 |

## 5. Could not check

- Hinge spring, damper seal friction and the real rod friction in TP-22. The model has a pure viscous damper. Built parts decide.
- Prices and stock: I compared with the seller reports, not with the web.
- The drawn values in the measure-on-arrival table beyond the grep of `electrical.py` (pack, XT90, pad, pitot, clevis agree).
- 26 N m, 55 C, 0.166 N m: estimates in the audit; no better source found.
- Printed length of the flight documents. Legal rows. Gates and simulations (not allowed).
- Other agents were editing `REQUIREMENTS-A.md`, `A.param` and the claims while I read.

## 6. Process and simpler options

- `standards/` and `plans/agent-log.jsonl` do not exist here, so models and steps cannot be scored. The four briefs and reports were read. Two items fell between briefs: m11 (T-304 / T-305) and the O1-22 part of m14 (T-304 / T-306).
- Non-blocking: BOM notes grew again ("page price unchanged" on 20 lines); the date column already says it. TP-19 row "Pass" can lose the C3 history. PLAN step 7b and the TP-1 rpm row can be one line.
