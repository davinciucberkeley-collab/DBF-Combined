-- lua_test_entry.lua: runs the unmodified lua/entry.lua against a stand-in for the autopilot (mode, switch, speed, height and pack given by hand).
-- It shows what the script does, not how the aircraft flies. usage: texlua lua_test_entry.lua lua/entry.lua     (called by mechanism/out/T353_table/test_entry_run.py; stand-in from the review T-423)
local path, update = arg[1], nil
local HOV, START, STALL = 0.343, nil, 0      -- START: value of Q_TAILSIT_ANG_VT when the script starts (nil = 32)
local function world()
  MODE, T, ARMED, PWM, PITCH, VZ, VX, ALT, V, THR, MSG, SETS = 18, 0, false, 1300, 90, 0, 0, 35, 15.8, 0.315, {}, {}
  P = {FLTMODE_CH = 6, FLTMODE1 = 17, FLTMODE2 = 19, FLTMODE3 = 19, FLTMODE4 = 18, FLTMODE5 = 11, FLTMODE6 = 19, Q_M_THST_HOVER = HOV, Q_THROTTLE_EXPO = 0.2, ARSPD_USE = 1, Q_TAILSIT_ANG_VT = START or 32, Q_TAILSIT_RAT_VT = 30, SCR_USER2 = STALL}; WR = 0; SAVED = {}
  param = {get = function(_, n) return P[n] end, set = function(_, n, v) if n:find("TAILSIT") then WR = WR + 1 end; P[n] = v; return true end, set_and_save = function(_, n, v) P[n] = v; SAVED[n] = v; return true end}
  gcs = {send_text = function(_, l, s) MSG[#MSG + 1] = s end}
  rc = {get_pwm = function() return PWM end}
  local function vec(x, y, z) return {x = function() return x end, y = function() return y end, z = function() return z end} end
  ahrs = {get_velocity_NED = function() return vec(VX, 0, VZ) end, get_relative_position_D_home = function() return -ALT end, get_pitch_rad = function() return math.rad(PITCH) end}
  motors = {get_throttle = function() return THR end}; battery = {voltage_resting_estimate = function() return V end}; arming = {is_armed = function() return ARMED end}
  vehicle = {get_mode = function() return MODE end, set_mode = function(_, m) if MODE ~= m then SETS[#SETS + 1] = {t = T, m = m, hov = P.Q_M_THST_HOVER} end; MODE = m; return true end}
  function millis() return {tofloat = function() return T end} end
  update = assert(loadfile(path))()
end
local function run(ms) local e = T + ms; while T < e do T = T + 20; update = update and update() end end
local PW = {1165, 1295, 1425, 1555, 1685, 1815}
local function sw(pos) PWM = PW[pos]; run(200); MODE = P["FLTMODE" .. pos] end                      -- the autopilot takes the mode 0.2 s after the switch has come to rest
local function said(s) for _, x in ipairs(MSG) do if x:find(s, 1, true) then return true end end return false end
local function back() return P.Q_M_THST_HOVER == HOV and P.Q_THROTTLE_EXPO == 0.2 end
local function ready() run(100); ARMED = true; sw(6); run(9000) end
local function cruise() ready(); sw(3); run(1500); PITCH = 15; run(100); VX = 18; run(3000) end
local n = 0
local function case(name, f) world(); local ok, e = pcall(f); print((ok and "ok   " or "FAIL ") .. name .. (ok and "" or "  " .. tostring(e))); n = n + 1 end
local function is(a, b, w) if a ~= b then error(string.format("%s: %s, not %s (mode %s, F2 %s, F3 %s, hover %.3f)", w, tostring(a), tostring(b), MODE, P.FLTMODE2, P.FLTMODE3, P.Q_M_THST_HOVER), 2) end end

case("a normal entry", function()
  ready(); is(P.FLTMODE3, 17, "position 3 when ready"); is(P.FLTMODE2, 20, "position 2 in the hover"); is(said("FORWARD READY"), true, "message"); sw(3); local t = T; run(20); is(P.Q_M_THST_HOVER > 1.45 * THR, true, "thrust up"); run(1100)
  is(SETS[1].m, 5, "nose-down phase"); is(SETS[1].t - t >= 1000 and SETS[1].t - t <= 1060, true, "after 1 s"); is(SETS[1].hov > 1.45 * THR, true, "thrust up at the start of the nose-down phase"); run(100); is(back(), true, "value back")
  PITCH = 20; run(40); is(MODE, 7, "CRUISE before the hand-over"); is(P.FLTMODE3, 7, "position 3 in cruise"); is(P.FLTMODE2, 19, "position 2 in cruise") end)
for _, d in ipairs({150, 400, 900}) do case("T-422 E1: pause of " .. d .. " ms before the nose-down phase", function()
  ready(); sw(3); run(980); T = T + d; run(40); is(SETS[1].m, 5, "nose-down phase"); is(SETS[1].hov > 1.45 * THR, true, "thrust up at the start of the nose-down phase"); run(200); is(back(), true, "value back") end) end
case("T-423 F1a: position 3 after QLAND at the end of a flight", function() cruise(); MODE = 20; VX = 0; PITCH = 90; run(3000); is(P.FLTMODE3, 19, "position 3 in QLAND"); is(P.FLTMODE2, 20, "position 2 in QLAND"); sw(3); run(100); is(MODE, 19, "mode") end)
case("T-423 F1b: position 3 after RTL has become QRTL", function() cruise(); sw(5); run(2000); MODE = 21; VX = 0; PITCH = 90; run(3000); sw(3); run(100); is(MODE, 19, "mode") end)
case("T-423 F1b: the switch is moved in the moment RTL becomes QRTL", function() cruise(); sw(5); run(2000); PWM = PW[3]; run(180); MODE = 21; VX = 0; PITCH = 90; run(20); MODE = 7; run(40); is(MODE, 19, "mode") end)
for _, a in ipairs({17, 18, 19, 20, 21}) do for _, b in ipairs({5, 7}) do case("mode " .. b .. " from the ground station out of mode " .. a .. " is refused", function() run(100); ARMED = true; MODE = a; run(3000); MODE = b; run(40); is(MODE, 19, "mode") end) end end
case("back to position 3 out of RTL in forward flight is CRUISE", function() cruise(); sw(5); run(2000); sw(3); run(500); is(MODE, 7, "mode") end)
case("out of the circle after a short radio loss back to CRUISE", function() cruise(); MODE = 1; run(2000); MODE = 7; run(500); is(MODE, 7, "mode") end)
for pos = 1, 6 do if pos ~= 3 then for _, w in ipairs({500, 3000}) do case("switch to position " .. pos .. " " .. w .. " ms after the start of the entry", function()
  ready(); sw(3); run(w); PITCH = 60; sw(pos); run(40); is(back(), true, "value back"); is(MODE ~= 5 and MODE ~= 7, true, "no forward mode"); is(said("switch left position 3"), true, "message"); run(8000); is(MODE == 5 or MODE == 7, false, "no forward mode later") end) end end end
for _, m in ipairs({1, 11, 25}) do case("failsafe mode " .. m .. " in the nose-down phase hovers", function() ready(); sw(3); run(2500); MODE = m; run(20); is(MODE, 19, "mode"); is(back(), true, "value back") end) end
for _, b in ipairs({5, 7}) do case("mode " .. b .. " from the ground station in the climb second hovers", function() ready(); sw(3); run(500); MODE = b; run(20); is(MODE, 19, "mode"); is(back(), true, "value back") end) end
case("QLAND in the climb second stays QLAND", function() ready(); sw(3); run(500); MODE = 20; run(500); is(MODE, 20, "mode"); is(back(), true, "value back"); is(P.FLTMODE3, 19, "position 3") end)
case("nose never comes down", function() ready(); sw(3); PITCH = 60; run(8500); is(MODE, 19, "mode"); is(said("TOO LONG"), true, "message") end)
case("disarmed in the nose-down phase", function() ready(); sw(3); run(1040); ARMED = false; run(40); is(back(), true, "value back"); is(P.FLTMODE3, 19, "position 3"); is(P.FLTMODE2, 5, "position 2 for the tilt test") end)
case("error in the script in the climb second", function() ready(); sw(3); run(500); rc.get_pwm = function() error("x") end; run(40); is(MODE, 19, "mode"); is(back(), true, "value back"); is(P.FLTMODE3, 19, "position 3"); is(said("STOPPED"), true, "message") end)
case("a second entry after a break-off needs a new steady hover", function() ready(); sw(3); run(2000); sw(6); VX = 5; run(3000); VX = 0; run(4000); is(P.FLTMODE3, 19, "too early"); run(5000); is(P.FLTMODE3, 17, "ready again"); sw(3); run(1100); is(MODE, 5, "nose-down phase") end)
case("a gust of 5 s does not take READY away", function() ready(); VX = 3; run(5000); is(P.FLTMODE3, 17, "position 3") end)
case("T-422 E5: READY runs out 10 s after the hover was steady", function() ready(); VX = 3; run(10100); is(P.FLTMODE3, 19, "position 3"); is(said("NOT READY"), true, "message") end)
case("T-423 F4: one calm moment does not renew READY", function() ready(); for _ = 1, 4 do VX = 3; run(5000); VX = 0; run(40) end; is(P.FLTMODE3, 19, "position 3") end)
case("READY ends in every other mode", function() ready(); MODE = 17; PWM = PW[1]; run(40); is(P.FLTMODE3, 19, "position 3") end)
case("T-422 E6b: no READY with the airspeed tube switched off", function() P.ARSPD_USE = 0; ready(); is(P.FLTMODE3, 19, "position 3"); is(said("tube is off"), true, "message") end)
case("T-423 F5: tube switched off while READY stands", function() ready(); P.ARSPD_USE = 0; run(40); is(P.FLTMODE3, 19, "position 3") end)
case("pack too low, hover throttle wrong, too low above the ground", function() V = 15.4; ready(); is(P.FLTMODE3, 19, "pack"); world(); THR = 0.40; ready(); is(P.FLTMODE3, 19, "hover throttle"); world(); ALT = 25; ready(); is(P.FLTMODE3, 19, "height") end)
case("a pack that hovers around the line does not flicker", function() V = 15.46; ready(); local k = #MSG; for i = 1, 50 do V = 15.45 + (i % 2) * 0.03 - 0.015; run(20) end; is(#MSG, k, "messages"); is(P.FLTMODE3, 17, "position 3") end)
case("every message fits the 50 characters of the radio link", function() local src = io.open(path):read("a"); for s in src:gmatch('say%(%d, "([^"]*)"') do if #("entry.lua: " .. s) > 50 then error(s) end end end)
-- T-426: back to the hover right after CRUISE
local UP = tonumber(arg[3] or 80)      -- nose-up angle at which the value goes back, deg: 60 in entry_t426a to c, 80 in entry_t426e
local function std() return P.Q_TAILSIT_ANG_VT == 32 and P.Q_TAILSIT_RAT_VT == 30 end
local function early(ms) ready(); sw(3); run(1500); PITCH = 20; run(40); run(ms); sw(6); run(40); is(MODE, 19, "mode") end
case("T-426: a break-off 1 s after CRUISE gives the nose more time, until it stands up", function() early(800); is(std(), false, "changed"); PITCH = UP - 5; run(500); is(std(), false, "kept while the nose comes up"); PITCH = UP + 5; run(40); is(std(), true, "given back"); is(WR, 2, "writes") end)
local SM = tonumber(arg[2] or 4000)      -- how long after CRUISE the script acts, ms: 3000 in entry_t426a and b, 4000 in entry_t426c
case("T-426: a break-off just inside the time changes the parameter", function() early(SM - 300); is(std(), false, "changed") end)
case("T-426: a break-off 0.8 s past the time changes nothing", function() early(SM + 800); run(6000); is(WR, 0, "writes") end)
case("T-426: a normal flight changes nothing", function() cruise(); run(30000); sw(6); PITCH = 90; VX = 0; run(12000); MODE = 20; run(20000); ARMED = false; run(100); is(WR, 0, "writes") end)
case("T-426: a break-off before CRUISE changes nothing", function() ready(); sw(3); run(2000); sw(6); run(6000); is(WR, 0, "writes") end)
case("T-426: given back after 5 s when the nose does not come up", function() early(800); PITCH = 10; run(4700); is(std(), false, "still changed"); run(400); is(std(), true, "given back") end)
case("T-426: given back on the ground", function() early(800); ARMED = false; run(40); is(std(), true, "given back") end)
case("T-426: given back when the script stops", function() early(800); local g = ahrs.get_pitch_rad; ahrs.get_pitch_rad = function() error("x") end; run(40); is(std(), true, "given back"); is(said("STOPPED"), true, "message") end)
case("T-426: RTL right after CRUISE is a forward mode, nothing changes", function() ready(); sw(3); run(1500); PITCH = 20; run(500); MODE = 11; run(6000); is(WR, 0, "writes") end)
case("T-426: low battery (QLAND) right after CRUISE", function() ready(); sw(3); run(1500); PITCH = 20; run(500); MODE = 25; run(200); MODE = 20; run(40); is(std(), false, "changed"); PITCH = UP + 5; run(40); is(std(), true, "given back") end)
case("T-426: back to position 3 during the way up is refused, the value comes back", function() early(800); sw(3); run(100); is(MODE, 19, "mode"); run(5000); is(std(), true, "given back") end)
arg[4] = arg[4] or "75,60"
if arg[4] then      -- entry_t426f: two values, "early,late", and the time (ms after CRUISE) where they change
  local e, l = arg[4]:match("(%d+),(%d+)"); e, l = tonumber(e), tonumber(l); local M = tonumber(arg[5] or 2000)
  case("T-426: the value early after CRUISE", function() early(M - 400); is(P.Q_TAILSIT_ANG_VT, e, "value") end)
  case("T-426: the value later after CRUISE", function() early(M + 400); is(P.Q_TAILSIT_ANG_VT, l, "value"); PITCH = UP + 5; run(40); is(std(), true, "given back") end)
end
case("T-431 F1: a value left by a killed script goes back at the start, with a message", function() START = 75; world(); START = nil; is(std(), true, "given back"); is(said("ANG_VT was 75"), true, "message"); early(800); PITCH = UP + 5; run(40); is(std(), true, "given back after a break-off") end)
case("T-431 F1: nothing is written at a normal start", function() is(WR, 0, "writes"); is(said("ANG_VT"), false, "message") end)
-- T-435: position 2 of the switch lands (QLAND) out of a hover
case("T-435: position 2 in the hover is the landing", function() ready(); sw(2); run(40); is(MODE, 20, "mode"); run(20000); is(MODE, 20, "mode later") end)
case("T-435: position 2 after the return from a flight is the landing, position 6 breaks it off", function() cruise(); sw(6); PITCH = 90; VX = 0; run(3000); sw(2); run(40); is(MODE, 20, "mode"); sw(6); run(40); is(MODE, 19, "break-off"); run(2000); sw(2); run(40); is(MODE, 20, "again") end)
case("T-435: position 2 in forward flight is the hover, like position 6, and never the landing at once", function() cruise(); sw(2); run(40); is(MODE, 19, "mode"); is(P.FLTMODE2, 19, "position 2"); run(1100); is(P.FLTMODE2, 20, "position 2 after 1 s in the hover"); is(MODE, 19, "mode does not change by itself") end)
case("T-435: stall test (SCR_USER2 1): position 2 in forward flight is FBWA for one start, position 6 ends it", function() STALL = 1; world(); STALL = 0; is(SAVED.SCR_USER2, 0, "written back"); is(said("stall test"), true, "message"); cruise(); sw(2); run(3000); is(MODE, 5, "mode"); sw(6); run(1200); is(MODE, 19, "hover"); is(P.FLTMODE2, 20, "position 2 in the hover") end)
case("T-435: one stall per start: recovered into forward flight, position 2 is the hover again", function() STALL = 1; world(); STALL = 0; cruise(); is(P.FLTMODE2, 5, "before the stall"); sw(2); run(3000); is(MODE, 5, "stall"); sw(3); run(3000); is(MODE, 7, "recovery in CRUISE"); is(P.FLTMODE2, 19, "position 2 after the stall"); sw(2); run(40); is(MODE, 19, "hover") end)
case("T-435: no stall test without the parameter", function() is(SAVED.SCR_USER2, nil, "nothing written"); is(said("stall test"), false, "message"); world(); P.SCR_USER2 = nil; cruise(); is(P.FLTMODE2, 19, "position 2") end)
case("T-435: position 2 is no landing while the entry runs, nor in the first second after it", function() ready(); sw(3); run(500); is(P.FLTMODE2, 19, "in the climb second"); run(1000); is(P.FLTMODE2, 19, "in the nose-down phase"); PITCH = 60; sw(2); run(40); is(MODE, 19, "slip to position 2") end)
case("T-435: not in the first second after a break-off, then yes", function() cruise(); sw(6); run(600); is(P.FLTMODE2, 19, "too early"); run(600); is(P.FLTMODE2, 20, "after 1 s") end)
case("T-435: QLOITER at position 2 when the script stops", function() ready(); is(P.FLTMODE2, 20, "before"); motors.get_throttle = function() error("x") end; run(40); is(said("STOPPED"), true, "message"); is(P.FLTMODE2, 19, "position 2") end)
case("T-435: FBWA at position 2 again after the landing", function() ready(); sw(2); run(3000); ARMED = false; run(40); is(P.FLTMODE2, 5, "position 2") end)
print(n .. " cases")
