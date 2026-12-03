"""python -I t115_sum2.py <res.json> [out.txt] : per candidate and cfg, the worst GM per axis, the FC window / sweep, D-185 fails by group, and (info) the roll-limiting mode Hz of the worst roll case."""
import sys, json, collections
res = json.load(open(sys.argv[1])); by = collections.OrderedDict()
for r in res: by.setdefault(r['name'], []).append(r)
lines = []; P = lines.append
for n, rs in by.items():
    P('### %s  (n=%d, dm %+.1f g, mass %.3f kg, band %.1f-%.1f Hz)' % (n, len(rs), rs[0]['dm_g'], rs[0]['mass'], rs[0]['band_lo'], rs[0]['band_hi']))
    fails = collections.OrderedDict()
    for r in rs:
        ins = [(round(f), round(cx, 2), round(cy, 2)) for f, cx, cy in r['strong'] if r['band_lo'] <= f <= r['band_hi']]
        if ins: fails.setdefault('%s/%s/%s' % (r['group'][0][:3], r['group'][1][:3], r['group'][2][:26]), []).append((r['kind'], ins))
    P('D-185 FAIL %d of %d cases' % (sum(len(v) for v in fails.values()), len(rs)))
    for g, v in fails.items(): P('  - %s: %s' % (g, '; '.join('%s %s' % (k, i) for k, i in v)))
    for lab in rs[0]['cfg']:
        gm = lambda ax: min((min(r['cfg'][lab]['gm'][ax].values()), r['group'], r['kind']) for r in rs)
        fz = lambda z, k: max(r['cfg'][lab]['forced'][z][k] for r in rs)
        wr = gm('rll'); lim = ''
        for r in rs:
            if r['group'] == wr[1] and r['kind'] == wr[2]:
                g_ = r['cfg'][lab]['gm']['rll']; sc = min(g_, key=g_.get); lim = r['cfg'][lab]['lim']['rll'].get(sc)
        ok = all(not r['d185_fail'] for r in rs) and min(gm(a)[0] for a in ('pit', 'rll', 'yaw')) >= 2.0 and max(fz(z, k) for z in ('0.01', '0.005') for k in ('window', 'sweep')) <= 30
        P('  [%s] GM min pit %.2f rll %.2f yaw %.2f (rll worst %s %s %s, limiting mode %s Hz) | FC window %.1f / %.1f sweep %.1f / %.1f | ALL PASS %s' % (
            lab, gm('pit')[0], wr[0], gm('yaw')[0], wr[1][0][:3] + '/' + wr[1][1][:3], wr[1][2][:14], wr[2], ('%.0f' % lim) if lim else '-', fz('0.01', 'window'), fz('0.005', 'window'), fz('0.01', 'sweep'), fz('0.005', 'sweep'), 'YES' if ok else 'no'))
out = '\n'.join(lines); print(out)
if len(sys.argv) > 2: open(sys.argv[2], 'w').write(out + '\n')
