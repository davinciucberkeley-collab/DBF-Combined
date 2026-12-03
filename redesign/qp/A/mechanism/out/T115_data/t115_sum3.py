"""python -I t115_sum3.py <res.json> [out.txt] : AM-106 forced-response rule.  Per candidate and mount config, worst over the cases in the file:
GM (pit / rll / yaw, all mode scales), FC window / sweep (zeta 1 and 0.5 %), summed motor acceleration (info), D-185 (a) fail count (info), PASS = FC <= 30 and GM >= 2.0 over every case."""
import sys, json, collections
res = json.load(open(sys.argv[1]))
by = collections.OrderedDict()
for r in res:
    by.setdefault(r['name'], []).append(r)
lines = []
P = lines.append
P('| Candidate [FC mount @ node] | cases | dm g (vs 1.922 incl. D-271) | mass kg | GM pit | GM rll | GM yaw | FC window 1 / 0.5 % | FC sweep 1 / 0.5 % | motors summed sweep 1 / 0.5 % (info) | roll-limiting mode Hz | D-185(a) fail (info) | PASS |')
P('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
rows = []
for n, rs in by.items():
    mfz = lambda z, k: max(r['motor'][z][k] for r in rs)
    nf = sum(r['d185_fail'] for r in rs)
    for lab in rs[0]['cfg']:
        gm = lambda ax: min(min(r['cfg'][lab]['gm'][ax].values()) for r in rs)
        fz = lambda z, k: max(r['cfg'][lab]['forced'][z][k] for r in rs)
        worst = min(rs, key=lambda r: min(r['cfg'][lab]['gm']['rll'].values()))
        g_ = worst['cfg'][lab]['gm']['rll']
        sc = min(g_, key=g_.get)
        lim = worst['cfg'][lab]['lim'].get('rll', {}).get(sc) if worst['cfg'][lab].get('lim') else None
        gmin = min(gm(a) for a in ('pit', 'rll', 'yaw'))
        fmax = max(fz(z, k) for z in ('0.01', '0.005') for k in ('window', 'sweep'))
        ok = gmin >= 2.0 and fmax <= 30
        rows.append((n, lab, ok))
        P('| %s [%s] | %d | %+.1f | %.3f | %.2f | %.2f | %.2f | %.1f / %.1f | %.1f / %.1f | %.0f / %.0f | %s | %d/%d | %s |' % (
            n, lab, len(rs), rs[0]['dm_g'], rs[0]['mass'], gm('pit'), gm('rll'), gm('yaw'), fz('0.01', 'window'), fz('0.005', 'window'), fz('0.01', 'sweep'), fz('0.005', 'sweep'),
            mfz('0.01', 'sweep'), mfz('0.005', 'sweep'), ('%.0f' % lim) if lim else '-', nf, len(rs), 'YES' if ok else 'no'))
out = '\n'.join(lines)
print(out)
if len(sys.argv) > 2:
    open(sys.argv[2], 'w').write(out + '\n')
