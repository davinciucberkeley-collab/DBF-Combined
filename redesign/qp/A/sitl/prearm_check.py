"""T-448: may this simulated flight take off? The runner arms with the code 21196, which goes past the pre-arm checks of the autopilot (AP_Arming.cpp arm(), 4.7.3). So the runner has to read the messages itself and stop on everything that is not on the list below. Reason: on 2026-12-26 two flights (T-446) flew without their landing script although the autopilot had said "PreArm: Scripting: Error" 20 s before.
Used by run_fwd.py, run_case.py and run_fwd_t444.py.
scripts_fit(folder)   before the simulator starts: every script on the card within the limit of local variables (lua_limits.py)
check(events, ...)    just before the arm command: raises RuntimeError with every message that has no explanation
Self-test on every recorded flight of round FN7b, T-435 to T-437 and T-446:  python -B prearm_check.py   (5 s)"""
import glob, os, re
START = {"landing.lua": "landing.lua loaded", "entry.lua": "entry.lua loaded", "spin_cap.lua": "spin_cap.lua loaded"}
SCRIPT_FAULT = re.compile(r"Lua: (?!Time: |Running |State memory)|Scripting: |\.lua STOPPED|out of range|differs from the script|cannot set |bad battery reading")      # errors, no memory ("Insufficent memory", "Unable to allocate", "Required SCR_HEAP_SIZE over"), a script that stopped by itself, and the texts that flight/PREFLIGHT-A.md part B calls no flight (review T-449, G3). The two "stall test" texts are wanted in the stall flights
def scripts_fit(folder):
    import lua_limits
    bad = ["%s has %d local variables, limit %d" % (os.path.basename(f), n, lua_limits.LIMIT) for f in sorted(glob.glob(os.path.join(folder, "*.lua"))) for n in [lua_limits.most(f)[0]] if n > lua_limits.LIMIT]
    if bad: raise RuntimeError("the autopilot will not load: " + "; ".join(bad))
def explained(t, s, est, vrest, arm_volt):
    """the reason why this PreArm text says nothing about the real aircraft, or None"""
    if s == "PreArm: AHRS: not using configured AHRS type" and (est is None or t < est): return "the main estimator is not in use yet; the aircraft waits for it too (settle(), T-403)"
    if s == "PreArm: Battery 1 below minimum arming voltage" and vrest < arm_volt + 0.05: return "the simulated pack starts part-used on purpose (%.2f V at rest, BATT_ARM_VOLT %.1f); the aircraft starts on a full one" % (vrest, arm_volt)
    return None
def check(events, card, vrest, arm_volt, from_boot=True):
    """events: [time, text] up to now; card: names of the scripts on the card; from_boot=False: the recorder starts too late for the start messages (run_case.py)"""
    est = next((t for t, s in events if "EKF3 active" in s), None); bad = []
    for t, s in events:
        if SCRIPT_FAULT.search(s) or (s.startswith(("PreArm:", "Arm:")) and explained(t, s, est, vrest, arm_volt) is None): bad.append("%.1f s: %s" % (t, s))
    if from_boot: bad += ["no start message of %s" % n for n in card if n in START and not any(START[n] in s for t, s in events)]
    if "spin_cap.lua" in card and not any(s.startswith("spin_cap V") for t, s in events): bad.append("spin_cap.lua does not run (no cap text)")
    if bad: raise RuntimeError("NO TAKE-OFF, not explained: " + "; ".join(dict.fromkeys(bad)))
if __name__ == "__main__":
    import json; from concurrent.futures import ThreadPoolExecutor
    H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "runs"); tags = json.load(open(os.path.join(H, "..", "mechanism", "out", "T448_prearm", "prearm448.json"))); tags = [t for g in tags.values() for t in g] + ["T444_both_a340", "T444_both_calm", "T446_both_a340", "T446_both_calm"]
    def one(tag):
        r = json.load(open(os.path.join(R, tag, "result.json"))); arm = next(t for t, s in r["events"] if "Throttle armed" in s); P = dict(l.split()[:2] for l in open(os.path.join(R, tag, "A_sitl.parm")) if l.strip())
        try: check([e for e in r["events"] if e[0] < arm], os.listdir(os.path.join(R, tag, "scripts")), float(P["SIM_BATT_VOLTAGE"]), float(P["BATT_ARM_VOLT"]), "marks" in r); return tag, ""
        except RuntimeError as x: return tag, str(x)
    with ThreadPoolExecutor(16) as ex: out = list(ex.map(one, tags))
    stop = [(t, s) for t, s in out if s]; print("%d recorded flights, %d may take off, stopped: %d" % (len(out), len(out) - len(stop), len(stop))); [print("  ", t, s[:230]) for t, s in stop[:20]]
    ok = [[1.0, "landing.lua loaded: x"], [1.0, "entry.lua loaded"], [1.0, "spin_cap.lua loaded (D-277)"], [2.0, "spin_cap V 15.64 cap 1.000"], [47.8, "AHRS: EKF3 active"]]; card = list(START); n = 0
    def must(name, want, ev, c=card, v=15.65):
        global n
        try: check(ev, c, v, 16.0); got = False
        except RuntimeError: got = True
        assert got == want, name; n += 1
    must("clean", False, ok); must("late estimator text", True, ok + [[49.0, "PreArm: AHRS: not using configured AHRS type"]]); must("early estimator text", False, ok + [[30.7, "PreArm: AHRS: not using configured AHRS type"]])
    must("battery on a part-used pack", False, ok + [[30.7, "PreArm: Battery 1 below minimum arming voltage"]]); must("battery on a full pack", True, ok + [[30.7, "PreArm: Battery 1 below minimum arming voltage"]], v=16.8)
    for s in ("PreArm: Compass not calibrated", "PreArm: Scripting: Error: x", "Lua: Error: x", "Lua: Required SCR_HEAP_SIZE over 1200", "Lua: Insufficent memory loading x", "landing.lua STOPPED: x", "Arm: Throttle (RC3) is not neutral", "PreArm: Battery 2 below minimum arming voltage", "Lua: not enough mem, increase SCR_HEAP_SIZE", "landing.lua: hover throttle out of range, no cap", "landing.lua: A.param differs from the script", "landing.lua: cannot set Q_OPTIONS", "entry.lua: hover throttle out of range, no forward flight", "spin_cap: bad battery reading"): must(s, True, ok + [[30.7, s]])
    for s in ("Lua: Time: 120 Mem: 60000 + 200", "landing.lua: AIRSPEED GUARD OFF, stall test", "entry.lua: position 2 is FBWA, stall test"): must(s, False, ok + [[30.7, s]])
    must("pack exactly at the limit", False, ok + [[30.7, "PreArm: Battery 1 below minimum arming voltage"]], v=16.0)
    for i in range(4): must("missing " + ok[i][1], True, ok[:i] + ok[i + 1:])
    print("%d made-up cases right" % n)
