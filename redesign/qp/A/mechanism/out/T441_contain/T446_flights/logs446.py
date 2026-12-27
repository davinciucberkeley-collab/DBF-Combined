"""T-446: the touch test of landing_t446.lua replayed on the autopilot's own log (runs/T446_*/logs/*.BIN: QTUN.ThO, QTUN.Alt). When does each part let go after the first contact, and how near was it to a motor stop in the air?  <venv python> -B logs446.py  (15 s; pymavlink)"""
import csv, glob, json, os
from pymavlink import mavutil
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(H, "..", "..", "..", "..", "sitl", "runs"); LINE, DROP, HOLD, TAU = 0.60 * 0.343, 0.2, 1.5, 0.5
def window(q, use_thr):
    """longest window under way in q, its start; and the starts; hs smoothed as in the script"""
    hs = q[0][2]; s = None; best = (0, 0); st = []; pt = q[0][0]
    for t, o, h in q:
        hs += min(1, (t - pt) / TAU) * (h - hs); pt = t
        if use_thr and o >= LINE: s = None
        elif s is None or max(hi, hs) - min(lo, hs) >= DROP: s = t; lo = hi = hs; st.append(t)
        else: lo = min(lo, hs); hi = max(hi, hs)
        if s is not None and t - s > best[0]: best = (t - s, s)
    return best, st
for tag in ("T446_both_a340", "T446_both_calm"):
    r = json.load(open(os.path.join(RUNS, tag, "result.json"))); t0 = r["marks"]["t_gps"]; L = list(csv.reader(open(os.path.join(RUNS, tag, "case.fwd.csv")))); it, vu, al = (L[0].index(k) for k in ("touch", "vu", "alt")); R = [[float(x) for x in l] for l in L[1:]]
    e = next((i for i, x in enumerate(R) if x[0] > t0 and x[it] > 0), None)
    if e is None: print("%s: no touch in the record; script errors: %d" % (tag, sum("Lua: Error" in s for t, s in r["events"]))); continue
    j = [k for k in range(e - 15, e) if R[k][vu] - R[k - 1][vu] > 0.08]; touch = R[j[0] if j else e][0] - t0      # first contact as in judge444.py
    low = next(x[0] for x in R if x[0] - t0 > 14 and x[al] < 10) - t0; q = []; m = mavutil.mavlink_connection(sorted(glob.glob(os.path.join(RUNS, tag, "logs", "*.BIN")))[-1])
    while True:
        x = m.recv_match(type="QTUN")
        if x is None: break
        q.append((x.TimeUS * 1e-6 - t0, x.ThO, x.Alt))
    off = next((t - t0 for t, s in r["events"] if "TOUCH" in s), None); g = [x for x in q if touch - 1 <= x[0] <= (off or 1e9)]; air = [x for x in q if low <= x[0] < touch]
    print("%s: first contact %.2f s after the loss, message of the script %s" % (tag, touch, "%.2f s after it" % (off - touch) if off else "NEVER"))
    print("  throttle for the last time over %.3f: %.2f s after the contact; windows of the test start at %s s" % (LINE, max(x[0] for x in g if x[1] >= LINE) - touch, ", ".join("%.2f" % (t - touch) for t in window(g, True)[1])))
    print("  in the air below 10 m (%.1f s): lowest throttle %.2f; longest window with the throttle %.2f s, by the height alone %.2f s, limit %.1f" % (touch - low, min(x[1] for x in air), window(air, True)[0][0], window(air, False)[0][0], HOLD))
