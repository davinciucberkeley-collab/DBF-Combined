-- Stand-in tests of the trial script landing_t444.lua, part 7: GPS and radio both lost (T-444, AM-468). usage: texlua lua_test_landing_t444.lua <trial script> <landing.lua>
-- The second script is the settled one: 400 random histories without a double loss of 2 s must give the same parameters, modes and messages.
local NEW, OLD = arg[1], arg[2]
local fails, cases = 0, 0
local function check(name, ok) cases = cases + 1; if not ok then fails = fails + 1; print("FAIL " .. name) end end
local A = { Q_M_THST_HOVER = 0.343, SCR_USER1 = 0, ARSPD_USE = 1, Q_RTL_MODE = 2, Q_OPTIONS = 262400, Q_WP_SPD = 5, Q_RTL_ALT = 50, FENCE_ACTION = 1, Q_WVANE_ENABLE = 0, Q_P_ANGLE_MAX = 0 }
local function vec(x, y, z) return { x = function() return x end, y = function() return y end, z = function() return z end, length = function() return math.sqrt(x * x + y * y + z * z) end } end
local function num(v) return { tofloat = function() return v end } end
-- one flight: S holds the state the script reads, log what it writes
local function start(file, init)
  local S = { t = 5000, mode = 19, armed = true, h = 20, vn = 0, ve = 0, vd = 0, thr = 0.34, eas = 0, pitch = 80, n = 0, e = 0, fix = 4, age = 100, radio = true, refuse = false, sensors = 1 }; if init then init(S) end
  local P, log = {}, {}; for k, v in pairs(A) do P[k] = v end
  local E = setmetatable({}, { __index = _G })
  E.millis = function() return num(S.t) end
  E.param = { get = function(_, k) return P[k] end, set = function(_, k, v) P[k] = v; log[#log + 1] = k .. "=" .. v; return true end, set_and_save = function(_, k, v) P[k] = v; return true end }
  E.gcs = { send_text = function(_, s, m) log[#log + 1] = s .. ":" .. m; assert(#m <= 50, "message too long: " .. m) end }
  E.vehicle = { get_mode = function() return S.mode end, set_mode = function(_, m) if S.refuse then return false end; S.mode = m; log[#log + 1] = "mode " .. m; return true end, set_land_descent_rate = function(_, v) log[#log + 1] = "descent " .. v; return true end }
  E.arming = { is_armed = function() return S.armed end, disarm = function() S.armed = false; S.t_off = S.t; log[#log + 1] = "DISARM"; return true end }
  E.motors = { get_throttle = function() return S.thr end }
  E.rc = { has_valid_input = function() return S.radio end }
  E.gps = { status = function(_, i) assert(i >= 0 and i <= S.sensors); return S.fix end, last_message_time_ms = function(_, i) assert(i >= 0 and i <= S.sensors); return num(S.t - S.age) end, num_sensors = function() return S.sensors end }
  E.ahrs = { get_relative_position_D_home = function() return -S.h end, get_velocity_NED = function() if S.fix < 3 then return nil end; return vec(S.vn, S.ve, S.vd) end, groundspeed_vector = function() return vec(S.vn, S.ve, 0) end, airspeed_EAS = function() return S.eas end,
    get_pitch_rad = function() return math.rad(S.pitch) end, get_location = function() return {} end, get_relative_position_NED_home = function() return vec(S.n, S.e, -S.h) end }
  local f = assert(loadfile(file, "t", E)); local up = f()
  S.run = function(ms, each) local stop = S.t + ms; while S.t < stop do if each then each(S) end; up = up() or up; S.t = S.t + 20 end end
  S.P, S.log = P, log
  S.clear = function() for k in pairs(log) do log[k] = nil end end
  S.said = function(s) local n = 0; for _, l in ipairs(log) do if l:find(s, 1, true) then n = n + 1 end end; return n end
  return S
end
local function gps0(S) S.fix = 0; S.age = 5000 end
local function gps1(S) S.fix = 4; S.age = 100 end
local function fly(m) return function(S) S.mode = m; S.vn = 18; S.eas = 18; S.pitch = 5; S.h = 50 end end
local function both(S) gps0(S); S.radio = false end
-- a simple aircraft: sinks at the rate the script asks for (0 when it asks for nothing), lands at S.ground, throttle low on the ground
local function plant(S) return function()
  S.n0 = S.n0 or 0; for i = S.n0 + 1, #S.log do local r = S.log[i]:match("^descent (%S+)"); if r then S.rate = tonumber(r) end end; S.n0 = #S.log
  if S.h > S.ground then S.h = math.max(S.ground, S.h - (S.rate or 0) * 0.02); S.thr = 0.34 else S.t_touch = S.t_touch or S.t; S.thr = 0.05 end
end end

-- 1 both lost: nothing for 1 s (GPS flag) + 2 s, then QLAND, level, wind turning off, fence quiet, said once
for _, m in ipairs({ 1, 5, 7, 11, 12, 25, 18, 19, 20, 21 }) do
  local S = start(NEW, m < 17 and fly(m) or m == 25 and fly(m) or nil); S.mode = m; S.h = 50; S.run(3000); both(S); S.run(2900); local want0 = m
  check("mode " .. m .. ": kept for 2.9 s", S.mode == want0); S.run(300)
  check("mode " .. m .. ": QLAND after 3.2 s", S.mode == 20); check("mode " .. m .. ": level", S.P.Q_P_ANGLE_MAX == 0.1); check("mode " .. m .. ": no wind turning", S.P.Q_WVANE_ENABLE == 0); check("mode " .. m .. ": fence quiet", S.P.FENCE_ACTION == 0)
  S.run(5000); check("mode " .. m .. ": said once", S.said("GPS+RADIO LOST") == 1); check("mode " .. m .. ": script alive", S.said("STOPPED") == 0)
end
-- 2 no sinking and no climb for 10 s, then 2.0 m/s, from 10 m over home 1.0 m/s; never a stop of the motors in the air
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(3100); S.clear(); S.run(9500); check("stop: asks for 0", S.said("descent 0") > 400); check("stop: nothing else", S.said("descent 2") + S.said("descent 1") + S.said("descent -") == 0)
  S.run(600); S.clear(); S.run(1000); check("then 2.0", S.said("descent 2") >= 49 and S.said("descent 0") == 0); S.h = 9.9; S.clear(); S.run(500); check("low: 1.0", S.said("descent 1") >= 24 and S.said("descent 2") == 0); check("no motor stop in the air", S.said("DISARM") == 0) end
-- 3 the autopilot's estimate check throws it out of QLAND: back at once
do local S = start(NEW, fly(11)); S.run(2000); both(S); S.run(4000); S.mode = 18; S.run(60); check("QHOVER by the autopilot: back to QLAND", S.mode == 20); S.mode = 21; S.run(60); check("QRTL: back to QLAND", S.mode == 20) end
-- 4 only one of the two: as the settled script
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(20000); check("only GPS: QHOVER", S.mode == 18 and S.said("GPS+RADIO") == 0 and S.P.Q_P_ANGLE_MAX == 0) end
do local S = start(NEW, fly(11)); S.run(2000); S.radio = false; S.run(20000); check("only radio: RTL kept", S.mode == 11 and S.said("GPS+RADIO") == 0) end
-- 5 a short gap of the radio while the pilot lands by hand
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(8000); S.radio = false; S.run(1800); S.radio = true; S.run(1000); S.radio = false; S.run(1800); S.radio = true; S.run(3000); check("two gaps of 1.8 s: no trip", S.mode == 18 and S.said("GPS+RADIO") == 0) end
-- 6 radio back in the descent: the pilot has it
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.radio = true; S.run(100); S.clear(); S.run(2000); check("radio back: QHOVER", S.mode == 18); check("radio back: no lean cap", S.P.Q_P_ANGLE_MAX == 0); check("radio back: no sink command", S.said("descent") == 0); S.h = 0.2; S.thr = 0.1; S.run(5000); check("radio back: script stops no motor", S.said("DISARM") == 0) end
-- 7 GPS back for 10 s in the descent: the automatic landing as today
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(15000); S.vn = 0; gps1(S); S.run(9000); check("GPS 9 s back: goes on", S.P.Q_P_ANGLE_MAX == 0.1); S.run(1300); S.clear(); S.run(6000); check("GPS back: QLAND as today", S.mode == 20 and S.P.Q_P_ANGLE_MAX == 0 and S.P.Q_WVANE_ENABLE == 3 and S.said("descent") == 0); S.h = 0.3; S.thr = 0.1; S.run(6000); check("GPS back: ground cap, no motor stop", S.P.Q_P_ANGLE_MAX == 3 and S.said("DISARM") == 0) end
-- 8 the touch: motors off 1 to 1.3 s after it, for ground at home, 3 m lower and 6 m higher
for _, g in ipairs({ 0, -3, 6 }) do local S = start(NEW, fly(7)); S.ground = g; S.run(2000); both(S); S.run(60000, plant(S)); check("ground " .. g .. ": reached", S.t_touch ~= nil); local w = S.t_off and S.t_touch and S.t_off - S.t_touch or -1; check("ground " .. g .. ": motors off, " .. w .. " ms after the touch", w >= 700 and w <= 1300) end
do local S = start(NEW, fly(7)); S.ground = 12; S.run(2000); both(S); S.run(60000, plant(S)); check("ground 12 m over home: no motor stop (known gap)", S.said("DISARM") == 0) end
-- 9 no motor stop in the air
local function low(name, f) local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 9; f(S); check(name, S.said("DISARM") == 0) end
low("sinks at 1.0 with hover throttle", function(S) S.thr = 0.34; S.run(8000, function(S) S.h = S.h - 0.02 end) end)
low("height stands still, motors carry", function(S) S.thr = 0.33; S.run(8000) end)
low("throttle low, falls 1 m/s", function(S) S.thr = 0.1; S.run(8000, function(S) S.h = S.h - 0.02 end) end)
low("throttle low, climbs in a gust", function(S) S.thr = 0.1; S.run(8000, function(S) S.h = math.min(9.9, S.h + 0.01) ; if S.h >= 9.9 then S.h = 5 end end) end)
low("throttle low for 0.9 s only", function(S) for _ = 1, 6 do S.thr = 0.1; S.run(900); S.thr = 0.3; S.run(100) end end)
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(4000); S.h = 5; S.thr = 0.05; S.run(8000); check("no motor stop in the 10 s of stopping", S.said("DISARM") == 0) end
do local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 10.5; S.thr = 0.05; S.run(8000); check("no motor stop over 10 m", S.said("DISARM") == 0) end
do local A0 = A.Q_M_THST_HOVER; A.Q_M_THST_HOVER = 0.6; local S = start(NEW, fly(7)); S.run(2000); both(S); S.run(14000); S.h = 0.2; S.thr = 0.05; S.run(8000); check("hover throttle out of range: no motor stop", S.said("DISARM") == 0); A.Q_M_THST_HOVER = A0 end
-- 10 on the ground in an automatic landing, on the bench, before a fix: nothing
do local S = start(NEW); S.mode = 20; S.h = 0.3; S.thr = 0.1; S.run(6000); both(S); S.run(6000); check("on the ground: as today", S.said("GPS+RADIO") == 0 and S.P.Q_P_ANGLE_MAX == 3) end
do local S = start(NEW); S.armed = false; both(S); S.run(8000); check("disarmed", S.said("GPS+RADIO") == 0) end
do local S = start(NEW, function(S) both(S) end); S.run(8000); check("armed without a fix, bench", S.said("GPS+RADIO") == 0 and S.said("DISARM") == 0) end
-- 10b the GPS is back for less than 10 s when the radio goes: still counts as both lost
do local S = start(NEW, fly(7)); S.run(2000); gps0(S); S.run(3000); gps1(S); S.run(3000); S.radio = false; S.run(2500); check("GPS back for 3 s only, then the radio goes: trips", S.mode == 20 and S.said("GPS+RADIO") == 1) end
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
        local c = math.random(4); if c == 1 then gps0(S) else gps1(S) end; S.radio = c ~= 2; S.run(200 + math.random(4000))
        if c == 1 then S.radio = false; S.run(math.random(1900)); S.radio = true; S.run(100); gps1(S); S.run(10100) end      -- the GPS counts as lost until it has been good for 10 s (part 6), so the radio must not go in that time
      end
      local K = {}; for _, l in ipairs(S.log) do if not l:find("loaded", 1, true) then K[#K + 1] = l end end; L[k] = table.concat(K, "\n"); n = n + #K
    end
    if L[1] ~= L[2] then diff = diff + 1 end
  end
  check("400 random histories without a double loss of 2 s", diff == 0); print(string.format("one loss or none: %d of 400 histories differ, %d lines written", diff, n))
end
print(string.format("%d cases, %d failed", cases, fails)); os.exit(fails == 0 and 0 or 1)
