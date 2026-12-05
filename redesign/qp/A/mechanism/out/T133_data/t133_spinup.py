"""T-133 1c (information only): FC acceleration below the sweep (spin-up, 600-6,000 rpm), same formula as forced12 (1P + 2P, structural zeta 0.5 %),
per-axis SDOF mount transmissibility at the mount's own resonance.  python -I t133_spinup.py <geo key> <zeta> [<geo key> <zeta> ...]   (A_FC_SOFT=0)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import t133_geo_cands as GC, t133_diag as D
import t089_fvib as FV
S = GC.S; X = GC.X
RRS = np.arange(600.0, 6000.0 + 1, 25.0)
CASES = [('lower', 'petg', 'rigid+rot', 'hi'), ('nominal', 'al6061', 'pad stiff', 'hi'), ('nominal', 'petg', 'rigid+rot', 'kd'), ('nominal', 'al6061', 'pad nom', 'nom')]


def spin(f, zi, case, x, z=0.005):
    cd = dict(cfg=S._cf[:1], mod=S.mod_all, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=x))
    F, res = X.solve2(case[3], case[0], case[1], D.pname(case[2]), cd)
    M = FV.Modal(F, res); idx = F._idx; V = np.array([r[2] for r in res]); wi = 2*math.pi*M.f
    phi = np.array([[abs(v[6*idx['s+0.075']+q]) for q in range(3)] for v in V]); fiso = (f['x'], f['y'], f['z'])
    best = (0, 0)
    for rpm in RRS:
        om = rpm/60*2*math.pi; thr = FV.thrust_static(rpm); a = np.zeros(3)
        for mult, fm, g in ((1, FV.UUN*om**2, M.g1), (2, 0.05*thr, M.g2)):
            w = mult*om; h = 1.0/np.sqrt((wi*wi-w*w)**2+(2*z*wi*w)**2); c = w*w*fm*g*h
            tq = np.array([X.tz(w, fi, zi) for fi in fiso]); a += (c[:, None]*phi*tq[None, :]).sum(axis=0)
        if a.sum() > best[0]: best = (a.sum(), rpm)
    return best


if __name__ == '__main__':
    args = sys.argv[1:]
    for i in range(0, len(args), 2):
        key, zi = args[i].replace('_', ' '), float(args[i+1]); f = GC.GEOS[key]
        for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
            r = [spin(f, zi, c, x) for c in CASES]
            print('%s zeta %.3f %s: peak below 6,000 rpm %s' % (key, zi, pos, ' | '.join('%s %.2f m/s2 @ %.0f rpm' % ('/'.join(c), a, rp) for c, (a, rp) in zip(CASES, r))), flush=True)
