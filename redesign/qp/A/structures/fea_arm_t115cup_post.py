"""T-115 cup study: re-solve a tagged mesh (fea_arm_t115cup) and report the cup PETG max principal stress outside spheres of radius R
around the hot spot (stress-vs-distance profile; a singular edge keeps rising as R -> 0, a real stress plateaus).
usage: T115_GEOM=cad python -I fea_arm_t115cup_post.py TAG x,y,z  (y absolute, mm)"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import fea_arm_t115cup as F
tag = sys.argv[1]; H = np.array([float(v) for v in sys.argv[2].split(',')])
res = F.run(0, 'current' + tag)
xg, E, M, S = res['xg'], res['E'], res['M'], res['S']
out = {}
cases = F.load_cases()
basis = np.vstack([res['n'], res['t1'], res['t2']])
cm = M == 2
xr = xg[cm].reshape(-1, 3)
dist = np.linalg.norm(xr - H, axis=1)
for name, fl, combos in cases:
    kp = F.KP if fl else 1.0
    best = {}
    for Fv, Mo in combos:
        c = np.concatenate([basis @ Fv, basis @ Mo])
        sig = np.einsum('k,kegs->egs', c, S[:, cm]).reshape(-1, 6)
        p1, _ = F.principal(sig)
        for R in (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0):
            v = float(p1[dist >= R].max())
            best[R] = max(best.get(R, 0), v)
    out[name[:2]] = {str(R): [round(v, 2), round(v * kp / 20.0, 2)] for R, v in best.items()}
json.dump(out, open(os.path.join(F.OUT, 'profile' + tag + '.json'), 'w'), indent=1)
for k, v in out.items():
    print(k, ' '.join('R%s:%s' % (R, x[0]) for R, x in v.items()))
    print('  util', ' '.join('R%s:%s' % (R, x[1]) for R, x in v.items()))
