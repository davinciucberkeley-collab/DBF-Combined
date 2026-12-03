"""T-115 / D-272: printed-part mass of the changed parts by the T-077 method (imports t077_mass_audit.py unchanged; writes NOTHING; prints id and computed g).
Run: python -I t115_printed_mass.py CGE-003 HRN-004 ...   (id prefixes)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
T77 = os.path.join(HERE, '..', 'T077_data'); sys.path.insert(0, T77); sys.argv = [sys.argv[0], '0.25'] + sys.argv[1:]
import t077_mass_audit as A
b, m, np = A.b, A.m, A.np
ctx, _, res = b.build_all.build(b.StubBackend(), b.MODEL, os.path.join(b.MODEL, 'modules.txt'), log=lambda *a: None)
for pid, p in m.PARTS.items():
    if not ('PETG' in p['material'] and 'lead' not in p['material']): continue
    if not any(pid.startswith(o) for o in sys.argv[2:]): continue
    c = ctx.components[pid]; S, lo = A.solid_grid(c, A.H)
    occ = [np.ptp(np.where(S.any(axis=tuple(q for q in range(3) if q != a)))[0]) + 1 for a in range(3)]
    az = int(np.argmin(occ)); cls = A.klass(pid); nS, nShell, nCore = A.shell_model(S, A.H, cls, az)
    B = A.BASIS[cls]; g = (nShell + B['infill'] * nCore) * A.H ** 3 * 1e6 * A.RHO
    print(f"{pid:12s} listed {p['mass_g']:6.2f} computed {g:6.2f}  cls {cls}", flush=True)
