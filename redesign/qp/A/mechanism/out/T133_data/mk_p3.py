"""T-133 review fixes: gen_params vectors from p3.json (firmware notch Q).  D30 = Gent 30A 2.865 mm pads, nine rows; D30b = BS 903 modulus variant (0.731 MPa,
3.35 mm pads), three rows. Vectors are the worst over BOTH variants, all their rows and both stops (order as mk_p2.py).   python -I mk_p3.py p3.json"""
import sys, json
R = json.load(open(sys.argv[1]))
KINDS = ('kd', 'nom', 'hi')


def sel(r, geo):
    return r['name'].startswith('C1d %s |' % geo)


def vib(geos, stops=('fly', 'fwd'), row=None):
    v = []
    for k in KINDS:
        for z in ('0.01', '0.005'):
            v.append(max(max(c['forced'][z]['sweep'], c['forced'][z]['window']) for r in R if r['kind'] == k and any(sel(r, g) for g in geos)
                         and any(('| ' + s) in r['name'] for s in stops) for l, c in r['cfg'].items() if row is None or row in l))
    return [round(x, 2) for x in v]


def gm(sc, geos):
    return [round(min(c['gm'][ax][sc] for r in R if r['kind'] == k and any(sel(r, g) for g in geos) for c in r['cfg'].values()), 2) for ax in ('pit', 'rll', 'yaw') for k in KINDS]


for geos in (('D30',), ('D30b',), ('D30', 'D30b')):
    print('==', '+'.join(geos))
    print('vib_fc', vib(geos)); print('vib_fc fly only', vib(geos, ('fly',)))
    print('gm_nominal', gm('1.0', geos)); print('gm_shifted', gm('0.8', geos)); print('gm_shifted_up', gm('1.2', geos))
print('D30 nominal row (zeta 0.07 s1.0)', vib(('D30',), row='zeta0.07 D30 s1.0'))
rows = []
for r in R:
    for l, c in r['cfg'].items():
        g = min(min(c['gm'][ax].values()) for ax in c['gm'])
        rows.append((c['forced']['0.005']['sweep'], g, r['name'].split(' [')[0], l.split(' f_trans')[0], '/'.join(r['group']) if isinstance(r['group'], list) else r['group'], r['kind'], c['forced']['0.005']['rpm']))
w = max(rows); print('worst sweep', w)
print('min GM', min(rows, key=lambda x: x[1]))
print('| variant / stop | row | sweep 0.5 % max | n > 30 | n > 25.5 | min GM x1.0 / x0.8 / x1.2 (pit, rll, yaw) |')
keys = sorted({(r['name'].split(' [')[0], l.split(' f_trans')[0]) for r in R for l in r['cfg']})
for nm, lab in keys:
    cs = [(r, c) for r in R if r['name'].startswith(nm) for l, c in r['cfg'].items() if l.startswith(lab)]
    sw = [c['forced']['0.005']['sweep'] for r, c in cs]
    gm_ = {sc: '/'.join('%.2f' % min(c['gm'][ax][sc] for r, c in cs) for ax in ('pit', 'rll', 'yaw')) for sc in ('1.0', '0.8', '1.2')}
    print('| %s | %s | %.2f | %d | %d | %s ; %s ; %s |' % (nm.replace('C1d ', ''), lab.replace('geo ', ''), max(sw), sum(s > 30 for s in sw), sum(s > 25.5 for s in sw), gm_['1.0'], gm_['0.8'], gm_['1.2']))
