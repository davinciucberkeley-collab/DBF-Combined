"""T-444: what the way recorded in the two flights means for a loss at another moment of the lap. A calculation, nothing is flown.  python -B moments444.py  (10 s)
The 1,781 moments of where441.py (19 normal laps of round FN7, 2.0 m/s of hand wind), those in forward flight (over 8 m/s through the air). Each gets the way through the air that one of the two flights made from the LOSS to the touch, turned with its flight path, for as long as its own descent takes; the wind on top by the formula of where441.py, times 1.10 (T-441) or times the ratio measured in the wind flight.
Changed after the review T-445 (F2): the first version took the first 3 s as flown in the laps, which go on turning; in both flights the turn ends 1 to 2 s after the loss, when the autopilot reacts to the lost radio. The two flights were lost in a turn, so the turning moments are listed by themselves; for the others the way is less certain.
Check: the same rule on the moment of the wind flight itself against the flown 346 m; the last column takes that difference off."""
import csv, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..")]; sys.dont_write_bytecode = True
import where441 as W
def trace(tag):
    """way through the air from the loss to the touch, ahead and to the right of the flight path at the loss; air speed then; wind met over wind by the formula; state at the loss; place of the touch; end of the stop"""
    r = json.load(open(os.path.join(W.RUNS, tag, "result.json"))); L = list(csv.reader(open(os.path.join(W.RUNS, tag, "case.fwd.csv")))); h = L[0]; R = [[float(x) for x in l] for l in L[1:]]; iw, it = h.index("wind"), h.index("touch"); g = math.radians(r["cfg"]["wind_from_deg"]); t0 = r["marks"]["t_gps"]
    R = [x for x in R if x[0] >= t0]; e = next(i for i, x in enumerate(R) if x[it] > 0); j = [k for k in range(e - 15, e) if R[k][6] - R[k - 1][6] > 0.08]; R = R[:(j[0] if j else e) + 1]; v = [(x[4] + x[iw] * math.cos(g), x[5] + x[iw] * math.sin(g)) for x in R]; a = math.atan2(v[0][1], v[0][0]); p = [(0.0, 0.0, 0.0)]
    for i in range(1, len(R)): dt = R[i][0] - R[i - 1][0]; x, y = v[i]; p.append((R[i][0] - R[0][0], p[-1][1] + (x * math.cos(a) + y * math.sin(a)) * dt, p[-1][2] + (-x * math.sin(a) + y * math.cos(a)) * dt))
    calc = sum(W.wind(x[3], r["cfg"]["wind"]) for x in R); stop = next(t for t, s in r["events"] if "GPS+RADIO LOST" in s) - t0 + 10.0
    return dict(p=p, V=math.hypot(*v[0]), q=sum(x[iw] for x in R) / calc if calc else None, at=(R[0], (-math.cos(g), -math.sin(g)), v[0]), touch=math.hypot(R[-1][1], R[-1][2]), stop=stop, h=next(x[3] for x in R if x[0] - t0 >= stop) - R[0][3], hand=r["cfg"]["wind"])
def where(p, t):
    if t >= p[-1][0]: b = max(i for i, x in enumerate(p) if x[0] <= p[-1][0] - 10); k = (t - p[-1][0]) / (p[-1][0] - p[b][0]); return p[-1][1] + k * (p[-1][1] - p[b][1]), p[-1][2] + k * (p[-1][2] - p[b][2])
    return next(x for x in p if x[0] >= t)[1:]
def end(T, x, w, va, hand, fac):
    """distance from home of the touch for a loss at the row x"""
    tt, dr = W.fall(max(1, round(x[3] + T["h"])), W.SINK[3][1], hand); d = dr * fac / W.FAC + W.wind(x[3], hand) * T["stop"] * fac; a = math.atan2(va[1], va[0]); s, c = where(T["p"], T["stop"] + tt); s0, c0 = where(T["p"], T["stop"]); f = math.hypot(*va) / T["V"] - 1; s += f * s0; c += f * c0
    return math.hypot(x[1] + s * math.cos(a) - c * math.sin(a) + w[0] * d, x[2] + s * math.sin(a) + c * math.cos(a) + w[1] * d)
if __name__ == "__main__":
    T = {t: trace(t) for t in ("T444_both_a340", "T444_both_calm")}
    for t, o in T.items(): print("%s: way through the air from the loss to the touch, %.1f s: %.0f m ahead, %.0f m to the right; at the end of the stop (%.1f s) %.0f and %.0f; wind met / wind by the formula %s" % (t, o["p"][-1][0], o["p"][-1][1], o["p"][-1][2], o["stop"], where(o["p"], o["stop"])[0], where(o["p"], o["stop"])[1], "%.2f" % o["q"] if o["q"] else "-"))
    A = T["T444_both_a340"]; ratio = A["q"]; tags = [f"FN7_{d}_a{a}_s{s}" for d in ("lo", "mid", "hi") for a in (340, 0, 20) for s in (1, 2)] + ["FN7_2laps"]; M = []; n = 0
    for tag in tags:
        r = [[float(x) for x in l[:7]] for l in list(csv.reader(open(os.path.join(W.RUNS, tag, "case.fwd.csv"))))[1:]]; g = math.radians(json.load(open(os.path.join(W.RUNS, tag, "case.plant.json")))["cfg"]["wind_from_deg"]); mk = json.loads([l for l in open(os.path.join(W.RUNS, tag + ".out"), encoding="utf-8", errors="replace") if l.startswith("{")][-1])["mk"]
        w = (-math.cos(g), -math.sin(g)); rows = [x for x in r if mk["t_fwdone"] <= x[0] <= mk["t_cruise_end"] + 14]; step = rows[1][0] - rows[0][0]; k = round(3 / step); crs = lambda x: math.atan2(x[5], x[4])
        for i in range(0, len(rows) - k, max(1, round(0.5 / step))):
            x = rows[i]; u = W.wind(x[3], 2.0); va = (x[4] - u * w[0], x[5] - u * w[1]); n += 1; b = rows[max(0, i - round(1 / step))]; rate = abs(math.degrees((crs(x) - crs(b) + math.pi) % (2 * math.pi) - math.pi)) / max(x[0] - b[0], step)
            if math.hypot(*va) > 8: M.append((x, w, va, rate > 5, tag))
    print("%d moments, %d of them in forward flight, %d of these in a turn (over 5 deg/s)" % (n, len(M), sum(m[3] for m in M)))
    print("\n| hand wind | wind x | way of | the same rule at the wind flight's own moment (flown 346) | farthest, in a turn | farthest, all | outside 350 m, share of all %d | farthest, less the difference at the flown moment | outside 350 m then |\n|" % n + "---|" * 9)
    for hand in (2.0, 1.0):
        for fac in (W.FAC, ratio):
            for t, o in T.items():
                res = [(end(o, x, w, va, hand, fac), turn) for x, w, va, turn, tag in M]; own = end(o, *A["at"], 2.0, fac); d = own - A["touch"]
                print("| %.1f | %.2f | %s | %.0f | %.0f | %.0f | %.1f %% | %.0f | %.1f %% |" % (hand, fac, t[10:], own, max(y for y, q in res if q), max(y for y, q in res), 100 * sum(y > 350 for y, q in res) / n, max(y for y, q in res) - d, 100 * sum(y - d > 350 for y, q in res) / n))
