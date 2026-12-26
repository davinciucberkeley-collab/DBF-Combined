# Reviews T-385, T-400, T-429, T-431, T-433, T-434, T-436 and T-437: how each finding was closed (2026-12-25)

`A/` = `redesign/qp/A/`, `T352/` = `A/mechanism/out/T352_tip/`. Line numbers were looked up in the files when this page was written. FN7 is the last whole flight round; FN7b is the same round with the supplement T-430. The reviews of the judging rules and of the entry script (T-404, T-408, T-410, T-417, T-420, T-422, T-423) are answered on their own pages. State "closed" is the claim of the session that made the change; T-433 checked it for T-385, T-404, T-429 and T-431. The rows of T-433 itself have been checked by nobody but me.

## Review T-385

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| B1 | The card orders a break-off that every normal flight triggers; no abort was ever flown | Abort limits taken off the pitch rate and set above normal flight, abort and return in QLOITER, aborts flown 1, 3 and 10 s after the hand-over. T-433 found the same fault again in the row "airspeed 12 to 17 m/s": that row is deleted (D-311) | `A/flight/FLIGHT-CARD-A.md`:81 | FN7b: 38 planned break-offs and 68 early ones. No motor at full, except 0.10 s in one after 10 s straight ahead. 2 named misses there, 4 at 2.02 kg or in the first second (table of misses) |
| B2 | Low battery on the downwind leg never flown with the final settings | Flown in the last round from every leg; the return holds 68 % (D-298) and climbs while it brakes (D-301) | `T352/run_fin5.sh`:22, `A/sitl/lua/landing.lua`:53 | FN7: 78 flights from every leg (`lb1`, `lb2`), none at full; one 0.55 s over 0.85 (line 0.5), a named miss at 2.02 kg |
| B3 | "Inside what the feet hold" is not true on ground that grips | A-P9 judges each axis: 0.5 m/s belly to back, 0.9 m/s along the span; the cause was the stock position hold, cured by gain 1.7 (D-299); touchdowns run again at friction 0.4 to 0.9 | `A/REQUIREMENTS-A.md`:42, `A/A.param`:128 | round FN7b: 0 of 686 automatic landings over 0.5 m/s (worst 0.30 belly to back, 0.32 in all); 3 of 70 landings by hand without GPS are over (0.68 at most, named misses). 76 touchdowns at four frictions, none misses a landing line (`T351_trim/touch_FN7b.txt`, `touch_FN7bs.txt`) |
| M1 | D-298 names the wrong cause | Cause corrected: the aircraft sinks at 55 %, the nose drops in every return | `docs/audits/2026-12-24-T370-mass-limit.md`:103, `redesign/params/CHANGE-LOG.md`:1030 | text |
| M2 | The rule for 1.99 to 2.02 kg needs the flight it forbids | One mass limit, 2.02 kg. Over 1.99 kg and before TP-11 the transition is flown in still air only | `A/flight/FLIGHT-CARD-A.md`:10, `A/TEST-PLAN-O4B.md`:385 | FN7b: at 2.02 kg in 2.0 m/s of wind 6 flights miss the median in the first turn by up to 1.2 %; that is the reason for the rule |
| M3 | "Up to 2.12 kg on a fresh pack": it failed there | 2.08 kg everywhere | `redesign/params/CHANGE-LOG.md`:1029 | `T380_m2.12_w4_r1.37`, 0.95 s |
| M4 | Two wrong facts in D-296 (lean of the motors, roll and pitch margins mixed) | 17 deg, inward along the belly-back axis; 2.13 and 2.119 are named as roll margins | `redesign/params/CHANGE-LOG.md`:1028 | text |
| M5 | T-370 says more passed than did | Real counts: 7 of 135 over the side speed line and one at 27.0 s; 5 of 39 heavy flights missed | `docs/audits/2026-12-24-T370-mass-limit.md`:101 | `final_FN4.md` |
| m1 | Phase margin quoted for one case only | Lowest over the spread is named, 51.2 deg | `redesign/params/CHANGE-LOG.md`:1028 | text |
| m2 | The gain margins are for the hover only | Said on the test plan and in D-296 | `A/TEST-PLAN-O4B.md`:284 | text |
| m3 | Touchdown script kept the first balance point and skipped slow touchdowns | Every touchdown runs with its own balance point, at four frictions; also the slow ones that sink fast or lean | `A/mechanism/out/T351_trim/touch_t386.py`:5 | 76 touchdowns of FN7b, 0 over a line: the 41 with 0.25 m/s of side speed or more and the 35 slower ones that sink faster than 0.4 m/s or lean over 4 deg. The other 691 sink and lean less and were not run; that is written on the T-352 page now |
| m4 | The summary left out the hover table | Hover flights count in the sum | `A/mechanism/out/T353_table/final_t353.py`:5 | tests of `test_final_t353.py` |
| m5 | "Four wind directions" | Report names still air, ahead, and 20 deg to either side | `docs/audits/2026-12-24-decision-fixes.md`:380 | text |
| m6 | Script also works in QLOITER | Header and D-294 corrected | `A/sitl/lua/landing.lua`:1 | text |
| m7 | 300 m kept clear leaves hardly a margin | 350 m circle; fence, start point and circle compared in one table | `A/REQUIREMENTS-A.md`:71, `docs/audits/2026-12-24-T393-airspeed-fence-bank.md`:274 | 334 m of 350 (`FN7_snx_rtl`: fence crossed, then the airspeed sensor dies; it lands 332 m from home) |
| m8 | Old text in A.param, three gain scripts stop on today's file | Entry range corrected; the scripts name the date of the settings they belong to | `A/A.param`:185 | text |

## Review T-400

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| B1 | 98 landing flights would have flown 2.0 instead of 4 m/s | Landings after a hover fly at the hover limit, landings after a transition at 2.0 m/s; both grow with height. The hover limit itself came down to 2.5 m/s | `T352/env6.sh`:2 | 756 landings, `final_FN7b.md` |
| B2 | Fence 200 m in the files, 235 m in the decision | 215 m in the settings, the claims, the judging script and the card, start 50 m downwind of home | `A/A.param`:411, `A/proofs/claims_a1_flight.py`:503, `A/flight/FLIGHT-CARD-A.md`:27 | 215 m: 2 of 621 flights over it, 225 and 226 m, named misses |
| B3 | The round would have flown the old script | `run_fn7.sh` refuses to start on other files and writes their md5 before and after | `T352/run_fn7.sh`:6 | `sitl_FN7.log`, first and last line |
| M1 | Airspeed guard: 2 s is good, but dives stay uncaught | 2 s kept; a floor of 30 m added; your rule (sink over 4 m/s for 1.5 s) tried and not taken, it stops a good flight | `A/sitl/lua/landing.lua`:39 | 0 false trips in 516 flights |
| M2 | The lean caps do nothing in QRTL | QRTL becomes QLAND over home under 12 m | `A/sitl/lua/landing.lua`:1 | `T400_qr_*`, `FN7` landings |
| M3 | A breach in a hover was flown at 2.0 m/s only | It missed at 3 and 4 m/s. Way home 2 m/s at 20 m, hover limit 2.5 m/s (T-405) | `A/sitl/lua/landing.lua`:70, `A/sitl/lua/landing.lua`:34 | 30 of 30 pass in 2.5 m/s, lean 37.8 deg at most of 40 (`way`) |
| M4 | Radio loss alone in cruise: one flight | Group `rcl` added | `T352/run_fn6x.sh`:7 | 7 of 7 pass, farthest 188 m |
| M5 | 2 % of room after a breach, from 4 flights | Low and high drag, wind from 0, 20 and 340 deg, several gust patterns; start point moved | `T352/run_fn6x.sh`:7 | 334 m of 350 (`FN7_snx_rtl`: fence crossed, then the airspeed sensor dies; it lands 332 m from home) |
| M6 | Corners of the range never flown together | Group `mix` | `T352/run_fn6x.sh`:7 | 12 of 12 pass |
| M7 | Failsafes started at 65 to 73 m, not at 45 m | `desc=45` in every failsafe flight | `T352/env6.sh`:10 | planned list |
| M8 | The guard out of RTL never flown, nobody checks that it fired | Group `snx` with the fault after the return has started; a wrong tube without an answer and an answer without a fault both count as misses | `A/mechanism/out/T353_table/results_t353.py`:119, `T352/run_fn6x.sh`:8 | 6 flights: the guard answers in all; 0.55 s over 0.85 in one and 0.05 s at full in one, named misses |
| M9 | 1.21 belongs to 30 deg of bank | Kept as a line this team set, with the reason in A-P6; the number of flights under 1.24 is printed | `A/REQUIREMENTS-A.md`:38 | 88 of 424 flights under 1.24, 9 under 1.21 |
| M10 | The gust in the line is not the largest of 2 minutes; warm air missing | Counted over the flown tracks with random gusts and with rising air; flights with a transition go early in the morning | `T352/gust400.py`:3, `A/flight/FLIGHT-CARD-A.md`:21 | 0.8 % of flights reach CLmax 0.70; 42 % with warm air of 0.46 m/s |
| M11 | Stable morning air can have more wind aloft | Lean in the hold is checked before the transition, 10 deg; group `stab` | `A/flight/FLIGHT-CARD-A.md`:22, `T352/run_fn6x.sh`:26 | 3 of 3 pass |
| M12 | The first 3 s after the CRUISE switch are not judged | Two lines cover it: angle of attack over the whole forward flight (12.3 deg) and speed over the stall speed in the 3 s after the switch (1.00). The lift line cannot see a stall and is information (rules page, section 6) | `A/mechanism/out/T353_table/results_t353.py`:22, `A/mechanism/out/T353_table/results_t353.py`:24 | FN7b: angle 12.14 deg at most; speed 1.085 or more except in 3 break-offs in the same moment (0.92 to 1.00) |
| M13 | The stall claim ignored the sensor error | Compared with the true speed, 18.0 m/s; margin 0.2 %, thin | `A/proofs/claims_a1_flight.py`:111 | `CHAIN.md` |
| M14 | Leg and flight mornings changed without Dillon | Both are questions 1 and 6 to Dillon | `docs/audits/2026-12-24-decision-fixes.md`:40 | open with Dillon |
| M15 | The stall test sets off the guard | `SCR_USER1` 1 switches it off for one flight and goes back to 0 by itself; TP-11 rewritten | `A/sitl/lua/landing.lua`:3, `A/TEST-PLAN-O4B.md`:57 | `T400_test`: 0 read back in the log at 30.8 s |
| M16 | Take-off and climb in wind never flown | Group `tko` | `T352/run_fn6x.sh`:8 | 3 of 3 pass, lean 19.3 deg |
| m1 to m9 | Script and card details | CIRCLE added, comments corrected, card lines on QHOVER, stick to the middle and the landing place, list of places completed | `A/sitl/lua/landing.lua`:83, `A/flight/FLIGHT-CARD-A.md`:12 | text |
| m10 | A dry run writes into the real log | `DRY=1` writes nothing | `T352/run_fn6.sh`:2 | text |
| m11 | "6 s are spare" is 5 s | Corrected | `A/proofs/claims_a1_flight.py`:481 | text |
| m12 | Old values in the requirements | Installed before the claims ran | `A/REQUIREMENTS-A.md`:23 | text |

## Review T-429

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| M1 | A flight after a lost GPS landed, took off by itself and flew 1,114 m; the row did not say so | Named in the report; line "flies again after the landing" (R33) added to the judge | `docs/audits/2026-12-24-judging-rule-changes.md`:230, `docs/audits/2026-12-24-decision-fixes.md`:431 | 7 of 8 flights counted as lost |
| M2 | Two fence misses called "information" | Sentence deleted; they stay fence misses of 225 and 226 m | `docs/audits/2026-12-24-decision-fixes.md`:430 | final table |
| M3 | Wrong cause for one motor at full with a sensor 30 % low | Row and page corrected: it runs right after the hand-over, before the guard acts | `docs/audits/2026-12-25-T426-early-break-off.md`:57 | text |
| M4 | The height line stops at the first hover mode | Judged over the full 6 s (R32), stricter: 57 misses instead of 51 | `docs/audits/2026-12-24-judging-rule-changes.md`:17, `A/mechanism/out/T353_table/results_t353.py`:25 | `rulediff_t432_FN7.json` |
| M5 | The hand landing on the card was not chosen by the written rule | Said so on the page; a third set with a rule written before the flights chose the wait at 1 m; A-P9 stated as not met | `docs/audits/2026-12-25-T427-landing-without-gps.md`:68 | 0 of 40 fall, 3 over the line |
| S1 | The speed line starts 1 s late | Name corrected, 0.894 with the reason in the report | `docs/audits/2026-12-24-decision-fixes.md`:334 | text |
| S2, S3, N1 | Two wrong numbers and old line references | Corrected | `docs/audits/2026-12-24-judging-rule-changes.md`:218 | text |
| S4 | Share of falls too low | 232 landings, 95 % interval from the number of different cases | `docs/audits/2026-12-25-T427-landing-without-gps.md`:119 | 0 to 6.4 % |
| S5 | All four motors step from 0.77 to 0.10 and back at the hand-over | Named in R29; step test on the thrust stand | `A/TEST-PLAN-O4B.md`:122 | open until TP-1 |
| S6 | Card still says 290 m and 240 m | 350 m and 215 m on the card and in A-P24 | `A/flight/FLIGHT-CARD-A.md`:79, `A/REQUIREMENTS-A.md`:71 | text |
| S7, N6 to N9 | Missing flight, old first line, roll check of 30 deg on the card | Corrected; the roll check stops at 25 deg | `A/flight/FLIGHT-CARD-A.md`:76 | text |

## Review T-431

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| F1 | A script killed inside the 5 s would leave 75 deg behind for good | 32 is written out; a value left behind is put back at the start, with a message | `A/sitl/lua/entry.lua`:43 | 63 test cases, one of them failed before |
| F2 | No rule for the 36 control flights | Rule 1 of the T-430 page, written before the first flight | `docs/audits/2026-12-25-T430-supplement.md`:31 | T-430: 39 flights compared, 0 with a change that is not allowed |
| F3 | A pass by one log step was called "the same verdict" | Named: 0.55 and 0.50 s; the case stays a miss | `docs/audits/2026-12-25-T428-gps-lost.md`:121 | text |
| F4 | The wait at 1 m with a low battery uses about 760 of 790 mAh | Card: low-battery warning on, do not wait | `A/flight/FLIGHT-CARD-A.md`:121 | the ten `glb` flights of T-430 land without the wait |
| F5 | "Proven for the side speed" was not | Corrected on the page and in the report | `docs/audits/2026-12-25-T427-landing-without-gps.md`:91 | text |
| F6, F7 | Wrong reason for the `crt` flights; pitch use 0.587 and 18 deg of roll left out | Corrected | `docs/audits/2026-12-25-T426-early-break-off.md`:155 | text |
| F8 | 37 of 57 misses leave the table; the reader must see why | One row per flight in the report, 7 marked "only the lower wind limit" | `docs/audits/2026-12-24-decision-fixes.md`:117 | `f7_table.md` |

## Review T-433

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| F1 | The card orders a break-off at 12 to 17 m/s; 80 of 507 good flights would trigger it | Row deleted; the 22 m/s line stays (D-311) | `docs/audits/2026-12-24-T393-airspeed-fence-bank.md`:158, `redesign/params/CHANGE-LOG.md`:1043 | measured again from the logs: 80 at 2.7 % high, 369 at 6 % high |
| F2 | Test plan still has the pilot change to CRUISE by hand | TP-19 follows the card; the pass line counts from the switch to position 3 | `A/TEST-PLAN-O4B.md`:279, `A/TEST-PLAN-O4B.md`:282 | text |
| F3 | Test plan releases 2.02 kg from CLmax 0.75, the card from 0.77 | 0.75 up to 1.99 kg, 0.77 up to 2.02 kg; no higher wind from this test | `A/TEST-PLAN-O4B.md`:253 | text |
| F4, F6 | Pre-flight list asks for a value the aircraft does not have while disarmed; third script missing | `Q_WP_SPD` 5, `FLTMODE2` 5 as the scripts leave them; "entry.lua loaded" added | `A/flight/PREFLIGHT-A.md`:26, `A/flight/PREFLIGHT-A.md`:24 | `landing.lua` line 124, `entry.lua` line 84 |
| F5 | "Comes back from 334 m": it lands out there | Said in the report and on the card. Found on the way: that flight had not lost its radio, as I had written | `A/flight/FLIGHT-CARD-A.md`:79, `docs/audits/2026-12-24-decision-fixes.md`:331 | landing points of all 786 flights read again: 32 land 238 to 332 m from home after a second fault at the fence |
| F7, F11, F12 | Three wrong counts (0.19 m/s, 697, 519) | 0.25 m/s, 686, 516 | `A/REQUIREMENTS-A.md`:42, `docs/audits/2026-12-24-decision-fixes.md`:335 | `final_FN7b.md` |
| F8, F13 | 6.5 s should be 6.9 s; nose line in the first 0.1 s; "wait at 1 m" without its exception | Corrected on the card and in the test plan | `A/flight/FLIGHT-CARD-A.md`:81, `A/TEST-PLAN-O4B.md`:283, `A/flight/FLIGHT-CARD-A.md`:102 | 507 flights read again: 6.5 to 6.9 s |
| F9 | FN7b missing in the list of judging rules | Section 12 with the 26 flights by name | `docs/audits/2026-12-24-judging-rule-changes.md`:245 | 26 of 26 found by my own count as well |
| F10 | Note of CL-A-FENCE too wide | Wording of D-303 | `A/proofs/claims_a1_flight.py`:504 | text |
| F14 | The report does not say how firm $1,999.54 is | Said in the first lines | `docs/audits/2026-12-24-decision-fixes.md`:12 | `bom_a.py`, G7 |

## Review T-434

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| G1 | The landing is on no lever; the landing by hand in QLOITER was never flown | Position 2 of the mode switch lands (`entry.lua`); landing by hand in QLOITER forbidden on the card | `A/flight/FLIGHT-CARD-A.md`:31, `A/flight/FLIGHT-CARD-A.md`:85, `A/sitl/lua/entry.lua`:106 | T-435, `T435-landing-lever-stall-test.md` |
| G2 | No safety rules for turning propellers; TP-21 has the load cell 6 cm from the blades | Block before TP-1; the yaw cord goes to the fin tubes, the cell stands 2 m away | `A/TEST-PLAN-O4B.md`:94, `A/TEST-PLAN-O4B.md`:206 | text |
| G3, G4 | Position 5 out of cruise is no hover; nobody has written down which lever gives which position | Lever table; "position 5 is no break-off" | `A/flight/FLIGHT-CARD-A.md`:36, `A/flight/FLIGHT-CARD-A.md`:59 | one source for the lever names, marked on the card |
| G5 | Lift-off mode missing; RTL passed on the ground | Lift-off in position 6, "do not pass SB up" | `A/flight/PREFLIGHT-A.md`:54, `A/flight/FLIGHT-CARD-A.md`:57 | 3 flights with RTL for up to 3 s on the ground: it stays down, `T435_gndrtl*` |
| G6, G7, G8 | "20 s level" does not fit the field; laps before TP-11 not forbidden on the card; heights do not join up | First level flight = one lap, read from the log; one lap before TP-11; return from 45 m | `A/flight/FLIGHT-CARD-A.md`:65, `A/flight/FLIGHT-CARD-A.md`:60, `A/flight/FLIGHT-CARD-A.md`:61 | 334 flights: 54 to 70 m after the change |
| G9 | Order of the test steps | 4e and 4g stand after 6, new row 6b | `A/TEST-PLAN-O4B.md`:71 | text |
| G10 | Stall test without a flown procedure | Seven steps, flown in the simulation with three strengths of wing | `A/TEST-PLAN-O4B.md`:247, `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`:64 | T-435 |
| G11, G16, G19 | TP-9 tests a tape the aircraft does not have; TP-8 has two pass lines; scale 0.01 g | TP-9 withdrawn, TP-3 step 4 has the line; TP-8: 2.56; 0.1 g | `A/TEST-PLAN-O4B.md`:183, `A/TEST-PLAN-O4B.md`:181, `A/TEST-PLAN-O4B.md`:357 | `2026-11-21-DAF-ruling.md` |
| G12, G13 | 21.6 to 22 m/s has no rule; three stop messages and three values missing in the read-back list | Rule on the card, messages and values on the pre-flight list | `A/flight/FLIGHT-CARD-A.md`:66, `A/flight/PREFLIGHT-A.md`:25, `A/flight/PREFLIGHT-A.md`:26 | text |
| G14, G15, G17, G18 | Stored value, lean at 2.0 m/s, INS_POS1 before there is an aircraft, old wind release on the T-390 page | Corrected | `A/TEST-PLAN-O4B.md`:63, `A/TEST-PLAN-O4B.md`:297, `A/TEST-PLAN-O4B.md`:142, `docs/audits/2026-12-24-T390-cruise-rule.md`:242 | text |

## Review T-436

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| F1 | Stall test: propellers would be fitted on a live aircraft | Settings with the propellers off, no restart, unplug, then parts C and D; that start is the test start | `A/TEST-PLAN-O4B.md`:243, `A/flight/PREFLIGHT-A.md`:25 | text |
| F2 | "Any script stopped: land with SB up" starts forward flight when `landing.lua` has stopped | One row per script; `landing.lua`: never SB up; both stopped: by hand in QHOVER | `A/flight/FLIGHT-CARD-A.md`:117, `A/flight/FLIGHT-CARD-A.md`:119 | text |
| F3 | SB up in a landing that began by itself is a second change to forward flight | QLAND counts as a hover in `landing.lua`; card: leave both levers alone | `A/sitl/lua/landing.lua`:121, `A/flight/FLIGHT-CARD-A.md`:111 | 25 flights `T436_home_*`, `_old_*`, `_same_*`; test failed before |
| F4 | The break-off known by heart does nothing in the stall test | Own break-off for steps 4 to 6; SB stays in the middle until step 4; unplug after a test without a stall | `A/TEST-PLAN-O4B.md`:245, `A/TEST-PLAN-O4B.md`:248 | text |
| F5, F9 | Step 4b fails a good aircraft; step 7 cannot be commanded | Pass lines as the scripts behave; step 7: five times by the levers, once with the low-battery warning set early | `A/TEST-PLAN-O4B.md`:62, `A/TEST-PLAN-O4B.md`:74 | text |
| F6, F8 | Stall test not flown as written; reading stated for another window; two flights not named | Flown again as written, 19 flights, read from idle on, low drag included | `A/TEST-PLAN-O4B.md`:250, `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`:78 | `stall435.py`, `T436_st_*` |
| F7 | Three sentences hold only with SB in the middle | One rule: SB stands in the middle | `A/flight/FLIGHT-CARD-A.md`:39, `A/flight/FLIGHT-CARD-A.md`:123 | text |
| F10, F16 | Propeller rules contradict TP-21 and the stand; radio set-up and goggles not written down | Cord line, carbon tube at the nose, pull cord on the plug; table of channels and pulses; goggles in part D | `A/TEST-PLAN-O4B.md`:105, `A/TEST-PLAN-O4B.md`:206, `A/TEST-PLAN-O4B.md`:77, `A/flight/PREFLIGHT-A.md`:53 | which 2-position lever arms and which kills: open until the radio is here |
| F11, F12, F14, F15 | Side speed, use of position 2 in FN7b, 0.75 for 0.726, "every line holds again" | Corrected on the page and in D-312 | `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`:40, `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`:45, `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`:97 | text |
| F13 | What the weaker simulated wing means stands on one page only | Sentence at A-P6, in the claim and in the assumption | `A/REQUIREMENTS-A.md`:38, `A/proofs/claims_a1_flight.py`:542 | text |

## Review T-437

| Id | Finding | What changed | Where | Evidence |
|---|---|---|---|---|
| S1 | Break-off into the hover allowed out of a stall | Only in step 4 with the nose up; after that SC down | `A/TEST-PLAN-O4B.md`:245 | `T435a_st_w54_hi` |
| S2, S3, S4 | Place of the raised `BATT_LOW_MAH`; bench step 2 fails a good aircraft; cords | End of part B, exception on the pre-flight list; card without `entry.lua` for 2, 2b, 2c; turning cord for TP-21 only, tube taped to the nose | `A/TEST-PLAN-O4B.md`:74, `A/flight/PREFLIGHT-A.md`:26, `A/TEST-PLAN-O4B.md`:55, `A/TEST-PLAN-O4B.md`:206 | text |
| S5, S6 | Charge for the way home from far out; fence after a stopped `landing.lua` | 1,250 mAh from 330 m; stay inside the fence, turn the wing tip by hand | `A/flight/FLIGHT-CARD-A.md`:48, `A/flight/FLIGHT-CARD-A.md`:117 | text |
| S7, S8 | Misses not named in full; "reboot" in the script headers | Named on the page and in D-312; comment lines of both scripts changed | `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`:59, `A/sitl/lua/entry.lua`:11, `A/sitl/lua/landing.lua`:43 | text |
