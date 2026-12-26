"""make_cut_files_a.py (T-302c, audit E3-3 / E3-13): 1:1 mm DXF files for the 0.5 mm carbon-plate parts and the
T2 nest, and true OpenCASCADE solids of the machined centre node CGE-006, the root fittings FIN-003 and the bulkheads FIN-005 (T-339).

    python -I redesign/qp/A/drawings/make_cut_files_a.py            (needs shapely, gmsh, PIL; exit 1 on a failed check)
    ... --solids                                                    (only the FIN-003 / FIN-005 solids; needs gmsh and Blender)

Geometry comes from the CAD build (stub backend): part bodies and cuts. Output: drawings/cut/ and
cad/step/parts/CGE-006-solid.step. CGE-006 also reads drawings/out/_work/CGE-006.stl (Blender exact boolean).
"""
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
QA = os.path.dirname(HERE)
RD = os.path.dirname(os.path.dirname(QA))
for p_ in (os.path.join(RD, 'fusion'), os.path.join(RD, 'manufacturing'), os.path.join(QA, 'cad')):
    sys.path.insert(0, p_)

import gmsh                                                   # noqa: E402
from PIL import Image, ImageDraw                              # noqa: E402
from shapely.affinity import rotate, translate                # noqa: E402
from shapely.geometry import Point, Polygon, box              # noqa: E402
from shapely.ops import unary_union                           # noqa: E402

import cad_source                                             # noqa: E402
import dxf                                                    # noqa: E402

BLENDER = os.environ.get('BLENDER', os.path.expanduser('~/tools/blender/blender-4.5.14-windows-x64/blender.exe'))

CUT = os.path.join(HERE, 'cut')
LAYOUT = os.path.join(QA, 'mechanism', 'out', 'T286_data', 'V4', 'nest_v4_layout_mm.json')
STEP = os.path.join(QA, 'cad', 'step', 'parts', 'CGE-006-solid.step')
STL = os.path.join(HERE, 'out', '_work', 'CGE-006.stl')
T = 0.5                                   # plate thickness, mm
SHEET_W, SHEET_H, GAP, EDGE = 300.0, 200.0, 1.6, 2.0
IDS = ['WNG-013-R', 'WNG-013-L', 'FIN-005-R', 'FIN-005-L', 'FIN-009-R', 'FIN-009-L', 'AVN-011', 'MEC-009-R', 'MEC-009-L']
FAILS = []


def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok:
        FAILS.append(msg)


def build_ctx():
    import build_all
    from backends.stub_backend import StubBackend
    ctx, _g, _r = build_all.build(StubBackend(), *build_all.roots(False, root=os.path.join(QA, 'cad', 'model')),
                                  log=lambda *a: None)
    return ctx


def mm(loop):
    return [(a * 1e3, b * 1e3) for a, b in loop]


def cyl(s):
    """revolve shape that is a plain cylinder -> (axis, start xyz mm, length mm, radius mm)"""
    pr = [(a * 1e3, r * 1e3) for a, r in s.profile]
    a0, a1 = min(a for a, _ in pr), max(a for a, _ in pr)
    st = [c * 1e3 for c in s.center]
    st['XYZ'.index(s.axis)] += a0
    return s.axis, st, a1 - a0, max(r for _, r in pr)


# ----------------------------------------------------------------------------- gmsh (reference areas and the solid)
def occ_prism(axis, offset, loop, depth):
    """loop in mm on the plane normal to axis (Y: (x, z); Z: (x, y)), extruded by depth. -> volume tag"""
    o = gmsh.model.occ
    xyz = {'Y': lambda a, b: (a, offset, b), 'Z': lambda a, b: (a, b, offset)}[axis]
    pts = [o.addPoint(*xyz(a, b)) for a, b in loop]
    lines = [o.addLine(pts[i - 1], pts[i]) for i in range(len(pts))]
    face = o.addPlaneSurface([o.addCurveLoop(lines)])
    d = (0, depth, 0) if axis == 'Y' else (0, 0, depth)
    return [t for dim, t in o.extrude([(2, face)], *d) if dim == 3][0]


def occ_shape(s):
    if s.kind == 'prism':
        assert len(s.loops) >= 1
        outer = occ_prism(s.axis, s.offset * 1e3, mm(s.loops[0]), s.depth * 1e3)
        if len(s.loops) == 1:
            return outer
        holes = [(3, occ_prism(s.axis, s.offset * 1e3, mm(l), s.depth * 1e3)) for l in s.loops[1:]]
        out, _ = gmsh.model.occ.cut([(3, outer)], holes)
        return out[0][1]
    axis, st, length, r = cyl(s)
    d = [0.0, 0.0, 0.0]
    d['XYZ'.index(axis)] = length
    return gmsh.model.occ.addCylinder(*st, *d, r)


def occ_solid(bodies, cuts):
    o = gmsh.model.occ
    tags = [(3, occ_shape(s)) for s in bodies]
    if len(tags) > 1:
        tags, _ = o.fuse(tags[:1], tags[1:])
    if cuts:
        tags, _ = o.cut(tags, [(3, occ_shape(s)) for s in cuts])
    o.synchronize()
    return tags


def occ_volume(bodies, cuts):
    gmsh.clear()
    return sum(gmsh.model.occ.getMass(3, t) for _, t in occ_solid(bodies, cuts))


# ----------------------------------------------------------------------------- flat parts
def hole_circle(u, v, r):
    return Polygon(dxf.circle(u, v, r, 72))


def flat_parts(ctx):
    """-> {part id: [(piece name, shapely polygon mm, CAD area mm2, [('circle', d) | ('slot', w, h)], note)]}"""
    out = {}
    for pid in IDS:
        c = ctx.components[pid]
        cuts = [(s, note or s.name or '', shop) for s, _m, note, shop in c.cuts]
        base = pid[:7]
        pieces = []
        if base in ('WNG-013', 'FIN-005'):
            used = [(s, n) for s, n, _ in cuts]          # incl. the FIN-005 trim bands under the FIN-009 plates
            for i, b in enumerate(c.shapes):
                nm = pid if base == 'WNG-013' else pid + (' inner' if i == 0 else ' outer')
                y0, y1 = sorted((b.offset * 1e3, (b.offset + b.depth) * 1e3))
                poly, holes, mine, bands = Polygon(mm(b.loops[0])), [], [], []
                for s, _n in used:
                    if s.kind == 'revolve':
                        axis, st, length, r = cyl(s)
                        assert axis == 'Y'
                        if st[1] >= y1 - 1e-6 or st[1] + length <= y0 + 1e-6:
                            continue
                        h = hole_circle(st[0], st[2], r)
                        holes.append(('circle', 2 * r))
                    elif s.axis == 'Y':                   # trim band (x, z), the FIN-009 plate section
                        lp = mm(s.loops[0])
                        d0, d1 = sorted((s.offset * 1e3, (s.offset + s.depth) * 1e3))
                        if d0 >= y1 - 1e-6 or d1 <= y0 + 1e-6:
                            continue
                        h = Polygon(lp)
                        bands.append(lp)
                    else:
                        lp = mm(s.loops[0])
                        ys = [p[1] for p in lp]
                        assert s.axis == 'Z'
                        if min(ys) >= y1 - 1e-6 or max(ys) <= y0 + 1e-6:
                            continue
                        xs = [p[0] for p in lp]
                        z = (s.offset * 1e3, (s.offset + s.depth) * 1e3)
                        h = box(min(xs), min(z), max(xs), max(z))
                        holes.append(('slot', max(xs) - min(xs), max(z) - min(z)))
                    poly = poly.difference(h)
                    mine.append(s)
                if bands:
                    # the two faceted outlines leave loose crumbs outside the band (detached in the CAD solid too): not cut
                    frags = sorted(getattr(poly, 'geoms', [poly]), key=lambda g: -g.area)
                    poly, crumbs = frags[0], [g.area for g in frags[1:]]
                    check(all(a < 0.1 for a in crumbs), '%s: one piece; %d loose crumbs left out, %.3f mm2 in all'
                          % (nm, len(crumbs), sum(crumbs)))
                    before = Polygon(mm(b.loops[0]))
                    removed = sum(before.intersection(Polygon(lp)).area for lp in bands)
                    # band length = mean of its two long edges (the loop is one edge out, the other back)
                    length = sum(sum(math.dist(lp[k], lp[k + 1]) for k in range(len(lp) - 1) if k != len(lp) // 2 - 1) / 2
                                 for lp in bands)
                    want = length * T
                    check(abs(removed - want) / want <= 0.02, '%s: trim removes %.2f mm2, band %.1f mm x 0.5 = %.2f mm2, diff %.2f %%'
                          % (nm, removed, length, want, (removed - want) / want * 100))
                    over = sum(poly.intersection(Polygon(lp)).area for lp in bands)
                    check(len(bands) == 2 and over < 1e-6, '%s: overlap with the two FIN-009 plate sections %.6f mm2' % (nm, over))
                pieces.append((nm, poly, occ_volume([b], mine) / T, holes, ''))
        elif base == 'MEC-009':
            for i, b in enumerate(c.shapes):
                poly = Polygon(mm(b.loops[0]))
                holes = []
                for lp in b.loops[1:]:
                    p = Polygon(mm(lp))
                    r = max(math.dist((p.centroid.x, p.centroid.y), q) for q in mm(lp))
                    poly = poly.difference(hole_circle(p.centroid.x, p.centroid.y, r))
                    holes.append(('circle', 2 * r))
                pieces.append(('%s %s' % (pid, 'a' if i == 0 else 'b'), poly, occ_volume([b], []) / T, holes, ''))
        elif base == 'AVN-011':
            caps = [s for s in c.shapes if s.axis == 'Z' and abs(s.depth * 1e3 - T) < 1e-6]
            webs = [s for s in c.shapes if s not in caps]
            poly = unary_union([Polygon(mm(s.loops[0])) for s in caps])
            holes, mine = [], []
            for s, _n, _sh in cuts:
                axis, st, _length, r = cyl(s)
                assert axis == 'Z'
                poly = poly.difference(hole_circle(st[0], st[1], r))
                holes.append(('circle', 2 * r))
                mine.append(s)
            pieces.append(('AVN-011 cap', poly, occ_volume(caps, mine) / T, holes, ''))
            for i, s in enumerate(webs):
                q = mm(s.loops[0])
                e = sorted(math.dist(q[k - 1], q[k]) for k in range(len(q)))
                length, depth = e[-1], s.depth * 1e3
                assert abs(e[0] - T) < 0.01
                pieces.append(('AVN-011 web%d' % (i + 1), box(0, 0, length, depth), occ_volume([s], []) / T, [], ''))
        else:                                  # FIN-009: curved plate, unrolled; area checked on the inner face
            notch = [s for s, n, _ in cuts if n.startswith('plate notch')]
            assert len(notch) == 1
            _axis, st, length, r = cyl(notch[0])
            for i, b in enumerate(c.shapes):
                lp = mm(b.loops[0])
                n = len(lp) // 2
                a, bb = lp[:n], lp[n:][::-1]
                if a[0][0] > a[-1][0]:
                    a, bb = a[::-1], bb[::-1]
                inner = a if sum(abs(z) for _, z in a) < sum(abs(z) for _, z in bb) else bb
                mid = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(a, bb)]
                s_ = [0.0]
                for k in range(1, n):
                    s_.append(s_[-1] + math.dist(mid[k - 1], mid[k]))
                width = abs(b.depth) * 1e3
                yc = min(b.offset, b.offset + b.depth) * 1e3 + width / 2
                rib_y = st[1]
                assert abs(yc - rib_y) < 1e-6
                # half width of the notch on the inner face (the wider side, so the cut clears the rib through 0.5 mm)
                pts = []
                for k in range(n - 1):
                    for j in range(20 if k < n - 2 else 21):
                        t = j / 20
                        x = inner[k][0] + t * (inner[k + 1][0] - inner[k][0])
                        z = inner[k][1] + t * (inner[k + 1][1] - inner[k][1])
                        if x >= st[0] - 1e-9 and r * r > z * z:
                            pts.append((s_[k] + t * (s_[k + 1] - s_[k]), math.sqrt(r * r - z * z)))
                poly = box(0, -width / 2, s_[-1], width / 2)
                if pts:
                    cutter = [(u, w) for u, w in pts] + [(u, -w) for u, w in reversed(pts)]
                    if pts[-1][0] > s_[-1] - 0.5:          # open notch: carry it past the aft edge
                        u, w = pts[-1]
                        cutter[len(pts):len(pts)] = [(u + 1, w), (u + 1, -w)]
                    poly = poly.difference(Polygon(cutter))
                # CAD reference: the inner face as a surface, minus the same cylinder solid
                gmsh.clear()
                o = gmsh.model.occ
                gp = [o.addPoint(x, st[1] - width / 2, z) for x, z in inner]
                ln = [(1, o.addLine(gp[k], gp[k + 1])) for k in range(n - 1)]
                face = [e for e in o.extrude(ln, 0, width, 0) if e[0] == 2]
                out_, _ = o.cut(face, [(3, occ_shape(notch[0]))])
                o.synchronize()
                area = sum(o.getMass(2, t) for d, t in out_ if d == 2)
                note = 'bent to the airfoil after cutting (chord-wise curve %.1f mm long, flat blank); notched round the rib' % s_[-1]
                pieces.append(('%s %s' % (pid, 'upper' if i == 0 else 'lower'), poly, area, [], note))
        out[pid] = pieces
    return out


def loops_of(poly):
    return [list(poly.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in poly.interiors]


def read_back(path):
    """CUT polylines of a DXF -> list of shapely polygons with holes; all must be closed."""
    polys, texts = dxf.read(path)
    cut = [(cl, pts) for layer, cl, pts in polys if layer == 'CUT']
    check(all(cl and len(pts) >= 3 for cl, pts in cut), '%s: %d CUT polylines, all closed' % (os.path.basename(path), len(cut)))
    rings = sorted((Polygon(p) for _c, p in cut), key=lambda p: -p.area)
    parts = []
    for r in rings:
        for q in parts:
            if q[0].contains(r):
                q[1].append(r)
                break
        else:
            parts.append((r, []))
    return [Polygon(o.exterior.coords, [h.exterior.coords for h in hs]) for o, hs in parts]


def hole_list(poly):
    out = []
    for i in poly.interiors:
        p = Polygon(i)
        x0, y0, x1, y1 = p.bounds
        d = 2 * max(math.dist((p.centroid.x, p.centroid.y), q) for q in i.coords)
        if len(i.coords) > 40:
            out.append(('circle', d))
        else:
            out.append(('slot', x1 - x0, y1 - y0))
    return sorted(out)


def same_holes(a, b):
    return len(a) == len(b) and all(x[0] == y[0] and all(abs(i - j) < 0.005 for i, j in zip(x[1:], y[1:]))
                                    for x, y in zip(sorted(a), sorted(b)))


def write_parts(parts):
    os.makedirs(CUT, exist_ok=True)
    for pid, pieces in parts.items():
        d = dxf.Drawing()
        x = 0.0
        for nm, poly, _a, _h, _n in pieces:
            x0, y0, x1, y1 = poly.bounds
            for lp in dxf.transform(loops_of(poly), dx=x, dy=0.0):
                d.poly(lp)
            d.text(x, -4.0, 2.5, nm)
            x += x1 - x0 + 5.0
        path = os.path.join(CUT, pid + '.dxf')
        d.write(path)
        back = sorted(read_back(path), key=lambda p: p.bounds[0])
        check(len(back) == len(pieces), '%s: %d pieces read back, %d in CAD' % (pid, len(back), len(pieces)))
        for (nm, _p, area, holes, note), q in zip(pieces, back):
            err = abs(q.area - area) / area * 100
            check(err <= 0.5, '%s: area %.1f mm2, CAD %.1f mm2, diff %.3f %%' % (nm, q.area, area, err))
            got = hole_list(q)
            check(same_holes(got, holes), '%s: holes %d, CAD %d %s' % (nm, len(got), len(holes),
                  ['%.3f dia' % h[1] if h[0] == 'circle' else 'slot %.1f x %.1f' % h[1:] for h in got]))
            if note:
                print('     note %s: %s' % (nm, note))


# ----------------------------------------------------------------------------- nest
def slot_type(name):
    """V4 layout name / my piece name -> type key"""
    if name.startswith('FIN-009'):
        return 'FIN-009' + ('U' if name.endswith(('U', 'upper')) else 'L')
    for k in ('WNG-013', 'FIN-005', 'cap', 'web', 'cheek'):
        if k in name:
            return k
    return 'cheek' if 'MEC-009' in name else name


def fit(piece, target):
    """rotate (15 deg steps) and move piece onto the V4 outline; -> (mismatch mm2, angle, polygon)"""
    tx = (target.bounds[0] + target.bounds[2]) / 2
    ty = (target.bounds[1] + target.bounds[3]) / 2
    best = None
    for ang in range(0, 360, 15):
        p = rotate(piece, ang, origin=(0, 0))
        b = p.bounds
        p = translate(p, tx - (b[0] + b[2]) / 2, ty - (b[1] + b[3]) / 2)
        sd = p.symmetric_difference(target).area
        if best is None or sd < best[0]:
            best = (sd, ang, p)
    return best


def nest(parts):
    with open(LAYOUT, encoding='utf-8') as f:
        slots = [(q['part'], Polygon(q['outline_mm'])) for q in json.load(f)]
    pieces = [(pc[0], pc[1], pc[2]) for v in parts.values() for pc in v]
    check(len(pieces) == 19 and len(slots) == 19, 'pieces %d, V4 slots %d (19 expected)' % (len(pieces), len(slots)))
    # best pairs first, within one type; web slots are matched by length
    pairs = sorted(((fit(p, s)[0], i, j) for i, (nm, p, _a) in enumerate(pieces)
                    for j, (sn, s) in enumerate(slots) if slot_type(nm) == slot_type(sn)))
    used_p, used_s, placed = set(), set(), []
    for _sd, i, j in pairs:
        if i in used_p or j in used_s:
            continue
        used_p.add(i)
        used_s.add(j)
        q = fit(pieces[i][1], slots[j][1])[2]
        x0, y0, x1, y1 = q.bounds       # V4 outlines are rounded to 0.01 mm: push back to the edge margin
        q = translate(q, max(0, EDGE - x0) - max(0, x1 - (SHEET_W - EDGE)), max(0, EDGE - y0) - max(0, y1 - (SHEET_H - EDGE)))
        placed.append((pieces[i][0], q, pieces[i][2]))
    check(len(placed) == 19, '%d pieces placed' % len(placed))
    d = dxf.Drawing()
    d.poly([(0, 0), (SHEET_W, 0), (SHEET_W, SHEET_H), (0, SHEET_H)], layer='NOTES')
    for nm, p, _a in placed:
        for lp in loops_of(p):
            d.poly(lp)
        c = p.representative_point()
        d.text(c.x - 0.6 * len(nm), c.y, 2.0, nm)
    path = os.path.join(CUT, 'T2-nest.dxf')
    d.write(path)
    back = read_back(path)
    check(len(back) == 19, 'nest: %d pieces read back' % len(back))
    sheet = box(0, 0, SHEET_W, SHEET_H)
    gap = min(back[i].distance(back[j]) for i in range(len(back)) for j in range(i))
    edge = min(min(p.bounds[0], p.bounds[1], SHEET_W - p.bounds[2], SHEET_H - p.bounds[3]) for p in back)
    overlap = sum(back[i].intersection(back[j]).area for i in range(len(back)) for j in range(i))
    check(all(sheet.contains(p) for p in back), 'nest: all pieces inside %.0f x %.0f mm' % (SHEET_W, SHEET_H))
    check(overlap < 1e-6, 'nest: overlap area %.6f mm2' % overlap)
    check(gap >= GAP, 'nest: smallest gap %.3f mm (need %.1f)' % (gap, GAP))
    check(edge >= EDGE - 1e-4, 'nest: smallest edge distance %.3f mm (need %.1f)' % (edge, EDGE))
    total = sum(a for _n, _p, a in placed)
    check(abs(sum(p.area for p in back) - total) / total <= 0.005, 'nest: total part area %.0f mm2, CAD %.0f mm2' % (sum(p.area for p in back), total))
    png(placed, gap, edge)
    return gap


def png(placed, gap, edge):
    k = 6
    im = Image.new('RGB', (int(SHEET_W * k) + 20, int(SHEET_H * k) + 50), 'white')
    g = ImageDraw.Draw(im)
    pt = lambda x, y: (10 + x * k, 10 + (SHEET_H - y) * k)
    g.rectangle([pt(0, SHEET_H), pt(SHEET_W, 0)], outline='black', width=2)
    for nm, p, _a in placed:
        g.polygon([pt(*q) for q in p.exterior.coords], fill=(190, 205, 230), outline='black')
        for i in p.interiors:
            g.polygon([pt(*q) for q in i.coords], fill='white', outline='red')
        c = p.representative_point()
        g.text(pt(c.x - 0.5 * len(nm), c.y), nm, fill='black')
    g.text((10, int(SHEET_H * k) + 22), 'T2 sheet 200 x 300 x 0.5 mm, 19 pieces, smallest gap %.2f mm, edge %.2f mm' % (gap, edge), fill='black')
    im.save(os.path.join(CUT, 'T2-nest.png'))


def readme(gap):
    text = """# Cut files, T2 carbon sheet (made by ../make_cut_files_a.py; do not edit by hand)

Units mm, scale 1:1, DXF R12. Layer CUT = cut lines. Layer NOTES = names and sheet frame, do not cut.
Material: 0.5 mm carbon plate (BOM T2), one 200 x 300 mm sheet.

| File | Pieces |
|---|---|
| WNG-013-R.dxf, WNG-013-L.dxf | 1 each, centre bulkheads |
| FIN-005-R.dxf, FIN-005-L.dxf | 2 each, fin node bulkheads |
| FIN-009-R.dxf, FIN-009-L.dxf | 2 each (upper, lower), flat blanks, bend to the airfoil |
| AVN-011.dxf | 5: carrier plate and 4 web strips |
| MEC-009-R.dxf, MEC-009-L.dxf | 2 each, horn cheeks |
| T2-nest.dxf, T2-nest.png | all 19 pieces on the sheet |

- Kerf 1.5 mm or less. The smallest gap in the nest is %.2f mm. Ask Jacobs.
- Weave direction is not considered.
- No TP-13 coupons fit on this sheet. They come from another laminate.
- MEC-009: the 1.067 mm hole is drilled through cheeks and horn core together (CAD part note). Too small to waterjet (EST).
- FIN-005: the 0.5 mm steps under the FIN-009 plates are cut in the DXF.
- Spar holes (12 mm) are cut in the DXF at CAD size. Do not drill them again; open them only if the measured spar needs it.
""" % gap
    with open(os.path.join(CUT, 'README.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


# ----------------------------------------------------------------------------- CGE-006
def stl_volume(path):
    with open(path, 'rb') as f:
        b = f.read()
    n = struct.unpack('<I', b[80:84])[0]
    assert len(b) == 84 + 50 * n
    v = 0.0
    for i in range(n):
        a, c, d = (struct.unpack_from('<3f', b, 96 + 50 * i + 12 * k) for k in range(3))
        v += (a[0] * (c[1] * d[2] - c[2] * d[1]) - a[1] * (c[0] * d[2] - c[2] * d[0]) + a[2] * (c[0] * d[1] - c[1] * d[0])) / 6
    return v


def centre_node(ctx):
    import a_model as m
    c = ctx.components['CGE-006']
    bodies = list(c.shapes)
    all_cuts = [s for s, _m, _n, _sh in c.cuts]
    shop_cuts = [s for s, _m, _n, sh in c.cuts if sh]
    v_shop = occ_volume(bodies, shop_cuts)
    gmsh.clear()
    tags = occ_solid(bodies, all_cuts)
    o = gmsh.model.occ
    o.removeAllDuplicates()
    o.synchronize()
    vols = gmsh.model.getEntities(3)
    check(len(vols) == 1, 'CGE-006: %d solid(s)' % len(vols))
    os.makedirs(os.path.dirname(STEP), exist_ok=True)
    gmsh.write(STEP)
    # read the STEP back and check what was written
    gmsh.clear()
    o.importShapes(STEP)
    o.synchronize()
    vols = gmsh.model.getEntities(3)
    faces = gmsh.model.getEntities(2)
    check(len(vols) == 1, 'CGE-006 STEP read back: %d solid(s), %d faces' % (len(vols), len(faces)))
    free = gmsh.model.getBoundary(faces, combined=True, oriented=False)
    gmsh.option.setNumber('Mesh.MeshSizeMax', 2.0)
    gmsh.option.setNumber('Mesh.MeshSizeFromCurvature', 24)
    gmsh.model.mesh.generate(2)
    count = {}
    for t in faces:
        types, _ids, nodes = gmsh.model.mesh.getElements(2, t[1])
        for ty, nd in zip(types, nodes):
            assert ty == 2
            for i in range(0, len(nd), 3):
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    key = tuple(sorted((int(nd[i + a]), int(nd[i + b]))))
                    count[key] = count.get(key, 0) + 1
    bad = sum(1 for n in count.values() if n != 2)
    check(bad == 0, 'CGE-006: closed (surface mesh edges not shared by two triangles: %d; free face edges %d)' % (bad, len(free)))
    vol = o.getMass(3, vols[0][1])
    cad = c.mass_g / 2.70 * 1000
    vox = m.cn_volume_m3(0.0001) * 1e9
    check(abs(vol - cad) / cad <= 0.005, 'CGE-006: volume %.1f mm3, CAD mass %.1f g / 2.70 = %.1f mm3, diff %.3f %%' % (vol, c.mass_g, cad, (vol - cad) / cad * 100))
    print('     voxel sum at 0.1 mm (wing.cn_volume_m3, no I2C hole): %.1f mm3' % vox)
    ex = stl_volume(STL)
    check(abs(v_shop - ex) / ex <= 0.005, 'CGE-006: same build with shop cuts only %.1f mm3, Blender exact boolean %.1f mm3, diff %.3f %%' % (v_shop, ex, (v_shop - ex) / ex * 100))
    bb = gmsh.model.getBoundingBox(3, vols[0][1])
    want = (20.0, -59.8, -12.05, 120.0, 59.8, 8.05)          # from the CAD shapes: flanges x, sleeve y, boss and flanges z
    err = max(abs(a - b) for a, b in zip(bb, want))
    check(err <= 0.02, 'CGE-006: bounding box %s, largest error %.5f mm' % ([round(v, 3) for v in bb], err))
    dia = []
    for d, t in faces:
        if gmsh.model.getType(d, t) == 'Cylinder':
            lo, hi = gmsh.model.getParametrizationBounds(d, t)
            k = gmsh.model.getCurvature(d, t, [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2])[0]
            dia.append(float(round(2 / k, 3)))
    want_d = {round(2 * cyl(s)[3], 3) for s in bodies + all_cuts if s.kind == 'revolve'}
    check(set(dia) == want_d, 'CGE-006: true cylinder faces, diameters %s mm, CAD %s' % (sorted(dia), sorted(want_d)))


# ----------------------------------------------------------------------------- true solids of shop-made parts (T-339)
SOLIDS = ['FIN-003-R', 'FIN-003-L', 'FIN-005-R', 'FIN-005-L']     # open in the faceted STEP export; machined (FIN-003) or waterjet (FIN-005)


def placed(s, M):
    """One CAD shape (cylinder, plain ring or prism) as a gmsh solid in the aircraft frame, mm."""
    o = gmsh.model.occ
    if s.kind == 'revolve':
        ax = {round(a, 9) for a, _ in s.profile}
        rad = {round(r, 9) for _, r in s.profile}
        assert len(s.profile) == 4 and len(ax) == 2 and len(rad) == 2, 'not a cylinder or plain ring: %s' % s.name
        axis, st, length, r = cyl(s)
        d = [0.0, 0.0, 0.0]
        d['XYZ'.index(axis)] = length
        tag = o.addCylinder(*st, *d, r)
        r_in = min(rad) * 1e3
        if r_in > 1e-6:
            out, _ = o.cut([(3, tag)], [(3, o.addCylinder(*st, *d, r_in))])
            assert len(out) == 1
            tag = out[0][1]
    else:
        tag = occ_shape(s)
    o.affineTransform([(3, tag)], [M[i][j] * (1e3 if j == 3 else 1) for i in range(3) for j in range(4)])
    return (3, tag)


def closed_edges():
    """Number of surface mesh edges not shared by exactly two triangles (0 = closed)."""
    gmsh.option.setNumber('Mesh.MeshSizeMax', 2.0)
    gmsh.option.setNumber('Mesh.MeshSizeFromCurvature', 96)
    gmsh.model.mesh.generate(2)
    count = {}
    for _d, t in gmsh.model.getEntities(2):
        types, _ids, nodes = gmsh.model.mesh.getElements(2, t)
        for ty, nd in zip(types, nodes):
            assert ty == 2
            for i in range(0, len(nd), 3):
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    key = tuple(sorted((int(nd[i + a]), int(nd[i + b]))))
                    count[key] = count.get(key, 0) + 1
    return sum(1 for n in count.values() if n != 2)


def shop_only(pid):
    """FIN-003 is machined: only its shop cuts. Its other two cuts are the space of the neighbour tubes and would remove the plug.
    FIN-005 is waterjet cut: every cut (spar hole, edge trim), as in its DXF."""
    return pid.startswith('FIN-003')


def mesh_volume():
    """Volume (mm3) of the solids from a tetrahedron mesh on the surface mesh closed_edges() made."""
    gmsh.model.mesh.generate(3)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    at = dict(zip(tags.tolist(), xyz.reshape(-1, 3)))
    total = 0.0
    nodes = gmsh.model.mesh.getElementsByType(4)[1].tolist()
    for i in range(0, len(nodes), 4):
        p, q, r, t = (at[n] for n in nodes[i:i + 4])
        u, v, w = q - p, r - p, t - p
        total += abs(u[0] * (v[1] * w[2] - v[2] * w[1]) - u[1] * (v[0] * w[2] - v[2] * w[0]) + u[2] * (v[0] * w[1] - v[1] * w[0])) / 6
    return float(total)


def blender_reference(ctx):
    """{part: (volume mm3, bbox mm)} of the CAD solid with the same cuts, from ref_volumes_blender.py (exact boolean, own code path)."""
    jobs = []
    for pid in SOLIDS:
        c = ctx.components[pid]
        jobs.append(dict(family='print', members=[pid], member_jobs=[], matrix=c.matrix(),
                         bodies=[cad_source.shape_to_json(s) for s in c.shapes],
                         gate_cuts=[[cad_source.shape_to_json(s), M] for s, M in c.world_cuts(shop_only=shop_only(pid))]))
    with tempfile.TemporaryDirectory() as d:
        j, v, b = (os.path.join(d, n) for n in ('jobs.json', 'vol.json', 'box.json'))
        with open(j, 'w', encoding='utf-8') as fh:
            json.dump(jobs, fh)
        subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-P', os.path.join(HERE, 'ref_volumes_blender.py'),
                        '--', j, v, b], check=True, capture_output=True,
                       env=dict(os.environ, REF_SEG='192'))   # 192 segments per circle: the default 48 reads 1 mm tube walls 0.8 % low
        vol, box_ = json.load(open(v)), json.load(open(b))
    return {p: (vol[p], box_[p]) for p in SOLIDS}


def shop_solids(ctx):
    ref = blender_reference(ctx)
    o = gmsh.model.occ
    for pid in SOLIDS:
        c = ctx.components[pid]
        path = os.path.join(os.path.dirname(STEP), pid + '-solid.step')
        gmsh.clear()
        tags = [placed(s, c.matrix()) for s in c.shapes]
        if len(tags) > 1:
            tags, _ = o.fuse(tags[:1], tags[1:])
        cuts = [placed(s, M if M is not None else c.matrix()) for s, M, _n, sh in c.cuts if sh or not shop_only(pid)]
        if cuts:
            tags, _ = o.cut(tags, cuts)
        o.synchronize()
        crumbs = [(d, t) for d, t in gmsh.model.getEntities(3) if o.getMass(d, t) < 0.1]   # loose slivers of the faceted outlines, < 0.1 mm3
        if crumbs:
            o.remove(crumbs, recursive=True)
            o.synchronize()
        n = len(gmsh.model.getEntities(3))
        gmsh.write(path)
        gmsh.clear()
        o.importShapes(path)
        o.synchronize()
        vols = gmsh.model.getEntities(3)
        want_n = 2 if pid.startswith('FIN-005') else 1                        # FIN-005 = two separate 0.5 mm plates
        check(len(vols) == n == want_n, '%s: STEP read back %d solid(s), expected %d (%d loose slivers left out)' % (pid, len(vols), want_n, len(crumbs)))
        bad = closed_edges()                                    # meshes the surfaces
        vol = mesh_volume()     # not o.getMass: OCC's own integral read 0.7 % high on the FIN-003 intersecting bores
        xyz = gmsh.model.mesh.getNodes()[1].reshape(-1, 3)      # box from surface nodes: OCC's own box is loose on trimmed cylinders
        bb = [float(x) for x in xyz.min(axis=0)] + [float(x) for x in xyz.max(axis=0)]
        check(bad == 0, '%s: closed (mesh edges not shared by two triangles: %d)' % (pid, bad))
        rv, rb = ref[pid]
        check(abs(vol - rv) / rv <= 0.005, '%s: volume %.2f mm3, CAD solid %.2f mm3, diff %.3f %%' % (pid, vol, rv, (vol - rv) / rv * 100))
        if shop_only(pid):                                                    # second reference: the CAD mass (drawn volume, voxel sum)
            drawn = c.mass_g / 2.70 * 1000
            check(abs(vol - drawn) / drawn <= 0.005, '%s: volume %.2f mm3, CAD mass %.2f g / 2.70 = %.1f mm3, diff %.3f %%' % (pid, vol, c.mass_g, drawn, (vol - drawn) / drawn * 100))
        err = max(abs(a - b) for a, b in zip(bb, rb))
        check(err <= 0.05, '%s: bounding box %s, largest difference from the CAD solid %.4f mm' % (pid, [round(x, 3) for x in bb], err))


def main():
    gmsh.initialize()
    gmsh.option.setNumber('General.Verbosity', 1)
    ctx = build_ctx()
    if '--solids' not in sys.argv:          # --solids: only the true solids of SOLIDS, cut files untouched
        parts = flat_parts(ctx)
        write_parts(parts)
        readme(nest(parts))
        centre_node(ctx)
    shop_solids(ctx)
    gmsh.finalize()
    print('%d check(s) failed' % len(FAILS))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
