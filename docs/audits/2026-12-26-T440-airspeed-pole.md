# T-440: the airspeed probe on a pole on a car, written down and priced

2026-12-26, on paper. Nothing bought, nothing built. Answers Dillon's question in AM-467: "is the pole from a car accounted for in the budget?" Corrected the same day after the reviews T-442 and T-443 (`2026-12-26-T442-review.md`, `2026-12-26-T443-second-look.md`).

**Short answer: no.** The papers said $0. The parts list has the electronics and an allowance for wood, but nothing that holds a pole on a car. The set described here costs **$26.27** with tax, and the list has **$0.46** left. If the third servo goes, that frees $15.42, and the set is **still $10.39 short**. A cheaper one for **$10.19** fits only without the third servo, and only if a spare piece of the wood allowance can be the pole: not checked.

**The $15.42 of the servo are also the only money for price rises.** 33 of the 81 lines ($340.92) have no confirmed price. What goes into the pole is gone for that.

The 2.7 % in the papers was also incomplete: it did not count the car. The car adds 2 to 4 %, but **to the safe side**, if the probe stands above the roof.

## What it is for

The first level flight waits for 1.0 m/s of wind or less, because after the water test on the bench the sensor may still read up to 6 % too high, and the aircraft would fly slower than the screen says (D-308). Calibrated before that flight, the normal limit of 2.0 m/s holds. One calm hour then comes on 72 / 79 % of the mornings instead of 40 / 52 % (Oakland / Concord; `2026-12-25-T425-first-flight-wind.md`). It concerns **one flight**. With 5 booked mornings a week it is about 1.6 days (EST).

## How far from the car

The car pushes the air away. The probe feels that too.

| Where | Error of the air speed there | Source |
|---|---|---|
| 2.59 m above the truck, driving straight | 2 % too fast | Hanlon and Risk 2020, Atmos. Meas. Tech. 13, 191, doi 10.5194/amt-13-191-2020, section 3.1, flow calculation of a pick-up truck, 0.3 m behind the cab; read 2026-12-26 |
| 4.36 m above the truck | 1 % too fast | same |
| Air from the side: height needed for 2 % | 2.67 m at 5 deg, 2.87 m at 10 deg, 3.28 m at 20 deg, 4.04 m at 40 deg | same, table 2 |
| 1.8 m above the roof of a van | over 4 % too fast, over 9 % with wind from the side | Houston et al. 2016, as quoted in the preprint EGUsphere 2026-2441; the original was not read |
| Under about 0.17 m above the roof | too slow | Hanlon and Risk 2020 |
| **Ahead of the bumper** | **too slow**: about 9 % at 2 m, 4 % at 3 m, 1 % at 5 m | own estimate (EST, `car440.py`). **No source found: unknown** |
| Beside a window | - | no source found: unknown |

A team car is not that truck, and another place on the roof is not that place. These figures are a guide and not a measurement.

**Which way the error goes decides whether it is dangerous:**

- **Above the roof** the air is faster than the car. The sensor shows more than the GPS, we turn it down, and later the aircraft flies **faster** than the screen says. That is away from the stall.
- **Ahead of the bumper** it is the other way round, towards the stall. **So the probe goes above the roof and never in front of the car.**
- **Anything right behind the probe** also slows the air, towards the stall. A box with the electronics straight behind it would cost about 4 % (CALC). So the box hangs lower on the pole, and nothing thicker than 20 mm sits between the probe and the pole.

## What is left after the calibration

At 18.5 m/s, all EST or CALC (`car440.py`):

| Part | Size | Direction |
|---|---|---|
| Wind changes by 0.5 m/s between the run out and the run back | 1.35 % for one pair of runs, 0.7 % for four pairs | either way |
| The sensor is not straight (the ratio differs between low and high speed) | up to 1.5 %, if the water test TP-24 b passes its 3 % line. Without that test the data sheet allows 34.5 Pa, about 8 % | either way |
| GPS speed | 0.3 % | either way |
| Box, pole and thin arm behind the probe, placed as below | 0.7 % | towards the stall |
| Air density | -0.9 % at 10 deg C, +1.7 % at 25 deg C, **if it is not corrected**. The evaluation below corrects it | - |
| Car, probe 2.6 m or more above the roof | 2 % or less | safe |
| Car, probe 1.8 m above the roof | 3 to 4 %, more with side wind | safe |
| Wing of the aircraft, which the pole does not see | about 2 % at cruise (own flow calculation, `wing440.py`; upper figure, the real wing tip does less) | safe |

- **Towards the stall: about 2.2 % (root of the squares), 3.9 % if all of it adds up**, before the safe 2 % of the roof. The simulated flights with a calibrated sensor carried 2.5 % that way. They kept the lowest-moment line (1.13) in 256 of 256; two of them missed the turn line by a hair, 1.200 and 1.203 against 1.21 (T-425).
- **Towards too fast: up to 1.35 + 1.5 + 0.3 + 2 + 2 = 7.2 %.** The aircraft then really flies at up to 19.9 m/s while the screen says 18.5. Its never-exceed line is 21.6 m/s, for the fastest moment. In the T-425 flights the peaks were about 1.4 m/s over the held speed, so about 21.3 m/s here (EST): thin, but kept. The rest of the cost is energy and range.
- **The two level legs in flight (TEST-PLAN TP-24, step c) stay necessary.** Only they see the wing.
- **The wing's share is new in its size.** `knowledge/2026-12-24-airspeed-error.md` had +/- 3 % without a direction. By this calculation the wing slows the air at the probe by about 2 % at cruise and by nothing near the stall. Step c corrects it for cruise. Near the stall the sensor then reads 1 to 2 % too high (CALC).

## The set-up

| Question | Answer |
|---|---|
| Pole | Steel conduit 3/4 in x 10 ft (3.05 m), upright on the roof. The top is about 4.5 m above the road (car height 1.45 m, EST) |
| How it is fixed | A wooden cross on the roof, 1.1 m along the car and 0.55 m across, on foam, an upright of 0.45 m and an arm of 0.30 m for the probe: 2.40 m of one 2.44 m stud. **The arm is cut down to a strip of 20 x 20 mm:** the full stud right behind the probe would cost 1.5 % towards the stall, the strip 0.2 %. The pole is clamped to the upright, so 2.6 m of it are free. Two straps go over the cross and through the inside of the car |
| Load | At 20 m/s: 20 N on the free part, 30 N m at the clamp, 67 MPa, the top bends 52 mm (`car440.py`) |
| Probe | At the top, pointing forward, on the thin arm: static holes 0.285 m ahead of the pole |
| What runs the sensor | **Loose electronics, not the aircraft.** The aircraft's wing would lift at that speed, and it is the only one |
| Which electronics | Flight controller V03, GPS V04, airspeed sensor V05, card V07, one flight pack W01, in a foam box **on the pole, 0.3 m below the probe**. The kit tube is 0.5 m long and just reaches. No cable runs down |
| Power | The flight pack through its own plug |
| Log | On the card, all by itself: `LOG_DISARMED` 1, no arming, no propellers, no motors connected. Fields `ARSP.Airspeed` and `GPS.Spd`, and the air pressure from the barometer. Nobody reads numbers while driving |
| Evaluation | True speed = half of (GPS speed one way + GPS speed the other way), times the root of (air density of the day / 1.225). Pressure from the log, **temperature of the air in the shade** (weather report or thermometer): the board is warmer than the air, and 10 degrees are 1.7 %. New `ARSPD_RATIO` = old x (true / shown)^2. Do it for each speed. The density step was missing in TP-24 step c as well, added today |
| **Wind** | **Hand reading 2.0 m/s or less, and the pairs agree within 0.5 m/s; else repeat (EST).** It can be any calm hour on a lot, it does not take a booked field morning |
| When | After the main order is in (about 29 January, EST) and before the probe is glued into the wing (build step E1) |

**Speed and length of the lot.** Gather speed at 2 m/s2, hold for 8 s, brake at 3 m/s2, 50 m to spare:

| Speed | Straight needed |
|---|---|
| 12 m/s (27 mph) | 206 m |
| 15 m/s (34 mph) | 264 m |
| 18.5 m/s (41 mph) | 341 m |
| 20 m/s (45 mph) | 377 m |

**If the lot is short, runs at 12 and 15 m/s are enough only after the water test has shown that the sensor is straight.** Four pairs, two at each speed, are 8 runs. Slow runs cost accuracy: the wind share of one pair is 1.7 % at 15 m/s and 2.1 % at 12 m/s, and 1 Pa of zero error is 0.4 % and 0.6 %. Zero the sensor with the probe covered before and after.

**Who does what:** one drives and looks only at the lot. One sits beside the driver and calls the speed and the end of the lot. One stands outside, watches the pole and the lot, and can stop the run. The top is 4.5 m high: no wires, branches, gates or lamps on the way. Closed private lot with permission, never a public road. **Which lot and whose car: not known.** About 3 h for three people, 9 team hours (EST).

## What the parts list has and what it does not

| Part | In `BOM-A.csv` | Missing, with tax |
|---|---|---|
| Flight controller, GPS, sensor with probe, card, pack | yes: V03, V04, V05, V07, W01 | - |
| Plugs, cable ties, tape, foam for the box | yes: W14, W17, C06, R01 | - |
| Anemometer | yes: G05 | - |
| Pole | wood only, inside an allowance (G03, $25 EST, one panel and one stud, already shared by the test stands and the wind pole) | steel conduit $10.59 -> **$11.68** |
| Straps, two, 10 ft | no | $5.98 -> **$6.59** |
| Wood for cross, upright and arm, one 2 x 4 in x 8 ft | no | $3.26 -> **$3.59** |
| 4 pipe clamps with screws | no | $4.00 EST -> **$4.41** |
| **Together** | | **$26.27** |
| Car, fuel, lot | no | - |

Prices: conduit from friedmanshome.com, straps and wood from homedepot.com, all from the text of a search on 2026-12-26. The shops' own pages refused to be read, so **each price needs a look by hand**. Tax 10.25 % as in `bom_a.py`. No shipping: bought in a shop.

| Set | With tax | With the $0.46 left | If the third servo goes ($15.88) |
|---|---|---|---|
| **As described** | **$26.27** | does not fit | **does not fit, $10.39 short** |
| Straps and one stud only, pole from the wood allowance (2 x 2 in x 8 ft: about 2.3 m above the roof, 2.3 % from the car) | $10.19 | does not fit | fits, $5.69 left for every price rise. Whether a spare piece is there: not checked |

Without the third servo a broken servo comes out of the crash reserve, which still holds one.

If the flying field turns out to be an FAA-recognized one, the Remote ID module is not needed and $40.78 come free. Then the described set fits and the servo stays.

## The two ways side by side (Dillon decides)

| | Pole on a car | Bench test only, then the calm first flight (as planned now) |
|---|---|---|
| Money | $26.27, or $10.19 with spare wood. The third servo goes, and with it the buffer for price rises | $0 |
| Time | 9 team hours, one calm hour on a lot | about 1.6 more days of waiting for calm air |
| Sensor before the first level flight, towards the stall | about 2.2 %, 3.9 % if all adds up | 6 % |
| Wind for that flight | 2.0 m/s | 1.0 m/s; 0 of 18 simulated flights missed the turn line, the lowest just on it |
| New risk | a 4.5 m high pole on a moving car | none |

Files: `redesign/qp/A/mechanism/out/T440_pole/car440.py`, `wing440.py` and their `.txt` outputs.
