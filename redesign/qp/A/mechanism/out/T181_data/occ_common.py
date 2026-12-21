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

