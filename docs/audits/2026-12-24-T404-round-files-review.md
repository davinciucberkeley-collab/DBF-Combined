# T-404: review of the files the FN6 round flies on (2026-12-24)

**Answer: the round can go on. Nothing found needs a change in the files it flies on.** But its table will not come out clean: 7 of the first 47 flights miss a limit already (M1, M4), and more misses can be foreseen (M2, M3, M5). What they mean has to be decided before the table is read, not after. The judging scripts have six holes (M6, M7, m1 to m3, m10); they can be closed while the round flies.

**One decision is urgent, M1:** I advise to leave the script as it is. If you want it changed instead, stop now, because then the script of all 533 flights changes.

| Blocking | Major | Minor | Stop the round? |
|---|---|---|---|
| 0 | 7 | 12 | No |

Reviewer: fresh, wrote none of the files, not the reviewer of T-385 or T-400. Read only; no flight, no claim run and no solver started. A = `redesign/qp/A`, T352 = `A/mechanism/out/T352_tip`, T353 = `A/mechanism/out/T353_table`. "Own calculation" and "EST" are marked. State of the round while I read: 47 of 533 flights finished (group `trans` and part of `window`).

## 1. Findings

### Blocking

None.

### Major

| # | Where | What is wrong | Evidence | Smallest fix |
|---|---|---|---|---|
| M1 | `A/A.param:339, 357, 365, 399`; `A/sitl/lua/landing.lua:29, 115`; T352 `run_fin5.sh:12` (`F`) | **Low battery above 50 m: the circle down crosses the new fence, and the fence sends the aircraft home.** The circle grew from 60 to 75 m and the fence shrank from 240 to 215 m, each for a good reason; together they do not fit. The script switches the fence to "report only" in QLAND and QRTL, not in the circle (mode 25) | **4 of 4 flights so far miss:** `FN6_cg24.0_leg0`, `_leg340`, `cg30.35_leg0`, `_leg340`: 234 to 250 m. Track: warning 117 m out at 71 m, breach 7 to 8 s later, RTL, landing at home. The same flights in FN5 stayed at 191 to 198 m. 6 more of this kind follow (`leg*`). `cg24.0_leg340` also holds a motor over 0.85 for 0.55 s (limit 0.5) in the return. Under 50 m it cannot happen: QLAND comes after 0.2 s. None of the trials before the round had this case | **Leave the script alone; coming home is the better answer.** It needs 617 to 695 mAh of the 790 left. The critical warning comes after 370 mAh, and by then the aircraft is over home (0 to 1 m, 28 to 44 m high). Judge these 10 flights against the 350 m circle; say it in CL-A-FENCE and on the card (line 61: "It does not come home" is wrong above 50 m) |
| M2 | T352 `texts393.py:93, 97`; T353 `final_t353.py:8`; `A/sitl/lua/landing.lua:35, 62` | **"Passes, 6 of 6" is not the honest word for the hover limit of 3.0 m/s.** Six flights under the line do not show that the next ones are. The largest lean comes from gusts on a way home of about 2 minutes, and more flights find larger gusts | Way home of the six `T403_hd2_*`: mean lean 27 to 29 deg, largest 34.6 to 39.0. Own calculation from the 36 pieces of 20 s in them: a flight goes over 40 deg with a chance of 6 to 17 % (EST). FN6 flies this 14 times (`hd10`, `hd45`, `gr_hd`), so **at least one miss is more likely than not** (58 to 93 %, EST) | Decide now what one miss means. Either 2.5 m/s for hover-only flights (6 to 7 deg less lean, own calculation), or write "about 1 flight in 6 to 17 goes over 40 deg; 45 is what the autopilot allows" |
| M3 | T352 `run_t403.sh`, `run_fn6x.sh:17` (`$P2` = 2.02 kg) | **The way home is flown only with the heaviest aircraft, and the heaviest leans least.** Wind pushes the same, weight holds less | Own calculation, tan(lean) = drag / weight: 39.0 deg at 2.02 kg is 39.5 at 1.981 kg, 40.0 at 1.95 and 40.7 at 1.90 kg. `T403_*` and all 14 `hdrift` flights of FN6 use 2.02 kg. So the 2.5 % is about 1.2 % at the predicted mass | Add `hdr` at 1.981 kg (section 5, the one to add first), and name the lightest aircraft the limit is meant for |
| M4 | T353 `results_t353.py:22, 23, 75` | **The two lift coefficient lines cannot show a stall.** They measure the lift the wing gave, not the lift it needed. The wing in the simulator never gives more than 0.75 (`a_aero.py:23, 85, 86`) and less once it has stalled (`:107`). So the reading stops at about 0.757 when the wing is at its limit, and **a stalled wing reads less and passes** | **After the switch: 0 of 350 flights over the line, largest 0.731.** That includes `T394_en52_m15` to `m17`: 1.01 x stall speed, 12 to 13 m lost, later into the ground (T-400), reading 0.62. In `FN6_lo_a340_s2` the nose is 16.7 deg above the air flow 1.5 s before the switch, half stalled in the model: reading 0.70, a pass. **Before the switch: FN6 misses already 3 of 47** (`FN6_lo_a0_s2`, `lo_a20_s2`, `lo_a340_s2`: 0.757 to 0.758). The wing is really at its limit there for a moment (14.9 m/s, 1.2 g, entry 1.22), but the aircraft climbs and loses nothing. T-401 had the same miss in 6 of 18 flights before the round | Judge speed and height instead: lowest speed over stall speed in the 3 s after the switch (FN6 so far 1.06 or more) and height lost (7 m so far). Keep both lift lines as information. Write down why before the table is made |
| M5 | T353 `final_t353.py:11, 32, 64` | **Flights with a broken sensor are held to every limit of a normal flight. Four of them missed in the trial with the same guard, so FN6 will miss too** | `T400_sn25_w`: 232 m (fence 215), full throttle 0.2 s, over 0.85 for 1.0 s, lowest moment 1.123. `T400_slow30`: full 0.55 s, over 0.85 for 1.2 s. `T400_slow30low`: 0.9 s. `T400_off_w`: full 0.6 s. All four landed upright | Before reading the table, name the limits that count after a fault: height of 15 m, landed upright, guard answered, inside 350 m. The others as information, as for the wind from behind |
| M6 | T353 `final_t353.py:64, 65`, `group()` line 15; `run_fwd.py:291` | **A planned flight can drop out of the count and the table still says "Complete".** If the estimator is not ready, `run_fwd.py` stops the flight but still writes a result. The flight goes to an information group, and `ok` looks only at missing files | Tried: `group()` with `estimator_ready=False` gives "armed on the backup position estimator", not in `COUNTS`; `ok` has no term for it. The exit code in the round log is not read either | `ok` also asks: no planned flight in that group, and every planned flight with "exit 0" in the log |
| M7 | T353 `final_t353.py:36` `enough()`; `results_t353.py:51, 78` | **Two holes for hover flights.** (a) `enough()` wants a transition in wind, but takes any case that is not `land`. (b) **A take-off that falls over on the ground passes every limit** | (a) `enough([land 3.0, hdrift 3.0])` gives True: a round without one transition in wind would count. (b) I laid the aircraft flat at 55 s in the log of `T403_to_a0`: no miss. Lean is judged only above 1 m, "landed" is not asked in case `takeoff`, and `reached_alt` is read nowhere | (a) Ask for a flight with `entry`. (b) In case `takeoff`: a miss if `reached_alt` is not true, and lean from the first moment after the throttle |

### Minor

| # | Where | What | Smallest fix |
|---|---|---|---|
| m1 | `results_t353.py:72 to 75` | Without a CRUISE switch nothing is said about height or stall. That is so in every flight with a dead sensor from the start (`snoff0_*`) and with 30 % low at 1.22 (`T400_sn30_122`): the guard acts before the switch. The flights read stayed above 51 m | "Lowest height" from the hand-over or the guard message on, whichever comes first |
| m2 | `results_t353.py:90 to 93` `guard_dead` | "On the way home" without a way home counts as nothing. `T400_asrtl`: RTL never came, the sensor never died, result "all limits met". Also no limit on how long the answer takes | 0 instead of None if `asrtl` is asked and `t_asfail` is missing; time from fault to message, 2 s |
| m3 | `results_t353.py:74` | A flight that never banks over 20 deg gives no stall value (T-400 M12, still open). None in the 47 FN6 flights so far | A miss "no turn found" in case `trans` with laps |
| m4 | `run_fwd.py:30 to 33`, `run_case.py:17 to 20` | An old `result.json` stays in the folder (in `run_case.py` also `case.csv`). If a flight is flown again and killed by the 1,800 s limit, the old result is judged with the new log | Delete both at the start |
| m5 | `landing.lua:129` | "QHOVER without a position" never happens after a GPS loss: once a position was known the backup estimator always returns one (`AP_AHRS_DCM.cpp:782, 1088`, `AP_AHRS.cpp:905 to 909`). T-400 m3 is not closed. No flight tests it | Say so on the card: after a GPS loss the pilot goes to QHOVER himself |
| m6 | `landing.lua:44, 65, 158` | Script restarted or stopped by an error on the way home: the speed goes from 2 back to 5 m/s. The header speaks only of `Q_RTL_MODE`. At 5 m/s and 2.0 m/s of wind the lean was 43 to 45 deg (texts393, `T394_hv_*`) | One more sentence in the header; on the card: "landing.lua STOPPED" on the way home means take over in QLOITER |
| m7 | `landing.lua:122` | After one trip the 30 m floor is off as well. A pilot who goes forward again has neither tube nor floor | Card: after a trip land, no second transition. Or keep the floor alone alive in the next version |
| m8 | `landing.lua:43, 74, 162` | The stall test is on only for the first start after `SCR_USER1` = 1. Set over USB, reboot, then plug in the flight pack: that is a second start and the guard is back. It fails to the safe side | TP-11: set it with the flight pack plugged in; look for "AIRSPEED GUARD OFF" at arming |
| m9 | `run_fwd.py:50, 289`, `run_case.py:36` | `ARMING_CHECK=0` does nothing: 4.7 calls it `ARMING_SKIPCHK` (`AP_Arming.cpp:160, 201`). The checks are skipped because the arm command carries the force code 21196 | Correct the comment |
| m10 | `final_t353.py`, `hover_t353.py` | Nothing looks for a change back to the backup estimator in the air ("AHRS: DCM active" after arming). It happened in none of 1,173 flights | List such flights by name |
| m11 | `A/flight/FLIGHT-CARD-A.md:4, 27, 32, 35, 40`; `A/REQUIREMENTS-A.md:40` | Still the old card: leg 120 m, fence 240 m, `THR_MAX` 66, 4 m/s hover. The new texts wait in `prep/` (T-400 m12). A.param and the script are already new, so files and card disagree today | Install together with the result, and check the three numbers against `A.param` |
| m12 | T352 `texts393.py:127` ("a false breach is not dangerous by itself") | After a breach ArduPlane sets the next line **100 m further out**, and does nothing for 10 s after the pilot takes over (`AC_Fence.cpp:39, 845, 966 to 968`). A pilot who takes it back outside 215 m has no fence before about 315 m, and a breach there does not stay inside 350 m. The fence is whole again once the aircraft is back inside | Card: after taking over outside the fence fly straight back inside |

## 2. `landing.lua`: mode sequences

`landing.lua` (md5 `a2d51be7`) is `prep/landing_v7.lua`. Against version 6 only `HOME_V` (3 to 2) and `HOME_ALT` with its lines changed.

| Sequence | What happens | Source | Verdict |
|---|---|---|---|
| Breach in a hover | RTL enters QRTL at once (`Q_RTL_MODE` 3, read at that moment), 2 m/s, 20 m | `mode_rtl.cpp:22`, `mode_qrtl.cpp:17, 27`, `quadplane.cpp:2221` | right, flown |
| The two new values outside the hover | Back to 5 m/s and 50 m within 20 ms of a forward mode; the circle down after a low battery reads 50 | `mode_LoiterAltQLand.cpp:48`, line 110 to 114 | right |
| Guard sends CRUISE to QLOITER, then breach or radio loss | Counts as a hover: way home at 2 m/s, or lands in place | line 110 | right |
| Radio loss in a hover | QLAND. If the radio comes back the old mode comes back | `events.cpp:62, 249` | right |
| Radio loss after the breach | Way home goes on | `events.cpp:97, 230` | right |
| Low battery in cruise above 50 m | Circle down; if that crosses the fence: RTL, home, landing | M1 | works, but judged and described wrongly |
| Low or critical battery on the way home | QLAND in place | `mode_LoiterAltQLand.cpp:8`, `events.cpp:280` | right; not flown on the way home |
| Radio loss in the laps, under 50 m and within 112 m | Circle 4 s, then QRTL straight from 18 m/s, **at 5 m/s** | `mode_rtl.cpp:28 to 34` | right: lean 9 to 12 deg (`T400_rc_*`) |
| Pilot takes over | Always possible; the fence is on again, but its next line is 100 m further out (m12) | `FENCE_OPTIONS` 0 | right |
| QRTL to QLAND over home | Under 12 m, within 6 m, sinking. Cannot start on the way at 20 m | line 139 | right: change at 12 to 13 m, 0 m from home |
| 30 m floor | Only with the nose under 30 deg; the transition starts at 35 m and climbs | line 126 | right |
| Reboot in the air | Motors are off, the aircraft falls | - | no script can help |

**20 m of height:** fine over an empty field. `texts393.py:107` asks for nothing higher than 15 m inside the fence. That condition must reach the card.

## 3. Simulator start

**The new wait is right.** "EKF3 active" is the same state the real check asks for (`AP_AHRS.cpp:2384 to 2386`). After it the simulated aircraft reports one open item only, the pack under 16.0 V (`BATT_ARM_VOLT`), and that is on the safe side: the flights start at 14.92 to 15.45 V.

One hole in the real aircraft: the check is left out when the compass is not used for the heading (same lines). Card: read "EKF3 active" before arming.

**What rests on the old start.** In the flights read (FN5, T388 to T402, about 1,100) the change came 17 to 37 s after arming, and in none after the FBWA command.

| Conclusion still in use | Old start matters? |
|---|---|
| Fence, first turn, stall line, guard times, `THR_MAX`, entry thrust | No: the main estimator was already running |
| Way home misses at 3 m/s of speed, and at 4 m/s of wind (`T402_hd*`, `T400_hd4_*`) | No: change 40 s or more before the breach |
| "40 to 43 deg in a hold and a take-off", used for the step from 4 to 3 m/s (`run_t402.sh`, header) | **Yes, void.** Belly hold 40.3 deg became 23.8 and 28.4; take-off 36.3 became 16.4 |
| Hover flights of FN5 (`h*`, `w7_*`, `belly5`) | Yes, change at 55.6 s, about when the wind arrives. FN6 flies them again |
| Hold gain `Q_P_NE_VEL_P` 1.7 (T-388) | Little: in 7 of 371 landings the change came after the QLAND command |

So the hold and the take-off at 4 m/s are open again (not flown on the new start). The way home still forbids 4 m/s.

**Still unlike the real aircraft:** GPS without error (18 of 533 flights have the M10 errors), compass without error, no vibration. The hover group (`run_case.py`) flies without `landing.lua`; its mode does not use the values the script writes (`mode_qloiter.cpp`).

## 4. The two choices

| Choice | Stated | My reading | Word |
|---|---|---|---|
| Fence 215 m, normal first turn | 201 m, 6.5 % | `T400_far_low` 201 m (start 46 m behind home). FN6 so far 191 m | right |
| Fence 215 m, breach | "5 % on both sides" | 316 m flown at 215 (`T400_out_a20`); 333 m at fence 220 (`T401_o_dn_high20`) is 328 m at 215, 6.3 % | right, but from 1 flight with these settings; FN6 adds 24. Not covered: low battery above 50 m (M1) |
| Hover-only 3.0 m/s | 39.0 against 40 deg, "passes, thin" | M2, M3 | **not the honest word** |

Room in the first turn is 14 m, which is 0.8 s of the pilot's time. The text says so. Good.

## 5. What the round does not fly

From `DRY=1` (533 flights, each name once):

| Corner | In the round |
|---|---|
| **Way home as a hover under 2.02 kg. Add this one first:** `hdr` with 1.981 kg, 3.0 m/s, 45 m high, 0 / 90 / 180 deg, 4 gust patterns, 12 flights | none |
| Low battery during the way home | none (landing at 3.0 m/s from 20 m is flown) |
| GPS lost in cruise or on the way home | none, only in a landing |
| CG limits on the way home as a hover, or in a landing at 3.0 m/s | none, all at 27.06 mm (after a full lap at 2.0 m/s the limits are landed) |
| Aft CG 30.35 mm in wind with low drag, or a full lap with wind from 340 / 20 deg | none |
| Low drag in wind at 1.981 kg | none (25 at 2.02 kg, 3 at 1.99 kg) |
| Take-off in wind | 3 flights, one gust pattern, one mass |

## 6. Checked and right

- Installed script, `A.param` and runner carry the md5 in the round log. `run_fn6.sh:5` refuses to start with other files.
- `env6.sh`: landings, take-offs and drifts get 3.0 m/s, transitions 2.0 m/s, with growth by height (T-400 B1 closed). The 4 gust landings keep 4 + 4 m/s.
- `DRY=1` no longer writes into the round log (m10 of T-400).
- Farthest point follows `A.param` (T-400 B2). `CIRCLE` is in the script (m1 of T-400).
- FN6 so far: 47 flights, all landed upright, no false guard trip, normal laps up to 191 m. Lowest moment 1.151 against 1.13 and median 1.254 against 1.21, both thin.
- Low battery actions 6 and 4 are what the text says (`Plane.h:1245, 1249`).

## 7. Validators, score, process

- `python -I tools/ledger_audit.py`: "126 requirements, 390 tasks ...; 0 errors". `test_final_t353.py`: 23 tests OK. `test_results_t353.py`: 36 tests OK. None of the 59 covers M6 or M7.
- `run_all.py`, the CAD gates and `bom_a.py` were not run: the brief forbids it during the round.

| Criterion | Score | Reason |
|---|---|---|
| CLAUDE.md: flight cases in the 3-D sims pass against their limits | FAIL | M1, M4: 7 of 47 miss already; M2, M5: more expected |
| A-P8 (wind, lean, motors) | FAIL | M2, M3; 0.55 s over 0.85 in `FN6_cg24.0_leg340` |
| A-P24 (fence, clear circle) | FAIL | M1: 250 m with the fence at 215; the 350 m circle holds |
| A-P6 (stall) | FAIL | M4: the line after the switch cannot show a stall |
| CLAUDE.md: estimates marked, sources given | PASS | the hover choice needs the word of M2 |

- Process: no scorecard file and no agent log exist in this repo, so models and steps cannot be scored. The ledger names the conductor for T-396 to T-403 and a fresh reviewer for T-400 and T-404. One miss: T-401 and T-403 were not reviewed before the round started.

## 8. Not blocking: simpler

- One line "lowest speed over stall speed, from the hand-over to the hover" could replace the four stall and lift lines.
- Hover-only at 2.5 m/s would make M2 and M3 go away without a new rule.
- `Q_WP_SPD` 2 in `A.param` would remove one parameter from the script and m6. First check the hover part of the return after a breach in forward flight at 2 m/s.

## 9. Not checked

The 486 flights not finished. The size of the claim CL-A-FENCE with the new numbers (37.5 + 74.8 + about 132 m of run-out from the four flights of M1 would be about 244 m, over 215; own calculation, claim not run). The battery tables of the way home (`{HTAB}` is still empty). `run_t386.sh` and `run_t387.sh` line by line. The rest of `a_aero.py`. Parts 1 to 4 of the script beyond section 2 (T-400 did them). Texts in `prep/` other than the fence and hover blocks.
