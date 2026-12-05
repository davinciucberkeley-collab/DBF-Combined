"""T-133 1b: fast tie-stiffness scan (forced response only, no GM), fin13 Sorbothane mount (K0), zeta 0.5 %.  python -I t133_tiescan.py (A_FC_SOFT=0)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_tie as T, t133_diag as D
S = T.S; base = S.mod_all
cases = [('lower', 'petg', 'rigid+rot', 'hi'), ('nominal', 'petg', 'rigid+rot', 'kd'), ('nominal', 'al6061', 'pad stiff', 'hi'), ('nominal', 'al6061', 'rigid+rot', 'hi')]
var = [('none', None)] + [('ky %.0e' % k, (k, 0.0)) for k in (3e5, 1e6, 3e6, 1e7)] + [('kyz %.0e' % k, (k, k)) for k in (3e5, 1e6, 3e6, 1e7)] + [('kz %.0e' % k, (0.0, k)) for k in (1e6, 1e7)] + [('kxyz 1e7', (1e7, 1e7, 1e7))] + [('HJx3', 'hj')]
out = []
for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
    for nm, v in var:
        S.mod_all = base if v is None else (X := T.X.chain(base, T.hubj(3.0))) if v == 'hj' else T.X.chain(base, T.tie(v[0], v[1], v[2] if len(v) > 2 else 0.0))
        row = []
        for c in cases:
            d = D.diag(*c, x, quiet=True); m = d['modes'][0]
            row.append('%.1f@%.0f [%.1f Hz %.0f%%]' % (d['sweep'], d['rpm'], m['f_mode'], 100*m['share']))
        S.mod_all = base
        print(pos, nm, ' | '.join(row), flush=True); out.append((pos, nm, row))
json.dump(out, open('tiescan.json', 'w'), indent=1)
