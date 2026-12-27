"""T-441: where the aircraft comes down when GPS and radio are both lost and the script ends the flight on the spot. A calculation on recorded flights; nothing is flown.  python -B -I where441.py  (7 s)
For every half second of 19 normal lap flights of round FN7 in 2.0 m/s of hand wind (sitl/runs/FN7_*; WAIT=6 as environment variable for a longer hold), from the hand-over to the landing call:
 1. WAIT s more as recorded (1.0 s until each loss is noticed, then the hold N = 2 s: EST).  2. Out of forward flight: 90 m through the air in the direction it flies, scaled with its speed through the air, in 10 s
 (largest of the six still-air flights of T-428 with centred sticks, drift441.py: 83 to 90 m after 10 s), and the wind carries it meanwhile. It ends 3 m higher (same flights: -2 to +5 m).
 3. It sinks level and goes with the wind: wind(z) = hand x ln(z/0.03) / ln(2/0.03) (the profile of a_plant.py), times 1.10 (the larger of the two drift flights, 0.77 and 1.10).
Two columns for the farthest place: it only goes with the wind; or it also keeps the motion through the air that the 12 recorded cruise losses show in seconds 11 to 18 (drift441.own, 2 to 3 m/s; T-442 F17), for the whole descent: straight on, or turning on at the recorded rate or half of it (T-443 S1), or the largest one straight away from home (worst direction). Which is right is open: the recordings end 18 s after the loss.
Not in it: gusts beyond that factor, sinking air, a second fault, ground higher or lower than home."""
import csv, glob, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import drift441 as D
RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "sitl", "runs"); WAIT, STOP, TSTOP, UP, FAC = float(os.environ.get("WAIT", 3.0)), 90.0, 10.0, 3.0, 1.10
def wind(z, hand): return hand * math.log(max(z, 0.06) / 0.03) / math.log(2 / 0.03)
def own(z): return 0.3 if z <= 6 else min(1.2, 0.3 + 0.9 * (z - 6) / 6)      # QLAND by itself: quadplane.cpp landing_descent_rate_ms with Q_WP_SPD_DN 1.2, Q_LAND_FINAL_SPD 0.3, Q_LAND_FINAL_ALT 6
SINK = [("0.5 m/s (QHOVER by itself, no radio)", lambda z: 0.5), ("1.2, last 12 m down to 0.3 (QLAND by itself)", own), ("1.2 to the ground", lambda z: 1.2), ("2.0, last 10 m 1.0", lambda z: 2.0 if z > 10 else 1.0), ("3.0, last 15 m 1.0", lambda z: 3.0 if z > 15 else 1.0)]
def fall(h, sink, hand, dz=0.1):
    t = d = 0; z = h
    while z > 0: dt = dz / sink(z); t += dt; d += wind(z, hand) * dt; z -= dz
    return t, d * FAC
if __name__ == "__main__":
    tags = [f"FN7_{d}_a{a}_s{s}" for d in ("lo", "mid", "hi") for a in (340, 0, 20) for s in (1, 2)] + ["FN7_2laps"]; F = []
    for tag in tags:
        r = [[float(x) for x in l[:7]] + [float(l[33])] for l in list(csv.reader(open(os.path.join(RUNS, tag, "case.fwd.csv"))))[1:]]; cfg = json.load(open(os.path.join(RUNS, tag, "case.plant.json")))["cfg"]
        mk = json.loads([l for l in open(os.path.join(RUNS, tag + ".out"), encoding="utf-8", errors="replace") if l.startswith("{")][-1])["mk"]; F.append((tag, r, cfg, mk))
    HD = open(os.path.join(RUNS, "T428_no_rc_a20", "case.fwd.csv")).readline().strip().split(","); OWN = [D.own(os.path.basename(p)[:-4], HD.index("wind")) for p in sorted(glob.glob(os.path.join(RUNS, "T428b_cr*.out")))]; TURN = [D.turn(os.path.basename(p)[:-4], HD.index("wind")) for p in sorted(glob.glob(os.path.join(RUNS, "T428b_cr*.out")))]; S = {}
    for tag, r, cfg, mk in F:                                             # one line per moment: place after WAIT, height, direction of the wind, air speed vector
        a = math.radians(cfg["wind_from_deg"]); w = (-math.cos(a), -math.sin(a)); t0, t1 = mk["t_fwdone"], mk["t_cruise_end"] + 10; rows = [x for x in r if t0 <= x[0] <= t1 + WAIT + 1]; step = rows[1][0] - rows[0][0]; k = round(WAIT / step)
        for i in range(0, len(rows) - k, max(1, round(0.5 / step))):
            p = rows[i + k]; u = wind(p[3], 2.0); va = (p[4] - u * w[0], p[5] - u * w[1]); S.setdefault(tag, []).append((p, w, va, math.hypot(*va), math.hypot(rows[i][1], rows[i][2])))
    def path(o, t, f):                                                    # displacement along / across the flight path in t seconds of sinking; o = (size, direction at 14.5 s, rate); the sinking starts 13 s after the loss
        v, d, g = o; g *= f; d0 = d + g * (13 - 14.5)
        return (v * t * math.cos(d), v * t * math.sin(d)) if abs(g) < 1e-6 else (v / g * (math.sin(d0 + g * t) - math.sin(d0)), -v / g * (math.cos(d0 + g * t) - math.cos(d0)))
    def far(sink, hand, kind):
        tab = {h: fall(h, sink, hand) for h in range(1, 121)}; best = (0,); n = 0; out = [0] * 12; vm = max(math.hypot(*x) for x in OWN)
        mv = {h: ([(0, 0)] if kind in ("wind", "worst") else [(a * tab[h][0], b * tab[h][0]) for a, b in OWN] if kind == "straight" else [path(o, tab[h][0], kind) for o in TURN]) for h in tab}
        for tag, L in S.items():
            for p, w, va, V, d0 in L:
                h = max(1, min(120, round(p[3] + UP))); t, dr = tab[h]; td = dr + (wind(p[3], hand) * TSTOP * FAC if V > 8 else 0); s = STOP * V / 18.0 / max(V, .1); e = (va[0] / max(V, .1), va[1] / max(V, .1)); n += 1
                x0, y0 = p[1] + va[0] * s + w[0] * td, p[2] + va[1] * s + w[1] * td
                dd = [math.hypot(x0 + a * e[0] - b * e[1], y0 + a * e[1] + b * e[0]) + (vm * t if kind == "worst" else 0) for a, b in mv[h]]
                for q, x in enumerate(dd): out[q] += x > 350
                if max(dd) > best[0]: best = (max(dd), tag, d0)
        return "%.0f m" % best[0], "%.1f %%" % (100 * max(out) / n), best[1], "%.0f m" % best[2]
    print("%d moments in %d flights; wait %.0f s; own motion of %d recorded flights, %.1f to %.1f m/s, turning %.1f to %.1f deg/s" % (sum(map(len, S.values())), len(S), WAIT, len(OWN), min(math.hypot(*x) for x in OWN), max(math.hypot(*x) for x in OWN), min(abs(math.degrees(o[2])) for o in TURN), max(abs(math.degrees(o[2])) for o in TURN)))
    for hand in (2.0, 1.0):
        print("\n%.1f m/s of wind at the hand (laps as recorded at 2.0). Farthest place; in brackets the share of the moments outside 350 m, for the worst of the 12 recorded motions\n| Sink rate | seconds from 53 m | drift with the wind from 53 m | only with the wind | own motion straight on | turning on as recorded | turning on at half the rate | largest one in the worst direction |\n|" % hand + "---|"*8)
        for name, sink in SINK:
            T2, D2 = fall(53, sink, hand); print(f"| {name} | {T2:.0f} | {D2:.0f} m | " + " | ".join("%s (%s)" % far(sink, hand, k)[:2] for k in ("wind", "straight", 1.0, 0.5, "worst")) + " |")
    print("worst place, 2.0 m/s of sink, only with the wind: %s, %s from home when lost" % far(SINK[3][1], 2.0, "wind")[2:])
    vh = math.sqrt(1.981*9.807/4/(2*1.2*math.pi*(0.2286/2)**2)); print("\nAir speed through the propellers in the hover, momentum theory, 1.981 kg: %.1f m/s; 1.2 / 2.0 / 3.0 m/s of sink = %.2f / %.2f / %.2f of it" % (vh, 1.2/vh, 2/vh, 3/vh))
    m = 1.981; print("Energy at the touch, 1.0 m/s down: with 2.0 m/s sideways %.0f J, with 4.5 m/s %.0f J; motors off at 50 m, no air drag: %.0f m/s, %.0f J (upper figure). 11 and 25 foot-pounds = %.0f and %.0f J" % (.5*m*(1.0**2+2.0**2), .5*m*(1.0**2+4.5**2), math.sqrt(2*9.807*50), m*9.807*50, 11*1.3558, 25*1.3558))
    print("Energy from the pack at 315 W: 0.5 m/s %.0f mAh, 2.0 then 1.0 %.0f mAh of the 790 left at the low-battery line (14.8 V)" % (315*106/3600/14.8*1e3, 315*(43/2+10/1.0+10)/3600/14.8*1e3))
