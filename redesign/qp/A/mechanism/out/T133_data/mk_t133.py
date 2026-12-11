"""T-133 tables: python -I mk_t133.py <result.json> [percase]
Per candidate name and cfg: worst over the cases of the sweep (zeta 1 % / 0.5 %), the window, min GM per axis over scales x1.0 / 0.8 / 1.2, worst case."""
import sys, json
from collections import OrderedDict
R = json.load(open(sys.argv[1])); percase = len(sys.argv) > 2
T = OrderedDict()
for r in R:
    for lab, c in r['cfg'].items():
        T.setdefault((r['name'], lab), []).append((r, c))
print('| candidate | cfg | cases | mass kg | GM pit / rll / yaw (min x1.0/0.8/1.2) | GM x1.0 only pit / rll / yaw | window 1 / 0.5 % | sweep 1 / 0.5 % | worst sweep case (0.5 %) | pass |')
print('|---|---|---|---|---|---|---|---|---|---|')
for (n, lab), L in T.items():
    gm = {ax: min(min(c['gm'][ax].values()) for r, c in L) for ax in ('pit', 'rll', 'yaw')}
    g1 = {ax: min(c['gm'][ax]['1.0'] for r, c in L) for ax in ('pit', 'rll', 'yaw')}
    w1 = max(c['forced']['0.01']['window'] for r, c in L); w5 = max(c['forced']['0.005']['window'] for r, c in L)
    s1 = max(c['forced']['0.01']['sweep'] for r, c in L); s5 = max(c['forced']['0.005']['sweep'] for r, c in L)
    rw, cw = max(L, key=lambda t: t[1]['forced']['0.005']['sweep'])
    ok = min(gm.values()) >= 2.0 and max(w1, w5, s1, s5) <= 30
    print('| %s | %s | %d | %.3f | %.2f / %.2f / %.2f | %.2f / %.2f / %.2f | %.2f / %.2f | %.2f / %.2f | %s %s %s %s, %.0f rpm | %s |' % (
        n, lab.split('@')[0].replace('mnt12 ', ''), len(L), L[0][0]['mass'], gm['pit'], gm['rll'], gm['yaw'], g1['pit'], g1['rll'], g1['yaw'], w1, w5, s1, s5,
        rw['group'][0], rw['group'][1], rw['group'][2][:9], rw['kind'], cw['forced']['0.005']['rpm'], 'YES' if ok else 'no'))
    if percase:
        for r, c in L:
            print('|  | %s %s %s %s | | | %.2f / %.2f / %.2f | | %.2f | %.2f @ %.0f | | |' % (r['group'][0], r['group'][1], r['group'][2][:9], r['kind'],
                  min(c['gm']['pit'].values()), min(c['gm']['rll'].values()), min(c['gm']['yaw'].values()), c['forced']['0.005']['window'], c['forced']['0.005']['sweep'], c['forced']['0.005']['rpm']))
