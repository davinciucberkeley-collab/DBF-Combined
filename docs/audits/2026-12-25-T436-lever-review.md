# Check of the lever table, TP-11 and the propeller rules (T-436)

Fresh reviewer, 2026-12-25. I took no part in the work. `A/` = `redesign/qp/A/`, `T352/` = `A/mechanism/out/T352_tip/`, SB and SC = the two mode levers. EST = estimate, CALC = worked out here. Line numbers are from 25 December, evening.

**Verdict: NOT PASS. 3 blocking, 7 major, 6 minor.** The new script does what D-312 says, and the simulated landings hold. The faults are in the instructions around it: the stall test has the propellers fitted on a live aircraft, and in two states SB up ("home") starts forward flight out of a hover. All three blocking points can be closed with text.

## 1. Lever walk

Read from `A/sitl/lua/entry.lua`, `landing.lua` and `A/A.param:381-389`. Every row marked * I also ran with the unchanged scripts against the stand-in of `A/sitl/lua_test_entry.lua` and `lua_test_landing_gps.lua` (own cases, not kept in the repo).

| Movement | Places passed and mode | Judgement |
|---|---|---|
| Pre-flight: SC up + SB down, SC middle, SB middle | 1 QSTABILIZE, 2 FBWA (disarmed), 6 QLOITER | right |
| Lift-off, both in the middle | 6 QLOITER | right |
| Transition, SC down | 6 to 3: QSTABILIZE, FBWA, CRUISE by the script; not ready: QLOITER | right |
| Break-off, SC middle, SB in the middle | 6 QLOITER | right |
| Break-off, SC middle, SB down * | 2 QLOITER | right |
| Break-off, SC too far (up) | SB middle: QHOVER. **SB down: QSTABILIZE** | F7 |
| The script has already gone to the hover, SB down, SC middle * | 2 is **QLAND** after 1 s | F7 |
| Landing, SB down * | 2 QLAND | right |
| Go-around, SB middle; too far (up) * | 6 QLOITER; 5 home as a hover | right |
| SB up in a landing that began by itself out of forward flight * | **5 RTL with `Q_RTL_MODE` 2** | **F3, blocking** |
| GPS lost in a landing: SB middle, SC up | 6 becomes QHOVER at once, 4 QHOVER | right |
| The same in the other order: SC up first * | **1 QSTABILIZE** | F7 |
| `entry.lua` never loaded, or stopped by an error | 2 and 3 QLOITER, SB up home as a hover | right |
| Scripting stopped from outside, no error * | 2 and 3 keep their last value: **2 QLAND** in a hover, 3 CRUISE after a flight | F5 |
| `landing.lua` stopped by an error, SB up * | **5 RTL with `Q_RTL_MODE` 2** | **F2, blocking** |
| Stall test, right order * | 2 FBWA, 3 CRUISE, 2 QLOITER, then QLAND | right |
| Stall test, SC middle before SB down * | 6 QLOITER; SB down after 1 s: QLAND from 80 m | safe, the flight is over |
| Stall test, SB down early, break-off in the lap * | 2 **FBWA**, no hover | F4 |
| Stall test, given up, landed, new take-off without a restart * | position 2 in forward flight is **still FBWA**, the airspeed guard still off | F4 |

## 2. Findings

### Blocking

**F1. TP-11 cannot be set up without fitting propellers on a live aircraft.** `A/TEST-PLAN-O4B.md:226`: "Settings, **props off**. Plug in the flight pack first ... reboot **without unplugging the pack**." The flags hold for that one start (`entry.lua:119`, `landing.lua:188` write the 0 back). So the propellers have to go on with the pack plugged in. That is against `A/TEST-PLAN-O4B.md:88` (no hand nearer than 0.3 m) and `A/flight/PREFLIGHT-A.md:36` (pack unplugged: fit props). Whoever unplugs instead loses both flags without a word.
**Closes it:** set both to 1 with the propellers off and do not reboot; unplug; pre-flight part C; plug in (part D). This start is the test start: read the two texts there.

**F2. The card sends the pilot home with SB up when `landing.lua` has stopped. That is forward flight out of a hover.** `A/flight/FLIGHT-CARD-A.md:117`: "**Any** script message with STOPPED or 'Script error' ... Land with SB up (home and down)." After an error `landing.lua:184` sets `Q_RTL_MODE` 2 and `Q_OPTIONS` 262400 (stand-in: confirmed). RTL out of a hover then flies forward: `T393_hv_now_0` and `_20`, modes QHOVER, RTL, 453 and 494 m from home. `entry.lua:101` refuses CRUISE and FBWA, not RTL. Row 115 says it right for the same message (SB down), so the card has two opposite orders.
**Closes it:** row 117 for `entry.lua` and `spin_cap.lua` only; for `landing.lua` row 115, plus "never SB up". If both have stopped: QLOITER, fly back, land by hand in QHOVER.

**F3. SB up during a low-battery landing starts a second transition on an empty pack.** `FLIGHT-CARD-A.md:46`: "Come home and land there: SB up. In a hover it comes at 2 m/s." That holds only when a pilot's hover mode (17 to 19) came before. After a failsafe landing straight out of forward flight, `landing.lua:121` keeps "not from a hover": `Q_RTL_MODE` stays 2 for the whole landing (stand-in: 16 s later at 20 m). Far from home the aircraft then flies forward (see part 9). `landing.lua:29` describes this fall: `T352_Ylap270`, all motors 0.92 to 0.98, down from 50 to 27 m. Then it was the fence; that way is closed, the lever is open. Same state after "AIRSPEED WRONG" out of RTL.
**Closes it:** on the card, rows 46, 109 and 114: "A landing that began by itself: SB up is forbidden. If it must be moved: SC to the middle, then SB down." Better later: `landing.lua:121` also counts QLAND as a hover; that needs a check in the simulator.

### Major

**F4. In the stall test the break-off that everybody knows by heart does nothing.** `FLIGHT-CARD-A.md:99`: "Something wrong in forward flight: SC to the middle." In steps 4 and 5 of TP-11 SC is already there and the mode is FBWA. The only way to the hover is SB to the middle, with the throttle stick back in the middle first (it is at idle). Step 7 names it for another case only. The sentence on card line 43, "a hover wherever SB stands", is wrong for this whole flight. A test given up before the stall stays armed until the next restart; at the next arming only `landing.lua` says so, `entry.lua` does not.
**Closes it:** two lines in TP-11: "Break off in steps 4 to 6: throttle stick to the middle, SB to the middle" and "No stall flown: restart before the next flight. SB stays in the middle until step 4."

**F5. Bench step 4b fails a good aircraft.** `TEST-PLAN-O4B.md:62`: "Scripting stopped: both QLOITER." Stopping from the ground is no error; the parameters stay as they were (`landing.lua:51-52` says the same). After 1 s armed in QLOITER position 2 is 20: SB down gives QLAND (stand-in: confirmed). This is new with D-312. Also "Disarmed: the table": SC down shows QLOITER, not "forward flight".
**Closes it:** "Scripting stopped: SB down is still QLAND, SC down is QLOITER"; "disarmed: SC down reads QLOITER"; the same in `docs/audits/2026-12-25-T435-landing-lever-stall-test.md:26` ("stopped by an error" is right, "stopped" is not).

**F6. TP-11 is not the procedure that was flown.** In all 15 flights the pilot first moves the throttle stick **up** to 1750 us (three quarters), then moves the lever, then goes to idle in 3 s (`A/sitl/run_fwd.py:369`, `:373`, `stallfrom` 1750). `TEST-PLAN-O4B.md:228` has no such step, and the card keeps the stick centred (1500). Lowest height, time to the stall and reading accuracy belong to the other stick movement.
**Closes it:** add "throttle stick to three quarters, then the lever" (it does nothing in CRUISE), or fly the version from the middle once.

**F7. Three sentences on the card hold only with SB in the middle.**
- `:43` "It gives a hover wherever SB stands, except SB up": not when the script has already gone to the hover (guard, refused change). Then position 2 is the landing after 1 s.
- `:120` "Without GPS: SC up (QHOVER)": with SB down, that is in every landing, SC up is QSTABILIZE.
- `:49` "SB already down when you come back to the hover does nothing": the same exception. The first second of a hover is not mentioned: SB down in it does nothing, also not later.

**Closes it:** one rule instead of three exceptions: "SB stands in the middle. Down only in a hover, to land. Before SC goes up: SB to the middle." Row 120 as row 118.

**F8. The accuracy of the TP-11 reading is stated for a window the plan does not use, and two flights are left out.** `TEST-PLAN-O4B.md:235`, `T435-landing-lever-stall-test.md:57`.
- The plan reads "between idle and the recovery". `T352/stall435.py` reads from the lever on. The weak wing has its peak at 2.3 to 2.5 s, motors still at 0.16 to 0.28. Read from idle on it comes out about 4 % too low, not "at most 0.4 % too high".
- Low drag was flown only in the first version: `T435_st_w54_lo` +5.6 %, `T435_st_w54_lo_w` **+8.6 %**. Neither page names them. "Errs on the careful side" holds only for the window from idle (both then -3 %).
- The plan counts a run only when the lift passed its peak before the recovery. In 4 of the 15 flights it did not: `T435v_w75_fwd`, `_w86_hi`, `_w86_hi_w0_s3`, `_w86_fwd`.
- Speed, mass and acceleration are the true ones of the simulation. Nothing says so.

The comparison itself is fair: same mass, area, air density; the factor 0.96 is right at the peak of the weak wing (0.960) and 0.971 and 0.978 for the stronger ones.
**Closes it:** read from idle on in `stall435.py`, give the numbers again with the low-drag flights, say that about one run in four does not count.

**F9. Step 7 cannot be flown.** `TEST-PLAN-O4B.md:74`: "QLAND out of forward flight: five". Position 2 in forward flight is QLOITER, and nothing can send a mode command in flight: `A.param:353-354` sets up the receiver only, and the BOM has no telemetry radio. This is the hand-over of every low-battery landing.
**Closes it:** say how (for example `BATT_LOW_MAH` set so that the warning comes on the upwind leg over the middle of the field), or test QLOITER and then SB down, and say that the direct one stays simulated.

**F10. Two propeller rules contradict the tests they are for.** `TEST-PLAN-O4B.md:88`: never "a cord" nearer than 0.3 m to a disc with the pack plugged in. TP-21 (`:189`) and the tether hang the aircraft from its nose: that cord passes 0.16 m from all four discs (motor at 0.228 / 0.156 m, radius 0.114 m, CALC). When the motors carry the weight it goes slack. And `:85` puts a hand on the pack plug of the stand, `:83` everybody 2 m behind it.
**Closes it:** for the hanging cord its own line: how it is kept straight above the nose (a stiff tube over the last 0.5 m, or a bridle outside the discs). For the stand: throttle on the WM150 to zero is the first stop; the pack lies 2 m behind and out of the plane, or a pull cord on the plug.

### Minor

- **F11.** `T435-landing-lever-stall-test.md:38`: "side speed 0.59 m/s along the span (0.9)". 0.59 is the total. From belly to back it is **0.46 against 0.5**, along the span 0.36 (`T435_land_gps`). That flight lands by hand in QHOVER, so 47 landings are by the lever and 1 by hand, not "48 of 48" (`:7`; D-312 row).
- **F12.** `T435-...:43` and the D-312 row: "no FN7b flight used" position 2 in the air. Three did, in FBWA: `FN7_roll100`, `_roll100_high`, `_roll125` (the roll-rate flights of A-P11). The results stay valid, but the position can no longer be reached in flight.
- **F13.** What the weaker wing means for the results stands only on the T-435 page. The turn lines 1.21 and 1.13 are worked out with 0.75. Against the wing that was flown (0.537) they are 1.02 and 0.96 (CALC). The angle line of 12.3 deg is for straight elevons; trimmed, the peak is at 11.5 deg, and `FN7_RQ4s2` was at 12.1. **Closes it:** one sentence at A-P6 (`A/REQUIREMENTS-A.md:38`) and in the note of `CL-A-STALL-PRED`: the simulation is no evidence for 0.75.
- **F14.** `T435-...:74`: "carries 0.75 with straight elevons". The peak is 0.726 (the judging script says so too). `:66`: "24 m, 4.4 s": no flight on disk shows it; the lowest kept are 31.8 and 38.0 m (`T435u_w54_w0_s3_q50`, `_hi_q50`). The table of dropped variants names no flights.
- **F15.** `TEST-PLAN-O4B.md:233`, `T435-...:60`: "After it every line holds again." Pitch use stays over 0.60 for 0.7 to 2.7 s and the angle of attack over its line for 1.4 to 3.2 s after the stick is let go, so through the whole recovery. Say "from the change to the hover on".
- **F16.** No file says how the radio makes six positions out of two levers, nor which switches are arm and kill. `A.param:380-396` has only the channels (6, 5, 9). Goggles are not on the pre-flight list. **Closes it:** a small table (nine places, pulse for channel 6: 1165, 1295, 1425, 1555, 1685, 1815 us; levers for arm and kill), one goggles line in `PREFLIGHT-A.md` part D.

## 3. G1 to G19

| Closed | Closed, with a new finding |
|---|---|
| G3, G5, G6, G7, G8 (17.5 + 15 + 64.2 + 40 = 136.7 s), G11, G12, G13, G14, G15, G16 (2.23 / 0.87 = 2.56), G17, G18, G19 | G1 (F3, F7), G2 (F10), G4 (F16), G9 (F9), **G10: open until F1, F4 and F6 are closed** |

## 4. Numbers worked out again

| Claim | Result |
|---|---|
| 55 flights other than stall flights | all lines kept except 6, all named on the page: 3 slips do not finish the change, 3 RTL on the ground have the elevons at the stop for 1.5 s. Motors there 0.10, the aircraft stays down |
| Laps 1.239 and 1.161, break-offs 1.144, motor 0.30 s | equal |
| 15 stall flights: lowest 51.3 m, lost 27.7 m, highest 81.7 m, farthest 166 m, -6.6 to +0.4 % | equal (window: F8). About 1,190 to 1,310 mAh used |
| 29 of the first version, 0.5 s | all recovered and landed; -6.4 % at 0.75 equal |
| Way straight to the hover 49 m, from 80 m | 48.5 m, equal |
| "`entry.lua` differs only in position 2" | **true**: the changed code lines are the constant QLAND, `LAND_MS`, `STALL`, `hover0`, the two lines for position 2 and the start message. `landing.lua` differs from round FN7b in one comment line |
| 0.747 at 1.981 kg, 0.769 at +3 % | 0.7466 and 0.7690, right; 0.750 at 1.99 and 0.761 at 2.02 kg agree with the card |
| 0.54 trimmed, elevons -8.5 deg, 16.3 m/s, 21.2 m/s, 1.13 x | 0.537, -8.53, 16.3, 21.2, 1.13: right |
| Heights: start 50 m, change ends at 78 to 80 m, highest 82 m | agrees with A-P3 (100 m), the fence (110 m) and the 30 m of the script |

## 5. Validators

| Check | Result |
|---|---|
| `python -I tools/ledger_audit.py` | 126 requirements, 422 tasks, 0 errors |
| `python -B A/mechanism/out/T353_table/test_entry_run.py` | 3 tests, OK |
| `stall435.py`, `results_t353.py` (name `T436chk`, file deleted) | run, see part 4 |
| `run_all.py`, `refresh.py`, `gen_params_a.py`, 3-D gates, simulations | not run, forbidden by the brief |

## 6. Scorecard

| Criterion | Result | Reason |
|---|---|---|
| A-P19 (kill, radio loss, failsafes) | FAIL | F2, F3: the lever for "home" is unsafe in two failsafe states |
| A-P6 (stall, TP-11) | FAIL | F1, F4, F6: not flyable as written |
| A-P9 (landing) | PASS | 48 of 48 inside the lines, worst 0.46 against 0.5 |
| A-P3, A-P24 (height, fence) | PASS | 82 m, 183 m |
| A-P20 (motor test, propeller rules) | FAIL | F10 |
| CLAUDE.md, every number has a source | FAIL | F8, F11, F12, F14 |

## 7. Process

`docs/reference/agent-standard/LOCAL.md` applies. There is no `plans/agent-log.jsonl` here, so agents, models and steps cannot be checked: N/A. The reviewer is new (ledger row T-436). Process miss: the new test cases of `entry.lua` cover the right order of the levers and an error in the script, not the script being stopped from outside and not SB up; `landing.lua` has no test for `Q_RTL_MODE` at all.

## 8. Could it be simpler (not blocking)

- One rule, "SB in the middle except to land", replaces three exceptions on the card (F7).
- The break-off rule stands word for word on the card (`:79`) and in the test plan (`:266`). One place is enough.
- `SCR_USER1` and `SCR_USER2` are always set together. One parameter for both scripts would leave one thing less to forget.

## 9. Not checked

- What ArduPlane does with RTL closer than 75 m and lower than 50 m: the source is not on this computer. F2 and F3 rest on the flights named there.
- What changed in `A.param` and `params-A.json` between round FN7b and T435: no old copy on disk. The page does not say that these two files changed as well.
- The lever names and the mixing on the real radio.
- `A/TEST-PLAN-O4B.md` was edited while I worked (line 233, "two" to "three strengths of wing"). I read lines 78 to 90, 189 and 219 to 237 again afterwards; nothing above changed.

**Verdict: NOT PASS. 3 blocking (F1 to F3), 7 major (F4 to F10), 6 minor (F11 to F16).** No simulation has to be flown again for the blocking ones.
