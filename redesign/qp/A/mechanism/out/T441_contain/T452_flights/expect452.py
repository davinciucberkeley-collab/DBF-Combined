"""T-452: where the 14 flights with a double loss should come down (EST), worked out before the flights. Lap flights: the way through the air of T450_both_w2 (../T444_flights/moments444.py), put on the recorded lap flights with the same arguments and gust pattern (FN7_hi_a340_s1, _s2) at the course of the loss. Hover flights: straight drift with the wind of where441.py for 3.4 s + the way down, own motion 0 to 2.5 m/s away from home on top.  python -B expect452.py"""
import csv, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "T444_flights"), os.path.join(H, "..")]; sys.dont_write_bytecode = True
import moments444 as M, where441 as W
o = M.trace("T450_both_w2"); u53 = W.wind(53, 2.0) * o["q"]
R = [[float(x) for x in l[:4]] for l in list(csv.reader(open(os.path.join(W.RUNS, "T450_both_w2", "case.fwd.csv"))))[1:]]; R = [(x[0] - o["at"][0][0], math.hypot(x[1], x[2])) for x in R if x[0] >= o["at"][0][0]]; far = lambda t: next(d for s, d in R if s >= t)
EARLY = 3.0 * (far(24.5) - far(14.5)) / 10; print("the new script goes down 3 s earlier (7 s after the forward flight, not 10): %.0f m less, by the speed away from home in the first 10 s of the way down of T450_both_w2; taken off below" % EARLY)
def lap(seed, later=0.0):
    t = "FN7_hi_a340_s%d" % seed; r = [[float(x) for x in l[:7]] for l in list(csv.reader(open(os.path.join(W.RUNS, t, "case.fwd.csv"))))[1:]]; g = math.radians(340); w = (-math.cos(g), -math.sin(g)); mk = json.load(open(os.path.join(W.RUNS, t, "result.json")))["marks"]
    i = next(k for k, x in enumerate(r) if x[0] > mk["t_cruise_mode"] and x[1] > 20 and 126 <= math.degrees(math.atan2(x[5], x[4])) % 360 <= 186); x = next(y for y in r if y[0] >= r[i][0] + later); u = W.wind(x[3], 2.0)
    return math.hypot(x[1], x[2]), x[3], M.end(o, x, w, (x[4] - u * w[0], x[5] - u * w[1]), 2.0, o["q"]) - EARLY
for s in (1, 2):
    d, h, e = lap(s); print("gust pattern %d: loss %.0f m from home, %.0f m high; together %.0f m (T-450, pattern 1: 346.4)" % (s, d, h, e)); print("   contact of 1.5 s, 0.4 to 1.5 s lost: %.0f to %.0f m" % (e + 0.4 * (u53 + 2.4), e + 1.5 * (u53 + 2.4)))
    print("   GPS first: goes down 2 s earlier after the first loss (8 s and not 10): %.0f m, +-10 for the sticks" % (e - 2 * (u53 + 2.4))); d, h, e = lap(s, 3.0); print("   radio first: as a loss 3 s later on the lap, %.0f m from home: %.0f m" % (d, e))
for name, d0, h in (("hover at 45 m", 2, 45), ("way home as a hover, 170 to 200 m out, 20 to 45 m high", 170, 20), ("", 200, 45)):
    t, dr = W.fall(h, W.SINK[3][1], 2.0); dr = dr * o["q"] / W.FAC + 3.4 * W.wind(h, 2.0) * o["q"]; t += 3.4; print("%s: %.0f s from the loss, %.0f m with the wind, %.0f to %.0f m from home" % (name or "   far end", t, dr, d0 + dr, d0 + dr + 2.5 * t))
