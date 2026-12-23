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
- [ ] Transmitter on, throttle down, mode QSTABILIZE, aircraft lying level, then plug the pack [9].
- [ ] "spin_cap.lua loaded" and "spin_cap V .. cap .." on the ground station [3]. **No text: no-go.**
- [ ] Read back: `BATT_LOW_MAH` 790, `BATT_CRT_MAH` 420, `BATT_LOW_VOLT` 14.4, `BATT_CRT_VOLT` 14.0, `BATT_ARM_VOLT` 16.0, `BATT_MONITOR` 4, `THR_FAILSAFE` 1, `FENCE_ENABLE` 1, `FENCE_RADIUS` 240, `FENCE_ALT_MAX` 110, `TECS_SPDWEIGHT` 0.5, `AHRS_ORIENTATION` 6, `SERVO5` and `SERVO6` MIN 1280 / MAX 1720 [2].
- [ ] (First flight and after any FC change) Tilt test. Switch to **FBWA**. (a) Raise the leading edge: horizon nose up, both elevons trailing edge down. (b) Drop the right wing: horizon right roll, right elevon down, left elevon up. Horizon wrong: change `AHRS_ORIENTATION`. Horizon right but an elevon wrong: change `SERVO5_REVERSED` (left) or `SERVO6_REVERSED` (right). Never change the wiring. After any change, repeat the test. Back to QSTABILIZE [10].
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
- [ ] Weighed mass <= 2.163 kg and CG 26 to 30.35 mm aft of the leading edge (balance) [6].
- [ ] No loose wire. Hatches and covers on, except any needed to reach the pack plug.

## D. Plug in again and go

- [ ] Transmitter on, throttle down, mode QSTABILIZE, kill switch on stop. Aircraft lying level, **everyone clear of the props**: plug the pack. Close any open cover.
- [ ] Wait for: "spin_cap.lua loaded", the cap text, GPS fix with HDOP <= 1.2, home, fence, airspeed near zero, more than 16.0 V. Switch to FBWA: horizon level. Back to QSTABILIZE.
- [ ] Then stand it on its 4 feet, wing edge into the wind.
- [ ] People clear of the props (at least 8 m, EST). Spotter and ground station ready.
- [ ] Kill switch to run. Call "arming" and "clear", then arm by switch.
- [ ] Motor test before lift-off, at arming idle: all four props turn, no rattle, no odd smell or smoke. One not turning: disarm, unplug, no flight [11].

## Parking and packing

- [ ] In wind, park edge-on to the wind, never flat to it. Above 5 m/s hold it or tie it down (flat to the wind it tips at about 7.5 to 9.7 m/s, EST) [7].
- [ ] Before packing, unplug and turn each prop to its parked position so it does not stick out: packed size 393.4 x 498.0 x 950 mm (the box fit has only 2 mm to spare; the car trunk is not yet measured) [8].

[1] 17 deg: `../cad/amodel/common.py`. Spin: `../BUILD-GUIDE-A.md` step B1. Lean sense: audit H1-1, V1-C (`docs/audits/2026-12-22-audit-verification-V1.md`). [2] `../A.param`. [3] `../sitl/lua/spin_cap.lua`, `../TEST-PLAN-O4B.md` 2.0 row 7d. [4] `../REQUIREMENTS-A.md` A-P18, A-P19. [5] `../BUILD-GUIDE-A.md` keeper check. [6] `../proofs/out/CHAIN.md`, `../TEST-PLAN-O4B.md` flight settings. [7] audit E2-19. [8] audit H1-12, V3. [9] audit E4-8. [10] `docs/audits/2026-12-22-audit-fixes-review-1.md` defect 1. [11] `../REQUIREMENTS-A.md` A-P20. [12] audit E2-9. [13] `../TEST-PLAN-O4B.md` FC soft-mount check.
