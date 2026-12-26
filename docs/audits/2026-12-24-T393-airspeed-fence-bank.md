# T-393: wrong airspeed sensor, the fence in a hover, bank limit against fence radius (2026-12-24)

Source read: ArduPlane tag `Plane-4.7.3` (github.com/ArduPilot/ardupilot, read 2026-12-24); file and line numbers below are of that tag. Flights: `redesign/qp/A/mechanism/out/T352_tip/run_t393.sh`, table script `tab393.py`, log reader `health393.py`. All flights: high drag, 2.02 kg, wind read at the hand at 2 m and growing with height (log law, roughness 0.03 m), unless the row says other. Everything is simulated, nothing is flown.

## Proof of the wind model

One hover flight in steady wind, hand reading 3.0 m/s (`T392_chkprof`), mean wind the simulator applied at each height against 3.0 x ln(h / 0.03) / ln(2 / 0.03):

| Height, m | Formula, m/s | Simulator, m/s |
|---|---|---|
| 2.0 | 2.99 | 2.99 |
| 5.0 | 3.65 | 3.65 |
| 8.6 | 4.04 | 4.04 |
| 11.9 | 4.27 | 4.27 |
| 16.0 | 4.48 | 4.48 |
| 20.6 | 4.67 | 4.66 |

The other heights (3, 4, 6, 7 m) agree within 0.01 m/s as well; only the first second of the 20 m hold differs, by 0.30 m/s, while the aircraft was still climbing.

The first 40 flights of T-392 had the height sign wrong and got about half the wind (`VOID392_*`, in no table). The formula is in `sitl/a_plant.py`, `prof(-pos[2])`: `pos` is north, east, down.

## 1. Airspeed sensor that reads low

### Cause of the crash

1. The speed and height controller has a protection called underspeed. It starts when the airspeed is under 0.9 x `AIRSPEED_MIN` while the throttle is at 95 % of `THR_MAX` or more (`AP_TECS.cpp` 660 to 665).
2. While it is on, pitch looks after speed only, height is ignored (`AP_TECS.cpp` 1003 to 1004), and the wanted speed becomes `AIRSPEED_MIN` (489 to 490).
3. It ends when the sensor shows 1.15 x `AIRSPEED_MIN` for 3 s, or when the wanted height is reached (652 to 674).
4. **It starts in the first second after the switch to CRUISE.** The throttle is at the ceiling there and the aircraft has just left the transition with 16.8 to 17.4 m/s. A sensor that reads low shows less than the starting line at that moment. The nose goes down to its limit and the aircraft flies into the ground at 19 to 21 m/s, 13 to 33 s later.

So the crash starts when the sensor is more than 1 - 0.9 x `AIRSPEED_MIN` / 17.0 low:

| `AIRSPEED_MIN` | Starts under (on the sensor) | Calculated error | Flown |
|---|---|---|---|
| 17 | 15.3 m/s | 10 % | crash at 10 % |
| 16 | 14.4 m/s | 15 % | lands at 15 %, crash at 17.5 % |
| **15** | 13.5 m/s | **21 %** | lands at 22.5 % (the state was on for 1.3 s), crash at 25 % |

An earlier calculation of this document put the start for 17 m/s at 14.6 %, from the level speed at full throttle. That was wrong: the hand-over speed is what counts. The bench method leaves 6 % (EST), so 17 had 4 % of room and 15 has 16 to 19 %.

With a good sensor the state never came on in 139 flights with cruise of round FN5; it did in 1 of 1 flight with the sensor 6 % low (T390_m6_high, 37 s, no harm) and in 2 flights with `AIRSPEED_STALL` 16.9.

### What the autopilot has against it

| Defence (setting) | Source | Catches 20 % low? | Catches a lost or blocked tube? | What the aircraft does then | What it re-opens |
|---|---|---|---|---|---|
| Health check, `ARSPD_OPTIONS` bits 0, 1, 3 and `ARSPD_WIND_GATE` 5 (on by default) | `AP_Airspeed_Health.cpp` 23 to 126; compares with GPS speed and the wind estimate | no: health stayed 1.00 in every flight, largest ratio 3.75 of 5 (`T393_lo20_m15`) | yes, after about 5 to 7 s; switches the sensor back on and off again several times (`T393_off_high_m16`) | uses its own estimate from GPS and wind, holds height again | - |
| The same with gate 2.5 | the same | no, crash (`T393_lo20_m17_gate`) | earlier | the same | in wind a good sensor reaches the gate too |
| `ARSPD_WIND_MAX` 10 | the same; needs airspeed and GPS speed 10 m/s apart | no: 20 % is 4 m/s | yes, no better than the gate (`T393_off_high_wm`) | the same | none seen |
| `ARSPD_USE` 0 for the first level flight | `AP_TECS.cpp` 910 to 955: throttle from the pitch angle around `TRIM_THROTTLE` | cannot happen | cannot happen | flies on. The speed is what the throttle and the drag give: 18.2, 19.0 or 20.4 m/s with high, middle or low drag (median, 2 m/s of wind) | nobody holds the speed: up to 21.7 m/s with low drag (never exceed 21.6), motors over 0.85 for up to 1.1 s at the change to cruise (limit 0.5). The guard then watches the estimate, not the tube |
| Low-height motor help, `Q_ASSIST_ALT` 30 or 40 | `quadplane.cpp`, assist check | no cure. 30 m, 20 % low: crash (`T393_lo20_m17_alt30`). 40 m: the dive ends 0.6 m above the ground (`T395_al20_m17`) or at 9 m (`T395_al30_m15`), 22.3 m/s, motors over 0.85 for 6 to 11 s | no. Dead from the start: crash at 26.6 m/s (`T395_aloff0`). Off in cruise: lands, no better than without (`T395_aloff`) | the motors help while the aircraft is below the height, the dive goes on | laps at 45 m are close to the line: help in normal flight |
| `Q_ASSIST_SPEED`, `Q_ASSIST_ANGLE` | the same | no: works on the wrong reading; the attitude is as wanted, so no angle error | no | - | - |
| Dive and sink limits (`TECS_PITCH_MIN` -3, `TECS_SINK_MAX`) | `AP_TECS.cpp` | sink limit no: height is ignored in this state | -3 deg: lands, no better (`T393_off_high_pm3`) | flatter dive | the way down to 45 m and to the landing gets slower |
| **(a) `AIRSPEED_MIN` 15** | see Cause | **yes, up to 22.5 %** | no | normal flight, true speed higher than the screen says | nothing measurable (tables below) |
| **(d) Guard in `landing.lua`** | part 5 SENSOR: nose under 30 deg and either the reading under 8 m/s for 0.3 s, or sinking faster than 3 m/s for 2 s (first flown with 1 s) with a reading under 17 m/s | **yes, all sizes flown (10 to 30 %)** | **yes, 0.3 to 0.7 s after the fault** | sensor off (`ARSPD_USE` 0), hover, pilot lands | one more automatic mode change. Of 216 flights that did not crash it would have stopped 16, all with a wrong sensor (`guard395b.txt`) |

### Flights: size of the error against `AIRSPEED_MIN`

| Sensor reads low by | `AIRSPEED_MIN` 17 (as it was) | 16 | 15 | 15 with the guard |
|---|---|---|---|---|
| 10 % | **crash** | lands | lands | hover 1.8 s after the CRUISE switch, at 69 m, lands (flown with 17) |
| 12.5 % | **crash** | lands | lands | - |
| 15 % | **crash** | lands | lands | - |
| 20 % | **crash** | **crash** | lands | lands |
| 22.5 % | - | - | lands (angle of attack in forward flight 12.59) | - |
| 25 % | - | - | **crash** | hover 3.1 s after the CRUISE switch, at 67 m, lands |
| 30 % | **crash** | **crash** | **crash** | hover 3.2 s after the CRUISE switch, at 65 m, lands (height lost after the switch to cruise 12.25) |

### Flights: tube off

| Tube | Without the guard | With the guard |
|---|---|---|
| dead from the start, still air | **crash**, fastest 26.5 m/s (`T393_off0_high_m17`) | hover at the end of the transition, before CRUISE, at 67 m, lands, fastest 7.5 m/s (`T395_gdoff0`) |
| the same, wind 2.5 m/s at the hand, pilot goes to QLOITER at the end of the transition | lands (motor at full 1.15; motor >= 0.85, motors steer 2.50; angle of attack in forward flight 17.19; lift coefficient at the switch to cruise 0.77; dead airspeed sensor answered 0.00), fastest 21.5 m/s (`T394_off0_back_w`) | hover at the end of the transition, before CRUISE, at 61 m, lands, fastest 6.7 m/s (`T395_gdoff0_w`) |
| the same, still air, pilot goes to QLOITER | lands (motor at full 2.15; airspeed 23.29; motor >= 0.85, motors steer 3.80; speed over stall speed after the switch to cruise 0.98; height lost after the switch to cruise 32.22; dead airspeed sensor answered 0.00), fastest 23.3 m/s (`T394_off0_back`) | - |
| comes off 12 s after the CRUISE switch, high drag | lands (airspeed 22.44; motor >= 0.85, motors steer 1.70; stall margin in the turns, lowest moment 1.09; dead airspeed sensor answered 0.00), fastest 22.4 m/s (`T393_off_high_m16`) | hover 12.7 s after the CRUISE switch, at 56 m, lands, fastest 20.2 m/s (`T395_gdoff`) |
| the same, low drag | - | hover 12.7 s after the CRUISE switch, at 57 m, lands, fastest 20.7 m/s (`T395_gdoff_low`) |
| the same in wind, pilot goes to QLOITER 3 s later | lands (motor >= 0.85, motors steer 1.10; airspeed 21.98; angle of attack in forward flight 17.34; dead airspeed sensor answered 0.00), fastest 22.0 m/s (`T394_off_t15_w`) | hover 12.7 s after the CRUISE switch, at 53 m, lands (angle of attack in forward flight 17.25), fastest 19.9 m/s (`T395_gdoff_w`) |

### What a lower `AIRSPEED_MIN` gives away

Every use of the setting in the source:

| Where in ArduPlane 4.7.3 | What `AIRSPEED_MIN` does there | Effect of 15 instead of 17 on this aircraft |
|---|---|---|
| `AP_TECS.cpp` 411 to 447 | lowest speed the controller may ask for | none while cruise is set to 18.5: the wanted speed never gets near it |
| `AP_TECS.cpp` 653, 660, 666 | underspeed protection: starts under 0.9 x the minimum at full cruise throttle, ends at 1.15 x | starts at 13.5 m/s on the sensor instead of 15.3 and can end at 17.3 instead of 19.6, which cruise can reach. This is the cure |
| `AP_TECS.cpp` 1312 | speed in an automatic take-off | not used |
| `Attitude.cpp` 16 to 32 | elevon movement grows as the speed falls, up to a limit | hover modes use `AIRSPEED_STALL` (14), unchanged; forward flight 0.7 x the minimum = 10.5 m/s instead of 11.9: only below stall speed |
| `Attitude.cpp` 44 | in hover modes the elevons fade out below 0.5 x the minimum | 7.5 m/s instead of 8.5: the elevons stay on a little longer in the change to hover. In every flight since the change |
| `Attitude.cpp` 719 to 721, `navigation.cpp` 288 to 293 | bank limit near the stall, lowest speed in a circle | both use `AIRSPEED_STALL` when it is set (14.0), so none |
| `navigation.cpp` 178 to 203 | throttle stick sets the speed between minimum and maximum | switched off by `FLIGHT_OPTIONS` 8 |
| `quadplane.cpp` 1957 | hover throttle is learned only below 0.3 x the minimum | learning is off in flight (`Q_M_HOVER_LEARN` 0) |
| `quadplane.cpp` 2430 | speed at which the way home changes from wing to motors: the larger of minimum - 2 and `Q_ASSIST_SPEED` | 14 (assist speed) instead of 15. In every flight since the change |
| `quadplane.cpp` 3016, 4820 to 4830 | nose limit while braking; blend of the angle gain between 3 m/s and the minimum | in every flight since the change |
| `quadplane.cpp` 4396, 4422, 4436 | speeds of a forward approach before a hover landing | switched off in a hover by the script; from forward flight as flown |
| `quadplane.cpp` 1463, 1560, 1584 | motor help in forward flight, tilt rotors, transition of a separate-lift aircraft | not this aircraft (a tailsitter ends its transition by angle and time) |
| `APM_Control` pitch 192 to 231, roll 183, yaw 199 and 312 | below the minimum: no automatic pitch-up in turns, less integral action | acts below 15 instead of 17 m/s |
| `is_flying.cpp` 29, `AP_Airspeed.cpp` 595, `Plane.cpp` 372 to 440, arming check | "is it flying", warnings, checks | none that steers |
| Places that never act on this aircraft: separate lift motors only (`quadplane.cpp` 4563), Guided (`mode_guided.cpp` 126), speed commands in Auto (`commands_logic.cpp` 978), Autotune (`AP_FW_Controller.cpp` 98) | not used | not used |

Good sensor, too little thrust for the drag, still air. A higher minimum does not save an aircraft that is short of thrust; the protection itself flies it into the ground:

| `THR_MAX` (high drag, sensor 2.7 % high) | `AIRSPEED_MIN` 17 | 16 | 15 |
|---|---|---|---|
| 66 | - | lands, median 1.18, lowest 1.14 | lands, median 1.18, lowest 1.15 |
| 60 | **crash**, median 0.00, lowest 0.00 | lands, median 1.12, lowest 1.07 | lands, median 1.10, lowest 1.07 |
| 56 | **crash**, median 0.00, lowest 0.00 | lands, median 1.09, lowest 1.03 | **crash**, median 0.00, lowest 0.00 |
| 52 | **crash**, median 0.00, lowest 0.00 | **crash**, median 0.00, lowest 0.00 | **crash**, median 0.00, lowest 0.00 |

Worst case for a floor that is too low: a sensor 6 % **high** (the bench method's error), so the aircraft is slower than the screen says:

| Sensor 6 % high, 2.02 kg, high drag, late pack, gusts at 2.5 m/s hand wind | `AIRSPEED_MIN` 17 | 15 |
|---|---|---|
| `THR_MAX` 70, still air | lands, median 1.23, lowest 1.21 | lands, median 1.23, lowest 1.18 |
| `THR_MAX` 70, wind from 0 deg | lands, median 1.21, lowest 1.15 | lands, median 1.21, lowest 1.16 |
| `THR_MAX` 70, wind from 20 deg | lands, median 1.21, lowest 1.14 | lands, median 1.21, lowest 1.14 |
| `THR_MAX` 70, wind from 340 deg | lands, median 1.22, lowest 1.14 | lands, median 1.21, lowest 1.14 |
| `THR_MAX` 74, wind from 0 deg | lands, median 1.21, lowest 1.15 | lands, median 1.20, lowest 1.15 |
| `THR_MAX` 74, wind from 20 deg | lands, median 1.21, lowest 1.14 | lands, median 1.21, lowest 1.13 |
| `THR_MAX` 74, wind from 340 deg | lands, median 1.22, lowest 1.13 | lands, median 1.21, lowest 1.15 |

Same flights, same numbers with 15 and with 17: the wanted speed stays 18.5 and never gets near either floor, and the underspeed protection cannot start on a sensor that reads high. What the high sensor costs is speed everywhere: true airspeed about 17.2 m/s, **median in the turns 1.20 to 1.23 against 1.21: at the line, thin.** That is at 2.02 kg and 2.5 m/s. It is the state of the first level flight only (bench calibration), which is limited to 1.99 kg and, since D-308, to 1.0 m/s at the hand; the final round flies exactly that (`T430v_first_*`, since D-308 in 1.0 m/s at most). After the two GPS legs the error left is about 2.7 % (EST).

### First level flight without the sensor in control (`ARSPD_USE` 0)

1.99 kg, wind 2.0 m/s at the hand, `TRIM_THROTTLE` 67, `THR_MAX` 70 (`T395_us_*`):

| Drag | Airspeed in cruise, median (lowest to highest) | Height | Motors over 0.85 (0.5 s) |
|---|---|---|---|
| low | 20.3 to 20.4 (19.0 to 21.7) m/s | 44 to 67 m | 0.60, 0.40 s |
| middle | 19.0 (17.9 to 20.3) m/s | 44 to 65 m | 0.85, 0.45 s |
| high | 18.1 to 18.2 (17.0 to 19.3) m/s | 44 to 66 m | 1.10, 0.55 s |

The page [Calibrating an airspeed sensor](https://ardupilot.org/plane/docs/calibrating-an-airspeed-sensor.html) and the page [Using an airspeed sensor](https://ardupilot.org/plane/docs/airspeed.html) (both read 2026-12-24) do not recommend a first flight without the sensor; they allow it ("if you would prefer").

### Reading for the pilot

Airspeed on the screen minus GPS ground speed, from the flight logs:

| Sensor | Still air | Wind 2.5 m/s at the hand, flying into it | With the wind behind | Mean of both legs |
|---|---|---|---|---|
| good | +0.2 | +3.6 to +5.4 (first 5 s), +3.9 to +5.0 (upwind leg) | -3.8 to -4.7 | 0.0 to +0.3 |
| 10 % low | -2.0 | | | |
| 12.5 % low | -2.5 | | | |
| 15 % low | -3.0 | | | |
| 20 % low | -3.9 | | | |
| 30 % low | -5.6 | | | |

(m/s, flights T393_lo* and T394.)

**What can be checked, and when.** In a hover nothing: the true airspeed is close to zero, so a dead tube and a good one look the same. My earlier rule "the pilot must see a sensible airspeed before the switch" was wrong for that reason.

| When | Who | What | Finds |
|---|---|---|---|
| On the ground, every flight | crew | cover off, look into the tube, covered from the wind under 3 m/s, blow across the opening: 6 m/s or more and back ([ArduPilot wiki](https://ardupilot.org/plane/docs/calibrating-an-airspeed-sensor.html), read 2026-12-24) | cover, water, insect, loose hose, dead sensor |
| End of the transition, nose under 30 deg | script | reading under 8 m/s for 0.3 s | dead or blocked tube, 0.3 s after the nose is down |
| ~~The same moment, by eye~~ | pilot | withdrawn (D-311, review T-433 F1). The band 12 to 17 m/s is older than `entry.lua`: in the last round 80 of 507 good flights show over 17 with a tube that reads 2.7 % high, 369 with one that reads 6 % high | the script finds a low reading; one that is too high is found by the calibration (TP-24) |
| The first seconds of cruise | script | sinking faster than 3 m/s for 2 s with a reading under 17 m/s | a sensor that reads too low |
| Any forward flight | script | under 30 m for 0.5 s (lowest good flight 37.9 m, `guard400.py`) | what the reading does not show: a weak motor (`T400_weak`: hover at 29 m, lowest 23 m), an old pressure held in the hose |
| First level flight, two legs | pilot, after landing from the log | half of (into the wind + with the wind) against GPS (TP-24) | any error over about 0.5 m/s, also a sensor that reads high |

One leg alone says nothing in wind: at 2.5 m/s at the hand a good sensor is already 3.6 to 5.4 m/s away from the GPS speed.

### Defences against the four faults

| Defence | 20 % low | 30 % low | Reads nothing or blocked | 6 % high | Cost |
|---|---|---|---|---|---|
| none (`AIRSPEED_MIN` 17) | crash | crash | from the start: crash; in cruise: survives, 22.4 m/s, motors over 0.85 for 1.7 s | safe, median at the line | - |
| (a) `AIRSPEED_MIN` 15 | **safe** | crash | no change | same as with 17 | none found |
| (b) `Q_ASSIST_ALT` 40 | pulls out 0.6 m above the ground | pulls out at 9 m | from the start: crash | no effect | help in normal laps at 45 m |
| (c) `ARSPD_USE` 0 on the first flight | cannot act | cannot act | cannot act | cannot act | speed not held: 17.0 to 21.7 m/s by drag; motors over 0.85 for up to 1.1 s; every later flight is unprotected |
| (d) guard in `landing.lua` | **safe**, hover 2 to 3 s after the switch | **safe**, 52 m or more up | **safe**, 0.3 to 0.7 s after the fault, 45 m or more up; dead at the lowest switch height (1.22 x weight): hover 2 s before the CRUISE switch, 52 to 54 m, no height lost (`T400_off0_122*`) | not needed | one automatic mode change; a bench step (2.0b step 2b) |
| **(a) + (d), chosen** | **safe, normal flight** | **safe, hover** | **safe, hover** | **as with 17** | as (d) |

### Choice

**`AIRSPEED_MIN` 15 and the guard in `landing.lua` (D-301).** The first keeps a sensor that is a little wrong from starting the dive, the second takes a dead or badly wrong one out of the flight. Neither needs the pilot to see anything in time. (b) saves nothing. (c) removes the risk for one flight only and gives up the speed control in the very flight that measures the drag.

## 2. Fence crossed in a hover

### Why the pilot was refused

`FENCE_OPTIONS` bit 0 is on by default (`AC_Fence.cpp` 40). `Plane::set_mode` refuses every mode change while the aircraft is outside the fence and the present mode was started by the fence (`system.cpp`, "may not be allowed to change mode if recovering from fence breach"; `fence.cpp` 214 to 231). It refuses the battery failsafe as well: flight `T392_b30_lo_high_floor`, 239.7 s, "Mode change to Loiter to QLand denied, in fence recovery". With `FENCE_OPTIONS` 0 the pilot can always take over; the fence then acts again only 20 m farther out (`AC_Fence.cpp` 839 to 846).

### What the fence does in a hover mode

`FENCE_ACTION` 1 starts RTL from any mode except QLAND without the script (`fence.cpp` `fence_check`; the fence check in QLAND only switches off automatic fences). RTL with `Q_RTL_MODE` 2 goes straight to QRTL only inside 1.5 x the larger of `WP_LOITER_RAD` and `RTL_RADIUS`, below `Q_RTL_ALT` (`mode_rtl.cpp` 27 to 36, `mode_qrtl.cpp` 224 to 227): 112 m with a 75 m circle. At the fence it is outside that, so RTL is a new forward transition. The other choices for a plane are report only (0), guided (6, 7) and fixed-wing autoland (8) (`AC_Fence.cpp` 72); none lands or returns as a hover by itself.

| Choice | How it is set | What holds the aircraft inside the 350 m circle | Radio lost as well | Who writes the settings |
|---|---|---|---|---|
| As it is | `FENCE_ACTION` 1, `FENCE_OPTIONS` 1 | RTL in forward flight | QLAND 1.5 s after the loss in a hover mode (`events.cpp` 48 to 66), then the fence only reports | landing.lua: 0 in QLAND and QRTL, 1 else |
| Reports only | script: `FENCE_ACTION` 0 in every hover mode | the pilot only | QLAND, holds its place by GPS | landing.lua |
| Home as a hover | script: `Q_RTL_MODE` 3 and `Q_OPTIONS` + 65536 (no forward approach) in the pilot's hover modes | the fence: RTL becomes QRTL at once (`mode_rtl.cpp` 21 to 25) and goes to the hover controller at any distance (`quadplane.cpp` 2241 to 2245) | QLAND if lost before the breach; QRTL goes on if lost after it | landing.lua; `FENCE_ACTION` stays 1 until QRTL runs, then 0 as today |
| Lands there | script: QLAND at the fence | the script | QLAND | landing.lua |
| Pilot override alone | `FENCE_OPTIONS` 0, nothing else | the pilot, after a forward transition has started | as it is | none |
| Fence off below a height | `FENCE_ACTION` 0 under a height | nothing below it, and the hover is always low | QLAND | not flown: it takes the fence away exactly where the hover is |

Without GPS no fence works: `check_fence_circle` keeps the last answer when the position is unknown (`AC_Fence.cpp` 820 to 831). The drift is then the pilot's to stop (landing by hand in QHOVER, T-387).

### Flights: nobody at the sticks in QHOVER, start half way down the downwind leg, fence 235 m, 2.02 kg, wind growing with height, flown to the ground

| What the fence does | Wind at the hand | Wind from | Farthest | From the breach to the ground | Highest lean, 0.5 s mean (40) | Battery used on the way back | Used before the breach | Left on landing, of 2,800 | Lands from home |
|---|---|---|---|---|---|---|---|---|---|
| home as a hover, `Q_WP_SPD` 5 (default) | 2.0 | 0 deg | 246 m | 124 s | **44.5** | 720 mAh | 665 mAh | 1415 mAh | 0 m |
| home as a hover, `Q_WP_SPD` 5 (default) | 2.0 | 20 deg | 245 m | 124 s | **42.8** | 717 mAh | 695 mAh | 1388 mAh | 0 m |
| the same, lean limit 35 deg (`Q_A_ANGLE_MAX` from the script) | 2.0 | 0 deg | 246 m | 145 s | 37.6 | 846 mAh | 664 mAh | 1290 mAh | 0 m |
| the same, lean limit 35 deg (`Q_A_ANGLE_MAX` from the script) | 2.0 | 20 deg | 244 m | 132 s | 38.1 | 766 mAh | 696 mAh | 1339 mAh | 0 m |
| **the same, 3 m/s** | 2.0 | 0 deg | 245 m | 156 s | 34.4 | 917 mAh | 662 mAh | 1222 mAh | 0 m |
| **the same, 3 m/s** | 2.0 | 20 deg | 244 m | 155 s | 32.7 | 914 mAh | 693 mAh | 1193 mAh | 0 m |
| the same, 3 m/s | 2.5 | 0 deg | 248 m | 158 s | 38.1 | 928 mAh | 630 mAh | 1242 mAh | 0 m |
| the same, 3 m/s | 2.5 | 20 deg | 246 m | 157 s | 38.1 | 919 mAh | 659 mAh | 1222 mAh | 0 m |
| the same, 2 m/s | 2.0 | 0 deg | 246 m | 195 s | 28.1 | 1169 mAh | 664 mAh | 967 mAh | 0 m |
| the same, 2 m/s | 2.0 | 20 deg | 244 m | 193 s | 26.3 | 1159 mAh | 693 mAh | 948 mAh | 0 m |
| lands where it is | 2.0 | 0 deg | 247 m | 84 s | 17.5 | 491 mAh | 664 mAh | 1645 mAh | 245 m |
| lands where it is | 2.0 | 20 deg | 244 m | 84 s | 16.6 | 492 mAh | 693 mAh | 1615 mAh | 243 m |
| 3 m/s set, radio lost in the hover before the breach: lands where it is (QLAND, `events.cpp`) | 2.0 | 0 deg | 237 m | 82 s | 16.3 | 475 mAh | 666 mAh | 1659 mAh | 235 m |

**Chosen: home as a hover at 2 m/s and 20 m of height** (D-301; the script sets `Q_WP_SPD` 2 and `Q_RTL_ALT` 20 in the pilot's hover modes, 5 and 50 in every other mode). The first choice was 3 m/s at 50 m. It passed at 2.0 m/s of hand wind, the limit for a flight with a transition, but a hover-only flight was allowed in 4 m/s, and nobody had flown the way home in that (review T-400, M3).

| Way home | Wind at the hand | Lean, limit 40 | Longest over 0.85 (0.5 s) | Time | Battery | Verdict |
|---|---|---|---|---|---|---|
| 5 m/s (default), 50 m | 2.0 | 42.8 to 44.5 deg | - | 124 s | 720 mAh | misses the lean limit |
| 5 m/s, lean limit 35 | 2.0 | 37.6 to 38.1 deg (+5 %, thin) | - | 132 to 145 s | 766 to 846 mAh | passes thin, and takes lean away from the hold as well |
| 3 m/s, 50 m | 2.0 | 32.7 to 34.4 deg (+14 %) | 0.25 s | 156 s | 917 mAh | passes |
| 3 m/s, 50 m | 3.0 | 42.6 to 43.1 deg | 0.25 s | 159 s | - | misses (`T400_hd3_*`) |
| 3 m/s, 50 m | 4.0 | 47.6 to 48.1 deg | 1.35 s | 171 s | - | misses (`T400_hd4_*`) |
| 3 m/s, 20 m | 3.0 | 39.6 to 42.8 deg | 0.60 s | - | - | 6 of 8 miss (`T402_hd*`) |
| 2.5 m/s, 20 m | 3.0 | 37.0 to 40.8 deg | 0.60 s | 141 s | 835 mAh | 3 of 6 miss (`T403_hd2.5_*`) |
| **2 m/s, 20 m** | **3.0** | **34.6 to 39.0 deg (+2.5 %, thin)** | **0.40 s** | 163 s | 972 mAh | first 6 flights pass (`T403_hd2_*`) |
| 2 m/s, 20 m, 1.85 to 2.02 kg, 4 gust patterns | 3.0 | up to 55.4 deg | at full 0.1 s | - | - | 8 of 36 miss (`T405h_3.0_*`) |
| **the same** | **2.5** | **up to 37.7 deg (+5.8 %)** | - | - | - | **passes, 36 of 36 (`T405h_2.5_*`)** |
| **2 m/s, 20 m** | **2.0** | **26.8 to 30.8 deg** | **0.05 s** | 156 to 159 s | 893 to 934 mAh | **final round `FN7_hx*`, passes** |
| lands where it is | 2.0 | 16.6 to 17.5 deg | - | 84 s | 492 mAh | cheapest and calmest, but it lands 245 m from home, on ground nobody has looked at |

- **So the wind limit of a hover-only flight goes from 4 to 2.5 m/s** (hand, 2 m, mean of 60 s). At 4 m/s no way home passes. At 3.0 m/s the first 6 flights passed; with more gust patterns and lighter aircraft 8 of 36 lean over 40 deg, up to 55.4 deg (T-405, `2026-12-24-T404-answers.md`, section 3). At 2.5 m/s none of 36, worst 37.7 deg. It costs 18 % of the mornings of the two hover gates (84 to 66 %, Oakland) and four days of the schedule.
- **Battery against the reserve (final round, 2.5 m/s at the hand, 1.85 to 2.02 kg, `FN7_way_*`; the most by `FN7_way_2_a180_s4`):** the way home and the landing take up to 954 mAh, of which 713 until the aircraft is over home. The pack holds 2,800 mAh, the reserve is 560 (20 %), the low-battery trigger is at 790 mAh left.

  | Left in the pack at the breach | What the aircraft does | Where it ends | Left after landing |
  |---|---|---|---|
  | 1,514 mAh or more | comes home and lands | at home | 560 or more, the reserve is kept |
  | 1,503 to 1,514 | comes home and lands | at home | 549 to 560 |
  | 790 to 1,503 | the low-battery trigger comes on the way: QLAND on the spot | on the straight line home, inside the fence | about 550 |
  | under 790 | the trigger has come before the breach: it is already in QLAND, the fence only reports | where it is | - |

  A mission that is flown as planned has 1,360 mAh left when it comes back to the hover (TP-20), so a fence breach in the last hover of a full mission makes the aircraft land on the way home, not at home. The case needs QHOVER, a working GPS and nobody at the sticks for a minute. Flown with the trigger set so that it comes on the way (`T400_home_low`): QLAND on the spot, 95 m from home, down 67 s later with 382 mAh used.
- **Radio lost before the breach:** in a hover mode the autopilot lands at once where it is (82 s, 475 mAh, `T397_home3_rc`). **Radio lost after the breach:** the return goes on (`FN7_hx_rc`: lands at home after 158 s, 899 mAh).
- **A lean cap from the script alone does nothing on the way home** (`quadplane.cpp` 2227: the autopilot takes the larger of the cap and `Q_A_ANGLE_MAX`); an earlier table of mine listed it as a cure. The 35 deg row changes `Q_A_ANGLE_MAX` itself.
- **20 m of height** is above people and cars, not above every tree. The straight line home lies inside the fence, and the field inside it must be free of anything higher than 15 m; that is on the card.

## 3. Bank limit and fence radius

### How far normal laps go

| Normal flight | Hand wind | Flights | Farthest from home |
|---|---|---|---|
| laps, 25 deg, high drag | 2.5 m/s | 6 | 131 to 176 m |
| first turn, 25 deg, low / middle / high drag, entry thrust 1.22 and 1.37 W | still air | 6 | 212 to 232 m |
| laps, 25 deg, high drag | 2.0 m/s | 9 | 111 to 178 m |

### Breach on purpose, radio and battery lost 18 m before the fence

| Fence | Bank | Hand wind | Flights | Farthest, flown upwind / 20 deg off / downwind | Lowest moment in the turns | Median, lowest | Room to 350 m |
|---|---|---|---|---|---|---|---|
| 180 m | 25 deg | 3.0 m/s | 3 | 227 / 186 / 284 m | 1.14 | 1.25 | 66 m (19 %) |
| 180 m | 30 deg | 3.0 m/s | 3 | 254 / 214 / 276 m | 1.12 | 1.23 | 74 m (21 %) |
| 200 m | 25 deg | 3.0 m/s | 3 | 291 / 243 / 317 m | 1.12 | 1.24 | 33 m (9 %) |
| 200 m | 30 deg | 3.0 m/s | 3 | 240 / 239 / 297 m | 1.11 | 1.23 | 53 m (15 %) |
| 220 m | 25 deg | 3.0 m/s | 3 | 266 / 262 / 338 m | 1.13 | 1.25 | 12 m (4 %) |
| 220 m | 30 deg | 3.0 m/s | 3 | 261 / 259 / 317 m | 1.11 | 1.23 | 33 m (9 %) |
| 200 m | 25 deg | 2.5 m/s | 8 | 260 / 297 / 307 m | 1.11 | 1.24 | 43 m (12 %) |
| 235 m | 25 deg | 2.0 m/s | 7 | 328 / 302 / 343 m | 1.15 | 1.24 | 7 m (2 %) |

**Chosen: 25 deg, start of the transition 50 m downwind of home, `FENCE_RADIUS` 215 m, 350 m kept clear**, for the wind limit of 2.0 m/s at the hand (D-300, T-401).

The first choice, 235 m with the start over home, left 3 m (1.3 %) between a normal first turn and the fence and 7 m (2 %) between the worst breach and the edge of the clear circle. Both rest on a simulated pilot and an estimated drag, so that was not a result. The two margins pull against each other: the fence has to lie outside the first turn and its overshoot inside the circle. Numbers that set them, all at 2.02 kg:

- **Normal first turn, start over home:** 212 to 232 m in still air (6 flights `T397_turn_*`; low drag and 1.22 x weight reach farthest). Wind on the nose shortens it to 147 to 165 m, so a lower wind limit does not help.
- **Past the fence, battery and radio lost, straight on downwind:** 90 to 113 m at 2.0 m/s of hand wind (8 flights, `T397_out_*`, `T401_o_*`), 73 m in still air.

| Option | Fence | Normal flight, worst | Room to the fence | Breach, worst | Room to the clear circle | Wind at the hand | Mornings with two calm enough hours, Oakland / Concord | What it costs |
|---|---|---|---|---|---|---|---|---|
| as it was | 235 m | 232 m | 1.3 % | 343 m | 2.0 % of 350 m | 2.0 m/s | 58 / 61 % | - |
| **(a) start 50 m downwind of home** | **215 m** | **201 m** | **6.5 %** | **328 m** | **6.3 % of 350 m** | 2.0 m/s | 58 / 61 % | the pilot flies 50 m back while climbing, to a cone on the grass; about 5 s |
| (a) start 40 m downwind | 218 m | 206 m | 5.5 % | 331 m | 5.4 % of 350 m | 2.0 m/s | 58 / 61 % | the same with 40 m |
| (b) first turn 1 s earlier | 225 m | 216 m | 4.0 % | 338 m | 3.4 % of 350 m | 2.0 m/s | 58 / 61 % | the turn starts at 18.6 to 19.1 m/s and 46 to 51 m, before the dip after the CRUISE switch has ended (lowest 43 m); slowest moment 1.17 x stall. A tighter turn is not open: 30 deg of bank brings the lowest moment to 1.11 to 1.12, under the line of 1.13 |
| (c) shorter hold before the transition | 235 m | 232 m | 1.3 % | 343 m | 2.0 % of 350 m | 2.0 m/s | 58 / 61 % | gains nothing: the hold is a position hold, the aircraft drifts 1 m or less in the 15 s |
| (d) larger clear circle | 250 m | 232 m | 7.2 % | 363 m | 9.3 % of 400 m | 2.0 m/s | 58 / 61 % | a field 800 m across (50 ha) instead of 700 m (38.5 ha); 376 m is the smallest circle with 5 % on both sides |
| (e) wind limit 1.0 m/s | 235 m | 232 m | 1.3 % | 343 m | 2.0 % of 350 m | 1.0 m/s | 13 / 24 % | the breach comes to 323 m in the one flight at 1.0 (`T401_e_dn_10`) and 333 m at 1.5, 308 m in still air; the normal turn does not change |

(Last round, FN7b, row (a): 191 m in a flight without a fault, 306 m when only the fence is crossed on purpose (comes home), 290 m with battery and radio lost at the fence and 334 m when the airspeed sensor dies on the way home (both land out there). Two break-offs after 10 s straight ahead slide to 225 and 226 m, over the fence: named misses. In the rows without their own breach flight the breach is the fence plus 108 m at 235 m and plus 113 m elsewhere, the worst flown.)

**Why (a).** It is the only option that gives 5 % on both sides without a larger field or more calm days, and it costs one cone. The numbers still come from a simulated pilot with 2 s between the CRUISE switch and the turn. One second later is 18 m farther. In still air with low drag, the worst case, the room to the fence is 14 m, so a turn 0.8 s later than flown crosses it; in wind from ahead, as the card asks, the first turn stays within 129 to 189 m and more than 1.4 s are left. A false breach is not dangerous by itself: the aircraft turns home, and the pilot takes it back at once (`FENCE_OPTIONS` 0). The first flight reads the real first turn from the GPS track; over 205 m the start point moves back before the next flight.

- 30 deg of bank would bring the breach point about 20 m closer (297 against 317 m, fence 200 m, 3.0 m/s), but the lowest moment in the turns was 1.11 to 1.12 with it, under the line of 1.13.
- A field with 400 m clear in every direction would double both margins. The field is Dillon's to find: 350 m is the least.
