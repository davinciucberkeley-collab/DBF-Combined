"""T-450: up to which wind at the hand does the worst moment of a lap end inside 350 m? The rule of moments444.py (a calculation, EST) for 1.0 to 2.0 m/s, with the way through the air of each of the four flights.  python -B windlimit450.py  (30 s)"""
import csv, json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "T444_flights"), os.path.join(H, "..")]; sys.dont_write_bytecode = True
import moments444 as M, where441 as W
FLIGHTS = ("T444_both_a340", "T444_both_calm", "T450_both_w2", "T450_both_w1"); HANDS = (1.0, 1.2, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0)
def moments():
    G = []
    for tag in [f"FN7_{d}_a{a}_s{s}" for d in ("lo", "mid", "hi") for a in (340, 0, 20) for s in (1, 2)] + ["FN7_2laps"]:
        r = [[float(x) for x in l[:7]] for l in list(csv.reader(open(os.path.join(W.RUNS, tag, "case.fwd.csv"))))[1:]]; g = math.radians(json.load(open(os.path.join(W.RUNS, tag, "case.plant.json")))["cfg"]["wind_from_deg"]); mk = json.loads([l for l in open(os.path.join(W.RUNS, tag + ".out"), encoding="utf-8", errors="replace") if l.startswith("{")][-1])["mk"]
        w = (-math.cos(g), -math.sin(g)); rows = [x for x in r if mk["t_fwdone"] <= x[0] <= mk["t_cruise_end"] + 14]; step = rows[1][0] - rows[0][0]; k = round(3 / step)
        for i in range(0, len(rows) - k, max(1, round(0.5 / step))):
            x = rows[i]; u = W.wind(x[3], 2.0); va = (x[4] - u * w[0], x[5] - u * w[1])
            if math.hypot(*va) > 8: G.append((x, w, va))
    return G
def one(t):
    o = M.trace(t); G = moments(); return t, [[max(M.end(o, x, w, va, h, f) for x, w, va in G) for f in (1.0, W.FAC)] for h in HANDS]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, FLIGHTS))
    print("farthest place of the touch over all moments of a lap, m, wind as by the formula / 10 % stronger\n\n| way of | " + " | ".join("%.1f m/s" % h for h in HANDS) + " |\n|" + "---|" * (len(HANDS) + 1))
    for t, v in R: print("| %s | " % t + " | ".join("%.0f / %.0f" % tuple(x) for x in v) + " |")
    print("| **largest** | " + " | ".join("%.0f / %.0f" % (max(v[i][0] for t, v in R), max(v[i][1] for t, v in R)) for i in range(len(HANDS))) + " |")
