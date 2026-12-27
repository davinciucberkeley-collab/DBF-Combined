-- Stand-in tests of the fourth trial script landing_t452.lua, part 7: GPS and radio both lost (T-452, AM-472). The cases of lua_test_landing_t450.lua, changed where the script has a new rule: (a) the pilot gets the aircraft back only with a stick away from the middle; (b) 7 s without sinking instead of 10, and they count from the last forward flight, a hover sinks at once; (c) after the first time there is no waiting of 2 s; (d) a radio that comes and goes counts as lost by the sum of its gaps; (e) a height that stands still to the last digit proves no ground. usage: texlua lua_test_landing_t452.lua <trial script> <landing.lua>
-- The radio check of the autopilot in the stand-in is that of radio.cpp / RC_Channel_Plane.cpp, 4.7.3: "good" for 1.0 s (RC_FS_TIMEOUT) after the last frame, one frame is enough for it, after a loss good again at the third good pass.
-- The second script is the settled one: 400 random histories without a double loss of 2 s must give the same parameters, modes and messages.
local NEW, OLD = arg[1], arg[2]
local fails, cases = 0, 0
local function check(name, ok) cases = cases + 1; if not ok then fails = fails + 1; print("FAIL " .. name); if os.getenv("QUIT") then print("1 cases, stopped at the first fault"); os.exit(1) end end end      -- QUIT: for lua_mutants_t452.py
local A = { Q_M_THST_HOVER = 0.343, SCR_USER1 = 0, ARSPD_USE = 1, Q_RTL_MODE = 2, Q_OPTIONS = 262400, Q_WP_SPD = 5, Q_RTL_ALT = 50, FENCE_ACTION = 1, Q_WVANE_ENABLE = 0, Q_P_ANGLE_MAX = 0 }
local function vec(x, y, z) return { x = function() return x end, y = function() return y end, z = function() return z end, length = function() return math.sqrt(x * x + y * y + z * z) end } end
local function num(v) return { tofloat = function() return v end } end
-- one flight: S holds the state the script reads, log what it writes
local function start(file, init)
  local S = { t = 5000, mode = 19, armed = true, refuse_off = false, h = 20, vn = 0, ve = 0, vd = 0, thr = 0.34, eas = 0, pitch = 80, n = 0, e = 0, fix = 4, age = 100, radio = true, refuse = false, sensors = 1, pwm = { 1500, 1500, 1500, 1500 } }; if init then init(S) end
  local P, log = {}, {}; for k, v in pairs(A) do P[k] = v end
  local E = setmetatable({}, { __index = _G })
  E.millis = function() return num(S.t) end
  E.param = { get = function(_, k) return P[k] end, set = function(_, k, v) P[k] = v; log[#log + 1] = k .. "=" .. v; return true end, set_and_save = function(_, k, v) P[k] = v; return true end }
  E.gcs = { send_text = function(_, s, m) log[#log + 1] = s .. ":" .. m; assert(#m <= 50, "message too long: " .. m) end }
  E.vehicle = { get_mode = function() return S.mode end, set_mode = function(_, m) if S.refuse then return false end; S.mode = m; log[#log + 1] = "mode " .. m; return true end, set_land_descent_rate = function(_, v) log[#log + 1] = "descent " .. v; return true end }
  E.arming = { is_armed = function() return S.armed end, disarm = function() log[#log + 1] = "DISARM"; if S.refuse_off then return false end; S.armed = false; S.t_off = S.t; return true end }
  E.motors = { get_throttle = function() return S.thr end }
  -- S.radio: frames arrive. what the script is told: radio.cpp rc_failsafe_active and the counter of control_failsafe, 50 passes a second
  local told, last_frame, counter, fs = true, S.radio and S.t or -1e9, 0, false
  local function radio()
    if S.radio then last_frame = S.t end
    local bad = S.t - last_frame > 1000
    if bad then counter = math.min(counter + 1, 10); if counter == 10 then fs = true end
    elseif counter > 0 then counter = math.min(counter - 1, 3); if counter == 0 then fs = false end end
    told = not bad and not fs and counter == 0
  end
  E.rc = { has_valid_input = function() return told end, get_pwm = function(_, c) return S.pwm[c] end }
  E.gps = { status = function(_, i) assert(i >= 0 and i <= S.sensors); return S.fix end, last_message_time_ms = function(_, i) assert(i >= 0 and i <= S.sensors); return num(S.t - S.age) end, num_sensors = function() return S.sensors end }
  E.ahrs = { get_relative_position_D_home = function() if not S.frozen then S.read = S.h + (S.nz or 0) + S.t // 20 % 2 * 0.004 end; return -S.read end      -- a real barometer never gives the same number twice (E); S.frozen: it does
    , get_velocity_NED = function() if S.fix < 3 then return nil end; return vec(S.vn, S.ve, S.vd) end, groundspeed_vector = function() return vec(S.vn, S.ve, 0) end, airspeed_EAS = function() return S.eas end,
    get_pitch_rad = function() return math.rad(S.pitch) end, get_location = function() return {} end, get_relative_position_NED_home = function() return vec(S.n, S.e, -S.h) end }
  local f = assert(loadfile(file, "t", E)); local up = f()
  S.run = function(ms, each) local stop = S.t + ms; while S.t < stop do if each then each(S) end; radio(); up = up() or up; S.t = S.t + 20 end end
  S.P, S.log = P, log
  S.clear = function() for k in pairs(log) do log[k] = nil end end
  S.said = function(s) local n = 0; for _, l in ipairs(log) do if l:find(s, 1, true) then n = n + 1 end end; return n end
  return S
end
local function gps0(S) S.fix = 0; S.age = 5000 end
local function gps1(S) S.fix = 4; S.age = 100 end
local function fly(m) return function(S) S.mode = m; S.vn = 18; S.eas = 18; S.pitch = 5; S.h = 50 end end
local function both(S) gps0(S); S.radio = false end
local function hands(S) S.pwm = { 1500, 1500, 1230 } end      -- the pilot works the sticks: throttle for 0.5 m/s down
-- a simple aircraft: sinks at the rate the script asks for (0 when it asks for nothing), lands at S.ground, throttle low on the ground
local function plant(S) return function()
  S.n0 = S.n0 or 0; for i = S.n0 + 1, #S.log do local r = S.log[i]:match("^descent (%S+)"); if r then S.rate = tonumber(r) end end; S.n0 = #S.log
  if S.h > S.ground then S.h = math.max(S.ground, S.h - (S.mode == 20 and S.rate or 0) * 0.02); S.thr = 0.34 else S.t_touch = S.t_touch or S.t; S.thr = 0.05 end
end end

-- 1 both lost: nothing for 1 s (GPS flag) + 2 s, then QLAND, level, wind turning off, fence quiet, said once
for _, m in ipairs({ 1, 5, 7, 11, 12, 25, 18, 19, 20, 21 }) do
  local S = start(NEW, m < 17 and fly(m) or m == 25 and fly(m) or nil); S.mode = m; S.h = 50; S.run(3000); both(S); S.run(2900); local want0 = m
  check("mode " .. m .. ": kept for 2.9 s", S.mode == want0); S.run(300)
  check("mode " .. m .. ": QLAND after 3.2 s", S.mode == 20); check("mode " .. m .. ": level", S.P.Q_P_ANGLE_MAX == 0.1); check("mode " .. m .. ": no wind turning", S.P.Q_WVANE_ENABLE == 0); check("mode " .. m .. ": fence quiet", S.P.FENCE_ACTION == 0)
  S.run(5000); check("mode " .. m .. ": said once", S.said("GPS+RADIO LOST") == 1); check("mode " .. m .. ": script alive", S.said("STOPPED") == 0)
end
-- 2 no sinking and no climb for 7 s, then 2.0 m/s, from 10 m over home 1.0 m/s; never a stop of the motors in the air
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(3100); S.clear(); S.run(6500); check("stop: asks for 0", S.said("descent 0") > 320); check("stop: nothing else", S.said("descent 2") + S.said("descent 1") + S.said("descent -") == 0)
  S.run(600); S.clear(); S.run(1000); check("then 2.0", S.said("descent 2") >= 49 and S.said("descent 0") == 0); S.h = 9.9; S.clear(); S.run(500); check("low: 1.0", S.said("descent 1") >= 24 and S.said("descent 2") == 0); check("no motor stop in the air", S.said("DISARM") == 0) end
-- 3 the autopilot's estimate check throws it out of QLAND: back at once
do local S = start(NEW, fly(11)); S.run(2000); both(S); S.run(4000); S.mode = 18; S.run(60); check("QHOVER by the autopilot: back to QLAND", S.mode == 20); S.mode = 21; S.run(60); check("QRTL: back to QLAND", S.mode == 20) end
-- 4 only one of the two: as the settled script
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(20000); check("only GPS: QHOVER", S.mode == 18 and S.said("GPS+RADIO") == 0 and S.P.Q_P_ANGLE_MAX == 0) end
do local S = start(NEW, fly(11)); S.run(2000); S.radio = false; S.run(20000); check("only radio: RTL kept", S.mode == 11 and S.said("GPS+RADIO") == 0) end
-- 5 a short gap of the radio while the pilot lands by hand
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(8000); S.radio = false; S.run(1800); S.radio = true; S.run(1000); S.radio = false; S.run(1800); S.radio = true; S.run(3000); check("two gaps of 1.8 s: no trip", S.mode == 18 and S.said("GPS+RADIO") == 0) end
-- 6 radio back in the descent: the pilot has it
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.radio = true; hands(S); S.clear(); S.run(1900); check("radio back for 1.9 s: goes on", S.mode == 20 and S.P.Q_P_ANGLE_MAX == 0.1); check("and no change of the mode in between", S.said("mode 18") + S.said("mode 20") == 0); S.run(300); S.clear(); S.run(2000); check("radio back: QHOVER", S.mode == 18); check("radio back: no lean cap", S.P.Q_P_ANGLE_MAX == 0); check("radio back: no sink command", S.said("descent") == 0); S.h = 0.2; S.thr = 0.1; S.run(5000); check("radio back: script stops no motor", S.said("DISARM") == 0) end
-- 6a the radio is back but nobody touches a stick: it goes on, lands, and the script stops the motors. Every stick alone gives it back; 50 us beside the middle does not
do local S = start(NEW, fly(7)); S.ground = 0; S.run(2000); S.h = 53; both(S); local p = plant(S); S.run(15000, p); S.radio = true; S.clear(); S.n0 = 0; S.run(36000, p); check("radio back, sticks in the middle: never QHOVER", S.said("mode 18") == 0); check("and lands with the motors off", S.t_touch and S.said("DISARM") == 1 and S.t_off - S.t_touch < 3000) end
for c = 1, 4 do for _, x in ipairs({ -400, -70, -50, 50, 70, 400 }) do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.radio = true; S.pwm[c] = 1500 + x; S.run(2300); check(string.format("stick %d at %+d us: %s", c, x, math.abs(x) > 60 and "the pilot has it" or "goes on"), S.mode == (math.abs(x) > 60 and 18 or 20)) end end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.radio = true; S.run(8000); check("8 s of radio, sticks in the middle: still QLAND", S.mode == 20); hands(S); S.run(60); check("first move of a stick: the pilot has it at once", S.mode == 18) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.radio = true; S.pwm = {}; S.run(3000); check("no channel values: goes on, script alive", S.mode == 20 and S.said("STOPPED") == 0) end
-- 6b contacts of the radio again and again do not hold it up (T-445 F10, T-451 F4 and F5). 53 m: 7 s + 21.5 s + 10 s = 38.5 s without a contact. Sticks in the middle: no contact costs anything. Pilot at the sticks: he has it from the third second of a contact until 1 s after its last frame
for _, c in ipairs({ { 20, 11000 }, { 20, 3000 }, { 20, 1200 }, { 20, 980 }, { 800, 3000 }, { 1100, 2800 }, { 1500, 2000 }, { 3000, 3000 } }) do for _, moved in ipairs({ false, true }) do
  local S = start(NEW, fly(7)); S.ground = 0; S.run(2000); S.h = 53; both(S); S.run(3100); local p, t1 = plant(S), S.t; if moved then hands(S) end
  for _ = 1, 400 do if not S.armed or S.t - t1 > 90000 then break end; S.radio = false; S.run(c[2], p); S.radio = true; S.run(c[1], p) end
  local name, took = string.format("radio for %d ms every %d ms, sticks %s: ", c[1], c[1] + c[2], moved and "moved" or "in the middle"), S.t_touch and (S.t_touch - t1) / 1000 or 999
  if moved and c[2] == 980 then check(name .. "a radio that the autopilot calls good without end, the pilot has it and can bring it down (not a gap of the script)", S.mode == 18)
  else local most = not moved and 39.5 or c[1] == 3000 and 61 or c[1] == 1500 and 51 or 41; check(name .. string.format("down after %.1f s, line %.1f", took, most), took < most and S.said("DISARM") == 1); check(name .. "messages " .. S.said("GPS+RADIO LOST"), S.said("GPS+RADIO LOST") == 1) end
end end
-- 6b1 one contact, what it costs
for _, c in ipairs({ { 1000, 0, 0 }, { 1500, 0, 0.7 }, { 3000, 0, 2.2 } }) do for _, moved in ipairs({ false, true }) do
  local S = start(NEW, fly(7)); S.ground = 0; S.run(2000); S.h = 53; both(S); local p = plant(S); S.run(21100, p); local h0 = S.h; if moved then hands(S) end; S.radio = true; S.run(c[1], p); S.radio = false; S.run(6000, p); local lost = (c[1] + 6000) / 1000 - (h0 - S.h) / 2; local most = moved and c[3] or 0
  check(string.format("one contact of %d ms, sticks %s: costs %.1f s, line %.1f", c[1], moved and "moved" or "in the middle", lost, most), lost >= -0.05 and lost <= most + 0.1); if moved then print(string.format("one contact of %d ms with moved sticks costs %.1f s", c[1], lost)) end
end end
-- 6b3 a radio that comes and goes from the start on, never gone for 3 s at once: it counts as lost by the sum of its gaps. One or two gaps while the pilot lands by hand do not (case 5)
for _, c in ipairs({ { 20, 2900, 9 }, { 200, 2900, 12 }, { 20, 2000, 9 }, { 20, 1380, 9 }, { 20, 1180, 13 }, { 20, 1080, 20 }, { 2500, 2300, 16 } }) do      -- one frame every 1.1 to 1.4 s, T-453 P3; the last: good radio takes off half of its time, not all
  local S = start(NEW, fly(7)); S.run(2000); gps0(S); hands(S); local t1 = S.t; for _ = 1, 60 do if S.said("GPS+RADIO LOST") > 0 or S.t - t1 > 40000 then break end; S.radio = false; S.run(c[2]); S.radio = true; S.run(c[1]) end
  check(string.format("from the start %d ms every %d ms: acts after %.1f s", c[1], c[1] + c[2], (S.t - t1) / 1000), S.said("GPS+RADIO LOST") > 0 and S.t - t1 < c[3] * 1000)
end
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); hands(S); S.run(3000); for _ = 1, 10 do S.radio = false; S.run(1500); S.radio = true; S.run(3000) end; check("ten gaps of 1.5 s with 3 s between: the pilot keeps it", S.mode == 18 and S.said("GPS+RADIO") == 0) end
-- 6b2 one contact on the way down, as in the two flights of T-450: it never leaves QLAND, asks for 2.0 m/s all the time, says it once; with the pilot's switch moved to QHOVER meanwhile (the autopilot obeys 0.2 s after the first frame) it is back in the next pass
for _, len in ipairs({ 100, 300, 500, 700, 900, 1000 }) do for _, moved in ipairs({ false, true }) do
  local S = start(NEW, fly(7)); S.ground = 0; S.run(2000); S.h = 53; both(S); local p = plant(S); S.run(3100, p); S.run(18000, p); S.clear(); S.n0 = 0; local h0, out = S.h, 0
  S.radio = true; S.run(math.min(len, 200), p); if moved and len > 200 then S.mode = 18 end; S.run(math.max(len - 200, 0), function(S) if S.mode ~= 20 then out = out + 1 end; p() end); S.radio = false; S.run(3000, function(S) if S.mode ~= 20 then out = out + 1 end; p() end)
  local name = string.format("one contact of %d ms%s: ", len, moved and ", switch moved" or ""); check(name .. "stays in QLAND, " .. out .. " passes in another mode", out <= 1); check(name .. "goes on sinking", math.abs(h0 - S.h - 2.0 * (len + 3000) / 1000) < 0.15); check(name .. "no second message", S.said("GPS+RADIO LOST") == 0)
end end
-- 6c the pilot had it, then the radio goes again: it goes on down at once, no second waiting, no second stop of 7 s
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.radio = true; hands(S); S.run(5000); check("5 s of radio: the pilot has it", S.mode == 18); S.radio = false; S.run(980); check("again: his for the 1.0 s of the autopilot", S.mode == 18); S.clear(); S.run(1000); check("again: sinks at once", S.mode == 20 and S.said("descent 2") > 30 and S.said("descent 0") == 0) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(4000); S.radio = true; hands(S); S.run(40000); check("40 s of radio: the pilot has it", S.mode == 18); S.radio = false; S.run(980); S.clear(); S.run(200); check("then it goes: at once again, also after 40 s", S.mode == 20) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(5000); S.radio = true; hands(S); S.run(1500); S.radio = false; S.run(2100); S.clear(); S.run(1000); check("radio for 1.5 s in the stop: the 7 s count from the forward flight", S.said("descent 0") > 30); S.run(3000); S.clear(); S.run(500); check("and end", S.said("descent 2") > 20) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(3100); check("acts", S.mode == 20); S.run(4000); gps1(S); S.run(10500); check("GPS back", S.said("GPS back") == 1); S.vn = 0; both(S); S.run(2900); check("a new double loss after the GPS was back: waits the 2 s again", S.said("GPS+RADIO LOST") == 1); S.run(300); check("then acts", S.said("GPS+RADIO LOST") == 2) end
-- 6d out of a hover it sinks at once; 7 s without sinking only after forward flight, counted from its end
local function rates(S, ms) S.clear(); S.run(ms); return S.said("descent 0"), S.said("descent 2"), S.said("descent 1") end
for _, m in ipairs({ 17, 18, 19, 20 }) do local S = start(NEW); S.mode = m; S.h = 45; S.run(12000); both(S); local z, d = rates(S, 3500); check("hover, mode " .. m .. ": sinks at once", S.mode == 20 and z == 0 and d > 15) end
do local S = start(NEW); S.mode = 18; S.h = 45; S.run(12000); S.mode = 21; S.run(5000); both(S); local z, d = rates(S, 3500); check("on the way home as a hover (QRTL): sinks at once", z == 0 and d > 15) end
do local S = start(NEW, fly(11)); S.run(12000); S.mode = 21; S.run(12000); both(S); local z, d = rates(S, 3500); check("QRTL out of forward flight, it may still fly forward: first the stop", z > 15 and d == 0) end
for _, m in ipairs({ 1, 5, 7, 11, 25 }) do local S = start(NEW, fly(m)); S.run(12000); both(S); S.run(3100); local z, d = rates(S, 6500); check("forward, mode " .. m .. ": 7 s without sinking", z > 310 and d == 0) end
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(3000); S.radio = false; S.run(3100); check("GPS first, radio 3 s later: acts", S.mode == 20 and S.said("GPS+RADIO") == 1); S.run(1500); local z = rates(S, 200); check("6.6 s after the end of the forward flight: not yet", z > 5); S.run(500); local _, d = rates(S, 500); check("... it sinks", d > 20) end
do local S = start(NEW, fly(25)); S.run(5000); S.mode = 20; S.vn = 10; S.run(3000); both(S); S.run(3100); local z = rates(S, 500); check("automatic landing 6 s after forward flight: the rest of the 7 s", z > 20); S.run(500); local _, d = rates(S, 500); check("and then down", d > 20) end
do local S = start(NEW); S.mode = 18; S.h = 45; S.run(12000); gps0(S); S.run(3000); S.mode = 5; S.run(100); S.mode = 18; S.run(1000); S.radio = false; S.run(3100); local z, d = rates(S, 500); check("switch bumped to a forward mode for 0.1 s: no stop of 7 s", z == 0 and d > 20) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.mode = 11; S.run(40); S.mode = 25; S.run(40); local z, d = rates(S, 1000); check("another failsafe changes the mode on the way down: no second stop", S.mode == 20 and z == 0 and d > 45) end
do local S = start(NEW, function(S) S.mode = 19; S.vn = 15; S.h = 50 end); S.run(100); both(S); S.run(3100); local z = rates(S, 3000); check("script restarted in the air, just out of forward flight: first the stop", z > 140) end
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(3000); S.radio = false; S.t = S.t + 5000; S.run(1000); check("the script had no time for 5 s: that is not 5 s without a radio", S.said("GPS+RADIO LOST") == 0) end
-- 6e landed by hand after the GPS loss, motors still turning, then the radio goes (T-447): motors off within 5 s of the last frame; with a throttle that carries: no motor stop
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); hands(S); S.run(20000); S.h = 0.2; S.thr = 0.08; S.run(3000); check("on the ground by hand: the script stops nothing", S.said("DISARM") == 0); S.radio = false; local t1 = S.t; S.run(9000); check(string.format("radio gone: motors off %.1f s after the last frame", ((S.t_off or 1e9) - t1) / 1000), S.t_off and S.t_off - t1 < 5000) end
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); hands(S); S.run(20000); S.h = 3; S.thr = 0.33; S.run(3000); S.radio = false; S.run(9000, function(S) S.h = math.max(1, S.h - 0.02) end); check("hand landing at 3 m, motors carry: no motor stop", S.said("DISARM") == 0) end
-- 7 GPS back for 10 s in the descent: the automatic landing as today
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.vn = 0; gps1(S); S.run(9000); check("GPS 9 s back: goes on", S.P.Q_P_ANGLE_MAX == 0.1); S.run(1300); S.clear(); S.run(6000); check("GPS back: QLAND as today", S.mode == 20 and S.P.Q_P_ANGLE_MAX == 0 and S.P.Q_WVANE_ENABLE == 3 and S.said("descent") == 0); S.h = 0.3; S.thr = 0.1; S.run(6000); check("GPS back: ground cap, no motor stop", S.P.Q_P_ANGLE_MAX == 3 and S.said("DISARM") == 0) end
-- 8 the touch: motors off 1.4 to 3.0 s after it, for ground at home, 3 m lower and 6 m higher
for _, g in ipairs({ 0, -3, 6 }) do local S = start(NEW, fly(7)); S.ground = g; S.run(2000); both(S); S.run(60000, plant(S)); check("ground " .. g .. ": reached", S.t_touch ~= nil); local w = S.t_off and S.t_touch and S.t_off - S.t_touch or -1; check("ground " .. g .. ": motors off, " .. w .. " ms after the touch", w >= 1400 and w <= 3000) end
do local S = start(NEW, fly(7)); S.ground = 12; S.run(2000); both(S); S.run(60000, plant(S)); check("ground 12 m over home: no motor stop (known gap)", S.said("DISARM") == 0) end
-- 8b the touch as in the two flights of T-444: barometer noise of +-0.2 m, the throttle falls 1.2 or 2.6 s after the touch only (T-445 F12). Line 5 s
local function noisy(S, late) local p = plant(S); return function() p(); if S.t % 40 < 20 then S.nz = (math.random() - 0.5) * 0.4 end; if S.t_touch and S.t - S.t_touch < late then S.thr = 0.28 end end end
for _, late in ipairs({ 1200, 2600 }) do local worst, n = 0, 0
  for seed = 1, 60 do math.randomseed(seed); local S = start(NEW, fly(7)); S.ground = 0; S.run(2000); both(S); S.run(50000, noisy(S, late)); local w = S.t_off and S.t_touch and S.t_off - S.t_touch or 99999; if S.t_off and (not S.t_touch or w < 0) then w = 88888 end; worst = math.max(worst, w); if w > 5000 then n = n + 1 end end
  check(string.format("noise, throttle falls %d ms after the touch: %d of 60 over 5 s, latest %.1f s", late, n, worst / 1000), n == 0); print(string.format("noise, throttle falls after %d ms: motors off %.1f s after the touch at the latest", late, worst / 1000)) end
do local n = 0; for seed = 1, 200 do math.randomseed(seed); local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 9.9; S.thr = 0.19; S.run(9500, function(S) S.h = S.h - 0.02; if S.t % 40 < 20 then S.nz = (math.random() - 0.5) * 0.4 end end); n = n + S.said("DISARM") end; check("noise, sinks at 1.0 m/s with low throttle: no motor stop in 200 descents", n == 0) end
do local n = 0; for seed = 1, 100 do math.randomseed(seed); local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 9.9; S.thr = 0.19; S.run(9500, function(S) S.h = S.h - 0.01; if S.t % 40 < 20 then S.nz = (math.random() - 0.5) * 0.4 end end); n = n + S.said("DISARM") end; check("noise, sinks at 0.5 m/s only: no motor stop in 100 descents", n == 0) end
-- 9 no motor stop in the air
local function low(name, f) local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 9; S.thr = 0.34; S.run(5000); f(S); check(name, S.said("DISARM") == 0) end
low("sinks at 1.0 with hover throttle", function(S) S.thr = 0.34; S.run(8000, function(S) S.h = S.h - 0.02 end) end)
low("height stands still, motors carry", function(S) S.thr = 0.33; S.run(8000) end)
low("throttle low, falls 1 m/s", function(S) S.thr = 0.1; S.run(8000, function(S) S.h = S.h - 0.02 end) end)
low("throttle low, climbs in a gust", function(S) S.thr = 0.1; S.run(8000, function(S) S.h = math.min(9.9, S.h + 0.01) ; if S.h >= 9.9 then S.h = 5 end end) end)
low("throttle low for 1.4 s only", function(S) for _ = 1, 6 do S.thr = 0.1; S.run(1400); S.thr = 0.3; S.run(100) end end)
low("throttle low, a gust turns 1 m/s down into 1 m/s up within 2 s", function(S) S.thr = 0.1; local v = -1; S.run(4000, function(S) v = math.min(1, v + 0.02); S.h = S.h + v * 0.02 end) end)
-- limit of the touch test, worst phase (review T-447, F4): standing start +-0.24 m every 2 s, +-0.62 m every 4 s; out of the sinking at 1.0 m/s +-0.32 m every 2 s, +-0.88 m every 4 s. Smaller bobs with a low throttle cannot be told from the ground
for k = 0, 7 do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 9.9; S.thr = 0.34; S.run(3000, function(S) S.h = S.h - 0.02 end); S.thr = 0.1; local h0, n = S.h, 0
  S.run(8000, function(S) n = n + 1; S.h = h0 + 0.4 * (math.sin(math.pi * (n * 0.02 + k / 4)) - math.sin(math.pi * k / 4)) end); check("out of the sinking, bobs by 0.40 m every 2 s, phase " .. k, S.said("DISARM") == 0) end
for k = 0, 7 do low("throttle low, bobs by 0.25 m every 2 s, phase " .. k, function(S) S.thr = 0.1; local n = 0; S.run(8000, function(S) n = n + 1; S.h = 9 + 0.25 * (math.sin(math.pi * (n * 0.02 + k / 4)) - math.sin(math.pi * k / 4)) end) end) end
low("throttle low, sinks at 0.25 m/s", function(S) S.thr = 0.1; S.run(8000, function(S) S.h = S.h - 0.005 end) end)
-- a height that stands still to the last digit is a dead sensor and no ground (T-447): no motor stop, also not in the moment it lives again; on the ground with a living sensor as before
low("height frozen in the air, throttle low", function(S) S.frozen = true; S.thr = 0.1; S.run(8000, function(S) S.h = S.h - 0.02 end) end)
for _, sunk in ipairs({ 0.05, 0.15, 0.3, 1, 3 }) do low("frozen for 3 s, then it lives again " .. sunk .. " m lower, still sinking", function(S) S.frozen = true; S.thr = 0.1; S.run(3000); S.frozen = false; S.h = S.h - sunk; S.run(4000, function(S) S.h = S.h - 0.02 end) end) end
do local S = start(NEW, fly(7)); S.ground = 0; S.run(2000); both(S); local p = plant(S); S.run(60000, function(S) p(); S.frozen = S.t % 220 ~= 0 end); check("height renewed only 4.5 times a second: motors off after the touch", S.t_touch and S.t_off and S.t_off - S.t_touch < 3000) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(4000); S.h = 5; S.thr = 0.05; S.run(6500); check("no motor stop in the 7 s of stopping", S.said("DISARM") == 0) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 10.5; S.thr = 0.05; S.run(8000); check("no motor stop over 10 m", S.said("DISARM") == 0) end
do local A0 = A.Q_M_THST_HOVER; A.Q_M_THST_HOVER = 0.6; local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 0.2; S.thr = 0.05; S.run(8000); check("hover throttle out of range: no motor stop", S.said("DISARM") == 0); A.Q_M_THST_HOVER = A0 end
-- 10 on the ground in an automatic landing, on the bench, before a fix: nothing
do local S = start(NEW); S.mode = 20; S.h = 0.3; S.thr = 0.1; S.run(6000); both(S); S.run(6000); check("on the ground: as today", S.said("GPS+RADIO") == 0 and S.P.Q_P_ANGLE_MAX == 3) end
do local S = start(NEW); S.armed = false; both(S); S.run(8000); check("disarmed", S.said("GPS+RADIO") == 0) end
do local S = start(NEW, function(S) both(S) end); S.run(8000); check("armed without a fix, bench", S.said("GPS+RADIO") == 0 and S.said("DISARM") == 0) end
-- 10b only the time in which both are gone counts (T-453 P4): the radio lost and the GPS gone for a moment is not a double loss, the autopilot goes on home as with landing.lua. Once it has acted, it goes on until the GPS has been good for 10 s (case 7)
for _, gone in ipairs({ 1100, 1500, 2500 }) do for _, m in ipairs({ 11, 21, 20, 1 }) do local K = {}; for k, file in ipairs({ OLD, NEW }) do
  local S = start(file, m < 17 and fly(m) or nil); S.mode = m; S.h = 50; S.run(12000); S.radio = false; S.run(4000); S.clear(); gps0(S); S.run(gone); gps1(S); S.run(30000); K[k] = table.concat(S.log, "|") .. S.mode end
  check(string.format("radio lost, mode %d, GPS gone for %.1f s: as with landing.lua", m, gone / 1000), K[1] == K[2]) end end
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(3000); gps1(S); S.run(3000); S.radio = false; S.mode = 20; S.run(4000); check("GPS back for 3 s, then the radio goes: the automatic landing has a fix, the script is silent", S.said("GPS+RADIO") == 0); gps0(S); S.run(1900); check("the fix goes too: not before 2 s", S.said("GPS+RADIO") == 0); S.run(300); check("then it acts", S.said("GPS+RADIO") == 1) end
do local S = start(NEW, fly(11)); S.run(2000); both(S); S.run(2000); local t1 = S.t; for _ = 1, 20 do if S.said("GPS+RADIO LOST") > 0 then break end; gps1(S); S.run(3000); gps0(S); S.run(1000) end; check(string.format("no radio, a GPS that comes for 3 s and goes for 1 s: acts after %.1f s", (S.t - t1) / 1000), S.said("GPS+RADIO LOST") == 1 and S.t - t1 < 10000) end
-- 10c what the touch test has seen before the pilot or the GPS had it does not count (T-453 P10): the full 1.5 s again; an autopilot that refuses the stop is asked again; a hover throttle out of range on the low side
local function again(name, S) S.clear(); S.run(4500, function(S) if S.mode == 20 and S.said("mode 20") > 0 then S.t_act = S.t_act or S.t end end); check(name .. string.format(": motors off %.1f s after it acts again, not before 1.5 s", ((S.t_off or 1e9) - (S.t_act or 0)) / 1000), S.t_act and S.t_off and S.t_off - S.t_act >= 1480 and S.t_off - S.t_act < 2500) end
for _, x in ipairs({ 0, 20 }) do local S = start(NEW, fly(7)); S.run(2000 + x); both(S); S.run(14000); S.h = 5; S.run(2000); S.radio = true; hands(S); S.run(1000); S.thr = 0.1; S.run(1200); check("the pilot has it", S.mode == 18 and S.said("DISARM") == 0); S.run(x); S.radio = false; again("the pilot had it", S) end
for _, x in ipairs({ 0, 20 }) do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 5; gps1(S); S.run(9000); S.thr = 0.1; S.run(1100 + x); check("GPS back", S.said("GPS back") == 1 and S.said("DISARM") == 0); S.mode = 19; gps0(S); S.run(2900); again("the GPS was back", S) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 0.3; S.thr = 0.05; S.refuse_off = true; S.run(12000); local n = S.said("DISARM"); check("stop refused: asked again, " .. n .. " times in 12 s", n >= 3 and n <= 6 and S.said("NOT off") == n); S.refuse_off = false; S.run(2000); check("then off", S.t_off ~= nil) end
do local A0 = A.Q_M_THST_HOVER; A.Q_M_THST_HOVER = 0.25; local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 0.2; S.thr = 0.05; S.run(8000); check("hover throttle too low: no motor stop", S.said("DISARM") == 0); A.Q_M_THST_HOVER = A0 end
-- 11 the autopilot refuses the mode for a while
do local S = start(NEW, fly(7)); S.run(2000); S.refuse = true; both(S); S.run(5000); S.refuse = false; S.run(100); check("refused, then taken", S.mode == 20) end
-- 12 no double loss of 2 s: the same as the settled script
do
  local modes = { 1, 5, 7, 11, 17, 18, 19, 20, 20, 21, 25 }; local diff, n = 0, 0
  for seed = 1, 400 do
    local L = {}
    for k, file in ipairs({ OLD, NEW }) do
      math.randomseed(seed); local S = start(file); S.mode = 17
      for _ = 1, 12 do
        S.mode = modes[math.random(#modes)]; S.armed = math.random() > 0.05; S.h = math.random() < 0.3 and math.random() * 3 or math.random() * 80; S.vn = (math.random() - 0.5) * 2 * (math.random() < 0.5 and 2 or 20); S.ve = (math.random() - 0.5) * 4; S.vd = (math.random() - 0.5) * (math.random() < 0.5 and 0.2 or 10)
        S.thr = math.random() * 0.5; S.eas = math.random() * 25; S.pitch = math.random() < 0.5 and 5 or 85; S.n = (math.random() - 0.5) * 40; S.e = (math.random() - 0.5) * 40
        local c = math.random(4); if c == 1 then gps0(S) else gps1(S) end; S.radio = c ~= 2; for i = 1, 3 do S.pwm[i] = 1500 + math.random(-500, 500) end; S.run(200 + math.random(4000))
        if c == 1 then S.radio = false; S.run(math.random(1900)); S.radio = true; S.run(100); gps1(S); S.radio = math.random() < 0.5; S.run(10100) end      -- the GPS counts as lost until it has been good for 10 s (part 6); the radio may go in that time, the fix is good (T-453 P4)
      end
      local K = {}; for _, l in ipairs(S.log) do if not l:find("loaded", 1, true) then K[#K + 1] = l end end; L[k] = table.concat(K, "\n"); n = n + #K
    end
    if L[1] ~= L[2] then diff = diff + 1 end
  end
  check("400 random histories without a double loss of 2 s", diff == 0); print(string.format("one loss or none: %d of 400 histories differ, %d lines written", diff, n))
end
print(string.format("%d cases, %d failed", cases, fails)); os.exit(fails == 0 and 0 or 1)
