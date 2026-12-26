-- entry.lua  (concept A, T-421, 2026-12-24)  Sets the thrust of the forward transition, so that no hand on a stick mark has to.
-- STATUS: in use since D-307, simulated only. Bench and first-flight steps: TEST-PLAN-O4B.md 2.0b, 4b to 4e.
-- What the pilot does: hover in QLOITER, throttle stick centred, wait for "FORWARD READY", move the mode switch to position 3. The stick stays centred until the landing. Moving the switch back breaks off at any time, with or without this script.
-- Why it works: while the nose comes down ArduPlane 4.7 flies with MAX(Q_M_THST_HOVER, last throttle), whatever the forward mode and wherever the stick is (tailsitter.cpp:869), and remembers the result as the last throttle
--   (AC_AttitudeControl_Multi.cpp:351). So a hover value that is GAIN times too high until a tenth of a second after the nose starts down holds the thrust until the hand-over. The parameters are written in RAM only.
-- 1 MEASURE  in QHOVER / QLOITER: the mean throttle of the steady hover, corrected for the lean (sin of the pitch). Mass, air density and pack voltage are in this reading.
-- 2 PERMIT   position 3 of the mode switch (FLTMODE3) is QLOITER in A.param: without this script it does nothing. When the reading, the pack and the height are good the script makes it QSTABILIZE. If the script dies then, the switch gives a
--            hover in QSTABILIZE, never a forward transition at hover thrust. In forward flight it is CRUISE, in every hover mode, QLAND and QRTL it is QLOITER again. Position 2 (FLTMODE2) is QLOITER too; the script makes it FBWA while disarmed (tilt test)
--            and QLAND, the landing, in a hover that has lasted LAND_MS and in a landing (T-435): so the landing of the simulations has a place on the switch. Not during the entry nor right after a break-off: there it is QLOITER.
--            In forward flight it is QLOITER too (until T-435 it was FBWA): on the radio positions 2 and 6 are the same place of one lever, so pulling the other lever out of "forward" always gives a hover.
--            STALL TEST (TP-11): set SCR_USER2 to 1, it counts from the next start on (test plan TP-11 step 2): position 2 is FBWA in forward flight, once: after the first stall it is the hover again. The script says so at the start and writes the 0 back itself.
--            FBWA or CRUISE straight from a hover, from wherever it is commanded, is refused (back to QLOITER). The permission runs out 10 s after the last reading of a steady hover and in every other mode.
-- 3 ENTRY    after the switch: LEAD_MS straight up in QSTABILIZE at the entry thrust (without it the aircraft climbs 10 m less and meets the air at up to 18 deg, T421_n2*), FBWA for the nose-down phase, CRUISE by itself when the nose is under NOSE deg,
--            just before the hand-over (20 deg). The speed controller starts while the thrust is still held, so its first step (motors to idle for 0.05 s, throttle_suppressed after every mode change, mode.cpp) does not reach the motors.
--            In QSTABILIZE a centred stick reads 48 % (RC3_DZ, RC_Channel.cpp); with Q_THROTTLE_EXPO 1 the curve is flat there and gives Q_M_THST_HOVER to 0.01 % (get_pilot_throttle, quadplane.cpp:1119), also with a stick that is not quite centred.
-- 4 STOP     any other mode (the pilot, a failsafe, landing.lua) ends it. A forward mode chosen by a failsafe before the wing carries becomes QLOITER (the same way back as the pilot's own break-off). With the radio lost it sinks at
--            0.5 m/s there (quadplane.cpp:1386) and ArduPlane lands it 5 s after the loss (FS_LONG_TIMEOUT). Why: ArduPlane answers a lost radio with CIRCLE at the height of that moment, but the aircraft climbs on for
--            10 to 20 m; at the hand-over the speed controller then cuts the motors to get down again, and the aircraft dived from 65 to under 37 m (T421_radio1). Longer than LONG_MS, or the switch leaves position 3: back to QLOITER.
-- 5 BREAK-OFF  a hover mode (the pilot, QLAND, QRTL) within SOFT_MS of the change to CRUISE, while the nose is still falling: Q_TAILSIT_ANG_VT is 75 deg, from SOFT_2 on 60, instead of 32 until the nose is up, at most SOFT_OFF. The wing pulls
--            the nose up for up to 3.7 s before the motors have to; without it one motor runs at full for up to 2.4 s (T-426, D-310, docs/audits/2026-12-25-T426-early-break-off.md). RAM only, like the rest.
--            When the script was stopped in the air ("STOPPED", a script error, scripting switched off): power the aircraft off and on before the next flight, so that every parameter is that of A.param again.
-- TEST: python -B mechanism/out/T353_table/test_entry_run.py runs this file against a stand-in for the autopilot (sitl/lua_test_entry.lua). Run it after every change, then fly.
-- Changed after the reviews T-422 and T-423 (docs/audits/2026-12-25-T422-entry-script-review.md, -T423-entry-fix-check.md): position 3 stayed CRUISE in QLAND and QRTL after a flight, one click from a transition at hover thrust; the thrust is lowered RAISE_MS after the nose starts down and not a fixed time after the switch (a pause of 0.1 s in the script would have given a nose-down phase at hover thrust).
local UPDATE_MS = 20
local QSTAB, FBWA, CRUISE, QHOVER, QLOITER, QLAND = 17, 5, 7, 18, 19, 20
local CIRCLE, RTL, LALT = 1, 11, 25      -- the modes a failsafe chooses in forward flight
local SLOT, SLOT2 = "FLTMODE3", "FLTMODE2"
local CH      = param:get("FLTMODE_CH") or 6
local GAIN    = 1.51    -- throttle for 1.37 x weight / hover throttle (the middle of the clean window 1.30 to 1.44). CALC 1.503 to 1.522 over 1.85 to 2.02 kg and 15.65 to 16.6 V, entry_factor.py (thrust curve 0.55, 17 deg lean of the motors); from the thrust stand (TP-1) once it is measured
local LEAD_MS  = 1000   -- straight up before the nose comes down; 0 = none
local RAISE_MS = 100
local NOSE    = 21      -- deg
local LONG_MS = 8000
local V_MIN   = 15.45   -- V, the autopilot's own estimate at rest. It reads 0.14 V less than the pack has (simulated: 15.31 at 15.45, 16.27 at 16.4), so this is a pack of 15.6 V: motor output stays under 0.85 in the climb
local H_MIN   = 30      -- m over home; the flight card enters at 35 m
local TYP     = 0.92    -- normal reading here / Q_M_THST_HOVER. The parameter belongs to a used pack (14.92 V at rest), the reading to a pack over 15.45 V (0.919 to 0.922 simulated at 1.85 to 2.02 kg); from the log of the first hover flight
local BAND    = 0.12    -- the reading may differ this much from that: more is a wrong parameter, a sick motor or a wrong mass. The entry thrust itself comes from the reading only
local VZ_MAX, GS_MAX, SETTLE_MS, STEADY_MS, TAU = 0.4, 1.5, 2000, 8000, 2.0      -- m/s, m/s, ms, ms, s: what counts as a steady hover; the first SETTLE_MS of it are not read (the throttle is still low after a climb), READY after STEADY_MS; filter of the reading
local LAND_MS = 1000    -- position 2 is the landing after this long in a hover mode
local LOST_MS = 10000   -- READY ends this long after the last reading
local SOFT, SOFT_V, SOFT_V2, SOFT_2 = "Q_TAILSIT_ANG_VT", 75, 60, 2000      -- early break-off: the wing goes on pulling the nose up to 75 deg, or for (75 - nose at the switch) / 30 x 1.5 s, instead of 32 deg: 3.7 s at the most instead of 1.7 s. Later than SOFT_2 (ms) after CRUISE the nose is up and the speed higher: 60 deg, 2.6 s (T-426)
local SOFT_MS, SOFT_OFF, SOFT_UP = 4000, 5000, 80      -- acts only when the hover is chosen within SOFT_MS (ms) of CRUISE; the value goes back at SOFT_UP deg nose-up or after SOFT_OFF (ms)
local SOFT_0  = 32      -- the A.param value, written out, not read: a script killed during a break-off would leave 75 behind, and a restart would take that for the normal value (T-431 F1)
local HOV     = param:get("Q_M_THST_HOVER") or 0      -- the A.param value, read once at the start
local EXPO    = param:get("Q_THROTTLE_EXPO") or 0.2
local STALL   = param:get("SCR_USER2") == 1      -- stall test: position 2 is FBWA in forward flight until the next reboot
local hover0 = nil      -- time since when the aircraft is in a hover mode and no entry runs
local cr, soft = nil, nil      -- cr: time of the change to CRUISE, soft: time of an early break-off
local hov, since, calm, was, t0, raised, slot, slot2, why, kind, now_in = nil, nil, nil, nil, nil, nil, nil, nil, "", nil, nil      -- calm: last reading, t0: time of the switch, raised: time of the raise, then of the nose-down command, now_in: the mode this script has set

local function say(l, s) gcs:send_text(l, "entry.lua: " .. s) end
local function set_slot(m) if slot ~= m and param:set(SLOT, m) then slot = m end end
local function set_slot2(m) if slot2 ~= m and param:set(SLOT2, m) then slot2 = m end end
local function vtol(m) return m and m >= 17 and m <= 23 end      -- the hover modes, QLAND (20) and QRTL (21) too
local function soft_off() if soft then param:set(SOFT, SOFT_0) end; soft = nil; cr = nil end
local function soft_step(m, now)      -- the pilot goes back to the hover while the nose is still going down
  if soft then if now - soft >= SOFT_OFF or math.deg(ahrs:get_pitch_rad()) > SOFT_UP then soft_off() end
  elseif cr and now - cr >= SOFT_MS then cr = nil
  elseif cr and vtol(m) and param:set(SOFT, now - cr < SOFT_2 and SOFT_V or SOFT_V2) then soft = now; say(5, "early break-off") end
end
local function restore() param:set("Q_M_THST_HOVER", HOV); param:set("Q_THROTTLE_EXPO", EXPO); raised = nil end
local function lower() if raised then restore() end end
local function stop() t0 = nil; lower(); set_slot(QLOITER) end      -- the next entry needs a new steady hover and a new reading

local function third() local p = rc:get_pwm(CH); return p and p > 1360 and p <= 1490 end      -- the switch is in its third position (QSTABILIZE is also its first)

local function measure(now)
  local vel, p = ahrs:get_velocity_NED(), ahrs:get_relative_position_D_home()
  local steady = vel and math.abs(vel:z()) < VZ_MAX and math.sqrt(vel:x()^2 + vel:y()^2) < GS_MAX
  local r = slot == QSTAB      -- READY is given: small dead bands from here on, and a gust does not take it away
  if steady then
    local x = motors:get_throttle() * math.sin(ahrs:get_pitch_rad())
    if not since then since = now; if slot ~= QSTAB then hov = nil end end      -- a new hover is a new reading: the one from the ground was kept until 2026-12-25 and gave 3.4 % too little thrust in the moment of READY (T421_early_*)
    if now - since >= SETTLE_MS then calm = now; hov = hov and hov + (x - hov) * (UPDATE_MS * 0.001) / TAU or x end
  else since = nil end
  local v, w, k = battery:voltage_resting_estimate(0) or 0, "", 0      -- k: kind of reason, so that a message comes once per change and not with every digit
  if not (since and now - since >= STEADY_MS) then w = r and calm and now - calm < LOST_MS and "" or "not steady"; k = w == "" and 0 or 1
  elseif math.abs(hov / (TYP * HOV) - 1) > BAND + (r and 0.01 or 0) then w = string.format("hover throttle %.3f not %.3f", hov, TYP * HOV); k = 2 end
  if v < V_MIN - (r and 0.1 or 0) then w = string.format("pack %.2f V", v); k = 3 end
  if -p < H_MIN - (r and 2 or 0) then w = "too low"; k = 1 end
  if w == "" and (param:get("ARSPD_USE") or 0) == 0 then w = "airspeed tube is off"; k = 4 end      -- after the guard of landing.lua
  why = w
  if k ~= kind then local lost = kind == 0; kind = k; if k == 0 then say(5, string.format("FORWARD READY %.3f %.2f V", hov, v)) elseif k > 1 or lost then say(4, "NOT READY, " .. w) end end
  set_slot(w == "" and QSTAB or QLOITER)
end

local function step()
  local m, now = vehicle:get_mode(), millis():tofloat()
  if raised and (not t0 or (now_in == FBWA and now - raised >= RAISE_MS)) then lower() end
  if not arming:is_armed() then soft_off(); hov = nil; since = nil; kind = nil; t0 = nil; was = m; set_slot(QLOITER); set_slot2(FBWA); return end
  if t0 then
    if m ~= now_in then stop()                                                      -- somebody else took over: the pilot (a hover mode), a failsafe, or the ground station
      if m == FBWA or m == CRUISE or (now_in == FBWA and (m == CIRCLE or m == RTL or m == LALT)) then vehicle:set_mode(QLOITER); say(2, "forward mode too early, hover"); m = QLOITER end
    elseif not third() then stop(); vehicle:set_mode(QLOITER); say(4, "switch left position 3, hover"); m = QLOITER      -- the mode of the new position follows 0.2 s later (position 1 is QSTABILIZE too)
    elseif m == QSTAB then if now - t0 >= LEAD_MS then vehicle:set_mode(FBWA); now_in = FBWA; raised = now; m = FBWA end
    elseif math.deg(ahrs:get_pitch_rad()) < NOSE then t0 = nil; lower(); vehicle:set_mode(CRUISE); set_slot(CRUISE); m = CRUISE; cr = now
    elseif now - t0 > LONG_MS then stop(); vehicle:set_mode(QLOITER); say(2, "TOO LONG, hover") end
  elseif m == QSTAB and slot == QSTAB and hov and (was == QHOVER or was == QLOITER) and third() then
    param:set("Q_THROTTLE_EXPO", 1); param:set("Q_M_THST_HOVER", math.min(GAIN * hov, 0.65)); raised = now; t0 = now; now_in = QSTAB; kind = nil
    say(5, string.format("entry %.3f", GAIN * hov))
  elseif (m == CRUISE or m == FBWA) and vtol(was) then vehicle:set_mode(QLOITER); say(2, "NO ENTRY, " .. why); m = QLOITER
  elseif m == QHOVER or m == QLOITER then measure(now) end
  if m ~= QHOVER and m ~= QLOITER then since = nil; if not t0 and (slot == QSTAB or vtol(m)) then set_slot(QLOITER) end end
  hover0 = not t0 and vtol(m) and (hover0 or now) or nil
  if STALL and slot2 == FBWA and was == FBWA and m ~= FBWA then STALL = false end      -- one stall per start: after it position 2 is the hover again
  set_slot2(STALL and not t0 and not vtol(m) and FBWA or hover0 and now - hover0 >= LAND_MS and QLAND or QLOITER)
  soft_step(m, now)
  was = m
end
local function update()
  local ok, err = pcall(step)
  if ok then return update, UPDATE_MS end
  restore(); soft_off(); param:set(SLOT, QLOITER); param:set(SLOT2, QLOITER); if t0 then vehicle:set_mode(QLOITER) end      -- stopped in the middle of an entry: back to the hover
  gcs:send_text(2, "entry.lua STOPPED: " .. string.sub(tostring(err), 1, 30))
end
if HOV < 0.2 or HOV > 0.45 then gcs:send_text(2, "entry.lua: hover throttle out of range, no forward flight"); return end
local left = param:get(SOFT)
if left and left ~= SOFT_0 then param:set(SOFT, SOFT_0); gcs:send_text(2, string.format("entry.lua: ANG_VT was %.0f, now %d", left, SOFT_0)) end
if STALL then param:set_and_save("SCR_USER2", 0); gcs:send_text(2, "entry.lua: position 2 is FBWA, stall test") end
gcs:send_text(6, "entry.lua loaded")
return update()
