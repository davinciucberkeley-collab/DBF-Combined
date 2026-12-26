"""T-353: the pure hover runs (sitl/run_case.py) against their limits. results_t353.py judges the flights with a forward part.
Time judged: the whole hold, from the arrival of the wind (t = 0 in the plant log) to its end. Heading is held by the autopilot in these runs, so the +-20 deg rule of A-P8a (a rule for the pilot) is information; so are the position error and the time at the lower motor limit: no requirement gives a number.
usage: python -B -I hover_t353.py <name> <run folder pattern> ... -> hover_<name>.json and a printed table"""
import glob, json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(H, "..", "..", "..", "sitl", "runs")
SPIN_MIN = 0.23      # A.param Q_M_SPIN_MIN
def bad(x, lim): return not x <= lim + 1e-9
def longest(m, dt):
    n = b = 0
    for q in m: n = n + 1 if q else 0; b = max(b, n)
    return b * dt
def limits(cfg):
    """the 4 m/s card limit keeps 5 deg of lean in reserve; above it (A-P8: 7 m/s, 8 m/s gust) the line is Q_A_ANGLE_MAX itself"""
    return {"hover lean": 40.0 if cfg["wind"] + cfg.get("gust", 0.0) <= 5.0 else 45.0, "motor >= 0.85": 0.5, "motor at full": 0.0}
def one(tag):
    d = os.path.join(RUNS, tag); r = json.load(open(os.path.join(d, "result.json"))); a = np.genfromtxt(os.path.join(d, "case.csv"), delimiter=",", names=True); w = a[a["t"] >= 0]; dt = float(np.median(np.diff(w["t"])))
    U = np.vstack([w["u%d" % k] for k in (1, 2, 3, 4)]); L = limits(r["cfg"]); cap = [float(e[1].split(" cap ")[1].split()[0]) for e in r.get("events", []) if "spin_cap V" in str(e[1])]; full = min(cap + [1.0]) - 0.005
    o = dict(run=tag, wind=r["cfg"]["wind"], gust=r["cfg"].get("gust", 0.0), from_deg=r["cfg"]["wind_from_deg"], seconds=round(float(w["t"][-1]), 1), gap=round(float(np.diff(w["t"]).max()), 2), lean=float(w["lean"].max()), peak=float(U.max()),
             ge85=max(longest(u >= 0.85, dt) for u in U), full=max(longest(u >= full, dt) for u in U), floor=max(longest(u <= SPIN_MIN + 0.005, dt) for u in U), yaw=float(np.abs(w["yaw_err"]).max()), pos=float(w["pos_err"].max()), height=float(np.abs(w["alt_dev"]).max()))
    o["limits"] = L; v = {"hover lean": o["lean"], "motor >= 0.85": o["ge85"], "motor at full": o["full"]}
    o["fails"] = [k for k in v if bad(v[k], L[k])] + (["log too short"] if not o["seconds"] >= 40 else []) + (["gap in the log"] if o["gap"] > 0.3 else []); return o
if __name__ == "__main__":
    R = []; skipped = []
    for p in sys.argv[2:]:
        hit = sorted(d for d in glob.glob(os.path.join(RUNS, p)) if os.path.isdir(d))
        if not hit: sys.exit("no run folder matches " + p)
        for d in hit:
            try: R.append(one(os.path.basename(d)))
            except Exception as e: skipped.append((os.path.basename(d), repr(e)[:120]))
    json.dump(dict(runs=R, not_judged=skipped), open(os.path.join(H, "hover_%s.json" % sys.argv[1]), "w"), indent=0)
    print("%-14s %5s %5s %5s %6s %6s %7s %6s %6s %6s %6s  %s" % ("run", "wind", "gust", "from", "lean", "peak", ">=0.85", "full", "floor", "head", "pos", "result"))
    for o in R: print("%-14s %5.1f %5.1f %5.0f %6.1f %6.3f %7.2f %6.2f %6.2f %6.1f %6.2f  %s" % (o["run"], o["wind"], o["gust"], o["from_deg"], o["lean"], o["peak"], o["ge85"], o["full"], o["floor"], o["yaw"], o["pos"], "; ".join(o["fails"]) or "all limits met"))
    print("NOT JUDGED:", "; ".join("%s (%s)" % x for x in skipped) or "none")
