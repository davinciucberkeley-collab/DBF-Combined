-- landing.lua  (concept A, T-352 / T-357, D-294, 2026-12-24)  Parts 1, 2 and 4: automatic landings that nobody steers, QLAND (mode 20) and QRTL (21), after a low battery, a radio loss or a fence breach. Part 3: also the pilot's QLOITER (19).
-- STATUS: simulated only. Before the first flight: bench steps of TEST-PLAN-O4B.md 2.0b. Without the script: no flight above 2 m/s of wind (FLIGHT-CARD-A.md).
-- THIS SCRIPT NEVER STOPS A MOTOR. It writes five parameters in RAM: Q_WVANE_ENABLE, Q_P_ANGLE_MAX, FENCE_ACTION, Q_RTL_MODE and Q_OPTIONS. The autopilot's own landing check stops the motors, about 6 to 7 s after contact.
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
--           The height is over home, not over the ground: land within 1 m of the height of home, or the cap may come late or never.
-- 3 BRAKE   coming out of forward flight faster than V_ON over the ground, the lean of the position control is capped at LEAN deg until the ground speed is under V_OFF, 10 s at most.
--           Why: with a 4 m/s tail wind the autopilot swung about 60 deg past vertical while it sank, and all four motors went to full (run T352_b_p5). With a cap it stops in the same distance and no
--           motor reaches 0.86 (T352_c_P15). 10 deg and not 15 (T-373): the swing after the hand-over is 8 to 9 deg smaller and the farthest point is the same. A cap that stays on for the whole flight drifts over
--           the 240 m fence (T352_c_P10, 324 m), and a hover in wind needs up to 36 deg, so the cap must go again.
--           In QLAND, in QRTL (a fence breach ended there with 1.35 s at full, T352_cg2157_batL270) and in the pilot's QLOITER: with the high drag estimate the return in still air swung to 30 to 47 deg past
--           vertical from run to run, limit 40, and held a motor over 0.85 for up to 0.60 s, limit 0.5 (T358_a14.5_high, T358_a13_high, FN3_cg3035_high).
-- 4 FENCE   in the automatic landings (QLAND, QRTL) a fence breach is only reported: FENCE_ACTION 0, back to 1 in every other mode. ArduPlane answers a breach with RTL also in QLAND (fence.cpp fence_check), and RTL out of a
--           landing is a second forward transition on a low battery: run T352_Ylap270 crossed the fence 3.5 s after the hand-over, all motors went to 0.92 to 0.98 and it sank from 50 to 27 m. Now it lands where it is.
--           In the pilot's hover modes (17 to 19) the fence stays on and brings the aircraft home AS A HOVER (T-393): Q_RTL_MODE 3 and Q_OPTIONS + 65536 (no forward approach). Without that a breach in a hover starts a new forward
--           transition (T393_hv_now_*: 453 and 494 m from home; T392_b30_lo_high_floor: into the ground with a wrong airspeed sensor). The RTL switch in a hover does the same. In forward flight both go back to the A.param values.
--           The pilot can take over at any time: FENCE_OPTIONS 0 in A.param. A radio loss in a hover lands it where it is.
-- 5 SENSOR  in forward flight (modes 5, 7, 11, 12) the reading of the airspeed tube is watched (T-395). Two signs, both only with the nose under NOSE deg:
--             DEAD: the reading is under DEAD_V for DEAD_MS (cover left on, water, an insect, a hose that came off). At the end of the transition the aircraft flies 13 to 15 m/s, so a dead tube shows before the CRUISE switch.
--             DIVE: it sinks faster than SINK for SINK_MS while the reading is under SLOW. That is what the autopilot does when it wrongly believes that it is too slow (AP_TECS.cpp _detect_underspeed: full thrust, pitch for speed only).
--           Answer: the tube is taken out of control for the rest of the flight (ARSPD_USE 0, RAM; the autopilot then uses its own estimate from GPS and wind) and the aircraft goes to hover: QLOITER out of the pilot's modes,
--           QLAND out of RTL (radio or battery already lost). ARSPD_USE first: with a reading of 0 the elevons do nothing in the change back to hover (Attitude.cpp calc_speed_scaler), run T394_off0_back dropped 34 m.
--           ARSPD_USE stays 0 until the next reboot: find the fault on the ground first.
-- An error in the script puts the five parameters back to the A.param values and ends it with a warning. Two cases it cannot catch: the autopilot ends a script that runs too long, or scripting is stopped from the ground.
--   Then the last values stay until the next reboot (RAM only): after any "landing.lua STOPPED" or script error reboot before the next flight.
-- Calls used (AP_Scripting bindings at Plane-4.7.3): vehicle:get_mode, motors:get_throttle, ahrs:get_velocity_NED, ahrs:get_relative_position_D_home, ahrs:groundspeed_vector, arming:is_armed, param:set, param:get.
--   groundspeed_vector and get_relative_position_D_home always return a value, never nil, also without GPS (bindings.desc; AP_AHRS.cpp): a nil test would protect nothing.
local UPDATE_MS = 20
local QSTAB, QLOITER, QLAND, QRTL = 17, 19, 20, 21
local H_MAX   = 3.0     -- m; EST: covers the drift of the autopilot's height in one flight, to be checked in the flight logs
local VZ_MAX  = 0.15    -- m/s; the final descent is Q_LAND_FINAL_SPD 0.3
local CARRY   = 0.60    -- share of Q_M_THST_HOVER. The wing carries at most about 0.25 of the weight in a gust on the belly at this height (EST), so the motors carry 0.75 or more in a slow hover
local HOLD_MS, HOLD_N = 400, 10      -- falling at 0.15 g the vertical speed crosses +-0.15 m/s in 0.2 s (review T-353b M4)
local GS_MAX, CALM_MS = 2.0, 3000    -- m/s, ms
local HOV_MIN, HOV_MAX = 0.30, 0.43  -- the hover throttle is 0.343 at 1.981 kg (T-371). If 0.43 is stored and 0.343 is true, the line is at 75 % of hover, the limit above. Outside the range there is no ground cap and a warning at start
local TURN    = true
local GROUND  = true
local BRAKE   = true
local FENCE   = true
local SENSOR  = true
local HFENCE  = "home"  -- trial key T-395: home | land
local HCAP    = 0       -- trial key T-395: lean cap of the way home as a hover, deg, 0 = none
local SOFT    = true    -- trial key T-396: no descent while braking
local HCAPA   = 0       -- trial key T-397: Q_A_ANGLE_MAX on the way home as a hover, deg, 0 = as in A.param. Q_P_ANGLE_MAX (HCAP) does nothing there: QRTL overrides it (quadplane.cpp 2227)
local A_MAX   = param:get("Q_A_ANGLE_MAX")
local LEAN2   = 0       -- trial key T-396: lean cap for 5 s after the braking, deg, 0 = none
local after   = nil
local G_LEAN  = 3       -- deg, Q_P_ANGLE_MAX on the ground
local RTL_MODE, Q_OPT = math.floor(param:get("Q_RTL_MODE")), math.floor(param:get("Q_OPTIONS"))
local LEAN    = 10      -- deg, Q_P_ANGLE_MAX while braking; 0 = the A.param value (then Q_A_ANGLE_MAX 45 applies)
local V_ON, V_OFF, BRAKE_MS = 8.0, 3.0, 10000   -- m/s, m/s, ms
local NOSE, DEAD_V, DEAD_MS = 30, 8.0, 300      -- deg, m/s, ms
local SINK, SLOW, SINK_MS   = 3.0, 17.0, 1000   -- m/s, m/s, ms. Over 218 simulated flights: every dive of a wrong sensor found, no flight with a good one (guard395b.txt)
local FORWARD = {[5] = QLOITER, [7] = QLOITER, [11] = QLAND, [12] = QLAND}      -- FBWA, CRUISE, RTL, LOITER
local dead, dive, off = nil, nil, false
local since, count, fast, slow, was, down = nil, 0, nil, nil, nil, false
local last, told = {}, {}            -- last: what the script wrote. Empty at the start, so all five parameters are written on the first pass (a restart must not leave the cap on)

-- write a parameter in RAM, once per change, and say so
local function want(name, v, say)
  if last[name] == v then return end
  if param:set(name, v) then last[name] = v; gcs:send_text(6, "landing.lua: " .. say)
  elseif not told[name] then told[name] = true; gcs:send_text(3, "landing.lua: cannot set " .. name) end
end

-- slow = time at which the braking cap must be gone
local function brake(m, now, v)
  if was ~= m and v > V_ON then slow = now + BRAKE_MS end      -- entry into QLAND or QRTL; a change from QRTL to QLAND in the middle keeps the running cap
  was = m
  if slow and (v < V_OFF or now > slow) then slow = nil; after = now + 5000 end
  if after and now > after then after = nil end
end

local function ground(now, v)
  if not fast or v > GS_MAX then fast = now; down = false end      -- not fast: the script was restarted in a landing
  local h, vel, hov = -ahrs:get_relative_position_D_home(), ahrs:get_velocity_NED(), param:get("Q_M_THST_HOVER")
  local thr = motors:get_throttle()
  if vel and hov and hov >= HOV_MIN and hov <= HOV_MAX and now - fast >= CALM_MS and h < H_MAX and math.abs(vel:z()) < VZ_MAX and thr < CARRY * hov then
    since = since or now; count = count + 1
    if not down and now - since >= HOLD_MS and count >= HOLD_N then
      down = true; gcs:send_text(4, string.format("landing.lua: on the ground, h %.1f thr %.2f", h, thr))
    end
  else since = nil; count = 0 end
end

-- the fence and the RTL switch in a hover: home as a hover
local from_hover = false
local function fence(m, armed, auto)
  if armed and m >= QSTAB and m <= QLOITER then from_hover = true elseif not auto then from_hover = false end      -- QRTL and QLAND keep the answer of the mode before
  want("Q_RTL_MODE", from_hover and 3 or RTL_MODE, from_hover and "fence: home as a hover" or "fence: home in forward flight")
  want("Q_OPTIONS", from_hover and Q_OPT | 65536 or Q_OPT, from_hover and "no forward approach" or "Q_OPTIONS as in A.param")
  want("FENCE_ACTION", auto and 0 or 1, auto and "fence reports only" or "fence active")
end

local function sensor(m, now)
  if off or not FORWARD[m] or not arming:is_armed() then dead = nil; dive = nil; return end
  local a, vel, low = ahrs:airspeed_EAS(), ahrs:get_velocity_NED(), math.deg(ahrs:get_pitch_rad()) < NOSE
  if a and low and a < DEAD_V then dead = dead or now else dead = nil end
  if a and vel and low and vel:z() > SINK and a < SLOW then dive = dive or now else dive = nil end
  if (dead and now - dead >= DEAD_MS) or (dive and now - dive >= SINK_MS) then
    off = true; param:set("ARSPD_USE", 0)
    if not vehicle:set_mode(FORWARD[m]) then vehicle:set_mode(18) end      -- without a position: QHOVER
    gcs:send_text(2, string.format("landing.lua: AIRSPEED WRONG %.0f m/s, hover now", a or -1))
  end
end

local function step()
  local m, now, v = vehicle:get_mode(), millis():tofloat(), ahrs:groundspeed_vector():length()
  local auto = arming:is_armed() and (m == QLAND or m == QRTL)
  if TURN then want("Q_WVANE_ENABLE", auto and 3 or 0, auto and "edge into wind on" or "edge into wind off") end
  if FENCE then fence(m, arming:is_armed(), auto) end
  if SENSOR then sensor(m, now) end
  if HFENCE == "land" and m == QRTL and from_hover then vehicle:set_mode(QLAND) end
  if auto and GROUND then ground(now, v) else since = nil; count = 0; fast = now; down = false end
  if BRAKE and arming:is_armed() and (auto or m == QLOITER) then brake(m, now, v) else slow = nil; after = nil; was = m end      -- every other mode: no cap
  if SOFT and auto and slow then vehicle:set_land_descent_rate(-1.0) end      -- trial T-399: the wanted height climbs with the aircraft while it pulls up, so the throttle is not cut to come back down
  local c = down and G_LEAN or slow and LEAN or (after and LEAN2 > 0 and LEAN2) or (m == QRTL and from_hover and HCAP) or 0
  want("Q_P_ANGLE_MAX", c, string.format("lean cap %d deg", c))
  if HCAPA > 0 then local x = (m == QRTL and from_hover) and HCAPA or A_MAX; want("Q_A_ANGLE_MAX", x, string.format("lean limit %d deg", x)) end
end
local function update()
  local ok, err = pcall(step)
  if ok then return update, UPDATE_MS end
  param:set("Q_WVANE_ENABLE", 0); param:set("Q_P_ANGLE_MAX", 0); param:set("FENCE_ACTION", 1); param:set("Q_RTL_MODE", RTL_MODE); param:set("Q_OPTIONS", Q_OPT)
  gcs:send_text(2, "landing.lua STOPPED: " .. string.sub(tostring(err), 1, 28))
end
gcs:send_text(6, "landing.lua loaded: lean cap, no motor stop")
local hv = param:get("Q_M_THST_HOVER") or 0
if hv < HOV_MIN or hv > HOV_MAX then gcs:send_text(3, "landing.lua: hover throttle out of range, no cap") end
return update()
