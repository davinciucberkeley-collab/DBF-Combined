"""T-142 stage 6: A-P10 (b) forced response (FC acceleration, sum of axes) over the ADDED rpm range 11,400-11,667 only (old sweep grid 6,000-11,400 step 25, t089_fvib.RR).
Same rows as T-135: p3 band rows (D30 + D30b, mk_t135.inband) + the six D30b band rows (t135_d30b.py), both stops, 3 kinds x 24 groups = 72 cases each.
Forced part only (same formula as t115_lib.forced; the FE solve is t115_lib.solve2 as p3); no GM.   python -I sweep_d277.py <out.json> [workers]   (A_FC_SOFT=0)"""
import sys, os, json, time
T133 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T133_data'))
sys.path.insert(0, T133)
import numpy as np
import t133_filt as C
import t135_d30b as D   # registers 'C1d D30b+ | fly/fwd [...]'
X = C.X; L = X.L
X.RR = np.array(list(np.arange(11400.0, 11651.0, 25.0)) + [11667.0])
NAMES = ['C1d D30 | fly [F14 F11 + rll FLTD 20]', 'C1d D30 | fwd [F14 F11 + rll FLTD 20]', 'C1d D30b | fly [F14 F11 + rll FLTD 20]', 'C1d D30b | fwd [F14 F11 + rll FLTD 20]'] + list(D.NAMES)


def inband(lab):
    z = float(lab.split('zeta')[1].split()[0]); s = float(lab.split(' s')[1].split()[0])
    return s <= 1.0 or z <= 0.07


def task(t):
    name, group, kind = t
    cd = dict(X.CANDS[name]); cell, hub, pad = group
    F, res = X.solve2(kind, cell, hub, pad, cd); bi = X.base_I(group, kind)
    m_fe = X.mass_fe(F); mass = X.M0 + (m_fe - bi['mass']); rp = X.rpms(mass)
    out = dict(name=name, group=list(group), kind=kind, cfg={})
    for c_ in cd['cfg']:
        lab, node, fiso = c_[:3]; zi = c_[3] if len(c_) > 3 else 0.1; op = c_[4] if len(c_) > 4 else {}
        if not inband(lab): continue
        f = X.forced(F, res, node, (0.0, 1e9), fiso, ziso=zi, zpad=op.get('zpad'))
        out['cfg'][lab] = {z: dict(sweep=v['sweep'], rpm=v['rpm']) for z, v in f.items()}
    return out


if __name__ == '__main__':
    tasks = [(n, g, k) for n in NAMES for g in L.GROUPS for k in L.KINDS]
    print(len(tasks), 'tasks', flush=True); t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    res = []
    with ProcessPoolExecutor(nw) as ex:
        for n, r in enumerate(ex.map(task, tasks, chunksize=1), 1):
            res.append(r)
            if n % 16 == 0: print(n, 'done %.0f s' % (time.time()-t0), flush=True)
    json.dump(res, open(sys.argv[1], 'w')); print('done %.0f s' % (time.time()-t0), flush=True)
