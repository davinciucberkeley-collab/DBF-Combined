-- landing.lua  (concept A, T-352 / T-357, D-294, 2026-12-24)  Parts 1, 2 and 4: automatic landings that nobody steers, QLAND (mode 20) and QRTL (21), after a low battery, a radio loss or a fence breach. Part 3: also the pilot's QLOITER (19).
-- STATUS: simulated only. Before the first flight: bench steps of TEST-PLAN-O4B.md 2.0b. Without the script: no flight above 2 m/s of wind (FLIGHT-CARD-A.md).
-- THIS SCRIPT NEVER STOPS A MOTOR. It writes three parameters in RAM: Q_WVANE_ENABLE, Q_P_ANGLE_MAX and FENCE_ACTION. The autopilot's own landing check stops the motors, about 6 to 7 s after contact.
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
-- 4 FENCE   in every hover mode (17 to 21) a fence breach is only reported: FENCE_ACTION 0, back to 1 in forward flight. ArduPlane answers a breach with RTL also in QLAND (fence.cpp fence_check), and RTL out of a landing
--           is a second forward transition on a low battery: run T352_Ylap270 crossed the fence 3.5 s after the hand-over, all motors went to 0.92 to 0.98 and it sank from 50 to 27 m. Now it lands where it is.
--           The pilot's hover modes too (T-393): after a take-over at 200 m the hovering aircraft drifted over the 240 m fence, RTL sent it into forward flight again with a wrong airspeed sensor, the pilot's mode
--           switch was refused ("in fence recovery"), and it flew into the ground (T392_b30_lo_high_floor). In a hover the pilot, not the fence, keeps the aircraft near. A radio loss in a hover still lands it.
-- An error in the script puts the three parameters back to the A.param values (0, 0, 1) and ends it with a warning. Two cases it cannot catch: the autopilot ends a script that runs too long, or scripting is stopped from the ground.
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
local G_LEAN  = 3       -- deg, Q_P_ANGLE_MAX on the ground
local HFENCE  = "rep"
local RTL_MODE, Q_OPT = math.floor(param:get("Q_RTL_MODE")), math.floor(param:get("Q_OPTIONS"))
local LEAN    = 10      -- deg, Q_P_ANGLE_MAX while braking; 0 = the A.param value (then Q_A_ANGLE_MAX 45 applies)
local V_ON, V_OFF, BRAKE_MS = 8.0, 3.0, 10000   -- m/s, m/s, ms
local since, count, fast, slow, was, down = nil, 0, nil, nil, nil, false
local last, told = {}, {}            -- last: what the script wrote. Empty at the start, so all three parameters are written on the first pass (a restart must not leave the cap on)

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
  if slow and (v < V_OFF or now > slow) then slow = nil end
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

-- the fence in a hover. HFENCE: "rep" = reports only; "qrtl" = the breach goes home as a hover (Q_RTL_MODE 3, no forward approach); "land" = lands where it is
local from_hover, out = false, false
local function fence(m, armed, auto)
  local pilot = armed and m >= QSTAB and m <= QLOITER
  if pilot then from_hover = true elseif not auto then from_hover = false end
  if HFENCE == "qrtl" then
    want("Q_RTL_MODE", from_hover and 3 or RTL_MODE, from_hover and "fence: home as a hover" or "fence: home in forward flight")
    want("Q_OPTIONS", from_hover and Q_OPT | 65536 or Q_OPT, "Q_OPTIONS")
    want("FENCE_ACTION", auto and 0 or 1, auto and "fence reports only" or "fence active")
  else
    want("FENCE_ACTION", (pilot or auto) and 0 or 1, (pilot or auto) and "fence reports only" or "fence active")
    if HFENCE == "land" and pilot then
      local p, rad = ahrs:get_relative_position_NED_home(), param:get("FENCE_RADIUS")
      if p and rad then
        local d = math.sqrt(p:x() * p:x() + p:y() * p:y())
        if d >= rad and not out then out = true; vehicle:set_mode(QLAND); gcs:send_text(4, "landing.lua: fence in a hover, landing here") end
        if d < rad - 10 then out = false end
      end
    end
  end
end

local function step()
  local m, now, v = vehicle:get_mode(), millis():tofloat(), ahrs:groundspeed_vector():length()
  local auto = arming:is_armed() and (m == QLAND or m == QRTL)
  if TURN then want("Q_WVANE_ENABLE", auto and 3 or 0, auto and "edge into wind on" or "edge into wind off") end
  if FENCE then fence(m, arming:is_armed(), auto) end
  if auto and GROUND then ground(now, v) else since = nil; count = 0; fast = now; down = false end
  if BRAKE and arming:is_armed() and (auto or m == QLOITER) then brake(m, now, v) else slow = nil; was = m end      -- every other mode: no cap
  local c = down and G_LEAN or slow and LEAN or 0
  want("Q_P_ANGLE_MAX", c, string.format("lean cap %d deg", c))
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
