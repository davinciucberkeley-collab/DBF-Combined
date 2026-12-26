# Mission definition, concept A (scaled quad tailsitter)

**Provisional until TP-1.** Hover watts come from a model; one measured figure for a similar motor is higher (384 W, `docs/audits/2026-12-22-audit-verification-V1.md`). TP-1 settles it.

Current numbers live in `proofs/out/CHAIN.md` (claim ids below). Drag is the audited build-up (CL-A-DRAG-AREA, 0.0336 m2, middle case). Need 132.3 s (CL-A-CRUISE-NEED), hover budget 136.7 s (CL-A-HOVER-BUDGET), available: CL-A-CRUISE-AVAIL and, at the highest drag estimate with 3 % more mass, CL-A-CRUISE-AVAIL-HIGH. Decisions D-290 (AM-458) and D-300. All EST until flown. History: `../../params/CHANGE-LOG.md`.

## 1. Speeds

Air density 1.20 kg/m3 (stall and cruise). Cruise 18.5 m/s (D-300; A.param `AIRSPEED_CRUISE` 18.5, never exceed 21.6 m/s). 1.3 Vs at the predicted mass: 17.96 m/s (CL-A-STALL-PRED, CLmax 0.75 EST, thin; TP-11 measures CLmax).

## 2. Cruise racetrack (same segments as A2)

| Segment | Basis | s |
|---|---|---|
| Settle to trimmed cruise after the transition | A2 EST | 15.0 |
| 2 laps | H2 gate 1i precedent | 67.0 |
| 1 go-around lap | flight card 4b | 33.5 |
| Run-in into the wind, <= 1/2 lap | flight card 4b | 16.8 |
| **Total needed** | | **132.3** |

Bank 25 deg: R = 18.5^2 / (9.807 tan 25) = 74.8 m (CL-A-CRUISE-RADIUS). Legs 75 m: one lap is 620 m, 33.5 s, the same time as 30 deg with 120 m legs. Laps at 45 m height, no turn under 40 m (D-300). Until D-290 the need was set on a 300 m reference leg that no flight would use (201.6 s); with the audited drag that need could not be met.

**Fence.** Radius 215 m, altitude 110 m (A.param `FENCE_RADIUS`, `FENCE_ALT_MAX`). A normal flight stays within 191 m of home; after several faults at once at the fence the farthest simulated point is 334 m (CL-A-CLEAR-CIRCLE). Keep 350 m clear.

## 3. Hover-mode time: 136.7 s (D-290, D-300)

| Segment | Basis | s |
|---|---|---|
| Climb 0-35 m at 2 m/s | A2 | 17.5 |
| Hold at 35 m; start the transition within 15 s | flight-procedure limit, EST | 15 |
| Descent 53-6 m at `Q_WP_SPD_DN` 1.2 m/s (laps at 45 m, D-300; 8 m allowed for height gained in the back-transition, the final simulations gain under 2 m) | D-273, D-300 | 39.2 |
| Final 6 m at `Q_LAND_FINAL_SPD` 0.3 m/s | D-273 | 20 |
| Landing detection | ardupilot.org qland-mode.html, read 2026-12-02 | 5 |
| One go-around | flight card 4b | 40 |
| **Total** | | **136.7** |

The budget counts a descent from the 45 m of the laps; the return starts at 45 m, as flown in the last simulated round (D-312; the descent to 35 m on the last leg is dropped: a 75 m leg is too short for it). A derived budget, not a requirement (AM-105). Wind limits: `REQUIREMENTS-A.md` A-P8 and A-P8a.

## 4. Reserve and energy

2,800 mAh 4S pack. Usable = 2.8 Ah x 14.8 V x 0.90 (worn pack) x 0.80 (20 % reserve) = 29.84 Wh. Hover power from `prop_a.py` (x0.93 thrust derate, cant 17 deg, 3 % download, ESC 0.98, x1.10 control margin). The hover budget, both transitions and the climb are taken first; the rest is cruise (CL-A-CRUISE-AVAIL). Cruise power: drag build-up and the APC propeller table at forward speed, averaged over the straight legs and the 25 deg turns (D-300).

## 5. Flight-test basis

Gate order from A2/H2 carried: bench, thrust stand, hanging yaw test, tethered hover, free hover in <= 2.5 m/s, transition from 35 m in <= 2.0 m/s (read at 2 m), 2 laps, back-transition, 20 landings, full mission. Tailsitter transition altitude: see A-P3.
