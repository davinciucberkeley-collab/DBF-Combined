"""T-133 phase 2: gen_params vibration vectors from p2.json (D30 = silicone 30A 2.865 mm pads on the drawn posts + F14, nine bench-band rows x 72 cases x both stops).
vib_fc: kd 1 % / kd 0.5 % / nom 1 % / nom 0.5 % / hi 1 % / hi 0.5 %: max of sweep and window over the cases of that kind, over all nine rows and both stops (and the nominal row alone for the note).
gm_nominal / gm_shifted (x0.8) / gm_shifted_up (x1.2): pit / rll / yaw x kd / nom / hi, min over cases, rows and stops.   python -I mk_p2.py p2.json"""
import sys, json
R = json.load(open(sys.argv[1]))
labs = list(R[0]['cfg'].keys())
nomlab = [l for l in labs if 'zeta0.07' in l and 's1.0' in l][0]


def vib(rows, stops=('fly', 'fwd')):
    v = []
    for k in ('kd', 'nom', 'hi'):
        for z in ('0.01', '0.005'):
            v.append(max(max(r['cfg'][l]['forced'][z]['sweep'], r['cfg'][l]['forced'][z]['window']) for r in R if r['kind'] == k and any(r['name'].find('| ' + s) >= 0 for s in stops) for l in rows))
    return [round(x, 2) for x in v]


def gm(sc, rows=labs):
    return [round(min(r['cfg'][l]['gm'][ax][sc] for r in R if r['kind'] == k for l in rows), 2) for ax in ('pit', 'rll', 'yaw') for k in ('kd', 'nom', 'hi')]


print('rows:', [l.split(' f_trans')[0] for l in labs])
print('vib_fc (bench band, both stops)', vib(labs))
print('vib_fc (bench band, fly only)', vib(labs, ('fly',)))
print('vib_fc (nominal row zeta 0.07 x1.0, both stops)', vib([nomlab]))
print('gm_nominal', gm('1.0')); print('gm_shifted', gm('0.8')); print('gm_shifted_up', gm('1.2'))
w = max(((r['cfg'][l]['forced']['0.005']['sweep'], r['name'], l.split(' f_trans')[0], r['group'], r['kind'], r['cfg'][l]['forced']['0.005']['rpm']) for r in R for l in labs))
print('worst sweep', w)
print('min GM overall', min(min(r['cfg'][l]['gm'][ax][s] for s in ('1.0', '0.8', '1.2')) for r in R for l in labs for ax in ('pit', 'rll', 'yaw')))
