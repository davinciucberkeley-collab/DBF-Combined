# T-425: wind limit of the first level flight (sensor not calibrated yet)

Status: rules written 2026-12-25 04:46, before the flights; 90 of 90 flown and judged 07:32, result below. Reviewed in T-429: pass.

## What the last round showed (434 of 682 flights judged, 04:40)

The first level flight is flown with the airspeed sensor as it comes from the bench. The simulation lets it read 5.8 % high (`P:SIM_ARSPD_RATIO=1.78` against `ARSPD_RATIO` 1.9936), so the aircraft flies slower than it thinks. After the calibration the simulation keeps an error of 2.5 % (`1.896`, `env7.sh`).

| Flights with turns | Wind at the hand | Number | Lowest moment, x stall speed (line 1.13) | Median in the turns (line 1.21) |
|---|---|---|---|---|
| Sensor not calibrated, 1.99 kg | 2.0 m/s | 9 | **1.108; 7 of 9 miss** | **1.206; 6 of 9 miss** |
| Sensor not calibrated, 1.99 kg | none | 3 | 1.152 | 1.222 |
| Sensor calibrated, 1.981 kg | 0 or 2.0 m/s | 158 | 1.140 | kept, except the two gust tests at 37.5 deg of bank |
| Sensor calibrated, 2.02 kg | 0 or 2.0 m/s | 98 | 1.132 | 1.200 and 1.203 in two flights that break off in the first turn |

## What the rule says

T-421 page, section 9, written before the round: a miss at 1.99 kg or less lowers the wind limit for laps to the highest wind below the lowest wind that had a miss. Every miss here has the same cause, the sensor before its calibration. No flight with a calibrated sensor went under 1.13.

**Reading of the rule, made after the misses were known** (so the fresh reviewer has to agree, and Dillon can veto it): the lower limit holds for every flight **before the airspeed sensor is calibrated**. If one flight with a calibrated sensor at 1.99 kg or less misses 1.13 in the rest of the round, this reading falls and the limit goes down for all laps.

## Cures compared (written 04:50, before the flights)

| | Setting | Wind at the hand | Mornings with two hours in a row under it, Oakland / Concord, 7 to 11 h, February to April | With at least one hour |
|---|---|---|---|---|
| A | as now, 18.5 m/s | 1.0 m/s | **13 % / 24 %** | 40 % / 52 % |
| B | as now, 18.5 m/s | 1.5 m/s | 45 % / 55 % | 65 % / 73 % |
| C | `AIRSPEED_CRUISE` 19 for the first level flight | 2.0 m/s, as every other transition | 58 % / 61 % | 72 % / 79 % |

Source of the shares: `redesign/qp/A/mechanism/out/T352_tip/wx390.py` with the limits 0.5 to 2.5 m/s, Iowa State ASOS archive, read 2026-12-25 (446 and 444 mornings). Airports report less than 3 knots as calm, so 0.5 and 1.0 m/s give the same share.

"Still air" costs mornings. Two calm hours are rare: about 8 booked mornings for one (1 / 0.13, EST). The first level flight is one flight of a few minutes, though, and one calm hour is enough for it: about 2 to 3 booked mornings (1 / 0.52 to 1 / 0.40, EST, one report an hour).

C works because the aircraft then flies at 19 / 1.058 = 17.96 m/s of true speed with the worst sensor. That is what every later flight has (18.5 / 1.026 = 18.03). Its price: with a sensor that reads 5.7 % low the aircraft flies at up to 20.1 m/s, needs more throttle and turns wider. So C is also flown with that sensor.

### Added 04:55, before the flights: the sensor may also read low, and other ways

The bench check leaves about 1.0 m/s either way (6 %, `2026-12-24-T390-cruise-rule.md`). So every cure is also flown with a sensor that reads 5.7 % low (`P:SIM_ARSPD_RATIO=2.24`).

| Cure | True speed held, sensor 5.8 % high / right / 5.7 % low | Speed line for a sensor that is right: setting + 0.5 <= 19.2 m/s | Never-exceed line 21.6 m/s with the worst sensor |
|---|---|---|---|
| A, B (18.5) | 17.5 / 18.5 / 19.6 m/s | 19.0, kept | 19.6, kept by 9 % |
| C (19) | 18.0 / 19.0 / 20.1 m/s | **19.5, missed** | 20.1, kept by 7 % |

- **C misses a line by calculation.** The T-390 page says the same of 19 m/s for every flight. So by the rule below C cannot be taken, whatever its flights show. They are flown for the comparison only. This was not in the table of 04:50.
- 19.2 m/s is the line for the speed the autopilot holds. A and B with a sensor that reads low hold 19.6 m/s, 0.4 over it. For that case the T-390 table sets the never-exceed line, because only `THR_MAX` limits the speed then. It is named here so that nobody finds it later.

**Smaller bank for that one flight: does not fit the fence (hand calculation).** Radius r = V^2 / (g tan bank). The first turn starts 46 m past home (from the 163 m the still-air flight reaches: root(x^2 + 75^2) + 75 = 163). Farthest point = root(46^2 + r^2) + r.

| Bank | r at 18.0 / 19.6 m/s | Farthest point | Fence 215 m | Gain in the turn, root(cos bank) against 25 deg |
|---|---|---|---|---|
| 25 deg | 71 / 84 m | 155 / 180 m; flown with a sensor that reads low: 194 m (`T425_al_low_a340`) | fits | - |
| 20 deg | 91 / 108 m | 193 / **225 m** | crossed with a sensor that reads low | +1.8 %: 1.108 becomes 1.128, still under 1.13 |
| 15 deg | 123 / 146 m | **254 / 299 m** | crossed | +3.2 % |

Neither the fence nor the gain allows it, so it is not flown.

**D. Calibrate the tube on a pole from a car on a closed lot** (`2026-12-24-T390-cruise-rule.md`, section 2, way b): error about 2.7 % (EST), $0 (**corrected 2026-12-26, T-440: $26.27 that the parts list does not have, and the car adds 2 to 4 % to the safe side**). Then the first level flight has the sensor of all later flights, which kept 1.13 in 256 of 256. It needs a car, a closed lot and two more people (T-440), so it is a safety question for the team and stays Dillon's choice. It is the way out if A or B costs too many mornings.

## Check flights (`redesign/qp/A/mechanism/out/T352_tip/run_t425.sh`, 90 flights)

All with wind that grows with height and gusts of 0.26 times the hand wind, wind from 340, 0 and 20 deg, three drags. Gust seed 5 gave the lowest values of the round at 2.02 kg.

- **A**, 18 flights at 1.99 kg, 1.0 m/s, seeds 1 and 5. 6 more at 2.02 kg. 3 at 2.02 kg with a calibrated sensor that break off in the first turn
- **B**, 18 flights at 1.99 kg, 1.5 m/s
- **C**, 18 flights at 1.99 kg, 2.0 m/s, sensor 5.8 % high. 9 flights with the sensor 5.7 % low, three of them without wind
- **A and B with the sensor 5.7 % low**, 9 flights each, seed 5

**Which one is taken:** a cure counts only when every line of the card is kept in every one of its flights. B if it passes: no new setting, and the first level flight in less wind is wise anyway. Otherwise C. Otherwise A. If A fails too, the first level flight waits for a hand reading under 0.5 m/s, and that is flown the same way.
**At 2.02 kg:** a miss there means no level flight over 1.99 kg before the calibration.

## Result (07:30, 90 of 90 flights, exit 0)

Judged with the rules of the round (`T353_table/results_t353.py` 1638994d, `final_t353.py` 056ad74d).

| Cure | Flights | With a miss | Lowest moment (1.13) | Lowest median (1.21) | Fastest (21.6 m/s) |
|---|---|---|---|---|---|
| **A**, 18.5 m/s, wind 1.0 m/s, sensor 5.8 % high, 1.99 kg | 18 | **0** | **1.1303** (`low_a340_s5`) | 1.216 (`low_a340_s1`) | 20.2 |
| A, sensor 5.7 % low | 9 | 0 | 1.175 | 1.258 | 20.6 |
| A at 2.02 kg, sensor 5.8 % high | 6 | **3** | 1.113 (`m2_low_a340`) | 1.208 | 20.1 |
| **B**, 18.5 m/s, wind 1.5 m/s, sensor 5.8 % high, 1.99 kg | 18 | **2** | 1.125 (`b_low_a0_s5`) | 1.209 (`b_mid_a340_s1`) | 20.4 |
| B, sensor 5.7 % low | 9 | 0 | 1.173 | 1.253 | 20.8 |
| C, 19 m/s, wind 2.0 m/s, sensor 5.8 % high | 18 | 0 | 1.144 | 1.226 | 20.6 |
| C, sensor 5.7 % low | 9 | 0 | 1.153 | 1.247 | 21.5 |
| Sensor calibrated, 2.02 kg, wind 1.0 m/s, break-off in the first turn | 3 | 0 | 1.181 | 1.211 | 19.8 |

**By the rule: B misses twice, so it falls. C misses the 19.2 m/s line by calculation, so it falls, although all 27 of its flights are clean. A is taken: 1.0 m/s at the hand (60 s mean), 1.99 kg at most, until the airspeed sensor is calibrated (D-308).** The three misses at 2.02 kg mean: no level flight over 1.99 kg before the calibration.

**A has no margin in the lowest moment: 1.1303 against 1.13.** One of 18 flights sits on the line; the next lowest is 1.137. Another gust pattern could go under it. What still stands behind the line: it already holds the largest upward gust of two minutes at 2.0 m/s of wind (T-390 page, "Lowest moment in a gust"), and A flies at half that wind.

**So D would save the most mornings: calibrate the tube before the first level flight,** on a pole from a car on a closed lot. Then the flight has the 2.0 m/s limit of every other flight, and the calm mornings go up from 13 / 24 % to 58 / 61 % (Oakland / Concord). It costs $26.27 (corrected 2026-12-26, T-440; was "$0"), a closed lot and three people. What is left towards the stall: about 2.2 % (T-440). Whether the team does that is Dillon's decision.

**Over 1.99 kg with a calibrated sensor:** "still air" on the card means under 1.0 m/s at the hand. Three break-offs in the first turn at that wind pass, 1.211 against 1.21; in 2.0 m/s four of them did not (1.197 to 1.203, `FN7_ab2_turn_*`, `FN7_c_gpsc_turn_*`).
