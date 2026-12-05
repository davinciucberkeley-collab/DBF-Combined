"""T-133 review fixes: D-255 roll metrics from a run_fwd C3G case (as docs/audits/2026-11-24-review-D255.md rows 40 / 44):
peak |p| after the gust / doublet start (t_c3g0), and the time for the bank to fall 60 deg from its value at the commanded reversal (t_c3g1).
python -I roll_metric.py <run dir (c3g_leg 2.0) containing case.fwd.csv and case.events.json> ..."""
import sys, os, csv, json, math
for d in sys.argv[1:]:
    ev = json.load(open(os.path.join(d, 'case.events.json')))     # list of [t_cmd, 'gv', t_gust_start]; reversal = gust start + c3g_leg 2.0 s (review-D255 row 40)
    t0 = [e for e in ev if e[1] == 'gv'][0][2]; t1 = t0 + 2.0
    R = list(csv.DictReader(open(os.path.join(d, 'case.fwd.csv'))))
    t = [float(r['t']) for r in R]; p = [float(r['p']) for r in R]
    roll = [float(r['roll']) for r in R]; roll = [x - 180.0 if x > 90 else (x + 180.0 if x < -90 else x) for x in roll]
    pk = max(abs(p[i]) for i in range(len(t)) if t[i] >= t0)
    pk = math.degrees(pk) if pk < 20 else pk
    i1 = next(i for i in range(len(t)) if t[i] >= t1); b1 = roll[i1]
    i2 = next((i for i in range(i1, len(t)) if roll[i] <= b1 - 60.0), None)
    print('%s: t_c3g0 %.3f t_c3g1 %.3f | peak |p| after t_c3g0 %.1f deg/s | bank at reversal %.1f deg | 60 deg change %s s' % (
        os.path.basename(d.rstrip('/\\')), t0, t1, pk, b1, ('%.2f' % (t[i2] - t[i1])) if i2 is not None else 'not reached'))
