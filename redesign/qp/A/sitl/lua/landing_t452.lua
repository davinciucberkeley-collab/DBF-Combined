-- landing_t452.lua: FOURTH TRIAL COPY of landing.lua (141c78c1) for the 21 simulated flights of T-441, T-452 / AM-472, 2026-12-26. NOT FOR THE AIRCRAFT, not on the flight card. Everything outside part 7 is landing.lua, but for the lines that call part 7.
-- 7 END     GPS and radio both lost: nobody can fly it and it does not know where it is. It comes down on the spot: QLAND, held level (END_LEAN), DOWN to LOW_H over home, then LOW.
--           LOST: the time in which both are gone adds up; a radio that is back for RC_BACK takes half of its time off again; at END_MS it acts. So a radio that comes and goes counts as lost too, one frame every 1.1 s also. After the first time in one loss of the GPS it acts at once.
--             Radio lost and the GPS gone for a moment only: silent, the autopilot goes on home as today (T-453 P4).
--           STOP: no sinking until STOP_MS after the last forward flight, because the wing still carries (T-396). Out of a hover it sinks at once. A forward mode counts from FWD_MS on (a bumped switch does not).
--           PART 7 STOPS THE MOTORS, against the rule of the settled script: LOW is asked for, but lowest and highest height are less than T_DROP apart for T_MS, with the throttle under CARRY of the hover throttle.
--             A height that has not changed at all for STUCK ms is a dead sensor and no ground.
--           Radio back for RC_BACK without a gap AND a stick, yaw too, more than HAND from the middle: somebody flies it, part 6 gives it to the pilot (QHOVER). With the sticks in the middle it goes on down.
--           GPS back for GPS_BACK: the automatic landing as today. Paper: docs/audits/2026-12-26-T452-both-lost-21-flights.md
-- landing.lua  (concept A, T-352 / T-357, D-294, 2026-12-24)  Parts 1, 2 and 4: automatic landings that nobody steers, QLAND (mode 20) and QRTL (21), after a low battery, a radio loss or a fence breach. Part 3: also the pilot's QLOITER (19).
-- STATUS: simulated only. Before the first flight: bench steps of TEST-PLAN-O4B.md 2.0b. Without the script: no flight (FLIGHT-CARD-A.md; since D-301 and D-309 it also watches the airspeed sensor and the GPS).
-- BUT FOR PART 7 THIS SCRIPT NEVER STOPS A MOTOR. It writes eight parameters in RAM: Q_WVANE_ENABLE, Q_P_ANGLE_MAX, FENCE_ACTION, Q_RTL_MODE, Q_OPTIONS, Q_WP_SPD, Q_RTL_ALT, and ARSPD_USE after an airspeed fault; and SCR_USER1 back to 0 (part 5, stall test). It changes the mode in four cases (parts 2, 5, 6 and 7). The autopilot's own landing check stops the motors, about 6 to 7 s after contact.
-- Why: in the simulator with a 4 m/s wind on the belly the aircraft lands standing, then the autopilot pushes it over: it still wants the 15 to 28 deg lean that held the position in the air,
--   and its own landing check needs every motor at the lower limit for 5 s (quadplane.cpp should_relax / land_detector), which never comes while it pushes.
-- 1 TURN    in QLAND / QRTL the wing edge goes into the wind: Q_WVANE_ENABLE 3 (side into wind), back to 0 in every other mode. The lean against the wind is then small and along the wide foot spacing.
--           Q_WVANE_LAND alone does nothing: it needs Q_WVANE_ENABLE other than 0, and QLAND is not a "land sequence" for it (quadplane.cpp in_vtol_land_sequence: QRTL and AUTO only).
-- 2 GROUND  when the ground carries the aircraft, the lean the position control may ask for is capped at G_LEAN deg. It stops pushing, the throttle runs down, and the autopilot's landing check works.
--           Contact is assumed when all of these hold at once, for HOLD_MS and HOLD_N samples in a row:
--             below H_MAX by the autopilot's own height over home; no vertical speed; the motors asked for less than CARRY of the hover throttle; ground speed under GS_MAX, and it has been for CALM_MS.
--           In a slow hover the motors must carry the weight, so throttle under CARRY means falling, and then the vertical speed is not near zero. In the hand-over from forward flight the wing carries the
--           weight and the throttle is low without falling (review T-353b B1: 24 of 194 runs); the ground speed test is there for that.
--           A wrong trigger in the air costs a drift with the wind, not a fall; the cap goes again when the aircraft moves faster than GS_MAX over the ground. A motor stop at this point was tested too (T-357): it works as well,
--           but a wrong trigger near H_MAX would be a crash (7.7 m/s from 3 m).
--           In QRTL the autopilot sets its own lean limit in every loop (quadplane.cpp run_xy_controller, 45 deg) and Q_P_ANGLE_MAX does nothing (review T-400 M2). So QRTL is changed to QLAND over home: under HOME_H, within HOME_D of home, sinking.
--           From there every automatic landing is the same one, with parts 1 to 3. A QRTL that is still on its way, or that starts low and far away, stays a QRTL.
--           The height is over home, not over the ground: land within 1 m of the height of home, or the cap may come late or never.
-- 3 BRAKE   coming out of forward flight faster than V_ON over the ground, the lean of the position control is capped at LEAN deg until the ground speed is under V_OFF, 10 s at most.
--           Why: with a 4 m/s tail wind the autopilot swung about 60 deg past vertical while it sank, and all four motors went to full (run T352_b_p5). With a cap it stops in the same distance and no
--           motor reaches 0.86 (T352_c_P15). 10 deg and not 15 (T-373): the swing after the hand-over is 8 to 9 deg smaller and the farthest point is the same. A cap that stays on for the whole flight drifts over
--           the 240 m fence (T352_c_P10, 324 m), and a hover in wind needs up to 36 deg, so the cap must go again.
--           In QLAND, in QRTL (a fence breach ended there with 1.35 s at full, T352_cg2157_batL270) and in the pilot's QLOITER: with the high drag estimate the return in still air swung to 30 to 47 deg past
--           vertical from run to run, limit 40, and held a motor over 0.85 for up to 0.60 s, limit 0.5 (T358_a14.5_high, T358_a13_high, FN3_cg3035_high).
--           In QRTL the cap and the wanted climb do nothing: the autopilot sets its own lean limit there (part 2), and takes the climb only in the descent over home (quadplane.cpp landing_descent_rate_ms).
--           NO DESCENT while braking in QLAND and QRTL (T-396): the wing still carries the aircraft, the autopilot cuts the throttle to nothing to get down, and when the lift goes the aircraft drops at 3.7 m/s and all four motors have
--           to catch it while they also turn it upright (over 0.85 for up to 1.0 s, limit 0.5, T394_lb*). The script asks for a CLIMB until the cap goes; the call ends by itself after 1 s, so a stopped script lets it land.
--           A descent rate of 0 is not enough: the aircraft climbs 3 to 5 m in the pull-up, and the autopilot cuts the throttle to come back down to the old height (T398_c1.4_a0_s1, T-399).
--           Then the cap goes to LEAN2 for AFTER_MS: when it opened at once, the position hold asked for 22 deg, the nose swung to 40 deg and two motors had to catch it (T396_a1.7_a0_s2, T-398).
-- 4 FENCE   in the automatic landings (QLAND, QRTL) and in the circle down after a low battery (mode 25, T-405) a fence breach is only reported: FENCE_ACTION 0, back to 1 in every other mode. ArduPlane answers a breach with RTL also in QLAND (fence.cpp fence_check), and RTL out of a
--           landing is a second forward transition on a low battery: run T352_Ylap270 crossed the fence 3.5 s after the hand-over, all motors went to 0.92 to 0.98 and it sank from 50 to 27 m. Now it lands where it is.
--           In the pilot's hover modes (17 to 19) the fence stays on and brings the aircraft home AS A HOVER (T-393): Q_RTL_MODE 3 and Q_OPTIONS + 65536 (no forward approach). Without that a breach in a hover starts a new forward
--           transition (T393_hv_now_*: 453 and 494 m from home; T392_b30_lo_high_floor: into the ground with a wrong airspeed sensor). The RTL switch in a hover does the same, also in a landing (QLAND) that began by itself out of forward flight (T-436). In forward flight both go back to the A.param values.
--           The pilot can take over at any time: FENCE_OPTIONS 0 in A.param. A radio loss in a hover lands it where it is.
--           Way home as a hover at HOME_V (Q_WP_SPD) and HOME_ALT (Q_RTL_ALT): at the 5 m/s of the default it leaned 47 deg into the wind at 50 m, limit 40 (T394_hv_*); at 3 m/s it still leaned 43 deg with 3 m/s of wind at the hand,
--           at 50 m (T400_hd3_*) and at 20 m (T402_hd*); at 2 m/s and 20 m 39 deg (T403_hd2_*). The circle down after a low battery in forward flight keeps the 50 m of A.param.
-- 5 SENSOR  in forward flight (modes 1, 5, 7, 11, 12, 25) the reading of the airspeed tube is watched (T-395, T-400). Three signs, all only with the nose under NOSE deg:
--             DEAD: the reading is under DEAD_V for DEAD_MS (cover left on, water, an insect, a hose that came off). At the end of the transition the aircraft flies 13 to 15 m/s, so a dead tube shows before the CRUISE switch.
--             DIVE: it sinks faster than SINK for SINK_MS while the reading is under SLOW. That is what the autopilot does when it wrongly believes that it is too slow (AP_TECS.cpp _detect_underspeed: full thrust, pitch for speed only).
--             LOW:  the aircraft is under FLOOR. No normal flight gets there (lowest of 336: 37.9 m, guard400.py). It catches what the first two miss: a tube that holds an old pressure, a weak motor, more drag than expected: slow dives of 10 to 30 s.
--           Answer: the tube is taken out of control for the rest of the flight (ARSPD_USE 0, RAM; the autopilot then uses its own estimate from GPS and wind) and the aircraft goes to hover: QLOITER out of the pilot's modes (QHOVER without a position),
--           QLAND out of RTL, the circle after a radio loss and the circle down after a low battery: it lands where it is, inside the 350 m circle but perhaps outside the fence. ARSPD_USE first: with a reading of 0 the elevons do nothing in the change back to hover (Attitude.cpp calc_speed_scaler), run T394_off0_back dropped 34 m.
--           ARSPD_USE stays 0 until the next reboot: find the fault on the ground first.
--           STALL TEST (TP-11): a stall sinks like a dive. Set SCR_USER1 to 1, it counts from the next start on (test plan TP-11 step 2): part 5 is off for that one flight, the script says so at the start and at arming, and writes the 0 back itself.
--           A script that is restarted in the air on the way home as a hover sets Q_RTL_MODE back to 2; the QRTL that runs goes on, but Q_WP_SPD
--           and Q_RTL_ALT go back to 5 m/s and 50 m as well: at that speed the aircraft leaned 43 to 45 deg into 2 m/s of wind (T394_hv_*). After "landing.lua STOPPED" on the way home: take over in QLOITER.
-- 6 GPS     no 3-D fix, or a silent receiver, for GPS_MS (T-428). The autopilot then goes on with a guessed position (AHRS falls back to DCM after about 7 s) that runs away from the true one. In round FN7 it steered by that guess: the fence
--           "saw" a breach and took the aircraft from the pilot, who was landing it by hand, and QRTL flew it away at 6 to 10 m/s, up to 1.5 km (7 of 8 flights, FN7_c_gps_*, FN7_c_gpsc_*). One had landed already and took off again.
--           Answer while the GPS is lost: every mode that steers by position, and CRUISE and FBWA, become QHOVER (no position needed: level, holds the height, drifts with the wind), and the fence only reports. The pilot lands by hand, at once.
--           Needs the radio: without it nobody can fly by hand, and the autopilot keeps its own mode (two failures at once: part 7). Not on the ground (part 2 has the motors running down). Not before a fix was seen since arming (bench).
--           GPS back: after GPS_BACK of good fix without a gap the fence works again and every mode can be chosen.
-- An error in the script puts the parameters back (ARSPD_USE stays 0 after a fault) to the A.param values and ends it with a warning. Two cases it cannot catch: the autopilot ends a script that runs too long, or scripting is stopped from the ground.
--   Then the last values stay until the next reboot (RAM only): after any "landing.lua STOPPED" or script error reboot before the next flight.
-- Calls used (AP_Scripting bindings at Plane-4.7.3): vehicle:get_mode, motors:get_throttle, ahrs:get_velocity_NED, ahrs:get_relative_position_D_home, ahrs:groundspeed_vector, arming:is_armed, arming:disarm (part 7), rc:get_pwm (part 7), param:set, param:get, vehicle:set_mode, vehicle:set_land_descent_rate, ahrs:airspeed_EAS, ahrs:get_pitch_rad, ahrs:get_location, ahrs:get_relative_position_NED_home, param:set_and_save, gps:status, gps:last_message_time_ms, rc:has_valid_input, rc:get_pwm (entry.lua uses it too).
--   groundspeed_vector and get_relative_position_D_home always return a value, never nil, also without GPS (bindings.desc; AP_AHRS.cpp): a nil test would protect nothing.
local UPDATE_MS = 20
local QSTAB, QLOITER, QLAND, QRTL, LQLAND = 17, 19, 20, 21, 25
local H_MAX   = 3.0     -- m; EST: covers the drift of the autopilot's height in one flight, to be checked in the flight logs
local VZ_MAX  = 0.15    -- m/s; the final descent is Q_LAND_FINAL_SPD 0.3
local CARRY   = 0.60    -- share of Q_M_THST_HOVER. The wing carries at most about 0.25 of the weight in a gust on the belly at this height (EST), so the motors carry 0.75 or more in a slow hover
local HOLD_MS, HOLD_N = 400, 10      -- falling at 0.15 g the vertical speed crosses +-0.15 m/s in 0.2 s (review T-353b M4)
local GS_MAX, CALM_MS = 2.0, 3000    -- m/s, ms
local HOVER = param:get("Q_M_THST_HOVER") or 0      -- read once at the start (T-422 E4): entry.lua raises the value for 1.1 s; if it dies then, the value stays high and the ground cap would be off without a word
local HOV_MIN, HOV_MAX = 0.30, 0.43  -- the hover throttle is 0.343 at 1.981 kg (T-371). If 0.43 is stored and 0.343 is true, the line is at 75 % of hover, the limit above. Outside the range there is no ground cap and a warning at start
local TURN    = true
local GROUND  = true
local BRAKE   = true
local FENCE   = true
local SENSOR  = true
local GPS     = true
local ENDS    = true
local HOME_V  = 2       -- m/s, Q_WP_SPD on the way home as a hover (T-397, T-403)
local HOME_ALT = 20     -- m, Q_RTL_ALT on the way home as a hover (T-402)
local G_LEAN  = 3       -- deg, Q_P_ANGLE_MAX on the ground
local RTL_MODE, Q_OPT, WP_SPD, RTL_ALT = 2, 262400, 5, 50      -- the A.param values of Q_RTL_MODE, Q_OPTIONS, Q_WP_SPD, Q_RTL_ALT. Written out, not read: a script restarted in a hover would take its own hover values for them. Change them here too
local LEAN    = 10      -- deg, Q_P_ANGLE_MAX while braking; 0 = the A.param value (then Q_A_ANGLE_MAX 45 applies)
local V_ON, V_OFF, BRAKE_MS = 8.0, 3.0, 10000   -- m/s, m/s, ms
local LEAN2, AFTER_MS = 15, 5000      -- deg, ms: cap after the braking. The hold in 2.0 m/s of hand wind needs 11 deg at 36 m
local CLIMB   = 1.0     -- m/s, wanted climb while braking in QLAND and QRTL
local NOSE, DEAD_V, DEAD_MS = 30, 8.0, 300      -- deg, m/s, ms
local SINK, SLOW, SINK_MS   = 3.0, 17.0, 2000   -- m/s, m/s, ms. Every normal flight dips after the CRUISE switch: up to 1.07 s by this rule, the filter lag of the reading included (309 flights, guard400.py). 1000 stopped a good flight (T397_lap2_a0_s3)
local FLOOR, FLOOR_MS = 30, 500                 -- m, ms
local HOME_H, HOME_D = 12, 6                    -- m, m: QRTL becomes QLAND
local TEST    = param:get("SCR_USER1") == 1      -- stall test: part 5 off until the next reboot
local FORWARD = {[1] = QLAND, [5] = QLOITER, [7] = QLOITER, [11] = QLAND, [12] = QLAND, [25] = QLAND}      -- the circle after a radio loss, FBWA, CRUISE, RTL, LOITER, the circle down after a low battery (LOITER_ALT_QLAND)
local GPS_MS, GPS_OLD, GPS_BACK = 1000, 1500, 10000      -- ms: fix gone this long = lost; no message for this long counts as no fix (the autopilot waits 4 s, AP_GPS.cpp GPS_TIMEOUT_MS); good this long = back
local BLIND = {[1] = true, [5] = true, [7] = true, [11] = true, [12] = true, [19] = true, [20] = true, [21] = true, [25] = true}      -- modes that become QHOVER without a GPS
local END_MS, END_LEAN, STOP_MS, FWD_MS = 2000, 0.1, 7000, 500       -- ms with both gone, net; deg (0 would mean the A.param value); ms without sinking after forward flight: 14 of 14 recorded losses in cruise hang upright by then, 1.7 m/s through the air or less after 6 s (T-452); ms in a forward mode
local DOWN, LOW, LOW_H = 2.0, 1.0, 10                   -- m/s, m/s, m over home
local T_DROP, T_MS, SMOOTH_MS = 0.2, 1500, 500          -- m, ms, ms: touch test, EST; the height is smoothed (first order), the barometer jumps by +-0.2 m. Stricter than T-444 (0.3 m, 1 s): the smoothing alone would stop the motors when a gust turns the sinking round
local RC_BACK, HAND, STUCK = 2000, 60, 500              -- ms of radio without a gap: RC_FS_TIMEOUT 1.0 s (A.param; has_valid_input() stays true that long after the last frame, radio.cpp rc_failsafe_active) + 1 s of real contact, change both together; us from 1500, channels 1 to 4: twice the dead band of 30, 4 deg of lean, so that a pilot who leans gently gets it; ms
local lost, had, bad, good = false, false, nil, nil
local E = {}                                            -- state of part 7 in one table: the autopilot (4.7.3) loads no script with more than 100 local variables, see lua_limits.py
-- E.fs, E.fwd: ms, in a forward mode since, last time in forward flight; E.t: last pass; E.gap: ms, net radio gaps; E.ending: acts now; E.begun: has acted in this loss of the GPS; E.radio: ms, radio good since; E.raw, E.alive: last height read, time it changed; E.hs, E.hn: smoothed height, its time; E.tt, E.lo, E.hi: touch window, its start, lowest and highest height
local dead, dive, deep, off, armed0 = nil, nil, nil, false, false
local since, count, fast, slow, after, was, down = nil, 0, nil, nil, nil, nil, false
local last, told = {}, {}            -- last: what the script wrote. Empty at the start, so all of them are written on the first pass (a restart must not leave the cap on)

-- write a parameter in RAM, once per change, and say so
local function want(name, v, say)
  if last[name] == v then return end
  if param:set(name, v) then last[name] = v; gcs:send_text(6, "landing.lua: " .. say)
  elseif not told[name] then told[name] = true; gcs:send_text(3, "landing.lua: cannot set " .. name) end
end

-- slow = time at which the braking cap must be gone
local function brake(m, now, v)
  if was ~= m and v > V_ON then slow = now + BRAKE_MS end      -- entry into QLAND, QRTL or QLOITER; a second change above V_ON starts the 10 s again
  was = m
  if slow and (v < V_OFF or now > slow) then slow = nil; after = now + AFTER_MS end
  if after and now > after then after = nil end
end

local function ground(now, v)
  if not fast or v > GS_MAX then fast = now; down = false end      -- not fast: the script was restarted in a landing
  local h, vel = -ahrs:get_relative_position_D_home(), ahrs:get_velocity_NED()
  local thr = motors:get_throttle()
  if vel and HOVER >= HOV_MIN and HOVER <= HOV_MAX and now - fast >= CALM_MS and h < H_MAX and math.abs(vel:z()) < VZ_MAX and thr < CARRY * HOVER then
    since = since or now; count = count + 1
    if not down and now - since >= HOLD_MS and count >= HOLD_N then
      down = true; gcs:send_text(4, string.format("landing.lua: on the ground, h %.1f thr %.2f", h, thr))
    end
  else since = nil; count = 0 end
end

-- the fence and the RTL switch in a hover: home as a hover
local from_hover = false
local function fence(m, armed, auto)
  if armed and m >= QSTAB and m <= QLAND then from_hover = true elseif not auto then from_hover = false end      -- QLAND counts since T-436: SB up in a landing that began by itself out of forward flight was a second transition. QRTL keeps the answer of the mode before
  want("Q_RTL_MODE", from_hover and 3 or RTL_MODE, from_hover and "fence: home as a hover" or "fence: home in forward flight")
  want("Q_OPTIONS", from_hover and Q_OPT | 65536 or Q_OPT, from_hover and "no forward approach" or "Q_OPTIONS as in A.param")
  want("Q_WP_SPD", from_hover and HOME_V or WP_SPD, string.format("way home %.0f m/s", from_hover and HOME_V or WP_SPD))
  want("Q_RTL_ALT", from_hover and HOME_ALT or RTL_ALT, string.format("height home %d m", from_hover and HOME_ALT or RTL_ALT))
  local quiet = lost or auto or armed and m == LQLAND      -- T-405: also in the circle down after a low battery: a breach there called it home for 617 to 695 mAh, the landing on the spot takes 505 to 543
  want("FENCE_ACTION", quiet and 0 or 1, quiet and "fence reports only" or "fence active")
end

local function sensor(m, now)
  if off and param:get("ARSPD_USE") ~= 0 then param:set("ARSPD_USE", 0) end      -- the autopilot's own check may switch the tube on again (AP_Airspeed_Health.cpp)
  if TEST and arming:is_armed() and not armed0 then gcs:send_text(2, "landing.lua: AIRSPEED GUARD OFF, stall test") end
  armed0 = arming:is_armed()
  if off or TEST or not FORWARD[m] or not arming:is_armed() then dead = nil; dive = nil; deep = nil; return end
  local a, vel, low = ahrs:airspeed_EAS(), ahrs:get_velocity_NED(), math.deg(ahrs:get_pitch_rad()) < NOSE
  if a and low and a < DEAD_V then dead = dead or now else dead = nil end
  if a and vel and low and vel:z() > SINK and a < SLOW then dive = dive or now else dive = nil end
  if low and -ahrs:get_relative_position_D_home() < FLOOR then deep = deep or now else deep = nil end
  if (dead and now - dead >= DEAD_MS) or (dive and now - dive >= SINK_MS) or (deep and now - deep >= FLOOR_MS) then
    off = true; param:set("ARSPD_USE", 0)
    local to = FORWARD[m]; if to == QLOITER and not ahrs:get_location() then to = 18 end      -- without a position: QHOVER
    vehicle:set_mode(to)
    gcs:send_text(2, string.format(deep and "landing.lua: TOO LOW, reading %.0f m/s, hover now" or "landing.lua: AIRSPEED WRONG %.0f m/s, hover now", a or -1))
  end
end

-- the GPS is lost: the pilot flies by hand
local function blind(m, now)
  if not arming:is_armed() then lost = false; had = false; bad = nil; good = nil; return end
  if gps:status(0) >= 3 and now - gps:last_message_time_ms(0):tofloat() < GPS_OLD then
    had = true; bad = nil; good = good or now
    if lost and now - good >= GPS_BACK then lost = false; gcs:send_text(4, "landing.lua: GPS back") end
  elseif had then
    good = nil; bad = bad or now
    if not lost and now - bad >= GPS_MS then lost = true; gcs:send_text(2, "landing.lua: GPS LOST, QHOVER, land by hand now") end
  end
  if lost and BLIND[m] and not down and not E.ending and rc:has_valid_input() then vehicle:set_mode(18) end
end

-- part 7: both lost, down on the spot. Returns true while it does that
local function hands()
  for i = 1, 4 do if math.abs((rc:get_pwm(i) or 1500) - 1500) > HAND then return true end end
  return false
end
local function finish(m, now)
  local dt = math.min(now - (E.t or now), 100); E.t = now
  if not E.fwd then E.fwd = now end                                    -- script restarted in the air: as if it came out of forward flight
  if m >= QSTAB and (m <= QLAND or m == QRTL and from_hover) then E.fs = nil else E.fs = E.fs or now; if now - E.fs >= FWD_MS then E.fwd = now end end
  if not lost or down or not arming:is_armed() then E.gap = 0; E.ending = nil; E.begun = nil; E.radio = nil; E.tt = nil; E.hs = nil; return false end
  if rc:has_valid_input() then
    E.radio = E.radio or now; if now - E.radio >= RC_BACK then E.gap = math.max(0, E.gap - dt / 2) end
    if not E.ending or now - E.radio >= RC_BACK and hands() then E.ending = nil; E.tt = nil; E.hs = nil; return false end
  else E.radio = nil; if not good then E.gap = E.gap + dt end end      -- good: the GPS has a fix now, though it counts as lost until GPS_BACK
  if not E.ending then
    if not E.begun and E.gap <= END_MS then return false end
    if not E.begun then gcs:send_text(2, "landing.lua: GPS+RADIO LOST, down on the spot") end
    E.ending = true; E.begun = true
  end
  if vehicle:get_mode() ~= QLAND then vehicle:set_mode(QLAND) end      -- also when the check of the position estimate made it QHOVER
  local h, thr = -ahrs:get_relative_position_D_home(), motors:get_throttle()
  E.hs = E.hs and E.hs + math.min(1, (now - E.hn) / SMOOTH_MS) * (h - E.hs) or h; E.hn = now
  if h ~= E.raw then E.raw = h; E.alive = now end
  local rate = now - E.fwd < STOP_MS and 0 or h > LOW_H and DOWN or LOW
  vehicle:set_land_descent_rate(rate)
  if rate ~= LOW or HOVER < HOV_MIN or HOVER > HOV_MAX or thr >= CARRY * HOVER or now - E.alive > STUCK then E.tt = nil
  elseif not E.tt or math.max(E.hi, E.hs) - math.min(E.lo, E.hs) >= T_DROP then E.tt = now; E.lo = E.hs; E.hi = E.hs
  else E.lo = math.min(E.lo, E.hs); E.hi = math.max(E.hi, E.hs) end
  if E.tt and now - E.tt >= T_MS then
    local ok = arming:disarm(); gcs:send_text(2, string.format("landing.lua: TOUCH h %.1f thr %.2f, motors %s", h, thr, ok and "off" or "NOT off")); E.tt = nil
  end
  return true
end

-- QRTL over home becomes QLAND, so that the landing has the lean caps
local function home_land(m)
  if m ~= QRTL or not arming:is_armed() then return end
  local p, vel = ahrs:get_relative_position_NED_home(), ahrs:get_velocity_NED()
  if p and vel and -p:z() < HOME_H and math.sqrt(p:x()^2 + p:y()^2) < HOME_D and vel:z() > 0.2 then vehicle:set_mode(QLAND) end
end

local function step()
  local m, now, v = vehicle:get_mode(), millis():tofloat(), ahrs:groundspeed_vector():length()
  local auto = arming:is_armed() and (m == QLAND or m == QRTL)
  if TURN then local t = auto and not E.ending; want("Q_WVANE_ENABLE", t and 3 or 0, t and "edge into wind on" or "edge into wind off") end
  if GPS then blind(m, now) end
  local stop = ENDS and finish(m, now)
  if stop then auto = false end                                        -- parts 1 to 3 rest
  if FENCE then fence(m, arming:is_armed(), auto) end
  if SENSOR then sensor(m, now) end
  if GROUND then home_land(m) end
  if auto and GROUND then ground(now, v) else since = nil; count = 0; fast = now; down = false end
  if BRAKE and arming:is_armed() and (auto or m == QLOITER) then brake(m, now, v) else slow = nil; after = nil; was = m end      -- every other mode: no cap
  if auto and slow then vehicle:set_land_descent_rate(-CLIMB) end
  local c = stop and END_LEAN or down and G_LEAN or slow and LEAN or after and LEAN2 or 0
  want("Q_P_ANGLE_MAX", c, string.format("lean cap %.4g deg", c))
end
local function update()
  local ok, err = pcall(step)
  if ok then return update, UPDATE_MS end
  param:set("Q_WVANE_ENABLE", 0); param:set("Q_P_ANGLE_MAX", 0); param:set("FENCE_ACTION", 1); param:set("Q_RTL_MODE", RTL_MODE); param:set("Q_OPTIONS", Q_OPT); param:set("Q_WP_SPD", WP_SPD); param:set("Q_RTL_ALT", RTL_ALT)
  gcs:send_text(2, "landing.lua STOPPED: " .. string.sub(tostring(err), 1, 28))
end
gcs:send_text(6, "landing.lua loaded: TRIAL T-452, stops motors")
if TEST then param:set_and_save("SCR_USER1", 0); gcs:send_text(2, "landing.lua: AIRSPEED GUARD OFF, stall test") end
if HOVER < HOV_MIN or HOVER > HOV_MAX then gcs:send_text(3, "landing.lua: hover throttle out of range, no cap") end
local function base(name) return math.floor(param:get(name) or -1) end
if base("Q_RTL_MODE") ~= RTL_MODE or base("Q_OPTIONS") ~= Q_OPT or base("Q_WP_SPD") ~= WP_SPD or base("Q_RTL_ALT") ~= RTL_ALT then gcs:send_text(3, "landing.lua: A.param differs from the script") end
return update()
