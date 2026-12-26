# Review of the full round FN7 and three follow-up pages (T-429)

Fresh reviewer, 2026-12-25, 11:11 to 11:27. I took no part in the work. `A/` = `redesign/qp/A/`, `T353/` = `A/mechanism/out/T353_table/`. EST = estimate.

## Verdicts

| Item | Verdict | Why |
|---|---|---|
| 1. Judging of round FN7 | **PASS WITH FIXES** | The table stands: 659 counting flights, 51 with a miss, recomputed. The page that explains the misses has three wrong or softened texts (M1 to M3), and rule R3 is not written the way it is coded (M4) |
| 2. T-424, roll step 25 deg | **PASS** | All numbers recomputed, rule followed |
| 3. T-425, first level flight | **PASS** | Rule followed, sensor flown high and low, arithmetic right. I agree with the reading of the T-421 rule. Three notes |
| 4. T-427, landing without GPS | **PASS WITH FIXES** | Counts right, risk stated. But the version taken does **not** follow the written rule (M5), and the 7 % is too low (S4) |

**Rules signed:** R11, R18, R21, R23, R24, R29, R31. **Refused as written:** R3.

## Validators and fingerprints

- `python -I tools/ledger_audit.py`: "126 requirements, 415 tasks, ... 0 errors".
- `run_all.py` and the CAD gates were not run: forbidden in the brief, a simulation is running.
- Judging scripts today against the round log (`A/mechanism/out/T336_sims/sitl_FN7.log` line 2): `results_t353.py` 1638994d, `final_t353.py` 056ad74d, `hover_t353.py` 89af2daf. All the same. Last edit of a judging script 00:39, list of flights written 02:04, last flight 06:51. **No judging rule was changed while FN7 flew.**
- Round log: 682 lines with exit 0, 682 different names, "ALL DONE, files unchanged". `expected_FN7.txt` and `planned_FN7.txt` hold the same names.

## Must fix

| No. | Where | What is wrong | What closes it |
|---|---|---|---|
| **M1** | `A/mechanism/out/T352_tip/prep/misses_FN7.md`, row `FN7_c_gpsc_turn_a20` | The row names 48 deg of lean and says "it takes off again". It does not say that the aircraft then flies **1,114 m** away on its own and that the recording ends with it still in the air at 12.6 m (raw log). The judge hides it too: it stops reading distance at the first contact (`T353/results_t353.py:80`), so the table shows 173.5 m, "landed" and "fell over" 39.2 deg of 45, a pass | Say it in the row: 7 of 8 flights with GPS lost in cruise or on the way home are lost, not 6. Add to the final table: "flies again after the landing" |
| **M2** | same file, row `FN7_ab1_10_calm`, `FN7_ab2_10_calm` | "So the distance is information, as in the breach flights." It is not. The rule list gives 350 m instead of 215 m only to the circle down after a low battery (R18, R23). The table counts both flights as fence misses, 224.8 and 225.7 m (`T353/final_FN7.md:26`). The sentence is the change R6, which T-408 rejected, made again in words after the result | Delete the sentence. The fence stays a miss next to the lean and the motor time |
| **M3** | same file, row `FN7_sn30_high`, `_high_w` | Wrong cause. The motor is at full 0.51 to 0.62 s after the hand-over, **2.5 to 2.7 s before** the script goes to the hover (raw logs). It is not the early break-off, and the cure of T-426 cannot reach it. The T-426 page says so itself (`docs/audits/2026-12-25-T426-early-break-off.md:87`) while its line 57 still gives the wrong reason | Correct the row and line 57. The miss stays open: 0.10 s at full right after the hand-over with a sensor 30 % low |
| **M4** | rule R3, `docs/audits/2026-12-24-judging-rule-changes.md:17` and `T353/results_t353.py:25` against `:104`; `misses_FN7.md`, row `FN7_sn20_*` | The text says: lowest height in the 6 s after the switch, 10 m. The code stops earlier, at the first hover mode, and no list says so. Over the full 6 s **all 8 flights with a sensor 25 or 30 % low lose 11.0 to 16.7 m**. The judge reads 7.7 to 9.4 m, and the page says "the line is kept". By the text the round has 59 misses, by the code 51 | Either judge the full 6 s, or write the cut into R3 with its reason and name the 8 flights with both numbers. In both cases replace "the line is kept". What does hold: the lowest point of these flights is 48.0 m, line 15 m |
| **M5** | `docs/audits/2026-12-25-T427-landing-without-gps.md`, "Taken: version a" | Rules 1 and 2 (written before the flights) take a version only when it keeps the side speed **and** stands in **every** flight. Version a does neither: 3 of 16 over the line, one over 3 deg. The page says "no version passes" and then takes one under the heading "By the written rules" | Say in one sentence that a is chosen after the results, outside rules 1 and 2, as the best habit under the named risk of rule 3. Say that requirement A-P9 ("every landing, automatic or by hand", `A/REQUIREMENTS-A.md:42`) is **not met** for a hand landing without GPS |

## Should fix

| No. | Where | What is wrong | What closes it |
|---|---|---|---|
| S1 | "speed over stall speed after the switch to cruise", `T353/results_t353.py:103` to `:104` | With `entry.lua` the line starts 1.0 to 1.1 s **after** the real switch. From the real switch on, 279 of 438 counting flights are under 1.00, lowest 0.894 (`FN7_li_high`). The table shows 1.085 as the worst. Not dangerous: in that second no flight loses height, the angle is at most 8.0 deg, and the motors carry 26 to 33 % of the weight, so the wing needs only about 0.86 of stall speed (EST). But the name is wrong, and the reason "below 1 the wing cannot carry the weight" does not hold there | Rename the line "from 1 s after the hand-over" and put 0.894 with this reason next to it. The rule page says it in section 9 without a number |
| S2 | `judging-rule-changes.md:218` | "largest 247.5 m" is wrong. It is **253.7 m** (`FN7_c_leg_a340_s4`, one of the 12). 247.5 m belongs to a flight of the next row | Correct the number |
| S3 | `judging-rule-changes.md:220` | "before the script answered at 2 s" is wrong. The script answered 0.70 s after the sensor died in both flights. The motor is at full from 0.12 s before to 0.09 s after that answer | Correct the text. The verdict stays |
| S4 | T-427 page, "up to about 7 %" | That holds for 40 independent landings. These 40 use only 16 different wind and gust cases, flown up to three times (`run_t427.sh`, the `go` lines). The version of the card itself (a, both masses) has 24 landings: 11.7 %. With 16 independent cases: 17 % | Write "somewhere between 7 and 17 %" |
| S5 | R29, `judging-rule-changes.md:192` | The reason is right but the event is not named. In every one of the 53 flights the false peak is the same moment: for one or two log steps at the hand-over the autopilot commands **all four** motors from about 0.77 down to 0.10 and back. A log step shows it in 132 of 438 transitions; it is probably in all of them (EST, it lasts about 15 to 50 ms). The real output falls as low as 0.20. A real motor answers the step back up with a current peak that the model does not contain, before or after R29 | Name it in R29 and in `A/TEST-PLAN-O4B.md` TP-1 or TP-2: one step 0.75, 0.10, 0.75 with the current logged. TP-1 has only 10 s steps today (line 60) |
| S6 | R8 and R18, "the keep-clear circle of the flight card" | The card says **290 m** (`A/flight/FLIGHT-CARD-A.md:41`), and the fence is still 240 m there and in A-P24. The 350 m is only in a prepared text (`prep/clear387.py:7`). Flown in this round: 305.5 m (`FN7_fo_calm`), 333.9 m (`FN7_snx_rtl`) | Install the prepared texts before the result is called final |
| S7 | `misses_FN7.md`, row `FN7_gps3_*` | Leaves out a third flight: `FN7_gps3_a90_s2` ends 4.9 deg over at friction 0.9, line 3 (`touch_T427.txt`). The T-427 page has it | Add it |

## Notes

- N1. `judging-rule-changes.md:51` cites `results_t353.py:24` and `:94`. Today it is `:23` and `:103`.
- N2. "A stalled wing reads less than 0.75" is right from about 13 to 37 deg. Past 38 deg the old line reads over 0.75 again (0.758 at 38, 1.0 at 45 deg, worked out with `a_aero.py`).
- N3. The old lift line, read from the real switch on, is over 0.75 in 36 of 438 flights (at most 0.779), all before the switch and under stall speed. The table shows 0.
- N4. `T425_low_a340_s5` passes by 0.0003 (1.1303 against 1.13). The log gives the speed in steps of 0.01 m/s, worth up to 0.0004. So "0 of 18" is a tie, not a pass with room. The page says there is no margin; that is fair.
- N5. T-425 works out 180 m for the turn with a sensor that reads low; flown it is 194 m (`T425_al_low_a340`), against 215. The choice does not change; put the flown number next to it.
- N6. The first line of the T-425 page still says that the flights follow.
- N7. `T427_a_a0_s2` is over 3 deg from friction 0.85, not only at 0.9.
- N8. The tip-over model has no wind on the aircraft after the touch (`A/structures/landing_a.py:122` to `:141`). Say so on the page; it matters most for the flat side.
- N9. Card line 38 still orders 30 deg to each side. The aircraft stops at 25 (`A/A.param:247`).

## Rules

| Rule | Verdict | Where | Reason |
|---|---|---|---|
| R3, height lost | **Refused as written** | `results_t353.py:25`, `:104` | Stricter than the start, and the 4 misses are right: `FN7_sn20_*` 13.1 to 15.2 m, my reading the same. But text and code differ, and 8 verdicts hang on it (M4) |
| R11, lighter aircraft | **Signed** | `final_t353.py:21`, `:43` | Stricter. 18 flights, no miss. Highest lean from the raw logs 37.8 deg, line 40 |
| R18, 350 m in the circle down | **Signed**, with S2 and S6 | `results_t353.py:40` to `:46`, `:113` | Physically right: the fence would answer a low battery with a second forward flight that needs 617 to 695 mAh instead of 505 to 543 (`2026-12-24-T404-answers.md`). Covered: 215 m counts until the circle starts, 350 m after it. All 16 flights read by hand: at most 118.5 m up to the circle, 220.0 to 253.7 m in it for 3.6 to 10.4 s at 52 to 58 m of height, landing 26 to 207 m from home |
| R21, still-air landings count | **Signed** | `final_t353.py:33`, `:93` | Stricter. 22 flights, no miss |
| R23, only a circle over 1 s | **Signed** | `results_t353.py:43` to `:44` | 117 other flights pass mode 25 for about 0.2 s and keep the 215 m line. 34 flights have a real circle, all with a low battery alone |
| R24, broken sensor | **Signed**, with S3 | `final_t353.py:52` to `:63` | Two flights at full for 0.20 and 0.25 s. Height, lean, landing and distance still count, the motor time is printed in a table of its own. Lowest height after the fault 46.3 m |
| R29, winding current | **Signed**, with S5 | `results_t353.py:61`, `a_plant.py:198`, `:335` | The old number is a division of two moments. Checked in all 53 flights, table below. Nothing is lost inside the model. **The line cannot fail in this simulator and says nothing about the real motor.** What covers the real one is CL-A-MOTOR-I (18.66 A) and the bench test TP-1. The report draft says it (`prep/report360.md:43`), the final table does not |
| R31, refused entry | **Signed** | `results_t353.py:98` | Changes no limit. `FN7_hv0.31`, `_w`, `_turn` are misses, as they should be |

**The old lift line against the new ones.** The old line reads the lift the wing gave. The simulated wing gives at most 0.75 (`A/sitl/a_aero.py:23`, `:84` to `:86`) and less once it stalls (`:88` to `:91`, plate `:108`). I worked the curve out again: highest lift 0.726 at 12.3 deg, 0.48 at 23 deg. So the line cannot show a stall there. Just before the switch the wing is judged by the angle of attack from the first moment at stall speed (`results_t353.py:94` to `:96`): at most 7.1 deg up to the mark, 12.14 deg in the whole flight (`FN7_RQ4s2`), line 12.3. 316 of 438 flights reach stall speed only after the real switch, up to 0.6 s later; in that gap the angle is at most 8.0 deg. The old count is kept as its own row (`final_FN7.md:259` to `:266`, 0 over).

## What I measured again from the raw logs

My own scripts, not the judge. All 670 flights with a flight log were read; these are examples.

**R29, highest winding current, A** (old = bus current x 0.98 / command; limit 24.94)

| Flight | Command, step before and at the peak | Old | Plant | Thrust of that motor, N, before and at |
|---|---|---|---|---|
| `FN7_lb2_mid_t_a340_s2` | 0.785, 0.099 | 76.8 | 9.9 | 4.38, 4.18 |
| `FN7_ed1.44_mf_a0_s2` | 0.793, 0.099 | 77.7 | 9.9 | 4.46, 4.17 |
| `FN7_RQ4_30` | 0.772, 0.100 | 71.3 | 9.4 | 4.12, 3.87 |
| `FN7_mid_a340_s1` | 0.781, 0.100 | 29.8 | 5.2 | 4.14, 1.56 |
| `FN7_c_leg_a20_s4` | 0.779, 0.101 | 27.4 | 5.0 | 4.25, 1.54 |
| `FN7_sd_cg24.0_a0_s5` | 0.787, 0.100 | 25.5 | 4.7 | 4.45, 1.40 |

The thrust falls in the same step, so no motor was loaded harder. Highest plant current in the 53 flights: 12.95 A. In the round: 16.55 A, after a crash; 16.4 A up to the first contact, as the page says.

**R18 / R23, distance from home, m**

| Flight | Up to the circle | In the circle | At the landing |
|---|---|---|---|
| `FN7_c_leg_a340_s4` | 116.3 | **253.7** | 114 |
| `FN7_leg340_s2` | 117.5 | 247.5 | 110 |
| `FN7_cg30.35_leg340` | 116.4 | 245.6 | 207 |
| `FN7_leg20_s1` | 117.8 | 221.7 | 141 |

**Counts.** The 67 flights that turn from miss to pass: 49 current, 12 fence, 4 both, 2 motor, as the list says. All 120 changes add up. 51 + 67 = 118 is right.

**The 51 misses.** All 51 names of `final_FN7.json` are on the page, none twice, none missing. Read again from raw logs: `ab1_1_a20`, `ab1_10_calm`, `lb2_mid_d_a0_s1`, all `first`, `gps3`, `sn20`, `sn25`, `sn30`, `snoff` and `snx_rtl` flights, `gpsc_turn_a20`.

**T-424.** 18 of 18 flights keep every line. At 25 deg: median 1.225, lowest moment 1.180, angle 9.6 deg, 0.63 to 0.65 s from 20 deg right to 20 deg left, 74.8 to 77.6 deg/s. Pass values 0.73 s and 67 deg/s follow the rule. The flights were at 64 to 67 m, not 45; the page says it.

**T-425.** 90 of 90. A: 0 of 18 miss, lowest 1.1303. B: 2 of 18. C: 0 of 18. Sensor 5.7 % low: A, B and C 0 of 9 each. 2.02 kg: 3 of 6. The flight script was written at 04:55, before the first of these flights (07:01). C fell by a line fixed on the T-390 page before any flight (19.5 against 19.2 m/s). Radius, farthest point and gain in the turn are right for every bank angle. **The reading of the T-421 rule: agreed.** 219 flights with turns and a calibrated sensor at 1.99 kg or less have a lowest moment of 1.140; only the two elevon tests miss, on another line. All 7 misses have the sensor that is not calibrated. The rule itself would ask for still air on all laps, so the reading must stay named, and Dillon can veto it.

**T-427.** Side speeds of all 112 touchdowns read again: equal to the file within 0.001 m/s. Over the line: o 9, l 7, w 5, a 3, a at 2.02 kg 3, a20 5, b 2, b at 2.02 kg 1. Falls: 2, 1, 3, then 0. All seven frictions from 0.4 to 0.9 are in the file for every touchdown. 11 of 40 and 6 of 48 are right. The page says that 0 of 40 does not prove 0. Two extra test flights (`T427_sign`, `T427_try`, 06:09 and 06:15) are not mentioned on the page.

## Not checked

- The landing model was not run again; I read its result file only.
- {T426} and {T428} placeholders, the pages of T-426 and T-428 as such, and the later `T427s_*` landings.
- Pitch use, elevon and sink values were not read again. Weather shares of T-425 were not read again.
- 12 hover-only flights and the 11 information flights: only the counts.

## Process (docs/reference/agent-standard/LOCAL.md)

- Ledger rows T-424 to T-429 exist, with one owner each. There is no `plans/agent-log.jsonl` in this repo, so launches and models cannot be checked: N/A.
- Miss: the page of misses was not updated after T-426 had found the real cause of `sn30_high` (M3).
- My own miss: my scripts went into a scratch folder that other steps also use, and I replaced one old file there, `an.py` of 2026-12-24 04:26. Nothing in the repo is touched. My scripts are now in the subfolder `t429`.

## Could it be simpler

- One table "line, phase, start, end" for all judging windows would have caught M4 and S1. Today each window is only in the code.
- The line "motor winding current" could leave the flight table: it cannot fail there. One sentence in the report does the same.
