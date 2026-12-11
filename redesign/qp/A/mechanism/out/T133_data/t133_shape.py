"""T-133 1b: spar-node amplitude of the governing mode (FC-candidate nodes), python -I t133_shape.py (A_FC_SOFT=0)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_tie as T, t133_diag as D
S = T.S; X = T.X; base = S.mod_all
for lab, case, fm, mod in (('B fly', ('nominal', 'al6061', 'pad stiff', 'hi'), 100.5, base), ('A fly tie kyz1e6', ('nominal', 'petg', 'rigid+rot', 'kd'), 183.0, X.chain(base, T.tie(1e6, 1e6)))):
    cd = dict(cfg=S._cf[:1], mod=mod, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=S.X_FLY))
    F, res = X.solve2(case[3], case[0], case[1], D.pname(case[2]), cd); idx = F._idx
    j = min(range(len(res)), key=lambda i: abs(res[i][0]-fm)); v = res[j][2]
    print(lab, 'mode %.1f Hz' % res[j][0])
    for n in sorted([n for n in F.n if n.startswith('s') and '>' not in n], key=lambda n: F.n[n][1]):
        if F.n[n][1] >= -1e-9: print('   %s xyz %s  sum %.3f' % (n, np.round(v[6*idx[n]:6*idx[n]+3], 3), np.abs(v[6*idx[n]:6*idx[n]+3]).sum()))
