import json, math, os, sys
import numpy as np
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'):
    sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
HERE = os.path.dirname(os.path.abspath(__file__)); mm = 1e3
S = {}; dims = {}
XS = list(c.XS); xs_mm = np.array(XS) * mm
xa, xb = w.RIB_X0 * mm, w.RIBF_X1 * mm   # 70.5, 176.25
R = w.RIBF_R * mm; r0 = w.RIB_OD / 2 * mm + 0.2
fp = lambda L: ','.join('[%.4f,%.4f]' % (a, b) for a, b in L)
th0 = math.asin(0.0005 / w.RIBF_R)
up = [(R * math.cos(th0 + (math.pi - 2 * th0) * k / 24), R * math.sin(th0 + (math.pi - 2 * th0) * k / 24)) for k in range(25)]

def surf(side):
    return c.zu if side == 'U' else c.zl

def trim_poly(side):
    sel = [i for i, q in enumerate(xs_mm) if xa - 1.0 < q < xb + 1.0]
    i0, i1 = max(sel[0] - 1, 0), min(sel[-1] + 1, len(XS) - 1)
    f = surf(side)
    pts = [[round(xs_mm[i] - xa, 4), round(f(XS[i]) * mm, 4)] for i in range(i0, i1 + 1)]
    zb = -20.0 if side == 'U' else 20.0
    return pts + [[pts[-1][0], zb], [pts[0][0], zb]], (i0, i1)

def poly_area(P):
    return abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) / 2)

def clip(P, zt, above):
    out = []
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        ia, ib = (a[1] >= zt) == above, (b[1] >= zt) == above
        q = None
        if ia != ib:
            t = (zt - a[1]) / (b[1] - a[1]); q = (a[0] + t * (b[0] - a[0]), zt)
        if ib:
            if not ia: out.append(q)
            out.append(b)
        elif ia:
            out.append(q)
    return out

Vr = {}
for pid, sgn, side, seatline in (('FIN-006', 1, 'U', 1376), ('FIN-010', -1, 'L', 1370)):
    prof = [(a, sgn * b) for a, b in up]
    tp, idx = trim_poly(side); dims[pid + '_trim'] = tp; dims[pid + '_trim_idx'] = idx
    src = (f"// {pid}-R/-L rib fairing (XPS), native incl. the seat trim. Blister: half-round R {R:.4f} mm (RIBF_R wing.py:897), 25 arc points from th0=asin(0.5/R) (wing.py:1325-1326), x {xa:.2f}..{xb:.2f} (RIB_X0 wing.py:120, RIBF_X1 wing.py:898), groove r {r0:.2f} (wing.py:1328/1332).\n"
           f"// Seat trim: ctx.seat('{pid}-R','WNG-011') (wing.py:{seatline}); fusionkit.py:773 subtracts filled(skin shell) = solid of core_loop() (wing.py:176-179, skin y +-400), i.e. over x {xa:.0f}..{xb:.0f} the airfoil polyline through the 33 cosine stations XS (common.py:165; zu/zl = k9.surface_z of COORDS, common.py:158-163). Trim polygon = those station points (x - {xa:.2f}, z) in mm on front_plane (x, z), cut symmetric in y.\n"
           f"// Own origin: rib axis y=0, start face x=0 (world x = native x + {xa:.2f}), z = world z. L and R identical about the own origin.\n"
           f"sketch s(right_plane) {{ const p = polygon([{fp(prof)}]); }}\n"
           f"const body = new Extrude(s, {xb-xa:.3f}, {{ operation: \"new\", direction: \"forward\" }});\n"
           f"sketch g(right_plane) {{ const c = circle(0, 0, {r0:.2f}); }}\n"
           f"const cut1 = new Extrude(g, 215.500, {{ operation: \"cut\", direction: \"symmetric\", target: body }});\n"
           f"sketch t(front_plane) {{ const q = polygon([{fp(tp)}]); }}\n"
           f"const cut2 = new Extrude(t, 100, {{ operation: \"cut\", direction: \"symmetric\", target: cut1 }});\n")
    for s in 'RL':
        S[f'{pid}-{s}'] = src
    # volume reference: independent integration (polygon clipped per slice, groove circle by strip sum), repo dimensions, not the STEP
    tot = 0.0; dx = 0.25
    for x in np.arange(xa + dx / 2, xb, dx):
        zt = float(np.interp(x / mm, XS, [surf(side)(q) for q in XS])) * mm
        P = clip(prof, zt, sgn > 0)
        if len(P) < 3: continue
        A = poly_area(P)
        tz = np.arange(-r0, r0, 0.01) + 0.005
        half = np.sqrt(np.maximum(r0 ** 2 - tz ** 2, 0))
        sel = ((tz >= zt) if sgn > 0 else (tz <= zt)) & (sgn * tz >= 0.5)
        A -= float((2 * half[sel]).sum() * 0.01)
        tot += A * dx
    Vr[pid] = tot
dims['vol_ref_mm3'] = Vr

# ---- WNG-013
bl = [(a * mm, b * mm) for a, b in w.bulkhead_loop()]
zg1 = e.servo_zc(e.SRV_XD) * mm
dims.update(spar_x=w.SPAR_X * mm, spar_r=w.SPAR_OD / 2 * mm, servo_x=e.SRV_XD * mm, servo_zc=zg1, i2c_x=w.CN_I2C[0] * mm, i2c_z=w.CN_I2C[1] * mm, i2c_d=w.CN_I2C_D * mm, fnb_t=w.FNB_T * mm, cn_y=w.CN_Y * mm, bulkhead_loop_mm=bl)
base = ('// WNG-013-%s centre bulkhead 0.5 mm CF sheet (BOM T2): outline = bulkhead_loop() = core_loop offset inward by SKIN_N*SKIN_T+0.02 mm (wing.py:317-320; SKIN_N 3 wing.py:123, SKIN_T 0.054 mm wing.py:185), %d points; thickness FNB_T 0.5 mm (wing.py:125), inboard face |y| CN_Y 60.0 (wing.py:129).\n'
        '// Own origin: sketch on front_plane (x, z = world x, z), forward extrude = -y, native y -0.5..0 (STEP R is y 60.0..60.5, L is -60.5..-60.0; compared by extent).\n'
        '// Spar hole: ctx.seat(WNG-013, WNG-002) wing.py:1284; spar tube along Y at (SPAR_X 60, z 0), r SPAR_OD/2 = 6 (wing.py:1168, common.py:39); filled = bore-less cylinder.\n')

def wng(side):
    s = base % (side, len(bl))
    s += f"sketch s(front_plane) {{ const p = polygon([{fp(bl)}]); }}\nconst body = new Extrude(s, 0.5, {{ operation: \"new\", direction: \"forward\" }});\n"
    s += f"sketch h(front_plane) {{ const c = circle({w.SPAR_X*mm:.4f}, 0, {w.SPAR_OD/2*mm:.4f}); }}\nconst cut1 = new Extrude(h, 5, {{ operation: \"cut\", direction: \"symmetric\", target: body }});\n"
    if side == 'R':
        s += (f"// Servo-lead slot (R only): electrical.py:1866: box x SRV_XD +-3.0 (SRV_XD = 64, electrical.py:273), z servo_zc(SRV_XD) +-1.6 (servo_zc = max(zu-3 mm, 7.3 mm), electrical.py:419-420) = {zg1:.4f}; through the thickness.\n"
              f"sketch k(front_plane) {{ const r = rect({e.SRV_XD*mm-3:.4f}, {zg1-1.6:.4f}, 6, 3.2); }}\nconst cut2 = new Extrude(k, 5, {{ operation: \"cut\", direction: \"symmetric\", target: cut1 }});\n")
    else:
        s += (f"// I2C hole (L only): electrical.py:1891-1892 cut_cylinder Y at (I2C_X, I2C_ZD), diameter CN_I2C_D 4 mm (wing.py:135); I2C_X 109.5 (electrical.py:815), I2C_ZD = zu(I2C_X) - 6.5 mm (electrical.py:816) = {w.CN_I2C[1]*mm:.4f}.\n"
              f"sketch k(front_plane) {{ const c2 = circle({w.CN_I2C[0]*mm:.4f}, {w.CN_I2C[1]*mm:.4f}, {w.CN_I2C_D*mm/2:.4f}); }}\nconst cut2 = new Extrude(k, 5, {{ operation: \"cut\", direction: \"symmetric\", target: cut1 }});\n")
    return s

A0 = poly_area(bl); Ah = math.pi * (w.SPAR_OD / 2 * mm) ** 2
dims['wng_V_ref'] = dict(R=(A0 - Ah - 6 * 3.2) * 0.5, L=(A0 - Ah - math.pi * (w.CN_I2C_D * mm / 2) ** 2) * 0.5, A0=A0)
S['WNG-013-R'] = wng('R'); S['WNG-013-L'] = wng('L')
os.makedirs(HERE + '/native', exist_ok=True)
for k, v in S.items():
    open(f'{HERE}/native/{k}.cadl.txt', 'w').write(v)
json.dump(S, open(HERE + '/build_in.json', 'w'), indent=1)
json.dump(dims, open(HERE + '/dims.json', 'w'), indent=1)
print(Vr, dims['wng_V_ref'], zg1, dims['i2c_z'], len(bl), dims['FIN-006_trim_idx'], dims['FIN-010_trim_idx'], xs_mm[-1], 'XL', c.XL * mm)
