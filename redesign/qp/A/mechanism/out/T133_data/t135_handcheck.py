"""T-135 (N-M5 sanity check): per-mode breakdown of the corrected 1P response at the worst low-rpm point of t135_env2 (2,175 rpm, nominal / al6061 / pad nom / nom,
fly stop, D30 zeta 0.035 x1.1) and at the spin-min rpm.  python -I t135_handcheck.py  (A_FC_SOFT=0)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import t133_filt as F, t133_spinup as SP, t089_fvib as FV
X = SP.X; S = SP.S; D = SP.D
c = ('nominal', 'al6061', 'pad nom', 'nom'); zi, sc = 0.035, 1.1; g = F.GEO['D30']; fiso = (g['x'] * sc, g['y'] * sc, g['z'] * sc)
cd = dict(cfg=S._cf[:1], mod=S.mod_all, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=S.X_FLY))
Fe, res = X.solve2(c[3], c[0], c[1], D.pname(c[2]), cd)
M = FV.Modal(Fe, res); idx = Fe._idx; V = np.array([r[2] for r in res]); wi = 2 * math.pi * M.f
phi = np.array([[abs(v[6 * idx['s+0.075'] + q]) for q in range(3)] for v in V])
print('mount f_trans x/y/z %.1f / %.1f / %.1f Hz, zeta %.3f, Q = 1/(2 zeta) = %.1f' % (fiso + (zi, 1 / (2 * zi))))
for rpm in (2175.0, 1950.0):
    om = rpm / 60 * 2 * math.pi; Fu = FV.UUN * om ** 2
    h = 1.0 / np.sqrt((wi * wi - om * om) ** 2 + (2 * 0.005 * wi * om) ** 2); base = om * om * Fu * M.g1 * h       # modal base accel factor per mode
    tq = np.array([X.tz(om, fi, zi) for fi in fiso]); con = base[:, None] * phi * tq[None, :]
    print('\n%.0f rpm: 1P %.2f Hz, unbalance force m e w^2 = 1e-6 x %.1f^2 = %.4f N per rotor; mount transmissibility x/y/z %.2f / %.2f / %.2f; total %.1f m/s2' % (
        rpm, om / 2 / math.pi, om, Fu, *tq, con.sum()))
    for i in np.argsort(-con.sum(axis=1))[:4]:
        print('  mode %2d %.2f Hz: g1 (rotor participation, 4 rotors) %.3f; struct dyn amp w^2 h = %.2f; base accel at FC post x/y/z %.3f / %.3f / %.3f m/s2 -> FC %.1f m/s2' % (
            i, M.f[i], M.g1[i], om * om * h[i], *(base[i] * phi[i]), con[i].sum()))
