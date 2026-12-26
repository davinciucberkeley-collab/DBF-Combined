**Answer: yes, FN7 can start, after these fixes: B1 to B5 below.** Four rows of the rule list are rejected as they stand: R1, R6, R7 and R14. All are looser than the rules at the start. The other rows are accepted. With the present rules the table would hide that the wing goes past its most lift in nearly every flight at the lower entry thrust (B2).

# T-408: review of the judging rules and of the FN7 scripts (2026-12-24)

Reviewer: fresh, wrote none of the files, not the reviewer of T-385, T-400 or T-404. Read only. No flight, solver, `run_all.py` or `gen_params_a.py` was started. State of the files: 17:59 (md5 in section 5). A = `redesign/qp/A`, T353 = `A/mechanism/out/T353_table`, T352 = `A/mechanism/out/T352_tip`. "Own calculation" = worked out for this review from the logs or from `a_aero.py`.

| Blocking | Major | Minor | Rows rejected |
|---|---|---|---|
| 5 | 6 | 7 | R1, R6, R7, R14 |

**Did the changes fool their author?** Partly. The list is honest about times and counts: all "flights finished" numbers I could check against the result files are right (18, 50, 50, 57, 82, 118, 126). R1 and R7 follow advice of the review T-404 (M4, M5), so they were not invented to save the three flights. But the reason given for R14 is wrong, the replacement for R1 starts just after the moment the old line pointed at, and R6 is called "no effect" although it is looser in FN7.

## 1. Findings

### Blocking

| No. | File:line | What is wrong | Evidence | Proposed fix |
|---|---|---|---|---|
| B1 (R14) | T353 `final_t353.py:35`, `results_t353.py:43, 96` | **The reason for R14 is wrong. The line 1.21 was made for a 30 deg turn, not for the 25 deg turns of the card.** The two flights ask for 30 deg, so it is the right line for them. And R14 lets a flight pass in which the wing goes past its most lift | Source text in `results_t353.py` LIM: "carried into the 30 deg turn, 1.3 x sqrt(cos 30)"; T-390 section 4; T-400 M9 ("belongs to 30 deg of bank", 25 deg would be 1.24). The flights do not stay at "up to 30 deg": 37.9 and 38.7 deg (plant log). `FN6_RQ4s2`: **12.76 deg, 0.20 s over 12.3**, 8.25 s after the switch, 1.5 g. No line sees it (M1) | Drop R14. Both flights stay misses of FN6. If the elevon test should not judge the stall, fly the same gust a second time at the card's 25 deg (`c3g_stick=0.556`) and let that one count |
| B2 (R1, R4) | T353 `results_t353.py:98`, line "angle of attack from the hand-over to the switch"; rules document, section 2 | **The window opens 0.1 to 0.25 s after the wing has come back from far past its most lift.** The text says the motors still hold the aircraft up before the message. They do not: their upward share there is 0.20 to 0.22 of the weight | Own calculation, 80 flights of FN6. **All 12 flights at entry 1.22 are at 21 to 23 deg for 1.25 to 1.55 s while already faster than the stall speed.** None of the 68 at 1.30 and 1.37 is. `FN6_lo_a340_s2`: 16.4 deg at 1.08 x stall speed and 1.10 g, 0.45 s before the message; 13.7 deg 0.2 s before; 11.38 deg in the first sample that is judged. So "1 deg of room" is a matter of timing. Proof: `FN5_mf_r1.22_a0`, `_a20`, `_a340` read 18.45 deg (miss) with the same rule: there the angle falls under 12.3 deg 0.26 s after the message. In `FN5_lo_a0_s2` it does so 0.08 s before it and the flight passes with 10.54. The aircraft keeps climbing (0.6 m/s or more), so no height is lost in the simulator. The simulated wing cannot drop on one side; the real one can (T-390, section 4) | Start the window where the airspeed first reaches 1.00 x stall speed after the FBWA command. Then all 12 flights at 1.22 in FN6 miss this line and the 68 others pass it. Decide before FN7 what follows: a higher lower edge for the entry thrust (needs a short trial), or these flights are reported by name as an open miss. Correct section 2 |
| B3 (R6) | T353 `results_t353.py:45 to 47, 108` | **In FN7 the fence line ends at the fault for every flight, not only for the circle down.** The new script is meant for one case: low battery above 50 m. `has_cure` asks only whether the script has the new line, and `prep/landing_final.lua:116` has it. Row R6 says "Effect: None". For FN7 it is looser than the start | Count from `DRY=1`: 174 flights with a fault. 16 of them fly the circle. The other 158 (99 low battery at lap height, 1 in the hover, 9 radio, 21 GPS, 28 sensor) lose the 215 m line after the fault without a reason. The change was made at 17:50:20, after the list was saved (17:46:56) and while this review ran; it is not in the list | Replace the line only from the moment mode 25 starts after the warning, in flights that enter mode 25. Everything else stays at 215 m for the whole flight. Add the row to the list as looser |
| B4 (R7) | T353 `final_t353.py:36, 37` | **Two holes. (a) The never-exceed speed (21.6 m/s) does not count, but a sensor that reads low is what makes the aircraft too fast. (b) The rule also covers flights in which the guard stays silent.** Then nobody knows of a fault, the aircraft flies its normal laps, and motors, fence, stall and speed are not judged. A silent guard is no miss either: the line "sensor answered" exists only for a dead sensor | Speed: `T395_aloff` 22.4, `T395_al20_m17` and `_al30_m15` 22.3 m/s (sensor low or dead, guard silent): over 21.6, not counted today. Silent guard in 4 T-400 trials with a low sensor (`slow20`, `slow30`, `slow30low`, `sn25_w`). `T400_sn25_w`: 232 m, motors at full 0.2 s, turn 1.123; `T400_slow30`: at full 0.55 s. The row says "no flight of the group had been flown". True for FN6, but four trials of the same group had already missed on lines that no longer count (T-404 M5). That belongs in the row | Add "airspeed" and "highest point" to `FAULT`. Use the short list only from the guard's message on or with a dead sensor. If the guard stays silent, every line counts. Name silent guards in the table |
| B5 | T353 `final_t353.py:8, 22, 52`; T352 `run_fn7.sh:3` | **If the hover limit becomes 2.5 m/s, the landings drop out of the count.** `run_fn7.sh` takes `HOV` as an argument, the judge has 3.0 typed in | Own count with `HOV=2.5`: 134 landings (22 with 3.0) go to "in less wind than the card allows" (information), and `enough()` can never be true. T-404 answers, M2, says 2.5 follows from one flight over 40 deg. Blocking only if `HOV` is not 3.0 | Read the limit from the round log or set both from one place; test with 2.5 |

### Major

| No. | File:line | What is wrong | Evidence | Proposed fix |
|---|---|---|---|---|
| M1 (R4) | T353 `results_t353.py:98, 99`, "angle of attack in the 3 s after the switch" | Nothing looks at the angle of attack later than 3 s after the switch, or in a flight without a switch to CRUISE | `FN6_RQ4s2` 12.76 deg at 8.25 s; `FN5_br20_s2` 12.54 deg at 76.7 s. All other FN6 flights: at most 11.55 | One line from the switch (or the hand-over) to the first hover mode |
| M2 | T353 `final_t353.py:22` | 22 landings that are inside the card are information, because their wind is lower than the limit. A fall at 1 m/s of wind would not count | `calm_s2` to `s4`, `calm_s11` to `s28`, `grip_calm_s2` (1 to 2 m/s, turbulence up to 1.0). Same at the start of FN6. `enough()` already asks for flights at the limit | Delete the line. Put "at the limit" only into `enough()` |
| M3 | T352 `run_t386.sh:13` with `env7.sh:16` | **The group "low battery at 70 m" is flown at 45 m.** `env7.sh` adds `desc=45`. The 12 flights are exact copies of 12 others | Compared argument by argument: `lb1_mid_c_a340` = `lb1_mid_d_a340_s1`, and 11 more pairs. So a warning above 50 m is flown only on the way out, middle drag, 16 flights. That is the one case the new script changes, and the 350 m circle rests on it | `desc=0` in `low70`. Then these 12 cover high and middle drag, wind behind. Add low drag |
| M4 | T352 `run_fn7.sh:4, 5, 11` | "Files unchanged" does not cover all files. Missing: the judging scripts, `params-A.json` (mass, drag, motor, air density), `a_apc_data.py`, the flight lists. After `RESUME=1` only the second part is compared | `a_aero.py:11` and `a_plant.py:12` read `params-A.json`; `prep/TODO-final.md` plans a new one. There is also no fingerprint of the rules at 16:54, so nobody can prove them (section 3) | Add these files to `S()`. With `RESUME=1` compare with the first "files" line of the log |
| M5 (R1) | Rules document, section 2, table and last sentence | "7.6 % margin" and "it is reported as thin" are not right. At 11.38 deg the wing gives 99.2 % of its most lift, so the room is 0.8 % in lift. The table says "pass", not "thin" | Own calculation with `a_aero.py`; `final_FN6.md`, row "from the hand-over": 7.5 %, pass | Say it in the document. Show the room in lift next to the angle |
| M6 | `docs/audits/2026-12-24-T407-cruise-switch.md`, section 1; `A/sitl/run_fwd.py:332` | **The setting explains only the second half of the hole.** The drop from 0.70 to 0.50 comes from the throttle stick: the simulated pilot centres it at the same moment as he moves the switch, and the autopilot is in CRUISE only 0.30 s later. Until then FBWA passes on the half stick | `T407_trim_mid` with 67: still 0.50 from 0.11 to 0.41 s, then 0.76 and 0.80. `FN6_mid`: 0.50 to 0.37 s, then 0.52 rising to 0.80 at 0.88 s. Mode log of both: CRUISE at 0.30 s | Correct the page. Card: first the switch, read CRUISE, then centre the stick. In `run_fwd.py` do the same or keep it as the harder case and say so |

### Minor

| No. | File:line | What | Proposed fix |
|---|---|---|---|
| m1 | Rules document, R15 | The time is wrong: 17:50. The code is from 17:46:12, the document from 17:46:56 | 17:46 |
| m2 | T407 page, section 1 | Uses of `TRIM_THROTTLE` that are not named, section 4 of this report | Add them |
| m3 | T407 page | "Level cruise at 18 m/s". `A.param:226` has 18.5, and the readings 63 / 67 / 70 were taken at 18.5 | 18.5 |
| m4 | T352 flight lists | No transition with a light aircraft. R11 says it can come out at 1.85 kg; that is flown in the hover only | Three flights at 1.85 kg: 1.30 calm, 1.37 in wind, high drag |
| m5 | T352 `run_fn7.sh:6 to 10` | The plan is written during the flights. If a whole list does not start, the table can still say "Complete" | Check for 607 planned flights, or write the plan from `DRY=1` first |
| m6 (R8) | T353 `results_t353.py:107, 108` | A forward flight with the wind from behind and a fault has no 350 m line. No FN7 flight is of this kind | One word in the list |
| m7 | T353 `test_t407.py` | No test for R7 with a silent guard, for a wind limit of 2.5, or for the angle outside the window | With the fixes of B2, B4, B5 |

## 2. The rows of the list

Every difference in behaviour between the two pairs of scripts belongs to one of the 15 rows, except the change of 17:50:20 (B3). New lists of names in the text (crossings, backup estimator, flights not flown right) change no verdict.

| Row | Direction stated | Right? | Verdict |
|---|---|---|---|
| R1 | looser | yes | **Reject as it stands.** The old line cannot show a stall, that is right. The line that replaces it opens too late (B2). Accept with the new window |
| R2 | stricter | yes | Accept |
| R3 | stricter | yes. Looser than its own first version (10 s), and the row says so | Accept. The 6 s still hold 4 s of the pilot's descent, so the line is on the strict side |
| R4 | stricter | yes | Accept the number 12.3 and both lines. Windows as in B2 and M1 |
| R5 | stricter | yes | Accept |
| R6 | none | **no, looser in FN7** | **Reject** until B3 is closed. Taking back the 350 m line for FN6 is right |
| R7 | looser | yes, but the four known misses are not named | **Reject as it stands**, B4 |
| R8 | stricter | yes | Accept, m6 |
| R9 | stricter | yes | Accept |
| R10 | stricter | yes | Accept |
| R11 | stricter | yes | Accept |
| R12 | stricter | yes. `T400_asrtl` is a miss now | Accept |
| R13 | stricter | yes | Accept |
| R14 | looser | yes, the reason is wrong | **Reject**, B1 |
| R15 | stricter | yes, wrong time | Accept, m1 and m5 |

So four changes are looser, not three.

**Is 12.3 deg fair?** The number is right and comes from the model, not from the flights: I get 12.33 deg and 0.7265 with straight elevons. Load and speed do not move it. The elevon does a little: 12.7 deg at 5 deg up, which is what is flown after the switch, 13.2 at 10 up, 12.1 at 5 down. It is the loosest line that can be defended: it has no reserve at all. The curve is flat there: 11.0 deg gives 98.3 %, 11.4 deg 99.2 %, 13.0 deg 99.7 %. The start of the window is the same moment as in the old line (1 s before the switch), so it was not moved to save the three flights. It still saves them (B2).

## 3. Are the start scripts the old rules?

Probably yes, not proven. They were written at 17:34, 40 minutes after the start, and no fingerprint from 16:54 exists. For them: the line numbers that T-404 quotes from the scripts of about 17:05 fit both files (one line of header added, one line less before the split of R1). And they give exactly the 7 misses in the first 47 flights that T-404 reports.

## 4. `TRIM_THROTTLE` in the source

The places the page names are right: `AP_TECS.cpp:760, 765, 1172`, `config.h:145`, `Parameters.cpp:422`, `tailsitter.cpp:308 to 314`, `Attitude.cpp:667`. The simulator's own settings file does not set the value, so 45 was flown. What the page does not name:

| Where | What changes from 45 to 67 | Matters? |
|---|---|---|
| `AP_TECS.cpp:922` | Base throttle when the airspeed sensor is not used | **Yes.** The guard sets `ARSPD_USE` 0 (`landing.lua:128`). Until the hover starts, and in any flight without a sensor, level flight gets 67 instead of 45. Better, but the sensor flights before today had the old value |
| `mode.cpp:291` | The controller starts anew at every mode change | Yes: also CRUISE to the circle and to RTL, not only the switch |
| `radio.cpp:151` | Extra throttle by the stick without a sensor: `THR_MAX` less this value | Small: 4 points left instead of 26 |
| `servos.cpp:667` | On the ground: "take-off expected" when the throttle is over it | Small. The hover part has its own call (`quadplane.cpp:3488, 4044`) |
| `servos.cpp:584`, `quadplane.cpp:2526, 3873`, `reverse_thrust.cpp:164`, `takeoff.cpp:280`, `mode_guided.cpp:90` | Other aircraft types, or options and modes not used | No |

Own reading of the finished trials with today's rules: `TRIM_THROTTLE` 67 passes in all ten flights (height lost at most 9.27 of 10 m, angle at most 11.21 deg, speed at least 1.06). The two later switches miss the height line in 2 and 4 flights. The page itself still says "Open".

## 5. What was checked

- Tests: `test_t407.py` 14, `test_t405.py` 20, `test_results_t353.py` 36, `test_final_t353.py` 23, all OK. `tools/ledger_audit.py`: 126 requirements, 393 tasks, 0 errors.
- `rulediff_t353.py "FN6_*" T408check`: 126 flights, 15 with a miss by the start rules, 12 by today's, 7 verdicts changed. The table is identical to `rulediff_FN6.md`. The two check files are deleted.
- `DRY=1 HOV=3.0 run_fn7.sh`: 607 flights, no name twice. The 533 of FN6 are the same apart from `TRIM_THROTTLE`; 74 are new. Groups: 562 count, 33 information, 12 hover only (limits of their own).
- Throttle settings fit the drag in every flight: 63 / 67, 67 / 71, 70 / 74. The 12 `first_*` flights have 70 and take 67 from `A.param`, as on the first real flight. No setting is overwritten by accident.
- `run_fwd.py`, `run_case.py`: old results are deleted before the flight. The three new keys do what the names say.
- md5 (first 8): `results_t353.py` dce056a2, `final_t353.py` 1a45e5b1, `hover_t353.py` 89af2daf, `start_results_t353.py` 5abc538c, `start_final_t353.py` 750ead26, `run_fn7.sh` 7e81c1b8, `env7.sh` a6d5fba0, `run_fn7c.sh` fd886b6b, `run_fwd.py` 7fbe29e3, `run_case.py` 246f7c6a. **The signature is for these versions.** `results_t353.py`, `test_t407.py` and `run_fwd.py` changed at 17:50:20, after the review had started.

## 6. Score and process

| Criterion | Score | Reason |
|---|---|---|
| CLAUDE.md: flight cases pass against their limits | FAIL | B2: in 12 of 12 FN6 flights at entry 1.22 the wing goes past its most lift in the transition, and no line says so |
| A-P6 (stall) | FAIL | B1, B2, M1 |
| A-P24 (fence, circle) | FAIL | B3 |
| CLAUDE.md: numbers with a source, estimates marked | FAIL | B1 (reason of R14), M5, M6 |

Process: this repo has no scorecard file and no agent log (`LOCAL.md`, "Not adopted"), so models and steps are not scored. One miss: files under review were edited during the review.

## 7. Not blocking: simpler

- One angle line, from stall speed in the transition to the first hover mode, replaces two angle lines and three lift rows, and closes B2 and M1 together.
- Without R14 the two extra rows and the test for `ROLL_LIMIT_DEG` go away.

## 8. Not checked

- `run_all.py`, the CAD gates and `bom_a.py` (not allowed now).
- The numbers "1,585 flights, 27 before and 7 after" in section 2 of the rules document.
- Whether a higher entry thrust than 1.22 removes the stall. Between 1.22 and 1.30 nothing was read.
- The low battery trials (`T407_v7_*`, `T407_v8_*`): 5 of the 20 read, the others were still flying. The three on the new script reach 233 to 245 m after the warning.
- `landing_final.lua` beyond the fence line. The older flight lists were read through their `DRY=1` output, not line by line.
