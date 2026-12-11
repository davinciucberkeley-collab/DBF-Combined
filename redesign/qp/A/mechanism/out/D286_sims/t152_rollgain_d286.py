"""Copy of T151D_data/t152_rollgain.py for the D-286 mass (AM-240): the only change is the import of t151d_run_d286 (M_RPM 1.9788). T-152 (AM-127): gain margin of the governing cases against a reduced roll rate-loop gain (P, I, D of roll x s; gm_node gscale).
Same model, mass overrides and filter sets as t151d_run.py; no limit touched. Also reports a fine loop-gain scan (3000 points, 1..100) beside the stored 300-point scan.
python -I t152_rollgain.py <results.jsonl> <N worst tasks> <out.json>"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t151d_run_d286 as R
X = R.X; FC = R.FC; TG = R.TG
SCALES = [1.0, 0.97, 0.95, 0.92]

def fine(Lp):
    """first unstable loop-gain factor: the stored 300-point grid, then 20 log steps inside the bracket (resolution 0.08 %)"""
    A, B_, C, D = Lp; BC = B_ @ C; G = np.geomspace(1.0, 100, 300)
    for i, k in enumerate(G):
        if np.linalg.eigvals(A - k*BC).real.max() >= -1e-9:
            if i == 0: return float(k)
            for kk in np.geomspace(G[i-1], k, 21)[1:]:
                if np.linalg.eigvals(A - kk*BC).real.max() >= -1e-9: return float(kk)
    return float('inf')

def worst(path, n):
    rows = []
    for ln in open(path):
        d = json.loads(ln)
        m = min((v for lab in d['hntch'].values() for thr in lab.values() for v in thr['rll'].values()), default=99)
        rows.append((m, d['name'], tuple(d['group']), d['kind']))
    rows.sort(); return rows[:n]

def run(t):
    name, group, kind = t
    cd = dict(X.CANDS[name]); cell, hub, pad = group
    F, res = X.solve2(kind, cell, hub, pad, cd); bi = X.base_I(group, kind)
    out = {}
    for c_ in cd['cfg']:
        lab, node, fiso = c_[:3]; zi = c_[3]; op = c_[4]
        if not R.inband(lab): continue
        for s in SCALES:
            for scan, fn in (('fine', fine),):
                g0 = X.GM.gm_scan
                if fn: X.GM.gm_scan = fn
                try:
                    mn = 99.0; arg = None
                    for thr in TG.THR:
                        FC.A_PARAM_GM = TG.fset(thr)
                        g = X.gm_node(F, node, bi, fiso, cd.get('ks_mult', 1.0), zi, res=res, frot=op.get('frot'), zrot=op.get('zrot'), gscale={'rll': s}, detail=False)
                        for ax in g:
                            v = min(g[ax].values()); out.setdefault(lab, {}).setdefault('%.2f' % s, {}).setdefault(scan, {})
                            o = out[lab]['%.2f' % s][scan]; o[ax] = min(o.get(ax, 99.0), v)
                finally:
                    X.GM.gm_scan = g0
    FC.A_PARAM_GM = FC.A_PARAM_D191
    return dict(name=name, group=list(group), kind=kind, gm=out)

if __name__ == '__main__':
    W = worst(sys.argv[1], int(sys.argv[2])); print('worst tasks:'); [print(' %.5f' % w[0], w[1:]) for w in W]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(run, [w[1:] for w in W]))
    json.dump(res, open(sys.argv[3], 'w'), indent=1)
    print('roll gain x s -> min GM over the %d worst tasks, refined scan (the stored 300-point grid reports the next grid point up, steps of 1.55 %%)' % len(W))
    for s in SCALES:
        k = '%.2f' % s; f = {ax: min(l[k]['fine'][ax] for r in res for l in r['gm'].values()) for ax in ('rll', 'pit', 'yaw')}
        print(' s %.2f  rll %.4f  pit %.4f  yaw %.4f' % (s, f['rll'], f['pit'], f['yaw']), flush=True)
