"""T-135 (N-M5, information only): envelope of the FC forced response (sum of axes, structural zeta 0.5 %) from 1,000 to 6,000 rpm, max over the
four t133_spinup cases, both stops, and the mount rows inside the T-135 bench band (D30: zeta 0.035 / 0.07 / 0.14 at x0.9 and x1.0, zeta 0.035 / 0.07 at x1.1;
D30b: 0.035 x0.9, 0.07 x1.0).  Same formula as t135_lowrpm.resp / t133_spinup.spin.   python -I t135_env.py   (A_FC_SOFT=0)"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import t133_filt as F, t133_spinup as SP, t089_fvib as FV
X = SP.X; S = SP.S; D = SP.D
RPM = np.arange(1000.0, 6000.0 + 1, 25.0)
ROWS = [('D30', z, s) for z in (0.035, 0.07, 0.14) for s in (0.9, 1.0)] + [('D30', 0.035, 1.1), ('D30', 0.07, 1.1), ('D30b', 0.035, 0.9), ('D30b', 0.07, 1.0)]
env = np.zeros(len(RPM)); arg = [None] * len(RPM)
for c in SP.CASES:
    for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
        cd = dict(cfg=S._cf[:1], mod=S.mod_all, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=x))
        Fe, res = X.solve2(c[3], c[0], c[1], D.pname(c[2]), cd)
        M = FV.Modal(Fe, res); idx = Fe._idx; V = np.array([r[2] for r in res]); wi = 2 * math.pi * M.f
        phi = np.array([[abs(v[6 * idx['s+0.075'] + q]) for q in range(3)] for v in V])
        for key, zi, sc in ROWS:
            g = F.GEO[key]; fiso = (g['x'] * sc, g['y'] * sc, g['z'] * sc)
            for k, rpm in enumerate(RPM):
                om = rpm / 60 * 2 * math.pi; thr = FV.thrust_static(rpm); a = np.zeros(3)
                for mult, fm, gg in ((1, FV.UUN * om ** 2, M.g1), (2, 0.05 * thr, M.g2)):
                    w = mult * om; h = 1.0 / np.sqrt((wi * wi - w * w) ** 2 + (2 * 0.005 * wi * w) ** 2); cc = w * w * fm * gg * h
                    tq = np.array([X.tz(w, fi, zi) for fi in fiso]); a += (cc[:, None] * phi * tq[None, :]).sum(axis=0)
                if a.sum() > env[k]: env[k] = a.sum(); arg[k] = '%s %s z%.3f x%.2f %s' % ('/'.join(c), pos, zi, sc, key)
        print('done', c, pos, flush=True)
json.dump(dict(rpm=RPM.tolist(), env=env.tolist(), arg=arg), open('t135_env.json', 'w'))
for k in range(0, len(RPM), 4): print('%5.0f rpm  %6.1f m/s2  %s' % (RPM[k], env[k], arg[k]))
