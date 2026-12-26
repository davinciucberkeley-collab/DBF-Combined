# Final review of the decision-fix batch (T-433)

Fresh reviewer, 2026-12-25. I took no part in the work. `A/` = `redesign/qp/A/`, `T353/` = `A/mechanism/out/T353_table/`. EST = estimate. Under review: `docs/audits/2026-12-24-decision-fixes.md` ("the report"). The files were still being edited while I read them; line numbers are from the last look at 15:59.

**Verdict: PASS WITH FIXES. 0 blocking, 5 major, 9 minor.** The flight results hold: I recomputed the table and read 18 flights from the raw logs, and found no hidden miss. The faults are in the texts a crew would carry to the field. F1 to F4 have to be corrected before anybody flies by them.

| Point | Verdict | Reason in one line |
|---|---|---|
| 1 Closures | PASS WITH FIXES | 27 of 28 closed. T-385 B1 is not: the row given as its proof has the same fault again (F1) |
| 2 Judging rules | PASS WITH FIXES | Signed, with two additions (F9) |
| 3 Final table | PASS | Every row recomputed and equal; no unnamed miss |
| 4 Claims | PASS WITH FIXES | Exactly the four named claims fail; one claim note is too wide (F10) |
| 5 Settings against texts | PASS WITH FIXES | F1 to F4, F6 to F8, F11 to F13 |
| 6 Honesty of the report | PASS WITH FIXES | One sentence is untrue (F5), one number is left out (F14) |

## Findings

### Major

**F1. The card again orders a break-off that normal flights trigger.** `A/flight/FLIGHT-CARD-A.md:24`: airspeed on the screen in the second after "Transition FW done" "between 12 and 17 m/s. Anything else: QLOITER, land".
- Read from the raw logs of the 504 flights with a good sensor that change to forward flight: true speed in that second 12.2 to 16.92 m/s.
- With the 2.7 % the tube still reads high after calibration, 80 of 504 show more than 17 m/s, 17.4 at most. All 80 are among the 390 flights in wind; none of the 114 in still air.
- Before calibration the tube may read 6 % high (`A/TEST-PLAN-O4B.md:267`). Then 369 of 504 (73 %) are over the line, and 7 of the 12 flights flown as "first level flight".
- The number comes from `docs/audits/2026-12-24-T393-airspeed-fence-bank.md:158` ("a good sensor shows 13 to 15"), before `entry.lua` flew the change.
- Nobody is hurt by it: the simulated break-offs in the first 8 s keep the motor lines. It costs the flight, the pack and probably the morning. It is the same kind of fault as T-385 B1, and `docs/audits/2026-12-24-reviews-closed.md:9` gives this very row as the proof that B1 is closed.
- **Closes it:** set the band from the FN7b logs (16.92 x 1.06 = 17.9, so an upper line of 19 m/s has room), or delete the row; `FLIGHT-CARD-A.md:59` already has the 22 m/s line.

**F2. The test plan still has the pilot change to CRUISE by hand.** `A/TEST-PLAN-O4B.md:233` (TP-19): "After the 'Transition FW done' message the pilot switches FBWA -> CRUISE 1.0 s later". Line 236 counts the pass line "from the FBWA switch" and quotes four older runs. The card (`FLIGHT-CARD-A.md:38`) says "Mode switch to position 3, nothing else", and `A/sitl/lua/entry.lua` goes to CRUISE by itself. Two procedures for the most critical 6 s of the flight.
- **Closes it:** replace row 233 by the card's procedure; count row 236 from "Transition FW done"; replace the old values by 0.498 forward (last round).

**F3. Two rules for an aircraft over 1.99 kg.** `A/TEST-PLAN-O4B.md:207`: a measured CLmax of "0.75 or more: built mass up to 2.02 kg and mission laps at 2.0 m/s of wind". `FLIGHT-CARD-A.md:10` and the report, lines 106 and 326: over 1.99 kg still air only until TP-11 has measured **0.77 or more**. With 0.76 measured the test plan allows what the card forbids. The six flights at 2.02 kg under the turn line are the reason for the stricter rule.
- **Closes it:** in line 207, "0.75 or more: up to 1.99 kg at 2.0 m/s; 0.77 or more: up to 2.02 kg at 2.0 m/s". Say there too whether 2.5 m/s at 0.77 holds for both masses.

**F4. The pre-flight list asks for a value the aircraft does not have at that moment.** `A/flight/PREFLIGHT-A.md:24`: read back `Q_WP_SPD` 2. The list is read disarmed. `A/sitl/lua/landing.lua:121` and `:124` write 2 only when armed in a hover mode; disarmed the value is 5 (`:73`; also `A/TEST-PLAN-O4B.md:55`, "after each reboot"). A box that cannot be ticked is a no-go, or somebody "corrects" the setting by hand.
- **Closes it:** `Q_WP_SPD` 5, with "(2 only when armed in a hover)".

**F5. The report says the aircraft comes back when it does not.** Report line 331: "after a fence crossing on purpose it comes back from 306 m, with the airspeed sensor dead as well from 334 m". The first half is right (`FN7_fo_calm`, lands at home). The second is not: `FN7_snx_rtl` **lands 332 m from home**, 18 m inside the 350 m line behind which people may stand; `FN7_snx_rtl_w` lands at 291 m. With battery and radio lost at the fence it also lands out there: 32 of the 41 flights with a fault at the fence come down 238 to 332 m from home. `FLIGHT-CARD-A.md:57` says "turns back by itself" and does not say where it lands either.
- **Closes it:** one sentence in the report and on the card: after several faults at the fence the aircraft lands where it is, up to 332 m from home, so nobody stands on the edge of the circle downwind.

### Minor

- **F6.** `A/flight/PREFLIGHT-A.md:22`, `:23`, `:52` ask for the start messages of two scripts. The third, "entry.lua loaded", is missing; `FLIGHT-CARD-A.md:13` requires it. Without the script position 3 starts no transition, so it fails safe. The read-back list also lacks `Q_TAILSIT_ANG_VT` 32, `Q_M_THST_HOVER` and `FLTMODE2` / `FLTMODE3`, the settings this script works with. **Closes it:** add them.
- **F7.** `A/REQUIREMENTS-A.md:42`: side speed of automatic landings "0.30 and 0.19 m/s at most". Along the span it is 0.25 (`FN7_gr_a90_s3`; report line 333 and card line 59 are right). **Closes it:** 0.25.
- **F8.** `FLIGHT-CARD-A.md:59` and `TEST-PLAN-O4B.md:237`: "A normal simulated flight needs 6.5 s at most" from the switch to "Transition FW done". In FN7b it is 6.5 to 6.9 s (`FN7_lo_a20_s2`), over 6.5 s in 429 of 507. The nose is also over 20 deg (21.9 at most) for the first 0.1 s after the message in all 234 flights checked. The lines of 10 s and 20 deg are still usable. **Closes it:** "6.9 s", and "from 0.5 s after the message".
- **F9.** `docs/audits/2026-12-24-judging-rule-changes.md`: two things are missing, see point 2.
- **F10.** `A/proofs/claims_a1_flight.py:504`: the note says that after a low battery, a radio or GPS loss or a wrong airspeed sensor the 350 m circle counts. By R18 / R23 and D-303 that holds only in the circle down after a low battery, for a fence crossed on purpose and for a failed airspeed sensor. A lost radio alone is still held to 215 m (206 flown). **Closes it:** the wording of D-303.
- **F11.** `docs/audits/2026-12-24-reviews-closed.md:11`: "0 of 697 automatic landings". Counting flights: 756 landings less 70 by hand = 686; 697 includes the 11 information flights. **Closes it:** 686.
- **F12.** Report line 335 and `reviews-closed.md:33`: "No false trip in 519 flights". The table says 516 (report line 78). **Closes it:** 516.
- **F13.** `FLIGHT-CARD-A.md:80`, the line to know by heart after a lost GPS: "wait at 1 m". Line 98 has the exception "Low-battery warning on: do not wait, land". The short line is the one a pilot remembers. **Closes it:** add "(battery warning: do not wait)".
- **F14.** Report line 12 gives $1,999.54 of $2,000 without saying how firm it is. `python -B -I bom_a.py` prints: 33 of 81 lines ($340.92) have unverified prices; 30 % more on those gives $2,124.70, and its line G7 reads FAIL. D-291 says so openly and AM-013 makes it information only, so this is not a missed limit, but the owner of the money reads the report. A rise of about 0.1 % on the unverified lines uses up the $0.46. **Closes it:** one sentence in line 12.

## Point 1, closures

| Finding | State | What I looked at |
|---|---|---|
| T-385 B1 | **not closed** | The limits in `FLIGHT-CARD-A.md:59` are right and break-offs were flown. The row cited as proof, `:24`, has the fault again: F1 |
| T-385 B2 | closed | 78 flights `lb1` / `lb2`; `FN7_lb2_mid_d_a0_s1` from the raw log: 0.55 s over 0.85, none at full. Named in the report |
| T-385 B3 | closed | `REQUIREMENTS-A.md:42` judges each axis; `touch_FN7b.txt` 0 of 41 and `touch_FN7bs.txt` 0 of 35 over a line at friction 0.4 to 0.9; worst stroke 19.71 of 22 mm |
| T-385 M1, M2, M4, M5 | closed | `docs/audits/2026-12-24-T370-mass-limit.md:103` and `:101`; `TEST-PLAN-O4B.md:339`; `redesign/params/CHANGE-LOG.md:1028` |
| T-385 M3 | closed | The text is at `CHANGE-LOG.md:1029`; the line the closure page cites (T-370 page, 27) is about something else |
| T-404 M1 | closed | `landing.lua:126`, R18 / R23, D-303 |
| T-404 M2, M3 | closed | Hover limit 2.5 m/s; 0 of 36 flights over 40 deg |
| T-404 M4 to M7 | closed | R2, R3, R16; `T353/final_t353.py:46`, `:79`, `:93`; `T353/results_t353.py:88` |
| T-429 M1 to M5 | closed | R33 and report 431; report 430; T-426 page 57; R32 and `results_t353.py:25`; T-427 page 68 |
| T-431 F1 to F4 | closed | `entry.lua:39`, `:109`; T-430 page 31; T-428 page 121; card line 98 (short form: F13) |
| T-431 F5 to F8 | closed | T-427 page 120 to 121; T-426 page, "`crt` (3)" (it names F5, it is F6); 0.587 and 18 deg in the T-426 page; report table line 117 |

## Point 2, judging rules

I compared `start_results_t353.py` and `start_final_t353.py` with today's scripts line by line. **Every changed rule is covered by R1 to R33.** The checksums of the judging scripts are those in the log of the last round. The scripts were not changed after its flights.

**I sign the list, on condition that two things are added (F9):**
1. The last round is judged by `T353/final_supplement.py`, which runs the signed `final_t353.py` with another round name and a patched fingerprint check. It changes no rule, but the page does not name it.
2. Section 10 lists the changed verdicts for round FN7 only. For FN7b there is no such list. It matters for one rule: 26 counting flights cross the 215 m fence while they circle down after a low battery and pass only by R18 / R23, 10 of them new (`T430h_glb*`).

## Point 3, final table

- Recomputed from `T353/final_FN7b.json`: 809 planned, 786 counting, 734 clean, 52 with a miss, 756 landings, none fell. Each row of the report's table (worst value, flight, number over) agrees.
- Read from the raw logs with my own code, 18 flights, all in agreement: `FN7_ab1_10_calm` (224.8 m, 0.65 s), `FN7_ab2_10_calm` (225.7 m, 0.65 s, 0.10 s full), `T430h_gcr2_turn_a20` (1.195), `sn30_low_w`, `sn30_high`, `gps12_a90_s2` (0.68 m/s), `FN7_snx_rtl` (333.9 m), `FN7_c_leg_a340_s4` (253.7 m), `T430h_via_a20_s3` (10.65 m), `b0_cg24.0_high_a350_s2` (0.923; 0.573), `FN7_lb2_mid_d_a0_s1`, `FN7_bxl_a20_s1`, `FN7_sd_mf_cg24.0_a340_s5` (1.132), one nominal flight (190.8 m), `FN7_way_L_a180_s3`, `FN7_hv0.31`, `glb15_a340_s2` (246 m), `mix_low_1.44_a0`.
- Left out of the count: 11 flights, both reasons given. Left out of the fence row: the flights with the fence off on purpose (up to 438 m) are named in report line 199.
- The 96 replaced flights are kept on disk. No planned flight is missing.

## Point 4, claims

`A/proofs/out/CHAIN.md`: 134 claims. Failing: CL-A-FENCE (225.7), CL-A-TURN-MEDIAN (1.195), CL-A-WIND-OUTPUT (0.65), CL-A-WIND-CAP (0.2). These are the four in report lines 8 to 11, no more and no fewer. The flight values in `A/params-A.json` equal the final table.

## Point 5, settings

- `A/A.param` was saved after the flights. I compared it with the parameter files two flights of the round loaded: every flight setting is equal. Different are only hardware lines and simulator settings (sensor type, battery scale, servo travel, motor signal, position offsets, radio) and what the flight list sets on purpose (`THR_MAX` 71 = reading + 4).
- `landing.lua` differs from the flown file in one comment line; `entry.lua` is the flown file.
- MISSION, the script README and D-290 to D-310 agree with the final numbers, apart from the findings above. `REQUIREMENTS-A.md:38` "9 of 418" is 3 of 222 plus 6 of 196: right.

## Point 6, honesty

The report names the bad news without being asked: the four failing claims, all 52 misses, the hover power that would leave the mission 9 % short, the schedule that does not fit, GPS and radio lost together. D1 to D16 are marked right; D12, D13 and D16 are not called done. The parts list is under $2,000 and I found no borrowed item. The estimates I checked carry EST. Apart from F5 I found no untrue sentence that matters; F12 is a wrong count.

## Validators

| Check | Result |
|---|---|
| `python -B -I tools/ledger_audit.py` | 126 requirements, 419 tasks, 0 errors |
| `python -B T353/test_entry_run.py` | 3 tests, OK (63 cases) |
| `python -B -I bom_a.py` | total $1,999.54; G7 at +30 %: FAIL, information only (F14) |
| 3-D gates | reports read, not run: 754 bodies, 138 parts, 0 loose wire ends; 78 steps, 0 blocked |
| `run_all.py`, `refresh.py`, simulations | not run, forbidden by the brief |

## Process

`docs/reference/agent-standard/LOCAL.md` applies. There is no `plans/agent-log.jsonl` in this repo, so models and steps per agent cannot be checked: N/A. The reviewer is new (ledger row T-433). One process miss: a closure page that cites a line has to be checked against that line; B1 and M3 of T-385 were not.

## Could it be simpler (not blocking)

- The break-off rule stands in full in the card and in the test plan, which is how F2, F3 and F8 came about. Keep it in the card; let the test plan point to it.
- Drop `FLIGHT-CARD-A.md:24` instead of tuning it. The guard in `landing.lua` catches a sensor that reads low; one that reads high is the job of the calibration (TP-24).
- The read-back list in `PREFLIGHT-A.md:24` has almost 40 values typed by hand. A comparison of the whole parameter file by the ground station replaces it and cannot go stale.

## Not checked

- The simulator's physics, the wing model and the wind model: taken as given.
- No flight was flown again. 768 of the 786 flights were read through the round's own result files or by a coarse scan, not one by one.
- `TEST-PLAN-O4B.md` lines 110 to 195 and after 352; `SCHEDULE-A.md` only where the report cites it.
- Prices on the web. Drawings, build guide and viewer data, which are rebuilt later.
- Known and open, not counted: `REQUIREMENTS-A.md` lines 16 and 28, and `CHAIN.md` being rewritten.
