# T-181 B.1: HRN-004 slabs as disjoint native bodies (T-179 method) WITH the hub octagonal sleeve taken out of each slab's 2-D section.
# Octagon (apothem a = SLV_R = 7.0 mm, tube axis x = TUBE_X[T], tilt TUBE_PHI[T], s in +-SLV_L 32 mm): at fixed x, |t| <= min(a, a*sqrt2 - |x - xa|), |s| <= 32 -> a rotated rectangle in y-z, per slab at the slab mid x (midpoint staircase on the 45 deg chamfer).
import json, math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mk179 as M
from mk179 import e, c, w, mm
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from shapely import affinity
NL = chr(10)
FUSE = os.environ.get('FUSE') == '1'; DELTA = float(os.environ.get('DELTA', '0')) / 1000; BIGCUT = os.environ.get('BIGCUT') == '1'; BIG = sbox(-0.06, -0.06, 0.06, 0.06)   # cut-back tool: plain rectangle covering the whole conduit section, so no tool face coincides with a wall face (T-181 B.2)
A_ = w.SLV_R; L_ = w.SLV_L
def pts(coords): return '[' + ','.join('[%.4f,%.4f]' % (x * mm, y * mm) for x, y in list(coords)[:-1]) + ']'
def poly_txt(poly, nm):
    s = 'const %so = polygon(%s);' % (nm, pts(poly.exterior.coords))
    for j, r in enumerate(poly.interiors): s += ' const %si%d = polygon(%s);' % (nm, j, pts(r.coords))
    return s
def hubrect(T, xm):
    xa = c.TUBE_X[T]; dx = abs(xm - xa)
    if dx >= A_: return None
    b = min(A_, A_ * math.sqrt(2) - dx)
    ph = math.radians(c.TUBE_PHI[T]); u = (math.cos(ph), math.sin(ph)); t = (-math.sin(ph), math.cos(ph))
    return Polygon([(s * u[0] + tt * t[0], s * u[1] + tt * t[1]) for s, tt in ((-L_, -b), (L_, -b), (L_, b), (-L_, b))])
def hrn(st, nsub=8, trim=True):
    cd = e.CD[st]; T = cd['T']; xa = c.TUBE_X[T]
    po, x0o, x1o = cd['run_o']; pi_, x0i, x1i = cd['run_i']
    outs = [(Polygon(po), x0o, x1o)]; ins = [(Polygon(pi_), x0i, x1i)]
    for k, Lq in (('cor_o', outs), ('col_o', outs), ('cor_i', ins), ('col_i', ins)):
        b = cd[k]; Lq.append((sbox(b[0][1], b[0][2], b[1][1], b[1][2]), b[0][0], b[1][0]))
    sy = 1 if cd.get('y1', 1) >= 0 else -1; yr = sorted((sy * 0.0136, sy * 0.0400))
    ins.append((sbox(yr[0], 0.003, yr[1], 0.011), c.HUB[0] + 0.024 - 0.0012, c.HUB[0] + 0.024))
    xs = {x for _, a, b in outs + ins for x in (a, b)}
    if trim:
        lo, hi = min(xs), max(xs)
        for sgn in (-1, 1):                       # octagon breakpoints and chamfer sub-slabs inside the conduit x range
            k0 = A_ * (math.sqrt(2) - 1)
            for i in range(nsub + 1):
                xs.add(xa + sgn * (k0 + (A_ - k0) * i / nsub))
            xs.add(xa)
        xs = {x for x in xs if min(a for _, a, _ in outs) - 1e-9 <= x <= max(b for _, _, b in outs) + 1e-9}
    xs = sorted(xs)
    t = ('// HRN-004-%s hub conduit: as constructed MINUS the CGE-001 octagonal sleeve (apothem %.1f, tilt %.2f deg, x axis %.4f), disjoint slab bodies (T-179 method). Repo frame (x negative: direction reverse).' % (st, A_ * mm, c.TUBE_PHI[T], xa) + NL)
    n = 0; V = 0.0; Vh = 0.0; last = None; prevR = None
    for a, b in reversed(list(zip(xs[:-1], xs[1:]))):
        m = (a + b) / 2
        O = unary_union([p for p, x0, x1 in outs if x0 <= m <= x1] or [Polygon()])
        I = unary_union([p for p, x0, x1 in ins if x0 <= m <= x1] or [Polygon()])
        R = O.difference(I); R0 = R
        if trim:
            H = hubrect(T, m)
            if H is not None: R = R.difference(H)
        Vh += (R0.area - R.area) * (b - a)
        if R.is_empty or R.area < 1e-12: continue
        V += R.area * (b - a)
        if FUSE and prevR is not None: V += DELTA * max(0.0, R.difference(prevR).area)
        prevR = R
        for g in (R.geoms if hasattr(R, 'geoms') else [R]):
            if g.is_empty or g.geom_type != 'Polygon' or g.area < 1e-12: continue
            n += 1
            t += 'sketch s%d(right_plane) { %s }' % (n, poly_txt(g, 'p')) + NL
            tg = ', target: b%d' % last if (FUSE and last) else ''
            t += 'const b%d = new Extrude(s%d, %.4f, { operation: "%s", direction: "reverse"%s });' % (n, n, -a * mm + (DELTA * mm if (FUSE and last) else 0.0), 'add' if (FUSE and last) else 'new', tg) + NL
            n += 1
            t += 'sketch s%d(right_plane) { %s }' % (n, poly_txt(BIG if BIGCUT else g, 'q')) + NL
            t += 'const b%d = new Extrude(s%d, %.4f, { operation: "cut", direction: "reverse", target: b%d });' % (n, n, -b * mm, n - 1) + NL
            last = n
    return t, V * 1e9, Vh * 1e9
if __name__ == '__main__':
    nsub = int(os.environ.get('NSUB', '8')); sel = [a for a in sys.argv[1:] if a[0] != '-'] or list(e.ST)
    out = {}
    for st in sel:
        t, v, vh = hrn(st, nsub); out['HRN-004-' + st] = t
        open('%s/native/HRN-004-%s.trim%d%s.cadl.txt' % (HERE, st, nsub, ('FB' if BIGCUT else 'F') if FUSE else ''), 'w').write(t)
        print(st, 'numeric slab-trimmed V', round(v, 3), 'trim removed', round(vh, 3), 'bodies', t.count('operation: "new"'))
    json.dump(out, open('%s/build_in%s.json' % (HERE, 2 if FUSE else 1), 'w'), indent=1)
