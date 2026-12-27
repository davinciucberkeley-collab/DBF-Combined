"""T-452 (AM-472): the 21 flights of T-441 stage 2 against the lines written before the flights (docs/audits/2026-12-26-T452-both-lost-21-flights.md, section 3). Written before the flights.
Place, touch, sink, side speed, motor output: the simulator's true record (case.fwd.csv, 20 Hz), by the rules of ../T444_flights/judge444.py (first contact, output of 0.85, "at full" = cap of the spin script less 0.005). Modes, messages, radio, script memory: the autopilot's own log.
PYTHONPATH=<simulator folder>/venv/Lib/site-packages python -B judge452.py [--test]      (30 s; numpy from the system Python, pymavlink from the simulator venv; --test: the two flights of T-450 must give the numbers of judge450.txt)"""
import glob, json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "..", "T353_table")]; sys.dont_write_bytecode = True
import numpy as np, results_t353 as X
LOST = ["T452_tog_s2", "T452_rc1_s1", "T452_rc1_s2", "T452_gps1_s1", "T452_gps1_s2", "T452_down_calm", "T452_home_s1", "T452_home_s2", "T452_land_s1", "T452_land_s2", "T452_hov_s1", "T452_hov_s2", "T452_entry1", "T452_entry3"]
SINGLE = {"T452_orc_a20": "T430h_rcc_a20_s3", "T452_orc_a350": "T430h_rcc_a350_s2", "T452_ogps_a20": "T430h_gcr1_turn_a20", "T452_ogps_a340": "T430h_gcr1_turn_a340"}
BACK = ["T452_rcback", "T452_gpsback", "T452_gap"]; TAGS = LOST + list(SINGLE) + BACK
DIST, SINK, OFF = 350.0, 1.2, 5.0
def phase(tag): return next((m for k, m in (("_entry", 5), ("_home", 21), ("_land", 20), ("_hov", 19)) if k in tag), 7)      # T-453 P1: the autopilot's mode just before the first loss: FBWA (nose coming down), QRTL, QLAND, QLOITER; everywhere else CRUISE
def his(z, mark):
    """T-453 P2: s after the first loss at which the pilot has it again after the mark: QHOVER or QSTABILIZE that lasts 0.5 s or more. A shorter one is his switch, taken back by the script"""
    if z["mk"].get(mark) is None: return None, None
    a = z["mk"][mark] - z["t1"]; M = z["modes"] + [(1e9, 0)]; return a, next((m for (m, n), (e, _) in zip(M, M[1:]) if n in (17, 18) and m >= a + 1.0 and e - m >= 0.5), None)
def safe(tag):
    """T-453 P5: a flight that broke off is a miss of its own and does not stop the others"""
    try: return one(tag)
    except Exception as e: return dict(tag=tag, broken="%s: %s" % (type(e).__name__, str(e)[:120]))
def log(tag):
    from pymavlink import mavutil
    o = dict(msg=[], mode=[], mem=[]); m = mavutil.mavlink_connection(sorted(glob.glob(os.path.join(X.RUNS, tag, "logs", "*.BIN")))[-1])
    while True:
        x = m.recv_match(type=["MSG", "MODE", "SCR"])
        if x is None: return o
        t = x.TimeUS * 1e-6; k = x.get_type()
        if k == "MSG": o["msg"].append((t, x.Message))
        elif k == "MODE": o["mode"].append((t, x.ModeNum))
        else: o["mem"].append(x.Total_mem)
def first(L, sub, since=0.0): return next((t for t, s in L if sub in s and t >= since), None)
def one(tag):
    d = os.path.join(X.RUNS, tag); r = X.load(d); rows = X.read(d); L = log(tag); mk = r["marks"]; c = {k: np.array([float(x[k]) for x in rows]) for k in ("t", "pn", "pe", "alt", "vn", "ve", "vu", "pitch", "touch", "wind", "u1", "u2", "u3", "u4")}
    T = c["t"]; N = len(T); at = lambda t: int(min(np.searchsorted(T, t), N - 1)); t1 = mk.get("t_loss1", min(v for v in (mk.get("t_gps"), mk.get("t_rcloss"), mk.get("t_fail")) if v is not None)); t2 = mk.get("t_both", mk.get("t_gap", t1)); i0 = at(t1); U = np.vstack([c["u%d" % k] for k in (1, 2, 3, 4)])
    caps = [(e[0], float(e[1].split(" cap ")[1].split()[0])) for e in r["events"] if "spin_cap V" in e[1] and " cap " in e[1]]; cap = np.full(N, caps[0][1] if caps else 0.94)
    for t, x in caps: cap[at(t):] = x
    g = np.where((c["touch"] > 0) & (c["alt"] < 2) & (np.arange(N) > i0))[0]; e = int(g[0]) if len(g) else None
    if e: j = [k for k in range(max(1, e - 15), e) if c["vu"][k] - c["vu"][k - 1] > 0.08]; e = j[0] if j else e
    home = np.hypot(c["pn"], c["pe"]); a = math.radians(r["cfg"]["wind_from_deg"]); own = np.hypot(c["vn"] + c["wind"] * math.cos(a), c["ve"] + c["wind"] * math.sin(a)); lean = 90 - c["pitch"]; full = lambda i, k: max(X.longest(U[m][i:k] >= cap[i:k] - 0.005) for m in range(4)); high = lambda i, k: max(X.longest(U[m][i:k] >= 0.85) for m in range(4))
    msg, mode = L["msg"], L["mode"]; act = first(msg, "GPS+RADIO LOST"); stop = first(msg, "TOUCH", t1); z = dict(tag=tag, t1=t1, t2=t2, lost_home=home[i0], lost_alt=c["alt"][i0], lost_speed=math.hypot(c["vn"][i0], c["ve"][i0]), hand=r["cfg"]["wind"], act=act and act - t2, acts=sum("GPS+RADIO LOST" in s for _, s in msg), mk=mk, args=r["args"], end=T[-1] - t1)
    z["modes"] = [(round(t - t1, 2), n) for t, n in mode if t >= t1 - 0.05]; z["before"] = [n for t, n in mode if t < t1 - 0.05][-1]; z["msgs"] = [(round(t - t1, 2), s) for t, s in msg if t >= t1 - 0.05]; z["mem"] = max(L["mem"], default=None); z["start"] = [s for _, s in r["events"] if "landing.lua loaded" in s][:1]
    z["faults"] = [s for _, s in msg + [tuple(x) for x in r["events"]] if any(w in s for w in ("Lua:", "SCR_HEAP", "STOPPED", "Scripting", "NOT off", "cannot set"))]
    if e:
        off = next((k for k in range(e, N) if U[:, k:].max() <= 0.02), None); z.update(touch=T[e] - t1, dist=home[e], rest=home[-1], sink=-c["vu"][e - 1], side=math.hypot(c["vn"][e - 1], c["ve"][e - 1]), off=T[off] - T[e] if off else None, air=any(U[:, k].max() <= 0.02 for k in range(i0, e)), full=max(full(i0, e), full(e, N)), high=high(i0, e), top=U[:, i0:e].max(), lean_after=lean[e:].max(), lean_end=lean[-1], jump=c["alt"][e:].max(), far=home[i0:].max(), stop=stop and stop - T[e])
        other = [(t, n) for t, n in mode if act and t > act + 0.1] + [(1e9, 0)]; z["not_qland"] = sum(max(0.0, min(b[0], T[e]) - x[0]) for x, b in zip(other, other[1:]) if x[1] != 20 and x[0] < T[e]) if act else None
        if act:
            s0 = next((k for k in range(at(act), e - 60) if c["vu"][k:k + 60].max() < -1.0), None); z.update(sinks=T[s0] - t1 if s0 else None, sink_home=home[s0] if s0 else None, sink_speed=own[s0] if s0 else None, sink_max=max(-(c["alt"][k + 20] - c["alt"][k]) for k in range(s0 or at(act), max(at(act) + 1, e - 20))))
    else: z.update(touch=None, dist=home[-1], full=full(i0, N), high=high(i0, N), top=U[:, i0:].max())
    on = [t for t, s in msg if s == "Throttle failsafe on" and t > t1]; of = [t for t, s in msg if s == "Throttle failsafe off" and t > t1]; z["contact"] = [round(b - 1.18 - x + 0.04, 2) for x, b in zip(of, on[1:])]; z["radio_on"], z["radio_off"] = [round(t - t1, 2) for t in on], [round(t - t1, 2) for t in of]
    return z
def order(modes): return [n for i, (t, n) in enumerate(modes) if i == 0 or modes[i - 1][1] != n]
def lines(z, ref=None):
    """(line, kept) for one flight"""
    if z.get("broken"): return [("no result that can be judged (%s)" % z["broken"], False)]
    t = z["tag"]; R = []; add = lambda n, k: R.append((n, bool(k))); add("lost in the planned phase of the flight (mode %d)" % phase(t), z["before"] == phase(t)); add("loads the trial script, no script fault", z["start"] == ["landing.lua loaded: TRIAL T-452, stops motors"] and not z["faults"])
    if ref is not None and ref.get("broken"): add("recorded flight can be read (%s)" % ref["broken"], False); return R
    if ref is not None:
        add("part 7 stays silent", z["acts"] == 0); add("same modes in the same order as %s" % ref["tag"], order(z["modes"]) == order(ref["modes"]) and z["before"] == ref["before"]); add("each change within 3 s of it", len(z["modes"]) == len(ref["modes"]) and all(abs(a[0] - b[0]) <= 3 for a, b in zip(z["modes"], ref["modes"]))); return R
    add("touches the ground", z["touch"] is not None)
    if z["touch"] is None: return R
    add("touch inside 350 m", z["dist"] <= DIST); add("sink 1.2 m/s or less", z["sink"] <= SINK); add("no motor at full", z["full"] == 0); add("motors never stopped in the air", not z["air"])
    add("script acts once", z["acts"] == 1)
    if t in LOST: add("script stops the motors, off within 5 s of the touch", z["stop"] is not None and z["off"] is not None and z["off"] <= OFF)
    if t == "T452_tog_s2": add("contact of 1.2 to 1.8 s in the log", any(1.2 <= x <= 1.8 for x in z["contact"])); add("in another mode than QLAND for 1.5 s at most", z["not_qland"] <= 1.5)
    if t == "T452_rcback":
        a, h = his(z, "t_radioback"); add("the pilot has it for 0.5 s or more, within 3.5 s of the first frame", h is not None and h - a <= 3.5); add("the script stops no motor", z["stop"] is None)
    if t == "T452_gpsback":
        b = first(z["msgs"], "GPS back"); add("GPS back: normal automatic landing (QLAND to the touch)", b is not None and b < z["touch"] and [n for m, n in z["modes"] if m <= z["touch"]][-1] == 20 and all(n == 20 for m, n in z["modes"] if b < m < z["touch"])); add("the script stops no motor, the autopilot does", z["stop"] is None and z["off"] is not None)
    if t == "T452_gap":
        a, h = his(z, "t_gap_end"); add("the pilot has it again for 0.5 s or more, within 3.5 s of the first frame, or it stands on the ground", a is not None and (h is not None and h - a <= 3.5 or a + 2.0 >= z["touch"])); add("the script stops no motor", z["stop"] is None)
    return R
def f(x, n=1): return "—" if x is None else "%.*f" % (n, x)
def show(Z, ref):
    print("| Flight | lost: home / height | acts after, s | sinks after, s | **touch, m from home** | sink | motors off, s | 0.85 for, s | at full, s | not QLAND, s | side speed | lean at the end | lines |\n|" + "---|" * 13)
    for z in Z:
        q = lines(z, ref.get(z["tag"])); miss = [n for n, k in q if not k]
        if z.get("broken"): print("| `%s` | **MISSED: %s** |" % (z["tag"], miss[0])); continue
        print("| `%s` | %.0f / %.0f | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (z["tag"], z["lost_home"], z["lost_alt"], f(z["act"], 2), f(z.get("sinks")), "**%.1f**" % z["dist"] if z["touch"] is not None else "NO TOUCH, %.0f at the end" % z["dist"], f(z.get("sink"), 2), f(z.get("off")), f(z["high"], 2), f(z["full"], 2), f(z.get("not_qland"), 2), f(z.get("side")), f(z.get("lean_end"), 0), "all %d kept" % len(q) if not miss else "**MISSED: " + "; ".join(miss) + "**"))
    for z in [z for z in Z if not z.get("broken")]:
        print("\n### %s\n\n%s\n" % (z["tag"], " ".join(x for x in z["args"] if x.split("=")[0] in ("case", "wind", "from", "seed", "bothlost", "lose", "first", "contact", "radioback", "gpsret", "gapat", "abort", "gpscut", "landlua")))); [print("- %s: %s" % ("kept" if k else "**MISSED**", n)) for n, k in lines(z, ref.get(z["tag"]))]
        print("- loss: first at %.1f s, second %.1f s later, %.1f m from home, %.1f m high, %.1f m/s over the ground; mode before %d" % (z["t1"], z["t2"] - z["t1"], z["lost_home"], z["lost_alt"], z["lost_speed"], z["before"])); print("- modes, s after the first loss: " + ", ".join("%+.2f %d" % m for m in z["modes"][:40]) + (" ... %d in all" % len(z["modes"]) if len(z["modes"]) > 40 else ""))
        if ref.get(z["tag"]) and not ref[z["tag"]].get("broken"): print("- modes of %s: " % ref[z["tag"]]["tag"] + ", ".join("%+.2f %d" % m for m in ref[z["tag"]]["modes"]) + "; touch %s m from home (this flight %s), sink %s (%s)" % (f(ref[z["tag"]]["dist"]), f(z["dist"]), f(ref[z["tag"]].get("sink"), 2), f(z.get("sink"), 2)))
        if z["touch"] is not None: print("- touch %.1f s after the first loss, %.1f m from home, rests at %.1f m, farthest %.1f m; sink %.2f, side speed %.2f m/s; script stops the motors %s, output gone %s after the touch; highest output before it %.2f; largest lean after it %.0f deg, at the end %.0f; highest point after it %.2f m" % (z["touch"], z["dist"], z["rest"], z["far"], z["sink"], z["side"], f(z["stop"], 2) + " s after it" if z["stop"] is not None else "never", f(z["off"], 2) + " s", z["top"], z["lean_after"], z["lean_end"], z["jump"]))
        if z.get("sinks"): print("- goes down for good (over 1.0 m/s for 3 s) from %.1f s on, %.0f m from home, %.1f m/s through the air; fastest second %.2f m/s" % (z["sinks"], z["sink_home"], z["sink_speed"], z["sink_max"]))
        print("- radio failsafe on %s, off %s, contacts %s s; script memory %s of 100000 bytes; script faults %s" % (z["radio_on"], z["radio_off"], z["contact"], z["mem"], z["faults"] or "none")); print("- texts: " + "; ".join("%+.1f %s" % m for m in z["msgs"] if "spin_cap" not in m[1])[:1800])
    bad = [z["tag"] for z in Z if any(not k for _, k in lines(z, ref.get(z["tag"])))]; print("\n%d flights, %d keep every line; missed: %s" % (len(Z), len(Z) - len(bad), ", ".join(bad) or "none"))
if __name__ == "__main__":
    if "--test" in sys.argv:
        for z, w in zip(map(one, ("T450_both_w2", "T450_both_w1")), ((346.4, 0.91, 4.0, 0.80, 0.01), (283.4, 0.94, 3.3, 0.78, 0.03))): got = (round(z["dist"], 1), round(z["sink"], 2), round(z["off"], 1), z["contact"][0], round(z["not_qland"], 2)); print(z["tag"], got, "right" if got == w else "WRONG, wanted %s" % (w,), "| lines missed:", [n for n, k in lines(z) if not k], "| goes down from %.1f s, %.2f m/s fastest, act %.2f, mem %s" % (z["sinks"], z["sink_max"], z["act"], z["mem"]))
        for a in ("T430h_rcc_a20_s3", "T430h_gcr1_turn_a340"): z = one(a); print(a, z["before"], z["modes"], f(z["dist"]), f(z.get("sink"), 2), "itself against itself:", [k for _, k in lines(z, z)][1:], "against a changed order:", [k for _, k in lines(z, dict(z, modes=z["modes"][:-1]))][1:])
    else:
        with ProcessPoolExecutor(12) as P: R = list(P.map(safe, TAGS + list(SINGLE.values())))
        show(R[:21], {t: z for t, z in zip(SINGLE, R[21:])})
