# T-426: going back to the hover right after the change to cruise

Status: rules written 2026-12-25 04:55, before the flights. The flights follow after T-425.

## What the last round shows

The pilot breaks off 1 s after CRUISE appears: 6 of 6 flights have a motor at full (line 0 s) and one over 0.85 for longer than 0.5 s. That is exactly when a break-off is needed, so "wait 3 s" is no answer.

| Flight | Hover control takes over | Nose then / falls to | Sink then | A motor at full | Over 0.85 | Highest winding current (line 24.94 A) | Height at the switch / lowest |
|---|---|---|---|---|---|---|---|
| `FN7_ab1_1_calm` | +1.70 s | 4.7 / 3.1 deg | 1.6 m/s | 0.30 s | 0.60 s | 12.8 A | 66.5 / 61.7 m |
| `FN7_ab1_1_a20` | +1.60 s | 4.1 / 2.2 | 1.7 | 0.40 | 0.65 | 12.6 | 65.2 / 60.3 |
| `FN7_ab1_1_a340` | +1.60 s | 4.0 / 2.2 | 1.7 | 0.40 | 0.65 | 12.6 | 65.2 / 60.2 |
| `FN7_ab2_1_calm` | +1.70 s | 4.1 / 1.6 | 1.8 | 0.45 | 0.70 | 12.8 | 66.9 / 61.6 |
| `FN7_ab2_1_a20` | +1.60 s | 3.0 / 1.4 | 1.9 | 0.45 | 0.70 | 12.8 | 64.3 / 58.8 |
| `FN7_ab2_1_a340` | +1.60 s | 4.4 / 1.8 | 1.7 | 0.45 | 0.75 | 12.8 | 64.8 / 59.9 |
| after 3 s: `FN7_ab1_3_calm` / `ab2_3_calm` | +1.30 / +1.20 | 14.8 / 13.4 | climbs | 0 | 0.30 / 0.45 | 9.9 / 10.0 | 61.7 / 61.3 |

Roll stays within 8 deg, the pitch rate within 39 deg/s. All six land normally.

**Cause.** ArduPlane lets the wing controller lift the nose first and hands over to the hover control at 32 deg nose-up (`Q_TAILSIT_ANG_VT`) or after a fixed time: (32 - nose angle asked at the switch) / 30 x 1.5 s (`tailsitter.cpp:581`). One second after CRUISE the nose still falls at about 23 deg/s. When the time is up it stands at 4 deg, the aircraft sinks and flies 18 m/s. The hover control then wants to climb and to turn the nose up at once.

## Cure: `entry.lua` gives the nose more time in this case only

When a hover mode is chosen less than 3 s after the script went to CRUISE, the script changes one parameter in RAM and gives it back at 60 deg nose-up, after 5 s, or on the ground.

- **a** (`entry_t426a.lua`): `Q_TAILSIT_ANG_VT` 32 -> 45. The time becomes about 2.4 s; the nose is asked up at 30 deg/s as before
- **b** (`entry_t426b.lua`): `Q_TAILSIT_RAT_VT` 30 -> 20. The time becomes 1.5 times longer; the nose is asked up more slowly

In every other flight nothing is written. In the 461 flights of the round finished at 04:54 no other flight chose a hover mode before 3.1 s.

## Flights (`redesign/qp/A/mechanism/out/T352_tip/run_t426.sh`, 54 flights)

Present script, a and b; break-off 0, 1 and 2 s after the hand-over; 1.981 and 2.02 kg; still air and 2 m/s from 340 and 20 deg.

**Rule:** a cure is taken when it keeps every line in all 18 of its flights and loses no more height than the present script. If both do, the one with the lower highest motor output. If neither does, the script stays as it is and the miss stays named, with the cost above.
**If one is taken:** the stand-in test gets cases for it (a break-off at 1 s, one at 4 s, the script stopping in between, landing with the parameter given back), a second set of flights follows (lost radio, low battery and RTL within the 3 s, highest drag, balance point at both limits), and a fresh reviewer checks the change. The full round is not flown again: the review has to confirm that the new lines do nothing in any other flight.

## Result of the first set (07:50, 54 of 54 flights, exit 0)

Judged with the rules of the round. Worst of 18 flights each:

| Version | Flights with a miss | of these for a motor | Longest at full (0 s) | Longest over 0.85 (0.5 s) | Highest output | Height lost after the switch | Largest lean (40 deg) |
|---|---|---|---|---|---|---|---|
| present script | 9 | 6 | **0.50 s** | **0.75 s** | 1.000 | 5.4 m | 29 deg |
| **a** (`ANG_VT` 45) | 2 | **0** | 0 | 0.50 s, on the line (`a2_1_calm`, `a2_2_calm`) | 0.893 | 5.2 m | 31 deg |
| b (`RAT_VT` 20) | 4 | 3 | 0 | **0.60 s** | 0.936 | 5.2 m | 32 deg |

**By the letter of the rule neither is taken, because a does not keep every line in all 18 flights.** `a1_0_calm` and `a2_0_calm` miss "speed over stall speed after the switch to cruise": 0.99 against 1.00.

**What those two misses are.** In these flights the pilot breaks off at the hand-over itself. The line starts at the pilot's switch, so it reads the speed of the hand-over, 13.7 m/s, before the break-off has done anything. In every other flight it starts one second later, at about 16 m/s. The present script and b have the same miss (`o1_0_a20`, `o2_0_calm`, `b1_0_calm`, `b2_0_calm`). The motors carry part of the weight at that moment, and the angle of attack is 6 deg, half the stall angle. So the line says nothing about the cure. **This reading was made after the result was known.** The fresh reviewer has to accept it; if they do not, the script stays as it is and the miss stays named.

b is out in any case: 0.60 s over 0.85 in three flights.

## Second set (rules written 07:53, before the flights)

**One change:** the script acts up to 4 s after CRUISE instead of 3 (`entry_t426c.lua`). Reason: the airspeed guard goes to the hover 3.2 s after CRUISE when the sensor reads 30 % low (`FN7_sn30_high`), just past the 3 s of version a. (Corrected after review T-429: the 0.10 s at full of that flight comes 2.5 s before the guard acts and has nothing to do with the break-off.) Break-offs in the first 3 s run the same as with a. The stand-in test has a case just inside the new time (it fails with a) and one 0.8 s past it: 59 cases, 0 failures.

`redesign/qp/A/mechanism/out/T352_tip/run_t426b.sh`, 53 flights, with the GPS part of `landing.lua` (T-428) in three of them:

| Group | Flights | What brings the hover |
|---|---|---|
| `ab1_2`, `ab1_3`, `ab2_2`, `ab2_3` | 12 | the pilot, 2 and 3 s after the hand-over (3 and 4 s after CRUISE) |
| `rcq` | 3 | the pilot 1 s after the hand-over, to QHOVER; the radio is lost 1 s later and nobody does anything |
| `rcc`, `low` | 6 | nobody: radio lost, or low battery, 1 s after the hand-over. The aircraft must stay in forward flight as before |
| `crt` | 3 | the critical battery failsafe 1 s after the hand-over (QLAND) |
| `via` | 3 | the pilot, with 0.5 s of rest on RTL |
| `li` | 3 | the pilot, 1.85 kg |
| `cg24.0`, `cg30.35`, low and high drag | 12 | the pilot, 2.02 kg |
| `sn30`, `snoff0` | 8 | the airspeed guard, sensor 30 % low or dead from the start |
| `gps` | 3 | the GPS part of `landing.lua`, GPS lost 1 s after the hand-over |

**Rule:** the script is taken when no flight has a motor at full or one over 0.85 for more than 0.5 s, and every other line is kept. Two exceptions, stated now: "speed over stall speed after the switch" does not count in a flight whose hover comes less than 1 s after the hand-over (reason above, if the reviewer accepts it), and "hand-over completed" does not count in `snoff0` (the guard is meant to stop that flight). `sn30` and `snoff0` do not have to get better in height lost than in FN7.
**If it is not taken:** the present script stays, and "break off right after CRUISE" stays a named miss with its cost.

### Result (10:21, 52 of 53 flights; judged with the rules of the round)

| Group | Flights | Motor at full (0 s) | Over 0.85 (0.5 s) | Height lost | Result |
|---|---|---|---|---|---|
| pilot 2 and 3 s after the hand-over | 12 | 0 | 0.50 s, on the line | 2.6 m | all lines kept |
| 1.85 kg | 3 | 0 | 0 | 4.3 m | all lines kept |
| **balance at 24.0 mm (forward limit), 2.02 kg** | 6 | **0.20 to 0.70 s in all six** | **0.55 to 0.90 s in all six** | 8.5 m | **misses** |
| balance at 30.35 mm | 6 | 0 | 0.45 s | 4.2 m | motors kept |
| radio lost 1 s after the break-off, QHOVER | 3 | 0 | **0.55 s** in one | 6.4 m | **misses** by 0.05 s |
| break-off with 0.5 s of rest on RTL | 3 | 0 | **0.55 s** in one | 4.8 m | **misses** by 0.05 s |
| radio lost or low battery in cruise (6), critical battery (3) | 9 | 0 | 0.45 s | - | motors kept; forward flight goes on as before in the first six |
| airspeed sensor 30 % low, or dead | 8 | 0.10 s in two (`sn30_high`), at the hand-over itself, 2.5 s before the guard acts: not the break-off | 0.45 s | 0 | motors kept after the break-off |
| GPS lost 1 s after the hand-over | 2 | 0 | 1.30 s in one, 18 s later, when the simulated pilot takes the sticks (`docs/audits/2026-12-25-T428-gps-lost.md`) | 0 | motors kept in the break-off |

One flight is missing: in `gps_calm` the simulator stopped answering after 122 s (time-out of the connection, not a flight event).

**By the rule version c is not taken as a cure.** With the balance point at the forward limit one motor still runs at full for up to 0.70 s.

### The present script at the ends of the balance range (10:38, 12 flights `T426p_*`, 2.02 kg, break-off 1 s after the hand-over)

Flown to put a price on the miss. **It is much worse than round FN7 showed, because the round flew this break-off only at the predicted balance point.**

| Balance point, drag | Script | Motor at full (0 s) | Over 0.85 (0.5 s) | Height lost (10 m) | Largest roll in the first 4 s | Lean (40 deg) |
|---|---|---|---|---|---|---|
| **24.0 mm, high** | present | **1.90 s** | **2.10 s** | **12.1 m** | **62 deg** | **40.4** |
| 24.0 mm, high | c | 0.70 s | 0.90 s | 8.5 m | 7 deg | 30.2 |
| 24.0 mm, low | present | 1.20 s | 1.30 s | 7.5 m | 26 deg | 30.9 |
| 24.0 mm, low | c | 0.40 s | 0.65 s | 7.0 m | 4 deg | 30.2 |
| 30.35 mm, high | present | 0 | 0.65 s | 4.2 m | 5 deg | 30.2 |
| 30.35 mm, high | c | 0 | 0.35 s | 4.2 m | 4 deg | 30.1 |
| 30.35 mm, low | present | 0 | 0.50 s | 3.6 m | 4 deg | 30.2 |
| 30.35 mm, low | c | 0 | 0.45 s | 3.7 m | 4 deg | 30.1 |

In `T426p_cg24.0_high_a340` two motors stand at full for almost 2 s and a third one is near its lower end. Nothing is left to hold the roll, the aircraft goes to 51 deg of bank and sinks at 4.6 m/s. All 12 land. This is close to a loss of control, and D-293 says "at 24.0 mm every flight limit is met". For this break-off that is not true.

**Why (measured on 30 break-offs of both sets):** the wing gets 1.5 to 1.8 s to pull the nose up. At 27 mm it reaches 3 to 4 deg, at 30.35 mm 9 to 12 deg, at 24.0 mm it is still at -2 to 0 deg, with 17.5 to 18.9 m/s. The pitch control has only just started, and it needs more elevon at a forward balance point than it has built up. The motors then have to lift the nose against the wing at 18 m/s. In a normal return the wing starts from trimmed level flight and gets the nose much higher in the same time.

### Third look: give the wing longer (written 10:40, before the flights)

I had written "no third version". That was before the 12 flights above. A miss that costs 62 deg of roll cannot stay without another try, so this is a change of plan, made after a result, and named as one.

- **Idea, from the cause:** let the wing go on until the nose is really up. The same code as version c, with one number changed: `Q_TAILSIT_ANG_VT` 60 or 75 instead of 45, only after an early break-off. The hover control then takes over after 3 or 3.8 s at the latest instead of 2.3.
- **Trial, 24 flights** `T426d_*`: 45, 60 and 75, each at the worst cases and with a break-off at 1, 2 and 3 s. They choose the number. **They prove nothing**, because the number is chosen on them.
- **Then a new set** with other gust patterns and wind directions, and the full list of the second set. Its rule is the one above, unchanged: no motor at full after the break-off, none over 0.85 for more than 0.5 s, every other line kept.
- If no number does it: version c or the present script goes to the reviewer with both columns of the table above, and the miss stays named with its price. No fourth idea.

### Result of the trial (11:11, 24 of 24 flights) and the numbers chosen

Worst value over the flights of a row. 2.02 kg. Motor at full after the break-off was 0 s in every flight at 60 and 75. Limits: over 0.85 at most 0.5 s, pitch use at most 0.60.

| Break-off after the hand-over | Balance point | 45 (version c): over 0.85 / pitch use | 60 | 75 |
|---|---|---|---|---|
| 1 s | 24.0 mm, high drag | **0.90 s** (full 0.70 s) / 0.446 | **0.55 s** / 0.483 | 0.40 s / 0.538 |
| 1 s | 24.0 mm, low drag | **0.60 s** (full 0.30 s) / 0.410 | 0.45 s / 0.443 | 0.40 s / 0.483 |
| 1 s | 27.06 mm | 0.50 s / 0.410 | 0.45 s / 0.448 | 0.35 s / 0.517 |
| 1 s | 30.35 mm | 0.45 s / 0.365 | 0.40 s / 0.423 | 0.35 s / 0.498 |
| 2 s | 24.0 mm | 0.50 s / 0.441 | 0.20 s / 0.499 | 0.05 s / 0.560 |
| 3 s | 24.0 mm | 0.40 s / 0.478 | 0.35 s / 0.547 | 0.30 s / **0.645** |
| 3 s | 27.06 mm | 0.45 s / 0.431 | 0.35 s / 0.505 | 0.25 s / **0.603** |

Height lost at most 8.6 m, roll at most 6 deg, lean at most 30.3 deg in all 24.

**No single number keeps both lines.** Right after the hand-over the nose is level and needs the long pull. From 3 s on the speed is 19.5 m/s, the same pull needs more elevon, and it runs into the pitch line. So the script takes **75 in the first 2 s after CRUISE and 60 from 2 to 4 s** (`entry_t426f.lua`, 61 script cases pass; the case for the second number failed on the script with one number first). This is the same idea with two numbers instead of the one I had announced. The two numbers and the 2 s step are chosen on these 24 flights, so these flights are no proof.

### Confirming set (written 11:12, before the flights)

`run_t426f.sh`, 76 flights `T426f_*`: break-off after 0, 1, 1.5, 2, 2.5, 3, 3.8, 5 and 8 s (both sides of the 2 s and 4 s steps, and later, where the script does nothing and this balance point had not been flown either), balance point 24.0, 27.06 and 30.35 mm, low and high drag, 1.85, 1.98 and 2.02 kg, calm and gust patterns 2, 3 and 4 from 350, 20 and 0 deg, radio lost and low battery right after the change, the switch resting on RTL on the way, airspeed sensor 30 % low and at zero, GPS lost 3 s after the break-off with the new landing script.

**Rule, unchanged:** no motor at full after the break-off, none over 0.85 for more than 0.5 s, every other line of the round kept. A flight that breaks the rule is a miss whatever the present script does in the same case. If a miss lies in a stretch where the script does nothing (5 and 8 s), it is a finding about the present design and goes to the reviewer as one. If the script itself misses: no further number. The reviewer gets the present script, version c and this one side by side.

### Result of the confirming set (12:30, 75 of 76 flights)

`T426f_gps_calm` stopped with a program error of mine (no wind direction in a calm flight); it is flown again as `T426g_gps_f_calm`.

| Question | Answer |
|---|---|
| Motor at full after the break-off (0 s) | **0 s in all 75** |
| Motor over 0.85 (0.5 s) | **0.45 s at most** (`b1_cg24.0_low_calm`, `b2_cg24.0_high_calm`, `b3.8_` and `b5_cg24.0_high_calm`) |
| Hover lean (40 deg) | 36.1 deg at most (`rcc_a350_s2`), otherwise 31 |
| Pitch use (0.60) | 0.587 at most, thin (`sn30_high`, 3.3 s after the airspeed guard chose the hover); 0.578 in `sn30_low_w`, otherwise 0.567 |
| Roll while the nose is under 75 deg | 18 deg at most, with the nose at 57 to 59 deg (two `b0` flights, `b3.8_cg24.0_high_calm`); 20 deg in `via_a20_s3`, from the RTL turn |
| Lowest height after the break-off | 47 m, sensor 30 % low; otherwise 56 m |
| Height lost after the switch to cruise (10 m) | **one over the line: 10.65 m** (`via_a20_s3`: the switch rests 0.5 s on RTL on its way back). Next: 9.91 m (`b1_cg24.0_high_a20_s3`), 9.69 m (`rcq_a20_s3`) |

Other lines missed, none by the motors:

- `b0` (3): speed 0.92 to 0.99 x stall speed. The hover is chosen in the moment of the hand-over, where the motors still carry part of the weight. Exception named before the second set, for the reviewer to accept or refuse.
- `sn30` (3): height lost 15.5 to 18.6 m, line 10. The dive of a sensor that reads 30 % low (R32), most of it before `landing.lua` answers.
- `sn30_high_w`, `snoff0` (5): "hand-over completed". `landing.lua` stops these flights before it, as it should.
- `crt` (3): "time to 1.3 Vs". A false miss of the judge (T-431 F5): it ends the forward part 4 s before "Transition VTOL done", which is 0.4 to 1.1 s after CRUISE here. In the logs 17.95 m/s is reached 6.9 to 7.2 s after the nose starts down (line 15 s). The rule is not changed; the reviewer accepts the three.

**By the rule:** the motor lines hold in every flight, at every balance point and at every moment tried, also at 5 and 8 s where the script does nothing. One flight breaks another line of the round by 0.65 m, so the script is **not without a miss** and the reviewer decides with the versions side by side. No further number is tried.

### Side by side (12:31, `run_t426g.sh`)

Same case in every row: balance point 24.0 mm, high drag, 2.02 kg, hover chosen 1 s after the hand-over, 2 m/s of wind from 20 deg with the same gusts (`a20_s3`), in the last row from 350 deg (`a350_s2`). Finished 13:07. In each cell: motor at full / motor over 0.85 / height lost after the switch to cruise. Lines: 0 s / 0.5 s / 10 m.

| The pilot | Present `entry.lua` | Version c (45 deg, 4 s) | **Version f (75 / 60 deg)** |
|---|---|---|---|
| moves the switch to position 6, resting 0.5 s on RTL | 2.40 s / **4.00 s** / **39.7 m** | 0.80 s / 1.00 s / 10.9 m | **0 s / 0 s / 10.65 m** |
| moves it to position 6 at once | 1.55 s / 1.60 s / 10.55 m | 0.65 s / 0.85 s / 9.6 m | **0 s / 0.25 s / 9.9 m** |
| moves it to position 4 (QHOVER) and loses the radio | 1.55 s / 1.75 s / 13.9 m | 0.70 s / 0.90 s / 9.8 m | **0 s / 0 s / 9.7 m** |
| as row 2, other wind | 1.55 s / 1.65 s / 9.4 m | 0.60 s / 0.80 s / 8.1 m | **0 s / 0 s / 7.6 m** |

**The first row is a near crash with the present script.** The motors take over with the nose at 1 deg and 15 deg of roll left from the RTL turn. The nose drops to 27 deg under the horizon, the aircraft rolls over, sinks at up to 13 m/s and passes **4.5 m over the ground** (`T426g_via_o_a20_s3`, lowest height in forward flight; line 15 m). It started at 67 m. Round FN7 did not show this, because it flew the early break-off only at the predicted balance point and without the switch resting on RTL.

Version f is best on both motor lines in every row. Its one miss, 0.65 m of height in row 1, is 0.25 m less than version c and 29 m less than the present script. Most of that height is lost before the hover control has the aircraft, whatever the script does: the nose is still falling when the switch moves.

**Calm flight with the GPS lost (`T426g_gps_f_calm`, the one that stopped):** no line missed.

**My recommendation to the reviewer: take version f** and list the 10.65 m as a named miss. The card says "turn the switch straight through to position 6". That path passes RTL, and a hand can rest there; with the present script that slip is the near crash above, with version f it costs 0.7 m of height more than a clean turn.

## Review and decision (13:33)

The fresh review T-431 (`docs/audits/2026-12-25-T431-second-review.md`) takes **version f**, accepts the `b0` and `crt` flights, and keeps 10.65 m as a named miss. One fix came first (F1): the script read the normal value of `Q_TAILSIT_ANG_VT` at its start. A script killed inside the 5 s would have left 75 behind, and a restart would have taken 75 for the normal value. Now 32 is written out, a value left behind is put back at the start, and the screen says so. Two more test cases, one of them failed before. The file is `redesign/qp/A/sitl/lua/entry_t430.lua`, installed as `entry.lua` for the supplement T-430.

**Never flown:** a nose that comes up faster than in the simulation. With 75 deg the wing control then keeps the aircraft up to 75 deg. The first real break-off is made at height (TEST-PLAN).
