# T-441: GPS and radio lost together, one way to end the flight on the spot

**Stage 1 is flown (2 flights, AM-468): 346 m in wind and 244 m without, line 350 m; the motors stop too late. By calculation from these flights the worst moment of a lap ends 357 to 370 m from home in 2.0 m/s of wind, over the line. The distances below are up to about 12 m too low for a loss in a turn. Result: `2026-12-26-T444-both-lost-two-flights.md`.** The text below is the paper from before the flights.

2026-12-26, on paper. **No script changed, no flight simulated.** The numbers come from the source code of the installed autopilot version, from recorded flights and from calculation. Corrected the same day after the reviews T-442 and T-443 (`2026-12-26-T442-review.md`, `2026-12-26-T443-second-look.md`).

## In short

- **Today:** two flights were simulated, both out of forward flight. One crashed 57 m from home at 15.9 m/s of sink, one was 1.9 km away and still flying at 13 m/s when the calculation stopped (T-428). That is a risk for people outside the team.
- **The autopilot lets a script bring the aircraft down where it is**, without a position and without a radio: stop in a hover, hold level, sink at 2.0 m/s, for the last 10 m at 1.0 m/s.
- **Where it comes down, in 2.0 m/s of wind: up to 317 m from home by calculation, if the aircraft only goes with the wind.** In the recorded flights it also moves 2 to 3 m/s by itself. If that lasts for the whole descent, it is **356 to 389 m, outside the clear circle of 350 m**, and 418 m in the worst direction. Only flights can show which is right. In 1.0 m/s of wind it is 263 m, 297 to 337 m with its own motion, 367 m in the worst direction.
- **One part is not solved:** how the script notices the ground without a GPS. A test for it is proposed, not tried. Until then the motors may run on for 5 s or more after the touch.
- **Price:** this way gives up the aircraft to keep it near the field. It probably falls over at the touch, and the propellers can cut a person in the way.
- **It needs** a change of `landing.lua`, its stand-in tests, a fresh review and 23 simulated flights. The first two of them can already end the idea. All of it waits for Dillon's go.

## 1. Does ArduPlane 4.7.3 allow it?

Source copy "ArduPlane V4.7.3", read 2026-12-26.

| Needed | Allowed? | Where in the source |
|---|---|---|
| Change the mode from a script with no radio and no position | **yes** | `system.cpp`, `set_mode`: neither is asked for. Only a fence option we do not use can block it |
| Script runs on after the radio is lost | **yes** | `events.cpp`: the failsafe changes the mode, it does not stop scripts |
| Hold level without a stick | **yes** | QHOVER: with no radio the sticks count as centred (`radio.cpp`, `control_failsafe`) |
| Sink at a chosen rate | **not in QHOVER**, there it is always 0.5 m/s with no radio. **Yes in QLAND** | `quadplane.cpp`, `get_pilot_desired_climb_rate_cms`; `Plane.cpp`, `set_land_descent_rate`, each call holds 1 s. The 2.0 m/s are not cut by `Q_PILOT_SPD_DN` 1.0 (`mode_qloiter.cpp`, `AC_PosControl.cpp`) |
| No steering on a guessed position | **yes, with a setting** | QLAND steers on an estimate that is only a guess without GPS. `Q_P_ANGLE_MAX` caps the lean, the script sets 0.1 deg (`AC_PosControl.cpp`, `_ANGLE_MAX`) |
| Stay in QLAND | **mostly** | the check of the position estimate changes QLAND to QHOVER (`ekf_check.cpp`). The script sets it back. If that takes longer than 0.1 s, it can happen again every second. Battery, fence and long radio failsafe do not break the descent |
| **Stop the motors at the touch** | **open** | the command exists (`arming:disarm()`) and checks nothing. **But the script has no up-and-down speed in this state:** `ahrs:get_velocity_NED()` returns nothing without a 3-D fix (`AP_AHRS_DCM.cpp:1172`), and `bindings.desc` has no other one. The present ground check of `landing.lua` stays silent too |

**Not usable:** `set_target_angle_and_climbrate` (does nothing in Plane), and pretending to be the radio with channel overrides (it switches the radio failsafe off and would hide the real radio when it comes back).

**The autopilot's own "advanced failsafe" does not fit.** Its double loss means GPS and *ground station*, not GPS and radio. For a lost radio alone it has a separate line that would end the flight although the GPS still works. (Read in the current development version; the 4.7 files could not be opened on the web.)

## 2. What the script would do

A sketch, not code that exists:

1. **Both lost:** the GPS flag of the present script (no fix for 1 s, up to 2.5 s with a silent receiver) **and** no valid radio (`RC_FS_TIMEOUT` 1.0 s).
2. **Wait N = 2 s.** If one comes back, everything runs as now.
3. **QLAND**, `Q_P_ANGLE_MAX` 0.1, wind turning off.
4. **Stop: a fixed 10 s without sinking.** The script cannot measure that the aircraft has stopped: without a GPS its ground speed is a guess. The climb of the present brake part is off here. Sinking earlier is not allowed, because with the wing still carrying the aircraft dropped at 3.7 m/s (T-396). The price: without that climb 2 of 12 earlier flights had a motor over 0.85 for up to 0.85 s, line 0.5 (T-398). The 12 recordings without a GPS, also without a climb, stay at 0.84 or less. With the climb kept the farthest place moves out by 17 to 32 m (review T-443).
5. **Sink** 2.0 m/s down to 10 m over home (barometer), then 1.0 m/s.
6. **Touch, proposed and not tried:** 1.0 m/s is asked for, but the barometer height falls less than 0.3 m in 1 s, throttle under 0.6 x hover, height under 10 m over home -> motors off (EST values). Whether the barometer is steady enough beside running propellers is not known. The autopilot's own landing check stays as the second way. It needs at least 5 s with the motors at their lower limit.
7. **Radio back:** QHOVER, the pilot lands by hand, as after a lost GPS today. **GPS back for 10 s:** the normal automatic landing.

**This breaks a rule of the script:** "this script never stops a motor". A false "touch" at 10 m would be a fall at 14 m/s, at 3 m at 7.7 m/s.

## 3. What it costs

### Where it comes down (calculation, `where441.py`)

For every half second of 19 recorded normal lap flights in 2.0 m/s of wind (1,781 moments): 3 s until the script acts, 90 m through the air in 10 s to stop (the most of the six still-air flights without GPS), then down with the wind. The wind grows with height, 3.5 m/s at 50 m, times 1.10 for the larger of two recorded drift flights.

**Its own motion:** in all 12 recorded losses in cruise the aircraft moves 2.3 to 3.3 m/s through the air in seconds 11 to 18, back and to the left, also in still air. The direction turns by 4 to 8 degrees a second, always the same way. In the two hover flights the motion comes and goes, 0.3 to 2.7 m/s over 60 s. The likely cause is the autopilot's simpler attitude estimate after the loss (not proven). The recordings end at 18 s, because the simulated pilot takes over then. So the table shows several ways it may go on.

Farthest place from home, 2.0 m/s of wind:

| Sink rate | Time from 53 m | Drift with the wind | Only with the wind | Own motion, straight on | Own motion, goes on turning (as recorded / half as fast) | Largest one in the worst direction |
|---|---|---|---|---|---|---|
| 0.5 m/s: QHOVER by itself | 106 s | 360 m | 546 m | 823 m | 599 / 668 m | 902 m |
| QLAND by itself: 1.2, then slowly to 0.3 | 63 s | 196 m | 401 m | 527 m | 448 / 515 m | 601 m |
| 1.2 m/s to the ground | 44 s | 150 m | 356 m | 427 m | 419 / 456 m | 498 m |
| **2.0, last 10 m 1.0 m/s (proposed)** | **32 s** | **103 m** | **317 m** | **356 m** | **371 / 389 m** | **418 m** |
| 3.0, last 15 m 1.0 m/s | 28 s | 87 m | 305 m | 336 m | 359 / 367 m | 394 m |
| Proposed, in 1.0 m/s of wind | 32 s | 51 m | 263 m | 297 m | 317 / 337 m | 367 m |

- Share of the moments of the proposed way that end outside 350 m in 2.0 m/s of wind: 0 with the wind only, 1 to 6 % if its own motion lasts, 16 % in the worst direction. In 1.0 m/s: 0, 0 and 2 %.
- A wait of 5 s instead of 2 s changes the farthest point by less than 1 m.
- 3.0 m/s gains 12 to 24 m and is nearer to the aircraft sinking into its own propeller wash.
- **Not in it:** stronger gusts, sinking air, a second fault. **A flight that is already in trouble at the fence (215 m) when both are lost can come down outside 350 m.**
- **Heights are over home, not over the ground at the touch.** Where the ground is more than 10 m higher than home, it touches at 2.0 m/s and the script does not stop the motors there. Where it is lower, it drifts longer. The field is not chosen, so this is open.

### Other costs

| Question | Answer |
|---|---|
| Sink against the 1.2 m/s touchdown line | kept, 1.0 m/s, where the ground is less than 10 m above home |
| Side speed against the lines 0.5 / 0.9 m/s | **missed.** About 2 m/s with the wind near the ground, 4 to 5 m/s with its own motion. It will probably fall over |
| Energy at the touch | 5 J with the wind only, **about 21 J with its own motion.** With motors off at 50 m it would be up to 971 J at 31 m/s. For scale: the FAA's lines for flying over people are 11 and 25 foot-pounds, 15 and 34 J (14 CFR 107 subpart D). Those rules also exclude open propellers, so this is a comparison and no permission |
| Is 2.0 m/s of sink steady? | EST: 0.28 of the air speed through the propellers (7.0 m/s). **Not shown.** The present descent is 1.2 m/s |
| Battery | 245 mAh, of 790 left at the low-battery line (EST) |

### False trips

| Case | What happens |
|---|---|
| Only the radio lost | as now: the aircraft flies home by GPS |
| Only the GPS lost | as now: QHOVER, the pilot lands by hand |
| Radio drops out under 1 s while the GPS is gone | as now |
| Radio out for 3 s while the pilot lands by hand after a lost GPS | **trips.** The aircraft sinks from where it is. Radio back: the pilot has it again |
| One fault takes the power of both | the autopilot itself may be gone too. Not covered |

## 4. Why it was not in our list

It was our mistake. The list of T-428 held only ways that bring the aircraft to the pilot or land it whole. With "nobody can fly it by hand" we stopped looking. And the script has the rule that it never stops a motor, so ending the flight was never written down as a choice. Where the aircraft comes down for people outside the team was not weighed against its damage.

## 5. Smallest set of flights that would show it (not flown, waits for the go)

`landing.lua` gets the change as a trial copy first, with stand-in tests of the touch test. 2.0 m/s of wind unless stated.

| Stage | Group | Flights | What it shows |
|---|---|---|---|
| **1** | Both lost at the far turn, once with wind from 340 deg, once without wind | **2** | does its own motion last? If the wind flight ends outside 350 m, stop here |
| 2 | Far turn again: radio first, GPS first, together; two gust patterns | 5 | the worst place |
| 2 | Without wind, lost at another place on the lap | 1 | the stop alone |
| 2 | Both lost on the way home as a hover, in the automatic landing, in a hover at 45 m; two gust patterns | 6 | the other phases |
| 2 | Both lost while the nose comes down at the start of forward flight | 2 | `entry.lua` changes modes there too |
| 2 | Only the radio lost, only the GPS lost; two each | 4 | nothing changes against today |
| 2 | Radio back during the descent, GPS back during the descent, radio out 3 s during the hand landing | 3 | the way back works |
| | **Together** | **23** | |

**Lines to pass, written before the flights:** touch inside 350 m in every flight; sink at the touch 1.2 m/s or less; motors off only on the ground, within 2 s of the touch; no motor at full; in the 4 single losses the same modes as today. Side speed and falling over are written down and do not decide.

The 90 flights of T-425 took at most 2 h 46 min on the laptop with judging, so about 45 min for these (EST), plus the script, its tests and the review.

**Not in the set:** both lost after a low-battery warning. **The simulator cannot show** whether the aircraft is steady at 2.0 m/s of sink, how the barometer behaves beside the propellers, and the fall at the touch. The first two could be tried in a real hover flight: sink at 1.2, 1.6 and 2.0 m/s from 40 m to 15 m. That would be a new step in the test plan.

## 6. The choices (Dillon decides)

| Choice | What it means |
|---|---|
| **A.** Leave it as it is | both lost: crash or fly-away, up to kilometres. How often both fail together is unknown |
| **B.** Try the way above | 2 flights first, then 21. If they pass: it ends near the field and the aircraft is damaged. If not: A, C or less wind |
| **C.** Only choose a field with nobody around | lowers the risk, does not end a fly-away of 1.9 km |

A field with a clear circle is needed in every case.

Files: `redesign/qp/A/mechanism/out/T441_contain/drift441.py` (recorded flights) and `where441.py` (calculation), with their `.txt` outputs.
