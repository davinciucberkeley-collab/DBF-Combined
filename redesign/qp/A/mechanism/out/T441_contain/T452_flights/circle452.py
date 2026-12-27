"""T-452: how large the clear circle has to be when the radio goes first and the GPS g seconds later. A calculation on recorded flights (EST), nothing is flown.  python -B circle452.py  (30 s)
Moments: the lap moments in forward flight of ../T444_flights/moments444.py (19 laps of round FN7, 2.0 m/s of hand wind). From the loss of the radio to the loss of the GPS the aircraft flies on as the autopilot does it with a good GPS: 1.2 s as before (course rate of the moment), CIRCLE to 5.3 s, then RTL, a turn to home and straight on.
Turn rates and heights measured in the recordings below. Changed after the review T-454 (Q4 to Q6): the height is no longer held at that of the loss, the 1.0 m/s column flies on in 1.0 m/s too, and the place is checked on the four flights that lost only the radio. From the loss of the GPS on: the way through the air that T452_rc1_s1 / _s2 made from there to the touch, turned with the flight path, with the wind of the moment's height on top (rules of moments444.end). Check: the same rule on moments that were flown."""
import csv, glob, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "T444_flights"), os.path.join(H, "..")]; sys.dont_write_bytecode = True
import moments444 as M, where441 as W
D = math.degrees; wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
def load(tag):
    r = json.load(open(os.path.join(W.RUNS, tag, "result.json"))); L = list(csv.reader(open(os.path.join(W.RUNS, tag, "case.fwd.csv")))); return r, L[0], [[float(x) for x in l] for l in L[1:]]
def way(tag):
    """as moments444.trace, but the stop ends 7 s after the forward flight (STOP_MS of landing_t452.lua), not 10"""
    o = M.trace(tag); r, h, R = load(tag); t0 = r["marks"]["t_gps"]; act = next(t for t, s in r["events"] if "GPS+RADIO LOST" in s) - t0; o["stop"] = act + 7.0; R = [x for x in R if x[0] >= t0]; o["h"] = next(x[3] for x in R if x[0] - t0 >= o["stop"]) - R[0][3]; return o
def rates():
    """course rate in CIRCLE (2.0 to 5.0 s after the radio loss) and in the first turn of the RTL (6.5 to 9.5 s), through the air, deg/s"""
    c, t = [], []
    for tag in ("T452_rc1_s1", "T452_rc1_s2", "T452_orc_a20", "T452_orc_a350", "T430h_rcc_a20_s3", "T430h_rcc_a350_s2"):
        r, h, R = load(tag); iw = h.index("wind"); g = math.radians(r["cfg"]["wind_from_deg"]); t0 = r["marks"].get("t_rcloss", r["marks"].get("t_fail")); crs = lambda s: (lambda x: math.atan2(x[5] + x[iw] * math.sin(g), x[4] + x[iw] * math.cos(g)))(next(x for x in R if x[0] >= t0 + s))
        c.append(D(wrap(crs(5.0) - crs(2.0))) / 3)
        if "rcc" in tag or "orc" in tag: t.append(abs(D(wrap(crs(9.5) - crs(6.5))) / 3))
    return c, t
def height(h0, s, dip):
    """height s seconds after the loss of the radio: down by the measured dip in 3 s, then to RTL_ALTITUDE (50 m) at 15 s"""
    return h0 - dip * s / 3 if s <= 3 else h0 - dip + (50.0 - h0 + dip) * min(1.0, (s - 3) / 12)
def fly_on(x, w, va, rate0, g, wc, wr, dip, hand=2.0, dt=0.05):
    """place, height and air velocity g s after the loss of the radio"""
    V = math.hypot(*va); a = math.atan2(va[1], va[0]); n, e = x[1], x[2]; s = 0.0
    while s < g - 1e-9:
        if s < 1.2: k = rate0
        elif s < 5.3: k = wc
        else: b = wrap(math.atan2(-e, -n) - a); k = max(-wr, min(wr, b / dt))
        u = W.wind(height(x[3], s, dip), hand); a += k * dt; n += (V * math.cos(a) + u * w[0]) * dt; e += (V * math.sin(a) + u * w[1]) * dt; s += dt
    y = list(x); y[1], y[2], y[3] = n, e, height(x[3], g, dip); return y, (V * math.cos(a), V * math.sin(a))
if __name__ == "__main__":
    c, t = rates(); wc, wr = math.radians(sum(c) / len(c)), math.radians(sum(t) / len(t)); print("course rate in CIRCLE %s, mean %.1f deg/s; in the RTL turn %s, mean %.1f deg/s" % (" ".join("%.1f" % x for x in c), D(wc), " ".join("%.1f" % x for x in t), D(wr)))
    six = ("T452_rc1_s1", "T452_rc1_s2", "T452_orc_a20", "T452_orc_a350", "T430h_rcc_a20_s3", "T430h_rcc_a350_s2"); hs = {}
    for tag in six:
        r, h, R = load(tag); t0 = r["marks"].get("t_rcloss") if "rc1" not in tag else r["marks"]["t_loss1"]; t0 = t0 or r["marks"]["t_fail"]; hs[tag] = [next(x[3] for x in R if x[0] >= t0 + s) for s in (0, 3, 6, 10, 15)]
    dip = sum(v[0] - v[1] for v in hs.values()) / 6; print("height 0 / 3 / 6 / 10 / 15 s after the loss of the radio: " + "; ".join("%s %s" % (k, " ".join("%.0f" % x for x in (v if "rc1" not in k else v[:3]))) for k, v in hs.items()) + "; lower by %.1f m after 3 s, mean" % dip)
    O = {k: way(k) for k in ("T452_rc1_s1", "T452_rc1_s2")}
    for k, o in O.items(): print("way of %s from the loss of the GPS: %.0f m ahead, %.0f m to the right through the air in %.1f s; wind met / wind by the formula %.2f" % (k, o["p"][-1][1], o["p"][-1][2], o["p"][-1][0], o["q"]))
    print("\nCheck on flown moments (radio lost -> GPS lost by the recording, then the way of the OTHER flight):")
    chk = []
    for tag, flown in (("T452_rc1_s1", 377.2), ("T452_rc1_s2", 373.1), ("T444_both_a340", None), ("T450_both_w2", 346.4)):
        r, h, R = load(tag); iw = h.index("wind"); g = math.radians(r["cfg"]["wind_from_deg"]); w = (-math.cos(g), -math.sin(g)); mk = r["marks"]; t0 = mk.get("t_loss1", mk["t_gps"]); gap = mk["t_gps"] - t0; x = next(y for y in R if y[0] >= t0); b = next(y for y in R if y[0] >= t0 - 1.0); u = W.wind(x[3], 2.0); va = (x[4] - u * w[0], x[5] - u * w[1]); rate = wrap(math.atan2(x[5], x[4]) - math.atan2(b[5], b[4])) / (x[0] - b[0])
        flown = flown or M.trace(tag)["touch"]; y, vb = fly_on(x, w, va, rate, gap, wc, wr, dip); o = O["T452_rc1_s1" if tag != "T452_rc1_s1" else "T452_rc1_s2"]; e = M.end(o, y, w, vb, 2.0, o["q"]); chk.append(e - flown); real = next(z for z in R if z[0] >= mk["t_gps"]); print("  %-15s gap %.1f s: place when the GPS goes off by %.0f m; touch %.0f m, flown %.0f (%+.0f)" % (tag, gap, math.hypot(y[1] - real[1], y[2] - real[2]), e, flown, e - flown))
    print("Check on the four flights that lost only the radio (calculated against recorded, GPS good all the time):")
    for tag in six[2:]:
        r, h, R = load(tag); iw = h.index("wind"); g = math.radians(r["cfg"]["wind_from_deg"]); w = (-math.cos(g), -math.sin(g)); t0 = r["marks"].get("t_rcloss") or r["marks"]["t_fail"]; x = next(y for y in R if y[0] >= t0); b = next(y for y in R if y[0] >= t0 - 1.0); u = x[iw]; va = (x[4] - u * w[0], x[5] - u * w[1]); rate = wrap(math.atan2(x[5], x[4]) - math.atan2(b[5], b[4])) / (x[0] - b[0]); L = []
        for s in (5, 10, 15): y, vb = fly_on(x, w, va, rate, s, wc, wr, dip); z = next(q for q in R if q[0] >= t0 + s); L.append("%d s: place off by %.0f m, distance from home %+.0f m" % (s, math.hypot(y[1] - z[1], y[2] - z[2]), math.hypot(y[1], y[2]) - math.hypot(z[1], z[2])))
        print("  %-18s %s" % (tag, "; ".join(L)))
    tags = [f"FN7_{d}_a{a}_s{s}" for d in ("lo", "mid", "hi") for a in (340, 0, 20) for s in (1, 2)] + ["FN7_2laps"]; P = []; n = 0
    for tag in tags:
        r = [[float(x) for x in l[:7]] for l in list(csv.reader(open(os.path.join(W.RUNS, tag, "case.fwd.csv"))))[1:]]; g = math.radians(json.load(open(os.path.join(W.RUNS, tag, "case.plant.json")))["cfg"]["wind_from_deg"]); mk = json.loads([l for l in open(os.path.join(W.RUNS, tag + ".out"), encoding="utf-8", errors="replace") if l.startswith("{")][-1])["mk"]
        w = (-math.cos(g), -math.sin(g)); rows = [x for x in r if mk["t_fwdone"] <= x[0] <= mk["t_cruise_end"] + 14]; step = rows[1][0] - rows[0][0]
        for i in range(0, len(rows) - round(3 / step), max(1, round(0.5 / step))):
            x = rows[i]; u = W.wind(x[3], 2.0); va = (x[4] - u * w[0], x[5] - u * w[1]); b = rows[max(0, i - round(1 / step))]; n += 1
            if math.hypot(*va) > 8: P.append((x, w, va, wrap(math.atan2(x[5], x[4]) - math.atan2(b[5], b[4])) / max(x[0] - b[0], step), tag))
    print("\n%d lap moments in forward flight. Farthest touch and share outside, the larger of the two ways; laps as recorded in 2.0 m/s, everything after the loss of the radio in the wind named\n\n| GPS lost after the radio by | farthest, 2.0 m/s | outside 350 m | outside 380 m | outside 400 m | farthest, 1.0 m/s | outside 350 m | outside 380 m |\n|" % len(P) + "---|" * 8)
    best = (0,)
    for g in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15):
        row = []
        for hand in (2.0, 1.0):
            res = []
            for x, w, va, rate, tag in P: y, vb = fly_on(x, w, va, rate, g, wc, wr, dip, hand); res.append(max(M.end(o, y, w, vb, hand, o["q"]) for o in O.values())); best = max(best, (res[-1], g, tag, math.hypot(x[1], x[2]))) if hand == 2.0 else best
            row.append(res)
        s = lambda R, l: 100 * sum(v > l for v in R) / len(R); print("| %d s | **%.0f m** | %.1f %% | %.1f %% | %.1f %% | %.0f m | %.1f %% | %.1f %% |" % (g, max(row[0]), s(row[0], 350), s(row[0], 380), s(row[0], 400), max(row[1]), s(row[1], 350), s(row[1], 380)))
    print("\nworst: %.0f m, GPS %d s after the radio, %s, %.0f m from home when the radio went" % best)
