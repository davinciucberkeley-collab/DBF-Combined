"""T-353: one results table for the forward-flight simulations. Every value stands next to its limit and is compared before rounding. Replaces the overlapping columns of analyse_t336.py, table_fin.py and limits_t336.py.
Phases (no time left out between arming and first foot contact):  hover = arming to the QSTABILIZE throttle hold;  forward = that hold, transition, laps, roll test, failsafe circles;  return = hover command (t_back, or the first QLAND / QRTL, or 4 s before the first "Transition VTOL done") to first contact.
Read from the plant truth log (20 Hz). Touchdown state = the last sample BEFORE first contact (contact = touch flag, or the first jump of the vertical speed just before it). "fell" = the last sample leans more than 45 deg ("Land complete" does not mean upright).
Motor output of 0.85 or more: one line of 0.5 s (A-P8) in every phase. The motors steer up to the forward hand-over and, through the hover assist, after it as well (review T-355 B1), so no part of the flight gets a longer line. ge85_before and ge85_after only show on which side of the hand-over the time was.
A value that is missing or not a number fails. A flight that should land and has no touchdown fails. Folders that cannot be judged are listed (review T-353b).
usage: python -B -I results_t353.py <out name> <tag pattern> [...]   -> results_<name>.json, printed table and the worst case per limit"""
import csv, glob, json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.normpath(os.path.join(H, "..", "..", "..", "sitl", "runs")); DT = 0.05
TURN = 1.3 * math.sqrt(math.cos(math.radians(30))); VS1 = 17.96 / 1.3 / math.sqrt(1.981)      # stall speed at 1 kg^0.5: 17.96 m/s = 1.3 Vs at 1.981 kg, CLmax 0.75 EST (CL-A-STALL-PRED)
def fence_radius(txt): return float(next(l for l in txt.splitlines() if l.startswith("FENCE_RADIUS,")).split(",")[1].split()[0])
FENCE = fence_radius(open(os.path.join(H, "..", "..", "..", "A.param"), encoding="utf-8").read())      # the limit follows the settings file (T-397)
LIM = {  # name: (limit, sense, unit, source)
    "pitch use": (0.60, "<=", "of 15 deg", "A-P11, D-245; every phase until T-354 is decided"), "elevon at the stop": (0.0, "<=", "s", "rule E2 of T-354, stop 20 deg"),
    "motor >= 0.85, motors steer": (0.5, "<=", "s", "A-P8, A-P20"), "motor at full": (0.0, "<=", "s", "A-P8"),
    "motor winding current": (24.94, "<=", "A", "A-P16"), "highest point": (100.0, "<=", "m", "A-P3"), "farthest point": (FENCE, "<=", "m", "A-P24, FENCE_RADIUS of A.param (D-300; 240 until 2026-12-24, FN5 and older)"), "farthest point, wind behind": (FENCE, "<=", "m", "information: FLIGHT-CARD-A.md line 35 forbids a transition with the wind behind"), "farthest point, breach on purpose": (350.0, "<=", "m", "350 m = the keep-clear circle of the flight card (T-388). Case allfs without steer=1 or with out=1: battery and radio fail 18 m inside the fence on the way out, so it crosses; passive: nobody at the sticks in a hover (T-393)"), "airspeed": (21.6, "<=", "m/s", "never-exceed speed 0.9 x VD 24 (A-P13, D-186; 14 CFR 23.1505); T-390"),
    "hover lean": (40.0, "<=", "deg", "CL-A-WIND-LEAN, 45 less 5; A-P8"), "sink at touchdown": (1.2, "<=", "m/s", "SITL-FLIGHT.md line 25"), "side speed, belly to back": (0.5, "<=", "m/s", "A-P9 (T-387), across the narrow foot spacing"), "side speed, along the span": (0.9, "<=", "m/s", "A-P9 (T-387), across the wide foot spacing"), "fell over": (45.0, "<=", "deg", "SITL-FLIGHT.md line 25: no tip-over"), "lean after contact": (20.5, "<=", "deg", "T-352: static tip angle 30.7 / 1.5"),
    "hand-over completed": (1, ">=", "-", "a forward flight has the message Transition FW done, review T-355 M3"), "landed": (1, ">=", "-", "a flight that should land has a touchdown in the log"), "airspeed guard takes out a good sensor": (0, "<=", "-", "T-395: landing.lua part 5 answers a wrong sensor only; judged with a sensor within 7 % of the truth"), "log after contact": (5.0, ">=", "s", "long enough to see a fall, review T-353b M2"),
    "climb in the transition": (60.0, "<=", "m", "SITL-FLIGHT.md line 25"), "time to 1.3 Vs": (15.0, "<=", "s", "SITL-FLIGHT.md line 25; 17.95 m/s, CL-A-STALL-PRED"),
    "stall margin in the turns, median": (TURN, ">=", "x stall at the flown bank", "A-P6 (1.3 x stall in level flight) carried into the 30 deg turn, 1.3 x sqrt(cos 30); T-390"), "stall margin in the turns, lowest moment": (1.13, ">=", "x stall at the flown bank", "T-395: the largest upward gust of 2 minutes at 2.0 m/s of hand wind, 0.63 m/s, still leaves lift with CLmax 0.70, 1.99 kg: 1.124 (line395.py)"),
    "dead airspeed sensor answered": (1, ">=", "-", "T-400: landing.lua part 5 must hand a flight with a dead sensor to the hover"), "lowest height in forward flight": (15.0, ">=", "m", "T-400, own line (EST): from the CRUISE switch until the aircraft hangs upright again; half of the 30 m at which landing.lua takes over, keeps it over trees and people at the edge of the field"),
    "angle of attack in forward flight": (12.3, "<=", "deg", "T-407, T-408 B2 / M1: the angle where the simulated wing gives its most lift, 0.726 (sitl/a_aero.py: cl_att, fatt, plate branch; elevons straight; test_t407.py works it out again). Past it more angle gives less lift. No time over it is allowed. Judged from the first time the airspeed reaches the stall speed after the FBWA command to the first hover mode: before that no wing can carry the aircraft, whatever the angle"),
    "lift coefficient at the switch to cruise": (0.75, "<=", "-", "the line as it stood when round FN6 started (T-400 M12): from 1 s before to 3 s after the CRUISE switch. Kept as a row of its own, information since T-404 M4"),
    "speed over stall speed after the switch to cruise": (1.00, ">=", "x stall in level flight", "T-404 M4, own line: lowest in the 3 s after the CRUISE switch. Below 1 the wing cannot carry the weight at all. The lift line above stops at the 0.75 the simulated wing gives and cannot show a stall"),
    "height lost after the switch to cruise": (10.0, "<=", "m", "T-404 M4, own line (EST): lowest height in the 6 s after the CRUISE switch against the height at the switch, whatever the mode in these 6 s (T-429 M4: the first version stopped at the first hover mode without saying so) (6 s: a good flight has stopped sinking after 3 to 4 s; from about 8 s on the pilot's own descent to 45 m shows, which starts 2 s after the switch). The switch comes at 55 m or more, the laps are at 45 m: the dip never goes below the lap"),
    "height reached": (1, ">=", "-", "T-404 M7: the flight climbs to the height it was sent to (12 m in a take-off)"), "a turn was flown": (1, ">=", "-", "T-404 m3: laps that never bank over 20 deg give no stall margin"),
    "farthest point after a failsafe": (350.0, "<=", "m", "T-404 M1: from the moment a failsafe or the airspeed guard acts, the keep-clear circle of the flight card. It comes on top of the fence line, and replaces it only from the start of the circle down after a low battery, with the changed script (fence_ends)"),
    "flies again after the landing": (1.0, "<=", "m", "T-429 M1: highest point of the CG after the first contact; standing it is at 0.3 m, a bounce stays under 0.4 m. A flight that takes off again is followed to the end of its log, also in the distance"),
    "60 deg bank change": (1.7, "<=", "s", "A-P11, D-255"), "roll rate": (44.8, ">=", "deg/s", "A-P11")}
def load(d):
    with open(os.path.join(d, "result.json")) as f: return json.load(f)
def read(d):
    with open(os.path.join(d, "case.fwd.csv")) as f: return list(csv.DictReader(f))
LANDS = ("battL", "battC", "battH", "allfs", "rcC", "rcH", "land")
def bad(k, x): lim, sense = LIM[k][:2]; return not (x <= lim + 1e-9 if sense == "<=" else x >= lim - 1e-9)      # nan is never inside a limit
def longest(m):
    b = n = 0
    for x in m: n = n + 1 if x else 0; b = max(b, n)
    return b * DT
def guard_at(r): return min([e[0] for e in r.get("events", []) if "landing.lua" in e[1] and "hover now" in e[1]], default=None)
def fence_ends(r):
    """T-404 M1, T-408 B3: the moment from which the 350 m circle counts instead of the fence, or None. Only with the script in which the fence just reports while the aircraft circles down after a low battery, and only from the start of that circle (mode 25) on. Every other flight, and every other crossing, is held to the fence from take-off to landing.
    T-410 S1: the autopilot also passes through mode 25 for 0.2 s when it is already below 50 m; only a circle of more than 1 s in a flight with a low battery alone (case battL) counts"""
    M = r.get("modes", []); circle = [t for (t, m), n in zip(M, [t for t, _ in M[1:]] + [math.inf]) if str(m) == "25" and n - t > 1.0]
    if "case=battL" not in [str(a) for a in r.get("args", [])]: return None
    cure = r.get("fence_quiet_low_battery") is True or "landlua=landing_v8t" in [str(a) for a in r.get("args", [])]; f = (r.get("marks") or {}).get("t_fail")      # the first one is what run_fwd.py read in the script the flight loaded (FN7), the second the trials T-407
    return min([t for t in circle if t >= f - 0.5], default=None) if cure and f is not None else None
def fault_time(mk, r, ft=None):
    """from here the clear circle counts, not the fence: battery, radio or GPS lost (whichever comes first), the airspeed guard, or a sensor made wrong on purpose"""
    return min([t for t in (mk.get("t_fail"), mk.get("t_gps"), guard_at(r), ft) if t is not None], default=None)
def backup_in_flight(r):
    """T-404 m10: the autopilot fell back to its backup position estimator after arming"""
    m = r.get("marks") or {}; a = m.get("t_armed", m.get("t_throttle"))
    return a is not None and any("DCM active" in e[1] and e[0] > a for e in r.get("events", []))
def cut(r, rows, t):
    """T-408 B4: the flight as it was up to the time t"""
    return dict(r, marks={k: v for k, v in (r.get("marks") or {}).items() if v is not None and (not k.startswith("t_") or v < t)}, modes=[m for m in r.get("modes", []) if m[0] < t], events=[e for e in r.get("events", []) if e[0] < t]), [x for x in rows if float(x["t"]) < t]
def one(tag, until=None):
    d = os.path.join(RUNS, tag); r = load(d); rows = read(d)
    if until is not None: r, rows = cut(r, rows, until)
    mk = {k: v for k, v in (r.get("marks") or {}).items() if v is not None}; c = {k: np.array([float(x[k]) for x in rows]) for k in rows[0]}
    T = c["t"]; N = len(T); at = lambda t: int(min(np.searchsorted(T, t), N - 1)); U = np.vstack([c["u%d" % k] for k in (1, 2, 3, 4)]); I = np.vstack([c["iw%d" % k] for k in (1, 2, 3, 4)]) if "iw1" in c else np.vstack([c["i%d" % k] for k in (1, 2, 3, 4)]) * 0.98 / np.maximum(U, 0.05);      # T-419: the plant logs the winding current; older logs: bus current over the command, too high in the one step where the command drops
    de = 0.5 * (c["dl"] + c["dr"]); el = np.maximum(abs(c["dl"]), abs(c["dr"])); args = [str(a) for a in r.get("args", [])]
    a0 = at(mk.get("t_armed", mk.get("t_throttle", T[0]))); up = np.where((c["alt"] > 5) & (np.arange(N) > a0))[0]; g = np.where((c["touch"] > 0) & (c["alt"] < 2) & (np.arange(N) > (up[0] if len(up) else N)))[0]; end = int(g[0]) if len(g) else N
    if len(g):                                                                          # the touch flag can miss the first contact (the feet bounce between two samples): take the first jump of the vertical speed in the 0.75 s before it
        j = [k for k in range(max(1, end - 15), end) if c["vu"][k] - c["vu"][k - 1] > 0.08]; end = j[0] if j else end
    ev = r.get("events", []); caps = [(e[0], float(e[1].split(" cap ")[1].split()[0])) for e in ev if "spin_cap V" in e[1] and " cap " in e[1]]; cap = np.full(N, caps[0][1] if caps else 0.94)      # no script: the static Q_M_SPIN_MAX of A.param
    for t, x in caps: cap[at(t):] = x
    q = at(mk["t_qstab"]) if "t_qstab" in mk else end; done = [e[0] for e in ev if "Transition VTOL done" in e[1]]; fw = at(mk["t_fwdone"]) if "t_fwdone" in mk else N
    vt = [t for t, m in r.get("modes", []) if m in ("QLAND", "QRTL") and "t_fwdone" in mk and t > mk["t_fwdone"]]; first = min(vt + [t - 4.0 for t in done[:1]], default=None)
    ret = at(mk["t_back"]) if "t_back" in mk else at(first) if first is not None else end; ret = min(max(ret, q), end); q = min(q, end)
    o = dict(run=tag, args=" ".join(a for a in args if a.split("=")[0] not in ("inst", "speedup", "mass", "foot_z")), fence="height only" if "P:FENCE_TYPE=1" in args else "off" if "fence=0" in args else "on", phases={}, in_flight=int(((T >= T[a0]) & (np.arange(N) < end)).sum()), judged=0)
    for n, i, j in (("hover", a0, q), ("forward", q, ret), ("return", ret, end)):
        if j <= i: continue
        o["judged"] += j - i
        s = slice(i, j); k = i + int(np.argmax(abs(de[s]))); per = [longest(U[m][s] >= 0.85) for m in range(4)]
        vert = [m for m in range(i, j) if c["pitch"][m] >= 82] if n == "return" else [i]; lm = [90 - c["pitch"][m] for m in range(vert[0], j) if c["alt"][m] > 1 or r.get("case") == "takeoff"] if vert and n != "forward" else []      # after the hand-over the lean counts from the first time the aircraft is within 8 deg of vertical
        o["phases"][n] = dict(secs=round((j - i) * DT, 1), use15=float(abs(de[s]).max() / 15), use_at=[round(float(T[k] - T[i]), 1), round(float(c["V"][k]), 1), round(float(c["pitch"][k]))], elevon=float(el[s].max()), stop_s=float((el[s] >= 19.9).sum() * DT), u=float(U[:, s].max()), ge85=max(per), full=max(longest(U[m][s] >= cap[s] - 0.005) for m in range(4)), amps=float(I[:, s].max()), V=float(c["V"][s].max()), vbus=float(c["vbus"][s].min()),
            lean=float(max(lm)) if lm else None)
        if n == "forward": f = min(max(fw, i), j); o["phases"][n].update(ge85_before=max(longest(U[m][i:f] >= 0.85) for m in range(4)), ge85_after=max(longest(U[m][f:j] >= 0.85) for m in range(4)))
    o["peak"] = float(c["alt"].max()); again = float(c["alt"][end:].max()) if len(g) else 0.0; last = N if again > LIM["flies again after the landing"][0] else end; o["far"] = float(np.hypot(c["pn"], c["pe"])[:last].max()); o["touch"] = None
    if len(g):
        med = lambda k: float(c[k][end - 1]); hb, hn = math.radians(c["hdg_belly"][end - 1]), math.radians(c["hdg_nose"][end - 1]); L = 90 - med("pitch"); vn = med("vn") * math.cos(hb) + med("ve") * math.sin(hb); vw = -med("vn") * math.sin(hb) + med("ve") * math.cos(hb); sg = 1 if vn >= 0 else -1
        o["touch"] = dict(sink=-med("vu"), side=math.hypot(vn, vw), v_narrow=abs(vn), v_wide=abs(vw), lean=L, lean_n=sg * L * math.cos(hn - hb), lean_w=L * math.sin(hn - hb), lean_end=float(90 - c["pitch"][-1]), fell=bool(90 - c["pitch"][-1] > 45), after=float((90 - c["pitch"][end:]).max()), log=float(T[-1] - T[end]))
    if "t_roll1" in mk:
        i, z = at(mk["t_roll1"]), at(mk["t_roll3"]); x = np.degrees(np.unwrap(np.radians(c["roll"][i - 2:z]))); h = np.where(abs(x - x[2]) >= 60)[0]; o["roll_s"] = float((h[0] - 2) * DT) if len(h) else None; o["roll_rate"] = float(abs(c["p"][at(mk["t_roll0"]):z]).max())
    P = o["phases"]; kv = dict(x.split("=", 1) for x in args if "=" in x); v = [("all", "highest point", o["peak"])]
    if "reached_alt" in r: v.append(("hover", "height reached", 1.0 if r["reached_alt"] else 0.0))
    for n, p in P.items():
        v += [(n, "pitch use", p["use15"]), (n, "elevon at the stop", p["stop_s"]), (n, "motor at full", p["full"]), (n, "motor winding current", p["amps"]), (n, "airspeed", p["V"])]
        v.append((n, "motor >= 0.85, motors steer", p["ge85"]))
        if p["lean"] is not None: v.append((n, "hover lean", p["lean"]))
    ab = kv.get("abort", "")      # T-386, the pilot breaks the transition off: <-s> before the hand-over, <s> after it (may come before 1.3 Vs), turn / down (entry complete)
    if "forward" in P and not ab.startswith("-"): v.append(("forward", "hand-over completed", 1.0 if "t_fwdone" in mk else 0.0))
    if "forward" in P and "t_fbwa" in mk:
        i = at(mk["t_fbwa"]); z = at(min([t for t, m in r.get("modes", []) if str(m).startswith("Q") and t > mk["t_fbwa"]] + [mk.get("t_back", 1e9)])); f = np.where(c["V"][i:z] >= VS1 * math.sqrt(r["mass"]))[0]
        if len(f): v.append(("forward", "angle of attack in forward flight", float(c["alpha"][i + f[0]:z].max())))
        i = at(mk["t_fbwa"]); z = min(at(mk["t_fbwa"] + 40), ret); f = np.where(c["V"][i:z] >= 17.95)[0]
        v.append(("forward", "climb in the transition", float(c["alt"][i:max(z, i + 1)].max() - c["alt"][q])))      # T-421: a refused entry stays in the hover, z = i
        if ab in ("", "turn", "down"): v.append(("forward", "time to 1.3 Vs", float(T[i + f[0]] - T[i]) if len(f) else math.nan))
    if "forward" in P and "t_cruise_mode" in mk:                                          # T-390: wing-borne flight from 3 s after the CRUISE switch to the first hover or VTOL landing mode ("ret" can start up to 4 s earlier and would cut off the last turn)
        z = at(min([t for t, m in r.get("modes", []) if str(m).startswith("Q") and t > mk["t_cruise_mode"]] + [mk.get("t_back", 1e9)])) if len(r.get("modes", [])) else ret; i = min(at(mk["t_cruise_mode"] + 3), z); b = np.abs(c["roll"][i:z]); f = c["V"][i:z] * np.sqrt(np.maximum(0.03, np.cos(np.radians(b)))) / (VS1 * math.sqrt(r["mass"])); tn = b > 20
        if tn.any(): v += [("forward", "stall margin in the turns, median", float(np.median(f[tn]))), ("forward", "stall margin in the turns, lowest moment", float(f.min()))]
        cn = lambda a, b: float((abs(c["nz"][a:b]) * r["mass"] * 9.80665 / (0.6 * c["V"][a:b] ** 2 * 0.2262)).max()); sw = at(mk["t_cruise_mode"]); v += [("forward", "lift coefficient at the switch to cruise", cn(at(mk["t_cruise_mode"] - 1), at(mk["t_cruise_mode"] + 3))),
            ("forward", "speed over stall speed after the switch to cruise", float(c["V"][sw:at(mk["t_cruise_mode"] + 3)].min()) / (VS1 * math.sqrt(r["mass"]))), ("forward", "height lost after the switch to cruise", float(c["alt"][sw] - c["alt"][sw:at(mk["t_cruise_mode"] + 6) + 1].min()))]
        if kv.get("case") == "trans" and float(kv.get("laps", 0)) > 0 and not ab and guard_at(r) is None: v.append(("forward", "a turn was flown", 1.0 if tn.any() else 0.0))
    t0 = min([t for t in (mk.get("t_fwdone"), mk.get("t_cruise_mode"), guard_at(r)) if t is not None], default=None)      # T-404 m1: from the hand-over, or from the answer of the airspeed guard, whichever comes first
    if "forward" in P and t0 is not None:
        z = at(min([t for t, m in r.get("modes", []) if str(m).startswith("Q") and t > t0] + [mk.get("t_back", 1e9)])); j = next((k for k in range(z, N) if c["pitch"][k] >= 82), end); v.append(("forward", "lowest height in forward flight", float(c["alt"][at(t0):max(j, z, at(t0) + 1)].min())))
    ft = mk.get("t_asfail", mk.get("t_aslow", mk.get("t_fbwa"))) if "forward" in P and guard_trip(r) is None else None      # a sensor made wrong on purpose: the fault starts here
    tf = fault_time(mk, r, ft); o["crossed"] = False
    if o["fence"] == "on":
        k = "farthest point, breach on purpose" if on_purpose(kv) else "farthest point, wind behind" if "forward" in P and float(kv.get("wind", 0)) > 0 and 90 < float(kv.get("from", 0)) < 270 else "farthest point"
        if k == "farthest point" and tf is not None: d2 = np.hypot(c["pn"], c["pe"])[:last]; i = min(at(tf), end - 1); tc = fence_ends(r); v += [("all", k, float(d2[:min(at(tc), end - 1) + 1].max()) if tc is not None else o["far"]), ("all", "farthest point after a failsafe", float(d2[i:].max()))]; o["crossed"] = bool(d2[i:].max() > FENCE)
        else: v.append(("all", k, o["far"]))
    if o["touch"]: x = o["touch"]; v += [("touchdown", "sink at touchdown", x["sink"]), ("touchdown", "side speed, belly to back", x["v_narrow"]), ("touchdown", "side speed, along the span", x["v_wide"]), ("touchdown", "fell over", x["lean_end"]), ("touchdown", "lean after contact", x["after"]), ("touchdown", "log after contact", x["log"]), ("touchdown", "flies again after the landing", again)]
    if o["touch"] or kv.get("case") in LANDS or kv.get("chain") == "1": v.append(("touchdown", "landed", 1.0 if o["touch"] else 0.0))
    if "forward" in P and guard_trip(r) is not None: v.append(("forward", "airspeed guard takes out a good sensor", guard_trip(r)))
    if "forward" in P and guard_dead(r) is not None: v.append(("forward", "dead airspeed sensor answered", guard_dead(r)))
    if kv.get("case") == "roll": v += [("roll test", "60 deg bank change", o["roll_s"] if o.get("roll_s") else math.nan), ("roll test", "roll rate", o.get("roll_rate", math.nan))]
    o["values"] = v; o["fails"] = [(n, k, round(x, 3)) for n, k, x in v if bad(k, x)]; return o
def on_purpose(kv): return (kv.get("case") == "allfs" and kv.get("steer", "0") != "1") or kv.get("out") == "1" or "passive" in kv or kv.get("case") == "hdrift"
def guard_trip(r):
    """T-395: 1 = landing.lua took the airspeed sensor out of control although it was within 7 % of the truth, 0 = it did not, None = the sensor was wrong on purpose"""
    a = [str(x) for x in r.get("args", [])]; kv = dict(x.split("=", 1) for x in a if "=" in x)
    if "asfail" in kv or "asrtl" in kv or "aslow" in kv or float(kv.get("P:SIM_ARSPD_FAIL", 0)) or not 1.75 <= float(kv.get("P:SIM_ARSPD_RATIO", 2)) <= 2.3: return None
    return tripped(r)
def tripped(r): return float(any("landing.lua" in e[1] and "hover now" in e[1] for e in r.get("events", [])))
def guard_dead(r):
    """T-400: 1 = the sensor died in this flight and landing.lua answered, 0 = it did not answer, None = the sensor did not die"""
    a = [str(x) for x in r.get("args", [])]; kv = dict(x.split("=", 1) for x in a if "=" in x)
    if "asrtl" in kv and not (r.get("marks") or {}).get("t_asfail"): return 0.0      # T-404 m2: the way home never came, so the sensor never died: nothing was tested
    return tripped(r) if "asfail" in kv or "asrtl" in kv or float(kv.get("P:SIM_ARSPD_FAIL", 0)) else None
def table(R):
    out = []
    for k, (lim, sense, unit, src) in LIM.items():
        for ph in ("hover", "forward", "return", "all", "touchdown", "roll test"):
            v = [(x, o["run"]) for o in R for n, kk, x in o["values"] if kk == k and n == ph]
            if not v: continue
            nan = [y for y in v if y[0] != y[0]]; x, run = nan[0] if nan else (max if sense == "<=" else min)(v); over = [a for a, _ in v if bad(k, a)]; mar = None if lim == 0 or k in ("landed", "hand-over completed", "dead airspeed sensor answered", "height reached", "a turn was flown") else (lim - x) / lim if sense == "<=" else (x - lim) / lim
            out.append(dict(limit=k, phase=ph, worst=round(x, 3), lim=lim, unit=unit, run=run, over=len(over), runs=len(v), result="FAIL" if over else "thin" if mar is not None and mar < 0.05 else "pass", margin=None if mar is None else round(100 * mar, 1), source=src))
    return out
if __name__ == "__main__":
    name = sys.argv[1]; R = []; skipped = []
    for p in sys.argv[2:]:
        hit = sorted(d for d in glob.glob(os.path.join(RUNS, p)) if os.path.isdir(d))
        if not hit: sys.exit("no run folder matches " + p)
        for d in hit:
            if os.path.exists(os.path.join(d, "case.fwd.csv")) and os.path.exists(os.path.join(d, "result.json")):
                try: R.append(one(os.path.basename(d)))
                except Exception as e: skipped.append((os.path.basename(d), repr(e)[:160]))
            else: skipped.append((os.path.basename(d), "no forward-flight log or no result file"))
    S = table(R); json.dump(dict(runs=R, table=S, not_judged=skipped), open(os.path.join(H, "results_%s.json" % name), "w"), indent=0)
    for o in R:
        t = o["touch"]; print("%-20s fence %-11s %s | %s" % (o["run"], o["fence"], "touch sink %.2f side %.2f lean %.0f end %.0f" % (t["sink"], t["side"], t["lean"], t["lean_end"]) if t else "no touchdown", "; ".join("%s %s %.3g" % f for f in o["fails"]) or "all limits met"))
    print("\n%-32s %-10s %8s %7s %-9s %-6s %8s  %-22s %s" % ("limit", "phase", "worst", "limit", "unit", "result", "margin %", "run", "runs over"))
    for s in S: print("%-32s %-10s %8.3f %7.4g %-9s %-6s %8s  %-22s %d of %d" % (s["limit"], s["phase"], s["worst"], s["lim"], s["unit"], s["result"], "-" if s["margin"] is None else s["margin"], s["run"], s["over"], s["runs"]))
    ex = [o["run"] for o in R if o["fence"] != "on"]; print("\nFarthest point not judged (radius fence off on purpose: straight test legs):", ", ".join(ex) or "none"); print("NOT JUDGED:", "; ".join("%s (%s)" % x for x in skipped) or "none")
