"""T-450 (AM-471): the two flights with the short radio contact. First everything of ../T444_flights/judge444.py (simulator's true record), then from the autopilot's own log: the contact, the modes, the touch test, the script memory; then the worst moment of a lap by the rule of moments444.py with the way through the air of these flights. Written before the flights.
PYTHONPATH=<simulator folder>/venv/Lib/site-packages python -B judge450.py [--calc]   (numpy from the system Python, pymavlink from the simulator venv, both 3.14; --calc: only the calculation of the places expected before the flights)"""
import csv, glob, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "T444_flights"), os.path.join(H, "..")]; sys.dont_write_bytecode = True
import moments444 as M, where441 as W
TAGS = ("T450_both_w2", "T450_both_w1"); HOLDLINE, DROP, HOLD, TAU = 0.60 * 0.343, 0.2, 1.5, 0.5      # touch test of landing_t450.lua
def windows(q):
    """the touch test replayed on (t, throttle, height): longest window under way"""
    hs = q[0][2]; pt = q[0][0]; s = None; best = 0.0; lo = hi = hs
    for t, o, h in q:
        hs += min(1, (t - pt) / TAU) * (h - hs); pt = t
        if o >= HOLDLINE: s = None
        elif s is None or max(hi, hs) - min(lo, hs) >= DROP: s = t; lo = hi = hs
        else: lo = min(lo, hs); hi = max(hi, hs)
        if s is not None: best = max(best, t - s)
    return best
def log(tag):
    from pymavlink import mavutil
    r = json.load(open(os.path.join(W.RUNS, tag, "result.json"))); t0 = r["marks"]["t_gps"]; L = list(csv.reader(open(os.path.join(W.RUNS, tag, "case.fwd.csv")))); h = L[0]; R = [[float(x) for x in l] for l in L[1:]]; ia, iv, it = (h.index(k) for k in ("alt", "vu", "touch"))
    e = next((i for i, x in enumerate(R) if x[0] > t0 and x[it] > 0 and x[ia] < 2), None)
    if e: j = [k for k in range(e - 15, e) if R[k][iv] - R[k - 1][iv] > 0.08]; e = j[0] if j else e      # first contact as in judge444.py
    touch = R[e][0] if e else None; at = lambda t: min(R, key=lambda x: abs(x[0] - t))
    msg, mode, q, scr, parm = [], [], [], [], {}; m = mavutil.mavlink_connection(sorted(glob.glob(os.path.join(W.RUNS, tag, "logs", "*.BIN")))[-1])
    while True:
        x = m.recv_match(type=["MSG", "MODE", "QTUN", "SCR", "PARM"])
        if x is None: break
        t = x.TimeUS * 1e-6; k = x.get_type()
        if k == "MSG": msg.append((t, x.Message))
        elif k == "MODE": mode.append((t, x.ModeNum))
        elif k == "QTUN": q.append((t, x.ThO, x.Alt))
        elif k == "SCR": scr.append((t, x.Name, x.Runtime, x.Total_mem, x.Run_mem))
        else: parm[x.Name] = x.Value
    print("\n### %s, from the autopilot's log (seconds after the loss)\n" % tag); print("scripts on the card %s; start text: %s" % (r.get("scripts"), [s for t, s in msg if "landing.lua loaded" in s] or [s for t, s in r["events"] if "landing.lua loaded" in s]))
    act = next((t for t, s in msg if "GPS+RADIO LOST" in s), None); print("script acts at %s; that message %d times" % ("%.2f" % (act - t0) if act else "NEVER", sum("GPS+RADIO LOST" in s for t, s in msg)))
    on = [t for t, s in msg if s == "Throttle failsafe on" and t > t0]; off = [t for t, s in msg if s == "Throttle failsafe off" and t > t0]
    if len(on) > 1 and off:
        a, b = off[0], on[1]; c0, c1 = a - 0.04, b - 1.0 - 0.18      # off: the 3rd good pass at 50 Hz; on: the 10th bad one, 1.0 s after the last frame (radio.cpp control_failsafe)
        print("radio contact: 'failsafe off' %.2f, 'on' again %.2f, so frames from about %.2f to %.2f = **%.2f s**; the script was told 'radio good' for about %.2f s; height %.1f m" % (a - t0, b - t0, c0 - t0, c1 - t0, c1 - c0, b - a - 0.18, at(a)[ia]))
        dh = at(a)[ia] - at(a + 5)[ia]; before = (at(a - 5)[ia] - at(a)[ia]) / 5; print("sinks %.2f m/s in the 5 s before, %.1f m in the 5 s from the contact on: time lost against 2.0 m/s **%.2f s**, against the 5 s before %.2f s; lowest sink rate from the contact to 3 s later %.2f m/s, in the 5 s before %.2f" % (before, dh, 5 - dh / 2.0, 5 - dh / before, -max(x[iv] for x in R if a <= x[0] <= a + 3), -max(x[iv] for x in R if a - 5 <= x[0] <= a)))
    else: print("NO radio contact in the log: failsafe on %s, off %s" % (on, off))
    print("modes from the loss on: " + ", ".join("%+.2f %d" % (t - t0, n) for t, n in mode if t >= t0 - 1)); after = [(t, n) for t, n in mode if act and t > act + 0.1]
    print("time in another mode than QLAND (20) from the script's message to the touch: %.2f s" % sum(min(b[0], touch or 1e9) - a[0] for a, b in zip(after, after[1:] + [(touch or a_end(q), 0)]) if a[1] != 20 and a[0] < (touch or 1e9)))
    if touch:
        dis = next((t for t, s in msg if "TOUCH" in s), None); low = next(x[0] for x in R if x[0] - t0 > 14 and x[ia] < 10); air = [x for x in q if low <= x[0] < touch]
        print("touch %.2f; script stops the motors %s; in the air below 10 m (%.1f s): lowest throttle %.2f, longest window of the touch test %.2f s of %.1f" % (touch - t0, "%.2f s after it" % (dis - touch) if dis else "NEVER", touch - low, min(x[1] for x in air), windows(air), HOLD))
    print("script memory (SCR, %d lines, SCR_HEAP_SIZE %s): " % (len(scr), parm.get("SCR_HEAP_SIZE")) + ("largest Total_mem %d, first %d, last %d; largest Run_mem by script %s; longest run, us %s; before arming %d lines" % (max(x[3] for x in scr), scr[0][3], scr[-1][3], {n: max(x[4] for x in scr if x[1] == n) for n in {x[1] for x in scr}}, {n: max(x[2] for x in scr if x[1] == n) for n in {x[1] for x in scr}}, sum(x[0] < r["marks"]["t_armed"] for x in scr)) if scr else "NOTHING LOGGED"))
    print("pre-arm texts: %s" % [(round(t, 1), s) for t, s in r["events"] if s.startswith(("PreArm", "Arm:"))]); print("memory or script fault texts: %s" % [s for t, s in msg + r["events"] if "Lua:" in s or "SCR_HEAP" in s or "STOPPED" in s or "Scripting" in s])
def a_end(q): return q[-1][0]
def lap(tags):
    """the rule of moments444.py on all moments of the lap, with the way of these flights"""
    T = {t: M.trace(t) for t in tags}; S = [f"FN7_{d}_a{a}_s{s}" for d in ("lo", "mid", "hi") for a in (340, 0, 20) for s in (1, 2)] + ["FN7_2laps"]; G = []; n = 0
    for t, o in T.items(): print("%s: way through the air from the loss to the touch, %.1f s: %.0f m ahead, %.0f m to the right; touch %.0f m from home; wind met / wind by the formula %.2f" % (t, o["p"][-1][0], o["p"][-1][1], o["p"][-1][2], o["touch"], o["q"] or 0))
    for tag in S:
        r = [[float(x) for x in l[:7]] for l in list(csv.reader(open(os.path.join(W.RUNS, tag, "case.fwd.csv"))))[1:]]; g = math.radians(json.load(open(os.path.join(W.RUNS, tag, "case.plant.json")))["cfg"]["wind_from_deg"]); mk = json.loads([l for l in open(os.path.join(W.RUNS, tag + ".out"), encoding="utf-8", errors="replace") if l.startswith("{")][-1])["mk"]
        w = (-math.cos(g), -math.sin(g)); rows = [x for x in r if mk["t_fwdone"] <= x[0] <= mk["t_cruise_end"] + 14]; step = rows[1][0] - rows[0][0]; k = round(3 / step)
        for i in range(0, len(rows) - k, max(1, round(0.5 / step))):
            x = rows[i]; u = W.wind(x[3], 2.0); va = (x[4] - u * w[0], x[5] - u * w[1]); n += 1
            if math.hypot(*va) > 8: G.append((x, w, va))
    print("\n| way of | wind at the hand | wind x | the rule at the flight's own moment | flown | farthest of %d moments | less the difference at the flown moment | outside 350 m |\n|" % n + "---|" * 8)
    for t, o in T.items():
        for hand in (2.0, 1.0):
            for fac in (W.FAC, 1.0): own = M.end(o, *o["at"], o["hand"], fac); res = [M.end(o, x, w, va, hand, fac) for x, w, va in G]; print("| %s | %.1f | %.2f | %.0f | %.0f | %.0f | %.0f | %.1f %% |" % (t, hand, fac, own, o["touch"], max(res), max(res) - own + o["touch"], 100 * sum(y > 350 for y in res) / n))
if __name__ == "__main__":
    if "--calc" in sys.argv:
        for t in ("T444_both_a340", "T444_both_calm"):
            o = M.trace(t); at = M.trace("T444_both_a340")["at"]; print("%s: the way of this flight at the moment of the wind flight, expected distance of the touch: " % t + "; ".join("%.1f m/s wind: %.0f to %.0f m" % (h, *sorted(M.end(o, *at, h, f) for f in (W.FAC, 1.0))) for h in (2.0, 1.0)))
    else:
        import judge444 as J
        for t in TAGS: J.flight(t); log(t)
        print("\n### Another moment of the lap (calculation)\n"); lap(TAGS)
