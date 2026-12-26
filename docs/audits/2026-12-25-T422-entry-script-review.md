# T-422: review of the entry script before the last round

Reviewer (fresh, no part in T-421), 2026-12-25, 01:01 to 01:25. `A/` = `redesign/qp/A/`, `src/` = ArduPlane 4.7.3 source copy in `scratchpad/`. EST = estimate, CALC = calculated in the plant model. `entry.lua` reviewed: md5 `8b528647` (01:16, GAIN 1.51). It was changed twice during the review, in the header and `GAIN` only; the program lines 34 to 86 are those I read at 01:02.

## Verdict

**One finding blocks the start of the round: E1.** It is one line in `entry.lua`. It cannot wait, because the round takes the fingerprint of `entry.lua` ("files" line of `run_fn7.sh`): a change afterwards makes 4.5 hours of flights evidence for another file.

| | Findings |
|---|---|
| **Blocks the start** | **E1** |
| Does not block, but sits in a file the round fingerprints: cheapest in the same edit | E2, E3, E4, E5, E6 |
| Decide before the start, no file changes | E7 |
| Does not block, can be done while the round flies | E8 to E14 |

Everything else asked for was confirmed: the three claims about the source, the numbers, the plan of 682 flights. **R30 and R31 are accepted and signed below.** The new wording of A-P3 is a looser line in numbers; it is not needed, because 1.30 / 1.37 / 1.44 also keeps the old +-5 %.

## Findings

| Id | Severity | What | Evidence | What to change |
|---|---|---|---|---|
| **E1** | **blocker** | **A pause of about 0.1 s in the script gives a forward transition at hover thrust.** Line 62 puts the hover value back 1.1 s after the switch, whatever the mode is, and it stands before line 67, which starts the nose-down phase at 1.0 s. If no pass of the script falls between 1.0 and 1.1 s, the next pass first lowers the value (still in QSTABILIZE) and then switches to FBWA. If one pass of the main loop falls between the two (likely, because the mode change waits for that loop; not certain), the "last throttle" is the hover throttle. | `entry.lua:62` and `:67`. The next pass is only scheduled at start + 20 ms (`src/lua_scripts.cpp`, `next_run_ms`); nothing guarantees it. Thrust in that case, CALC with the model of `look421.py` at 15.65 V: **1.00 to 1.03 x weight** at 1.85, 1.981 and 2.02 kg. The lowest thrust ever flown here is 1.22, and it stalled in 8 of 9 (19.5 deg). It has not happened in the simulator: every flight there reached the asked thrust. How often a pause of that length comes at that moment on the board is not known, probably rarely; the result is what the script exists to prevent | Tie the lowering to the nose-down phase, not to the clock of the switch. Line 62: `if raised and (not t0 or (now_in == FBWA and now - raised >= RAISE_MS)) then lower() end`. Line 67: add `raised = now` next to `now_in = FBWA`. This also covers a disarm in the middle. Unit test for the order. Then fly: 2 with a 120 ms pause forced at 980 ms, and 4 normal (1.30, 1.37, 1.44, still air) that must repeat the old numbers |
| E2 | major | **Mode switch one position the wrong way in the climb second: nobody refuses it.** Position 2 (FBWA) is next to position 3. In that second the script only calls `stop()` and stays out. The aircraft goes into the nose-down phase after a shorter climb and is left in FBWA at half throttle after the hand-over. A pilot who turns the switch too far and rests there over 0.2 s gets this. | `entry.lua:65-66`: the answer QLOITER is given only if `now_in == FBWA`; line 73 is not reached while `t0` is set, and one pass later `was` is already FBWA. Debounce 200 ms: `src/RC_Channel.cpp:64`. The end is that of `T421_hard2000_*` (0.55 s at 0.85, up to 0.3 s at full, 4 of 4 miss); a climb under 1 s gives 12.7 to 17.9 deg (page, 23:11). Header line 8 and D-307 claim that it is refused | Line 66: also when `now_in == QSTAB and (m == FBWA or m == CRUISE)`. Leave RTL alone there: it is the way home as a hover. 2 flights |
| E3 | major | **"No script, no forward flight" is not true for position 2.** `FLTMODE2` is still FBWA. Without the script, or after it has stopped, position 2 out of a hover starts a forward transition at hover thrust. Only `entry.lua:73` prevents it. | `A.param:382`; page section 2 | Either `FLTMODE2` 19 and let the script set 5 in forward flight, as with position 3 (before the round, `A.param` is fingerprinted), or say it on the card, in `A.param` and on the page: "position 2 never out of a hover" |
| E4 | major | **A script that dies with the value raised switches off the ground protection of `landing.lua` for the rest of the flight, silently.** `Q_M_THST_HOVER` stays at 0.47 to 0.54. `landing.lua` works only from 0.30 to 0.43. | `landing.lua` `ground()`, `HOV_MAX` 0.43. Flights: `T421_hard40_mid` and `T421_hard500_high` have no message "on the ground"; `T421_hard2000_mid` and `T421_zcalm` have it. All landed upright, in 2.0 m/s of wind. The page says only "all kept". Position 1 (QSTABILIZE) then also climbs at 1.37 x weight with the stick centred | `landing.lua`: take the hover value once at the start (it is already read as `hv`, line 165) instead of at every pass. If not: write it on the card, "after a script error: QLOITER only, land in 2 m/s or less, restart before the next flight" |
| E5 | minor | **READY does not expire.** Once given, it survives gusts, a flight in QSTABILIZE, a lost position and a stick that is not centred. The reading is then old; only pack and height are checked live. | `entry.lua:47` and `:51` (`slot == QSTAB and ""`). CALC: from 16.6 to 15.65 V the hover throttle moves up to 5 %, so 1.37 can become about 1.30, the edge | Take it away when the hover has not been steady for 10 s, when there is no position, and in every mode other than QHOVER, QLOITER and the entry itself |
| E6 | minor | (a) No dead band at the lines for pack, height and hover throttle: near a line READY / NOT READY can change every 20 ms and fill the message list. (b) READY also comes after "AIRSPEED WRONG", when the guard of `landing.lua` is off for the rest of the flight; only the card forbids a second transition. (c) If the pilot reaches position 3 out of another mode than QHOVER or QLOITER, the aircraft hovers in QSTABILIZE and nothing is said. (d) Between reading the mode (line 61) and setting it (67, 68) a switch-back by the pilot can be overwritten; under 1 ms, twice per flight | `entry.lua:52-56`, `:70-74`; `T421_hov0.300`, `hov0.400` show the change within 1 s | (a) 0.1 V and 2 m of dead band. (b) No READY while `ARSPD_USE` is 0. (c) One message. (d) In the FBWA phase also stop when `third()` is false |
| E7 | major, a decision | **The round will probably not come out clean, and what that means is not written down.** The miss in a turn (`T421_u44_m2_a340_s5`, 1.129, line 1.13) is not from the entry. The same line meets 201 flights with laps at 2.02 kg in the round. | Recomputed from the logs: 1 of 68 under 1.13, median 1.164. At that rate about 3 misses are to be expected, and the chance of none is about 5 % (EST; the other flights differ in wind and drag) | Before the start write in the page what a miss there does: lower the mass limit, fly the first turn flatter, or accept with a number. Not after seeing the result |
| E8 | major | **The part of the script that moves the thrust is never tried on the bench.** Step 4b only shows that position 3 does nothing. The first time the board raises the value, changes three modes and puts it back is in the air. E1 can only be judged on the board. | `prep/patch421.py`, steps 4b to 4e | New step, **props off, aircraft held by hand**: a bench copy of the script with `H_MIN` -5 and `BAND` 9. READY, position 3, after 1 s tilt the nose down. Pass: QSTABILIZE, FBWA after 1.00 to 1.05 s, CRUISE under 21 deg; `Q_M_THST_HOVER`, `Q_THROTTLE_EXPO` and `FLTMODE3` read their old values in QLOITER. Read the longest pause between two passes from the log. Then put the flight copy back and check its md5 |
| E9 | major | **Step 4b leaves all three scripts stopped.** "Stop scripting" also stops `landing.lua` and `spin_cap.lua`. No restart is asked for. | `prep/patch421.py`, step 4b; `src/AP_Scripting.cpp:282-301` | Add: "Restart the autopilot. All three 'loaded' messages are back." Add position 2 to the step: it goes to QLOITER with the script (armed, props off) |
| E10 | major | **Two texts on the card no longer fit.** (a) "Airspeed at the end of the transition, before CRUISE: between 12 and 17 m/s, anything else QLOITER": the script goes to CRUISE by itself 0 to 0.1 s before the hand-over, so there is no "before". (b) "the throttle stick too (it still stands where the transition left it...)": the stick is centred now. | `prep/doc390.py:22` and `:36`; `patch421.py` was run in a copy: all its replacements match, these two stay | (a) "In the first second after 'Transition FW done'". (b) Delete the bracket |
| E11 | minor | Step 4e says "correct `GAIN`" and not how. Step 4d does not say which log field. Break-off: the switch passes RTL (position 5) on the way to 6; resting there over 0.2 s starts the way home. | `patch421.py` | 0.1 m/s of climb = 0.014 x weight = 0.020 in `GAIN` (7.14 m/s and 1.443, page and `run_fwd.py:85`). Name the fields. "Turn straight through to position 6" |
| E12 | minor | Page section 2 still has the old lines: pack "15.45 V", script "15.25". The script has 15.45, that is a pack of 15.6 V. | page line 29; `entry.lua` `V_MIN` | Correct |
| E13 | minor | "In QSTABILIZE a centred stick gives exactly `Q_M_THST_HOVER`": it is 48 %, not 50 % (`RC3_DZ` 30, whole percent). Right to 0.01 % only because the script sets the expo to 1; with the 0.2 of `A.param` it is 3.2 % less. | `src/RC_Channel.cpp:386`, `src/AP_Math.cpp:134`; recomputed | Header line 11: "with the expo of 1 to 0.01 %" |
| E14 | minor | R31 says the refused flight "is judged as a hover". It is judged as a **miss** ("hand-over completed" 0), which is right. | `results_t353.py:93`, `:98`; `test_t421.py` class `Refused` | Correct the row |

## 1. Ways to a bad state, one by one

| Case | Result | Where |
|---|---|---|
| Values not put back, script alive | Only E1 (too early). Break-off, timeout, error and failsafe all call `lower()` | 36 to 38, 62, 65, 81 |
| Values not put back, script dead | Stays until the restart, RAM only. Flown (`hard*`). E4 | `src/lua_scripts.cpp:63-71`: after the time limit every further step throws again, so `pcall` cannot clean up. The page is right |
| Mode loops | None found. A refused mode gives one change to QLOITER; `was` is set in the same pass | 73, 76 |
| Position 3 at boot or at arming | QLOITER from `A.param`; while disarmed the script writes QLOITER. The mode changes only when the switch moves, so READY alone starts nothing | 63, 70; `src/RC_Channel.cpp:640-653` |
| Restart of the autopilot in the air | Stored values: position 3 is QLOITER. Out of cruise that is a change back to hover (was: CRUISE). Not flown | `A.param:384` |
| Restart of scripting in the air | In hover and cruise clean. Within 1.1 s after the switch the raised value is taken as the stored one: over 0.45 the script ends itself, under 0.45 the 12 % line refuses. No transition, but the value stays wrong, as in E4 | 30, 84, 52 |
| Disarm in the middle | Permission gone; the value goes back by the clock (with the E1 fix: at once) | 62, 63 |
| Second transition in one flight | New steady hover and new reading: `slot` is CRUISE or QLOITER, so line 47 clears it. Right by reading, **not flown** | 38, 47, 57 |
| Two scripts in the same moment | Safe. The scripts run one after the other in one thread. `landing.lua` first: `entry.lua` sees another mode and stops. `entry.lua` first: `landing.lua` acts on CRUISE. No parameter is written by two scripts. `landing.lua` reads the hover value only in QLAND / QRTL after 3 s of calm, when it is back | bindings: `scheduler-semaphore` |
| Radio lost in the climb second | QLAND by ArduPlane. If the radio comes back within 5 s, ArduPlane restores QSTABILIZE, not QLOITER. Not flown | `src/events.cpp:41-56`, `rc_failsafe_short_off_event` |

**Lua calls:** all 12 exist in `bindings.desc` of 4.7.3 with the types the script expects. `get_velocity_NED`, `get_pwm` and `param:get` can return nil and are tested (`param:get` with a default). `get_relative_position_D_home`, `voltage_resting_estimate`, `get_pitch_rad` and `motors:get_throttle` always give a number.

## 2. The three claims about the source

| Claim | Verdict | Source |
|---|---|---|
| Nose-down phase: larger of hover throttle and last throttle, stick not read, result is kept | **True** | `src/tailsitter.cpp`, `ANGLE_WAIT_FW`; `src/AC_AttitudeControl_Multi.cpp:349-351`. `Q_A_ANGLE_BOOST` 0 in `A.param`, so nothing is added for the lean |
| QSTABILIZE, centred stick: hover throttle | **True with the expo of 1** (E13). 1400 to 1600 us: -1.4 to +0.4 %, fits `T421_stk*` | `src/quadplane.cpp`, `get_pilot_throttle` |
| Radio lost in FBWA: CIRCLE at the height of that moment | **True.** `FS_SHORT_ACTN` 0 gives CIRCLE, `next_WP_loc = current_loc`; after 5 s RTL. In the logs CIRCLE comes 1.1 to 1.2 s after the loss | `src/events.cpp`, `src/mode_circle.cpp` |

## 3. Numbers recomputed from the logs

| Number | Page | Mine |
|---|---|---|
| Exactness, 18 flights | -1.0 to +1.3 %, mean +0.2, scatter 0.7 | -1.0 to +1.3 %, +0.23, 0.70 |
| The same at 15.65 V, warm motors, 1.28 to 1.48 | not given | -0.9 to +1.1 %, 63 flights |
| Window at 15.65 V, 9 each: 1.28 / 1.42 / 1.44 / 1.46 / 1.48 | 3 / 0 / 0 / 0 / 2 miss | the same; angle 13.6 / 9.7 / 9.8 / 9.9 / 9.8 deg, motor 0.15 / 0 / 0.05 / 0.45 / 1.50 s |
| Edge 1.30, 18 flights | 9.4 deg, 1.08, 0.15 s, 0 miss | the same |
| Edge 1.44, 18 flights | 10.1 deg, 1.11, 0.25 s, 1 miss in a turn | the same |
| Script dead 2 and 4 s after | 0.55 s at 0.85, 0.1 to 0.3 s at full | the same, 4 of 4 |
| Switch in the moment of READY, old script | 1.332 to 1.340 | the same |
| Break-off after 5 s | 0.50 s at 0.85 | the same, on the line |
| Radio lost 1 and 2 s after, by hand | 16, 8, 5, 5 m | the same |
| Lean after a radio loss | 7.5 to 12.0 deg, 16 flights | the same; the 42 to 58 deg are the nose-down phase itself, as the note says |
| Factor for 1.37 | 1.503 to 1.522 | 1.503 to 1.519 (15.65 and 16.4 V) |

0 misses in 18 flights still allows a true rate of up to 15 % (95 %, one-sided). The upper edge rests on the motor time of 0.25 s against 0.5 s, which is a better argument than the count.

**Not flown and worth naming on the page:** a late script (E1); the switch the wrong way (E2); low battery, fence or lost position during the entry; radio lost in the climb second; a second transition in one flight; a restart in the air. The first two should be flown before the round.

## 4. The new wording of A-P3

**Yes, it is a looser line:** it asks for 4.6 % up and 4.0 % down where 5 % was asked. The reason is sound (no hand in the loop), it was written at 22:41 before the flights that count, and it was not bent when 1.42 missed it by 0.2 %. But 1.0 of the 2.3 % is an estimate until TP-1.

It is not needed. 1.30 / 1.37 = -5.1 % and 1.44 / 1.37 = +5.1 %: **the old line is met.** Keep "+-5 %" as the line and add "and at least twice the setting error" as a second condition. Then nothing is loosened, and the 5 % carries a factor error of up to 1.2 %.

"No miss in 18" for the edge 1.44 was broken by the turn, and the page says so. Taking the edge anyway is justified: the entry thrust ends 22 s before. The miss stays a miss (E7).

## 5. R30 and R31

| Row | Verdict | Reason |
|---|---|---|
| R30 | **ACCEPTED** | Only the group and the header change, and only with `ENT=1`; no older round has it. A flight by hand makes the round "not complete", which is stricter. Does the later start of the lines hide something? Checked on 135 flights: the script is in CRUISE 1.00 to 1.10 s before the mark. In that second the angle is 8.2 deg at most, the lowest speed (0.90 to 0.99 x stall speed) is at the hand-over while the aircraft still speeds up, as with the hand (0.905, 112 flights of T-419), and the height lost from the true top is the judged one to 0.1 m |
| R31 | **ACCEPTED** | One expression, `max(z, i + 1)`. It differs only when the stretch is empty, and there the old line stopped with an error, so no verdict of an older flight can change. Correct the wording (E14) |

Signed: reviewer T-422, 2026-12-25, for

- `results_t353.py` 1638994d5a78ad50b057caf9511c2c05
- `final_t353.py` 056ad74d6ae3bf357efc33c92050f283
- `hover_t353.py` 89af2dafd3813ebc9ee634ac72411cbd

A change of one of these files ends the signature.

## 6. The plan of the round

682 flights, no name twice; `scratchpad/fn7.txt` is identical to my own dry run. 454 have a forward transition. All 454: `entry=script`, `hot=0.97`, pack 15.65 V (452), 16.2 V (1), 16.8 V (1). Asked thrust 1.37 (358), 1.30 (55), 1.44 (41), none without a value. **PASS.** The runner writes the factor for each value into its copy of the script (`run_fwd.py:85`): 1.409, 1.510, 1.611.

## 7. Texts for the pilot

The replacements in `patch421.py` all fit (run in a copy). A student can follow the transition line. Unsafe with props on: nothing in 4b to 4e by itself, 4b says "props off"; the missing restart after 4b (E9) is the one that can reach a flight. Missing: E8, E10, E11.

## Scorecard

| Criterion | Score | Reason |
|---|---|---|
| Validator `tools/ledger_audit.py` | PASS | 126 requirements, 408 tasks, 0 errors |
| Tests `test_t421 test_t414 test_t419` | PASS | 29 tests, 56 s; `test_t421` again after its change at 01:16: 15 tests, OK |
| `run_all.py`, `bom_a.py`, CAD gates | N/A | forbidden by the brief (`run_all.py`); no part or price changed |
| A-P3, window | PASS | 5.1 % to each side |
| CLAUDE.md, flight cases pass against their limits | **FAIL until E1** | the script can fly the transition at 1.00 to 1.03 x weight |
| CLAUDE.md, every number cites its source | PASS | except E12 |
| Rules written before the flights | PASS | times and flight names agree |

**Process.** The standard's agent log is not used in this repo (`LOCAL.md`, hooks not adopted). `run_t421.sh`, the page and the ledger rows T-421 / T-422 exist. The log and the plan of FN7 were created at 01:14, before this review was done; no flight of it was in the air. They have to be written again in any case: the log holds `entry.lua` b647a863, the file is 8b528647 since 01:16, and the start check compares them.

**Simpler, or removable?** Lines 40 and 67 exist because positions 1 and 3 share a mode; E3 with `FLTMODE2` 19 removes the need for line 73's FBWA case. `LONG_MS` has never been reached in a flight. `H_MIN` could go, the card already asks for 35 m, but it costs nothing. Nothing has to be removed before the round.
