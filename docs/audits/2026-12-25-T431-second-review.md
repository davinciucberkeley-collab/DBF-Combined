# Second review: break-off script, GPS part, hand landing, R32 / R33, supplement (T-431)

Fresh reviewer, 2026-12-25, started 13:09. I took no part in the work. `A/` = `redesign/qp/A/`, `T353/` = `A/mechanism/out/T353_table/`, `prep/` = `A/mechanism/out/T352_tip/prep/`. EST = estimate.

## Verdicts

| Item | Verdict | Why |
|---|---|---|
| 1. Early break-off (T-426) | **PASS WITH FIXES: take version f** | Best on both motor lines in all four side-by-side rows. The changed value always goes back, except in one case that no running script can catch (F1) |
| 2. GPS lost (T-428) | **PASS WITH FIXES: accept the script** | Rule 1 was not met as written, and I accept the script anyway: the other choice loses the aircraft. One sentence of the page is wrong (F3) |
| 3. Hand landing without GPS (T-427) | **PASS WITH FIXES** | Version b (wait at 1 m) is chosen by the written rule, and every count is right. Two sentences claim too much, and nobody has worked out the battery for the wait after a low battery warning (F4) |
| 4. R32 and R33 | **PASS, both signed** | 57 of 659 is right |
| 5. Fixes after T-429 | **PASS WITH FIXES** | M1 to M5 closed. S1 and S6 still open |
| 6. Supplement T-430 | **PASS WITH FIXES** | The list holds every flight the scripts can touch. But no rule for the control flights is written, and equal flights do flip a verdict (F2) |

**May be installed**

| File | Answer |
|---|---|
| `entry_t426f.lua` as `entry.lua` | **Yes**, with the guard of F1 added first (one line, one test case). No new confirming set for that: the supplement flies the file |
| `landing_t428.lua` as `landing.lua` | **Yes**, as it is (md5 01809aa3) |
| `run_fwd_t426e.py` as `run_fwd.py` | **Yes**, as it is (md5 0be5c32c) |
| `results_t353.py`, `final_t353.py` (R32, R33) | **Yes**, they are in place (6f470147, 7d07b9f8) |
| `prep/doc428.py` (card and test plan texts) | **Not yet**: F4 first, and the open places {GPSFAR}, {GPSN}, {HOVW} |

## Fix before the supplement flies

| No. | Where | What is wrong | What closes it |
|---|---|---|---|
| **F1** | `entry_t426f.lua:36` | The normal value of `Q_TAILSIT_ANG_VT` is read when the script starts. If the autopilot kills the script inside the 5 s window (run time over the limit, or scripting stopped from the ground), the value stays at 75 or 60. A restart of scripting without a reboot then takes 75 for the normal value, for good and without a word. `landing.lua` avoids exactly this: "Written out, not read" (`landing_t428.lua:73`). The header of `entry_t426f.lua` (lines 1 to 17) does not name this part, the parameter or the reboot rule | Write 32 as a constant, put it back at the start and warn when something else was found. One test case: start with 75. Three lines in the header: what part 5 does, which parameter, "after any STOPPED or script error: reboot" |
| **F2** | Ledger row T-430: "control flights keep their verdicts" | No rule says how the 36 control flights are compared, what counts as "the same", or what happens if one differs. It cannot be "same verdict": `T428b_go_lb2_mid_d_a0_s1` is `FN7_lb2_mid_d_a0_s1` flown again with the same arguments, and the motor line goes from 0.55 s (miss) to 0.50 s (pass), one log step | Write the rule before the first flight. My proposal: same misses, except where both values lie within one log step (0.05 s) or 5 % of the line; then both numbers are printed. The size of the differences is compared with that of the 10 equal pairs in the list (below). Anything else: find the cause, and fly the full round if it is a script |

**Also worth doing before the start, cheap:**

- `prep/install430.sh` checks the md5 of four files, but not of `entry_t426f.lua` and `run_fwd_t426e.py`, the two it copies without looking. Add both.
- After the install the standing test still runs the old cases: `T353/test_entry_run.py:8` calls `lua_test_entry.lua`, which knows nothing of the new part. Point it to `lua_test_entry_t426.lua` with its arguments, and add a call of `lua_test_landing_gps.lua`.
- Add the flights named under item 6.

## Fix before the final texts

| No. | Where | What is wrong | What closes it |
|---|---|---|---|
| **F3** | `docs/audits/2026-12-25-T428-gps-lost.md`, second set, row "go" ("0 flights with a miss", "same verdict on every line") and Verdict 3 | Wrong for 1 of 6, see F2. The project's own files show it (`T353/final_FN7.json` against `final_T428b.json`) | Say "5 of 6 the same, one goes from 0.55 to 0.50 s, line 0.5". It is chance, not a cure: the low battery case at 2.02 kg stays a named miss |
| **F4** | T-427 page, third set, last line on the battery; `prep/doc428.py`, card row "GPS LOST" | "About 530 of the 790 mAh" counts a take-over at 17 m. When the GPS goes in cruise after a low battery warning, the landing starts at 50 to 62 m. In the raw logs these flights use 514 to 530 mAh from the warning to the touch **without** the wait (`T428c_lb3_*`, `lb15_a20_s1`). The wait costs up to about 40 s x 5.8 mAh/s = 230 mAh more: **about 760 of 790 mAh** (EST), with the critical line at 420 mAh left (`A/A.param:343`) long behind. A GPS loss in cruise shortly before the warning is as tight: 523 to 576 mAh without the wait (`T428b_cr*`). The simulator does not show it: it sets the warning by hand (`BATT_LOW_MAH` 5975), the pack is not empty | Card: "When the low battery warning is on, do not wait at 1 m, land." And the sum on the page |
| **F5** | T-427 page, "All three sets together": "for the side speed it is (0.014)" | The number is right for 6 of 64 against 28 of 120, the claim is not. The 120 use 56 wind cases, 16 of them four to six times; 32 stop 20 deg beside the wind on purpose, and 40 were flown with the older pilot. In the only fair comparison, same 40 gusts, it is 3 against 4 (one-sided 0.50) | "Not proven for the side speed either." The choice of b stands by the rule |
| **F6** | T-426 page, result of the confirming set, `crt` | Wrong reason. The flight does not end before 1.3 Vs. The judge ends the forward part 4 s before "Transition VTOL done" (`results_t353.py:70`), which is 0.4 to 1.1 s after CRUISE here. In the logs 17.95 m/s is reached 6.94, 6.93 and 7.24 s after the nose starts down (line 15 s) | Correct the reason. The line itself is kept in all three flights |
| **F7** | T-426 page, same table | "Pitch use 0.567 at most": it is **0.587** (`T426f_sn30_high`) and 0.578 (`T426f_sn30_low_w`), 3.3 s after the airspeed guard chose the hover. Line 0.60, so thin. "Roll 7 deg at most" while the nose is under 75 deg: 17.7 and 16.4 deg in two `b0` flights and 16.7 in `b3.8_cg24.0_high_calm`, all with the nose at 57 to 59 deg, 15 deg in `via_a350_s2` | Correct both numbers. No line is broken |
| **F8** | FN7b table and report | Swapping takes 37 of the 57 misses out of the table: 14 by the new `entry.lua`, 15 by the GPS part and the new pilot rules, **7 only because the first level flight is now flown at 1.0 instead of 2.0 m/s**, 1 is a control flight. `mk430.py:2` calls them "the flight FN7_<name> again"; for the first flights and the GPS flights that is not so | One table "miss in FN7, reason it left, result in FN7b". Do not set "x of N" of FN7b beside "57 of 659": 122 flights are new and chosen to be hard. The five low battery flights with an early stick (0.55 to 1.20 s over 0.85) are not in FN7b at all; name them next to it |

## Item 1: early break-off

**Mechanism: right.** `tailsitter.cpp:568` to `:584`: the change to the hover ends at an angle or after (angle - asked nose angle) / rate x 1.5 s. Both are read new in every cycle, so a value written 20 ms after the mode change works. The parameter is used nowhere else (`:47`, `:568`, `:632`). In the flights it is a clock only: all 53 early break-offs of the set end by "timeout", after 2.2 to 3.7 s, with the nose at 11 to 34 deg. **What was never flown:** a nose that comes up faster. With 75 the wing control then keeps the aircraft up to 75 deg instead of 32. That is a point for the first real break-off at height, not a reason to wait.

**Can the value stay changed?** I read the diff line by line and ran 600 random flights of my own through `entry.lua` and `entry_t426f.lua` (mode changes in quick succession, RTL, QLAND, QRTL, the circle, disarm for 20 to 300 ms and arm again, second and third entries, script errors).

| Case | Result |
|---|---|
| Everything else the script writes | Equal in all 531 flights without a script error. In 20 of 69 with one it differs only because f reads the nose angle in more cycles and therefore stops earlier |
| Longest time changed | 4.98 s of 5 (1,835 changes) |
| Changed while disarmed, after an error, or at the end | 0 |
| Battery failsafe, radio lost, second entry | Goes back by angle or time, whatever the mode (`:48`). Flown: `crt`, `rcq`, `low`, `rcc` |
| Script killed, or restarted without a reboot | **Stays: F1.** Cost EST: later break-offs take up to 3.7 s; in the trial 75 deg at 3 s gave a pitch use of 0.645 (line 0.60), no crash |

**Tests run again:** 61 cases, f 0 failures; c fails 3 and the present script 6 of them, all in the T-426 part, as they should.

**Flights, my own reading of the raw logs** (all 76 of T426f, 9 of T426g, the 143 of the earlier sets T426, T426s, T426d and T426p):

| Side by side, 24.0 mm, high drag, 2.02 kg: full / over 0.85 / height lost | Present | c | **f** |
|---|---|---|---|
| 0.5 s of rest on RTL, `via_a20_s3` | 2.40 s / 4.00 s / 39.5 m, lowest point **4.5 m** | 0.80 / 1.00 / 10.9 | **0 / 0 / 10.65** |
| straight, `b1_a20_s3` | 1.55 / 1.60 / 10.6 | 0.65 / 0.85 / 9.6 | **0 / 0.25 / 9.9** |
| QHOVER, radio lost, `rcq_a20_s3` | 1.55 / 1.75 / 13.9 | 0.70 / 0.90 / 9.8 | **0 / 0 / 9.7** |
| straight, `b1_a350_s2` | 1.55 / 1.65 / 9.4 | 0.60 / 0.80 / 8.1 | **0 / 0 / 7.6** |

The page agrees with this in every cell. In all flights of T426f that reach CRUISE no motor is at full after the break-off, over 0.85 for 0.45 s at most.

**Decisions**

- **Take f.** The 10.65 m stays a named miss of the 10 m line. The line is the team's own (EST), the lowest point is 57 m, and the present script loses 39 m in the same case. Version c is no middle way: one motor at full in every row.
- **`b0`, speed over stall speed: accepted.** Checked: the lowest value (0.92, 0.97, 0.99) stands 0.01 to 0.21 s after the pilot's switch, so it is the speed of the hand-over. Angle of attack 5 to 7 deg, thrust 0.77 to 0.83 of the weight, height lost 0.6 m at most. The present script does the same (`T426_o2_0_calm`). The other flight that the page names for it, `T426_o1_0_a20`, is a different thing: its 0.99 comes 3 s later, in the pull-up under the hover control. Correct that name on the page. It stays in the table as a miss with this reason.
- **`crt`, time to 1.3 Vs: accepted, for another reason** (F6). It is a false miss of the judge's window.
- The page says that the two numbers were chosen on 24 flights and proven on others. That is right for the 33 early break-offs with wind (other gust patterns, other directions). The other 20 are in still air; those at 1, 2 and 3 s and 24.0 or 27.06 mm repeat the trial, so they are no new proof. The change of plan ("no third version") is named on the page.
- One gap: no flight chose the hover between 3.5 and 4.2 s after CRUISE. The `b3.8` flights chose it at 4.2 to 4.4 s, where the script does nothing any more.

## Item 2: GPS lost

**Tests run again:** 75 cases, 0 failures; the present script fails 38. 400 random flights with a good GPS: 0 differ, 175,778 lines.

**Can it take a healthy aircraft into QHOVER?** (`landing_t428.lua:148` and following, fence `:126`)

| Case | Answer |
|---|---|
| No 3-D fix for 1 s (2-D fix, antenna in a shadow) | **Yes, on purpose.** QHOVER, and 10 s of good fix until everything works again. In a hover this costs little. In cruise it ends the flight |
| No message for 1.5 s | Lost 1 s later. Gaps of 0.7 s do nothing (test 4) |
| Jump of the position with a 3-D fix, jamming that keeps the fix | No, it does not see this. Not covered, also not by the present script. Name it |
| On the ground after an automatic landing | No, once `down` is set. It is set 0.63 to 0.85 s after the touch (30 landings of FN7 measured). In that short time, yes: then the motors do not stop by themselves. The card covers it ("stick at the bottom, disarm at once") |
| At arming, on the bench without a fix | No: nothing before a fix was seen since arming, cleared at every disarm |
| Radio lost | The mode stays as the autopilot chose it. **The fence is quiet as well** (`quiet = lost or ...`). Radio back: QHOVER |

The antenna of this aircraft turns by 90 deg in each change of flight mode. If the fix drops for 1 s there, every flight ends in the hover. The simulator cannot show it. **Add to the test plan:** carry the aircraft in both attitudes and turn it over between them, props off, ten times; the log shows no gap of the 3-D fix over 0.5 s.

**Flights, read again:** first set 54 with a loss, second 42, third 10. With the new script the mode is QHOVER 1.2 to 1.3 s after the loss in every flight of the second and third set, and it never changes again until the pilot changes it. Farthest 272 m (`T428b_lb3_calm`), 250 m in the third set. Nobody takes off again (highest point after the touch 0.34 m). First set: the four motor misses are right (0.80, 0.95, 0.55, 0.60 s). Early stick in the second set: 5 of 6 over the 0.5 s line, up to 1.20 s, highest output 0.97. Hands off for 15 s: 0 of 10, at most 0.15 s. The present script in the first set: 2 of 8 crash, lean up to 123 deg.

**Is "kept, with one condition" fair?** Yes, if the page says two things more clearly: rule 1 was **not met** by the set it was written for, twice, and the condition was written after that result. The third set shows the cause (the stick), and by the page's own words the decision is then the reviewer's. **I accept the script.** What it misses is 0.55 to 1.20 s over 0.85, never at full. What it replaces is 7 of 8 flights lost in round FN7.

**GPS and radio lost together** stays the worst case that is left: `T428_no_rc_a20` flies 1.9 km away at 49 m, `T428_no_rc_a340` hits the ground at 15.9 m/s. The page and the report draft name it (`prep/report360.md:150`), the prepared card text too. It is an accepted risk for people outside the circle and belongs in the list for Dillon, not only in "not covered".

## Item 3: hand landing without GPS

The third set and its tip-over model ended while I was reading (13:35). I worked out the counts from `touch_T427t.json` and all 80 raw logs before I saw the result on the page. They agree.

| Third set, 40 landings each, same gusts | a, wing tip into the wind | b, the same and wait at 1 m |
|---|---|---|
| Falls in the tip-over model | **1** (`T427t_a_a180_s8`, 0.87 m/s belly to back, from friction 0.7 up) | **0** |
| Over a side-speed line (0.5 / 0.9 m/s) | 4 | 3 (0.69, 0.57, 0.50 m/s) |
| Leans over 3 deg, does not fall | 1 (3.1 deg, `a2_a270_s11`) | 0 |
| Longest from the take-over to the touch | 38 s | 77 s (line 90) |
| Climbed back / landed after 40 s anyway | - | 19 / 14 |

**Is the version chosen by the written rule?** Yes. The rule asks for fewer falls, fewer landings over the line and 90 s at most; all three hold, so b goes on the card. It is thin: one flight in each count. In the first set the choice was made outside the rules, and the page says so (M5).

**Is the share of falls stated honestly?** Yes for the counts: 6 of 48, 5 of 120, 0 of 64, all checked, and "0 of 64 does not prove 0" stands there. One correction: the 64 landings use 56 different wind and gust cases, so the upper end is 6.4 % and not 5.6 %; from the third set alone it is 8.8 % (0 of 40). For version a the 120 landings also use 56 cases, and 4 of them contain a fall. The interval of the second set (4 of 80, 1.4 to 12 %) has the same mistake, S4 of T-429 again.

| b, falls | 95 % interval |
|---|---|
| 0 of 40, third set, all different | 0 to 8.8 % |
| 0 of 64, counted as 56 cases | 0 to 6.4 % |

**For the report:** "no fall in 64 simulated landings; about 1 in 16 cannot be excluded". A-P9 stays not met: 6 of 64 over the line, worst 0.69 m/s against 0.5. The simulated pilot sees the drift exactly. "Under 0.3 m/s for 1 s", judged by eye, is EST until steps 5a and 5b are flown.

**Does the card text say the same as the page?** Yes, in the form of 13:35: the procedure and all numbers match (`prep/doc428.py`, `prep/cl309.md`, `misses_FN7.md` row `gps3`, T-428 page). What is missing is F4, the wait on a nearly empty pack.

## Item 4: judging rules

**R32: signed** (`results_t353.py:25`, `:105`; `final_t353.py:46`). It reads what the text says, the full 6 s, also after the answer of `landing.lua`. Stricter. My own reading of all FN7 flights that reach CRUISE: 12 are over 10 m, four `sn20` (13.1 to 15.2 m), four `sn25` (11.0 to 13.3 m), four `sn30` (14.3 to 16.7 m). The next flight has 7.9 m, so no verdict hangs on the exact edge.

**R33: signed** (`results_t353.py:28`, `:81`, `:116`). In all FN7 flights the highest point after the first contact is under 0.6 m, except `FN7_c_gpsc_turn_a20` with 20.6 m. The line of 1.0 m cuts nothing that is close.

**57 of 659 is right.** T-429 added 8 flights to 51. Two of the 8, `FN7_sn30_high` and `_high_w`, were misses already (motor at full, M3 of the same review), and the R33 flight was one too. 51 + 6 = 57. `rulediff_t432_FN7.json`: 670 judged, 9 verdicts change, 6 of them from pass to miss, none to pass. Tests: `test_t432.py` 5 of 5, `test_t430.py` 5 of 5. The copies `before432_*.py` have the signed md5 (1638994d, 056ad74d).

## Item 5: fixes after T-429

| Point | State | Note |
|---|---|---|
| M1 | closed | Row says 1,114 m, still in the air, 7 of 8 lost; R33 |
| M2 | closed | Sentence gone, "stay misses" |
| M3 | closed | Row and T-426 page corrected |
| M4 | closed | R32, both numbers given, "the line is kept" gone |
| M5 | closed | "Chosen after the results, outside rules 1 and 2", A-P9 not met |
| S1 | **open** | Section 11 says "The report names both numbers". The report draft does not contain 0.894. The line keeps its old name (`results_t353.py:24`) |
| S2, S3 | closed | 253.7 m; 0.70 s, from 0.12 s before to 0.09 s after |
| S4 | closed for the first set | The same mistake came back in the second and third: see item 3 |
| S5 | closed | R29 names the event; `prep/doc428.py` adds the step to TP-1 (not installed yet) |
| S6 | **open** | Card still 290 m and 240 m (`FLIGHT-CARD-A.md:16`, `:41`). Waits for the texts, as planned |
| S7 | closed | Third flight added |
| N1 | stale again | Cites `:103` for the formula; after R32 it is `:104` |
| N5 to N8 | closed | 194 m, first line, 0.85 and 0.9, no wind after the touch |

`misses_FN7.md` still has the open places {T426} and {T428}.

## Item 6: supplement T-430

**Is the list complete? Yes, for both scripts.** I went through all 682 flights of FN7: 21 choose a hover mode within 4.6 s of CRUISE, the latest at 3.5 s, all 21 are in the list. 24 lose the GPS, and the same 24 are the only ones with a landing by hand; all 24 are in the list. In no other flight can a new line of either script do anything but compare two times. So the code is the proof that the rest stays the same; the control flights only check it.

**The list in its form of 13:35** has 215 flights; all 70 with a landing by hand fly the procedure of the card (`edge=10 gentle=10 waitrule=1`), none without. Right. In the low battery group (`glb*`) write down the charge from the warning to the touch and compare it with 790 mAh (F4).

**The diff of `run_fwd.py`:** new arguments, the landing by hand (longer time limit, moves the switch, disarms 1.5 s after the touch) and the pattern that finds the quiet fence. All of it is used only by flights in the list or by new flights.

**36 control flights or the full round? 36 are enough**, given the scan above, and once F2 is written. On their own they would prove little: a change in 8 % of the flights could stay unseen (95 %). They are every 17th flight, picked by a rule and not by hand, and their arguments, mass and balance point are equal to the originals (checked). The full round is needed only if a control flight fails the rule of F2.

**Is the swap right?** Yes for the 45 flights where only a script or the pilot rule changed. For the 12 first flights (9 with wind) it is a change of the limit, not a cure. That is allowed, but it has to be shown (F8).

**Ten flights are in the list twice** (same arguments): `ab1_1_calm` / `b1_p_calm`, `ab2_1_calm` / `b1_cg27_calm`, three `c_gps` / `ghd15_*_s1`, five `c_gpsc` / `gcr2_*`. Keep them: they show how much two equal flights differ, which F2 needs. Count them once in "x of N".

**What I would add (about 12 flights)**

1. A fix that is gone for 2 to 4 s **in cruise** and comes back, three flights. Today it only comes back in a hover (`gba`). This is the likely false alarm.
2. The three other flights with a poor GPS signal and a transition or a way home, `gr_tr_a20`, `gr_hd_a20`, `gr_lb`. They are the only kind of FN7 flight where part 6 could speak up by mistake. One of 18 is in the list.
3. The hover chosen 3.8 to 3.95 s after CRUISE at 24.0 mm, two flights: last moment in which the script acts.
4. If F1 is not wanted as a guard: three normal flights with `P:Q_TAILSIT_ANG_VT=75`, to put a price on a value that stays.

`final_supplement.py` is sound: it changes the round name and the fingerprint check, no rule. Note that "Complete" looks for the end line in the log of FN7 only (`final_t353.py`, `end = finished(open(lp[0]...))`). `judge_b.sh` checks the log of the supplement itself, so use that script and not the Python file alone.

## Validators

- `python -I tools/ledger_audit.py`: "126 requirements, 418 tasks, ... 0 errors".
- `run_all.py`, the CAD gates and every simulator: not run, forbidden in the brief.
- Lua tests and Python tests: results above.

## Not checked

- `A/cad/`, `A/sitl/` beyond the files named, the full texts of the card and the report.
- The nine `go` flights of the first T428 set. The tip-over model was not run again; I read its result files.
- The tests of older rounds (`test_t353` to `test_t421`) were not run.

## Process (docs/reference/agent-standard/LOCAL.md)

- Rows T-426 to T-432 exist, one owner each. No `plans/agent-log.jsonl` in this repo: launches and models N/A.
- Good: rules stand before the flights in T-426, T-427 and T-428, changes of plan are named as such.
- The texts of items 3, 5 and 6 changed at 13:35, during this review, with the result of the third set. I judged the new form.
- Miss: T-430 has a list but no written rule (F2).
- Miss: the ledger row T-427 still says "0 of 40 fall, 11 of 40 over the line"; `prep/report360.md:213` still counts 4 of 80, now 5 of 120.

## Could it be simpler

- `entry.lua` now has two angles, two times, a give-back angle and a give-back time for one event. One value (60) for all 4 s missed the line by 0.05 s in one trial flight. If a real break-off shows more room, go back to one number.
- The present `entry_t426a` to `e`, `d60`, `d75` and `landing_t393` to `v8t` lie next to the files that fly (`A/sitl/lua/`). Move them to a folder of their own, so that nobody copies the wrong one to the SD card.
