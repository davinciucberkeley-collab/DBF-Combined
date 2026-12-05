"""T-135 (N-M2): motor cup CGE-003 mass at the T-077 print basis (class, perimeters, top / bottom, infill) and solid (100 %), by the T-077 voxel method
(imports t077_mass_audit.py unchanged; writes NOTHING).  python -I t135_cup_mass.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
T77 = os.path.join(HERE, '..', 'T077_data'); sys.path.insert(0, T77); sys.argv = [sys.argv[0], '0.25']
import t077_mass_audit as A
b, m, np = A.b, A.m, A.np
ctx, _, res = b.build_all.build(b.StubBackend(), b.MODEL, os.path.join(b.MODEL, 'modules.txt'), log=lambda *a: None)
for pid in ('CGE-003-UR', 'CGE-003-LL'):
    c = ctx.components[pid]; S, lo = A.solid_grid(c, A.H)
    occ = [np.ptp(np.where(S.any(axis=tuple(q for q in range(3) if q != a)))[0]) + 1 for a in range(3)]
    az = int(np.argmin(occ)); cls = A.klass(pid); nS, nShell, nCore = A.shell_model(S, A.H, cls, az); B = A.BASIS[cls]
    v = nS * A.H ** 3 * 1e9
    print('%s class %s basis %s: voxel volume %.0f mm3 (h %.2f mm); basis mass %.2f g; solid %.2f g; shell share %.2f' % (
        pid, cls, B, v, A.H * 1e3, (nShell + B['infill'] * nCore) * A.H ** 3 * 1e6 * A.RHO, nS * A.H ** 3 * 1e6 * A.RHO, nShell / max(nS, 1)), flush=True)
