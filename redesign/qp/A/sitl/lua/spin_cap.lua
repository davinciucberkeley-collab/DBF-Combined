-- spin_cap.lua  (concept A O4b, REINSTATED by D-277, T-141, 2026-12-05; retired earlier by D-256 when the rpm limit was not yet applied)
-- Voltage-scheduled Q_M_SPIN_MAX:   cap = clamp(V_LIMIT / V_rest, CAP_FLOOR, 1.0)
--   V_rest = battery:voltage_resting_estimate(0), low-pass filtered.
--   V_LIMIT = 15.64 V (T-141 review M-4): the fresh pack (16.8 V) gets 0.931, model loaded rpm 11,433 = 2.0 % under the APC MR suggestion 105,000 / 9 in = 11,667 rpm
--   (the 2 % covers the error of the resting-voltage estimate); a pack at or below 15.64 V rest gets 1.0 (model rpm 11,363 at 15.64 V, 10,895 at the 14.92 V sag).
--   Derivation and numbers: redesign/qp/A/proofs/gen_params_a.py prop.v_limit (prop_a.py model; the exact rpm-limit voltage is 16.03 V = 0.9543 x 16.8 V).
--   The model rpm falls monotonically along the schedule as the pack voltage falls, so the maximum steady rpm is the fresh-pack value.
-- Why: with a static 0.94 the sagged pack loses thrust it could give; the heaviest aircraft that flies the transition is 2.02 kg with the script (CL-A-WINDOW-MASS, D-297).
-- FALLBACK: if this script is not loaded or stops, the static A.param Q_M_SPIN_MAX 0.94 applies after the next boot (model 11,524 rpm fresh, +1.2 %, safe at every voltage).
--   THEN THE THRUST-WINDOW NUMBERS OF THE SCHEDULE DO NOT APPLY: the fixed-cap limit 2.00 kg does (CL-A-WINDOW-MASS-STATIC, D-297). Pre-flight go/no-go: the GCS text "spin_cap.lua loaded" and "spin_cap V .. cap .." every 10 s.
--   If it stops after writing 1.0 in flight the value stays in RAM; that is rpm-safe because the resting voltage only falls within a flight (a pack swap reboots the FC).
--   Bad reading / unhealthy battery: while ARMED the last cap is HELD (no step in flight); on the ground, or before the first good reading, the cap is STATIC_CAP; it recovers on the next good reading.
-- API names as used by the retired script (read 2026-11-19, AP_Scripting docs.lua; ArduPilot Lua scripting docs https://ardupilot.org/plane/docs/common-lua-scripts.html):
--   battery:healthy(0), battery:voltage_resting_estimate(0), param:set(name, value), millis():tofloat(), gcs:send_text(severity, text), arming:is_armed() (ArduPilot AP_Scripting docs.lua).
-- Parameters touched: Q_M_SPIN_MAX only (param:set, RAM; not saved).  Parameters needed in A.param: SCR_ENABLE 1, SCR_HEAP_SIZE 100000, SCR_VM_I_COUNT 10000 (defaults, set explicitly), Q_M_SPIN_MAX 0.94.
local UPDATE_MS      = 200
local V_LIMIT        = 15.64   -- V: duty x V_rest at the cap; prop.v_limit in gen_params_a.py
local STATIC_CAP     = 0.94    -- the A.param value: start value, failsafe value
local CAP_FLOOR      = 0.90    -- Q_M_SPIN_MAX documented range 0.9-1.0 (AP_MotorsMulticopter.cpp, read 2026-11-19)
local CAP_CEIL       = 1.0
local V_MIN, V_MAX   = 12.0, 17.2   -- plausible 4S resting voltage; outside this the reading is bad -> failsafe
local FILT_TAU_S     = 2.0     -- low-pass time constant of the resting voltage
local RISE_PER_S     = 0.02    -- cap may rise at most this per second (pack sagging slowly)
local FALL_PER_S     = 0.10    -- cap may fall at most this per second (voltage rose; falling is the rpm-safe direction, so fast)
local WRITE_MIN_MS   = 1000    -- parameter write throttle: at most one param:set per second
local WRITE_MIN_STEP = 0.003   -- and only if the cap moved by this much (or reached a clamp end)

local function clamp(x, lo, hi) return math.max(lo, math.min(hi, x)) end
local function cap_of(v) return clamp(V_LIMIT / v, CAP_FLOOR, CAP_CEIL) end

local vf = nil           -- filtered resting voltage
local bad = false
local cur = nil          -- cap commanded by the script (internal state)
local written = nil      -- cap last written to the parameter
local last_ms = nil
local last_write_ms = -100000
local last_msg = -100000

local function write_cap(c, now, force)
  if written ~= nil and not force then
    if now - last_write_ms < WRITE_MIN_MS then return end
    if math.abs(c - written) < WRITE_MIN_STEP and c ~= CAP_CEIL and c ~= CAP_FLOOR then return end
  end
  if param:set("Q_M_SPIN_MAX", c) then written = c; last_write_ms = now end
end

local function update()
  local now = millis():tofloat()
  local v = nil
  if battery:healthy(0) then v = battery:voltage_resting_estimate(0) end
  if v == nil or v ~= v or v < V_MIN or v > V_MAX then
    if not bad then gcs:send_text(4, "spin_cap: bad battery reading") end
    bad = true
    if arming:is_armed() and cur ~= nil then
      return update, UPDATE_MS                       -- armed: HOLD the last cap (no step in flight)
    end
    cur = STATIC_CAP                                 -- disarmed or no good reading yet: the static cap
    vf = nil
    if written ~= STATIC_CAP then write_cap(STATIC_CAP, now, true) end
    return update, UPDATE_MS
  end
  if bad then bad = false; gcs:send_text(6, "spin_cap: battery reading good again") end
  -- dt is capped so a held bad reading cannot be followed by a step in the cap (audit E4-16)
  local dt = last_ms and math.min((now - last_ms) * 0.001, 2 * UPDATE_MS * 0.001) or 0.0
  last_ms = now
  if vf == nil then vf = v else vf = vf + (v - vf) * dt / (FILT_TAU_S + dt) end
  local target = cap_of(vf)
  if cur == nil then
    cur = math.min(target, STATIC_CAP)             -- first pass: at or below the static cap, then ramp
    write_cap(cur, now, true)
  else
    if target > cur then cur = math.min(target, cur + RISE_PER_S * dt)
    else cur = math.max(target, cur - FALL_PER_S * dt) end
    write_cap(cur, now, false)
  end
  if now - last_msg >= 10000 then last_msg = now; gcs:send_text(6, string.format("spin_cap V %.2f cap %.3f", vf, cur)) end
  return update, UPDATE_MS
end

gcs:send_text(6, "spin_cap.lua loaded (D-277)")
return update, UPDATE_MS
