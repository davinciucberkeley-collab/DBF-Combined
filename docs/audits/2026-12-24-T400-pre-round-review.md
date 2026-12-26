# T-400: review before the FN6 flight round (2026-12-24)

**Answer: do not start the round yet.** Three things must change first: the landings are set to half the wind the card allows (B1), the fence is still 200 m in the files the round reads (B2), and the script and the runner that the round loads are the old ones (B3). After that, 16 larger points and 12 small ones.

Reviewer: fresh, wrote none of the files. Read only; no flight started, no claim run. A/ = `redesign/qp/A/`, T352 = `A/mechanism/out/T352_tip/`. "Own calculation" and "EST" are marked. State of the files: 15:48 on 2026-12-24.

## 1. Findings

### Blocking

| # | Where | What is wrong | Evidence | Closes it |
|---|---|---|---|---|
| B1 | T352 `env6.sh`, function `f` (`wind=4\|wind=3) a+=("wind=$HW")`) | **98 landing flights run in 2.0 m/s instead of 4 m/s.** The limit for hover and landing on the card is 4 m/s. The rule that lowers the wind for transitions also catches `case=land`. The table then calls them "card" and passes them, with the text "Landings are flown at 4 m/s" | `DRY=1`: 74 land flights in `run_fin5.sh`, 24 in `run_t387.sh`, all `wind=2.0`. Only the 4 gust landings (g8a to d) keep 4 | Leave `case=land` at 4 m/s (read at the hand, so with `prof=1`), and let `final_t353.py` fail a landing flown under 4 m/s |
| B2 | `A/A.param:394`; `A/mechanism/out/T353_table/results_t353.py` LIM; `A/proofs/claims_a1_flight.py:451, 482 to 484` | **The fence is 200 m in the files, 235 m in the decision.** A normal first turn in still air reaches 217 to 222 m (`run_t397.sh` header), so good flights would break the fence. The `bx*` flights take their trigger distance from `A.param` | `FENCE_RADIUS,200`; the farthest-point limit is 200. Claim CL-A-FENCE gives 75 / 2 + 74.8 + 110.2 = 222.5 m (own calculation) and fails at 200. Its text still says leg 120 m and fence 240 m; the 110.2 m run-out is from the old laps | Set 235 in `A.param` and in LIM before the first flight; new run-out from the FN6 flights; correct the claim text and `explain_a.py:366 to 368` |
| B3 | `A/sitl/lua/landing.lua`, `A/sitl/run_fwd.py`, T352 `env6.sh` (calls `run_fwd.py`) | **The round would fly the old script with the old runner.** The installed script has parts 1 to 4 only: no airspeed guard, no climb. The old runner also moves the switch to CRUISE after the guard has gone to hover | md5 `ba6d0ea4` installed, `8166b941` for `landing_v5.lua`. `run_fwd.py` is `run_fwd_t393.py` (`e92d09fd`), the trials used `run_fwd_t396.py` (`6ba78db7`), which has the `t_guard` handling | Install both, write their md5 into the round log, then fly the sensor group first |

### Major

| # | Where | What is wrong | Evidence | Closes it |
|---|---|---|---|---|
| M1 | `landing_v5.lua:35, 64, 113`; `guard400.py`; `guard395b.txt:42` | **Airspeed guard: 2000 ms is good enough for the flights in the list, but the rule leaves dives uncaught and its proof is incomplete.** See section 2 | Section 2 | Section 2 |
| M2 | `landing_v5.lua` header lines 22 to 24, parts 2 and 3 | **In QRTL the lean caps and the climb do nothing.** QRTL is the landing after a radio loss, a breach and a hover sent home. The script still prints "lean cap 3 deg" there | `quadplane.cpp:2214 to 2233` sets its own lean limit (up to 45 deg) every loop; `AC_PosControl.cpp:1163 to 1171` uses it before `Q_P_ANGLE_MAX`. `quadplane.cpp:4236` takes the climb rate in QRTL only during the descent, not while braking. The QRTL landings read all ended upright, but at 2.5 m/s of hand wind or less | Correct the header; fly QRTL landings at 4 m/s; do not claim the cap as the cure for the 1.35 s at full throttle in `T352_cg2157_batL270` |
| M3 | hover group in `run_fin5.sh`, `run_case.py` | **A fence breach in a hover is flown at 2.0 m/s only.** Hover flights are allowed to 4 m/s at the hand, about 6.7 m/s at 35 m | Highest lean on the way home: 34.6 deg at 2.0 m/s, 38.8 deg at 2.5 m/s (`T397_home3_0`, `T397_home3w_0`), limit 40. So 4 m/s very likely misses. (Holding position is covered: `FN5_w7_0`, 7 m/s at the aircraft, 34.6 deg) | Fly it at 3 and 4 m/s from 0 and 180 deg; if it misses, a lower wind limit or a pilot rule |
| M4 | `run_fin5.sh` `rcC` | **Radio loss alone in cruise: one flight, calm, 1.981 kg, middle drag, 70 m high** | `DRY=1` output. The aircraft first circles for 4 s (mode 1), then RTL, then QRTL (`FN5_rcC`) | At least 4 flights: 2.0 m/s from 0 and 180 deg, 2.02 kg, high and low drag, from 45 m |
| M5 | `bx*` flights; 343 m against 350 m | **2 % of room on the farthest point after a breach is not a proof.** It comes from 4 flights, wind from one side only, middle entry thrust only | 341.5 m (low drag, one gust pattern), 335.2 / 342.8 / 331.5 m (high drag). `bx*` has no low drag | Add low drag, wind from 20 and 340 deg, 3 gust patterns. Or make the circle larger: free, and simpler |
| M6 | all four lists | **Parts of the range are never flown together.** High drag in wind: only at entry thrust 1.30, never 1.22 or 1.37. Low drag in wind at 2.02 kg: one flight. Fresh pack (16.8 V): one flight, calm. Low battery with low drag: none | Count over the 477 dry-run lines (section 4) | About 12 flights: high and low drag x 1.22 and 1.37 x wind 0 and 20 deg; fresh pack in wind; low battery with low drag |
| M7 | `st*`, `leg*`, `stcalm*`, `allfs`, `br*`, `bx*`, `rcC` | **Low battery, breach and radio loss start at 65 to 73 m, not at the lap height of 45 m.** From 45 m the low-battery case goes to QLAND at once, with no circle down | No `desc=` in these lines; `T394_lb1.4`: mode 25, then QLAND 0.2 s later. Only `low35` in `run_t386.sh` starts at 45 m | Add `desc=45`, or let `env6.sh` set it for these cases too |
| M8 | sensor group; `final_t353.py` | **The guard's answer out of RTL (QLAND) is not flown, and nothing checks that the guard fired.** `snoff_rtl` fails the tube 20 s after CRUISE; the low battery comes at 42 to 45 s, so the guard fires in CRUISE | `T394_lb1.4` timing; `guard_trip` returns None without a miss | Fail the tube after RTL starts; count a wrong-sensor flight without a trip, or a good one with a trip, as a miss |
| M9 | `results_t353.py` label "30 deg turn"; line 1.21 | **The median line belongs to 30 deg of bank; the card now flies 25 deg.** The same rule gives 1.3 x sqrt(cos 25) = 1.24 | Own calculation at 18.01 m/s true: 1.241 at 1.981 kg, 1.229 at 2.02 kg, so 2.02 kg would miss | Use 1.24, or say in A-P6 why 1.21 is kept |
| M10 | T352 `line395.py`, line 1.13 | **The gust in the line is not the largest of 2 minutes.** 0.63 m/s is 2.5 sigma; about 88 % of 2-minute stretches exceed it. Half exceed 3.0 sigma = 0.76 m/s, which gives a line of 1.15. **Rising warm air on sunny days is not in it at all** | Own calculation (first-order gusts, 2.5 s). Warm air, Lenschow profile ([Eq. 1](https://acp.copernicus.org/articles/23/4045/2023/acp-23-4045-2023.html)): 0.46 x w* at 45 m under a 1,000 m layer, so 0.46 m/s at w* = 1 m/s (assumed) against 0.25. Lowest moments so far 1.146 to 1.149 (`T397_out_up0`, `T397_out_dn_high_s2`, `T397_home3_0`): they pass 1.13 and miss 1.15. On the safe side: the line puts the sharp gust at the slowest moment | Use 1.15, or keep 1.13 and call it "a 2.5 sigma gust". Card: wing-borne flights early, before the sun heats the ground |
| M11 | `A/sitl/a_plant.py:163 to 180` | **The growth with height is right for a neutral day, but the plan flies early in light wind, when the air is often stable and the wind grows more.** The first check aloft is the hover lean on the card | Own estimate (stable-air formula, no source opened): factor at 50 m 2.3 to 2.8 instead of 1.77 | Two or three flights with 2.5 x the hand wind at 50 m; keep the hover-lean check on the card as the real guard |
| M12 | `results_t353.py` stall phases | **The first 3 s after the CRUISE switch are not judged, and they hold the slowest moment.** A turn that never passes 20 deg gives no stall value at all | `T397_lap2_a0_s3`: 14.4 m/s, nose at -10 deg, 8 m lost; 1.03 x the stall speed at 2.02 kg | Report the lowest speed and height lost in this window, with its own line |
| M13 | `claims_a1_flight.py:501 to 503` CL-A-STALL-PRED | **The stall claim passes by 0.5 m/s only because it ignores the error of the sensor**, which every FN6 flight has. Limit 18.5 is the reading; true speed is 18.01 m/s | 1.3 Vs = 17.96 m/s at 1.981 kg (0.05 m/s left) and 18.14 at 2.02 kg (fails). Own calculation | Compare with the true speed, or state the assumption in the claim |
| M14 | `gen_params_a.py`, `A/schedule_a.py`, `spec-amendments.md:4499` | **Two of the user's own numbers changed without him.** The leg went from 120 m (AM-458, D8) to 75 m; no amendment mentions 75 m. The schedule counts 5 flying mornings a week instead of 4, and the requirement text was changed to match | 75 m gives the same lap length only at 18.5 m/s (619.8 m; 599.6 m at 18). With 4 mornings the plan is 7 days late (`schedule_a.py` run, prints only) | One question to Dillon for each |
| M15 | `TEST-PLAN-O4B.md` TP-11 | **The stall test will set off the guard.** A power-off stall sinks faster than 3 m/s at under 17 m/s; the script then takes the sensor away and goes to hover in the middle of the test | Rule in `landing_v5.lua:113`; TP-11 does not mention it and still has 18 m/s and CLmax 0.746 | A switch or parameter that turns the guard off for TP-11, set back afterwards; new TP-11 numbers |
| M16 | all lists | **Take-off and climb in wind are never flown.** The wind starts at 28 m (14 m in landing flights) | `run_fwd_t396.py:85`: the wind starts at 0.8 x the first height. `case=takeoff` exists but is in no list | 3 flights with wind from the ground up |

### Minor

| # | Where | What | Closes it |
|---|---|---|---|
| m1 | `landing_v5.lua` table FORWARD | CIRCLE (mode 1), flown for 4 s after a radio loss, is missing; the timers start again there | Add `[1] = QLAND` |
| m2 | `landing_v5.lua:36 to 37` | "radio or battery already lost" is not always true: RTL also comes from a breach or the pilot. The aircraft then lands where it is, possibly outside the fence | QLOITER if the radio is good, or say it on the card |
| m3 | `landing_v5.lua`, no-position fallback to QHOVER | Never runs: QLOITER can always be entered in the code read. The card promises "QHOVER without GPS" | Test the position in the script, or correct the card |
| m4 | `landing_v5.lua`, `brake()` comment | "keeps the running cap" is false above 8 m/s: the 10 s start again | Correct the comment |
| m5 | flight card | While a cap runs in QLOITER the stick gives 6.7 to 10 deg of lean; 2 m/s of hand wind needs 11 at 36 m (`AC_Loiter.cpp:235 to 242`) | Card: to move away, use QHOVER |
| m6 | flight card | After a trip the throttle stick sets the climb rate | Card: throttle stick to the middle at once |
| m7 | `landing_v5.lua:2` | Points to TEST-PLAN 2.0b, which is not there yet | Install the text with the script |
| m8 | `landing_v5.lua` | Script restarted in QRTL out of a hover: `Q_RTL_MODE` goes back to 2 during the climb | Note in the header |
| m9 | T352 `use393.md` | Places missing from the list, none of which acts here: `quadplane.cpp:4563` (separate-lift aircraft only), Guided (`mode_guided.cpp:126`), speed commands in Auto (`commands_logic.cpp:978`), Autotune (`AP_FW_Controller.cpp:98`) | One more row, so that the list is complete |
| m10 | `env6.sh`, `env.sh` `plan` and `done` | `DRY=1` writes "DONE" lines into the real round log | No logging with `DRY=1` |
| m11 | `claims_a1_flight.py:462` | "6 s of this budget are spare" is 5 s: (8 - 2) m / 1.2 m/s | Correct |
| m12 | `REQUIREMENTS-A.md` A-P6, A-P24, flight card | Old values (18 m/s, 240 m, 120 m); the new texts are ready in `prep/` | Install before the claims are run |

## 2. The airspeed guard (question of 15:40)

**2000 ms is right as a quick fix. A better rule is: sinks faster than 4 m/s for 1.5 s, whatever the airspeed reads, plus: under 30 m in FBWA or CRUISE, go to hover.**

All times include the filter of the reading (0.28 s). "Good" = sensor right, 2.7 % or 6 % high.

| Rule | Longest time a good flight met it | -30 % sensor, `AIRSPEED_MIN` 15 (`T393_lo30_m15`) |
|---|---|---|
| Sink > 3, reading < 17, 1.0 s (old) | 1.07 s: **stops good flights** | 3.0 s, 67 m |
| Sink > 3, reading < 17, 2.0 s (now) | 1.07 s: room x 1.9 | 4.0 s, 61 m |
| Sink > 4, any reading, 1.5 s (proposed) | 0.76 s: room x 2.0 (101 flights) | 4.1 s, 61 m |

- **The claim in the first header was false.** "No flight with a good one stopped" was contradicted by its own file: `guard395b.txt:42` says 16 of 216 normal flights tripped. `T397_lap2_a0_s3` is another. Line 64 now says 1.07 s in 309 flights; that is right for the flights `guard400.py` keeps (next point).
- **`guard400.py` hides three things.** It drops every good-sensor flight that went under 30 m (`T394_en52_*`, `en56_*`: dips of 1.5 to 6.4 s; those aircraft had too little throttle and did hit the ground, so a trip there is right, but it must be said). It stops looking at the end of CRUISE, so RTL is never checked (I checked 107 flights: no dip there). It has no sensor that reads low by 6 % or less, which is allowed on the first flight (I checked: harmless).
- **Hole 1, slow dives.** Six flights sank to 5 m or into the ground without meeting the 2.0 s rule once: `T394_en56_m15`, `_m16`, `_m17`, `en60_m17`, `T393_lo10_m17`, `lo12_m17`. None has a card setting (`THR_MAX` 56 or `AIRSPEED_MIN` 16 / 17), but they show how a weaker motor or more drag would look. The proposed sink rule catches three of them at 2.3 to 3.3 s; a floor of 30 m catches all six, at 12 to 33 s. The lowest of 48 good lap flights was 43.6 m, so the floor does not disturb them. Not checked: the FBWA part before the CRUISE switch.
- **Hole 2, a blocked tube.** Water or an insect can also hold the old pressure. The reading then stays at 18 or more, neither sign fires, and the autopilot slows down to a stall. The header lists water only as a dead tube. A rule without the reading covers this.
- **Hole 3, the edge.** The autopilot leaves its dive at 17.25 m/s (1.15 x 15, `AP_TECS.cpp:649 to 675`), the guard stops counting at 17.0. In between the timer starts again. Use 17.5 if the reading stays in the rule.
- **Room at lap height.** A trip after 2.0 s costs about 12 m and the catch 4 to 11 m more, so from 45 m about 22 m are left (EST). Not flown: a slow failure that starts at 45 m.
- **DEAD rule: no finding.** In 98 flights the slowest true speed when the nose passed 30 deg was 12.3 m/s, against the line of 8.
- `guard400.py` has only 5 wrong-sensor flights at `AIRSPEED_MIN` 15, all calm. Up to 20 % low they do not dive at all; 30 % low does. FN6 adds 10 sensor flights in wind. Before the change, run `guard400.py` for the proposed rule over all flights, including `T395_gd25_m15` (it sank at 3.7 m/s when it tripped, so the 4 m/s line may be late for a sensor 25 % low).

## 3. Rest of the script: sequences tried on paper

| Sequence | Result |
|---|---|
| The 1 m/s climb blocks the landing | No. Ends at 3 m/s, after 10 s, or 1 s after the last call; starts again only on a new mode change above 8 m/s |
| The climb goes over 110 m | Not from the heights on the card: about 11 m gained at most. Only a low-battery landing started above 99 m could pass it |
| Parameters left wrong | On disarm and on a script error all go back. `ARSPD_USE` stays 0 until the reboot, on purpose. After a script that ran too long, the last values stay (header says so) |
| Sign, units, nil checks of the calls | Right, checked against `bindings.desc` and `Plane.cpp:987` |
| Radio loss, breach, then QRTL | Lands, but without the caps (M2) |

## 4. What was checked and agrees

- **Wind:** factors 1.38 / 1.68 / 1.77 at 10 / 35 / 50 m, direction and frame, all `run_fwd` modes. In `T397_lap2_a20_s1` the simulated wind follows the curve within 0.4 m/s from 20 to 65 m. Gusts do not grow with height; that is on the safe side (own calculation with the usual low-height gust formula, no source opened).
- **Stall speed:** 13.8 m/s at 1.981 kg, 1.3 Vs 17.96 m/s. Line 1.124 for the stated gust.
- **`use393.md` (part 4):** searched again in the named source files of ArduPlane, TECS, APM_Control, Airspeed, L1, Landing, Mission and AHRS. No use that acts on this aircraft is missing (m9), and 13.5 and 17.25 m/s are right.
- **Flight settings:** sensor ratios, `THR_MAX` 67 / 71 / 74, bank, leg, gust strength. Masses 1.981 and 2.02 kg and CG 24.0 to 30.35 mm are flown, CG limits at entry thrust 1.30 in most cases.
- **Claims:** cruise need 132.3 s, lap 620 m, radius 74.8 m, hover 136.7 s, CLmax 0.707 and 0.735, throttle rule; every date in `SCHEDULE-A.md`. The old text of A-D2 (`claims_a0_base.py:138`) was corrected while I was reviewing.
- **One looser limit, with a reason given:** CL-A-LEVEL-SPEED 19.2 to 21.6 m/s (only with a faulty sensor, T-390).

Flights in the lists: 254 (`run_fin5.sh`), 64 (`run_fn6x.sh`), 122 (`run_t386.sh`), 37 (`run_t387.sh`), 477 in all.

## 5. Score against the criteria

| Criterion | Score | Reason |
|---|---|---|
| CLAUDE.md: flight cases in the 3-D sims pass against their limits | FAIL | B1: landing limit not flown; B2 |
| REQUIREMENTS-A A-P8 (wind limits) | FAIL | B1, M3 |
| A-P24 (fence, clear circle) | FAIL | B2, M5 |
| A-P6 (stall) | FAIL | M9, M13 |
| A-P13 (loads, speed limits) | PASS | 18.5 and 21.6 m/s are under VD 24 m/s; flutter not looked at |
| CLAUDE.md: every number cites its source, estimates marked | FAIL | M1 header, M10 |
| REVIEW-STYLE.md | N/A | No finished report was in the scope |

## 6. Validators and process

- `python -I tools/ledger_audit.py`: "126 requirements, 381 tasks ...; 0 errors".
- `run_all.py`, the CAD gates and `bom_a.py` were **not run**: the brief forbids it while flights are running. So no claim result is confirmed here.
- There is no scorecard file and no agent log in this repo (`docs/reference/agent-standard/` holds only `LOCAL.md` and `agents-v0.2.md`), so the Process part cannot be scored. The ledger names the conductor for most of T-370 to T-393, with one reviewer (T-385) and one scout (T-391).
- **My own side effect:** `DRY=1` created `A/mechanism/out/T336_sims/sitl_FN6.log` (27 lines, only mine, no FN6 flight existed). I deleted it.

## 7. Not blocking: simpler

- The sink rule without the airspeed needs no filter lag and no `SLOW` line: one test less and it covers more faults.
- Parts 2 and 3 could be left out of QRTL altogether, since they do nothing there.
- `run_t386.sh` and `run_t387.sh` repeat many cases of `run_fin5.sh` with other gust patterns. Dropping some pays for the flights in M3 to M7.

## 8. Not checked

True thrust at the slowest moments (the line assumes 9 N; 4 N gives 1.146). The stable-air estimate against a source. The new texts in `prep/` line by line. Anything flown after 15:48.
