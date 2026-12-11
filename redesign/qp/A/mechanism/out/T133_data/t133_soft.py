"""T-133 1c D (sizing only, no strength cases): scale the bending stiffness (EIy, EIz) of every 'bridge' group element (bridge tube + V struts) by f;
report the family-B mode (largest hub-z mode 70-130 Hz) and the K0 / G1 sweep on the two governing family-B cases at the flying stop.  python -I t133_soft.py (A_FC_SOFT=0)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_geo_cands as GC, t133_diag as D
S = GC.S; X = GC.X; base = S.mod_all


def soft(f):
    def mod(F, kind): F.el = [(a, b, EA, EIy*f, EIz*f, GJ, r, v, g) if g == 'bridge' else (a, b, EA, EIy, EIz, GJ, r, v, g) for (a, b, EA, EIy, EIz, GJ, r, v, g) in F.el]
    return mod


for f in (1.0, 0.7, 0.5, 0.35, 0.25, 0.15):
    S.mod_all = X.chain(base, soft(f)); row = []
    for c in (('nominal', 'al6061', 'pad stiff', 'hi'), ('nominal', 'al6061', 'rigid+rot', 'hi'), ('lower', 'petg', 'rigid+rot', 'kd')):
        cd = dict(cfg=S._cf[:1], mod=S.mod_all, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=S.X_FLY))
        F, res = X.solve2(c[3], c[0], c[1], D.pname(c[2]), cd); ih = 6*F._idx['hub']+2
        cand = [(abs(r[2][ih]), r[0]) for r in res if 60 < r[0] < 135]; fb = max(cand)[1]
        k0 = D.diag(*c, S.X_FLY, quiet=True)['sweep']; g1 = D.diag(*c, S.X_FLY, fw=GC.GEOS['G1 dx120 phi35'], zi=0.14, quiet=True)['sweep']
        row.append('%s: B %.1f Hz, K0 %.1f, G1 z0.14 %.1f' % ('/'.join(c), fb, k0, g1))
    S.mod_all = base
    print('bridge+strut EI x%.2f | %s' % (f, ' | '.join(row)), flush=True)
