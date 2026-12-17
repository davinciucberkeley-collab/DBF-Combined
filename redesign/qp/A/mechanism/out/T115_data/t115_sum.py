"""python -I t115_sum.py <res.json> [out.txt] : per candidate, worst over the cases in the file (kd / nom / hi x groups)."""
import sys, json, collections
res = json.load(open(sys.argv[1])); by = collections.OrderedDict()
for r in res: by.setdefault(r['name'], []).append(r)
lines = []
P = lines.append
P('| Candidate | n | dm g | mass kg | T/W | rpm lo | band lo Hz | D-185 FAIL (cases) | gov. mode Hz | pit x1/.8/1.2 | rll min | yaw min | FC window 1 / 0.5 % | FC sweep 1 / 0.5 % | sweep from new hover rpm 0.5 % (info) | all 4 pass |')
P('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for n, rs in by.items():
    for lab in rs[0]['cfg']:
        gm = lambda ax, sc: min(r['cfg'][lab]['gm'][ax][sc] for r in rs)
        fz = lambda z, k: max(r['cfg'][lab]['forced'][z][k] for r in rs)
        nf = sum(r['d185_fail'] for r in rs); nfo = sum(r['d185_fail_old_band'] for r in rs)
        gov = sorted({round(f) for r in rs for f, cx, cy in r['strong'] if r['band_lo'] <= f <= r['band_hi']})
        gmin = min(gm(ax, sc) for ax in ('pit', 'rll', 'yaw') for sc in ('1.0', '0.8', '1.2'))
        ok = (nf == 0 and gmin >= 2.0 and fz('0.01', 'sweep') <= 30 and fz('0.005', 'sweep') <= 30 and fz('0.01', 'window') <= 30 and fz('0.005', 'window') <= 30)
        P('| %s [%s] | %d | %+.1f | %.3f | %.2f | %.0f | %.1f | %d/%d (old band %d) | %s | %.2f / %.2f / %.2f | %.2f | %.2f | %.1f / %.1f | %.1f / %.1f | %.1f | %s |' % (
            n, lab, len(rs), rs[0]['dm_g'], rs[0]['mass'], rs[0]['tw'], rs[0]['rpm_lo'], rs[0]['band_lo'], nf, len(rs), nfo, gov,
            gm('pit', '1.0'), gm('pit', '0.8'), gm('pit', '1.2'), min(gm('rll', s) for s in ('1.0', '0.8', '1.2')), min(gm('yaw', s) for s in ('1.0', '0.8', '1.2')),
            fz('0.01', 'window'), fz('0.005', 'window'), fz('0.01', 'sweep'), fz('0.005', 'sweep'), fz('0.005', 'sweep_from_hover'), 'YES' if ok else 'no'))
out = '\n'.join(lines); print(out)
if len(sys.argv) > 2: open(sys.argv[2], 'w').write(out + '\n')
