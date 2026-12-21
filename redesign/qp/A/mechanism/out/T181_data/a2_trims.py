# T-181 A.2: HRN-004 as-built volume and volume after each seat trim (gmsh OCC in memory, read-only on the repo). Frame: hub frame mm (CAD x - HUB_X).
import sys, math, inspect, json, textwrap
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'): sys.path.insert(0, p)
import numpy as np, gmsh
from amodel import wing as w, common as c, electrical as e, hub_body as hb
MM = 1e3
HUBX = c.HUB[0] * MM
STEP = {'UR': 825.496, 'UL': 607.050, 'LR': 779.415, 'LL': 997.894}
src = inspect.getsource(hb._build)
i = src.index('# --- surface mesh')
src = src[:i].rstrip(' ') + '        return vol' + chr(10) + '    finally:' + chr(10) + '        pass' + chr(10)
ns = {}
exec('import math, numpy as np, gmsh' + chr(10) + src, ns)
ns['_b'] = ns['_build']
vol = ns['_b'](hb.cad_params())      # gmsh left initialised; vol = OCC tag of the filleted hub outer body (hub frame, mm)
occ = gmsh.model.occ
def V(tags): return sum(occ.getMass(3, t) for t in tags)
def tags(l): return [t for d, t in l if d == 3]
hubV = occ.getMass(3, vol)
print('hub outer OCC volume', hubV)

def box(lo, hi):   # CAD metres -> hub mm
    l = [lo[0] * MM - HUBX, lo[1] * MM, lo[2] * MM]; h = [hi[0] * MM - HUBX, hi[1] * MM, hi[2] * MM]
    return occ.addBox(l[0], l[1], l[2], h[0] - l[0], h[1] - l[1], h[2] - l[2])
def prism_x(poly, x0, x1):
    pts = [occ.addPoint(x0 * MM - HUBX, y * MM, z * MM) for y, z in poly]
    ln = [occ.addLine(pts[k], pts[(k + 1) % len(pts)]) for k in range(len(pts))]
    s = occ.addPlaneSurface([occ.addCurveLoop(ln)])
    out = occ.extrude([(2, s)], (x1 - x0) * MM, 0, 0)
    return [t for d, t in out if d == 3][0]
def cyl(x, s0, s1, r, phi):
    ph = math.radians(phi); u = (0, math.cos(ph), math.sin(ph))
    return occ.addCylinder(x * MM - HUBX, s0 * MM * u[1], s0 * MM * u[2], 0, (s1 - s0) * MM * u[1], (s1 - s0) * MM * u[2], r * MM)
def copy(t):
    o = occ.copy([(3, t)]); return o[0][1]

res = {}
for st in e.ST:
    cd = e.CD[st]; T = cd['T']
    po, x0o, x1o = cd['run_o']; pi_, x0i, x1i = cd['run_i']
    outs = [prism_x(po, x0o, x1o), box(*cd['cor_o']), box(*cd['col_o'])]
    o, _ = occ.fuse([(3, outs[0])], [(3, q) for q in outs[1:]]); occ.synchronize()
    cond = o
    sy = 1 if cd.get('y1', 1) >= 0 else -1; yr = sorted((sy * 0.0136, sy * 0.0400))
    ins = [prism_x(pi_, x0i, x1i), box(*cd['cor_i']), box(*cd['col_i']), box((c.HUB[0] + 0.024 - 0.0012, yr[0], 0.003), (c.HUB[0] + 0.024, yr[1], 0.011))]
    cond, _ = occ.cut(cond, [(3, q) for q in ins]); occ.synchronize()
    v0 = V(tags(cond)); steps = [('as constructed', v0)]
    c0 = occ.copy([cond[0]])[0][1]; rem, _ = occ.intersect([(3, c0)], [(3, occ.copy([(3, vol)])[0][1])], removeObject=True, removeTool=True); occ.synchronize()
    print('== removed piece', st, 'bodies', len(tags(rem)), 'vol %.3f' % V(tags(rem)))
    for t in tags(rem):
        print('  bbox hub-mm', [round(x, 3) for x in occ.getBoundingBox(3, t)])
        for d, f in gmsh.model.getBoundary([(3, t)], combined=False, oriented=False):
            print('    face', abs(f), gmsh.model.getType(2, abs(f)), 'area %.3f' % occ.getMass(2, abs(f)), [round(x, 2) for x in occ.getBoundingBox(2, abs(f))])
    print('  conduit bbox', [round(x, 3) for x in occ.getBoundingBox(3, cond[0][1])])
    # trims in electrical.py order; hub shapes: outer body, then tray pad flange
    guests = [('CGE-001 hub outer body (OCC, fillets)', [(3, copy(vol))]),
              ('CGE-001 hub tray pad flange box', [(3, box(*w.HUB_PAD))]),
              ('CGE-002-%s arm tube, solid cylinder r %.1f' % (T, w.TUBE_RO * MM), [(3, cyl(w.TUBE_X[T] if hasattr(w, 'TUBE_X') else c.TUBE_X[T], -w.TUBE_HL, w.TUBE_HL, w.TUBE_RO, c.TUBE_PHI[T]))]),
              ('CGE-009-%s doubler, solid cylinder r %.1f' % (st, w.DBL_RO * MM), [(3, cyl(c.TUBE_X[T], (w.DBL_S0 if c.STN_S[st] > 0 else -w.DBL_S1) if hasattr(c, 'STN_S') else (w.DBL_S0 if w.STN_S[st] > 0 else -w.DBL_S1), ((w.DBL_S0 if w.STN_S[st] > 0 else -w.DBL_S1) + (w.DBL_S1 - w.DBL_S0)), w.DBL_RO, c.TUBE_PHI[T]))])]
    for nm, g in guests:
        out, _ = occ.cut(cond, g, removeObject=True, removeTool=False); occ.synchronize()
        cond = out
        steps.append((nm, V(tags(cond))))
    nb = len(tags(cond))
    res[st] = dict(steps=steps, bodies=nb, step=STEP[st])
    prev = None
    print('==', st, 'bodies after trims', nb)
    for nm, v in steps:
        print('  %-48s V %10.3f  removed %8.3f' % (nm, v, 0 if prev is None else prev - v)); prev = v
    print('  final vs STEP %.3f: diff %.3f (%.3f %%)' % (STEP[st], prev - STEP[st], 100 * (prev - STEP[st]) / STEP[st]))
json.dump(res, open('a2_trims.json', 'w'), indent=1)
