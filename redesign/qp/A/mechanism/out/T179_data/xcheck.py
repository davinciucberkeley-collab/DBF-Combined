import sys, math
import numpy as np
sys.dont_write_bytecode = True
# analytic / numeric reference volumes of the repo dimensions (not the STEP facets). T-171.
# FIN-003-R seat-trimmed: ring r 9.1/8.1 about (x 8, y -3) z +-19 (own frame), plate disc r 12.3 x 0..2 about (y 0, z 0), fin bore r 8.1, rib cylinder r 12.5 for x<=0 (wing.py:1311-1318, 1366)
def fin003(hx=0.004, hy=0.004):
    xs = np.arange(-1.1 - 0.5, 17.1 + 0.5, hx) + hx / 2; ys = np.arange(-14, 14, hy) + hy / 2
    X, Y = np.meshgrid(xs, ys, indexing='ij'); tot = 0.0
    d2 = (X - 8) ** 2 + (Y + 3) ** 2
    ring = (d2 >= 8.1 ** 2) & (d2 <= 9.1 ** 2)
    zp = np.sqrt(np.maximum(12.3 ** 2 - Y ** 2, 0)); plate = (X >= 0) & (X <= 2) & (d2 >= 8.1 ** 2) & (zp > 0)
    L = np.where(ring, 19.0, np.where(plate, zp, 0.0))
    zr = np.sqrt(np.maximum(12.5 ** 2 - Y ** 2, 0)); rem = np.where(X <= 0, 2 * (L - np.minimum(L, zr)), 2 * L)
    return float(rem.sum() * hx * hy)
print('FIN-003-R+seat numeric exact', fin003())
print('FIN-003-R as constructed: repo voxel (wing.py:383) 4460.896 (pitch 0.2 mm)')
# FIN-009-R: two plates, notch circle r 12.5 for x >= RIB_X0 (70.5): see p3 in scratchpad; reproduced here
sys.path.insert(0, 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad')
sys.path.insert(0, 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/../../../fusion')
sys.path.insert(0, 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/../../..')
from amodel import wing as w
tot = 0.0
for sd in 'UL':
    L = np.array(w.plate_loop(sd)) * 1e3; n = len(L) // 2
    a, b = (L[:n], L[n:][::-1]) if sd == 'U' else (L[:n], L[n:][::-1])
    xs = np.linspace(58, 168, 22001); xm = (xs[1:] + xs[:-1]) / 2; dx = xs[1] - xs[0]
    # plate_loop: U = upper edge points then lower edge reversed; L = lower band: first n lower-offset points then the lower edge reversed
    z1 = np.interp(xm, a[:, 0], a[:, 1]); z2 = np.interp(xm, b[:, 0], b[:, 1])
    for x, za, zb in zip(xm, np.minimum(z1, z2), np.maximum(z1, z2)):
        if x >= 70.5:
            zs = np.linspace(za, zb, 41); h = np.where(np.abs(zs) < 12.5, np.sqrt(np.maximum(12.5 ** 2 - zs ** 2, 0)), 0.0)
            wid = 40 - 2 * np.trapezoid(h, zs) / (zb - za)
        else: wid = 40.0
        tot += wid * (zb - za) * dx
print('FIN-009-R numeric exact (notch r 12.5, x>=70.5)', tot)
