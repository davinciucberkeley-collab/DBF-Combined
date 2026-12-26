# The change to cruise: cause of the dip, cures, and why round FN6 was stopped (T-407)

## 1. What was found

Two flights of round FN6 miss a line right after the switch to CRUISE: `FN6_cg24.0_NP47` loses 10.3 m (limit 10), `FN6_cg30.35_high` reaches 12.5 deg angle of attack (12.3 is where the simulated wing gives its most lift).

**Cause: a missing setting, and the order of two hand movements** (corrected after finding M6 of the review T-408). The motors fall from 0.70 to 0.50 (high drag: 0.40) and are back at 0.80 after 0.9 s (`FN6_mid`, plant log). There are two halves:

1. **0 to 0.4 s: the throttle stick.** The simulated pilot centres it in the same moment as he moves the mode switch. The autopilot is in CRUISE only 0.30 s later, and until then FBWA passes the half stick on. No setting changes this half (`T407_trim_mid`: still 0.50 until 0.41 s).
2. **0.4 to 0.9 s: the setting.** When the speed and height controller of ArduPilot starts, it takes `TRIM_THROTTLE` as its first throttle (`AP_TECS.cpp:1172`) and as the base of every later one (`:760`, `:765`). `A.param` does not set it, so it is the stock **45 %** (`ArduPlane/config.h:145`). Level cruise at 18.5 m/s needs a motor output of 0.75 (high drag 0.79), which is about **67 %** (low drag 63, high drag 70).

The simulated pilot keeps doing it the hard way in FN7. The flight card asks for the better order: mode switch first, read CRUISE, then centre the stick.

ArduPilot describes the setting as the throttle that keeps `AIRSPEED_CRUISE` (`ArduPlane/Parameters.cpp:422`). It should have been set together with the cruise speed. Every forward flight simulated so far has this hole at the switch, except the `T395_us_*` flights, which set 67.

Checked in the source: what else uses the setting. The return to hover would use it, but only if `Q_TAILSIT_THR_VT` is negative; ours is 68 (`tailsitter.cpp:308` to `:314`). In FBWA the nose goes down up to 2 deg when the throttle is under it (`Attitude.cpp:667`); that acts for the 1 s between the hand-over and the switch. Not named before the review T-408 (its section 4): it is also the base throttle when the airspeed sensor is not used (`AP_TECS.cpp:922`), so after the guard has switched the sensor off level flight gets 67 instead of 45 until the hover starts; the controller starts anew at every mode change (`mode.cpp:291`), also into the circle and RTL; and the throttle the stick can add without a sensor is `THR_MAX` less this value (`radio.cpp:151`), 4 points instead of 26. The other uses are for modes and aircraft types we do not have.

## 2. Why the round was stopped

FN6 was stopped by hand at 17:42, after 126 of 533 flights (the last 8 were allowed to finish). The settings file has to change, and so does probably the landing script (fence crossings, T-404 M1). The rest of the round would have been flown on files that are no longer the final ones. **All misses of the 126 flights are reported; none is dropped.** The full round is flown again as FN7 on the final files, with rules a fresh reviewer has signed before it starts.

## 3. Rules for the trials, written before any of them had finished (17:50)

Ten flights of FN6 around the switch (the two misses and the eight nearest to a limit or nominal), each with one change:

| Cure | What changes | Cost |
|---|---|---|
| trim | `TRIM_THROTTLE` 67 | one setting, corrected after the first level flight |
| h2, h3 | the pilot switches to CRUISE 2 or 3 s after the message instead of 1 s | more distance and height; the pilot has to wait |

A cure is taken if, in all ten flights, height lost, angle of attack and speed after the switch are inside their lines, and no line that counts is missed that the same flight of FN6 passed. If more than one passes, the one with the larger smallest margin on those three lines is taken. If none passes, the two misses stay open and are named.

Ten flights with a low battery above 50 m, with `TRIM_THROTTLE` 67, on the installed script (v7) and on the changed one (v8). Rule for v8 as fixed at 17:20 (`2026-12-24-T404-answers.md`, M1): every limit holds, no flight past 350 m, less charge from the warning to the ground than v7.

## 4. Results

**Dip: `TRIM_THROTTLE` 67 is taken.** All ten flights are inside the three lines and miss nothing else. Both later switches make it worse, because the aircraft climbs steeply and then has to come down again.

| Cure | Flights with a miss | Most height lost (10 m) | Highest angle after the switch (12.3 deg) | Lowest speed / stall speed (1.00) | Smallest margin |
|---|---|---|---|---|---|
| none (FN6) | 2 of 10 | 10.3 | 12.5 | 1.050 | -3.2 % |
| **trim 67** | **0 of 10** | **9.3** | 10.9 | 1.058 | **5.8 %** |
| switch 2 s after the message | 2 of 10 | 13.5 | 11.8 | 1.120 | -35.5 % |
| switch 3 s after the message | 4 of 10 | 14.2 | 12.1 | 1.201 | -42.0 % |

Thin: 9.3 of 10 m (`T407_trim_cg24.0_wind_lo`) and 1.058 of 1.00 x stall speed (`T407_trim_cg30.35_high`). Three of the ten flights enter at 1.22 and miss the angle line as it stands since 18:09 (T-409); that miss is before the switch and has nothing to do with this setting.

**Fence after a low battery above 50 m: the changed script (v8) is taken.** All ten flights land inside every limit, 222 to 250 m from home at most, and need less charge than the installed script in every pair:

| | Installed script (v7) | Changed script (v8) |
|---|---|---|
| Flights with a miss | 10 of 10, all over the 215 m fence | 0 of 10 |
| Farthest point after the warning, m (350) | 222 to 251 | 222 to 250 |
| Charge from the warning to the ground, mAh | 573 to 686 | 503 to 564 |
| Where it lands | at home | where it is, up to about 250 m from home |

Source: `python -B -I cure407.py`, 50 flights `T407_*`, all exit 0.
