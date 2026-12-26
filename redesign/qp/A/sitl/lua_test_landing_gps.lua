-- Stand-in tests of landing.lua part 6, GPS lost (T-428). usage: texlua lua_test_landing_gps.lua <new script> [<old script>]
-- With an old script it also flies 400 random mode, height and speed histories WITH a good GPS through both and compares every parameter, mode and message they write: part 6 must change nothing there.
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
  E.arming = { is_armed = function() return S.armed end }
  E.motors = { get_throttle = function() return S.thr end }
  E.rc = { has_valid_input = function() return S.radio end }
  E.gps = { status = function(_, i) assert(i >= 0 and i <= S.sensors); return S.fix end, last_message_time_ms = function(_, i) assert(i >= 0 and i <= S.sensors); return num(S.t - S.age) end, num_sensors = function() return S.sensors end }
  E.ahrs = { get_relative_position_D_home = function() return -S.h end, get_velocity_NED = function() return vec(S.vn, S.ve, S.vd) end, groundspeed_vector = function() return vec(S.vn, S.ve, 0) end, airspeed_EAS = function() return S.eas end,
    get_pitch_rad = function() return math.rad(S.pitch) end, get_location = function() return {} end, get_relative_position_NED_home = function() return vec(S.n, S.e, -S.h) end }
  local f = assert(loadfile(file, "t", E)); local up = f()
  S.run = function(ms, each) local stop = S.t + ms; while S.t < stop do if each then each(S) end; up = up() or up; S.t = S.t + 20 end end
  S.P, S.log = P, log
  S.said = function(s) local n = 0; for _, l in ipairs(log) do if l:find(s, 1, true) then n = n + 1 end end; return n end
  return S
end
local function lose(S) S.fix = 0; S.age = 5000 end
local function back(S) S.fix = 4; S.age = 100 end

-- 1 the modes that steer by position go to QHOVER, 1 s after the loss, not before
for _, m in ipairs({ 1, 5, 7, 11, 12, 19, 20, 21, 25 }) do
  local S = start(NEW); S.mode = m; if m < 17 or m == 25 then S.vn = 18; S.eas = 18; S.pitch = 5; S.h = 60 end
  S.run(3000); check("mode " .. m .. " kept with a good GPS", S.mode == m)
  lose(S); S.run(900); check("mode " .. m .. " kept for 0.9 s", S.mode == m)
  S.run(400); check("mode " .. m .. " to QHOVER", S.mode == 18); check("mode " .. m .. " says so", S.said("GPS LOST") >= 1); check("mode " .. m .. " fence quiet", S.P.FENCE_ACTION == 0)
end
-- 2 the pilot's own modes stay, the fence is quiet
for _, m in ipairs({ 17, 18 }) do local S = start(NEW); S.mode = m; S.run(2000); check("fence on before, mode " .. m, S.P.FENCE_ACTION == 1); lose(S); S.run(1500); check("mode " .. m .. " stays", S.mode == m); check("mode " .. m .. " fence quiet", S.P.FENCE_ACTION == 0); check("mode " .. m .. " says so once", S.said("GPS LOST") == 1) end
-- 3 a receiver that stops talking counts before the autopilot notices (its own limit is 4 s)
do local S = start(NEW); S.mode = 21; S.run(2000); S.age = 1600; S.run(1300); check("silent receiver", S.mode == 18) end
do local S = start(NEW); S.mode = 21; S.run(2000); S.fix = 2; S.run(1300); check("2-D fix counts as lost", S.mode == 18) end
-- 4 a short gap does nothing
do local S = start(NEW); S.mode = 19; S.run(2000); lose(S); S.run(700); back(S); S.run(3000); lose(S); S.run(700); back(S); S.run(3000); check("two gaps of 0.7 s", S.mode == 19 and S.P.FENCE_ACTION == 1 and S.said("GPS LOST") == 0) end
-- 5 the pilot picks a position mode again while it is lost: back to QHOVER
do local S = start(NEW); S.mode = 19; S.run(1000); lose(S); S.run(1500); S.mode = 19; S.run(100); check("QLOITER asked again", S.mode == 18); S.mode = 11; S.run(100); check("RTL asked", S.mode == 18); S.mode = 17; S.run(100); check("QSTABILIZE allowed", S.mode == 17) end
-- 6 GPS back: 10 s of good fix, then the fence works again and modes are free
do local S = start(NEW); S.mode = 18; S.run(1000); lose(S); S.run(2000); back(S); S.run(9000); check("9 s back: still quiet", S.P.FENCE_ACTION == 0); S.run(1500); check("10 s back: fence on", S.P.FENCE_ACTION == 1); check("says GPS back", S.said("GPS back") == 1); S.mode = 19; S.run(2000); check("QLOITER allowed again", S.mode == 19) end
do local S = start(NEW); S.mode = 18; S.run(1000); lose(S); S.run(2000); back(S); S.run(6000); lose(S); S.run(200); back(S); S.run(6000); check("a new gap starts the 10 s again", S.P.FENCE_ACTION == 0) end
-- 7 no radio: nobody can fly by hand, the mode stays as the autopilot chose it
do local S = start(NEW); S.mode = 20; S.radio = false; S.run(2000); lose(S); S.run(3000); check("no radio: QLAND stays", S.mode == 20); S.radio = true; S.run(100); check("radio back: QHOVER", S.mode == 18) end
-- 8 on the bench: disarmed, or armed without ever having had a fix
do local S = start(NEW); S.armed = false; S.mode = 19; lose(S); S.run(3000); check("disarmed", S.mode == 19 and S.said("GPS LOST") == 0) end
do local S = start(NEW, function(S) S.fix = 0; S.age = 5000; S.mode = 20 end); S.run(3000); check("armed without a fix, bench", S.mode == 20 and S.said("GPS LOST") == 0) end
do local S = start(NEW); S.mode = 18; S.run(1000); lose(S); S.run(1500); S.armed = false; S.run(200); S.armed = true; back(S); S.run(500); check("next arming starts clean", S.P.FENCE_ACTION == 1) end
-- 9 the autopilot refuses the mode: tried again, one message
do local S = start(NEW); S.mode = 21; S.run(1000); S.refuse = true; lose(S); S.run(2000); S.refuse = false; S.run(100); check("refused, then taken", S.mode == 18); check("not a flood of messages", S.said("GPS LOST") <= 2) end
-- 10 no sensor in the list any more (the driver is dropped after 4 s)
do local S = start(NEW); S.mode = 19; S.run(1000); S.sensors = 0; lose(S); S.run(1500); check("driver gone", S.mode == 18) end
-- 11 an automatic landing in the last metre keeps its lean cap rule: on the ground in QLAND the mode change must not come
do local S = start(NEW); S.mode = 20; S.h = 0.3; S.thr = 0.1; S.run(6000); check("lean cap on the ground", S.P.Q_P_ANGLE_MAX == 3); lose(S); S.run(2000); check("on the ground: QLAND stays, the motors stop by themselves", S.mode == 20) end

-- 13 the way home chosen in an automatic landing is flown as a hover, however the landing began (T-436 F3: out of forward flight it was a second transition, on a low battery)
do
  local function home(S, m, q, o, v, h) check(m, S.P.Q_RTL_MODE == q and S.P.Q_OPTIONS == o and S.P.Q_WP_SPD == v and S.P.Q_RTL_ALT == h) end
  for _, m in ipairs({ 7, 11, 25, 5 }) do
    local S = start(NEW); S.mode = m; S.vn = 18; S.eas = 18; S.pitch = 5; S.h = 60; S.run(2000); home(S, "forward flight, mode " .. m .. ": home in forward flight", 2, 262400, 5, 50)
    S.mode = 20; S.run(60); home(S, "QLAND by itself out of mode " .. m .. ": home as a hover at once", 3, 327936, 2, 20); check("fence quiet in that landing, mode " .. m, S.P.FENCE_ACTION == 0)
    S.mode = 21; S.vn = 1; S.eas = 1; S.pitch = 85; S.run(1000); home(S, "on the way home out of mode " .. m, 3, 327936, 2, 20); S.mode = 7; S.run(100); home(S, "forward flight again after mode " .. m, 2, 262400, 5, 50)
  end
  local S = start(NEW); S.mode = 19; S.run(500); home(S, "pilot's hover", 3, 327936, 2, 20); S.mode = 20; S.run(500); home(S, "its landing", 3, 327936, 2, 20); S.armed = false; S.run(100); home(S, "disarmed", 2, 262400, 5, 50)
  S = start(NEW, function(S) S.armed = false; S.mode = 20 end); S.run(500); home(S, "disarmed in QLAND", 2, 262400, 5, 50)
  S = start(NEW); S.mode = 11; S.vn = 18; S.eas = 18; S.pitch = 5; S.h = 60; S.run(1000); S.mode = 21; S.run(1000); home(S, "RTL out of forward flight, its own QRTL", 2, 262400, 5, 50)
end

-- 12 good GPS: nothing changes against the old script (the four values of the way home left out since T-436: part 13)
if OLD then
  local modes = { 5, 7, 11, 17, 18, 19, 19, 20, 20, 21, 21, 25 }; local diff, n = 0, 0
  for seed = 1, 400 do
    local L = {}
    for k, file in ipairs({ OLD, NEW }) do
      math.randomseed(seed); local S = start(file); S.mode = 17
      for _ = 1, 12 do
        S.mode = modes[math.random(#modes)]; S.armed = math.random() > 0.05; S.h = math.random() < 0.3 and math.random() * 3 or math.random() * 80; S.vn = (math.random() - 0.5) * 2 * (math.random() < 0.5 and 2 or 20); S.ve = (math.random() - 0.5) * 4; S.vd = (math.random() - 0.5) * (math.random() < 0.5 and 0.2 or 10)
        S.thr = math.random() * 0.5; S.eas = math.random() * 25; S.pitch = math.random() < 0.5 and 5 or 85; S.n = (math.random() - 0.5) * 40; S.e = (math.random() - 0.5) * 40; S.radio = math.random() > 0.2; S.fix = math.random() < 0.5 and 3 or 4; S.age = math.random() * 400
        S.run(200 + math.random(4000))
      end
      local K = {}; for _, l in ipairs(S.log) do if not (l:find("Q_RTL_MODE", 1, true) or l:find("Q_OPTIONS", 1, true) or l:find("Q_WP_SPD", 1, true) or l:find("Q_RTL_ALT", 1, true) or l:find("home", 1, true) or l:find("no forward approach", 1, true)) then K[#K + 1] = l end end
      L[k] = table.concat(K, "\n"); n = n + #K
    end
    if L[1] ~= L[2] then diff = diff + 1 end
  end
  check("400 random histories with a good GPS", diff == 0); print(string.format("good GPS: %d of 400 histories differ, %d lines written", diff, n))
end
print(string.format("%d cases, %d failed", cases, fails)); os.exit(fails == 0 and 0 or 1)
