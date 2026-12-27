"""T-444: two questions to the autopilot's own log (runs/T444_*/logs/*.BIN). Needs pymavlink: run with the python of the simulator (sitl/TOOLCHAIN.md).  <venv python> -B logs444.py  (15 s)
1. Why did the motors run on after the touch? The touch test of landing_t444.lua replayed on the logged throttle (QTUN.ThO) and height (QTUN.Alt): last sample with the throttle over the line, and every start of its 1 s window.
2. Why does the aircraft move by itself? Angle between the true vertical (SIM, the simulator's truth) and the vertical of the main estimator (XKQ, core 0) and of the estimate not in use (AHR2: the fallback until "DCM active", the main estimator after it), seen from the aircraft."""
import bisect, csv, glob, json, math, os
from pymavlink import mavutil
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(H, "..", "..", "..", "..", "sitl", "runs"); LINE, DROP, HOLD = 0.60 * 0.343, 0.3, 1.0
g = lambda q: (2 * (q[1] * q[3] - q[0] * q[2]), 2 * (q[2] * q[3] + q[0] * q[1]), q[0] ** 2 - q[1] ** 2 - q[2] ** 2 + q[3] ** 2)
for tag in ("T444_both_a340", "T444_both_calm"):
    r = json.load(open(os.path.join(RUNS, tag, "result.json"))); t0 = r["marks"]["t_gps"]; L = list(csv.reader(open(os.path.join(RUNS, tag, "case.fwd.csv")))); it = L[0].index("touch"); vu = L[0].index("vu"); R = [[float(x) for x in l] for l in L[1:]]
    e = next(i for i, x in enumerate(R) if x[0] > t0 and x[it] > 0); j = [k for k in range(e - 15, e) if R[k][vu] - R[k - 1][vu] > 0.08]; touch = R[j[0] if j else e][0] - t0      # first contact as in judge444.py
    q, S, K, A, noise = [], [], [], [], None; m = mavutil.mavlink_connection(sorted(glob.glob(os.path.join(RUNS, tag, "logs", "*.BIN")))[-1])
    while True:
        x = m.recv_match(type=["QTUN", "SIM", "XKQ", "AHR2", "PARM"])
        if x is None: break
        k = x.get_type()
        if k == "PARM": noise = x.Value if x.Name == "SIM_BARO_RND" else noise; continue
        t = x.TimeUS * 1e-6 - t0
        if k == "QTUN": q.append((t, x.ThO, x.Alt))
        elif k == "XKQ" and x.C: pass
        else: {"SIM": S, "XKQ": K, "AHR2": A}[k].append((t, g((x.Q1, x.Q2, x.Q3, x.Q4))))
    off = next(t for t, s in r["events"] if "TOUCH" in s) - t0; w = [x for x in q if touch <= x[0] <= off]
    print("\n%s: touch %.2f s after the loss, motors off %.2f s after the touch; barometer noise of the simulator %.1f m" % (tag, touch, off - touch, noise)); print("  throttle for the last time over the line %.3f: %.2f s after the touch; largest and smallest logged height from there on %.2f and %.2f m" % (LINE, max([x[0] for x in w if x[1] >= LINE]) - touch, *[f(x[2] for x in w if x[0] > max([y[0] for y in w if y[1] >= LINE])) for f in (max, min)]))
    s = None; W = []
    for t, o, h in w:
        if o >= LINE: s = None
        elif s is None or abs(h - s[1]) >= DROP: s = (t, h); W.append("%.2f" % (t - touch))
    print("  window of the touch test starts, s after the touch:", ", ".join(W))
    for tau in (0.2, 0.5, 1.0, None):                                      # T-445 F3: the same test with the height smoothed over tau s, or without the height
        f = q[0][2]; s = None; hit = None
        for x, y in zip(q, q[1:]):
            f += min(1.0, (y[0] - x[0]) / (tau or 1.0)) * (y[2] - f)
            if y[0] < touch - 3: continue
            if y[1] >= LINE: s = None
            elif s is None or (tau and abs(f - s[1]) >= DROP): s = (y[0], f)
            elif y[0] - s[0] >= HOLD: hit = y[0]; break
        print("  %s: motors off %s" % ("height smoothed over %.1f s" % tau if tau else "without the height", "%.1f s after the touch" % (hit - touch) if hit else "%.1f s after the touch (the log ends before)" % (s[0] + HOLD - touch) if s else "never"))
    near = lambda L, s: L[min(bisect.bisect([a[0] for a in L], s), len(L) - 1)][1]; ang = lambda a, b: math.degrees(math.acos(max(-1, min(1, sum(u * v for u, v in zip(a, b))))))
    print("  s after the loss: error of the main estimator / of the other one, deg:", ", ".join("%d: %.1f / %.1f" % (s, ang(near(S, s), near(K, s)), ang(near(S, s), near(A, s))) for s in (2, 6, 8, 9, 10, 11, 12, 14, 16, 20, 25, 30, 35, 40, 44)))
    print("  the change-over: %s" % ", ".join("%.1f s %s" % (t - t0, s) for t, s in r["events"] if "DCM active" in s))
