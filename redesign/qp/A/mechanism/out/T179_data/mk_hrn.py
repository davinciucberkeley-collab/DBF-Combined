import json, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mk179 as M
from mk179 import e, mm, Q
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
NL = chr(10)
SEP = '--sep' in sys.argv

def pts(coords):
    return '[' + ','.join('[%.4f,%.4f]' % (x * mm, y * mm) for x, y in list(coords)[:-1]) + ']'

def poly_txt(poly, nm):
    s = 'const %so = polygon(%s);' % (nm, pts(poly.exterior.coords))
    for j, r in enumerate(poly.interiors):
        s += ' const %si%d = polygon(%s);' % (nm, j, pts(r.coords))
    return s

def hrn(st):
    cd = e.CD[st]; po, x0o, x1o = cd['run_o']; pi_, x0i, x1i = cd['run_i']
    outs = [(Polygon(po), x0o, x1o)]; ins = [(Polygon(pi_), x0i, x1i)]
    for k, L in (('cor_o', outs), ('col_o', outs), ('cor_i', ins), ('col_i', ins)):
        b = cd[k]; L.append((sbox(b[0][1], b[0][2], b[1][1], b[1][2]), b[0][0], b[1][0]))
    sy = 1 if cd.get('y1', 1) >= 0 else -1; yr = sorted((sy * 0.0136, sy * 0.0400))
    ins.append((sbox(yr[0], 0.003, yr[1], 0.011), e.HUB[0] + 0.024 - 0.0012, e.HUB[0] + 0.024))
    xs = sorted({x for _, a, b in outs + ins for x in (a, b)})
    t = ('// HRN-004-%s hub conduit AS CONSTRUCTED (electrical.py:582-590, CD[%r] electrical.py:474), native frame = repo frame (x negative: direction reverse).' % (st, st)
         + ' NOT trimmed by the seats with CGE-001 / CGE-002-%s / CGE-009-%s (electrical.py:591-597).' % (cd['T'], st)
         + ' x-slabs: 2-D section (union of outer parts minus union of inner parts) per x interval, each added [0,|x_lo|] then cut back [0,|x_hi|], processed from the most negative x.' + NL)
    n = 0; last = None; V = 0.0
    for a, b in reversed(list(zip(xs[:-1], xs[1:]))):
        m = (a + b) / 2
        O = unary_union([p for p, x0, x1 in outs if x0 <= m <= x1] or [Polygon()])
        I = unary_union([p for p, x0, x1 in ins if x0 <= m <= x1] or [Polygon()])
        R = O.difference(I)
        if R.is_empty or R.area < 1e-12: continue
        V += R.area * (b - a)
        for g in (R.geoms if hasattr(R, 'geoms') else [R]):
            if g.is_empty or g.geom_type != 'Polygon': continue
            n += 1
            tg = ', target: %s' % last if (last and not SEP) else ''
            op = 'new' if (SEP or not last) else 'add'
            t += 'sketch s%d(right_plane) { %s }' % (n, poly_txt(g, 'p')) + NL
            t += 'const b%d = new Extrude(s%d, %.4f, { operation: "%s", direction: "reverse"%s });' % (n, n, -a * mm, op, tg) + NL
            last = 'b%d' % n
            if abs(b) > 1e-9:
                n += 1
                t += 'sketch s%d(right_plane) { %s }' % (n, poly_txt(g, 'q')) + NL
                t += 'const b%d = new Extrude(s%d, %.4f, { operation: "cut", direction: "reverse", target: %s });' % (n, n, -b * mm, last) + NL
                last = 'b%d' % n
    return t, V * 1e9

if __name__ == '__main__':
    sel = [a for a in sys.argv[1:] if a[0] != '-'] or list(e.ST)
    out = {}
    for st in sel:
        t, v = hrn(st); out['HRN-004-' + st] = t
        open('%s/native/HRN-004-%s.cadl.txt' % (HERE, st), 'w').write(t)
        print(st, 'numeric untrimmed', v, 'extrudes', t.count('new Extrude'))
    json.dump(out, open(HERE + '/build_in2.json', 'w'), indent=1)
