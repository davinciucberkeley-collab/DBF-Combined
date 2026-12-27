"""T-444 / AM-468: trial copy of run_fwd.py (b1ac12a6) with one key more: bothlost=<course, deg>: case trans, first turn of the lap: GPS and radio lost in the same moment when the ground track has turned that far; nobody acts any more, the record goes on until 15 s after the motors are off, 240 s at most. T-450: contact=<s after the script acts>:<s>[:<throttle stick, us>]: the radio is back for that long on the way down.
T-452 (the 21 flights of T-441): lose=<place>:<s>: the double loss elsewhere: down (middle of the leg flown with the wind behind), entry (the nose starts down), hover (position hold, height reached), home (on the way home as a hover), land (automatic landing), each <s> later.  first=radio:<s> | gps:<s>: that one goes first, the other so much later.
      radioback=<s after the script acts>: the radio is back for good and the pilot lands by hand.  gpsret=<s after the script acts>: the GPS is back.  gapat=<m>:<s>: in a landing by hand after a lost GPS the radio is gone for that long, from this height on.
QP-3 forward-flight SITL driver for concept A: ArduPlane SITL (JSON backend) + a_plant.py in fwd=1 mode (APC prop, full-alpha wing, elevons, fins).
usage: run_fwd.py <tag> case=<name> [key=value ...]        (venv python with pymavlink; env SCR as for run_case.py)
cases: trans    hover to alt0 (35 m, D-290), entry (held throttle, pre-climb, FBWA), cruise, optional chain=1: back-transition into wind, descent, QLAND
       land     hover at 20 m, QLAND (wind and heading from the keys)
       takeoff  wind from t=5 s, arm, climb in QHOVER to 12 m
       battL    battery low outbound on the racetrack leg at trig_d (default 117 m = 60 + 57.2, the CL-A-FENCE start point);  allfs  battery low + radio loss together just inside the fence, so the breach follows
       battH / battC   battery low in hover / in cruise;  rcH / rcC  RC loss in hover / cruise;  moH / moC  motor 1 out in hover / cruise
keys: fw_hold(s, FBWA override held after "Transition FW done", default 3.0, T-101) mass wind from(deg, wind FROM; belly = 0 = the flight direction) turb gust seed r(entry T/W, default window centre) preclimb(s, 1.0) vrest slip inst
      T-336: fence=0 (fence off; default as A.param) drag=low|mid|high clmax=<highest lift of the wing with straight elevons, 0.75>[:<stall angle, 17 deg>] (T-435) lua=0 (spin_cap.lua off; default on, as in flight) pack=fwd|fly (CG and inertia, default fly) bat_json=0 (constant battery voltage)
      landing=turn|nocap|all|off (T-352: lua/landing.lua, automatic landings in wind; default all = as flown; turn = the wind turn and the fence part only, nocap = all but the ground cap)
      desc(cruise down to this height during the laps, m; default 35 in case trans, 0 = off)  backbank(bank held for 3 s before the back-transition, deg, default 0)
      laps(racetrack laps in CRUISE before the back-transition or the failure, leg / bank from keys leg 120 and bank 30) trig_d(battL, allfs: distance from home at the failure, m)
      T-392: prof=1 (wind= is the hand reading at 2 m, stronger with height)  aim=<m past the end of the leg>  floor=<m: the pilot takes over below this height in CRUISE>  only=fence(nothing fails, the aircraft flies over the fence, the pilot does nothing)  cstk=<s: the pilot centres the throttle stick this long after the switch to CRUISE; negative = before, but never before the hand-over; 0 = at once (default); never = only before the next hover, and not at all in a flight that the autopilot ends itself>  asfail=<s after the CRUISE command: the airspeed sensor reads 2 m/s from then on>  landlua=<name of the landing script in lua/>
      T-435: landsw=1 (the pilot lands with the mode switch, position 2, not a command)  landsw=<s>:<s> (and breaks the landing off once)  backpos=2 (back to the hover with position 2)  stall=<throttle stick, us>:<s it stays there after the break>[:cruise] stallfrom=<stick before the switch, 1750> stallramp=<s from there to the first value, 3> stallsink=<s of sinking before the pilot reacts, 0.5> stallcr=<s in CRUISE after the stall with :cruise, 3> stallfull=<s of full back stick, 4> stallext=<m the leg starts farther downwind, 40> (test plan TP-11; stallfloor=45)  case gndrtl rtl_s=<s> (RTL on the ground)
      T-421: entry=script (lua/entry.lua sets the thrust and changes the modes, D-307)  entset=<NAME:VALUE;... changes its constants>  hot=0.97 (warm motors on every pack)  entstop=<ms: it stops there; enthard=1 without its clean-up>  entdead=1 (dies between READY and the switch)  entstk=<us: stick off the centre>  stuck=<s: how late the pilot sees that CRUISE did not come>  asat / rcat / entrtl=<s after the nose starts down: airspeed tube off / radio lost / mode switch to RTL>
      T-386: trig=down (battL: the warning in the middle of the leg flown with the wind behind)  abort=<s after "Transition FW done"> | <-s after the FBWA command, before the hand-over> | turn | down: the pilot breaks off
             the cruise there (case trans, chain=1)  gpsoff=<s after QLAND>  takeover=<s after that: the pilot lands by hand in QHOVER> (case land)  backmode=qhov (the return in QHOVER with centred sticks for back_s seconds, as after a GPS loss; default QLOITER)
      speedup  chain  yawcmd(s of full yaw stick to go edge-on after the back-transition, default 0) es5 es6 tmax P:NAME=VALUE (SITL param override)
Outputs: runs/<tag>/ (fwd.csv from the plant, result.json) and one line in results_fwd.jsonl."""
import random
import json, math, os, re, subprocess, sys, time
from pymavlink import mavutil

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import a_aero as AE
SCR = os.environ["SCR"]; SITL = os.path.join(SCR, "sitl")
tag = sys.argv[1]
kv = dict(a.split("=", 1) for a in sys.argv[2:] if not a.startswith("P:"))
pov = dict(a[2:].split("=", 1) for a in sys.argv[2:] if a.startswith("P:"))
case = kv.get("case", "trans"); MASS = float(kv.get("mass", 1.50)); INST = int(kv.get("inst", 0))
run = os.path.join(HERE, "runs", tag); os.makedirs(run, exist_ok=True)
for f in os.listdir(run):
    if f in ("eeprom.bin", "mav.parm", "cmd.json", "result.json") or f.endswith(".log") or f.endswith(".csv") or f.endswith(".events.json"):
        try: os.remove(os.path.join(run, f))
        except OSError: pass

# ---------------------------------------------------------------- parameters: A.param minus board-only lines, plus SIM-only overrides
PARAM = os.path.join(HERE, "..", "A.param")
SKIP = ["SERVO_BLH", "SERVO_DSHOT", "SERIAL", "RSSI", "INS_HNTCH", "INS_LOG", "BATT_VOLT_MULT", "BATT_AMP_PERVLT", "ARSPD_", "COMPASS", "INS_POS", "GPS1_POS", "AHRS_ORIENTATION",
        "RC9_OPTION", "RC5_OPTION", "RC_OPTIONS", "FLTMODE_CH", "FLTMODE", "Q_M_PWM_TYPE", "BRD_", "INITIAL_MODE"]
# T-336 (audit E4-9): fence, throttle failsafe and battery monitor from A.param in every run, as in flight. Only the analog scaling (BATT_VOLT_MULT, BATT_AMP_PERVLT) follows the simulated sensor.
# T-151A optional: NOTCH1=1 in the environment loads the INS_HNTCH_* bank from A.param (default: skipped, as before)
if os.environ.get("NOTCH1") == "1": SKIP = [p for p in SKIP if p != "INS_HNTCH"]
# T-336: where the simulator default file (src/quadplane.parm) differs from the firmware defaults and A.param is silent, use the firmware default, as the aircraft does
d = dict(FBWB_CLIMB_RATE="2", RC1_MIN="1100", RC1_MAX="1900", AUTOTUNE_LEVEL="6")
for ln in open(PARAM, encoding="utf-8"):
    s = ln.strip()
    if not s or s.startswith("#") or "," not in s: continue
    k, v = [x.strip() for x in s.split(",", 1)]
    if any(k.startswith(p) for p in SKIP): continue
    d[k] = v
# T-404 m9: ARMING_CHECK=0 does nothing in 4.7 (it is ARMING_SKIPCHK now); the pre-arm checks are skipped because the arm command carries the force code 21196
over = dict(Q_M_PWM_TYPE=0, ARSPD_TYPE=100, ARSPD_USE=1, ARSPD_AUTOCAL=0, ARMING_CHECK=0, FLTMODE_CH=6, FLTMODE1=17, FLTMODE2=19 if kv.get("entry") == "script" else 5,
            FLTMODE3=19 if kv.get("entry") == "script" else 7, FLTMODE4=18, FLTMODE5=11, FLTMODE6=19, SERVO5_MIN=1000, SERVO5_MAX=2000, SERVO6_MIN=1000, SERVO6_MAX=2000, SIM_SPEEDUP=1,
            BATT_VOLT_MULT=10.1, BATT_AMP_PERVLT=17, SIM_BATT_VOLTAGE=float(kv.get("vrest", 14.92)), FS_GCS_ENABL=0, SIM_RC_FAIL=0, RNGFND1_TYPE=0, EK3_ENABLE=1)
if kv.get("fence", "1") == "0": over["FENCE_ENABLE"] = 0
over.update(pov)
d.update({k: str(v) for k, v in over.items()})
dfile = os.path.join(run, "A_sitl.parm")
open(dfile, "w").write("\n".join(f"{k} {v}" for k, v in d.items()) + "\n")
P = lambda k, dflt: float(d.get(k, dflt))
SPIN_MIN, SPIN_MAX, EXPO_T, THEXPO = P("Q_M_SPIN_MIN", 0.15), P("Q_M_SPIN_MAX", 0.9), P("Q_M_THST_EXPO", 0.55), P("Q_THROTTLE_EXPO", 0.2)
LUA = kv.get("lua", "1") == "1"                          # T-336: the voltage-scheduled spin cap flies on the aircraft, so it is on by default
_sd = os.path.join(run, "scripts"); _sl = os.path.join(_sd, "spin_cap.lua")
if LUA:
    os.makedirs(_sd, exist_ok=True); open(_sl, "w", newline="\n").write(open(os.path.join(HERE, "lua", "spin_cap.lua"), encoding="utf-8").read())
elif os.path.exists(_sl): os.remove(_sl)
LAND = {"off": ""}.get(kv.get("landing", "all"), kv.get("landing", "all"))                              # T-352: landing=turn|nocap|all[:H_MAX] loads lua/landing.lua; a larger H_MAX (m) is for the wrong-trigger test only
_ll = os.path.join(_sd, "landing.lua")
if LAND:
    _w, _, _h = LAND.partition(":"); assert _w in ("turn", "nocap", "all"), "landing=" + _w; _t = open(os.path.join(HERE, "lua", kv.get("landlua", "landing") + ".lua"), encoding="utf-8").read()
    for _k, _on in (("GROUND", _w == "all"), ("BRAKE", _w in ("nocap", "all"))):
        _o = "local %-7s = true" % _k; assert _t.count(_o) == 1, _k; _t = _t.replace(_o, "local %-7s = %s" % (_k, "true" if _on else "false"))
    for _k, _o, _n in (("hvf", 'local HFENCE  = "home"', 'local HFENCE  = "%s"'), ("hcap", "local HCAP    = 0", "local HCAP    = %s"), ("hcapa", "local HCAPA   = 0", "local HCAPA   = %s"), ("guard", "local SENSOR  = true", "local SENSOR  = %s"), ("soft", "local SOFT    = true", "local SOFT    = %s"), ("lean2", "local LEAN2   = 0", "local LEAN2   = %s")):      # T-395: hvf=land, hcap=<deg>, guard=false
        if _k in kv: assert _t.count(_o) == 1, _k; _t = _t.replace(_o, _n % kv[_k])
    for _x in [x for x in kv.get("luaset", "").split(";") if x]:      # T-400: luaset=NAME:VALUE;... changes one "local NAME = value" line of the landing script
        _k, _v = _x.split(":"); _t, _n = re.subn(r"(?m)^(local %s\s*= )\S+" % _k, r"\g<1>" + _v, _t); assert _n == 1, _x
    if _h: assert _t.count("local H_MAX   = 3.0") == 1; _t = _t.replace("local H_MAX   = 3.0", "local H_MAX   = %s" % float(_h))
    QUIET = bool(re.search(r"local quiet = (lost or )?auto or armed and m == LQLAND", _t))      # T-407: the fence only reports in the circle down after a low battery; read from the script that is loaded, not from an argument
    os.makedirs(_sd, exist_ok=True); open(_ll, "w", newline="\n").write(_t)
elif os.path.exists(_ll): os.remove(_ll)
if not LAND: QUIET = False
QLOITER_ID = 19; AUTO = kv.get("entry") == "script"; _le = os.path.join(_sd, "entry.lua")      # T-421: entry=script: lua/entry.lua sets the thrust of the forward transition and switches to CRUISE; the pilot moves one switch and never the throttle stick
if AUTO:
    _t = open(os.path.join(HERE, "lua", kv.get("entlua", "entry") + ".lua"), encoding="utf-8").read()
    if "r" in kv and "GAIN:" not in kv.get("entset", "") and abs(float(kv["r"]) - 1.37) > 0.004: _t, _n = re.subn(r"(?m)^(local GAIN\s*= )\S+", r"\g<1>%.3f" % (1.51 + (float(kv["r"]) - 1.37) * 1.443), _t); assert _n == 1      # r=<asked thrust over weight>: 0.0144 in the factor for 0.01 in the thrust (plant model)
    for _x in [x for x in kv.get("entset", "").split(";") if x]: _k, _v = _x.split(":"); _t, _n = re.subn(r"(?m)^(local %s\s*= )\S+" % _k, r"\g<1>" + _v, _t); assert _n == 1, _x      # entset=NAME:VALUE;... changes one constant
    if "entstop" in kv: _a = "local m, now = vehicle:get_mode(), millis():tofloat()\n"; assert _t.count(_a) == 1; _t = _t.replace(_a, _a + "  if t0 and now - t0 >= %d then error('stop test') end\n" % float(kv["entstop"])).replace("local ok, err = pcall(step)", "local ok, err = true, step()") if kv.get("enthard") else _t.replace(_a, _a + "  if t0 and now - t0 >= %d then error('stop test') end\n" % float(kv["entstop"]))      # entstop=<ms after the entry>: the script stops there; enthard=1: without its own clean-up
    if "entlag" in kv: _f, _d = [float(x) for x in kv["entlag"].split(":")]; _a = "local m, now = vehicle:get_mode(), millis():tofloat()\n"; assert _t.count(_a) == 1; _t = _t.replace(_a, _a + "  if t0 and now - t0 >= %d and now - t0 < %d then return end\n" % (_f, _f + _d))      # T-422 E1: entlag=<ms after the switch>:<ms>: the script does nothing for that long, as if the autopilot had no time for it
    if "entdead" in kv: _a = "local m, now = vehicle:get_mode(), millis():tofloat()\n"; assert _t.count(_a) == 1; _t = _t.replace(_a, _a + "  if slot == QSTAB and since and now - since >= STEADY_MS + 1000 then error('stop test') end\n").replace("local ok, err = pcall(step)", "local ok, err = true, step()")      # entdead=1: the script dies without its own clean-up between "ready" and the switch
    open(_le, "w", newline="\n").write(_t)
elif os.path.exists(_le): os.remove(_le)
RC3 = (P("RC3_MIN", 988), P("RC3_MAX", 2012), P("RC3_DZ", 30))

# ---------------------------------------------------------------- plant config
W_N = MASS * 9.81
vrest = float(kv.get("vrest", 14.92))
wind = float(kv.get("wind", 0.0)); wfrom = float(kv.get("from", 0.0))
cfg = dict(out=os.path.join(run, "case"), fwd=1, mass=MASS, cant_deg=float(kv.get("cant", 17.0)), arm=1.2, wind=wind, wind_from_deg=wfrom, gust=float(kv.get("gust", 0)) if case != "trans" else 0.0,
           gust_at=float(kv.get("gust_at", 20)), turb=float(kv.get("turb", 0)), seed=int(kv.get("seed", 1)), inst=INST, vrest=vrest, slip=float(kv.get("slip", 0)),
           es5=float(kv.get("es5", 1)), es6=float(kv.get("es6", -1)), cmd_file=os.path.join(run, "cmd.json"), max_t=float(kv.get("tmax", 900)),
           wind_alt=float(kv.get("wind_alt", 0.8 * float(kv.get("alt0", 35.0)))))
if case == "takeoff": cfg["wind_t0"] = 5.0
if case == "land": cfg["wind_alt"] = 14.0
if "elv_scale" in kv: cfg["elv_scale"] = float(kv["elv_scale"])
for _k in ("drag", "pack", "clmax"):
    if _k in kv: cfg[_k] = kv[_k]
for _k in ("cgy", "cgz", "stx", "mir"):                    # T-364: CG off the centre planes (CAD axes, mm), arm end x (m), mirrored side gusts; default = cad_mass.json
    if _k in kv: cfg[_k] = float(kv[_k])
if "mu" in kv: cfg["mu_ground"] = float(kv["mu"])          # T-352: ground friction (default 0.6) and half stance belly to back (default 0.18 m)
if "foot_z" in kv: cfg["foot_z"] = float(kv["foot_z"])
if "hot" in kv: cfg["hot"] = float(kv["hot"])
if "prof" in kv: cfg["wind_prof"] = int(kv["prof"])        # T-392: wind= is the hand reading at 2 m, stronger with height
if "bat_json" in kv: cfg["bat_json"] = int(kv["bat_json"])
if "cm0" in kv: cfg["cm0"] = float(kv["cm0"])          # T-101 D-253: section Cm0 override (default off)
if "cg" in kv: cfg["cg_aft"] = float(kv["cg"]) * 1e-3     # CG aft of the LE, mm (pack trim ends), re-references the aero arms (a_aero.set_cg)

# ---- static thrust model for the entry throttle (same functions the plant uses)
CANT = math.radians(float(kv.get("cant", 17.0)))   # D-195: was 16 (D-189 moved the cant to 17)
HOT = float(kv.get("hot", 0.97 if vrest < 15.5 else 1.0))      # T-419: key hot=0.97: warm motors also on a pack over 15.5 V (the plant drops the 3 % there by itself)
def static(u):
    vb = vrest
    for _ in range(20):
        rpm, T, Q, I = AE.motor(u * vb, 0.0); ib = u * vb * I / 0.98 / vb
        vb = vrest - 0.030 * (4 * ib + 0.5)
    return 4 * T * AE.DER * AE.DOWNLOAD * HOT * math.cos(CANT), vb, 4 * ib + 0.5
def u_for_ratio(r):
    lo, hi = 0.05, 1.0
    for _ in range(40):
        m = 0.5 * (lo + hi); lo, hi = (m, hi) if static(m)[0] < r * W_N else (lo, m)
    return 0.5 * (lo + hi)
def throttle_curve(thr_mid, alpha, x):
    def expo(a, t): return (1 - a) * t + a * t ** 3
    a2 = min(max(alpha + 1.25 * (1 - alpha) * (0.5 - thr_mid) / 0.5, 0), 1)
    if x < 0.5: return thr_mid * (1 + expo(alpha, -1 + 2 * x))
    x = x
    return thr_mid + (1 - thr_mid) * expo(a2, 2 * x - 1)
STICK_CAL = 0.994      # T-372: with the hover throttle set and not learned (Q_M_HOVER_LEARN 0) the stick needs 0.994. The 1.018 of T-336 was fitted while the FC was still learning: windy flights entered 2.3 to 3.2 % over the asked thrust (mechanism/out/T352_tip/entry_all.json)
def stick_for(u_out, thr_mid):
    """plant duty u -> mixer actuator -> thrust-space throttle -> stick PWM (QSTABILIZE, Q_M_THST_EXPO / Q_THROTTLE_EXPO of A.param)."""
    a = min(max((u_out - SPIN_MIN) / (SPIN_MAX - SPIN_MIN), 0), 1)
    vmax, vmin = P("Q_M_BAT_VOLT_MAX", 0), P("Q_M_BAT_VOLT_MIN", 0)          # T-336: motor voltage compensation (Q_M_BAT_VOLT_*), active now that the battery monitor is on
    bv = min(max(vrest, vmin), vmax) / vmax if vmax > 0 and P("BATT_MONITOR", 0) > 0 else 1.0
    a *= bv * STICK_CAL; t = EXPO_T * a * a + (1 - EXPO_T) * a          # the FC multiplies by 1 / lift_max before and by lift_max inside the thrust curve, so only the division by the voltage ratio is left (checked in T336_roll100)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = 0.5 * (lo + hi); lo, hi = (m, hi) if throttle_curve(thr_mid, THEXPO, m) < t else (lo, m)
    x = 0.5 * (lo + hi); lo_pwm = RC3[0] + RC3[2]
    return int(round(lo_pwm + x * (RC3[1] - lo_pwm)))
def spin_cap(v):
    """Q_M_SPIN_MAX schedule of sitl/lua/spin_cap.lua: V_limit / V_rest between 0.90 and 1.0 (params-A.json prop.v_limit); lua=0: the static A.param value."""
    return min(1.0, max(0.90, AE.pv("prop", "v_limit") / v)) if LUA else P("Q_M_SPIN_MAX", 0.94)
def window(m):
    """entry window of MASS-GATE / D184: low edge 1.33 W, high edge 0.80 x T/W at the scheduled spin cap (D-277; audit V4-M1: was the retired 0.90 cap)."""
    tw_cap = static(spin_cap(vrest))[0] / W_N
    return 1.33, 0.80 * tw_cap

# ---------------------------------------------------------------- start plant + SITL
import prearm_check; CARD = os.path.join(run, "scripts"); prearm_check.scripts_fit(CARD)      # T-448: a script the autopilot would not load stops the run here
plant = subprocess.Popen([sys.executable, os.path.join(HERE, "a_plant.py"), json.dumps(cfg)], stdout=open(os.path.join(run, "plant.log"), "w"), stderr=subprocess.STDOUT)
time.sleep(1.5)
env = dict(os.environ); env["PATH"] = SITL + os.pathsep + env["PATH"]
args = [os.path.join(SITL, "ArduPlane.elf"), "--model", "JSON:127.0.0.1", "--defaults", os.path.join(SCR, "src", "quadplane.parm") + "," + dfile,
        "--home", "37.9150,-122.3340,5,0", "--speedup", kv.get("speedup", "6"), "--wipe", "-I%d" % INST]
sitl = subprocess.Popen(args, cwd=run, env=env, stdout=open(os.path.join(run, "sitl.log"), "ab"), stderr=subprocess.STDOUT)
time.sleep(2)
m = mavutil.mavlink_connection("tcp:127.0.0.1:%d" % (5760 + 10 * INST), source_system=255)
m.wait_heartbeat(timeout=60)
for i in range(13): m.mav.request_data_stream_send(m.target_system, m.target_component, i, 10, 1)
rc = [1500, 1500, 1000, 1500, 1000, 1556, 1500, 1500, 1000]
batt = []; far = [0.0]; desc = [None]
st = dict(pn=0.0, pe=0.0, hdg=0.0, alt=0.0, armed=False, mode=None, t=0.0, asp=0.0, gs=0.0, pitch=0.0, thr=0.0, crs=0.0)
events = []; last = [0.0]; send_rc = [True]
MODES = {17: "QSTAB", 5: "FBWA", 7: "CRUISE", 18: "QHOVER", 11: "RTL", 19: "QLOITER", 20: "QLAND", 21: "QRTL", 6: "RTL?", 0: "MANUAL", 2: "STAB"}
mode_log = []
GPW = [float(x) for x in kv["gpsw"].split(",")] if "gpsw" in kv else None; gw = [0.0, 0.0, 0.0, random.Random(int(kv.get("seed", 1)) + 1000)]      # T-388: gpsw=<sigma m>,<time constant s>: slow wander of the GPS position on both axes (first order), written as SIM_GPS1_GLTCH_X / _Y, degrees
def pump(block=0.02):
    if GPW and st["t"] - gw[0] >= 0.5:
        a = math.exp(-(st["t"] - gw[0]) / GPW[1]); gw[0] = st["t"]
        for k, n in ((1, "X"), (2, "Y")):
            gw[k] = a * gw[k] + GPW[0] * math.sqrt(1 - a * a) * gw[3].gauss(0, 1); m.mav.param_set_send(m.target_system, m.target_component, ("SIM_GPS1_GLTCH_" + n).encode(), gw[k] / (111319.5 * (1.0 if n == "X" else math.cos(math.radians(37.915)))), 9)
    if send_rc[0] and time.time() - last[0] > 0.04:
        m.mav.rc_channels_override_send(m.target_system, m.target_component, *rc[:8], rc[8], *([0] * 9)); last[0] = time.time()
    msg = m.recv_match(blocking=True, timeout=block)
    if msg is None: return
    t = msg.get_type()
    if t == "HEARTBEAT" and msg.get_srcSystem() == m.target_system:
        if msg.custom_mode != st["mode"]: mode_log.append((round(st["t"], 2), MODES.get(msg.custom_mode, msg.custom_mode)))
        st["mode"] = msg.custom_mode; st["armed"] = bool(msg.base_mode & 128)
    elif t == "GLOBAL_POSITION_INT": 
        st["alt"] = msg.relative_alt / 1000.0
        st["pn"] = (msg.lat * 1e-7 - 37.9150) * 111319.5; st["pe"] = (msg.lon * 1e-7 + 122.3340) * 111319.5 * math.cos(math.radians(37.915))
        far[0] = max(far[0], math.hypot(st["pn"], st["pe"])); st["crs"] = math.degrees(math.atan2(msg.vy, msg.vx))
        if desc[0] is not None:                              # T-336: descent in CRUISE by the pitch stick (full forward = FBWB_CLIMB_RATE down) until the target height
            if st["alt"] > desc[0] + 1.5: rc[1] = 1100
            else: rc[1] = 1500; desc[0] = None; mk["t_low"] = st["t"]; mk["alt_low"] = st["alt"]
    elif t == "BATTERY_STATUS":
        if not batt or st["t"] - batt[-1][0] >= 2.0: batt.append([round(st["t"], 1), msg.voltages[0] / 1000.0, msg.current_battery / 100.0, msg.current_consumed])
    elif t == "ATTITUDE": st["t"] = msg.time_boot_ms / 1000.0; st["pitch"] = math.degrees(msg.pitch); st["hdg"] = math.degrees(msg.yaw)
    elif t == "VFR_HUD": st["asp"] = msg.airspeed; st["gs"] = msg.groundspeed; st["thr"] = msg.throttle
    elif t == "STATUSTEXT": events.append([round(st["t"], 2), msg.text])
    elif t == "SIMSTATE": truth(msg)
tru = []                                                    # T-387: what a pilot on the ground sees: true position and heading of the belly (SIMSTATE is the simulator's truth, not the autopilot's estimate)
def truth(msg):
    lat, lng = (msg.lat, msg.lng); lat, lng = (lat * 1e-7, lng * 1e-7) if abs(lat) > 1000 else (lat, lng); cr, sr, cp, sp, cy, sy = math.cos(msg.roll), math.sin(msg.roll), math.cos(msg.pitch), math.sin(msg.pitch), math.cos(msg.yaw), math.sin(msg.yaw)
    tru.append((st["t"], (lat - 37.9150) * 111319.5, (lng + 122.3340) * 111319.5 * math.cos(math.radians(37.915)), (cr * sp * cy + sr * sy, cr * sp * sy - sr * cy), (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy)))
    if len(tru) > 400: del tru[:200]
FLOOR = float(kv.get("floor", 0)); ASF = float(kv.get("asfail", 0)); CSTK = 1e9 if kv.get("cstk") == "never" else float(kv.get("cstk", 0))      # T-418
def stick_then(sec):
    """T-418: the FBWA hold before the switch to CRUISE; with cstk < 0 the pilot centres the throttle stick that long before the switch"""
    run_for(sec + min(0.0, max(-sec, CSTK)))
    if CSTK < 0 and "t_guard" not in mk: rc[2] = 1500; mk["t_stickc"] = st["t"]; run_for(min(sec, -CSTK))
def run_for(sec, cond=None, wall=1500):
    t0 = st["t"]; w0 = time.time()
    while st["t"] - t0 < sec and time.time() - w0 < wall and plant.poll() is None:
        pump()
        if 0 < CSTK < 1e8 and "t_cruise_mode" in mk and "t_stickc" not in mk and "t_back" not in mk and st["t"] - mk["t_cruise_mode"] >= CSTK: rc[2] = 1500; mk["t_stickc"] = st["t"]
        if ASF and "t_cruise_mode" in mk and "t_asfail" not in mk and st["t"] - mk["t_cruise_mode"] >= ASF: mk["t_asfail"] = st["t"]; setp("SIM_ARSPD_FAIL", 2)      # T-393: key asfail=<s after the CRUISE command>: the airspeed tube comes off, the sensor reads 2 m/s from then on
        if ASAT and "t_fbwa" in mk and "t_asfail" not in mk and st["t"] - mk["t_fbwa"] >= ASAT: mk["t_asfail"] = st["t"]; setp("SIM_ARSPD_FAIL", 2)      # T-421: key asat=<s after the entry>: the tube comes off while the nose is coming down
        if ASLOW and "t_cruise_mode" in mk and "t_aslow" not in mk and st["t"] - mk["t_cruise_mode"] >= ASLOW[0]: mk["t_aslow"] = st["t"]; setp("SIM_ARSPD_RATIO", ASLOW[1])      # T-400: key aslow=<s after the CRUISE command>:<ratio>: the tube is partly blocked from then on
        if ASRTL and "t_asfail" not in mk and any(str(x[1]) == "RTL" and st["t"] - x[0] >= ASRTL for x in mode_log): mk["t_asfail"] = st["t"]; setp("SIM_ARSPD_FAIL", 2)      # T-400: key asrtl=<s after RTL starts>: the tube fails on the way home
        if FLOOR and "t_cruise_mode" in mk and "t_back" not in mk:            # T-392: key floor=<m>: below this height in CRUISE the pilot takes over 1 s later (backmode says into which hover mode); every wait of the laps ends at once
            if st["alt"] < FLOOR and "t_floor" not in mk: mk["t_floor"] = st["t"]; mk["alt_floor"] = st["alt"]
            if "t_floor" in mk and st["t"] - mk["t_floor"] >= 1.0: return True
        if "t_back" not in mk and "t_guard" not in mk and any("hover now" in e[1] for e in events): mk["t_guard"] = st["t"]; mk["alt_guard"] = st["alt"]      # T-395: the script went to hover by itself; 2 s later the pilot centres the sticks and moves the switch to QLOITER
        if case == "trans" and send_rc[0] and "t_guard" in mk and "t_back" not in mk and st["t"] - mk["t_guard"] >= 2.0: return True
        if cond and cond(): return True
    return False
def seen(sub, since=0.0): return any(sub in e[1] and e[0] >= since for e in events)
def getp(name):
    for _ in range(3):
        m.mav.param_request_read_send(m.target_system, m.target_component, name.encode(), -1)
        t0 = time.time()
        while time.time() - t0 < 2:
            msg = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=1)
            if msg and msg.param_id == name: return msg.param_value
    return None
def setp(name, v):
    m.mav.param_set_send(m.target_system, m.target_component, name.encode(), float(v), 9); time.sleep(0.2)
def cmd(**kw):
    c = {}
    try: c = json.load(open(os.path.join(run, "cmd.json")))
    except Exception: pass
    c.update(kw); json.dump(c, open(os.path.join(run, "cmd.json"), "w")); os.utime(os.path.join(run, "cmd.json"), None)

QSTAB, FBWA, CRZ, QHOV, RTLm, QLOI = 1100, 1300, 1425, 1556, 1685, 1817
res = dict(tag=tag, landing=LAND or "off", fence_quiet_low_battery=QUIET, args=sys.argv[2:], case=case, mass=MASS, cfg=cfg, marks={}, scripts=sorted(os.listdir(CARD)) if os.path.isdir(CARD) else [])      # T-449 G4: what was on the card
mk = res["marks"]
def bank_pwm(deg):
    """roll stick for a bank demand, deg (right positive); RC1 range as loaded (A.param or the firmware default)"""
    r1 = P("RC1_MAX", 1900) - 1500 - P("RC1_DZ", 30)
    return int(1500 + math.copysign(P("RC1_DZ", 30) + r1 * abs(deg) / P("ROLL_LIMIT_DEG", 45), deg)) if deg else 1500
STEER = kv.get("steer", "0") == "1"                      # T-354 (review T-342 B1): the pilot holds the laps on home. Each turn ends when the ground track points at the end of the next leg; the two legs lie one turn radius either side of home
SIDE = -1.0 if kv.get("side") == "left" else 1.0; LANE = SIDE * float(kv.get("lane", 57.2))   # T-363: side=left flies left-hand laps (flight card: first turn into the wind)                       # m, 18 m/s and 30 deg bank: v^2 / (g tan 30), as CL-A-FENCE
BACK = float(kv.get("back", 0)); ASLOW = [float(x) for x in kv["aslow"].split(":")] if "aslow" in kv else None; ASRTL = float(kv.get("asrtl", 0))
ASAT = float(kv.get("asat", 0))
AIM = float(kv.get("aim", 0))                            # T-392: the pilot aims this much past the end of the next leg, m. With a leg shorter than the turn radius the end itself lies inside the turn circle and the turn never ends (T390_g1-p3_b25_a340)
from pilot_turn import TurnEnd
def turn_to(pn, pe, stick, lead=15.0):
    """right turn until the ground track is within `lead` deg of the bearing to (pn, pe); CRUISE then holds the ground track"""
    T = TurnEnd(st["crs"], SIDE, lead); done = lambda: T.step(st["crs"], math.degrees(math.atan2(pe - st["pe"], pn + math.copysign(AIM, pn) - st["pn"])))      # T-413: pilot_turn.py, with its test
    rc[0] = stick; t0 = st["t"]; ok = run_for(30, done); rc[0] = 1500; mk.setdefault("turns", []).append([round(st["t"] - t0, 1), "in line" if ok else "30 s over"])      # T-417 T8: seconds and end of every turn
def steered(laps, half, stick):
    """northbound leg on the west lane, southbound leg on the east lane, right turns"""
    run_for(60, lambda: st["pn"] >= half); turn_to(-half, LANE, stick)
    for i in range(laps):
        run_for(60, lambda: st["pn"] <= -half); turn_to(half, -LANE, stick)
        if i < laps - 1: run_for(60, lambda: st["pn"] >= half); turn_to(-half, LANE, stick)
    run_for(60, lambda: st["pn"] >= 0)
def racetrack(laps):
    """T-336: laps in CRUISE mode by the pilot's roll stick (right turns): straight to +-leg / 2 from home, then a half turn at the bank angle; ends northbound at the home crossing."""
    half = 0.5 * float(kv.get("leg", 120)); stick = bank_pwm(SIDE * float(kv.get("bank", 30)))
    if STEER: return steered(laps, half, stick)
    def half_turn():
        acc = [0.0, st["hdg"]]
        def done():
            d_ = (st["hdg"] - acc[1] + 180) % 360 - 180; acc[0] += d_; acc[1] = st["hdg"]; return abs(acc[0]) >= 165
        rc[0] = stick; t0 = st["t"]; ok = run_for(30, done); rc[0] = 1500; mk.setdefault("turns", []).append([round(st["t"] - t0, 1), "in line" if ok else "30 s over"])      # T-417 T8: seconds and end of every turn
    for _ in range(laps):
        run_for(60, lambda: st["pn"] >= half); half_turn()
        run_for(60, lambda: st["pn"] <= -half); half_turn()
    run_for(60, lambda: st["pn"] >= 0)
def fly_to(where):
    """T-386: from the home crossing to the end of the northbound leg (leg), the top of the turn that follows (turn) or the middle of the southbound leg (down)"""
    half = 0.5 * float(kv.get("leg", 120)); stick = bank_pwm(SIDE * float(kv.get("bank", 30)))
    run_for(40, lambda: st["pn"] >= half)
    if where == "turn": rc[0] = stick; n0 = st["t"]; run_for(15, lambda: st["t"] - n0 > 1 and 75 <= (SIDE * st["crs"]) % 360 <= 105); rc[0] = 1500
    if where == "down": turn_to(-half, LANE, stick); run_for(40, lambda: st["pn"] <= 0)
def edge_error(ax, wind_from, off=0.0):
    """T-427: how far the belly has to turn, deg (clockwise from above is plus), until a wing tip points into the wind; the nearer of the two tips. off: how far beside it the pilot stops"""
    b = math.degrees(math.atan2(ax[1], ax[0])); e = [(wind_from + s * 90 + off - b + 180) % 360 - 180 for s in (-1, 1)]
    return min(e, key=abs)
class WaitRule:
    """T-427: the pilot stops with the feet about 1 m up, goes down only after the drift has been under `calm` for 1 s, and climbs back when it grows over `stop` before the touch. After `most` s he lands anyway."""
    def __init__(self, gate=1.3, calm=0.3, stop=0.5, most=40.0): self.gate, self.calm, self.stop, self.most = gate, calm, stop, most; self.go = False; self.t_ok = self.t_first = None; self.backs = 0; self.forced = False
    def climb(self, t, alt, v, sink):
        """wanted climb rate, m/s, from the time, the height of the CG over the ground and the drift the pilot sees"""
        if self.t_first is None:
            if alt > self.gate: return -sink
            self.t_first = t
        if self.forced or alt < 0.4: return -sink
        if t - self.t_first > self.most: self.forced = True; return -sink
        if self.go and v > self.stop: self.go = False; self.t_ok = None; self.backs += 1
        if not self.go:
            self.t_ok = (self.t_ok if self.t_ok is not None else t) if v < self.calm else None
            if self.t_ok is not None and t - self.t_ok >= 1.0: self.go = True
        if self.go: return -sink
        return 0.3 if alt < self.gate - 0.15 else 0.0
def both_lost(deg):
    """T-444: north leg, first turn, then the loss when the ground track has turned that far"""
    stick = bank_pwm(SIDE * float(kv.get("bank", 30))); run_for(60, lambda: st["pn"] >= 0.5 * float(kv.get("leg", 120))); rc[0] = stick
    res["turned"] = run_for(30, lambda: deg <= (SIDE * st["crs"]) % 360 <= deg + 60); lose()
def lose_at(*places):
    """T-452: key lose=<place>:<s>. Called at each place of the flight that can start it; `places` names those that this call stands for"""
    what, _, sec = kv.get("lose", "").partition(":")
    if what not in places: return
    if what == "down": fly_to("down")
    if what in ("home", "land"): res["lose_mode"] = run_for(300, lambda: st["mode"] == (21 if what == "home" else 20)); assert res["lose_mode"], what + " never came"
    run_for(float(sec)); lose()
def switch_off(what):
    """one of the two, by one message without the wait of setp, which is 1.6 s of flight at speed 8"""
    if what == "radio": send_rc[0] = False
    mk["t_rcloss" if what == "radio" else "t_gps"] = st["t"]; name, v = ("SIM_RC_FAIL", 1) if what == "radio" else ("SIM_GPS1_ENABLE", 0)
    m.mav.param_set_send(m.target_system, m.target_component, name.encode(), float(v), 9)
def lose():
    """GPS and radio off, together or one after the other (first=). st["pn"], st["pe"] are the autopilot's guess from the loss of the GPS on: read the place from case.fwd.csv. Nobody acts any more but for contact=, radioback=, gpsret=; the record goes on until 15 s after the motors are off, 240 s at most"""
    one, _, gap = kv.get("first", "both").partition(":"); mk["t_loss1"] = st["t"]; mk["alt_gps"] = st["alt"]; mk["d_gps"] = math.hypot(st["pn"], st["pe"]); mk["crs_gps"] = st["crs"]
    if one == "both": switch_off("gps"); switch_off("radio")
    else:
        switch_off(one); wait = float(gap)
        if one == "gps": run_for(2.0); wait -= 2.0; desc[0] = None; rc[0] = rc[1] = 1500      # the script says GPS LOST after 1 s, the pilot lets go of the sticks 1 s later
        run_for(wait); switch_off("gps" if one == "radio" else "radio")
    mk["t_both"] = st["t"]; acts = lambda: seen("GPS+RADIO LOST") or not st["armed"]
    if "contact" in kv: contact(*[float(x) for x in kv["contact"].split(":")])
    if "gpsret" in kv and run_for(60, acts): run_for(float(kv["gpsret"])); m.mav.param_set_send(m.target_system, m.target_component, b"SIM_GPS1_ENABLE", 1.0, 9); mk["t_gpsret"] = st["t"]
    if "radioback" in kv and run_for(60, acts): run_for(float(kv["radioback"])); desc[0] = None; rc[0:4] = [1500] * 4; rc[5] = QHOV; mk["t_radioback"] = st["t"]; send_rc[0] = True; pilot_lands(vz=1.0); mk["t_off"] = st["t"]; raise SystemExit(0)
    run_for(240, lambda: not st["armed"]); mk["t_off"] = st["t"]; res["armed_end"] = st["armed"]; run_for(15); raise SystemExit(0)
def contact(after, sec, thr=1500):
    """T-450: key contact=<s after the script acts>:<s>: the radio is back for a moment on the way down. Only frames of the pilot's radio for that long; SIM_RC_FAIL stays 1, because the simulator's own receiver would send throttle 0 and switch position 1.
    The pilot has done what the flight card says after GPS LOST: sticks centred, switch on QHOVER. So the autopilot sees a moved switch in the contact. T-452: thr: the pilot's throttle stick meanwhile"""
    if not run_for(60, lambda: seen("GPS+RADIO LOST") or not st["armed"]) or run_for(after, lambda: not st["armed"]) or not st["armed"]: return
    desc[0] = None; rc[0:4] = [1500] * 4; rc[2] = int(thr); rc[5] = QHOV; mk["t_contact"] = st["t"]; mk["alt_contact"] = st["alt"]
    send_rc[0] = True; run_for(sec); send_rc[0] = False; mk["t_contact_end"] = st["t"]
class RadioGap:
    """T-452: gapat=<m>:<s>: in the landing by hand the radio goes at this height and is back so many seconds later. step(t, alt) gives "off" and "on" once each"""
    def __init__(self, txt): self.h, self.sec = (float(x) for x in txt.split(":")); self.t0 = None; self.done = False
    def step(self, t, alt):
        if self.t0 is None:
            if alt < self.h: self.t0 = t; return "off"
        elif not self.done and t - self.t0 >= self.sec: self.done = True; return "on"
def lean_cap(alt, lim, soft):
    """T-428b: gentle=10: above 10 m the pilot leans 10 deg at most instead of 20, from 5 to 10 m a straight line between the two"""
    if soft is None or alt <= 5.0: return lim
    return soft if alt >= 10.0 else lim + (soft - lim) * (alt - 5.0) / 5.0
def pilot_lands(vz=0.5, vz_low=0.3, delay=0.4, kp=5.0, ki=1.5, lim=20.0, wall=300.0):
    """T-387: hand landing in QHOVER without GPS. EST pilot: sees the true drift 0.4 s late, leans against it (kp deg per m/s, ki deg per m/s and s, 20 deg at most), sinks at vz and below 2 m at vz_low.
    Stops steering and closes the throttle at the first contact. Signs measured in run T387_sign: pitch stick high = away from the belly side, roll stick high = to the right wing; 1650 gives about 16 deg of lean"""
    I = [0.0, 0.0]; t0 = st["t"]; lo = [None]; last = [st["t"]]; most = lim; soft = float(kv["gentle"]) if "gentle" in kv else None
    edge = float(kv["edge"]) if "edge" in kv else None; turned = [edge is None]; wait = WaitRule() if "waitrule" in kv else None      # T-427: edge=<deg beside the wind>: a wing tip into the wind before going down; waitrule=1
    radio_gap = RadioGap(kv["gapat"]) if "gapat" in kv else None
    flip = [None, -9.0]      # T-428: the pilot sees that the mode is not QHOVER any more and moves the switch away and back (0.5 s in QSTABILIZE); the autopilot only acts on a change of the switch
    pwm = lambda deg, ch: int(1500 + math.copysign(P("RC%d_DZ" % ch, 30) + (P("RC%d_MAX" % ch, 1900) - 1500 - P("RC%d_DZ" % ch, 30)) * abs(deg) / P("Q_A_ANGLE_MAX", 45), deg)) if abs(deg) > 0.2 else 1500
    def tick():
        g = radio_gap.step(st["t"], st["alt"]) if radio_gap else None
        if g == "off": switch_off("radio"); mk["t_gap"] = st["t"]; mk["alt_gap"] = st["alt"]
        if g == "on": send_rc[0] = True; mk["t_gap_end"] = st["t"]      # SIM_RC_FAIL stays 1: only the frames of the pilot's radio, as in contact()
        if len(tru) < 12: return False
        now = st["t"]; old = [x for x in tru if x[0] <= now - delay]
        if len(old) < 5 or now - last[0] < 0.1: return False
        a, b = old[-5], old[-1]; dt = b[0] - a[0]
        if dt < 0.05: return False
        vn, ve = (b[1] - a[1]) / dt, (b[2] - a[2]) / dt; h = now - last[0]; last[0] = now; out = []; lim = lean_cap(st["alt"], most, soft)
        for k, ax in ((0, b[3]), (1, b[4])):                    # 0 = belly axis, 1 = right wing
            L = math.hypot(*ax) or 1.0; v = (vn * ax[0] + ve * ax[1]) / L; I[k] = min(max(I[k] - ki * v * h, -lim), lim); out.append(min(max(-kp * v + I[k], -lim), lim))
        if st["mode"] not in (17, 18) and flip[0] is None and now - flip[1] > 3.0: flip[0] = now; rc[5] = QSTAB; res["flips"] = res.get("flips", 0) + 1; res.setdefault("flip_at", []).append([round(now, 1), st["mode"], round(st["alt"], 1)])
        elif flip[0] is not None and now - flip[0] > 0.5: flip[0] = None; flip[1] = now; rc[5] = QHOV
        rc[1] = pwm(SGN[0] * out[0], 2); rc[0] = pwm(SGN[1] * out[1], 1); low = st["alt"] < 2.0
        if edge is not None:
            e = edge_error(b[3], float(kv["from"]), edge); w = max(-30.0, min(30.0, 1.0 * e)); rc[3] = 1500 if abs(e) < 2 else int(1500 + YSGN * math.copysign(P("RC4_DZ", 30) + (P("RC4_MAX", 1900) - 1500 - P("RC4_DZ", 30)) * abs(w) / P("Q_PLT_Y_RATE", 100.0), w))
            res.setdefault("edge", []).append([round(now, 2), round(e, 1), rc[3]])
            if not turned[0] and (abs(e) < 10 or now - t0 > 15): turned[0] = True; mk["t_edge"] = now
        rc[2] = int(1500 - P("RC3_DZ", 30) - 482 * (vz_low if low else vz) / P("Q_PILOT_SPD_DN", 1.0))
        if not turned[0]: rc[2] = 1500
        elif wait:
            c = wait.climb(now, st["alt"], math.hypot(vn, ve), vz_low if low else vz)
            if c >= 0: rc[2] = 1500 if c == 0 else int(1500 + P("RC3_DZ", 30) + 370 * c / P("Q_PILOT_SPD_UP", 2.5))
            res["wait"] = dict(backs=wait.backs, forced=wait.forced, first=wait.t_first)
        res.setdefault("pilot", []).append([round(now, 2), round(vn, 2), round(ve, 2), round(out[0], 1), round(out[1], 1), rc[0], rc[1], rc[2]])
        lo[0] = lo[0] or (now if st["alt"] < 0.25 else None); return lo[0] is not None and now - lo[0] > 0.8
    run_for(wall, tick); rc[0] = rc[1] = rc[3] = 1500; rc[2] = 988; mk["t_cut"] = st["t"]; run_for(1.5); rc[5] = QHOV
    m.mav.command_long_send(m.target_system, m.target_component, 400, 0, 0, 0, 0, 0, 0, 0, 0); run_for(3, lambda: not st["armed"]); res["disarm"] = "normal" if not st["armed"] else "forced"      # T-428: the pilot disarms 1.5 s after the touch
    if st["armed"]: m.mav.command_long_send(m.target_system, m.target_component, 400, 0, 0, 21196, 0, 0, 0, 0, 0)
    run_for(20, lambda: not st["armed"]); run_for(4)
def gps_gone(after, vz):
    """T-428: the GPS goes `after` s from now; react= s later the pilot acts (default 3); gpsback=<s after the loss>: it comes back and the pilot stays in QHOVER; nobody=<s>: nobody touches the sticks"""
    run_for(after); setp("SIM_GPS1_ENABLE", 0); mk["t_gps"] = st["t"]; mk["alt_gps"] = st["alt"]
    if "nobody" in kv: run_for(float(kv["nobody"]), lambda: not st["armed"]); raise SystemExit(0)
    run_for(float(kv.get("react", 3)))
    if "gpsback" in kv:
        rc[2] = 1500; rc[5] = QSTAB; run_for(0.5); rc[5] = QHOV; run_for(max(0.0, float(kv["gpsback"]) - 3.5)); setp("SIM_GPS1_ENABLE", 1); mk["t_gpsback"] = st["t"]; (run_for(60, lambda: seen("GPS back", mk["t_gpsback"])), run_for(2)) if "answer" in kv else run_for(40); rc[5] = QLOI; mk["t_loi"] = st["t"]; run_for(10)
        m.mav.command_long_send(m.target_system, m.target_component, 176, 0, 1, 20, 0, 0, 0, 0, 0); mk["t_qland"] = st["t"]; run_for(220, lambda: seen("Land complete", mk["t_qland"]) or not st["armed"]); run_for(6); raise SystemExit(0)
    rc[2] = 1500; rc[5] = QHOV; mk["t_pilot"] = st["t"]; pilot_lands(vz=vz); raise SystemExit(0)
SGN = [float(x) for x in kv.get("sgn", "-1,1").split(",")]; YSGN = float(kv.get("ysgn", 1))
def land_now(mode=20):
    """QLAND by command, as in every round up to FN7b; T-435: landsw=1 the pilot moves the mode switch to position 2 (entry.lua makes it QLAND in a hover); landsw=<s>:<s>: and goes back to position 6 after the first time and to position 2 again after the second"""
    L = kv.get("landsw")
    if not L: m.mav.command_long_send(m.target_system, m.target_component, 176, 0, 1, mode, 0, 0, 0, 0, 0); return
    if rc[5] == FBWA: rc[5] = QLOI; run_for(0.5)      # the lever stands there already: to the middle and down again
    rc[5] = FBWA; run_for(1.0); res["landsw_mode"] = [st["mode"], getp("FLTMODE2")]
    if ":" in L: a, d = L.split(":"); run_for(float(a)); rc[5] = QLOI; run_for(float(d)); res["landsw_mode"].append(st["mode"]); rc[5] = FBWA; run_for(1.0); res["landsw_mode"].append(st["mode"])
def home_switch():
    """T-436 F3: homesw=<s>: this long after a QLAND that began by itself the pilot puts the switch on position 5 (home, RTL) and leaves it there; it goes over position 6 when it stands on 5 already"""
    if "homesw" not in kv: return
    res["homesw_land"] = run_for(150, lambda: st["mode"] == 20); run_for(float(kv["homesw"])); mk["t_homesw"] = st["t"]; mk["alt_homesw"] = st["alt"]; mk["d_homesw"] = math.hypot(st["pn"], st["pe"])
    if rc[5] == RTLm: rc[5] = QLOI; run_for(0.5)
    rc[5] = RTLm; run_for(1.0); res["homesw_mode"] = [st["mode"], getp("Q_RTL_MODE")]
def stall_test():
    """T-435, test plan TP-11: stall=<throttle stick, us>[:<s before the pilot centres it again>[:cruise]]. One lap turn and a half, then on the leg into the wind, wings level: throttle stick to where cruise needs it (it does nothing in CRUISE), position 2 (FBWA), throttle stick slowly back, the pitch stick holds the height.
    Break: with full back stick the nose falls 5 deg, or full back stick for 4 s, or a sink of 3.5 m/s for 0.5 s, or the lowest height. 0.5 s later position 6 (QLOITER), pitch stick centred"""
    half = 0.5 * float(kv.get("leg", 120)); stick = bank_pwm(SIDE * float(kv.get("bank", 30))); S = kv["stall"].split(":")
    run_for(60, lambda: st["pn"] >= half); turn_to(-half, LANE, stick); EXT = float(kv.get("stallext", 40)); run_for(60, lambda: st["pn"] <= -half - EXT); turn_to(half, -LANE, stick); run_for(1.0)
    mk["t_stall0"] = st["t"]; mk["alt_stall0"] = st["alt"]; FROM = int(kv.get("stallfrom", 1750)); rc[2] = FROM; run_for(0.3); rc[5] = FBWA; RAMP = float(kv.get("stallramp", 3)); W = dict(t=st["t"], h=st["alt"], v=0.0, i=max(0.0, min(1.0, (st["pitch"] - 3) / 17)), full=0.0, drop=0.0, top=0.0, why="time")
    def tick():
        dt = st["t"] - W["t"]
        if dt < 0.1: return False
        rc[2] = int(FROM + (int(S[0]) - FROM) * min(1.0, (st["t"] - mk["t_stall0"]) / max(RAMP, 0.01)))
        v = (st["alt"] - W["h"]) / dt; W["v"] += min(1.0, dt / 0.4) * (v - W["v"]); W["t"], W["h"] = st["t"], st["alt"]
        e = (mk["alt_stall0"] - st["alt"]) * 0.5 - W["v"]; W["i"] = max(0.0, min(1.0, W["i"] + 0.20 * e * dt)); u = max(0.0, min(1.0, W["i"] + 0.10 * e)); rc[1] = int(1500 + 30 * (u > 0) + 370 * u)      # RC2 range as loaded: 1100 to 1900
        W["full"] = W["full"] + dt if u >= 1.0 else 0.0
        if W["full"] >= float(kv.get("stallfull", 4)): W["why"] = "full back stick for %s s" % kv.get("stallfull", 4); return True
        W["top"] = max(W["top"], st["pitch"]) if u >= 1.0 else st["pitch"]; W["drop"] = W["drop"] + dt if W["v"] < -3.5 else 0.0
        if W["full"] >= 0.5 and st["pitch"] < W["top"] - 5: W["why"] = "nose drops"; return True
        if W["drop"] >= float(kv.get("stallsink", 0.5)): W["why"] = "sinks at 3.5 m/s"; return True
        if st["alt"] < float(kv.get("stallfloor", 45)): W["why"] = "lowest height"; return True
        return False
    run_for(20, tick); mk["t_break"] = st["t"]; mk["alt_break"] = st["alt"]; mk["asp_break"] = st["asp"]; res["stall_end"] = W["why"]; run_for(0.5); rc[1] = 1500
    if "cruise" in S: rc[5] = CRZ; run_for(float(kv.get("stallcr", 3))); mk["alt_cruise"] = st["alt"]; mk["asp_cruise"] = st["asp"]; rc[2] = 1500; return
    mk["t_back"] = st["t"]; rc[5] = QLOI
    run_for(float(S[1]) if len(S) > 1 else 0.0); rc[2] = 1500
def settle():
    """T-403: the real aircraft cannot be armed before the main position estimator is in use (AP_AHRS.cpp pre_arm_check, "not using configured AHRS type"). ARMING_CHECK is 0 here, and until 2026-12-24 every flight was armed after 30 s, flew on the
    backup estimator and changed over in the air 51 to 64 s after the start: a jump of the target that leaned the aircraft to 40 deg in a hover (T402_hold180)"""
    run_for(30); ok = run_for(90, lambda: seen("EKF3 active")); res["estimator_ready"] = ok; assert ok, "main estimator never in use"; m.mav.command_long_send(m.target_system, m.target_component, 401, 0, 0, 0, 0, 0, 0, 0, 0); run_for(3)      # T-448: 401 = run the pre-arm checks now, with the main estimator in use (worked in T-450)
    prearm_check.check(events, os.listdir(CARD) if os.path.isdir(CARD) else [], float(d["SIM_BATT_VOLTAGE"]), float(d["BATT_ARM_VOLT"]))      # T-448: the arm command goes past the pre-arm checks, so every message without an explanation stops the run here
def hover_setup(alt_goal, hold=40.0):
    settle()
    m.mav.command_long_send(m.target_system, m.target_component, 400, 0, 1, 21196, 0, 0, 0, 0, 0)
    run_for(5, lambda: st["armed"])
    rc[5] = QHOV; run_for(3)
    mk["t_armed"] = st["t"]; res["armed"] = st["armed"]
    rc[2] = 1850
    if BACK:                                                      # T-400: key back=<m>: while it climbs the pilot flies the aircraft this far away from the take-off heading (downwind), so that the first turn stays closer to home
        run_for(60, lambda: st["alt"] >= 8.0); rc[5] = QLOI; rc[1] = int(kv.get("backstick", 1750)); run_for(60, lambda: st["pn"] <= -(BACK - float(kv.get("backstop", 8)))); rc[1] = 1500; mk["t_backdone"] = st["t"]
    ok = run_for(150, lambda: st["alt"] >= alt_goal - 1.0); res["reached_alt"] = ok
    rc[2] = 1500; rc[5] = QLOI; mk["t_climb_done"] = st["t"]        # position hold in QLOITER (a pilot would hold position)
    run_for(hold)
    if "nudge" in kv:                                             # T-388: nudge=<pitch stick, us>,<s>: the pilot pushes the aircraft along the belly axis in position hold, lets go and watches it stop (hover test TP-23)
        a, b = kv["nudge"].split(","); mk["t_nudge0"] = st["t"]; rc[1] = int(a); run_for(float(b)); rc[1] = 1500; mk["t_nudge1"] = st["t"]; run_for(20)
    res["thst_hover"] = getp("Q_M_THST_HOVER")
try:
    if case in ("trans", "battC", "battL", "allfs", "rcC", "moC", "roll"):
        ALT0 = float(kv.get("alt0", 35.0))
        hover_setup(ALT0, hold=float(kv.get("hold", 45)))
        thm = res["thst_hover"] or 0.42
        lo, hi = window(MASS); r = float(kv["r"]) if "r" in kv else 0.5 * (lo + hi)
        if "k09" in kv: thr_in = float(kv["k09"]) * thm; u_out = None
        SPIN_MAX = getp("Q_M_SPIN_MAX") or SPIN_MAX; res["spin_max_entry"] = SPIN_MAX          # T-336: the value in the FC (the Lua schedule moves it)
        u_out = u_for_ratio(r); stick = stick_for(u_out, thm)
        res["entry"] = dict(r_target=r, window=[lo, hi], u_out=u_out, stick=stick, th_hover=thm, static_T_over_W=static(u_out)[0] / W_N, u_cap_ratio=static(spin_cap(vrest))[0] / W_N)
        # make sure the wind has arrived and settled
        run_for(max(0.0, 5.0))
        pre = float(kv.get("preclimb", 1.0))
        if AUTO:
            res["ready"] = run_for(40, lambda: seen("FORWARD READY")); mk["t_ready"] = st["t"]; res["not_ready"] = [e[1] for e in events if "NOT READY" in e[1]]
            rc[2] = 1500 + int(kv.get("entstk", 0)); rc[5] = CRZ; mk["t_qstab"] = st["t"]; mk["alt_qstab"] = st["alt"]      # entstk=<us>: the stick is not quite centred
            if "entwrong" in kv: _s, _, _g = kv["entwrong"].partition(":"); run_for(float(_s)); _g and setp("FLTMODE1", 5); rc[5] = QSTAB if _g else FBWA; mk["t_wrong"] = st["t"]      # T-422 E2/E3: entwrong=<s after the switch>: the switch goes on to position 2; with :1 to position 1, made FBWA for this test
            res["nose_down"] = run_for(3, lambda: st["mode"] == 5); mk["t_fbwa"] = st["t"]; mk["alt_fbwa"] = st["alt"]      # 5 = FBWA: the script brings the nose down LEAD_MS after the switch
        else:
            rc[2] = stick; rc[5] = QSTAB; mk["t_qstab"] = st["t"]; mk["alt_qstab"] = st["alt"]
            run_for(pre)
            rc[5] = FBWA; mk["t_fbwa"] = st["t"]; mk["alt_fbwa"] = st["alt"]
        if float(kv.get("gust", 0)) and case == "trans": cmd(gust=float(kv["gust"]))      # 1-cos gust, 2 s, peak 2 s after the mode change
        lose_at("entry")
        if "rcat" in kv:                      # T-421: key rcat=<s after the entry>: radio lost while the nose is coming down; nobody does anything any more
            run_for(float(kv["rcat"])); send_rc[0] = False; setp("SIM_RC_FAIL", 1); mk["t_fail"] = mk["t_rcloss"] = st["t"]
            if run_for(30, lambda: seen("Transition FW done", mk["t_fbwa"])): mk["t_fwdone"] = st["t"]
            if "vret" in kv: cmd(vrest=float(kv["vret"]))
            run_for(240, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(7); raise SystemExit(0)
        if "entrtl" in kv: run_for(float(kv["entrtl"])); rc[5] = RTLm; mk["t_rtlsw"] = st["t"]      # T-421: key entrtl=<s after the nose starts down>: the mode switch goes to RTL; the script answers with the hover
        t_fw = st["t"]; AB = kv.get("abort", "") if res.get("nose_down", True) else "-0.1"; early = AB.startswith("-")      # script: the nose does not come down within 3 s: the pilot moves the switch back
        gone = lambda: AUTO and st["mode"] == QLOITER_ID
        ok = run_for(-float(AB) if early else 30, lambda: seen("Transition FW done", t_fw) or gone()); ok = ok and not gone(); mk["t_fwdone"] = st["t"] if ok else None
        if gone() and not early: early = True; AB = "-9"      # the script (or the autopilot) went back to the hover by itself: the pilot sets the switch to QLOITER too
        if "vret" in kv: cmd(vrest=float(kv["vret"]))       # T-380: rest voltage of the pack from the forward hand-over on (the forward transition comes early in the flight, the return late)
        if early: mk["abort"] = AB; mk["alt_abort"] = st["alt"]
        else: stick_then(min(float(kv.get("fw_hold", 3.0)), float(AB) if AB[:1].isdigit() else 99.0))               # override held 3 s after the handover (T-101: key fw_hold, default unchanged)
        if AUTO and not early and st["mode"] == 5: run_for(float(kv.get("stuck", 1.0))); early = True; AB = "-9"; mk["abort"] = "still FBWA"; mk["alt_abort"] = st["alt"]      # the script is dead: the display still says FBWA 2 s after the hand-over, the pilot goes back to the hover
        if not early and "t_guard" not in mk: rc[5] = CRZ; mk["t_cruise_mode"] = st["t"]; rc[2] = 1500 if CSTK == 0 else rc[2]      # entry=script: the aircraft is in CRUISE already; the mark stays 1 s after the hand-over, so that the lines look at the same moment as with the hand
        if "cthr" in kv: setp("THR_MIN", kv["cthr"]); setp("THR_MAX", kv["cthr"])      # F4 follow-up: pin the cruise throttle (percent) to read the duty it maps to
        if AB:                               # T-386: the pilot breaks off; QLOITER (or backmode) follows below
            if AB in ("turn", "down"): run_for(float(kv.get("cruise_s", 25))); fly_to(AB)
            elif not early: run_for(max(0.0, float(AB) - (st["t"] - mk["t_fwdone"])))
        elif kv.get("c3g", "0") == "1":     # T-101 C3G (opt-in): 1-cos vertical + side gust and a roll doublet start c3g_t s after the CRUISE command (AR-017 pitch peak, 1.14 s in T101C3_T074)
            run_for(float(kv.get("c3g_pre", 0.4)))
            t_ev = st["t"] + float(kv.get("c3g_lead", 0.74)); mk["t_c3g_cmd"] = st["t"]
            cmd(gv_t0=t_ev, gv_dur=float(kv.get("gv_dur", 1.08)), gv_vert=float(kv.get("gv_vert", 3.0)), gv_side=float(kv.get("gv_side", 3.0)))
            run_for(max(0.0, t_ev - st["t"])); mk["t_c3g0"] = st["t"]
            st_ = float(kv.get("c3g_stick", 0.75)); leg = float(kv.get("c3g_leg", 1.5))     # roll stick (fraction of full = ROLL_LIMIT_DEG 45) in CRUISE = bank demand; doublet +, -, then centre
            rc[0] = int(1500 + 500 * st_); run_for(leg); mk["t_c3g1"] = st["t"]
            rc[0] = int(1500 - 500 * st_); run_for(leg); mk["t_c3g2"] = st["t"]
            rc[0] = 1500
            run_for(max(0.0, float(kv.get("cruise_s", 25)) - (st["t"] - mk["t_cruise_mode"])))
        else:
            run_for(float(kv.get("cruise_s", 25)))
        for k, x in enumerate(kv["cstick"].split("/") if "cstick" in kv else []):      # T-390: cstick=<throttle stick, us>,<s>/...: moves the throttle stick in CRUISE, to see whether it changes the speed (FLIGHT_OPTIONS)
            rc[2] = int(x.split(",")[0]); mk["t_stick%d" % k] = st["t"]; run_for(float(x.split(",")[1])); rc[2] = 1500
        if "stall" in kv: stall_test()
        elif not AB and ("laps" in kv or case in ("battL", "allfs")):
            hd = float(kv.get("desc", 35 if case == "trans" else 0))       # key desc: cruise down to this height, m, during the laps (0 = off; default 35 in case trans, D-290)
            if hd > 0: desc[0] = hd; mk["t_down0"] = st["t"]; mk["alt_down0"] = st["alt"]
            if "bothlost" in kv: both_lost(float(kv["bothlost"]))
            lose_at("down")
            racetrack(int(kv.get("laps", 1)))
            if desc[0] is not None: mk["t_extra0"] = st["t"]; run_for(40, lambda: desc[0] is None); desc[0] = None; rc[1] = 1500; mk["t_extra1"] = st["t"]
        mk["t_cruise_end"] = st["t"]
        if "gpscut" in kv and ("nobody" in kv or "gpsback" in kv): gps_gone(0, 1.0)
        if "gpscut" in kv:                    # T-405: GPS lost in cruise; the pilot goes to QHOVER this many seconds later, waits back_s with centred sticks and lands by hand
            setp("SIM_GPS1_ENABLE", 0); mk["t_gps"] = st["t"]; run_for(float(kv["gpscut"])); rc[2] = 1500; rc[5] = QHOV; mk["t_back"] = st["t"]; run_for(float(kv.get("back_s", 15))); mk["t_pilot"] = st["t"]; pilot_lands(vz=1.0)
            run_for(220, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(6); raise SystemExit(0)
        if case == "trans" and kv.get("chain", "0") == "1":
            bb = float(kv.get("backbank", 0))                 # T-336: bank held for 3 s before the QLOITER command, deg; the stick is centred with the command
            if bb: rc[0] = bank_pwm(bb); run_for(3.0); rc[0] = 1500
            if "viartl" in kv: rc[5] = RTLm; mk["t_rtlsw"] = st["t"]; run_for(float(kv["viartl"]))      # T-426: the switch rests on position 5 (RTL) for this many seconds on its way to position 6
            if "stall" in kv and "t_back" in mk: pass
            else: mk["t_back"] = st["t"]; rc[2] = 1500
            landed = lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"]); PAS = "passive" in kv
            if kv.get("backmode") == "qhov":
                rc[5] = QHOV
                if "rcloss" in kv: run_for(float(kv["rcloss"])); send_rc[0] = False; setp("SIM_RC_FAIL", 1); mk["t_rcloss"] = st["t"]      # T-393: radio lost this many seconds after the QHOVER command
                if "take" in kv: run_for(200, lambda: seen("breached", mk["t_back"])); mk["t_breach"] = st["t"]; run_for(float(kv["take"]))       # the pilot switches to QLOITER this many seconds after the breach message
                elif PAS: run_for(float(kv.get("back_s", 120)), landed)                      # passive: the pilot does nothing at all
                else: run_for(float(kv.get("back_s", 15)))
                mk["t_qhov_end"] = st["t"]
            if PAS and landed(): run_for(6); raise SystemExit(0)
            rc[5] = FBWA if kv.get("backpos") == "2" else QLOI      # T-435: backpos=2: the second lever stands on LAND in forward flight, so the way back to the hover is position 2 (entry.lua: QLOITER there)
            run_for(20, lambda: seen("Transition", mk["t_back"]) and False)
            if "wv_after" in kv: setp("Q_WVANE_GAIN", 1); setp("Q_WVANE_SPD_MAX", 2); setp("Q_WVANE_ENABLE", kv["wv_after"]); mk["t_wv"] = st["t"]     # F4 follow-up: weathervane (3 = side into wind) switched on after the back-transition
            yc = float(kv.get("yawcmd", 0))
            if yc: rc[3] = 1950 if yc > 0 else 1050; mk["t_yaw0"] = st["t"]; run_for(abs(yc)); rc[3] = 1500
            run_for(8)
            mk["t_desc0"] = st["t"]
            land_now()   # QLAND (descent 1.2 m/s, final 0.3 m/s below 6 m)
            mk["t_qland"] = st["t"]
            run_for(220, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"]))
            run_for(6)
        if case == "roll":                                    # QP-4: FBWA roll steps in cruise (right, left), peak roll rate from the plant csv (p)
            rc[2] = int(kv.get("rollthr", 1500))                 # D-195: FBWA throttle stick, to hold 17 m/s through the steps (default 1500 decelerates to 14.5 m/s)
            rc[5] = FBWA; run_for(2); mk["t_roll0"] = st["t"]
            rc[0] = 1900; run_for(3); mk["t_roll1"] = st["t"]; rc[0] = 1100; run_for(4); mk["t_roll2"] = st["t"]; rc[0] = 1500; run_for(4)
            mk["t_roll3"] = st["t"]
        if case == "battC" and "late3" in kv:                  # T-423 F1: the pilot goes back to position 3 in the landing hover after a flight. late3=bat: position 2 in cruise, low battery, QLAND; late3=rtl: RTL on the switch, QRTL. <:s> later (3) the switch goes to position 3. At 3 s the aircraft still flies at 16 m/s, at 12 s it hovers
            _l3, _, _w = kv["late3"].partition(":"); _want = 20 if _l3 == "bat" else 21
            if _want == 20: rc[5] = FBWA; run_for(1.0); mk["t_fail"] = st["t"]; setp("BATT_LOW_MAH", 5975)
            else: rc[5] = RTLm; mk["t_fail"] = mk["t_rtlsw"] = st["t"]
            res["late3_hover"] = run_for(120, lambda: st["mode"] == _want); run_for(float(_w or 3)); mk["t_late3"] = st["t"]; mk["alt_late3"] = st["alt"]; rc[5] = CRZ; run_for(8.0); res["late3_mode"] = st["mode"]; res["late3_f3"] = getp("FLTMODE3")
            m.mav.command_long_send(m.target_system, m.target_component, 176, 0, 1, 20, 0, 0, 0, 0, 0); run_for(150, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(7)
        elif case == "battC":
            mk["t_fail"] = st["t"]; setp("BATT_CRT_MAH" if kv.get("crit") == "1" else "BATT_LOW_MAH", 5975); run_for(150, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(7)
        if case in ("battL", "allfs"):
            td = float(kv.get("trig_d", 117.2 if case == "battL" else P("FENCE_RADIUS", 240) - 18.0))
            if STEER:                                         # the warning at the end of the northbound leg (trig=leg) or at the top of the turn that follows (trig=turn), the two places farthest out
                fly_to(kv.get("trig", "leg"))
            if not STEER or kv.get("out") == "1": run_for(60, lambda: math.hypot(st["pn"], st["pe"]) >= td)       # out=1: straight on from there to the fence
            mk["t_fail"] = st["t"]; mk["d_fail"] = math.hypot(st["pn"], st["pe"]); FO = kv.get("only") == "fence"
            if not FO: setp("BATT_LOW_MAH", 5975)
            if case == "allfs" and not FO: send_rc[0] = False; setp("SIM_RC_FAIL", 1)
            if "gpsfail" in kv: gps_gone(float(kv["gpsfail"]), 1.0)
            home_switch(); lose_at("land")
            run_for(240, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(7)          # 7 s more: a fall after the motors stop must be in the log (review T-353b M2)
        if case == "rcC":
            mk["t_fail"] = st["t"]; send_rc[0] = False; setp("SIM_RC_FAIL", 1)
            if "gpsfail" in kv: gps_gone(float(kv["gpsfail"]), 1.0)
            run_for(180, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(7)
        if case == "moC":
            mk["t_fail"] = st["t"]; cmd(motor_out=0); run_for(10)
            if kv.get("land", "0") == "1": rc[5] = QLOI; mk["t_back_fail"] = st["t"]; run_for(40)
            else: run_for(15)
    elif case in ("battH", "rcH", "moH"):
        hover_setup(float(kv.get("alt0", 35.0)), hold=float(kv.get("hold", 35)))
        mk["t_fail"] = st["t"]; mk["alt_fail"] = st["alt"]
        if case == "battH": setp("BATT_LOW_MAH", 5975); run_for(120, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(7)
        if case == "rcH": send_rc[0] = False; setp("SIM_RC_FAIL", 1); run_for(120, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(7)
        if case == "moH": cmd(motor_out=0); run_for(25)
    elif case == "wvane":                                      # QP-4: hover in wind + turbulence with Q_WVANE (A.param), heading from the plant csv
        hover_setup(float(kv.get("alt0", 35.0)), hold=float(kv.get("hold", 10)))
        mk["t_wv0"] = st["t"]; run_for(float(kv.get("wv_s", 100))); mk["t_wv1"] = st["t"]
    elif case == "land":
        hover_setup(20.0, hold=float(kv.get("hold", 25)))
        mk["t_qland"] = st["t"]
        yc = float(kv.get("yawcmd", 0))
        if "gpshold" in kv: gps_gone(float(kv["gpshold"]), 0.5)
        run_for(8)
        land_now(21 if kv.get("landmode") == "qrtl" else 20)   # QLAND
        if "gpsoff" in kv: run_for(float(kv["gpsoff"])); setp("SIM_GPS1_ENABLE", 0); mk["t_gps"] = st["t"]      # T-387: GPS lost this many seconds after the QLAND command
        if "takeover" in kv: run_for(float(kv["takeover"])); rc[5] = QHOV; mk["t_pilot"] = st["t"]; pilot_lands()      # the pilot takes over in QHOVER this many seconds later
        if "signtest" in kv:
            rc[5] = QHOV; run_for(2)
            for ch in (1, 0, 3) if kv["signtest"] == "3" else (1, 0):
                mk["t_sign%d" % ch] = st["t"]; rc[ch] = 1650; run_for(2); rc[ch] = 1500; run_for(3)
        run_for(90, lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])); run_for(6)
    elif case == "hdrift":                                     # T-400 (review M3): QHOVER with the sticks alone, the wind carries the aircraft over the fence; it flies home by itself and lands
        hover_setup(float(kv.get("alt0", 45.0)), hold=float(kv.get("hold", 10))); lose_at("hover"); rc[5] = QHOV; mk["t_hdrift"] = st["t"]
        landed = lambda: seen("Land complete") or (st["alt"] < 0.4 and not st["armed"])
        if run_for(300, lambda: seen("breached", mk["t_hdrift"])): mk["t_breach"] = st["t"]
        lose_at("home")
        if "lowbat" in kv: run_for(float(kv["lowbat"])); setp("BATT_LOW_MAH", 5975); mk["t_low2"] = st["t"]      # T-405: low battery this many seconds after the breach, on the way home
        if "gpsloss" in kv: run_for(float(kv["gpsloss"])); setp("SIM_GPS1_ENABLE", 0); mk["t_gps"] = st["t"]; run_for(3); rc[5] = QHOV; mk["t_pilot"] = st["t"]; pilot_lands()      # T-405: GPS lost on the way home; 3 s later the pilot takes over in QHOVER and lands by hand
        run_for(300, landed); run_for(6)
    elif case == "gndrtl":                                     # T-435 (review T-434 G5): armed on the ground, throttle stick at the bottom, the switch slips to position 5 (RTL) for rtl_s seconds and goes back to position 6
        settle(); m.mav.command_long_send(m.target_system, m.target_component, 400, 0, 1, 21196, 0, 0, 0, 0, 0); run_for(5, lambda: st["armed"]); rc[5] = QLOI; rc[2] = 1000; run_for(4); res["armed"] = st["armed"]
        mk["t_rtlsw"] = st["t"]; rc[5] = RTLm; run_for(float(kv.get("rtl_s", 3))); mk["alt_rtl"] = st["alt"]; res["gnd_mode"] = st["mode"]; rc[5] = QLOI; run_for(10); mk["alt_end"] = st["alt"]; res["gnd_end"] = [st["mode"], st["armed"]]
    elif case == "takeoff":
        settle()
        m.mav.command_long_send(m.target_system, m.target_component, 400, 0, 1, 21196, 0, 0, 0, 0, 0)
        run_for(5, lambda: st["armed"]); rc[5] = QLOI; run_for(3); res["armed"] = st["armed"]
        mk["t_throttle"] = st["t"]; rc[2] = 1850
        res["reached_alt"] = run_for(60, lambda: st["alt"] >= 12.0); mk["t_12m"] = st["t"]
        rc[2] = 1500; run_for(10)
finally:
    res["events"] = events; res["modes"] = mode_log; res["battery"] = batt; res["farthest_m"] = round(far[0], 1)
    send_rc[0] = False
    try: m.close()
    except Exception: pass
    sitl.terminate()
    try: sitl.wait(10)
    except Exception: sitl.kill()
    try: plant.wait(timeout=30)
    except Exception: plant.kill()
    json.dump(res, open(os.path.join(run, "result.json"), "w"), indent=1, default=str)
    print(json.dumps(dict(tag=tag, mk=mk, entry=res.get("entry"), modes=mode_log[-12:]), default=str))
