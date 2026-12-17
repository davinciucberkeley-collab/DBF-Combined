# T-181 B.1 reference: residual of simple stand-ins for the hub trim, in OCC (no DaVinci). Hub frame mm.
import os; sys_path0 = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, sys_path0); sys.dont_write_bytecode = True
from occ_common import *
def conduit(st):
    cd = e.CD[st]; po, x0o, x1o = cd['run_o']; pi_, x0i, x1i = cd['run_i']
    outs = [prism_x(po, x0o, x1o), box(*cd['cor_o']), box(*cd['col_o'])]
    o, _ = occ.fuse([(3, outs[0])], [(3, q) for q in outs[1:]]); occ.synchronize()
    sy = 1 if cd.get('y1', 1) >= 0 else -1; yr = sorted((sy * 0.0136, sy * 0.0400))
    ins = [prism_x(pi_, x0i, x1i), box(*cd['cor_i']), box(*cd['col_i']), box((c.HUB[0] + 0.024 - 0.0012, yr[0], 0.003), (c.HUB[0] + 0.024, yr[1], 0.011))]
    cond, _ = occ.cut(o, [(3, q) for q in ins]); occ.synchronize()
    return cond
def rect_prism(T, a=7.0, L=32.0):
    """|x-xa|<=a, |t|<=a, |s|<=L : tilted rectangle in y-z extruded along x (one native right_plane sketch, symmetric about the tube x)."""
    ph = math.radians(c.TUBE_PHI[T]); u = (math.cos(ph), math.sin(ph)); t = (-math.sin(ph), math.cos(ph))
    pts = [(s * u[0] + tt * t[0], s * u[1] + tt * t[1]) for s, tt in ((-L, -a), (L, -a), (L, a), (-L, a))]
    xa = c.TUBE_X[T] * MM - HUBX
    P = [occ.addPoint(xa - a, y, z) for y, z in pts]
    ln = [occ.addLine(P[k], P[(k + 1) % 4]) for k in range(4)]
    sf = occ.addPlaneSurface([occ.addCurveLoop(ln)])
    return [t_ for d, t_ in occ.extrude([(2, sf)], 2 * a, 0, 0) if d == 3][0]
def octa(T, a=7.0, L=32.0):
    r = rect_prism(T, a, L)
    # second square turned 45 deg about the tube axis
    ph = math.radians(c.TUBE_PHI[T]); xa = c.TUBE_X[T] * MM - HUBX
    r2 = rect_prism(T, a, L); occ.rotate([(3, r2)], xa, 0, 0, 0, math.cos(ph), math.sin(ph), math.pi / 4)
    o, _ = occ.intersect([(3, r)], [(3, r2)]); occ.synchronize()
    return o[0][1]
out = {}
for st in e.ST:
    T = e.CD[st]['T']; cond = conduit(st); v0 = V(tags(cond))
    for nm, mk in (('true hub outer (fillets, block)', lambda: copy(vol)), ('octagonal sleeve only, sharp (apothem 7.0, s +-32)', lambda: octa(T)), ('square sleeve stand-in (rect prism, apothem 7.0 x 7.0)', lambda: rect_prism(T))):
        cc = occ.copy(cond); g = mk()
        r, _ = occ.cut(cc, [(3, g)], removeObject=True, removeTool=True); occ.synchronize()
        v = V(tags(r)); out.setdefault(st, {})[nm] = v
        print('%s  %-55s V %.3f  removed %.3f  vs STEP %.3f: %+.3f (%+.3f %%)' % (st, nm, v, v0 - v, STEP[st], v - STEP[st], 100 * (v - STEP[st]) / STEP[st]))
json.dump(out, open('a3_standin.json', 'w'), indent=1)
