"""T-135: claim vectors over the T-135 bench band (N-M6) from p3.json (forced response) and t135_gm.json (GM with INS_HNTCH, N-M4).
Band: translations x0.9-x1.0 at any zeta 0.035-0.14, x1.0-x1.1 only at zeta <= 0.07; rows used: D30 zeta {0.035, 0.07, 0.14} x {0.9, 1.0} + {0.035, 0.07} x 1.1;
D30b 0.035 x0.9, 0.07 x1.0 (D30b 0.14 x1.1 is outside the band). GM: min over the four tracked throttle points as well.   python -I mk_t135.py"""
import json
KINDS = ('kd', 'nom', 'hi')


def inband(lab):
    z = float(lab.split('zeta')[1].split()[0]); s = float(lab.split(' s')[1].split()[0])
    return s <= 1.0 or z <= 0.07


P = json.load(open('p3.json')); G = json.load(open('t135_gm.json'))
import os
if os.path.exists('t135_d30b.json'):   # the six D30b band rows missing from p3 (t135_d30b.py): forced + GM as p3, plus GM with INS_HNTCH
    _D = json.load(open('t135_d30b.json')); P = P + [d['base'] for d in _D]; G = G + [d['hntch'] for d in _D]; print('with t135_d30b.json:', len(_D), 'tasks')
v = []
for k in KINDS:
    for z in ('0.01', '0.005'):
        v.append(round(max(max(c['forced'][z]['sweep'], c['forced'][z]['window']) for r in P if r['kind'] == k for l, c in r['cfg'].items() if inband(l)), 2))
print('vib_fc band', v)
w = max((c['forced']['0.005']['sweep'], r['name'], l.split(' f_trans')[0], '/'.join(r['group']), r['kind'], c['forced']['0.005']['rpm']) for r in P for l, c in r['cfg'].items() if inband(l))
print('worst in band', w)
vall = max(c['forced']['0.005']['sweep'] for r in P for c in r['cfg'].values()); print('worst all p3 rows', round(vall, 2))
for tag, keep in (('band', inband), ('all p3 rows', lambda l: True)):
    for sc, nm in (('1.0', 'gm_nominal'), ('0.8', 'gm_shifted'), ('1.2', 'gm_shifted_up')):
        vec = [round(min(c[t][ax][sc] for r in G if r['kind'] == k for l, c in r['cfg'].items() if keep(l) for t in c), 2) for ax in ('pit', 'rll', 'yaw') for k in KINDS]
        print(tag, nm, vec)
for t in ('0.42', '0.50', '0.75', '1.00'):
    m = min((c[t][ax][sc], ax, sc, r['name'].split(' [')[0], l.split(' f_trans')[0]) for r in G for l, c in r['cfg'].items() if inband(l) for ax in ('pit', 'rll', 'yaw') for sc in ('1.0', '0.8', '1.2'))
    print('throttle', t, 'min GM in band', tuple(round(x, 3) if isinstance(x, float) else x for x in m))
# p3 (no INS_HNTCH) same band, for comparison
for sc in ('1.0', '0.8', '1.2'):
    print('p3 no-HNTCH band min sc', sc, round(min(c['gm'][ax][sc] for r in P for l, c in r['cfg'].items() if inband(l) for ax in ('pit', 'rll', 'yaw')), 2))
