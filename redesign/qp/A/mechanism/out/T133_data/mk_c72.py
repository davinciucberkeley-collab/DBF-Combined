"""T-133 1b: per position and cfg over 72 cases: sweep 1 / 0.5 %, window, GM per scale, cases > 30, 15 % margin verdict (sweep and window <= 25.5, GM >= 2.0).
python -I mk_c72.py c72.json"""
import sys, json
R = json.load(open(sys.argv[1]))
print('| candidate | cfg | sweep 1 / 0.5 % | window 0.5 % | worst case (0.5 %) | n > 30 | n > 25.5 | GM x1.0 pit/rll/yaw | GM x0.8 | GM x1.2 | min GM | pass (30 / 2.0) | 15 % margin |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
names = []
for r in R:
    if r['name'] not in names: names.append(r['name'])
for n in names:
    rs = [r for r in R if r['name'] == n]
    for lab in rs[0]['cfg']:
        t = lab.split(' f_trans')[0].replace('mnt12 ', '')
        g = {ax: {s: min(r['cfg'][lab]['gm'][ax][s] for r in rs) for s in ('1.0', '0.8', '1.2')} for ax in ('pit', 'rll', 'yaw')}
        s1 = max(r['cfg'][lab]['forced']['0.01']['sweep'] for r in rs)
        v = sorted(((r['cfg'][lab]['forced']['0.005']['sweep'], r['group'][0], r['group'][1], r['group'][2][:9], r['kind'], r['cfg'][lab]['forced']['0.005']['rpm']) for r in rs), reverse=True)
        w = max(r['cfg'][lab]['forced']['0.005']['window'] for r in rs)
        gm = min(min(d.values()) for d in g.values())
        f = lambda s: '/'.join('%.2f' % g[a][s] for a in ('pit', 'rll', 'yaw'))
        print('| %s | %s | %.2f / %.2f | %.2f | %s %s %s %s %.0f rpm | %d | %d | %s | %s | %s | %.2f | %s | %s |' % (
            n, t, s1, v[0][0], w, *v[0][1:], sum(x[0] > 30 for x in v), sum(x[0] > 25.5 for x in v), f('1.0'), f('0.8'), f('1.2'), gm,
            'YES' if v[0][0] <= 30 and s1 <= 30 and gm >= 2.0 else 'no', 'YES' if v[0][0] <= 25.5 and gm >= 2.0 else 'no'))
