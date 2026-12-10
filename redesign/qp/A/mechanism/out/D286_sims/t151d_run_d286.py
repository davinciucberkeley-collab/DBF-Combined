"""T-151D (copy of T145_data/t145d_run.py with the mass override below; T-145D docstring follows). T-145D: regenerate the vibration + gain-margin inputs with the CURRENT repo model (env A_SPAN selects the span; unset = design 0.95).
One task = (candidate name, FE bound group, modulus kind), same set as p3 (D30 nine rows + D30b three rows, both stops, 288 tasks) + the six D30b band rows
of t135_d30b.py (144 tasks). Per task:
  base  = X.do(t)                                   (as p3 / t135_d30b: modes, forced sweep 6,000-11,415 rpm, GM without INS_HNTCH)
  hntch = GM with INS_HNTCH bank (BW 30, throttle 0.42 / 0.50 / 0.75 / 1.00) as t135_gm.py, band rows only (stored GM is band-only)
  added = forced response over 11,400-11,667 rpm as D277_sims/sweep_d277.py, band rows only
python -I t145d_run.py <out.json> [workers]   (env A_FC_SOFT=0 A_SPAN=0.90|0.95 T135_BW=30; BLAS threads 1). Results append to <out>.jsonl; a restart skips done tasks."""
import sys, os, json, time
os.environ.setdefault('A_FC_SOFT', '0'); os.environ.setdefault('T135_BW', '30')
HERE = os.path.dirname(os.path.abspath(__file__))
T133 = os.path.abspath(os.path.join(HERE, '..', 'T133_data')); sys.path.insert(0, T133)
import numpy as np
import t133_filt as C
import t135_d30b as D       # registers D30b+ rows
import t135_gm as TG
X = C.X; L = X.L; FC = C.FC
RR0 = X.RR.copy()

# ---- T-151D overrides (the only changes to the T-145D runner; no limit is touched) ----
import json as _json
M_RPM = 1.9788                      # kg, D-286 predicted mass (CL-A-MASS-PRED 1.978814 = basic x 1.1174 / (1 - 0.032))
_CM = _json.load(open(os.path.join(HERE, '..', '..', '..', 'sitl', 'cad_mass.json')))
M_BASIC_NOW = _CM['mass_basic_kg']  # 1.71424 kg, CAD basic (current)
if os.environ.get('T151D_OLD', '0') != '1':
    _rp0 = X.rpms
    X.rpms = lambda m: _rp0(M_RPM)  # (1) rpm schedule, band_lo / band_hi, d185 band and the hover window of every case at 1.9788 kg (D-286; the T-151D original used 1.9625 kg)
    X.GM.M_PRED, X.GM.M_BASIC = M_RPM, M_BASIC_NOW   # (2) gain-margin inertia target I_t = I_cad x M_PRED / M_BASIC: library 1.8796 / 1.63298 (stale, T-089) -> 1.9788 / 1.71424 (T-151D original: 1.9625 / 1.71424)
RR_ADD = np.array(list(np.arange(11400.0, 11651.0, 25.0)) + [11667.0])
NAMES = ['C1d D30 | fly [F14 F11 + rll FLTD 20]', 'C1d D30 | fwd [F14 F11 + rll FLTD 20]', 'C1d D30b | fly [F14 F11 + rll FLTD 20]', 'C1d D30b | fwd [F14 F11 + rll FLTD 20]'] + list(D.NAMES)


def inband(lab):
    z = float(lab.split('zeta')[1].split()[0]); s = float(lab.split(' s')[1].split()[0])
    return s <= 1.0 or z <= 0.07


def task(t):
    name, group, kind = t
    FC.A_PARAM_GM = FC.A_PARAM_D191
    base = X.do(t)
    cd = dict(X.CANDS[name]); cell, hub, pad = group
    F, res = X.solve2(kind, cell, hub, pad, cd); bi = X.base_I(group, kind)
    hn = {}; add = {}
    for c_ in cd['cfg']:
        lab, node, fiso = c_[:3]; zi = c_[3]; op = c_[4]
        if not inband(lab): continue
        r = {}
        for thr in TG.THR:
            FC.A_PARAM_GM = TG.fset(thr)
            g = X.gm_node(F, node, bi, fiso, cd.get('ks_mult', 1.0), zi, res=res, frot=op.get('frot'), zrot=op.get('zrot'), detail=False)
            r['%.2f' % thr] = {ax: {str(k): v for k, v in g[ax].items()} for ax in g}
        hn[lab] = r
        X.RR = RR_ADD
        f = X.forced(F, res, node, (0.0, 1e9), fiso, ziso=zi, zpad=op.get('zpad'))
        X.RR = RR0
        add[lab] = {z: dict(sweep=v['sweep'], rpm=v['rpm']) for z, v in f.items()}
    FC.A_PARAM_GM = FC.A_PARAM_D191
    base['mass_kg_rpm_basis'] = (M_RPM if os.environ.get('T151D_OLD', '0') != '1' else None); base['gm_M_PRED_M_BASIC'] = [X.GM.M_PRED, X.GM.M_BASIC]
    return dict(name=name, group=list(group), kind=kind, base=base, hntch=hn, added=add)


if __name__ == '__main__':
    tasks = [(n, g, k) for n in NAMES for g in L.GROUPS for k in L.KINDS]
    if os.environ.get('T151D_SUBSET'):
        keep = set((x[0], tuple(x[1]), x[2]) for x in _json.load(open(os.environ['T151D_SUBSET']))); tasks = [t for t in tasks if (t[0], tuple(t[1]), t[2]) in keep]
    if len(sys.argv) > 3: tasks = tasks[:int(sys.argv[3])]
    print('A_SPAN', os.environ.get('A_SPAN', 'default'), len(tasks), 'tasks', flush=True); t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor, as_completed
    part = sys.argv[1] + 'l'; done = set()
    if os.path.exists(part):
        for ln in open(part): d = json.loads(ln); done.add((d['name'], tuple(d['group']), d['kind']))
    todo = [t for t in tasks if (t[0], tuple(t[1]), t[2]) not in done]; print(len(todo), 'to run', flush=True)
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 10) as ex, open(part, 'a') as fo:
        for n, fu in enumerate(as_completed([ex.submit(task, t) for t in todo]), 1):
            fo.write(json.dumps(fu.result(), default=str) + chr(10)); fo.flush()
            if n % 10 == 0: print(n, 'done %.0f s' % (time.time()-t0), flush=True)
    res = {}
    for ln in open(part): d = json.loads(ln); res[(d['name'], tuple(d['group']), d['kind'])] = d
    json.dump(list(res.values()), open(sys.argv[1], 'w')); print('done %.0f s' % (time.time()-t0), len(res), 'results', flush=True)
