# Mission definition, concept A (scaled quad tailsitter)

Current numbers live in `proofs/out/CHAIN.md` (claim ids below). At the predicted 1.978 kg: cruise 231.8 s available against 201.6 s needed (CL-A-CRUISE-AVAIL, CL-A-CRUISE-NEED), hover budget 141.7 s (D-288). All EST until flown. History: `../../params/CHANGE-LOG.md`.

## 1. Speeds

Air density 1.20 kg/m3 (stall and cruise). Cruise 18 m/s (D-255; A.param `AIRSPEED_CRUISE` 18, `AIRSPEED_MAX` 20). 1.3 Vs at the predicted mass: 17.95 m/s (CL-A-STALL-PRED, CLmax 0.75 EST, thin; TP-11 measures CLmax).

## 2. Cruise racetrack (same segments as A2)

| Segment | Basis | s |
|---|---|---|
| Settle to trimmed cruise after the transition | A2 EST | 15.0 |
| 2 reference laps | H2 gate 1i precedent | 106.6 |
| 1 go-around lap | flight card 4b | 53.3 |
| Run-in into the wind, <= 1/2 lap | flight card 4b | 26.7 |
| **Total needed** | | **201.6** |

Bank 30 deg: R = 18^2 / (9.807 tan 30) = 57.2 m (CL-A-CRUISE-RADIUS). The need is set on a 300 m leg reference lap (959.5 m, 53.3 s). The flown leg is 150 m (BOARD QP-3 s3).

**Fence.** Radius limit 240 m, altitude 110 m (A.param `FENCE_RADIUS`, `FENCE_ALT_MAX`). The low-battery run-out bound (CL-A-FENCE) and the leg length wait for decision D8 (`docs/audits/2026-12-22-preorder-audit.md`).

## 3. Hover-mode time: 141.7 s (D-288)

| Segment | Basis | s |
|---|---|---|
| Climb 0-50 m at 2 m/s | A2 | 25 |
| Hold at 50 m; start the transition within 15 s | flight-procedure limit, EST | 15 |
| Descent 50-6 m at `Q_WP_SPD_DN` 1.2 m/s | D-273 | 36.7 |
| Final 6 m at `Q_LAND_FINAL_SPD` 0.3 m/s | D-273 | 20 |
| Landing detection | ardupilot.org qland-mode.html, read 2026-12-02 | 5 |
| One go-around | flight card 4b | 40 |
| **Total** | | **141.7** |

A derived budget, not a requirement (AM-105). Wind limits: `REQUIREMENTS-A.md` A-P8 and A-P8a.

## 4. Reserve and energy

2,800 mAh 4S pack. Usable = 2.8 Ah x 14.8 V x 0.90 (worn pack) x 0.80 (20 % reserve) = 29.84 Wh. Hover power from `prop_a.py` (x0.93 thrust derate, cant 17 deg, 3 % download, ESC 0.98, x1.10 control margin). The hover budget, both transitions and the climb are taken first; the rest is cruise (CL-A-CRUISE-AVAIL).

## 5. Flight-test basis

Gate order from A2/H2 carried: bench, thrust stand, hanging yaw test, tethered hover, free hover in <= 4 m/s, transition at >= 50 m, 2 laps, back-transition, 20 landings, full mission. Tailsitter transition altitude: see A-P3.
