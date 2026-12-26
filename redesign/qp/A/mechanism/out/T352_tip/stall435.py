"""T-435: reads the simulated stall flights as TP-11 reads the log of the real one, and compares the reading with the lift the simulated wing really has.
reading = 0.96 x 2 x (belly-axis acceleration x mass) / (rho S V^2), highest mean over 0.3 s from the moment the motors are at idle (every output under 0.12) to 0.5 s after the end of the test (T-436 F8; until then from the switch on). A flight counts when that highest mean ends 0.3 s or more before the end of the window: the lift had passed its peak. Speed, acceleration and mass are the true ones of the simulation, not sensor readings.  truth = highest trimmed lift of sitl/a_aero.py (elevons hold the moment at zero, motors off) at the CG of the flight.
usage: python -B -I stall435.py <tag> [...]   (or no tag: every T435_st_* flight of prep/t435_list.txt)  -> table and stall435.json"""
import csv, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.normpath(os.path.join(H, "..", "..", "..")); S = os.path.join(A, "sitl"); sys.path.insert(0, S)
import a_aero as AE
v = lambda q, k: float(q[k])
def truth(cg, cl=0.75, ast=17.0):
    AE.set_cg(cg); AE.CLMAX = cl; AE.ASTALL = math.radians(ast); best = 0.0
    for i in range(20, 260):
        a = math.radians(i / 10); u, w = 15 * math.cos(a), 15 * math.sin(a); f = lambda d: AE.airframe(u, 0, w, 0, 0, 0, d, d)[1][1]; lo, hi = -math.radians(20), math.radians(20)
        if f(lo) * f(hi) > 0: continue
        for _ in range(50):
            m = (lo + hi) / 2; lo, hi = (lo, m) if f(lo) * f(m) <= 0 else (m, hi)
        X = AE.airframe(u, 0, w, 0, 0, 0, m, m)[0]; best = max(best, (-X[2] * math.cos(a) + X[0] * math.sin(a)) / (0.5 * AE.RHO * 225 * AE.S_W))
    return best
def one(t):
    r = json.load(open(os.path.join(S, "runs", t, "result.json"))); k = r["marks"]; a = dict(x.split("=", 1) for x in r["args"] if "=" in x); m = float(a["mass"]); R = list(csv.DictReader(open(os.path.join(S, "runs", t, "case.fwd.csv")))); T = [v(q, "t") for q in R]
    um = lambda q: max(v(q, "u%d" % j) for j in (1, 2, 3, 4)); END = k["t_break"] + 0.5; IDLE = next((v(q, "t") for q in R if v(q, "t") > k["t_stall0"] + 0.3 and um(q) < 0.12), END)
    A_ = [q for q in R if IDLE <= v(q, "t") <= END]; n = max(1, round(0.3 / (T[1] - T[0]))); B = [q for q in R if k["t_break"] <= v(q, "t") <= k["t_break"] + 12]; best = (0.0, 0.0, 0.0, END)
    for i in range(len(A_) - n):
        w = A_[i:i + n]; V = sum(v(q, "V") for q in w) / n; nz = sum(v(q, "nz") for q in w) / n; best = max(best, (0.96 * 2 * nz * m * 9.80665 / (1.2 * 0.2262 * V * V), V, v(w[0], "t") - k["t_stall0"], v(w[-1], "t")))
    c = a.get("clmax", "0.75").split(":"); tr = truth(float(a["cg"]) * (1e-3 if float(a["cg"]) > 1 else 1), float(c[0]), float(c[1]) if len(c) > 1 else 17.0); far = max(math.hypot(v(q, "pn"), v(q, "pe")) for q in R)
    return dict(tag=t, counts=best[3] <= END - 0.3, t_idle=IDLE - k["t_stall0"], wing=a.get("clmax", "0.75"), mass=m, cg=a["cg"], why=r.get("stall_end"), read=best[0], true=tr, err=best[0] / tr - 1, V=best[1], t_read=best[2], t_break=k["t_break"] - k["t_stall0"], start=k["alt_stall0"], low=min(v(q, "alt") for q in B), top=max(v(q, "alt") for q in R), far=far, u=max(max(v(q, "u%d" % j) for j in (1, 2, 3, 4)) for q in B))
if __name__ == "__main__":
    L = sys.argv[1:] or [l.split(" :: ")[0] for l in open(os.path.join(H, "prep", "t435_list.txt"), encoding="utf-8") if "_st_" in l]; O = [one(t) for t in L]
    for o in O: print(("counts " if o["counts"] else "NOT    ") + "%-24s idle %.1f read %.1f wing %-8s %.2f kg cg %s | reading %.3f truth %.3f error %+5.1f %% | %.1f m/s, stick to break %.1f s, %s | height %.0f -> %.1f, lost %.1f, far %.0f, motor %.2f" % (o["tag"], o["t_idle"], o["t_read"], o["wing"], o["mass"], o["cg"], o["read"], o["true"], 100 * o["err"], o["V"], o["t_break"], o["why"], o["start"], o["low"], o["start"] - o["low"], o["far"], o["u"]))
    e = [100 * o["err"] for o in O if o["counts"]] or [0.0]; print("%d of %d count; " % (sum(o["counts"] for o in O), len(O)) + "error %.1f to %.1f %%, break %.1f to %.1f s, lowest %.1f m, top %.1f m, lost at most %.1f m, farthest %.0f m, speed at the reading %.1f to %.1f" % (min(e), max(e), min(o["t_break"] for o in O), max(o["t_break"] for o in O), min(o["low"] for o in O), max(o["top"] for o in O), max(o["start"] - o["low"] for o in O), max(o["far"] for o in O), min(o["V"] for o in O), max(o["V"] for o in O)))
    if not sys.argv[1:]: json.dump(O, open(os.path.join(H, "stall435.json"), "w"), indent=0)
