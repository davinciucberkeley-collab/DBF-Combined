import sys, math
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'): sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
mm = 1e3
def area(L): return 0.5 * sum(L[i][0] * L[(i + 1) % len(L)][1] - L[(i + 1) % len(L)][0] * L[i][1] for i in range(len(L)))
print('FC_SOFT', e.FC_SOFT, 'COV_Y', e.COV_Y*mm, 'COV_T', e.COV_T*mm, 'AN_YI', e.AN_YI*mm, 'AV_DX', e.AV_DX)
cl = [e.cov_loops()]; print('cov_loops', len(cl[0]), area(cl[0])*1e6)
print('side', len(e.cov_side_loop()), area(e.cov_side_loop())*1e6)
al = [e.an_loops()]; print('an_loops', len(al[0]), area(al[0])*1e6)
print('an_side', len(e.an_side_loop()), area(e.an_side_loop())*1e6)
ns = e.cov_side_loops_neg(); print('neg', len(ns), [len(l) for l in ns], [area(l)*1e6 for l in ns])
print('AN_XE', e.AN_XE*mm)
print('GPS slot z', e.zu(0.0575+e.AV_DX)*mm-3, 19.8, 'bat', e.zu(0.1160+e.AV_DX)*mm-3)
print('cov roof min z', min(p[1] for l in cl for p in l)*mm, 'max', max(p[1] for l in cl for p in l)*mm)
print('side min z', min(p[1] for p in e.cov_side_loop())*mm)
print('annex x range', min(p[0] for l in al for p in l)*mm, max(p[0] for l in al for p in l)*mm)
# roof lower-z check over slot x ranges
import numpy as np
L = e.cov_loops()
for xc, hw in ((0.0575+e.AV_DX, 0.0038), (0.1160+e.AV_DX, 0.0041)):
    zs = []
    for i in range(len(L)):
        (x0, z0), (x1, z1) = L[i], L[(i+1) % len(L)]
        for t in np.linspace(0, 1, 400):
            x = x0 + t*(x1-x0)
            if xc-hw <= x <= xc+hw: zs.append(z0 + t*(z1-z0))
    zs = np.array(zs)*mm
    print('slot x', xc*mm, 'roof polygon z range in slot x-range', zs.min(), zs.max(), '(slot top 19.8)')
