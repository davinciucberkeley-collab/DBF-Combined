"""T-444 (AM-468): the two flights in which GPS and radio are lost together. Reads the simulator's true record (case.fwd.csv, 20 Hz), not the autopilot's guess.  python -B judge444.py  (from any folder, 2 s; needs numpy)
Written before the flights. Touch, sink, side speed, output of 0.85 and "at full" (cap of the spin script less 0.005) as in ../../T353_table/results_t353.py.
Own motion = speed over the ground less the wind at the aircraft (record: strength; direction as set). "Lasted" = mean of the last 10 s before the touch 2.0 m/s or more; "gone" = under 1.0; between = partly."""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "..", "T353_table"), os.path.join(H, "..")]
import numpy as np, results_t353 as X, where441 as W, drift441 as D
def flight(tag):
    d = os.path.join(X.RUNS, tag); r = X.load(d); rows = X.read(d); c = {k: np.array([float(x[k]) for x in rows]) for k in rows[0]}; mk = r["marks"]; T = c["t"]; N = len(T); at = lambda t: int(min(np.searchsorted(T, t), N - 1)); t0 = mk["t_gps"]; i0 = at(t0)
    U = np.vstack([c["u%d" % k] for k in (1, 2, 3, 4)]); ev = r["events"]; caps = [(e[0], float(e[1].split(" cap ")[1].split()[0])) for e in ev if "spin_cap V" in e[1] and " cap " in e[1]]; cap = np.full(N, caps[0][1] if caps else 0.94)
    for t, x in caps: cap[at(t):] = x
    g = np.where((c["touch"] > 0) & (c["alt"] < 2) & (np.arange(N) > i0))[0]; e = int(g[0]) if len(g) else None
    if e: j = [k for k in range(max(1, e - 15), e) if c["vu"][k] - c["vu"][k - 1] > 0.08]; e = j[0] if j else e
    a = math.radians(r["cfg"]["wind_from_deg"]); w = (-math.cos(a), -math.sin(a)); ax, ay = c["vn"] - c["wind"] * w[0], c["ve"] - c["wind"] * w[1]; home = np.hypot(c["pn"], c["pe"]); lean = 90 - c["pitch"]
    print("\n## %s\n\nwind at the hand %.1f m/s from %.0f deg; %.4f kg; script %s" % (tag, r["cfg"]["wind"], r["cfg"]["wind_from_deg"], r["mass"], [x for x in r["args"] if "landlua" in x]))
    print("lost at %.1f s: %.0f m from home (%.1f north, %.1f east), %.1f m high, ground speed %.1f m/s, course %.0f deg; turn reached %s" % (t0, home[i0], c["pn"][i0], c["pe"][i0], c["alt"][i0], math.hypot(c["vn"][i0], c["ve"][i0]), math.degrees(math.atan2(c["ve"][i0], c["vn"][i0])) % 360, r.get("turned")))
    print("modes after the loss, s:", ", ".join("%+.1f %s" % (t - t0, m) for t, m in r["modes"] if t >= t0 - 0.5)); print("messages after the loss, s:"); [print("  %+7.1f  %s" % (t - t0, s)) for t, s in ev if t >= t0 - 0.2]
    tq = next((t for t, s in ev if "GPS+RADIO LOST" in s), None)
    print("\n| s after the loss | home, m | height, m | climb, m/s | ground speed, m/s | wind there, m/s | own motion, m/s | its direction, deg | lean, deg | highest motor output |\n|" + "---|" * 10)
    for s in list(range(0, 400, 2)):
        k = at(t0 + s)
        if t0 + s > T[-1] or (e and k > e + 200): break
        print("| %d | %.0f | %.1f | %+.1f | %.1f | %.1f | %.1f | %.0f | %.0f | %.2f |" % (s, home[k], c["alt"][k], c["vu"][k], math.hypot(c["vn"][k], c["ve"][k]), c["wind"][k], math.hypot(ax[k], ay[k]), math.degrees(math.atan2(ay[k], ax[k])) % 360, lean[k], U[:, k].max()))
    run = lambda i, j: (max(X.longest(U[m][i:j] >= 0.85) for m in range(4)), max(X.longest(U[m][i:j] >= cap[i:j] - 0.005) for m in range(4)), U[:, i:j].max())
    if tq is not None and e:
        s0 = at(tq + 10.0); L = max(at(T[e] - 10.0), i0); dt = T[e] - T[s0]; own = lambda i, j: (ax[i:j].mean(), ay[i:j].mean(), np.hypot(ax[i:j], ay[i:j]).mean())
        o, l = own(s0, e), own(L, e); last = math.hypot(*l[:2])
        print("\nstop: script acts %.1f s after the loss; 10 s later %.0f m from home, %.1f m high, moving %.1f m/s through the air; largest climb over the height at the loss %+.1f m, lowest sink rate %.1f m/s" % (tq - t0, home[s0], c["alt"][s0], math.hypot(ax[s0], ay[s0]), c["alt"][i0:s0].max() - c["alt"][i0], c["vu"][i0:s0].min()))
        print("sinking: %.1f s, %.0f m over the ground, of it %.0f m by its own motion and %.0f m by the wind; own motion %.1f m/s as a straight line, %.1f m/s along its path; last 10 s %.1f m/s -> %s" % (dt, math.hypot(c["pn"][e] - c["pn"][s0], c["pe"][e] - c["pe"][s0]), math.hypot(*o[:2]) * dt, c["wind"][s0:e].mean() * dt, math.hypot(*o[:2]), o[2], last, "LASTED" if last >= 2 else "gone" if last < 1 else "partly"))
        f = [np.diff(c["alt"][s0:e])[k:k + 20].sum() / -1.0 for k in range(0, e - s0 - 20)]; print("sink rate over 1 s while sinking: %.1f to %.1f m/s; largest lean %.0f deg" % (min(f), max(f), lean[s0:e].max()))
    if e:
        far = home[i0:].max(); print("\nTOUCH %.1f s after the loss: **%.0f m from home** (%.1f north, %.1f east), line 350; sink %.2f m/s, line 1.2; side speed %.2f m/s; lean %.0f deg; farthest after the loss %.0f m, at the end of the record %.0f m" % (T[e] - t0, home[e], c["pn"][e], c["pe"][e], -c["vu"][e - 1], math.hypot(c["vn"][e - 1], c["ve"][e - 1]), lean[e - 1], far, home[-1]))
        off = [k for k in range(e, N) if U[:, k:].max() <= 0.02]; early = any(U[:, k].max() <= 0.02 for k in range(i0, e))
        print("motors after the touch: %s; stopped in the air: %s; highest output %.2f, over 0.85 for %.2f s, at full %.2f s" % ("off %.2f s after it" % (T[off[0]] - T[e]) if off else "STILL RUNNING %.0f s after it, at the end of the record" % (T[-1] - T[e]), "YES" if early else "no", *[run(e, N)[k] for k in (2, 0, 1)])); print("after the touch: largest lean %.0f deg, at the end %.0f deg (over 45 = fell over), highest point %.1f m" % (lean[e:].max(), lean[-1], c["alt"][e:].max()))
    else: print("\nNO TOUCH in the record, end %.0f s after the loss: %.0f m from home, %.1f m high" % (T[-1] - t0, home[-1], c["alt"][-1]))
    z = run(i0, e or N); print("motors from the loss to the touch: highest output %.2f, over 0.85 for %.2f s (line 0.5 in normal flights), at full %.2f s, line 0" % (z[2], z[0], z[1]))
    # the calculation of where441.py for this very moment (nothing fitted): place 3 s after the loss, 90 m stop, 2.0 then 1.0 m/s
    k = at(t0 + 3.0); hand = r["cfg"]["wind"]; u = W.wind(c["alt"][k], hand); va = (c["vn"][k] - u * w[0], c["ve"][k] - u * w[1]); V = math.hypot(*va); tt, dr = W.fall(round(c["alt"][k] + W.UP), W.SINK[3][1], hand); td = dr + W.wind(c["alt"][k], hand) * W.TSTOP * W.FAC; s = W.STOP / 18.0
    x0, y0 = c["pn"][k] + va[0] * s + w[0] * td, c["pe"][k] + va[1] * s + w[1] * td; tags = sorted(os.path.basename(p)[:-4] for p in W.glob.glob(os.path.join(X.RUNS, "T428b_cr*.out"))); OWN = [D.own(t, list(rows[0]).index("wind")) for t in tags]; TURN = [D.turn(t, list(rows[0]).index("wind")) for t in tags]; ee = (va[0] / V, va[1] / V)
    pt = lambda p: math.hypot(x0 + p[0] * ee[0] - p[1] * ee[1], y0 + p[0] * ee[1] + p[1] * ee[0])
    def path(o, f): v, d_, q = o; q *= f; b = d_ - 1.5 * q; return (v / q * (math.sin(b + q * tt) - math.sin(b)), -v / q * (math.cos(b + q * tt) - math.cos(b)))
    print("calculated by the rule of where441.py, unchanged, for this very moment: only with the wind %.0f m; own motion straight on %.0f to %.0f; turning on as recorded %.0f to %.0f; half as fast %.0f to %.0f; largest one straight away from home %.0f" % (math.hypot(x0, y0), *[f(q) for q in ([pt((a_ * tt, b_ * tt)) for a_, b_ in OWN],) for f in (min, max)], *[f(q) for q in ([pt(path(o_, 1.0)) for o_ in TURN], [pt(path(o_, 0.5)) for o_ in TURN]) for f in (min, max)], math.hypot(x0, y0) + max(math.hypot(*o_) for o_ in OWN) * tt))
if __name__ == "__main__":
    for t in sys.argv[1:] or ("T444_both_a340", "T444_both_calm"): flight(t)
