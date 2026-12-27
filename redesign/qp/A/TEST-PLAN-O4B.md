# Test plan, concept A O4b

Status: **plan, not VERIFIED COMPLETE. Nothing bought; nobody has run any test below.** EST = estimate. "—" = unknown or not read. Purchases are in `BOM-A.csv` and `ORDER-1.csv`. Older versions of this file are in git history.

## 0. Answers in one place

| Question | Answer |
|---|---|
| What decides the go / no-go (Fri 29 Jan 2027, D-248)? | TP-1. TP-2 needs all four motors, so it follows when the main order is in. A failed bench test reopens the configuration (bigger props or motors, or concept B, AM-016). |
| What gates the build or first flight? | Every other test, at the step named in the table. |
| Is there a rig for kN loads? | **The lever rig (s3), built by the team.** Nothing is borrowed (AM-458 D3). If Jacobs has a test frame that students may use on site, use that instead (asked after the break, D13). TP-4, TP-5, TP-13 and TP-14 need it. |
| Calendar | First order (TP-1 set) by about Fri 8 Jan; main order held until TP-1 has passed, plan Fri 22 Jan. No fabrication before Jacobs opens (19 Jan, published). `SCHEDULE-A.md`. |

## 1. Test table

| ID | What it closes | Duration (EST) | Must pass before |
|---|---|---|---|
| TP-1 | Thrust derate and one-motor current (with the D-277 cap check) | 0.5 day | go / no-go |
| TP-2 | Current limiter, current sensor, spin cap on the H743-Wing | 0.5 day | harness is fitted |
| TP-3 | Landing pad foam force-stroke curve | 1 day + rig 1 day | feet are bonded |
| TP-4 | CF-in-Al bond push-out, root-fitting coupons, hub ream size | 1 day (cure 24 h) | cage bonds |
| TP-5 | Arm and doubler interlaminar shear | 1 day | cage bonds |
| TP-6 | Withdrawn (D-225) | - | - |
| TP-7 | PETG printed-joint strength | 1.5 days | printing the judged parts |
| TP-8 | Glass skin wrinkling | 1.5 days (cure 24 h) | wing skin lay-up |
| TP-9 | Withdrawn (D-312): TP-3 step 4 measures the friction | 0 | - |
| TP-10 / 10b | Tap test of the built airframe | 0.5 day | first tethered hover |
| TP-11 | Stall speed, CLmax | — | flight test (March) |
| Wing twist | Skin stiffness used by the flutter cases | — | first flight |
| TP-12 | Fin rib torsion proof | — | cage bonds |
| TP-13 / TP-14 | Rib-to-bulkhead bond; CF wall bearing | — | cage bonds |
| TP-15 to TP-18 | Elevon play, horn, hinge tape, elevon torsion, built stall | — | wing build (coupons); first hover (built) |
| TP-19 / TP-20 | First transition card; cruise time | flight days | flights |
| TP-21 | Hover yaw authority | — | first tethered hover |
| TP-22 | Hinge damper | — | elevons are closed |

Also carried: RMRC rib twist (`ASM-A-RIB-TWIST`), horn stall bench, C-6 pad cup (folded into TP-3). The motor-base temperature (H-1) is read inside TP-1.

## 2. Test sheets

### 2.0 D-277 bench check of the voltage-scheduled spin cap (part of TP-1 and TP-2; T-141)
Schedule: Q_M_SPIN_MAX = clamp(15.64 V / V_rest, 0.90, 1.0), written by `sitl/lua/spin_cap.lua` (SCR_ENABLE 1, script on the SD card; log message "spin_cap.lua loaded (D-277)").
| Step | Action | Pass |
|---|---|---|
| 7a (TP-2) | Boot the H743-Wing with the script, read `Q_M_SPIN_MAX` over MAVLink at a fresh pack (16.8 V rest), at about 16.0 V and at about 14.9 V (partly discharged pack); stop the script (remove it, reboot) and read it again | 0.931 fresh; 0.978 at about 16.0 V; 1.0 at 14.9 V; 0.94 with the script removed (then the fixed-cap limit 2.00 kg applies, CL-A-WINDOW-MASS-STATIC); log `MOT_THST_HOVER` and note its drift between the 0.931 and 1.0 states (Q_M_HOVER_LEARN and the throttle-referenced notch assume a fixed scale: a drift above 3 % is a finding); GCS message "spin_cap V ... cap ..." every 10 s; no write storm (log: at most one change per second) |
| 7b (TP-1) | One motor alone, APC 9x4.5MR: sagged pack (about 14.9 V rest) at motor-test output 94 %, fresh pack (16.8 V) at 93 % (the scheduled cap is 0.931): record rpm by audio FFT (phone) | rpm <= 11,667 at both (model, one motor alone, EST: 10,520 sagged, 11,577 fresh; 94 % fresh gives 11,669, so do not run it); motor current <= 24.94 A (model 18.8 A fresh, EST); rpm compared with the model within 3 % |
| 7c (TP-1) | Bad-reading failsafe: disconnect the battery monitor (or set BATT_MONITOR 0) with the script running, DISARMED; then with the reading back, arm (props off) and take it away again. In this order: without a battery reading the autopilot does not arm (T-448) | disarmed: the script writes 0.94 and reports "bad battery reading"; armed: the cap is HELD (no change), and it recovers when the reading returns |
| 7d (TP-2) | Boot on USB power only, plug the pack in later; and repeat with a fresh pack and a part-used pack (about 14.9 V rest) | the script starts at 0.94, recovers when the reading is good, follows the schedule with the 2 s filter and the rate limits (cap rises at most 0.02 per second); **pre-flight go/no-go item: "spin_cap.lua loaded" and the 10 s cap text seen on the GCS** |

### 2.0b Landing script (D-294, T-352, T-357; part of TP-2 and the tethered hover)
`sitl/lua/landing.lua`, same card folder as `spin_cap.lua`. When the GPS is lost it takes the aircraft to QHOVER (T-428, D-309); steps 2d, 2e, 5a and 5b belong to that. It works in the automatic landings QLAND and QRTL and **never stops a motor**. It turns the wing edge into the wind, limits the lean (10 deg while braking, 3 deg on the ground) and keeps a fence breach from breaking off a landing. The braking limit also works in the pilot's QLOITER. The autopilot stops the motors itself, about 6 s after contact. A hand is on the kill switch in every step with props. Take-off and landing place at the same height within 1 m. Fly the steps in the order of the rows (the numbers are older than the order). "QLAND" in a step means: in the hover, SB down (position 2, `entry.lua`, D-312).
**Every step that arms, props off too, needs a full pack:** under 16.0 V at rest the aircraft does not arm (`BATT_ARM_VOLT`, T-448).

| Step | Action | Pass |
|---|---|---|
| 1 | Props off. Boot with both scripts, 10 min in QSTABILIZE and QLAND | "landing.lua loaded: lean cap, no motor stop" and "spin_cap.lua loaded"; no "STOPPED", no script error |
| 2 | **Card without `entry.lua`, as for 2b and 2c** (it refuses FBWA out of a hover). Props off, armed. Read `Q_WVANE_ENABLE`, `Q_P_ANGLE_MAX`, `FENCE_ACTION`, `Q_RTL_MODE`, `Q_OPTIONS`, `Q_WP_SPD`, `Q_RTL_ALT` in QLAND, in QSTABILIZE and in FBWA. Reboot while in QLAND, read again. Stop scripting from the ground station while in QLAND, reboot, read again | 3 / 0 / 0 / 3 / 327936 / 2 / 20 in QLAND, the second value 3 as soon as "on the ground" comes, after 3 to 4 s (since T-436 also when QLAND came straight out of FBWA); 0 / 0 / 1 / 3 / 327936 / 2 / 20 in QSTABILIZE, QHOVER and QLOITER; 0 / 0 / 1 / 2 / 262400 / 5 / 50 in FBWA and after each reboot |
| 2b | **For 2, 2b and 2c only: card without `entry.lua`** (it refuses FBWA out of a hover, and the aircraft arms in the hover modes only). Props off, armed in QLOITER, nose level, pitot cover on: command FBWA from the ground station (D-301) | "AIRSPEED WRONG" within 1 s, the mode changes to QLOITER (QHOVER without GPS), `ARSPD_USE` reads 0. Reboot: 1 again |
| 2c | Set `SCR_USER1` 1, reboot, arm with the props off, FBWA from the ground station, nose level, pitot cover on; then reboot once more. **Put `entry.lua` back on the card** | "AIRSPEED GUARD OFF, stall test" at the start and at arming, no mode change; `SCR_USER1` reads 0; after the second reboot step 2b works again |
| 2d | GPS loss (T-428), **props off, outdoors.** Armed in QLOITER with a 3-D fix: lay aluminium foil over the GPS until the fix is gone. Move the switch to positions 3, 5 and 6. Take the foil off, wait 20 s, disarm | "GPS LOST, QHOVER, land by hand now" about 1 s after the fix is gone, the mode is QHOVER and goes back to QHOVER from every position that needs a position; `FENCE_ACTION` 0. "GPS back" 10 s after the fix is steady; `FENCE_ACTION` 1 |
| 2e | Fix in both attitudes (T-431), **props off, outdoors.** Carry the aircraft standing, turn it over to level flight and back, ten times, 2 s each | No gap of the 3-D fix over 0.5 s in the log (`GPS.Status` 3 or more). A gap over 1 s would end every flight in the hover: move or tilt the antenna, repeat |
| 3 | Props off. Carry the aircraft round the field for 6 min and set it down where it was armed. Read the relative height | Within 1 m. More: the 3 m line of the script is not safe, stop and report |
| 4a | Tether, wind 2 m/s or less, fresh pack: `Q_M_HOVER_LEARN` 2, hover 60 s, land by hand, read `Q_M_THST_HOVER`. Write it into `A.param`, set `Q_M_HOVER_LEARN` 0 and `INS_HNTCH_REF` to the same value; set `INS_HNTCH_FREQ` to the propeller line in the spectrum of the log. Load, reboot, read back (D-296) | 0.30 to 0.43 (the script needs it; 0.31 to 0.34 expected, EST). Learning is off before any transition |
| 4b | Levers and `entry.lua` (D-307, D-312), **props off**: boot with all three scripts. Disarmed: go through the nine places of the lever table on the flight card and read the mode on the screen. Armed in QLOITER: SC down, SC middle, SB down for 5 s, SB middle, SC up, SC middle. **Still armed,** stop scripting from the ground station and do SB down and SC down again. **Then restart the autopilot: this stopped all three scripts** | "entry.lua loaded". Disarmed: the table, with FBWA in place of the landing and QLOITER in place of forward flight. Armed: SC down is QLOITER (nothing is ready on the ground, under 30 m), SB down is QLAND, SC up is QHOVER. Scripting stopped from outside: the last values stay, SB down is still QLAND, SC down is QLOITER (only a script that stops by an error puts both back to QLOITER). After the restart all three "loaded" messages are back. **Channels in the radio (T-436):** see the table under this one |
| 4b2 | The entry itself, **props off, outdoors with GPS, one person holds the aircraft upright**: bench copy of `entry.lua` with `H_MIN` -5 and `BAND` 9 on the card. QLOITER, stick centred, hold still until "FORWARD READY", switch to position 3, after 1 s tilt the nose down in about 5 s, belly down. Then put the flight copy back, compare its md5 and restart | On the screen QSTABILIZE, FBWA 1.00 to 1.10 s after it (log, `MODE`), CRUISE when the nose is under 21 deg; within 2 s "AIRSPEED WRONG" and QLOITER, because nothing flies. In QLOITER `Q_M_THST_HOVER` is the stored value again (from step 4a), `Q_THROTTLE_EXPO` 0.2, `FLTMODE2` 20, `FLTMODE3` 19 |
| 4c | Factor `GAIN` of `entry.lua`, from the thrust stand (TP-1), warm motor. Read the motor duty at 534 gf and at 731 gf (hover and 1.37 x weight at 1.981 kg; `entry_factor.py` prints them for the real mass), pack near 15.65 V and near 16.4 V at rest, then `python -B entry_factor.py <duty hover> <duty entry> <V>` | 1.48 to 1.54 (1.506 to 1.522 in the model, EST). Three runs within 1 %. Write the mean into `entry.lua` |
| 4d | First hover flight, log: throttle in QLOITER x sin(pitch) after 8 s of steady hover, divided by `Q_M_THST_HOVER`. Log fields: `CTUN.ThO`, `ATT.Pitch`. That is `TYP` in `entry.lua` (0.92 simulated) | "FORWARD READY" comes 9 to 12 s after the climb and stays; a pack under 15.6 V at rest gives "NOT READY" (only at the end of a hover: the aircraft does not arm under 16.0 V, T-448) |
| 4f | Tether, wind 2 m/s or less: QLAND five times. Film the feet | "on the ground" comes only after the feet touch, within 1 s, five times; motors off within 8 s; stands upright |
| 5 | Tether, 2 to 2.5 m/s (the wind limit of a hover-only flight), wind on the belly at the start, five times | Turns the wing edge into the wind; rest as step 4 |
| 5a | Landing by hand in QHOVER, tether, 2 m/s of wind or less, ten times: hold the height, turn a wing tip into the wind within 10 deg, stop 1 m up until the drift is small, go down, stick at the bottom and disarm at once (T-427) | Side drift at the touch 0.5 m/s or less belly to back (film with a ground mark, or `XKF1.VN` and `VE`), nine of ten; no fall |
| 5b | The same without the tether, from 5 m, up to 2.5 m/s, ten times | As 5a. **No flight with a transition before 5b has passed:** it is the only way down after a GPS loss |
| 6 | Free landings from 5 m: five in calm air, then five in 2 to 2.5 m/s | As step 5 |
| 6b | Before the first transition: TP-23 (hold in a hover) flown, TP-24 a and b (airspeed zero and U-tube) done, steps 4b to 4d and 5b passed | all ticked |
| 4e | First three transitions, log: climb speed one second after the switch | 2.5 to 3.0 m/s (2.8 simulated at 1.37 x weight; 0.10 m/s is 1 % of thrust). Outside: correct `GAIN` before the next one: 0.1 m/s too slow = 0.014 x weight = `GAIN` + 0.020 (too fast: minus). Log field: `CTUN.CRt` or `XKF1.VD` |
| 4g | Break off on purpose (T-426, D-310), after step 4e has passed, hand reading under 1 m/s, start of the transition at 45 m, nobody inside 350 m: once 1 s and once 5 s after "Transition FW done", SC to the middle. **The simulation has never flown a nose that comes up faster than its own model** | "early break-off" on the screen for the first one; no motor at full in the log (`RCOU`), 10 m of height lost at most, `Q_TAILSIT_ANG_VT` 32 again 5 s later. A miss: no third transition before the log is read |
| 7 | Landing after forward flight, in 2.0 m/s or less, over the middle of the field: five times SC to the middle and, when it stands, SB down. Then once the low-battery landing: read in the log of the flight before how many mAh were left on the upwind leg over the middle, set `BATT_LOW_MAH` to that value at the end of part B of the pre-flight list, props off, then unplug (the value stays stored). Fly the same lap, hands off the levers. **The warning can come anywhere on the lap** (50 mAh are about 150 m): the whole circle is clear, as always. **After the flight set it back to 790 and read it back.** (Nothing on board can command QLAND out of forward flight; the other places are simulated only) | "lean cap 10 deg" at the hand-over and "lean cap 0 deg" within 10 s; "on the ground" only on the ground |

**"on the ground" in the air: no flight above 2 m/s of wind until it is understood.** A wrong message costs a drift with the wind, not a fall (forced on from 3.4 and 1.4 m in the simulation: 16 of 16 landed upright, side speed up to 2.1 m/s).
**Set-up of the radio (T-436, for step 4b).** The radio has two 3-position and two 2-position levers ([oscarliang.com](https://oscarliang.com/radiomaster-pocket), read 2026-12-25). Read the pulse of channel 6 on the ground station at each place; it must be within 20 us.

| Channel | Lever | Pulse, us |
|---|---|---|
| 6, mode (`FLTMODE_CH` 6) | SC up, SB down | 1165 (position 1) |
| 6 | SC middle, SB down | 1295 (2) |
| 6 | SC down, SB middle or down | 1425 (3) |
| 6 | SC up, SB middle | 1555 (4) |
| 6 | SB up, SC anywhere | 1685 (5) |
| 6 | both in the middle | 1815 (6) |
| 5, arm (`RC5_OPTION` 153) | one of the 2-position levers | under 1200 / over 1800 |
| 9, motor kill (`RC9_OPTION` 31) | the other one | under 1200 / over 1800 |

The pulses are the middles of the six ranges of ArduPilot, as in the simulation (`sitl/lua_test_entry.lua`). Which 2-position lever arms and which one kills: choose when the radio is here, mark both, write it on the flight card (OPEN). Changing SB and SC must never pass through another place for longer than the lever needs: move one lever at a time.

Fifteen free or tethered landings without a fall only show that fewer than about one in five falls (95 %, CALC: 1 - 0.05^(1/15) = 18 %). The simulation carries the rest.

### Rules for every step with a propeller that can turn (TP-1, TP-2, TP-21, tether; review T-434, D-312)

| Rule | Value |
|---|---|
| Goggles (C09) | everybody in the room or on the field side of the line (C09, four pairs) |
| Where to stand | nobody within 30 deg of the plane of a propeller, at any distance in the room. One motor on the stand: 2 m or more behind it, near the axis (EST). Whole aircraft: 8 m (EST, as on the pre-flight list) |
| Holding down | the stand is clamped to a bench that does not move; pull on it by hand with 3 kg first. The aircraft is held by cords that stop it from climbing (tether) or from climbing and turning round (TP-21 only; on the tether it must be able to turn into the wind) |
| Stop | one person does nothing else. Stand: throttle of the WM150 to zero; second way: a 2 m pull cord (C11) on the pack plug, the pack strapped down out of the plane of the propeller, the person behind the stand. Aircraft: the motor kill switch. Works within 1 s; both ways tried before the first run of the day at arming idle |
| First run of a propeller | nut and rotation direction looked at, then 10 s at 30 %, look again, then upwards |
| Stop at once | something loose, a new noise, a smell, smoke, somebody walks in, the number on the screen is not the one expected |
| Never | a hand, a tool or a loose cord nearer than 0.3 m to a disc while the pack is plugged in. Reading, moving, filming near: unplug first |
| Cords | **Tether flight:** one cord, from the lower end of the aircraft (fin tubes) to the sand bag (C10, C11), 2 m (EST), laid out straight to one side before the start. Nothing above the aircraft. **TP-21** needs a cord at the nose, 0.16 m from all four discs (CALC): it runs through a stiff tube, see there |

Source of the 30 deg and of the stop time: `redesign/team/H1/GROUND-TEST-PLAN.md`, "Rules for every props-on card" (rules of the older, larger aircraft). The distances are EST.

### TP-1: bench thrust, derate, current (go / no-go)
X2216 V3 880KV + APC 9x4.5MR (+ MRP) on the stand (G02, G03), WM150 (G01), IR thermometer (G08) for the motor base. rpm from the blade-pass frequency (phone audio FFT), ESC telemetry if it works. The stand uses the flight phase-lead extensions (M22759/32-18, about 0.42 m each).

**Throttle signal (first order, D-291):** the WM150 drives the speed controller. Its page gives a PWM output of 1000 to 2000 us, and the BLHeli_S manual (rev 16.x) says the firmware reads a 1 to 2 ms pulse and detects it by itself; the controller runs BLHeli_S J-H-40. The seller lists only DShot for this board, so try it first with the propeller off. Teach the controller the full range before the first run (full throttle at power-up, then zero, propeller off), so that 94 % is 1,940 us. If the pulse is refused, run TP-1 from the flight controller (V03), which is in the first order for this reason. The flight-controller checks (7c, and the capped output in 7b) are done in TP-2.

| Step | Action |
|---|---|
| 0 | Load `bench/hx711_logger/hx711_logger.ino` on the Nano (T9) with the Arduino program and wire the HX711 as its header says. It prints `millis,raw,gf` ten times a second at 115,200 baud. Not compiled and not run on hardware yet. |
| 1 | Zero the cell (send `t`), put a 500 g reference mass on it and send `c500`, then weigh it again. The reference is 100 US nickels (5.000 g each, usmint.gov coin specifications; the money goes back to the bank), log zero before and after (drift <= 0.5 %). |
| 2 | Measure one finished phase run (motor pad to ESC pad, 1 A or more from the charger: put the run in series with the pack charge lead, charge at 1.0 A, read the current on the WM150 and the voltage across the run with the multimeter): pass <= 10 mohm per lead. |
| 3 | Pack at about 14.9 V rest (run it down on the stand at half throttle and let it rest 5 min; the charger has no discharge function): step throttle 0 to 94 % in 10 % steps, 10 s each. Log gf, A, V, rpm. Repeat on a fresh pack (16.8 V rest) **up to 93 %** only. **No row above 94 %** on a sagged pack (the APC rpm limit). |
| 3a | While the first pack is run down for step 3: stop after 250, 400, 800, 1,200, 1,600 and 2,000 mAh (WM150), let it rest 5 min, write down the voltage. It sets the voltage under which a practice landing no longer arms (T-448; so far 16.0 V, which allows about one landing a pack, EST). |
| 4 | Record thrust, V, A and rpm at **533 gf and 549 gf** (hover thrust at 1.981 kg and at mass +3 %). |
| 5 | Hover hold at 533 gf, 5 min: log motor-base temperature. |
| 5a | Step test (review T-429, S5), propeller on, fresh pack: hold 75 %, command 10 % for 0.05 s, back to 75 %, ten times; then the same on a pack at 15.65 V at rest. In the simulation the change to forward flight does this to all four motors at once. Pass: the motor picks up again every time, no stutter and no restart (listen, and film the propeller at 240 frames/s; the WM150 is too slow to show the current peak). A stutter stops the program before the first transition: change the start-up power or the timing of the speed controller and repeat |
| 6 | Run `python -I redesign/qp/A/bench/bench_analysis.py LOG.csv` (columns as `bench/DATASHEET-TEMPLATE.csv`; a row counts only with a `run` number and a `condition` of `zero_start`, `zero_end`, `fresh`, `sag`, `hold` or `arm`; `motor` contains X2216, `prop` 9x4.5MR; `i_a` is the watt-meter current; log the motor base in `base_c`). Add `--mass WEIGHED_KG` if the derate is 0.855 to 0.889. Save its output next to the log. |

Derate = measured thrust / APC table thrust at the same rpm and air density. Reference point: 10,209 rpm, table 1,151 gf, 14.92 V at rest (`prop_a.py` `full`, EST model).

| Line | Pass |
|---|---|
| Derate | **0.889 or more passes. 0.855 to 0.889 passes only if the weighed mass is at or below the predicted 1.981 kg. Below 0.855 fails.** At 29 Jan the aircraft is not built, so a middle result is provisional until the B3 weigh-in. |
| Motor current | motor A = meter A / throttle. Within +-10 % of the model, one motor alone, EST: 15.7 A at 10,520 rpm (sagged, 94 %), 18.8 A at 11,577 rpm (fresh, 93 %), `prop_a.py` |
| Current limits | <= 24.94 A (`CL-A-MOTOR-I`); <= 32 A for 30 s (maker) |
| rpm, fresh pack at 93 % | <= 11,667 (APC MR limit, `CL-A-PROP-RPM`) |
| Electrical watts, one motor, WM150 at the battery side, 550 gf | **79 W or less passes** (the mission closes at the high drag estimate and mass +3 %). 79 to 90 W: passes only if the first level flight shows the middle drag or less. Above 90 W: fails, the mission time is worked out again. The model gives 75 W, so there are 4 W (5 %) of room: thin. CALC from the energy sum of `CL-A-CRUISE-AVAIL` (D-300, `mechanism/out/T352_tip/benchwatts.py`): hover budget 136.7 s with laps at 45 m, cruise need 132.3 s, 10 % control margin. |
| Motor base | stop at **55 C** (EST, until the heat-deflection temperature of the filament bought is read) |

Fail: the configuration reopens (AM-016). The stand runs one motor, so the four-motor pack current is checked in TP-2.

### TP-2: current limiter and sensor on the H743-Wing (before the harness is fitted)
Wiring: pack -> XT90 -> 12 AWG -> FC BAT-IN / GND; FC BAT-OUT / GND -> 12 AWG -> ESC battery pads (the sensor is between BAT-IN and BAT-OUT, docs.holybro.com kakute-h743-wing, read 2026-11-29). Settings: `Q_M_BAT_CURR_MAX` 72, `SCR_ENABLE` 1 with `spin_cap.lua`, static fallback `Q_M_SPIN_MAX` 0.94, BATT_CAPACITY 2800, BATT_LOW_MAH 790, BATT_CRT_MAH 420. Spin-cap steps: s2.0.
**Pass:** logged battery current within +-5 % of the WM150 at 10, 30 and 60 A and during the 72 A run (a reading near 0 A means the pack bypasses the sensor); the limiter holds <= 72 A with four motors at full stick (4-motor stand or the tethered aircraft); mAh counter within +-5 % of the WM150 Ah; Vx jumper at 8 V, measured under two-servo load >= 7.8 V. With the bay cover fitted on the built aircraft the ESC board stays <= 90 C in a hover hold (IR thermometer; 90 C is EST).
**Pre-arm texts and script memory with all three scripts (T-448), props off, on a full pack:**
1. **Pre-arm texts.** After the calibrations (compass, accelerometers, radio), outdoors, with GPS, receiver and airspeed sensor connected. Wait for the GPS fix, then write down every "PreArm:" text for 2 minutes. **Pass: none.** The simulator arms past this check, so a fault in the settings only the aircraft has (orientation, ports, sensors) shows here for the first time. Repeat it on the finished aircraft.
2. **Script memory.** Set `SCR_DEBUG_OPTS` 8 and `LOG_DISARMED` 1, restart, let `spin_cap.lua`, `landing.lua` and `entry.lua` run for 10 minutes, download the log and read the table `SCR`. **Pass: the largest `Total_mem` is at most 80,000 (100,000 bytes are set; 20 % free, EST), and none of these texts: "Required SCR_HEAP_SIZE", "Insufficent memory", "Unable to allocate", "not enough mem", "out of memory".** Over 80,000: raise `SCR_HEAP_SIZE` and repeat. Then set both back to 0, restart, read back 0.

**Kill switch and radio loss (both with props off):** the kill switch (`RC9_OPTION` 31) stops all motors within 1 s; transmitter off with motors running gives the failsafe action set in `A.param` (in a Q mode, QLAND within 1.2 s: `RC_FS_TIMEOUT` 1.0, `THR_FAILSAFE` 1).
**Before the tether (D-240):** confirm the ArduPilot `INS_POS1_X/Y/Z` reference point (the params assume the CG), measure the IMU chip position on the board. The built CG is known at the weigh-in only: set INS_POS1 then, before the tether (build step of the final weigh-in).

### Arm acceptance (build check, before the motors are wired)
Four arms, motor and cup fitted. **Tap:** 23 to 35 Hz, the four arms within 8 % of each other. **Static:** 0.90 kg hung at the motor, deflection 2.9 mm or less; below 1.6 mm re-check the clamp. Numbers: audit E2-8, double-check V2 (2026-12-22).

### TP-3: landing pad foam (before the feet are bonded)
Two candidates, both in the BOM: the foam kneeling pad (T7; foam and thickness not stated, so measure both and glue layers to 33 mm; it should spring back) and the XPS sheet (FOAMULAR 150, R01, crushes and does not spring back). Cut each to a block whose area gives the model plateau; areas for 70 to 170 kPa are in `docs/audits/2026-12-24-T337-landing.md` (EST). If both curves pass, use the kneeling pad. If neither passes, buy an EVA block and repeat.

| Step | Action |
|---|---|
| 1 | Cut a 33 mm high block of each candidate, 12 x 15 mm or the area chosen (laminate if the sheet is thinner). Drop rig (G03 wood): 0.41 kg and 0.82 kg from 73 mm (1.2 m/s), 3 drops each. Logger: the H743-Wing IMU on the drop mass, batch log at >= 1 kHz (confirm the rate first; a 16 g saturation is a fail). Phone slow motion gives stroke and rebound. |
| 2 | Measure the whole force-stroke curve to **22 mm** (slow crush with the G02 cell, or force and stroke from the drop record). From the drops, fit the damping ratio zeta. **Accept zeta 0.02 to 0.05.** At 0.06 the weakest frame bond (centre node C3) is 1 % above its limit, at 0.07 it is 15 % below: use the other foam. Below 0.02 no landing case has been run (T-351, 1.981 kg, side speed 0.65 m/s, flying CG; EST). Note recovery after the crush. |
| 3 | Put the measured curve, in place of the assumed flat plateau, into the landing model `structures/landing_a.py` and run its landing cases and load-path rows. |
| 4 | **Foot friction (T-352).** Three blocks of the chosen foam under one stiff board, in a triangle, faces 12 x 15 mm. Load it to 5, 20 and 60 N per foot and pull it level, within 3 mm of the ground, about 50 mm/s for 0.5 m, with the G02 cell (EST: too coarse below about 20 N per foot, then use a small luggage scale if the team has one). Surfaces: the ones at the field (grass dry and wet, packed dirt, asphalt) and bare plywood. 5 pulls each. Record the peak and the steady pull, pull / weight = friction. Note every pull where a foot digs in or catches: that is a trip, not a friction value. **Pass: 0.9 at most on every surface that is flown from, and no foot that catches** (the landing model was run from 0.4 to 0.9). Lower than 0.4: run the landing model with the measured value. |

**Step 3 command** (curve CSV as `bench/PAD-CURVE-TEMPLATE.csv`; 40 landing cases at 1.981 kg, from the repo root; put the built mass if it differs): `python -I redesign/qp/A/mechanism/out/T337_land/land_t337.py 1.9810 land_curve.json --pad-curve MEASURED.csv` (`--side-speed 0.65` for the drift cases at that speed; `structures/landing_a.py --pad-curve MEASURED.csv` for its own 10 cases).

**Pass:** the model with the measured curve meets its limits (stroke <= 22 mm on the 33 mm pad, tilt <= 3 deg, load factor <= 12 g, fin rib factor >= 1.0) and every x2.23 load-path row is >= 1.0 with the measured curve. A peak foot force over 56 N is a fail until those rows are re-run (the frame was checked for 41 to 56 N). Fallback: a 36 mm pad (D-243); if the pad grows, re-check A-P9 tip-over. A foam that does not recover needs inspection after every landing and spares.

### TP-4: CF-in-Al bond push-out and hub ream size (before the cage bonds)
Specimen: offcut of the 10x8 arm tube (R16) bonded in a 6061 sleeve, L 32 mm, n = 5 push-out + 3 torsion; prep as the build (abrade, solvent, glass-scrim wrap), cure 24 h. **The sleeve bore is reamed to the measured tube OD + 0.2 mm, and this coupon sets that ream size for the hub.** Report mean shear = peak / (pi x 10 x L).
**Pass:** min of 5 >= 4.47 MPa x (1 + u), that is **4.5 kN x (1 + u)** on the 10 mm tube (u = rig uncertainty). Fail: longer sleeve, second bond line, or credit the 3 mm cross-pins (needs its own CF-wall bearing coupon).

Root fitting FIN-003 coupons (6061, abraded, isopropyl alcohol; n = 5 each unless stated, proposal):

| Coupon | Specimen | Pass |
|---|---|---|
| Plug-in-rib shear | 6061 plug in a 25x23 CF rib end, L 31 mm, push-out | min of 5 >= 2.0 MPa (EST allowable, T083b_report s3) |
| Ring-on-tube shear | 6061 ring on a 16x14 CF tube, L 38 mm, push-out. **n = 2**: the 1 m tube R02 leaves 111 mm, two pieces of 50 mm. The same bond (carbon tube in 6061, same epoxy, same prep) is tested five times in TP-4, at 4.47 MPa, 1.8 times this pass line | both >= 2.5 MPa (the 2.0 MPa allowable x 1.25 for two pieces, EST) |
| Ring and plug peel | read from the ring and plug push-out pieces above, no extra tube | record; a measured strength below what Q1c / Q7c need means a 60 mm ring (T083b_report s3 note b) |
| CF wall bearing | rib wall on the plug, fin tube in the ring; read from the same pieces, n = 5 (rib) and 2 (fin tube) | >= 13.2 MPa (rib) and 12.4 MPa (fin tube) without failure |

### TP-5: interlaminar shear, same detail as built (before the cage bonds)
10x8 arm tube (R16) + 12x10 doubler (R08) + chamfered 6061 sleeve, n = 5, load-ratio test. **Pass:** failure load >= KF 1.725 x the dynamic factor (at least 1.5) x the design load of that joint (D-223 s2), x (1 + u). So the test moment is 1.725 x 1.97 (arm tube factor, D-223) x M_design x (1 + u). **The test moment is never under the propeller strike either: 9.8 N m, factor 1.0, x (1 + u)** (2.2 times the flight value between the layers, `docs/audits/2026-12-24-T346-structure-reruns.md` section 10; there is no other check of this place). **Open:** M_design, the landing arm-root moment on the 10x8 arm, is not in `structures/` (flight thrust 2.88 N m and the 9.8 N m prop strike in `arm_cup_checks.md` are not landing loads). Owner: the engineering team's structures role, by 15 Jan 2027. Fail: no named fallback; reviewer rules.

### TP-7: printed joints (before the judged parts are printed)
PETG (R03, printed on the Jacobs Prusa; own filament is assumed to be allowed, D13) tensile bars, in-layer and interlayer, n = 5 each. **Pass:** min of 5 (or mean - 3 sigma) >= 20 / 9.5 MPa x (1 + u) (EST allowables). Print z-up where the part is printed z-up (D-215). Fail: revise the joint; reviewer rules.

### TP-8: glass skin coupon (before the wing skin lay-up)
1080 glass (1.45 oz) + 635 epoxy on FOAMULAR 150, 1-ply and 2-ply beams, 4-point flexure and a torsion strip, n = 3 each. r = measured wrinkling stress / estimate (T071_wing_skin.md). **Pass: r >= 2.56** (dynamic factor 2.23 / reserve 0.87 of the skin under the rigid-body landing load; D-223). The 2.26 written here before uses the factor of the arm tube, 1.97; the wing skin has no factor of its own yet, so the larger one of the wing bridge counts (`docs/audits/2026-11-21-DAF-ruling.md`). Fail: add a ply, then re-run the mass and landing rows.

### TP-9: pad friction drag (withdrawn 2026-12-25, D-312, review T-434)
It tested a pad with a face of packing tape against a line of 0.30. The aircraft has no tape on its feet (build guide C9), and the landing model no longer needs a slippery foot: it passes from 0.4 to 0.9 (`docs/audits/2026-12-24-T352-tip-over.md`). TP-3 step 4 measures the bare foam instead.

### Wing twist test (finished wing, before first flight)
The flutter cases take credit for the glass skin. The line is the calculated lower-bound stiffness of the skinned cell, **GJ 109.36 N m2 from y 0.052 to 0.40** (`mechanism/out/T084_data/cell_props.txt`; audit S1-3, double-check V4). Clamp the wing at y 0.052, apply **1.96 N m** (1.0 kg at 0.20 m) at y 0.40 and read the twist between the two stations with a 36 in dowel (C07) taped along the chord at each station as a pointer, tip height on a steel rule (0.36 deg moves the tip 5.7 mm, CALC). **Pass: 0.36 deg or less** (T L / GJ with L 0.348 m, CALC). Fail: run the flutter cases again with the measured GJ; every case must reach 28.8 m/s (spar and tape only gives 25.9 with fins off, V4). The lowest GJ that still passes is not computed (—).

### TP-12: fin rib torsion proof (before the cage bonds)
A piece of the R15 25x23 offcut (about 0.57 m is left), end plugs bonded. Clamp one end; hang or pull at a 0.30 m lever and read the G02 10 kg scale: **26 N m is 87 N at 0.30 m** (CALC; 26 N m is the 30 MPa EST allowable on this tube, audit E2-12). **Pass:** no crack and no permanent twist. $0.

### TP-15 to TP-18: elevon tests (2-ply glass elevon as built, D-271)
Specimen: 2-ply 1080 glass / 635 epoxy closed cell, horn with 0.5 mm CF cheeks, rib strapped. TP-15 (a), TP-16 and TP-17 run on coupons after the main order arrives, before the wing build; TP-15 (b) and TP-18 after the build (BUILD D5b). The load factors are the claims' own, each x (1 + u).

| TP | Rig | Load and **pass** | On fail |
|---|---|---|---|
| TP-15 free play | Servo locked at neutral. The C07 dowel as a long pointer, and a ruler (a dial gauge if the Jacobs shop has one) on the trailing edge at a measured radius r. (a) 3 linkage coupons, (b) both built elevons | Play = atan(x / r). **Pass: <= 1.0 deg** (the free-play budget is 0.863 deg, `CL-A-LINKAGE-FREEPLAY`). Record the servo unpowered with the horn clamped too | tighter holes or a shimmed Z-bend; reviewer rules |
| TP-16 horn and rib | 100 mm of real elevon with rib, horn and clevis pin, n = 3; clamps 50 mm each side of the rib, pull along the chord through the clevis pin; lever rig, G02 cell | **36.8 N for 30 s** then **56.9 N for 5 s**: no crack, no slip, set < 0.5 deg; hole growth <= 0.1 mm (**a 1.17 mm pin must not enter**, or measure from a scaled photo) | deeper rib, skin patch, bushed hole or a servo torque limit; re-run the claims |
| TP-17 torsion | about 160 mm elevon section, root clamped, torque through the horn hole (force x 9.155 mm), n = 3 | Step 1 **0.166 N m** for 30 s (source open: audit E2-5 gives it without a derivation); step 2 **0.521 N m** (56.9 N) for 5 s; step 3, one specimen, **0.75 N m**. No crack or debond, twist set < 0.5 deg | spanwise CF tube in the elevon; re-run |
| TP-18 built stall | Each built elevon, servo at 8 V. **The servo stalls against a fixture that holds the horn. Never against the stop tab before the cap-pull coupon (TP-18b) has passed**: the tab was redesigned in D-292, the foam under a stop boss is not proved | **56.9 N for 5 s**: hole growth <= 0.1 mm (1.17 mm pin), no crack in horn, rib, slot tape or keeper, set < 0.5 deg | strengthen as TP-16; no flight |
| TP-18b lens-cap pull (coupon, before the wing caps are bonded) | One printed lower cap WNG-008-RL bonded as in step C2b on a 60 x 120 mm piece of core foam with the same glass skin and the strip window cut as in the core, so that the stop bosses pass through it as on the aircraft. Hang the load from the face the stop tab presses, first on one boss, then on the other. n = 2 | **33 N on each boss for 5 s** (22.7 N stop force at servo stall x 1.4375): no lift, no crack in the cap, no tear in the foam. CALC: 0.09 MPa if both bosses share the whole bond, 0.78 MPa if one wedge carries it alone, against 0.129 MPa EST for the foam | widen the cap flange or tie the cap to a glass strip under it, repeat; until it passes the elevon may not be driven against its stop |

**Hinge tape pull test (part of TP-16; before the damper is bonded).** Tape product and width: named on arrival (—). Real tape on the real skin. Pull at the horn: **56.9 N for 5 s** (0.18 N/mm over the 310 mm elevon), then **17 N for 30 min at about 50 C**. Pass: no lift at any tape edge. Fail: other tape, or bond the hinge to the glass skins.

### TP-21: hover yaw authority (before the first tethered hover)
The aircraft hangs on a cord from its nose, a second cord ties the lower end to a weight on the floor, so that it cannot climb or swing. **The nose cord runs through a carbon tube that stands on the nose** (a cut-off of the arm tubes, R16, 0.44 m; its foot is taped to the nose) and both cords are pulled tight before the start: a slack cord could fall into a propeller when the motors carry the weight. A third, slack cord stops it after about 20 deg of turn; it is tied to the fin tubes, under the propellers, and runs level to the post. **Nobody inside 8 m and no hand near it while the pack is plugged in.** The yaw cord starts at a 0.10 m arm fixed to the fin tubes, **under the propellers, not in their plane** (the discs begin 0.16 m from the middle, CALC), and runs level to the G02 cell, which is screwed to a post 2 m or more away and read on the computer. The pass torque is then 3.5 N, 357 g; calibrate with the 500 g reference, pack unplugged. Then +-0.10 throttle difference. The separate 1 kg cell and the bearings (B03, B04) are not bought (D-291). **Pass: 0.35 N m or more. 0.30 to 0.35 lowers the wind limit. Below 0.30: stop, no free hover** (`CL-A-YAW-MODEL`; model 0.363 N m).

### TP-22: hinge damper (before the elevons are closed; each elevon)
Elevon and damper fitted, servo rod off. **Wing level, hinge line horizontal. Hang the weight straight down from the elevon, 50 mm behind the hinge; no rod.** Let go from the stop. Film at **240 fps** and time the pass from 10 deg before neutral to 10 deg after it (speed = 20 deg / time). Use three weights in equal steps: **5, 10, 15 g** at room temperature; **3, 6, 9 g** warm (about 50 C). c = (torque 2 - torque 1) / (speed 2 - speed 1). Step ratio = (speed 3 - speed 2) / (speed 2 - speed 1). Cold (after a night at about 0 C): 10 g and 20 g. **Before the first real use, run it once on a dry damper. It must fail.**

| Temperature | Pass |
|---|---|
| 25 C | c from **2.0e-3 to 3.6e-3 N m s/rad** and **step ratio 0.85 or more** |
| about 50 C | c **1.2e-3 or more** and **step ratio 0.75 or more** |
| about 0 C | torque at the servo slew rate **0.0536 N m or less**, that is c <= 5.6e-3 at 9.5 rad/s (CALC; slew rate `review/QP-4/FIXES2.md` s2) |

A low step ratio means the damper is too weak, whatever c reads. The step-ratio limits are EST: they assume an own-weight moment of -0.5 to +1.0 mN m and a hinge spring of 0 to 0.005 N m/rad. Do not thin the fluid without checking the 1.2e-3 lower line. Source: audit E2-3, E4-13; fixes review 2, B1.

### TP-10b (T-085): T-A-TAP: modal tap test of the built airframe (D-185 (a), A-P10(a) and (c))
Why a test: the beam FE puts the governing mode at 84-107 Hz (band edge 94 Hz) or places strong modes at 230-330 Hz depending on the wing cell, the pack on its tray and the hub joint, none of which it can settle (`T085_report.md`, `T066_record.md` s5). D-185 (a) is therefore judged on the measured modes; the rule is not changed.
**Method (category: test; the processing is the FE metric applied to measured driving-point data).**
| Step | Action |
|---|---|
| 1 Setup | Fully assembled airframe as flown (4 motors with props and nuts, ESC, FC on its soft mount (carrier, 4 inclined silicone Shore 30A pads, D-274), wiring, pack on the tray with both straps and the pad, fins), **with the pack at the flying position (where the balance reads 24.0 to 30.35 mm, see Flight settings)**. Weigh it (G02 scale) and mark the pack position on the tray. Repeat the motor-station driving-point sets of step 4 with the pack at its forward stop (CAD x -37 mm) only if the flying-position result passes, for the record. Hang it free-free from two soft elastic cords (bungee loops, 0.6 m or longer) round the spar at |y| 0.15 m, level, nose up not required: the rigid-body hang modes must be < 2 Hz (check by one tap and the FFT; if not, lengthen the cords). The FE is free-free. [Wording from `mechanism/out/T123_vib_flying.md` s6, pad material updated to D-274.] |
| 2 Sensor | The H743-Wing IMU (V03) is the accelerometer: take the FC off its stack and tape it (rigid, 3 axes aligned to x aft, y right, z up) to the station being tested; log the raw IMU batch (ArduPilot `INS_LOG_BAT_*` raw batch logging). **Confirm the logged accelerometer rate is >= 2 kHz and the range is not clipped by the hit before the test** (D-223 / TP-3 rule); if not, use a +-16 g I2C accelerometer on the Nano (about $5-10 EST, not in the BOM, so a purchase to approve). Phone accelerometers are not used (rate about 400 Hz or less, below the 321 Hz band edge needs). Mass of the FC and tape stays on the station; the FE lump is corrected by the weighed mass. |
| 3 Impulse | Pendulum hammer released from a fixed angle (fixed height, marked) at the motor cup (X-mount plate) so the hit is at the driving point. Calibrate the impulse I (N s) by hitting the 1 kg reference mass hung free with the FC on it: I = m x (peak velocity change = integral of the logged acceleration); repeat 5 times, I is the mean, u_I the scatter. A soft tip lengthens the pulse to about 2-4 ms (flat to > 100 Hz only: check the pulse width on the reference mass; use the hard tip for the 100-400 Hz band). **Bandwidth check on both: the reference mass AND the motor cup.** The reference-mass hit gives the pulse of that contact only; a hit on the stiff installed cup is shorter. So also hit the installed cup (airframe hung, FC on the cup, hard tip), log the impulse record, and take its spectrum: the usable band is where the spectrum has not rolled off by more than 3 dB (team criterion, EST) from its low-frequency level and stays above the IMU noise floor. It must reach 321 Hz on the cup; if not, change the tip or the release height. A mode above the usable cup band is reported as "not measured" and counts as undecided (step 6), never as a pass. |
| 4 Driving points | Four motor stations (UR, LL, LR, UL), three axes each: hit along x (thrust), y, z at the station while the FC sits on the same cup: 12 sets, 5 hits each (60 hits), 2 s record per hit. Plus one set each at the hub (x, y, z) and on the pack (z) for the shape check. |
| 5 Processing | For each record fit the sum of decaying sinusoids (or read the FFT peaks, then a half-power / log-decrement damping zeta_k): the acceleration amplitude of mode k at the driving point is A_k = omega_k x phi^2 x I, so **phi_ik^2 = A_k / (omega_k I)** (mass-normalised, kg^-1; the same quantity as the FE `v` squared). cx_k = sqrt(sum over the 4 motors of phi_x^2), cy_k = sqrt(sum over the 4 motors of (phi_y^2 + phi_z^2)): the FE definition used in `structures_a.py`. u = sqrt(u_I^2 + (scatter of A_k over the 5 hits)^2 + (0.10 sensor-mass allowance EST)^2), as a fraction. |
| 6 Pass rule | **D-185 (a), unchanged: no mode in 94-321 Hz (hover 1P / 1.2 to cruise 2P x 1.2) with cx or cy >= 0.5.** Applied to the measurement as: pass if every mode in the band has max(cx_k, cy_k) x (1 + u) < 0.5; fail if any mode has max(cx_k, cy_k) / (1 + u) >= 0.5; between the two the mode is "undecided" and counts as a fail until the FE with the stiffness updated to the measured frequencies (change the hub-joint and tray / pad stiffness only, keep the CAD masses) gives cx, cy < 0.5 for it. A mode seen only at one motor station (phi^2 at one motor >= 0.25 kg^-1 alone) is strong by itself. |
| 7 A-P10(c) | Every measured mode in 10-400 Hz within +-20 % of the FE (the corner that brackets it: kd / nom / hi). [T-091 wording update: the window starts at 10 Hz, not 60 Hz, so it covers the modes that set the pitch gain margin on the T-085 model: bridge mode 16-18 Hz, first symmetric wing-flap / cage mode **26.8-29.7 Hz** (the closed-loop pole that limits the pitch GM, `T089_report.md`), 42-47 Hz, and the 94.6-108.7 Hz wing-flap / cage-bounce mode (D-185 governing mode, `T085_report.md`); the iteration-2 cage windows 9-17 Hz and 21-43 Hz are superseded. Also record the damping zeta of the 27-30 Hz and 94.6-108.7 Hz modes: the T-089 forced response and pole position assume zeta 0.3-1 % (EST).] Modes that move more than 20 %: re-run the rate-loop gain-margin check with the measured frequencies (`fu_cage.py` method, D-191). |
| 7b FC mount (D-274, T-133; review fixes M2 / M3; T-135 audit fixes N-C1 / N-M6) | Tap the FC carrier (not the board) in x, y and z, and at a carrier corner (off the pad centroid, so the rotations about x, y and z are excited), with the FC IMU logging on the mount as flown (pack at the flying position). Fit each mount mode frequency and its damping from the ring-down: log decrement delta = ln(a_n / a_n+1) per cycle, zeta = delta / sqrt(4 pi^2 + delta^2). Translations from the accelerometer, rotations from the gyro of the same raw batch log; if the gyro ring-down of a rotational mode cannot be fitted, its damping is taken equal to the translational value of the same pads (stated as ASSUMED: same material and the same pads carry both; the analysed rows set rotational = translational damping, `t133_filt.py`). No new equipment (AM-030). **Pass band (T-135 N-M6; every analysed row inside it meets A-P10 (b) <= 30 m/s2, worst 25.26 m/s2, and (c) GM >= 2.0 at both pack stops and both modulus variants, `mechanism/out/T135_report.md`):** the three translational mount modes within **29.3-32.5 Hz, trim target 31 Hz**; **32.5-35.8 Hz is accepted only when the measured zeta <= 0.07**; the rotational modes scaled the same way: **68.6-76.2 Hz about x and z and 123.5-137.3 Hz about y** (up to 83.8 / 151.0 Hz only when zeta <= 0.07); damping on every fitted mount mode within **0.035 <= zeta <= 0.14 (0.22 <= delta <= 0.89)**: below 0.035 and above 0.14 are not analysed. The six modes move together with the pad section (one cut, one material); a set with translations and rotations at opposite ends of their ranges is outside the analysed rows: re-run before flight. **Pad modulus is uncertain (EST):** Shore 30A is 1.14 MPa by Gent (whose relation departs from data below 40A) and 0.73 MPa by the BS 903 relation (S = 100 erf(3.186e-4 sqrt(E)), Wikipedia "Shore durometer", read 2026-12-05); a +-5 point durometer tolerance alone spans 0.92-1.40 MPa (Gent 25A-35A). **Trim before bonding (T-135 N-C1; build step E3e):** cut the four pads 3.6 mm square from the 6.35 mm sheet (the section that puts the softest estimate, 0.73 MPa, at the 35.8 Hz ceiling, so every estimate starts at or above the band), fix them on a **temporary removable fixing (one layer of the stock double-sided foam tape cut to the pad face)**, tap, then trim all four pads equally on fresh tape and re-tap until the translations read 29.3-32.5 Hz, aiming at 31 Hz (2.87 mm at 1.14 MPa, 3.35 mm at 0.73 MPa, `T133_data/t133_geo.size_for`; the tape adds compliance, so the bonded mount reads slightly higher). Then **bond with the RTV silicone (BOM S2, Permatex 80050) at that final section, cure 24 h, and repeat the tap once: the post-cure reading is the acceptance reading** for the pass band above. **If the 3.6 mm pads already read below 29.3 Hz** the sheet is softer than 0.73 MPa: cut a new, larger set and repeat; if the side would exceed the 4 mm pad the wedge face is drawn for, stop and re-source a harder sheet (conductor decision). **If the trim would need a side under 2.5 mm** (modulus above about 1.40 MPa), stop, re-source a softer sheet (a new BOM line, conductor decision). Damping outside 0.035-0.14: a different pad material, same re-run. **Order and names (T-135 review M1 / review 2 N2, N3; build step E3e):** the spacers and the FC are stacked and the four M2 screws (E3a) fitted BEFORE any tap; the trim tap, the post-cure tap, the proof check and the loop re-tap are bench taps taken with the FC on the mount and its IMU logging. The post-cure tap taken with the E3a screws in is the **bench acceptance tap**. It is taken before the FC leads are soldered (E3b, E3h), so it is not 'as flown': **this 7b tap on the finished, wired airframe is the flight acceptance reading and governs.** **Bond proof (displacement-limited, T-135 review M2 and review 2 N1; no new equipment, AM-030):** first a coupon (one strip RTV-bonded between PETG scraps, 24 h, pulled apart by hand: it must fail in the silicone, not at the bond line); then on the aircraft, before the safety loops go on, move the FC carrier by hand **3 mm** (3 mm feeler or ruler gauge) along each of the three axes in turn, **held 60 s each**: pass = no peel or gap at any of the 8 bond faces and the tap reading afterwards still in the band. **STOP at the first visible peel, never beyond 3 mm.** Basis: 3 mm is about 4 x the quiet-flight travel of about 0.8 mm (30 m/s2 at 31 Hz); pad strain at 3 mm is about 29 % axial and 41 % shear (EST, reviewer's estimate); 7 mm would be about 64 % / 90 % strain, outside the linear range, and came from the withdrawn 231 m/s2 case (excluded from steady flight by Q_M_SPIN_MIN 0.23). Larger travel is covered by the two slack safety loops (10 mm), not by the proof. No force criterion is used (22 N would imply about 17 mm on the 6.35 mm pad). Then the two slack glass-yarn safety loops (E3e) and one more tap (within 3 %). **Inspection interval:** each flight day look at the 8 bond lines and both loops; repeat this tap every 5 flights and after any hard landing or crash; after any re-bond repeat cure, tap and the 3 mm displacement proof. **Parameters checked before the first hover (T-135 N-M4 / N-M5):** INS_HNTCH_BW 30 (the GM >= 2.0 basis with the tracking notch), Q_M_SPIN_MIN 0.23 and Q_M_SPIN_ARM 0.10 (A.param), which keep armed idle (1,236-1,406 rpm) and minimum flight rpm (2,842-3,217 rpm) out of the mount resonance (1P 1,760-2,150 rpm); confirm with an FFT of the armed-idle and spin-min IMU log that no peak above 30 m/s2 appears. After any change, re-run the T-133 / T-135 set (`mechanism/out/T133_data/t133_filt.py`, `t135_gm.py`) with the measured frequencies and damping before any flight. This step is the gate for A-P10 (b) / (c), before the first tethered hover. |
| 8 Record | Frequencies, zeta, phi^2 by station and axis, I, u, the hang-mode frequency, the FC rate, photographs of the hang; the impulse spectra (reference mass and cup) with the usable band, one table in `T-A-TAP` evidence. |
| Equipment | In the BOM: FC (V03), motors and props, G02 load cell, G07 pocket scale, G06 caliper. Elastic cord: C11. $0: pendulum hammer, 1 kg reference mass (weighed on the G02 cell), laptop and Python. Not in the BOM, only if the IMU rate fails: a +-16 g I2C accelerometer ($5-10 EST). No force hammer, force frame or purchase is needed (the impulse is calibrated on the reference mass). |
| When / who | After the build and before the first tethered hover (the VIBE check in A-P10(d) is the second line); about 0.5 day, 2 people, team lab or the Jacobs makerspace. The result closes the D-185 (a) row; the test does not gate the 29 Jan 2027 go/no-go (s0 item 6). |

### TP-11: A-P6 stall, CLmax measurement (not part of the go / no-go)
A-P6 (DERIVED): clean stall Vs <= cruise / 1.3, with Vs = sqrt(2 m g / (rho S CLmax)). S is the drawn 0.2262 m2; on the CLmax 0.75 EST value (UIUC section data suggest 0.75 to 0.91 for the wing, ASM-A-CLMAX in `proofs/claims.a1_flight.json`) 1.3 Vs is 17.96 m/s at the predicted 1.981 kg against 18 m/s. D-281 (AM-122): CLmax is measured before any span change.
**Every wing-borne flight before this test has passed is flown at 18.5 m/s cruise (`AIRSPEED_CRUISE` 18.5), without mission laps (D-297).** **In-flight stall of the built aircraft** (no wind tunnel on the Jacobs list), rewritten 2026-12-25 with a flown procedure (T-435, D-312, `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`).

| Step | What | If not |
|---|---|---|
| 1. Before | TP-24 a to c done, first level flight flown. Still air (hand reading under 1.0 m/s). Weighed mass, pack at the CG of the day. Start as on the flight card, 50 m downwind of home. Nobody under the leg | another day |
| 2. Settings | At the end of part B of the pre-flight list, **props off**: `SCR_USER1` 1 (airspeed guard off) and `SCR_USER2` 1 (position 2 is FBWA in forward flight). **Do not restart. Unplug the pack.** Then part C (props on) and part D. The start in part D is the test start: read both texts there, "AIRSPEED GUARD OFF, stall test" and "position 2 is FBWA, stall test". They hold for this one start; the scripts write both back to 0 | one text missing: unplug, props off, this step again |
| 3. Way out | **Climb to 50 m in the hover** (not 35), then forward flight as on the card: it ends about 80 m high. Fly one lap, 40 m past the downwind end of the leg, and turn into the wind; wings level. SB stays in the middle until step 4. **Break off up to here: SC to the middle, as always** | under 75 m: come back, land, start again |
| 4. Stall | Throttle stick in the middle, as in the whole flight. **SB down first, then SC to the middle** (position 2, FBWA). Throttle stick back to idle in about 3 s. Pull the pitch stick just as much as keeps the height, in the end to the stop. Wings level with small roll inputs | **Break off in step 4 while the nose is still up: throttle stick to the middle, SB to the middle.** Then it hovers. The usual "SC to the middle" does nothing here, SC is there already. **From the first sign of step 5 on there is one way out: step 6, SC down** (into the hover it fell from 65 to 24 m in the simulation) |
| 5. End, by the first of these | the nose falls although the stick is at the stop; it has been sinking faster than 3.5 m/s for **3 s** (the second person watches the climb rate on the screen, calls "sinking" and counts one, two, three); 4 s with the stick at the stop; **60 m on the screen** | - |
| 6. Recovery | **Pitch stick to the middle and SC down: forward flight** (position 3, CRUISE), throttle stick to the middle. Count to three. **Not into the hover:** out of a stall the way to the hover cost up to 49 m of height in the simulation, the way through forward flight 30 m at most | - |
| 7. Way back | SC to the middle: position 2 is the hover again after the first stall. SB to the middle, then SB down: landing by the script. Read the log. Three runs, one per flight (the settings hold for one start), the lowest result counts | **No stall flown? Unplug the pack before the next flight,** else position 2 is still FBWA and the airspeed guard is still off |

**What to expect (simulated, 19 flights `T436_st_*`, three strengths of wing):** the end comes 3 to 6 s after the lever, the lowest height is 50 m, the highest 82 m, the farthest point 166 m, the highest speed in the recovery 21.1 m/s (line 21.6, thin). These flights go over the lines for pitch use, angle of attack and stall margin on purpose: that is the stall. From the change back to the hover on every line holds, the landing included.

**Reading the log:** lift = the acceleration along the belly axis x mass; CL = 0.96 x 2 x that force / (rho x 0.2262 x V^2), V the calibrated airspeed, rho from the day's temperature and pressure; take the highest mean over 0.3 s from the moment the motors are at idle (`RCOU`) to the recovery, not earlier. 0.96 turns the force square to the chord into lift (alpha about 12 to 15 deg, EST). **Throttle at idle, not in the middle:** with the motors running the reading comes out about 12 % too high, because they help to raise the nose (+11.5 to +12.9 % in 8 flights). At idle the reading of the simulated wings was 0.5 to 3.0 % too low, for a wing of 0.52 to 0.86, so the test errs on the careful side (true speed and mass; the error of the real sensors comes on top). Given up 1 to 2 s earlier it was up to 12 % too low: enough to fail a good wing. **So a run counts only when the lift in the log had passed its peak 0.3 s or more before the recovery** (19 of 19 in the simulation; 27 of 44 with an earlier end).
**Pass:** measured CLmax at or above what the stall claim needs at the weighed mass, with rho 1.20: **0.747 at 1.981 kg, 0.769 at mass +3 %** for 1.3 Vs = 18.0 m/s (cruise is flown at 18.5; the 0.5 m/s is the allowance for sensor error, D-300). Less than 4 % above the need (2 % in speed) passes but is reported as thin (audit E4-14). **What the result allows (D-300, `mechanism/out/T352_tip/line395.py`):** 0.75 or more: mission laps at 2.0 m/s of wind with a built mass up to 1.99 kg; **0.77 or more: the same up to 2.02 kg** (D-308). Under 0.77 an aircraft over 1.99 kg stays in still air. More wind than 2.0 m/s is not released by this test. It needs a new simulated round that keeps every line, whatever CLmax is measured (D-311; the older text gave 2.5 m/s from 0.77 on and 3.0 from 0.82 on). **Fail:** no mission laps; raise the cruise speed first, using the cruise-time margin; if that is not enough the configuration reopens (AM-016). Dillon is told.

#### TP-13 (new): rib-to-CF-bulkhead bond (D-226; closes G-2)
| Item | Value |
|---|---|
| What it closes | `docs/audits/2026-11-21-saddle-loadpath.md` s3 row "Rib to bulkhead": RF 0.90 at L 99.5 mm (2.21 MPa), 1.16 at L 113 mm (1.73 MPa), "needs a 4-ply 0/90 wrap, or the plates extended to the rib top (EST)". The row was computed for the earlier, smaller rib; for the drawn 25x23 rib it is not recomputed ("—"). |
| Specimen | A rib end bonded to a 0.5 mm CF bulkhead (T2) with two 7 mm epoxy fillets (T4, T12 flox): n = 5 as drawn and n = 5 with the 4-ply 0/90 glass wrap (T3) |
| Rig and instrument | Lever rig (s3); effort from the 10 kg cell; load applied as the moment and shear taken out over the bond length L |
| **Pass** | **Fillet shear stress at failure, min of 5, >= 2.21 MPa for L 99.5 mm (the s3 demand at x2.23, RF 1.0) or >= 1.73 MPa for L 113 mm.** The 2.0 MPa epoxy value behind RF 0.90 is an EST allowable (s3), so the test replaces it. No margin beyond the x2.23 already in the demand is stated in the source: "—". |
| On fail / adoption | As drawn (no wrap) is expected to fail (RF 0.90); the wrap is then the adopted fix and the wrapped specimen must pass the same line. If it still fails: extend the plates to the rib top under the FIN-006 fairing (EST, mass "—") or use L 113 mm; reviewer rules. |

#### TP-14 (new): CF wall bearing in the 6061 socket (D-226 "socket bearing '—'"; closes G-3)
| Item | Value |
|---|---|
| What it closes | Saddle-loadpath s3 row "Bridge CF wall bearing in the 6061 socket": demand 48.5 MPa on the CF wall (6M/(D L^2) + V/(D L), P7.2 N6 equivalent); allowable "—". SL-5: add it to the TP-4 coupon. CF plate shear and bearing allowables are also "—" there; no number is given for them in the sources. |
| Specimen | 16x14 CF bridge tube (R02 offcut) in a 6061 socket piece (T1 / T11 offcut), same prep as the TP-4 push-out (abraded, isopropyl alcohol). **n = 2**: the two ring-on-tube pieces after their push-out (push the ring right off and use the clean end) (111 mm of tube is all there is) |
| Rig and instrument | As TP-4: force frame >= 5 kN (missing) (AM-030: not bought) or the lever rig of T-082; cell for effort |
| **Pass** | **Bearing stress on the CF wall at failure, both pieces >= 60.6 MPa** (48.5 MPa, the s3 demand, x 1.25 for two pieces, EST), no wall crushing at that load. The CF wall bearing allowable has no source value ("—"); the test sets it. |
| On fail | Longer socket than drawn or a bonded wall doubler; the reviewer rules and the saddle-loadpath row is re-run. |

### TP-19 (new, T-101): first-transition flight-card step: CRUISE switch timing and TECS setting
Added 2026-11-23 (T-101); reworded 2026-11-24 for the 0.25 chord after D-250 was superseded by D-251 (reverted). Category: test plan; no analysis run here. The C3 SITL runs (pitch use 0.554 Z5, 0.571 Z5+Lua, 0.651 T-074, 0.605 T-074+Lua; AR-017) used a pilot-procedure change and one parameter, both of which must be on the first-transition flight card (AR-017 s diagnosis: the peak came from the 3 s entry-throttle hold, the airspeed overshoot to 20.5 m/s and the CRUISE-mode TECS throttle chop and pull-up, pitch -4 to +9 deg, q about 18 deg/s).

| Item | Value |
|---|---|
| Hold at 35 m (D-290, AM-458; was 50 m) | Start the forward transition within **15 s** of reaching 35 m (the hover budget 136.7 s assumes a 15 s hold; EST flight-procedure limit until flown). Log the time from 35 m reached to the transition start. |
| Procedure | **As on the flight card (D-307):** stick centred, wait for "FORWARD READY", SC down (position 3), nothing else. `entry.lua` climbs 1 s, brings the nose down and goes to CRUISE by itself in the moment of "Transition FW done". The pilot does not touch the throttle or the switch. (Until D-307 the pilot changed from FBWA to CRUISE by hand 1.0 s later; that procedure is withdrawn.) |
| Parameter | `TECS_SPDWEIGHT 0.5` (stock default 1.0; 0 = height only, 1 = balanced, 2 = speed only, ArduPilot TECS tuning guide, read 2026-11-23). It is a line in `redesign/qp/A/A.param`. Bench check before flight: read the parameter back from the loaded board (GCS parameter list or parameter dump) and compare with `A.param`; the card is not signed until the dump shows 0.5. |
| Log | Elevon outputs SERVO5 and SERVO6 (microseconds, convert to degrees about the bench-set trim and endpoints); airspeed (MS4525, BOM V05) and groundspeed; pitch and pitch rate; throttle output and TECS log messages; time stamps of the "Transition FW done" message and the mode change. Keep the BIN log. |
| **Pass** | **Peak mean elevon deflection <= 9 deg (= 0.60 of 15 deg), taken as max of the mean of the two elevons, measured from zero command, from the switch to position 3 until 20 s after "Transition FW done".** The last simulated round gives 0.498 of 15 deg at most in the change to forward flight and 0.573 in the change back (`docs/audits/2026-12-24-decision-fixes.md`). The values of the older procedure (0.55 to 0.65, AR-017) no longer apply. |
| Break-off rule (T-385, T-386; replaces the EST lines 20 m/s, 15 deg and 18 deg/s, which every normal simulated flight passes) | **Break off the change to forward flight** with SC to the middle and the sticks centred, then land (SB down), if one of these happens: "Transition FW done" does not come within 10 s of the switch to position 3; the aircraft is more than 5 m under the height at which you switched; after "Transition FW done" the airspeed reaches 22 m/s, or, from 1 s after that message on, the nose stands more than 20 deg above or below the horizon. A normal simulated flight needs 6.9 s at most, never goes under that height, flies up to 20.6 m/s and keeps the nose between -8 and +14 deg (507 changes to forward flight in round FN7b, the nose in the 385 without a break-off). Pitch rate is no reason to break off: most normal flights pass 18 deg/s right after the change to cruise. The card is not repeated until the log is read. |
| Log reading (T-385, minor 2) | After each of the first three transitions, before the next one: pitch, roll and yaw rate and the four motor outputs, 5 s before to 5 s after the switch to position 3 and the return command. A growing oscillation, or one that does not die out in 2 s: stop, no further transition. The gain margins are calculated for the hover only; nobody has a margin for the hand-over with airflow. |
| If the pass line fails | The claim CL-A-PITCH-USE flight value stays open; the team and reviewer rule. Untried controls (D-249): TECS_SPDWEIGHT 0, TECS_PTCH_DAMP 0.2-0.3, a CRUISE switch only once the pitch rate is near zero; each is the same lever, so the margin is weak evidence (D-249). |
| When | First transition flight, after the tethered hover; a flight item that does not gate the 29 Jan 2027 go/no-go (EST scoping, the team confirms). |
| Source | D-251 (D-250 superseded, reverted); AR-017; `redesign/qp/A/mechanism/out/T101_results.json`; `docs/audits/2026-11-24-T101-revert.md`. |

### TP-23 (new, T-387 / T-388): how firmly the aircraft holds its place in a hover
Added 2026-12-24. The position hold gain `Q_P_NE_VEL_P` is raised from 0.7 to **1.7** (D-299), chosen in the simulator. Fly this in the free hover flights, before the first automatic landing in wind and before any transition. No new equipment: the flight log and the G05 anemometer.

| Step | What | Pass | If not |
|---|---|---|---|
| 1 | Wind at 2 m: 2 m/s mean or less. QLOITER at 20 m, wing edge into the wind, sticks centred for 60 s | speed over the ground (`XKF1.VN`, `VE`) under 0.5 m/s for at least 95 % of the time; no swing that grows | step 5 |
| 2 | Push the pitch stick half way for 2 s, let go, hands off for 20 s. Three times | the second swing back is smaller than the first, and the third smaller than the second; under 0.1 m/s after about 4 s in the simulator with a perfect GPS; a real GPS adds up to 0.15 m/s of noise that hides the last part | step 5 |
| 3 | The same with the roll stick | as step 2 | step 5 |
| 4 | Look at the four motor outputs and the lean in the log | no steady buzz over 0.05 of throttle; lean in the hold 5.7 to 9.1 deg at 2.0 m/s of wind at the hand (28 simulated flights), not more than 3 deg over it | step 5 |
| 5 | **Fallback:** set the gain one step lower (1.4), then the stock 0.7, and fly steps 1 to 4 again | as above | at 0.7 the aircraft drifts more: land by itself only when the gust is at most 1.2 m/s over the mean (2 minutes), else the pilot lands by hand |

A real GPS is worse than the simulator's perfect one. Flown in the simulator with a u-blox M10 model (120 ms late, 0.15 m/s noise, 1 m wander) and one step worse (100 ms more, 0.4 m/s, 2 m): 48 landings, none over 0.5 m/s from belly to back, worst 0.37 with the M10 and 0.44 one step worse (`T388_r1.7_*`, `T388_w1.7_*`)
EST lines: 95 %, 0.05, 3 deg. The gain was chosen on simulated flights only.

### TP-24 (new, T-390): airspeed sensor calibration
Added 2026-12-24. The ArduPilot default `ARSPD_RATIO` 2 makes an ideal probe read 10.7 % high; the sensor itself adds up to 9 % (`knowledge/2026-12-24-airspeed-error.md`). Each percent too high is a percent slower than the screen says, towards the stall.

| Step | What | Pass | If not |
|---|---|---|---|
| a. Zero, before every flight | Pitot covered from the wind for 1 minute after power-up, then read airspeed | under 3 m/s and steady | let it warm up 5 minutes, zero again; still off: no flight |
| b. Bench, once, before the first transition | Spare V05 tube as a U-tube with water, C08 syringe on the T, G06 caliper for the height difference. Press to 10, 15, 20 and 25 mm of water, up and down, and note the pressure the log shows. True pressure = 9.79 Pa per mm. `ARSPD_RATIO` = 1.633 x (true / shown), mean of the 8 readings | the 8 ratios within 3 % of each other | look for a leak: at 25 mm the level may fall 1 mm in 1 minute at most |
| c. First level flight | One lap: the two straight legs, into and with the wind, about 4 s each, wings level, same height. Nobody reads in the air. True airspeed = half of (GPS speed into the wind + GPS speed with the wind), times the root of (air density of the day / 1.225), from the pressure in the log and the air temperature in the shade, not the warm board (T-440: without it 1.7 % too high at 25 deg C). New ratio = old ratio x (true / shown)^2, read from the log after landing | after the correction the next flight's two legs agree within 0.5 m/s | repeat on a calmer day (0.5 m/s of wind change between the legs is 0.25 m/s of error) |
| d. Probe | Measure the length and diameter of the delivered probe; the tip has to stand 107 mm outside the edge of the propeller disc as drawn | within 10 mm | move the mount; the propeller error was calculated for that place (`T/probe390.py`) |

After a and b alone the reading can still be 6 % high (EST): **the first level flight therefore uses THR_MAX 70, waits for a hand reading of 1.0 m/s or less (60 s mean) and is not flown by an aircraft over 1.99 kg** (D-308, 90 simulated flights: at 1.5 m/s 2 of 18 went under a turn line, at 1.0 none of 18, the lowest just on the line; `docs/audits/2026-12-25-T425-first-flight-wind.md`). After c about 0.5 m/s (2.7 %) is left (EST).

**The other way, if Dillon agrees: the probe on a pole on a car, on a closed private lot, never on a public road,** with a driver, a second person beside the driver and a third outside. The probe stands 2.6 m or more above the roof, never in front of the car, the box 0.3 m below it, nothing thicker than 20 mm right behind it. Left towards the stall: about 2.2 % (EST); the car itself adds about 2 % to the safe side. **Not in the parts list: $26.27 are missing (EST), and $0.46 are left** (T-440, `docs/audits/2026-12-26-T440-airspeed-pole.md`). Step c stays necessary: only a flight sees the wing, which slows the air at the probe by about 2 % at cruise (CALC). Done before the first level flight it lifts the wind limit of that flight to the normal 2.0 m/s: one calm hour on 72 to 79 % of the mornings instead of 40 to 52 %.

EST lines: 3 m/s zero, 3 % spread, 1 mm leak, 6 % and 2.7 % left.

### TP-20: cruise time to BATT_LOW on the first mission flights
The first full-mission flight logs the FC current, and the mAh at transition, at the start of cruise and at BATT_LOW. **Pass:** fly 132.3 s of cruise at 18.5 m/s on the 75 m legs with 25 deg turns, at 45 m (D-290, D-300), and have at least **1,360 mAh left when the aircraft is back in hover**. Those 1,360 mAh are 790 mAh for BATT_LOW plus one go-around, descent and landing (95.8 s x 315 W = 8.4 Wh, / 14.8 V = 566 mAh, EST). Cruise to BATT_LOW alone is not the test: at that moment the landing energy is still in the pack, so the clock would show about 100 s too much. BATT_LOW stays the hard stop. **Fail:** a design change (mass cut, pack, cruise speed) logged in CHANGE-LOG before the next mission flight.

## Transport (before the first field trip)
Cradle cut from the core offcuts that carries the spar and hub only, plus elevon locks. $0 (audit E2-20).

## Measure on arrival (fill in before the part that depends on it is cut or printed)

Drawn values are from the CAD (`cad/amodel/`) and are estimates unless a source is given there.

| Item | Used in | Drawn value | Measured | If it differs |
|---|---|---|---|---|
| Motor and X-mount mass (W-1 below) | mass model | 67.5 g + 9.2 g | | W-1 decision |
| ESC with its capacitor and the leads that come with it | mass model, CG | 20 g (board 7.2 g + leads and capacitor, EST; T-349 F9) | | put the measured mass in the model; if it is 7.2 g the flying CG is 0.37 mm further forward |
| Servo arm, pushrod with clevises, damper stator (each) | mass model | 1.0 g, 1.94 g, 2.0 g (heavier than their drawn volume allows, T-349 F14) | | put the measured mass in the model |
| Tube OD / ID of each stock: 10x8, 12x10, 16x14, 8x6 | bonded bores in 6061: hub, sleeves, strut sockets, fin root fitting | 10/8, 12/10, 16/14, 8/6 mm | | ream to measured OD + 0.2 mm (TP-4); adjust the bond parts |
| Tube OD / ID: 25x23 rib, 12x10 spar | plates cut by waterjet (FIN-005, FIN-009, WNG-013) and the 12.3 mm spar slip fit in CGE-006 | 25/23, 12/10 mm | | cut at the CAD size on the drawing; if the tube is over size, open the cut file by the difference before cutting |
| Lead sheet thickness | elevon balance strips | 1.19 mm: three layers of 1/64 in sheet, 7.0 x 106 mm, 10.0 g | | keep the mass: re-cut the strip |
| Elevon balance point, strip, horn, cheeks and hinge pin fitted, on a knife edge along the span | flutter model | 5.0 mm behind the hinge line for the elevon and strip alone (CALC, T-346b); about 5.3 mm with the horn parts (CALC, T-349 F8) | | more than 5 mm behind: add lead to the strip until it is 5 mm, at most 2 g per elevon, and weigh both |
| Cove strip section | wing cove | 3 x 1 mm (T5) | | fit the slot to the strip |
| FC arrow direction and `AHRS_ORIENTATION` | FC install, `A.param` | arrow to the left wing tip, value 6 (audit E4-1) | | the tilt test decides: raise the leading edge, horizon shows nose up; drop the right wing, horizon shows right roll |
| FC board size, stack height, pad positions | carrier, cover, wire lengths | two 45 x 30 x 1.6 mm boards, 14.6 mm in all; pads from the Holybro drawing, revision RC04 (`knowledge/2026-12-22-kakute-h743-wing-layout.md`) | | check cover clearance; redraw |
| XT90 half already on the packs; XT90 body and pin pitch | power leads, tail housing | 20.8 x 9.9 x 15 mm, pitch 10 mm | | buy the other half to match; move the housing |
| Pack size, corner radius, lead diameter | tray, straps | 107 x 33 x 46 mm, r 3, lead 3.0 mm | | check the tray fit before printing |
| 12 AWG wire OD | cover slot | 3.6 mm | | widen the slot |
| Pack strap and tray pad thickness | tray | 1.6 mm, 1.0 mm | | adjust the loop length |
| Receiver board thickness, antenna length | RX hood | 1.2 mm, 65 mm | | antenna over 77 mm: move the RX forward 15 mm (D-231) |
| GPS module size, patch and holes | GPS mount | 25 x 25 x 7.7 mm | | revise the mount |
| Airspeed board, barbs; pitot probe and block; tube bore | wing pocket, LE groove | board 15 x 15, barb 2.0, probe 160 x 3 mm | | adjust the pocket |
| Servo body, ears, output boss, lead length | core pocket, lead route | 28.4 x 13.0 x 26.7 mm; ears —  | | adjust the pocket before cutting |
| Servo arm thickness and hole row | linkage, keeper | 2.0 mm, hole at 8.5 mm | | drill at 8.5 mm; re-check the keeper |
| Clevis pin diameter | horn hole | 1.0 x 4.4 mm | | drill the horn to suit |
| ESC board thickness | ESC mount, cover | EST | | check clearance |
| Prop adapter (wheel / flange diameter and height) | prop clearance, motor stack | vendor part with the motor | | check prop seat and clearance |
| FC soft-mount sheet hardness and thickness | FC pads | Shore 30A, 6.35 mm | | TP-10b step 7b trim |

## Arrival weigh-in W-1: motor and X-mount (D-276, AM-116)

The mass model carries 67.5 g per motor (vendor page weight) plus 9.2 g per X-mount PRP-006 (CALC, aluminium EST). Whether the page weight includes the mount is not known (`mechanism/out/T115_mass_options.md` s2). Equipment: the G07 scale (1 kg, 0.1 g steps; 0.1 g is 0.15 % of a motor).

| Step | Do | Record |
|---|---|---|
| 1 | Zero the scale; weigh a known reference mass before and after | zero and reference readings |
| 2 | For each of the four motors: list what is in the box (mount fitted or loose, screws, prop adapter, leads length) | photo and list |
| 3 | Weigh each motor as delivered | g, to 0.1 |
| 4 | Remove the X-mount and its screws; weigh the bare motor, the mount and the screws separately | g each |
| 5 | Weigh the prop adapter and nut and any other loose item separately, so each item can be compared with its own line in the propulsion part table | g each |

Decision (D-276): compare item by item with the propulsion part table (adapters, nuts and screws counted elsewhere are compared with their own lines). Motor + mount mean at most **73.8 g**: put the measured masses in the model (`gen_params_a.py` part table), run `run_all.py`, and ask for a landing / SITL re-run. Above 73.8 g: fall back to the lighter cup print after a coupon test (D-275 option 2). Note the delivered lead length with the mass.

## Flight settings (D-267, D-272, D-280, D-290, D-292)

**Pack position: where the balance reads 24.0 to 30.35 mm aft of the leading edge, pack strapped tight.** Check on the balance before arming. In the CAD the flying position is 35 mm aft of the forward stop and gives 27.06 mm; the tray ends at 37 mm, which gives 27.37 mm, so the pack alone reaches 21.59 to 27.37 mm (D-292). The as-built CG decides.
- Forward limit 24.0 mm: every flight limit is met there in the simulator, in still air, at the wind limit of the card and at the high drag estimate (D-293, D-300). Further forward the pitch use passes its limit. Upper line 30.35 mm (A-P4 band); hard aft limit 30.75 mm (D-280).
- Measured CG forward of 24.0 mm: slide the pack aft; at the stop, add lead at the aft end of the fin tubes, 6.5 g per mm of CG, until it reads 24.0 mm. About 8 g fits before the stall line is reached (EST); more than that means moving a part. CG aft of 30.35 mm: slide the pack forward. Weigh again. No transition outside the band. If the CG cannot reach 24.0 mm, stop and re-open A-P4.
- **Weigh-and-balance rule:** weigh and balance after every build stage that adds mass. With the pack fixed, the added mass must be centred 5 to 51 mm aft of the leading edge; with the pack moved, up to 87 mm (from the 24.0 and 30.35 mm operating limits; CL-A-CG-ADDED-LO and -HI, 2026-12-25). Growth further aft than that cannot be corrected with the pack.
- Entry thrust for the transition: 1.30 to 1.44 x weight, set at 1.37 by `entry.lua` (D-307), heading into the wind within 20 deg, 2.0 m/s of wind at most, read by hand at 2 m, mean of 60 s (D-300). Under 1.30 the wing comes down stalled, over 1.44 motor 2 works too hard. Checks: 2.0b steps 4b to 4e.
- **Fresh pack:** start the transition only while the screen shows 15.0 V or more in the hover. Lower: land, change the pack. One forward transition per pack (D-297, D-304).
- **Go / no-go by built mass (D-297, `docs/audits/2026-12-24-T370-mass-limit.md`):**

| Built mass, ready to fly | Go? |
|---|---|
| **up to 2.02 kg** | **Go** |
| over 2.02 kg | No transition. Take mass out, or fly the simulations again at the real mass |
| without the spin-cap script | No flight |

- **Until the stall test TP-11 has passed: no mission laps.** Over 1.99 kg: no level flight before the airspeed sensor is calibrated (D-308), and after that the transition is flown in still air only (hand reading under 1 m/s): 2.02 kg with a sensor 6 % high kept a median of 1.23 and a lowest moment of 1.18 in still air (`T395_hi_m15_t70_calm`); in wind the median falls to the line (D-300). Cruise is 18.5 m/s before and after.

- Settings: `PTCH2SRV_RMAX_UP` 26, `PTCH2SRV_TCONST` 0.8, `PTCH2SRV_RLL` 0.6, `Q_TAILSIT_RAT_FW` 14, `PTCH_TRIM_DEG` 3, `TRIM_THROTTLE` 67 (after the first level flight the throttle read there), `Q_TAILSIT_ANG_VT` 32, `Q_TAILSIT_THR_VT` 68, `Q_TAILSIT_RAT_VT` 30, `Q_TAILSIT_VT_P_P` 0.5, `Q_ASSIST_SPEED` 10, `AIRSPEED_CRUISE` 18.5, `AIRSPEED_MIN` 15, `FLIGHT_OPTIONS` 8, `ROLL_LIMIT_DEG` 25, `RTL_RADIUS` and `WP_LOITER_RAD` 75, `FENCE_RADIUS` 215, `FENCE_OPTIONS` 0, `Q_P_NE_VEL_P` 1.7, `AIRSPEED_MAX` 20, `RLL2SRV_RMAX` 45, `RLL2SRV_TCONST` 0.9.
- First cruise sorties: measure the neutral point from the cruise trim-elevon gradient at two pack positions inside the band (AM-030: no new equipment). If it is aft of 47 mm, fly calm-air transitions only until logged pitch use is under 0.60. First logs: elevon pitch use <= 9 deg mean, cruise throttle below the THR_MAX 70 ceiling (D-290), roll-reversal bank overshoot.

## 3. Equipment

| Need | Plan |
|---|---|
| Force to 98 N | G02 10 kg cell + HX711 |
| Force 4 to 7 kN (TP-4, TP-5, TP-13, TP-14) | Lever rig: plywood lever about 70:1 (20 mm / 1.4 m) on M8 pivots in Al cheek plates, 10 kg cell (about 6.9 kN); calibrate the ratio with known masses and report u |
| Impact logger | H743-Wing IMU (TP-3) |
| rpm | phone audio FFT; ESC telemetry if available |
| Dial gauge, 1.17 mm pin | the 36 in dowel (C07) taped to the surface as a pointer, read on a steel rule, and a scaled photo (1 deg moves its tip 16 mm); a dial gauge only if the Jacobs shop has one. Not in the BOM, nothing is borrowed (AM-458 D3) |

## 4. Sources
`mechanism/out/T083_report.md`, `T083b_report.md`, `T085_report.md`; `docs/audits/2026-12-22-audit-E2-structures.md`, `-E4-avionics-tests.md`, `-verification-V1.md`, `-V2.md`, `-V4.md`; `CHANGE-LOG.md` D-223, D-225 to D-231, D-276, D-277, D-281; `proofs/claims_a2_struct.py`. All allowables except cited vendor figures are EST. Model values are the repo motor model, not a measurement.
