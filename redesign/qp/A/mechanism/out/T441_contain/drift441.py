"""T-441: what the recorded flights of T-428 say about an aircraft that nobody steers. Reads old recordings only, flies nothing.  python -B -I drift441.py  (from any folder; needs ../../../sitl/runs/T428*)
cr / lb: GPS lost in forward flight, script to QHOVER, sticks centred for 15 to 18 s.  no_ho: hover, sticks centred, 60 s.  no_rc: radio lost, GPS lost 5 s later (present script).
Columns: distance from home when the GPS goes; ground speed then; distance moved in a straight line after 3, 6, 10, 15 s; ground speed 15 s after; height change after 15 s; wind at the aircraft 15 s after."""
import csv, glob, json, math, os
RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "sitl", "runs")
def load(tag):
    r = [[float(x) for x in l] for l in list(csv.reader(open(os.path.join(RUNS, tag, "case.fwd.csv"))))[1:]]
    line = [l for l in open(os.path.join(RUNS, tag + ".out"), encoding="utf-8", errors="replace") if l.startswith("{")][-1]
    cfg = json.load(open(os.path.join(RUNS, tag, "case.plant.json")))["cfg"]
    return r, json.loads(line)["mk"], json.loads(line)["modes"], cfg
def at(r, t): return min(r, key=lambda x: abs(x[0] - t))
def own(tag, W, a=11.0, b=18.0):
    """motion through the air by itself (ground speed less wind), mean of seconds a to b after the loss, along and across (right is positive) the flight path at the loss, m/s; T-442 F17"""
    r, mk, modes, cfg = load(tag); t0 = mk["t_gps"]; z = at(r, t0); g = math.radians(cfg["wind_from_deg"]); q = [x for x in r if t0 + a <= x[0] <= t0 + b]
    vx = sum(x[4] + x[W] * math.cos(g) for x in q) / len(q); vy = sum(x[5] + x[W] * math.sin(g) for x in q) / len(q)
    h = math.atan2(z[5] + z[W] * math.sin(g), z[4] + z[W] * math.cos(g)); return vx * math.cos(h) + vy * math.sin(h), -vx * math.sin(h) + vy * math.cos(h)
def turn(tag, W):
    """size (m/s), direction 14.5 s after the loss against the flight path (rad) and turning rate (rad/s) of that motion, from the means of seconds 11 to 14.5 and 14.5 to 18; T-443 S1"""
    a, b = own(tag, W, 11, 14.5), own(tag, W, 14.5, 18); d = lambda v: math.atan2(v[1], v[0]); g = (d(b) - d(a) + math.pi) % (2 * math.pi) - math.pi
    return (math.hypot(*a) + math.hypot(*b)) / 2, d(a) + g / 2, g / 3.5
if __name__ == "__main__":
    H = open(os.path.join(RUNS, "T428_no_rc_a20", "case.fwd.csv")).readline().strip().split(","); W = H.index("wind")
    tags = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(RUNS, "T428b_cr*.out")) + glob.glob(os.path.join(RUNS, "T428c_lb*.out")) + glob.glob(os.path.join(RUNS, "T428_no_ho*.out")))
    print("| flight | wind 2 m | home, m | speed then | moved 3 s | 6 s | 10 s | 15 s | speed at 15 s | height change | wind there | home at 15 s |\n|" + "---|" * 12)
    for tag in tags:
        r, mk, modes, cfg = load(tag); t0 = mk["t_gps"]; a = at(r, t0)
        d = [math.hypot(at(r, t0 + s)[1] - a[1], at(r, t0 + s)[2] - a[2]) for s in (3, 6, 10, 15)]; e = at(r, t0 + 15)
        print(f"| {tag} | {cfg['wind']:.1f} | {math.hypot(a[1], a[2]):.0f} | {math.hypot(a[4], a[5]):.1f} | " + " | ".join(f"{x:.0f}" for x in d) + f" | {math.hypot(e[4], e[5]):.1f} | {e[3]-a[3]:+.1f} | {e[W]:.1f} | {math.hypot(e[1], e[2]):.0f} |")
    print("\nMoves through the air by itself in seconds 11 to 18 after the loss (cruise flights) and in blocks of 10 s (hover flights), m/s")
    for tag in tags:
        if "_cr" in tag: x = own(tag, W); q = turn(tag, W); print("  %s: along %+.1f, across %+.1f, together %.1f; direction turns %+.1f deg/s" % (tag, *x, math.hypot(*x), math.degrees(q[2])))
        if "_no_ho" in tag: print("  %s: " % tag + ", ".join("%.1f" % math.hypot(*own(tag, W, k, k + 10)) for k in range(0, 60, 10)))
    for tag in ("T428_no_ho_a0", "T428_no_ho_a180"):
        r, mk, modes, cfg = load(tag); t0 = mk["t_gps"]; a = at(r, t0); z = at(r, min(t0 + 60, r[-1][0])); w = [x[W] for x in r if t0 <= x[0] <= z[0]]
        print(f"\n{tag}: moved {math.hypot(z[1]-a[1], z[2]-a[2]):.0f} m in {z[0]-t0:.0f} s at {a[3]:.0f} to {z[3]:.0f} m; mean wind there {sum(w)/len(w):.2f} m/s; ratio {math.hypot(z[1]-a[1], z[2]-a[2])/(z[0]-t0)/(sum(w)/len(w)):.2f}")
    for tag in ("T428_no_rc_a20", "T428_no_rc_a340"):
        r, mk, modes, cfg = load(tag); t0 = mk["t_gps"]; print("\n" + tag, "modes", modes[-3:]); 
        for s in (-5, 0, 5, 10, 20, 26, 30, 40, 58, 80, 120, 180):
            if t0 + s <= r[-1][0]: x = at(r, t0 + s); print(f"  {s:+4d} s: {math.hypot(x[1], x[2]):6.0f} m from home, height {x[3]:5.1f}, ground speed {math.hypot(x[4], x[5]):5.1f}, climb {x[6]:+5.1f}, wind {x[W]:.1f}")
        x = r[-1]; print(f"  end  {x[0]-t0:+.0f} s: {math.hypot(x[1], x[2]):.0f} m, height {x[3]:.1f}, climb {x[6]:.1f}")
