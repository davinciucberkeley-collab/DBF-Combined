# Pre-flight checklist: concept A

Status `PROPOSED`. Any box you cannot tick is a no-go. `EST` = estimate, `-` = unknown. **First flight of the day, and after any repair, motor or wiring work: A, B, C, D.** Later flights the same day: C and D (props stay on). Order: A and B with props off, unplug, C fit props, D plug in again.

## A. Pack unplugged, props off

Cant check. Look along each arm from the motor end toward the centre, the propeller end of the motor up (17 deg lean) [1]:

| Station (prop) | Motor top must lean to your | Tick |
|---|---|---|
| UR (9x4.5MRP, clockwise) | right | [ ] |
| UL (9x4.5MR, counter-clockwise) | left | [ ] |
| LR (9x4.5MR, counter-clockwise) | left | [ ] |
| LL (9x4.5MRP, clockwise) | right | [ ] |

Any station wrong: stop. Do not fly.

## B. Power-up, props still off

- [ ] Props off. Pack fitted and strapped.
- [ ] Transmitter on, throttle down, SC up and SB down (QSTABILIZE), aircraft lying level, then plug the pack [9].
- [ ] "spin_cap.lua loaded" and "spin_cap V .. cap .." on the radio screen, or on the laptop over USB before the props go on [3]. **No text: no-go.** Show once on the bench that the radio displays ArduPilot messages (TP-2); until then use the laptop.
- [ ] "landing.lua loaded: lean cap, no motor stop" on the same screen [3]. No text: no flight.
- [ ] "entry.lua loaded" on the same screen [3]. No text: hover flight only (position 3 then does not start a transition, and the landing is SB up).
- [ ] **None of these texts:** "AIRSPEED GUARD OFF, stall test", "position 2 is FBWA, stall test", "hover throttle out of range", "A.param differs from the script", "STOPPED". One of them: start again. It comes again: no flight. (The two "stall test" texts are right on the flight of TP-11 only; `SCR_USER1` and `SCR_USER2` read 0 also then. For that flight they come in part D, not here: test plan TP-11 step 2.)
- [ ] Read back: `BATT_LOW_MAH` 790 (only on the low-battery flight of test plan 2.0b step 7: the value of that step), `BATT_CRT_MAH` 420, `BATT_LOW_VOLT` 14.4, `BATT_CRT_VOLT` 14.0, `BATT_ARM_VOLT` 16.0, `BATT_MONITOR` 4, `THR_FAILSAFE` 1, `FENCE_ENABLE` 1, `FENCE_RADIUS` 215, `FENCE_ACTION` 1, `FENCE_OPTIONS` 0, `AIRSPEED_CRUISE` 18.5, `AIRSPEED_MIN` 15, `FLIGHT_OPTIONS` 8, `ROLL_LIMIT_DEG` 25, `RTL_RADIUS` 75, `WP_LOITER_RAD` 75, `ARSPD_USE` 1, `Q_P_NE_VEL_P` 1.7, `Q_WP_SPD` 5, `Q_RTL_MODE` 2, `Q_RTL_ALT` 50 and `Q_OPTIONS` 262400 (`landing.lua` writes other values only while the aircraft is armed in a hover), `Q_TAILSIT_ANG_VT` 32, `FLTMODE2` 5 (`A.param` has 19; `entry.lua` makes it FBWA while disarmed), `FLTMODE3` 19, `Q_M_THST_HOVER` = the value measured in TEST-PLAN step 4a (0.343 before it, EST), `TRIM_THROTTLE` and `THR_MAX` = the numbers on the flight card (67 and 70 before the first level flight, D-302), `FENCE_ALT_MAX` 110, `TECS_SPDWEIGHT` 0.5, `AHRS_ORIENTATION` 6, `Q_TAILSIT_VT_P_P` 0.5, `Q_TAILSIT_RAT_VT` 30, `Q_TAILSIT_THR_VT` 68, `Q_ASSIST_SPEED` 10, `Q_A_RAT_PIT_P` 0.114, `Q_A_RAT_PIT_FLTD` 20, `Q_A_THR_MIX_MAX` 0.7, `Q_M_HOVER_LEARN` 0, `Q_WVANE_ENABLE` 0, `Q_P_ANGLE_MAX` 0, `SERVO5` and `SERVO6` MIN 1280 / MAX 1720 [2].
- [ ] (First flight and after any FC change) Tilt test. SC middle, SB down: disarmed this is **FBWA**. (a) Raise the leading edge: horizon nose up, both elevons trailing edge down. (b) Drop the right wing: horizon right roll, right elevon down, left elevon up. Horizon wrong: change `AHRS_ORIENTATION`. Horizon right but an elevon wrong: change `SERVO5_REVERSED` (left) or `SERVO6_REVERSED` (right). Never change the wiring. After any change, repeat the test. Back to SC up, SB down [10].
- [ ] GPS fix, HDOP <= 1.2 [4]. Home set. Fence loaded.
- [ ] Airspeed reads near zero with the pitot covered from wind, and rises when you blow gently near it (not into it).
- [ ] Radio link quality >= 0.9 and range check [4].
- [ ] Radio-loss check: transmitter off in QSTABILIZE, FC selects QLAND (about 1 s). Transmitter on, back to QSTABILIZE [2].
- [ ] Motor test: each motor turns, in the direction in the table in A (seen from the propeller side) [11].
- [ ] Arm (motors spin, props off). Kill switch stops all motors within 1 s. Kill switch back to run. Arm, then the arm switch disarms [4].
- [ ] Disarmed. **Unplug the pack.**

## C. Pack unplugged: fit props, check the airframe

- [ ] Props: MRP (clockwise) on UR and LL, MR (counter-clockwise) on UL and LR, M5 nyloc tight (a nyloc that turns by hand is replaced). No nicks or cracks.
- [ ] Damper housings dry (no fluid mark); each elevon moves with smooth drag, no stick.
- [ ] Elevon hinge tape: all edges down, no lift or tear [12].
- [ ] Pushrods: Kwik-Link closed, Z-bend keeper screws snug, bridge not cracked, rod lifts no more than 0.3 mm [5].
- [ ] (Each flight day) FC pads: all 8 bond lines whole, both safety loops slack [13].
- [ ] Both fin ribs and their blisters sound; no crack or loose strap.
- [ ] 4 foot pads (33 mm) fitted, not flattened or torn.
- [ ] Pack strap tight, pack on the pad, at the position that gives the CG.
- [ ] Arming checks on (`ARMING_SKIPCHK` 0). Never arm past a message such as "not using configured AHRS type": the aircraft would take off on the backup position estimator and jump when it changes over (40 deg of lean in the simulation, T-403). Wait on the ground until it goes away.
- [ ] Cover off the airspeed tube. Look into it: no water, no insect. Tube covered from the wind: the screen shows under 3 m/s. Blow gently across the opening (do not blow into it): the airspeed goes to 6 m/s or more and back [14]. No change: no flight.
- [ ] Weighed mass <= 2.02 kg (over 1.99 kg: still air only, under 1.0 m/s at the hand, and no level flight before the airspeed sensor is calibrated), no mission laps before TP-11, and CG 24.0 to 30.35 mm aft of the leading edge (balance) [6].
- [ ] No loose wire. Hatches and covers on, except any needed to reach the pack plug.

## D. Plug in again and go

- [ ] Transmitter on, throttle down, SC up and SB down (QSTABILIZE), kill switch on stop. Aircraft lying level, **everyone clear of the props, goggles on (C09)**: plug the pack. Close any open cover.
- [ ] Wait for: "spin_cap.lua loaded", "landing.lua loaded: lean cap, no motor stop", "entry.lua loaded", the cap text, GPS fix with HDOP <= 1.2, home, fence, airspeed near zero, more than 16.0 V. SC to the middle (FBWA while disarmed): horizon level. **Then SB to the middle: position 6, QLOITER on the screen. In this mode it is armed and lifts off.** Do not pass SB up: that is RTL.
- [ ] Then stand it on its 4 feet, wing edge into the wind.
- [ ] People clear of the props (at least 8 m, EST). Spotter and radio telemetry ready.
- [ ] The screen says QLOITER. Kill switch to run. Call "arming" and "clear", then arm by switch.
- [ ] Motor test before lift-off, at arming idle: all four props turn, no rattle, no odd smell or smoke. One not turning: disarm, unplug, no flight [11].

## Parking and packing

- [ ] In wind, park edge-on to the wind, never flat to it. Above 5 m/s hold it or tie it down (flat to the wind it tips at about 7.5 to 9.7 m/s, EST) [7].
- [ ] Before packing, unplug and turn each prop to its parked position so it does not stick out: packed size 393.4 x 498.0 x 950 mm (the box fit has only 2 mm to spare; it fits a Camry, Accord, Altima or Civic by published sizes, EST; not a Corolla. Try a cardboard box of this size in the real car first) [8].

[1] 17 deg: `../cad/amodel/common.py`. Spin: `../BUILD-GUIDE-A.md` step B1. Lean sense: audit H1-1, V1-C (`docs/audits/2026-12-22-audit-verification-V1.md`). [2] `../A.param`. [3] `../sitl/lua/spin_cap.lua`, `../sitl/lua/landing.lua`, `../TEST-PLAN-O4B.md` 2.0 row 7d. [4] `../REQUIREMENTS-A.md` A-P18, A-P19. [5] `../BUILD-GUIDE-A.md` keeper check. [6] `../proofs/out/CHAIN.md`, `../TEST-PLAN-O4B.md` flight settings. [7] audit E2-19. [8] audit H1-12, V3. [9] audit E4-8. [10] `docs/audits/2026-12-22-audit-fixes-review-1.md` defect 1. [11] `../REQUIREMENTS-A.md` A-P20. [12] audit E2-9. [13] `../TEST-PLAN-O4B.md` FC soft-mount check. [14] ardupilot.org/plane/docs/calibrating-an-airspeed-sensor.html, read 2026-12-24; `../../../../docs/audits/2026-12-24-T393-airspeed-fence-bank.md`.
