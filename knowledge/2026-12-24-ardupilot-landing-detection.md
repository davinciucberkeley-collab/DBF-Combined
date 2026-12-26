# ArduPlane 4.7.3 quadplane landing: how the touchdown is detected, held, and cut

Task: T-352c (scout). Date checked: 2026-12-24. Firmware: ArduPlane 4.7.3-beta1 (SITL). The local source folder is `~/tools/ardupilot-sitl/src`. Its line numbers are cited as `quadplane.cpp:N` etc. I did not confirm that the local folder is byte-identical to the Plane-4.7.3 tag. The GitHub tag list has no `Plane-4.7.3-beta1` tag. The nearest tag, `Plane-4.7.3` (commit d9c5097c3d8333435712ffed86bca8ce00c4bb46), was used for the three library files read from GitHub.

## Answer first

The autopilot does not decide "landed" from altitude or from a touchdown sensor. It decides "landed" only when the motors have been at their lower limit for about 5 seconds and the height has not moved by more than 0.2 m. The lower limit is the state where every motor sits at the mixer floor. In the simulated case the motors ran at 0.7 and 0.23, so that state was never reached. The landing timers never started, the position hold was never relaxed, the motors were never cut, and the controller kept commanding a lean until the aircraft tipped.

This is a reading of the code, not a logged result. The SITL log would show it directly: look for the `Land complete` GCS text (`quadplane.cpp:3578`) and for the state of `poscontrol` during the 0.4 s stand and after it. The sim log was not opened for this report.

### 1. Timeline from first contact (QLAND, battery failsafe, our settings)

| Step | Condition and where it is set | Time | Number is a parameter or fixed in code | Source |
|---|---|---|---|---|
| 0. QLAND entered | Low battery failsafe sets `mode_qland`. Our `BATT_FS_LOW_ACT 6`; our comment says it circles down to `Q_RTL_ALT` then QLAND. | t = 0 | Parameter (`BATT_FS_LOW_ACT`) | `events.cpp:282`; `redesign/qp/A/A.param:308` and comment `A.param:329` |
| 1. Descent to final height | Straight-down descent at `Q_WP_SPD_DN` until `Q_LAND_FINAL_ALT`. Ours: 1.2 m/s, 6 m. | until height < 6 m | Parameters | `quadplane.cpp:1278-1285`; `A.param:149`, `A.param:152`; docs `https://ardupilot.org/plane/docs/qland-mode.html` |
| 1a. Speed ramp | Descent speed is linearly blended from `Q_LAND_FINAL_SPD` at 6 m to the WP speed at 12 m (6 m is `land_final_alt_m + 6`). | 6 m to 12 m | Ramp width 6 m is fixed in code | `quadplane.cpp:1283-1285` |
| 2. Final stage starts | Height below `Q_LAND_FINAL_ALT` and two readings about 10 Hz within 5 m of each other. Fallback: `land_detector(6000)`. Sets `QPOS_LAND_FINAL` and sends "Land final started". | when height < 6 m | 5 m and 6000 ms fixed; 6 m is a parameter | `quadplane.cpp:3604-3621`, `3674-3680` |
| 3. Final descent | Descent at `Q_LAND_FINAL_SPD`. Ours 0.3 m/s (code default 0.5 m/s). | until touchdown | Parameter | `quadplane.cpp:1283`, `quadplane.cpp:123`; `A.param:151` |
| 4. Position hold, full | In `QPOS_LAND_FINAL` the position controller uses full position control unless motors are at the lower limit, the throttle is under 0.5 x hover, or there was a GPS position reset. Then it uses velocity control. | every tick | Hover fraction from `Q_M_THST_HOVER` (ours 0.42, `A.param:89`); 0.5 factor fixed | `quadplane.cpp:2789-2800` |
| 5. Motors reach lower limit | Either throttle under 0.01, or `motors->limit.throttle_lower` together with the throttle mix at minimum. The motor floor is `Q_M_SPIN_MIN` (ours 0.23). | first tick the condition is true | Mixer floor is a parameter; the test is fixed | `quadplane.cpp:1213-1220`; `A.param:84`. Source of `throttle_lower`: not found (see Not found) |
| 6. Position hold relaxed | `should_relax()` true after the lower-limit condition has held for more than 1000 ms. Effect: `NE_relax_velocity_controller()`, so the lean/position loop stops driving the horizontal position. | step 5 + 1.0 s | 1000 ms fixed | `quadplane.cpp:1213-1231`; relax effect `quadplane.cpp:2778-2782` |
| 7. Landing candidate | `land_detector()` starts its timer when `might_be_landed` (relaxed and no pilot correction). Height at that moment is stored. | step 6 | Fixed | `quadplane.cpp:3536-3548` |
| 8. Landed | Height change no more than `LAND_ALTCHG` (0.2 m default; not in our file) for at least 4000 ms, and the lower-limit condition for at least 5000 ms. | step 5 + about 5.0 s at the earliest | 4000 ms and 1000 ms fixed; 0.2 m is a parameter (`LAND_ALTCHG`) | `quadplane.cpp:3553-3562`; `quadplane.cpp:467` |
| 9. Land complete | State `QPOS_LAND_COMPLETE`; GCS text "Land complete". | step 8 | Fixed | `quadplane.cpp:3577-3579` |
| 10. Disarm, motors cut | Not in AUTO (or no continue-after-land): `arming.disarm(LANDED)`. On disarm the tailsitter output goes to minimum. | same tick as step 9 | Fixed | `quadplane.cpp:3590-3593`; `tailsitter.cpp:294-296` |
| 10a. Alternative: auto disarm timer | `Plane::disarm_if_autoland_complete()` disarms after `LAND_DISARMDELAY` seconds (default 20) when not flying. The parameter text says it applies after a LAND waypoint. Whether it runs in QLAND is not confirmed. | 20 s after `last_flying_ms` | Parameter; default from AP_Landing source | `Plane.cpp:751-765`; `AP_Landing.cpp` at tag Plane-4.7.3 (via WebFetch) |

Sim case (touchdown, 0.4 s upright, then lean and differential motors 0.7 and 0.23):

- Step 5 is not met while one motor pair is at 0.7. The condition in `should_relax()` needs the throttle to be under 0.01, or the mixer to be at the floor on every motor. The sim does not meet either.
- Steps 6 to 10 are therefore never reached, and the aircraft is never disarmed by the landing logic.
- Inference: the attitude loop still sees a lean on the feet and keeps commanding torque through the differential, so the mixer never reaches the floor. The fix has to change step 5, the lean command, or the floor. Settings do not change the detection rule itself (all of the above are fixed in code except the numbers in the table).

Fixed numbers (code, not parameters): 1000 ms relax delay; 4000 ms land timer; 1000 ms extra lower-limit margin; 5000 ms in `is_flying_vtol` (`quadplane.cpp:1258`); 6000 ms in `check_land_final`; 5 m two-reading check; 6 m ramp width.

### 2. Parameters that change the sequence or the ground behaviour

Columns: default (code or docs) | our value (`redesign/qp/A/A.param`, or "not set") | effect | does it apply in QLAND / Q_RTL landing / low-battery RTL (which ends in QLAND in our setup).

| Parameter | Default | Our value | Effect on the landing | QLAND | Q_RTL landing | Low-battery RTL |
|---|---|---|---|---|---|---|
| `Q_LAND_FINAL_SPD` | 0.5 m/s in code (`quadplane.cpp:123`); the docs say 0.3 to 2 m/s range | 0.3 (`A.param:151`) | Descent rate below `Q_LAND_FINAL_ALT` and the low end of the ramp. Lower means slower contact, but the docs say a too-low value can make the craft bounce or balloon. | Yes (`quadplane.cpp:1283`) | Probably yes, not traced. `quadplane.cpp:4263` lists QRTL as a land sequence. | Yes, through QLAND |
| `Q_LAND_FINAL_ALT` | 6 m (`quadplane.cpp:132`) | 6 (`A.param:152`) | Height where the final stage starts and the speed ramp ends. Also the upper limit of the `Q_LAND_FINAL_ALT` check. | Yes (`quadplane.cpp:3611`, `1280`) | Probably yes, not traced | Yes |
| `Q_WP_SPD_DN` | Not read in the source folder or the docs page (the docs page did not give a default) | 1.2 (`A.param:149`) | Descent speed above `Q_LAND_FINAL_ALT`. | Yes | Probably yes | Yes |
| `LAND_ALTCHG` (the docs and the forum call it `Q_LAND_ALTCHG` in places; the code name is `LAND_ALTCHG`) | 0.2 m (`quadplane.cpp:467`) | not set, default | Largest height change allowed while the land timer runs. Too small and sensor noise on the feet restarts the timer. Too large and a bounce counts as landed. | Yes (`quadplane.cpp:3553`) | Yes, same function, `check_land_complete` runs only in `QPOS_LAND_FINAL` | Yes |
| `LAND_DISARMDELAY` | 20 s (`AP_Landing.cpp` at Plane-4.7.3, via WebFetch) | not set, default | Auto disarm after the aircraft has not been flying for this time. Set to 0 to turn it off. | Not confirmed. The parameter text says it applies after a LAND waypoint. | Not confirmed | Not confirmed |
| `Q_M_SPIN_MIN` | Code default not read; docs range 0 to 0.25 (per `A.param:81` comment, read 2026-12-05); the `AP_MotorsMulticopter.cpp` `@Values` default is 0.15 (WebFetch of tag file) | 0.23 (`A.param:84`) | Motor floor. "At the lower limit" means at this floor. A high floor keeps a minimum thrust on every motor, so the mixer may not reach the lower limit. Untested here. | Yes | Yes | Yes |
| `Q_M_SPIN_ARM` | 0.10 (docs default per `A.param:85` comment) | 0.10 (`A.param:85`) | Spin during arming. Not a landing input. | No | No | No |
| `Q_M_THST_HOVER` | Learned; start value not read | 0.42 (`A.param:89`) | Sets the 0.5 x hover switch between velocity and position control in `QPOS_LAND_FINAL` (`quadplane.cpp:2794`). | Yes | Yes | Yes |
| `Q_A_ANGLE_MAX` | 30 (stock, per `A.param:110` comment) | 45 (`A.param:110`) | Lean limit for Q modes. In the position path the lean is capped at 4500 centidegrees (45 deg) (`quadplane.cpp:2227`). A large lean lets the controller command a big tilt on the feet. | Yes | Yes | Yes |
| `Q_LOIT_ANG_MAX` | 15 (stock, per `A.param:114` comment) | not set, default | Position-hold lean limit in QLOITER. The A.param comment says raising it to 40 changed nothing in SITL. | Not traced | Not traced | Not traced |
| `Q_P_NE_POS_P`, `Q_P_NE_VEL_I` (and the other `Q_P_*`) | Stock; defaults not read | Stock (`A.param:114` comment says "left at stock": 1.0 and 1.5 quoted there) | Position and velocity gains of the horizontal loop. Higher gains hold harder on the feet. | Yes | Yes | Yes |
| `Q_WVANE_ENABLE` | 0 (docs say not active by default) | 0 (`A.param:161`) | Weathervane yaw. Off, so no yaw turn into the wind during the landing. | No | No | No |
| `Q_WVANE_LAND` | Disabled by default (docs) | not set | Overrides the weathervane direction during auto landings. QLOITER excluded. | Not applicable while `Q_WVANE_ENABLE` is 0 | Not applicable | Not applicable |
| `Q_WVANE_TAKEOFF` | Disabled by default (docs) | not set | Same for takeoffs. | No | No | No |
| `Q_WVANE_HGT_MIN` | Disabled by default (docs) | not set | Weathervane only above this height. | Not applicable | Not applicable | Not applicable |
| Weathervane off near touchdown (code) | n/a | n/a | `get_weathervane_yaw_rate_cds()` returns 0 and resets the controller when `should_relax()` is true (`quadplane.cpp:3911-3930`). | Yes | Yes | Yes |
| `Q_OPTIONS` | Docs: no bits set by default | 262400 = bit 8 + bit 18 (`A.param:27`) | Bit 8 (tailsitter assist uses motors only) and bit 18 (arm only in VTOL modes). Neither changes the landing sequence. The landing bits are not set: bit 5 (QRTL instead of QLAND for RC failsafe), bit 15 (pilot descent control, `THR_LANDING_CONTROL`), bit 16 (disable approach), bit 17 (pilot repositioning), bit 19, bit 20. Bit map at `quadplane.cpp:262-287`. | Bits 8 and 18: no effect on landing | Bit 5 and 20 would change RC failsafe only | Not applicable |
| `Q_OPTIONS` bit 16 unset (approach stage active) | n/a | n/a | The approach stage exists. For tailsitters the airbrake stage is skipped (`quadplane.cpp:2462-2469`). | Yes | Yes | Yes |
| `Q_OPTIONS` bit 15 (`THR_LANDING_CONTROL`) | off | off | Pilot throttle sets the landing speed (`quadplane.cpp:1287-1290`). A pilot who cuts throttle would make step 5 happen. Needs a pilot; not usable for an unattended landing. | Only with pilot | No | No |
| `RNGFND_LANDING` | Not read | not set (no `RNGFND` line in `A.param`) | Rangefinder used for landing height (`quadplane.cpp:3604-3615`) and forward-motor cut when the rangefinder is out of range low (`quadplane.cpp:3881-3884`). Not a motor cut for a tailsitter. | Yes if fitted and enabled | Yes if fitted | Yes if fitted |
| `Q_RTL_MODE` | Docs values 0 to 3 | 2 (`A.param:324`) | How RTL joins the landing (fixed-wing approach or QRTL approach). Does not change the QLAND touchdown logic. | No | Yes | Depends on mode choice |
| `Q_RTL_ALT` | Docs default not read | 50 (`A.param:326`) | Height to climb or circle down to before the landing. | No | Yes | Yes (`A.param:329` comment) |
| `BATT_FS_LOW_ACT` | Not read | 6 (`A.param:308`) | Chooses the low-battery action. Our comment says 6 circles to `Q_RTL_ALT` then QLAND. Mapping of 6 not verified in `events.cpp`. | Yes (sets QLAND) | Not applicable | Yes |
| Q_TAILSIT motor mask `Q_TAILSIT_MOTMX` | not read | 15 (`A.param:25`) | Which motors the tailsitter logic uses. Not a landing timer. | Yes | Yes | Yes |
| Disarmed throttle mix (code, no parameter) | n/a | n/a | When disarmed the throttle mix is set to minimum (`quadplane.cpp:4164-4168`). In `QPOS_LAND_FINAL` the mix is kept at minimum (`quadplane.cpp:4196-4201`). Mixer code in `AC_AttitudeControl` not read at the tag. | Yes | Yes | Yes |

Parameters not in our file and at default: `LAND_ALTCHG`, `LAND_DISARMDELAY`, `Q_WVANE_LAND`, `Q_WVANE_TAKEOFF`, `Q_WVANE_HGT_MIN`, `Q_LOIT_ANG_MAX`, `RNGFND_LANDING`, the other `Q_P_*` gains.

### 3. What pilots report about tipping over at touchdown in wind

- Forum thread "Question regarding the tailsitter" (discuss.ardupilot.org, post 29, 25 Feb 2020): a user says that in windy conditions the tailsitter sometimes "flips and crashes", and that it pitches 5 to 10 degrees forward while descending. No fix is given. Source: https://discuss.ardupilot.org/t/question-regarding-the-tailsitter/51276?page=2
- Same thread: no post mentions motors running after touchdown, throttle, motor kill, landing gear, rangefinder or weathervane as a fix. Source: same URL.
- Forum thread "vtol land speed" (discuss.ardupilot.org/t/vtol-land-speed/112925, Feb 2024): about the names `Q_LAND_FINAL_SPD` and `Q_WP_SPEED_DN` in AUTO VTOL_LAND on a tailsitter. Mentions wind, touchdown detection, motor stop or disarm: none. Notes that `Q_LAND_FINAL_SPD` was renamed between versions (post 6 gives the older name as `Q_LAND_SPEED` in 4.4). Source: https://discuss.ardupilot.org/t/vtol-land-speed/112925
- ArduPilot tailsitter guide (ardupilot.org/plane/docs/guide-tailsitter.html): says some tailsitters "lie down flat for landing to improve takeoff and landing stability in wind" (belly landing). It also says the craft can lean forward or back if weight is in the belly or the back, which is especially important for non-vectored tailsitters. No text on touchdown, motor shutdown or disarm. Source: https://ardupilot.org/plane/docs/guide-tailsitter.html
- ArduPilot QLAND page (ardupilot.org/plane/docs/qland-mode.html): no tailsitter note; the landing rule (motors at minimum 5 s, height change under 0.2 m for 4 s) is stated there. Source: https://ardupilot.org/plane/docs/qland-mode.html
- A 2024 TU Delft master's thesis on a tailsitter (Marlyn) reports a tip-over in wind during landing, and a strategy that kills the motors on contact with the first landing rod, simulated only. I saw it in search results. The PDF I fetched had no readable text, so I could not confirm the numbers. Its URL: https://repository.tudelft.nl/file/File_5ffe54c7-e211-46e4-94e9-200a3a8e21b1?preview=1 (opened, binary, not read).
- Forum threads on "Dual-motor tailsitters" and "How to make VTOL fixed wing AUTO belly land?" appeared in search results but were not opened, so they are not cited as evidence.

Summary: the forum and docs evidence says wind tip-over at landing happens on non-vectored tailsitters. I found no ArduPilot thread that reports the specific failure in our sim (motors kept running after the feet touched) and no fix that worked. The only proposed fix I found is the motor-kill-on-contact strategy in the thesis, and it is simulated.

### 4. Ways to stop the motors faster at touchdown (automatic landing)

Only options with source or evidence are listed. None is recommended here.

1. Tune the existing detector (firmware, no new hardware).
   - What it needs: the detector to see the lower-limit state. Levers: `Q_M_SPIN_MIN` (floor), `Q_A_ANGLE_MAX` and the `Q_P_*` gains (less lean on the feet), `Q_LAND_FINAL_SPD` (slower contact), `LAND_ALTCHG` (height window).
   - Risk in flight: low for the parameters themselves, but lowering `Q_M_SPIN_MIN` lets motors go lower in flight, and a slower final speed can cause a balloon or bounce (docs quote from the QLAND page).
   - Test: SITL touchdown with the same wind, and a log check for `Land complete`. The sim touchdown case is the test. No evidence found that this lowers the threshold enough for a tailsitter on four feet.
2. Landing gear switch or weight-on-wheels sensor.
   - Source in our folder: landing gear is only deployed (`quadplane.cpp:3658`, `Plane.cpp:585-593`). No code path in the folder uses gear or weight-on-wheels to cut motors. The `AP_LandingGear` library was not read.
   - Needs: a contact switch on a foot, wired to a gear input. Ours have no wheels (CLAUDE.md scope).
   - Risk in flight: a switch that bounces or closes at a foot in the air cuts motors at altitude, which crashes the aircraft.
   - Test: contact switch on a bench, then a drop test on a soft surface, then SITL with a simulated switch. Not verified in ArduPlane source here.
3. Rangefinder.
   - Source: `RNGFND_LANDING` sets the landing height source (`quadplane.cpp:3604-3615`) and an out-of-range-low state disables the forward motor in some modes (`quadplane.cpp:3881-3884`). It does not cut motors on touchdown.
   - Needs: a downward rangefinder (quadplane-copter_tailsitter.parm line 44 sets `RNGFND_LANDING 1` for a tailsitter example; not our file).
   - Risk in flight: a rangefinder that reads near zero in flight (on a leg, grass, or a reflection) would trigger a near-zero-height state. The firmware only uses it for landing height, so the risk is a wrong height rather than a cut.
   - Test: check the out-of-range and height readings on the bench and over the actual landing surface.
4. Lua script (AP_Scripting).
   - Calls that exist in the local ArduPlane source: `Plane::set_land_descent_rate()` (sets an override descent rate in QLAND or in a land descent), `Plane::set_velocity_match()` (sets NE velocity match in a VTOL land), and `QuadPlane::abort_landing()` (`quadplane.cpp:4836-4856`, "used by scripting"; it moves the state to `QPOS_LAND_ABORT`, which climbs at `WP_SPEED_UP`, `quadplane.cpp:2891-2896`). These are the functions in the folder. The full list of Lua bindings is in `libraries/AP_Scripting`, which is not in the folder and was not read at the tag.
   - Needs: the script to read a touchdown signal (rangefinder, contact switch, or altitude and motor output), and to act through the calls above or through the disarm call. The script must be allowed to run in this build.
   - Risk in flight: a false trigger in the air would, for example, call `abort_landing()` and climb, or set the descent rate to zero and hover, or disarm. A disarm in the air drops the aircraft. The lua disarm call is not confirmed in this version.
   - Test: script on the bench with a simulated signal, then SITL with the same wind and with a false-trigger injection in the air at altitude. Check each path: abort, descent override, and disarm.
   - Note: `RN.txt:888` mentions a ship-landing Lua example (`plane_ship_landing.lua`) that uses these hooks. Not opened.
5. Ground crew or pilot disarm (RC arming switch or rudder arm/disarm).
   - Source: pilot rudder disarm is allowed when throttle is low and the vertical speed is small (`quadplane.cpp:1327-1333`). Disarmed tailsitter outputs go to minimum (`tailsitter.cpp:294-296`).
   - Needs: a person on the field and an RC channel or stick input that is still read in QLAND. In QLAND the pilot throttle is ignored unless bit 15 is set, so the pilot must use the arming switch or a kill switch channel.
   - Risk in flight: a disarm by the ground crew at height drops the aircraft. Needs a rule that the switch is used only on the ground.
   - Test: arming switch and rudder disarm in SITL and on the bench, with the aircraft on a stand and with a bench motor test.

### Sources

Local files opened (absolute paths):
- `~/tools/ardupilot-sitl/src/quadplane.cpp`: read lines 116-132, 262-287, 341, 452-467, 503, 536, 1195-1231, 1258, 1278-1290, 1327-1333, 1364-1377, 2227, 2462-2469, 2778-2800, 2817-2822, 2888-2915, 3150-3190, 3322-3340, 3450-3460, 3536-3621, 3655-3720, 3861-3935, 4164-4205, 4253-4263, 4446-4460, 4834-4856. Read by grep for other names.
- `~/tools/ardupilot-sitl/src/Plane.cpp`: read 745-765 (`disarm_if_autoland_complete`), 960-1000 (`set_velocity_match`, `set_land_descent_rate`).
- `~/tools/ardupilot-sitl/src/events.cpp`: read 268-300 (`handle_battery_failsafe`).
- `~/tools/ardupilot-sitl/src/tailsitter.cpp`: read 286-300 (output_min on disarm), 818-830 (`relax_pitch`).
- `~/tools/ardupilot-sitl/src/quadplane-copter_tailsitter.parm`: grep only (lines 4, 8, 35, 44).
- `redesign/qp/A/A.param`: grep and read of the landing, weathervane, Q_OPTIONS, motor and battery lines (as cited).
- `knowledge/` directory listing (no TEMPLATE file present).

Web sources opened:
- https://api.github.com/repos/ArduPilot/ardupilot/tags?per_page=100 (page 1: Tracker tags only, no Plane tag).
- https://api.github.com/repos/ArduPilot/ardupilot/tags?per_page=100&page=2 (Plane-4.7.3 = d9c5097c3d8333435712ffed86bca8ce00c4bb46; no Plane-4.7.3-beta tag listed).
- https://raw.githubusercontent.com/ArduPilot/ardupilot/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_Motors/AP_MotorsMulticopter.cpp (WebFetch summary: `update_external_limits`, `output_logic`, `SHUT_DOWN`/`GROUND_IDLE` set limits to all; `MOT_SPIN_MIN` @Values default 0.15).
- https://raw.githubusercontent.com/ArduPilot/ardupilot/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AC_AttitudeControl/AC_AttitudeControl.cpp (WebFetch summary: throttle mix functions not in this file).
- https://raw.githubusercontent.com/ArduPilot/ardupilot/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_Landing/AP_Landing.cpp (WebFetch: `DISARMDELAY` default 20 s, range 0 to 127, text "after a landing has completed using a LAND waypoint").
- https://ardupilot.org/plane/docs/qland-mode.html (landing rule, descent description; no disarm, no tailsitter note).
- https://ardupilot.org/plane/docs/quadplane-weathervaning.html (Q_WVANE_ENABLE values; LAND, TAKEOFF, HGT_MIN disabled by default; page says the default is not active weathervaning while its table marks 1 as default).
- https://ardupilot.org/plane/docs/quadplane-parameters.html (Q_RTL_MODE values, Q_OPTIONS bit list, Q_A_ANGLE_MAX, Q_BCK_PIT_LIM; did not give Q_LAND_FINAL_* or LAND_DISARMDELAY).
- https://ardupilot.org/plane/docs/guide-tailsitter.html (wind stability belly landing; no touchdown or motor-shutdown text).
- https://discuss.ardupilot.org/t/question-regarding-the-tailsitter/51276?page=2 (post 29, 25 Feb 2020, wind flip report).
- https://discuss.ardupilot.org/t/vtol-land-speed/112925 (Feb 2024, parameter naming).
- https://repository.tudelft.nl/file/File_5ffe54c7-e211-46e4-94e9-200a3a8e21b1?preview=1 (opened; PDF with no readable text through WebFetch; not read).

Web searches (results only, pages not opened): two ArduPilot searches on QLAND landing and tailsitter tip-over (2026-12-24).

### Not found

- The repo folder has no `knowledge/TEMPLATE-approaches.md` or other TEMPLATE file. I used the structure from the task brief instead.
- The ArduPlane 4.7.3-beta1 tag: the GitHub tag list has `Plane-4.7.3` but no beta tag. The local folder version was not checked against any tag.
- `AC_WeatherVane.cpp` at the Plane-4.7.3 tag: the raw URL returned 404. Weathervane code details are from the local `quadplane.cpp` and the docs only.
- The throttle mix implementation (`set_throttle_mix_min`, `is_throttle_mix_min`): not in `AC_AttitudeControl.cpp` at the tag; the file that defines it was not found.
- Where `motors->limit.throttle_lower` is set in the mixer (`AP_MotorsMulticopter.cpp` and the mixer file it may use) at the tag: not found by the WebFetch summary.
- Default values of `Q_WP_SPD_DN`, `Q_P_*`, `Q_LOIT_ANG_MAX`, `RNGFND_LANDING`, `Q_M_SPIN_MIN` in code at the tag (the docs page did not list them, and the WebFetch summary did not give the macro value).
- Whether `LAND_DISARMDELAY` runs in QLAND or in a low-battery QLAND (the parameter text says LAND waypoint only).
- The full list of Lua bindings in this version (`libraries/AP_Scripting` not in the folder; not read).
- The `AP_LandingGear` library (weight-on-wheels source and whether it can cut motors): not read.
- Pilot reports of motors continuing after touchdown on a tailsitter: none found in the threads opened.
- The TU Delft thesis numbers and simulation setup: PDF returned no text.
- Whether a SITL log of the 0.4 s touchdown was checked for step 5 (`throttle_lower` state): not opened in this run.
- The ArduPilot Plane parameter reference page with defaults for the `Q_*` landing parameters: the docs page we opened pointed to a separate list that was not opened.
