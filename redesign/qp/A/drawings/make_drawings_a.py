"""make_drawings_a.py - engineering drawings of every part the team makes for concept A, generated from the CAD.

    python -B redesign/qp/A/drawings/make_drawings_a.py            # all stages
    python -B redesign/qp/A/drawings/make_drawings_a.py --compose  # sheets only (re-uses the Blender renders)

Stage 1 (this file, stub backend, seconds): runs the concept A build (qp/A/cad/model, the same modules as build_a.py /
check.py / the GLB export), picks the made parts (make_or_buy 'make', not lumps or mass proxies), groups identical and
mirror-image parts onto one sheet, and writes out/_work/jobs.json: every body and every shop cut of each part, plus a
feature table in the part's own design frame (component-local axes, mm).
Stage 2 (render_drawings_blender.py, inside Blender): meshes each part exactly as the shop STL (manufacturing/blender_mesh.py:
bodies united, shop cuts subtracted), moves it into its design frame, writes the STL (printed parts) and renders four
orthographic line views (hidden edges dashed) with their mm-per-pixel mapping.
Stage 3 (compose()): one PDF sheet per drawing (views, overall dimensions, feature table, notes, title block), the combined
out/DRAWINGS-A.pdf and the index out/DRAWINGS-A.md.

Dimensions are the CAD's; values the CAD marks EST stay EST on the sheet (feature names carry the CAD wording).
"""
import argparse
import json
import math
import os
import shutil
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
QA = os.path.dirname(HERE)
REDESIGN = os.path.dirname(os.path.dirname(QA))
ROOT = os.path.dirname(REDESIGN)
MODEL = os.path.join(QA, 'cad', 'model')
OUT = os.path.join(HERE, 'out')
WORK = os.path.join(OUT, '_work')
for _p in (os.path.join(REDESIGN, 'fusion'), os.path.join(REDESIGN, 'interfaces'), os.path.join(REDESIGN, 'manufacturing'), os.path.join(QA, 'cad')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
BLENDER = os.environ.get('BLENDER', r'C:/Users/dillo/tools/blender/blender-4.5.14-windows-x64/blender.exe')

TRIM_NOTE = 'bulkhead tops / bottoms trimmed under the in-plane plates'
STRIP_NOTE = 'cove strip pocket under the skin'
NEIGHBOUR_TAG = '[neighbour part space: not a cut size]'
DXF_PARTS = {fn[:-4] for fn in os.listdir(os.path.join(HERE, 'cut')) if fn.endswith('.dxf')} if os.path.isdir(os.path.join(HERE, 'cut')) else set()     # plates cut from drawings/cut
# Print files that may differ in volume within one base id: (group of a file id, reason). Files in the same group must still match.
PRINT_DIFF = {
    'HRN-004': (lambda pid: pid, 'four different conduits: arm tubes A and B sit at different x (common.TUBE_X), upper and lower bundle lanes differ (common.RW_YU / RW_YL)'),
    'WNG-008': (lambda pid: pid[-1], 'upper (xU) and lower (xL) caps are different parts: boss_loop(sd) follows the upper or lower surface (amodel/wing.py)'),
}
PRINT_TOL = 0.005
SKIP = {'HRD-001', 'HRN-001'}                     # lumps (hardware, harness remainder): no single shape to draw
FAMILY = {'PETG (printed)': 'print', 'CFRP tube': 'tube', 'CFRP rod': 'tube'}


def family(mat):
    if mat and 'lead' in mat.lower():
        return 'other'                         # lead strip + holder (WNG-007): cut, not a single print
    if mat in FAMILY:
        return FAMILY[mat]
    m = (mat or '').lower()
    if 'petg' in m or 'print' in m or 'onyx' in m:
        return 'print'
    if 'foam' in m or 'xps' in m or 'eva' in m:
        return 'foam'
    return 'other'


def base_id(pid):
    p = pid.split('-')
    return '-'.join(p[:2]) if len(p) > 2 else pid


def stl_volume(path):
    with open(path, 'rb') as fh:
        b = fh.read()
    v = 0.0
    for i in range(struct.unpack_from('<I', b, 80)[0]):
        d = struct.unpack_from('<12f', b, 84 + 50 * i)
        a, c, e = d[3:6], d[6:9], d[9:12]
        v += a[0] * (c[1] * e[2] - c[2] * e[1]) - a[1] * (c[0] * e[2] - c[2] * e[0]) + a[2] * (c[0] * e[1] - c[1] * e[0])
    return v / 6


def check_print_volumes(stl_dir):
    """Mirrored / same-part print files of one base id have equal volume within PRINT_TOL. Returns the list of failures."""
    groups = {}
    for fn in sorted(os.listdir(stl_dir)):
        pid = fn[:-4]
        if not fn.endswith('.stl') or pid.endswith('-carriers'):      # carrier sets are a different object from the part
            continue
        b = base_id(pid)
        key = (b, PRINT_DIFF[b][0](pid) if b in PRINT_DIFF else '')
        groups.setdefault(key, {})[pid] = stl_volume(os.path.join(stl_dir, fn))
    bad = []
    for (b, _k), v in sorted(groups.items()):
        if max(v.values()) - min(v.values()) > PRINT_TOL * max(v.values()):
            bad.append('%s: %s' % (b, ', '.join('%s %.1f mm3' % kv for kv in v.items())))
    for line in bad:
        print('PRINT VOLUME FAIL ' + line)
    if not bad:
        print('print volume check: %d files, pass' % sum(len(v) for v in groups.values()))
    return bad


def check_print_files(work, stl_dir):
    """Every drawing has its mesh, every printed part has its print file, and each print file is within PRINT_TOL of the collision
    gate's solid of that part (work/ref_volumes.json, ref_volumes_blender.py). Returns the list of failures."""
    with open(os.path.join(work, 'jobs.json'), encoding='utf-8') as fh:
        bad = ['%s: no mesh from stage 2' % j['id'] for j in json.load(fh) if not os.path.exists(os.path.join(work, j['id'] + '.json'))]
    with open(os.path.join(work, 'ref_volumes.json'), encoding='utf-8') as fh:
        ref = json.load(fh)
    for pid, want in sorted(ref.items()):
        path = os.path.join(stl_dir, pid + '.stl')
        if not os.path.exists(path):
            bad.append('%s: print file missing' % pid)
        elif abs(stl_volume(path) - want) > PRINT_TOL * want:
            bad.append('%s: print file %.1f mm3, CAD solid %.1f mm3' % (pid, stl_volume(path), want))
    for line in bad:
        print('PRINT FILE FAIL ' + line)
    if not bad:
        print('print files against the CAD solid: %d, pass' % len(ref))
    return bad


# ----------------------------------------------------------------------------- geometry helpers (pure python)
def inv(M):
    R = [r[:3] for r in M[:3]]
    t = [M[i][3] for i in range(3)]
    Rt = [[R[j][i] for j in range(3)] for i in range(3)]
    ti = [-sum(Rt[i][k] * t[k] for k in range(3)) for i in range(3)]
    return [Rt[0] + [ti[0]], Rt[1] + [ti[1]], Rt[2] + [ti[2]], [0, 0, 0, 1]]


def mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def app(M, p):
    return tuple(M[i][0] * p[0] + M[i][1] * p[1] + M[i][2] * p[2] + M[i][3] for i in range(3))


def appv(M, v):
    return tuple(M[i][0] * v[0] + M[i][1] * v[1] + M[i][2] * v[2] for i in range(3))


AX = {'X': (1.0, 0.0, 0.0), 'Y': (0.0, 1.0, 0.0), 'Z': (0.0, 0.0, 1.0)}


def _inside(x, y, poly):
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def radii(profile):
    """Revolve profile [(a, r), ...] in m -> (outer r, inner r, note). Each radius is that of the longest constant-radius section of
    that surface; what the profile does past the ends of that section (mouth radius, cone, floor) and any other step go in the note."""
    p = [(float(a), float(r)) for a, r in profile]
    n, eps = len(p), 1e-7
    seg = {'out': {}, 'in': {}}                       # side -> {r: [total length, longest edge length, its index]}
    for i in range(n):
        (a0, r0), (a1, r1) = p[i], p[(i + 1) % n]
        if abs(r0 - r1) > eps or abs(a1 - a0) <= eps or r0 <= eps:
            continue
        side = 'in' if _inside((a0 + a1) / 2, r0 + 1e-6, p) else 'out'
        e = seg[side].setdefault(round(r0, 6), [0.0, 0.0, i])
        e[0] += abs(a1 - a0)
        if abs(a1 - a0) > e[1]:
            e[1], e[2] = abs(a1 - a0), i
    rs = [r for _a, r in p]
    res, notes = {}, []
    bore = min(rs) > eps                              # a surface of revolution with a hole through it
    plain = not bore or (seg['out'] and seg['in'])     # a bore with a pure cone on one surface gets no note (the name says it)
    for side in ('out', 'in'):
        if not seg[side]:
            res[side] = max(rs) if side == 'out' else (min(rs) if bore else 0.0)
            continue
        main = max(seg[side], key=lambda r: (round(seg[side][r][0], 6), r))
        res[side] = main
        if side == 'in' and not bore:                  # a recess in a solid (screw socket), not a bore
            res[side] = 0.0
            continue
        if not plain:
            continue
        i = seg[side][main][2]
        seen = {main}
        for j, step in (((i + 1) % n, 1), (i, -1)):            # walk past each end of the main section
            walk, k = [p[j]], (j + step) % n
            while p[k][1] > eps and abs(p[k][0] - walk[-1][0]) > eps and len(walk) < n:
                walk.append(p[k])
                k = (k + step) % n
            ext = max((r for _a, r in walk), key=lambda r: abs(r - main))
            dr = abs(ext - main)
            if dr < 5e-6:
                continue
            seen.add(round(ext, 6))
            da = abs(next(a for a, r in walk if abs(r - ext) < eps) - walk[0][0])
            between = [r for _a, r in walk if eps < abs(r - main) < dr - eps]
            where = 'at the mouth' if ext > main else 'at one end'
            if len(between) >= 2 and abs(da - dr) < 2e-5:
                notes.append('R %.1f %s' % (dr * 1e3, where))
            else:
                notes.append('%.1f x %.0f deg %s, to dia %.2f' % (dr * 1e3, math.degrees(math.atan2(dr, da)), where, 2e3 * ext))
        for r in sorted(seg[side]):
            if r not in seen:
                notes.append('also dia %.2f x %.1f long' % (2e3 * r, seg[side][r][0] * 1e3))
    return res['out'], res['in'], '; '.join(notes)


def feature(s, M):
    """One CAD shape -> a feature record in the part frame (M: shape frame -> part frame), mm."""
    pts = [app(M, p) for p in s.points()]
    lo = [min(p[i] for p in pts) * 1e3 for i in range(3)]
    hi = [max(p[i] for p in pts) * 1e3 for i in range(3)]
    f = dict(name=s.name or '(unnamed)', kind=s.kind, lo=[round(v, 2) for v in lo], hi=[round(v, 2) for v in hi])
    if s.kind == 'revolve':
        a = [p[0] for p in s.profile]
        ro, ri, note = radii(s.profile)
        ax = appv(M, AX[s.axis] if isinstance(s.axis, str) else s.axis)
        c = app(M, s.center)
        f.update(d_out=round(2e3 * ro, 2), d_in=round(2e3 * ri, 2), note=note,
                 length=round(1e3 * (max(a) - min(a)), 2),
                 start=[round(1e3 * (c[i] + ax[i] * min(a)), 2) for i in range(3)], axis=[round(v, 4) for v in ax])
    elif s.kind == 'prism':
        f.update(depth=round(abs(s.depth) * 1e3, 2), axis=s.axis)
    return f


def describe(f, at=None):
    if f.get('text'):
        return f['text']
    return _describe(f, at) + (' (%s)' % f['note'] if f.get('note') else '')


def _describe(f, at=None):
    """Size and position text; at = every instance of a merged pattern."""
    at = at or [f]
    if f['kind'] == 'revolve':
        ax = f['axis']
        k = max(range(3), key=lambda i: abs(ax[i]))
        if abs(ax[k]) > 0.9999:                       # axis-aligned: span along the axis + centre in the other two
            o = [i for i in range(3) if i != k]
            d = 'dia %.2f' % f['d_out'] + (' / %.2f bore' % f['d_in'] if f['d_in'] else '')
            spans = sorted({(g['lo'][k], g['hi'][k]) for g in at})
            span = '; '.join('%s %.1f..%.1f' % ('xyz'[k], a, b) for a, b in spans[:3]) + (' ...' if len(spans) > 3 else '')
            cs = ', '.join('(%s %.1f, %s %.1f)' % ('xyz'[o[0]], (g['lo'][o[0]] + g['hi'][o[0]]) / 2, 'xyz'[o[1]], (g['lo'][o[1]] + g['hi'][o[1]]) / 2) for g in at)
            return '%s along %s, %s; centre %s' % (d, 'xyz'[k], span, cs)
        d = 'dia %.2f' % f['d_out'] + (' / %.2f bore' % f['d_in'] if f['d_in'] else '') + ' x %.2f long' % f['length']
        ax = f['axis']
        k = max(range(3), key=lambda i: abs(ax[i]))
        axs = ('along %s%s' % ('+' if ax[k] > 0 else '-', 'xyz'[k])) if abs(ax[k]) > 0.9999 else 'axis (%.3f, %.3f, %.3f)' % tuple(ax)
        return d + ', from (%.1f, %.1f, %.1f) %s' % (tuple(f['start']) + (axs,))
    if len(at) > 1:
        return '; '.join(_describe(g) for g in at[:6]) + (' ...' if len(at) > 6 else '')
    ext = [f['hi'][i] - f['lo'][i] for i in range(3)]
    return '%.2f x %.2f x %.2f box, x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f' % (tuple(ext) + (f['lo'][0], f['hi'][0], f['lo'][1], f['hi'][1], f['lo'][2], f['hi'][2]))


def collapse(feats):
    """Merge identical-size features with the same name (patterns): 'n x'."""
    out = []
    for f in feats:
        key = (f['name'], f.get('text')) if f.get('text') else (f['name'], f['kind'], f.get('d_out'), f.get('d_in'), f.get('length'), f.get('depth'), f.get('note'),
               None if f['kind'] == 'revolve' else tuple(round(f['hi'][i] - f['lo'][i], 1) for i in range(3)))
        for g in out:
            if g['key'] == key:
                g['n'] += 1
                g['at'].append(f)
                break
        else:
            out.append(dict(key=key, n=1, at=[f], f=f))
    return out


def signature(feats):
    """Mirror-insensitive signature of a part's features (names + sizes + |position|)."""
    return sorted((f['name'], f['kind'], f.get('d_out'), f.get('length'),
                   tuple(round(abs((f['lo'][i] + f['hi'][i]) / 2), 1) for i in range(3)),
                   tuple(round(f['hi'][i] - f['lo'][i], 1) for i in range(3))) for f in feats)


def signed(feats):
    return sorted((f['name'], tuple(round((f['lo'][i] + f['hi'][i]) / 2, 1) for i in range(3))) for f in feats)


# ----------------------------------------------------------------------------- assembly-only cuts that are not holes to drill
def neighbour_space(f, body, shop_cuts):
    """True when an assembly-only cut (a seat) is not a hole to drill: (1) not a round cut: the box only bounds the neighbour's outline;
    (2) a round cut the part's own bore already covers (made bigger or equal on this part); (3) a round cut that would remove one of the
    part's own solids (a plug that goes inside the neighbour)."""
    if f['kind'] != 'revolve':
        return True
    k = max(range(3), key=lambda i: abs(f['axis'][i]))
    if abs(f['axis'][k]) < 0.9999:
        return False
    o = [i for i in range(3) if i != k]

    def coaxial(g):
        return (g['kind'] == 'revolve' and abs(g['axis'][k]) > 0.9999
                and all(abs((g['lo'][i] + g['hi'][i]) - (f['lo'][i] + f['hi'][i])) < 0.02 for i in o))
    r, s0, s1 = f['d_out'] / 2, f['lo'][k], f['hi'][k]
    if any(coaxial(g) and g['d_out'] / 2 <= r and g['lo'][k] >= s0 - 0.01 and g['hi'][k] <= s1 + 0.01 for g in body):
        return True                                                        # (3)
    a = max(s0, min(g['lo'][k] for g in body))
    b = min(s1, max(g['hi'][k] for g in body))
    bores = [g for g in body if coaxial(g) and g['d_in'] / 2 >= r - 0.01] + \
        [g for g in shop_cuts if coaxial(g) and not g['d_in'] and g['d_out'] / 2 >= r - 0.01]
    for g in sorted(bores, key=lambda g: g['lo'][k]):                       # (2): the bores must cover the whole overlap
        if g['lo'][k] <= a + 0.05:
            a = max(a, g['hi'][k])
    return a >= b - 0.05


# ----------------------------------------------------------------------------- stage 1
def build_ctx():
    import build_all
    from backends.stub_backend import StubBackend
    ctx, _g, _r = build_all.build(StubBackend(), *build_all.roots(False, root=MODEL), log=lambda *a: None)
    return ctx


def jobs():
    import cad_source
    import a_model as m
    ctx = build_ctx()
    parts = m.PARTS
    groups = {}
    for pid, c in ctx.components.items():
        info = parts.get(pid, {})
        if pid in SKIP or getattr(c, 'proxy', False) or (c.make_or_buy or info.get('make_or_buy')) != 'make' or not c.shapes:
            continue
        Mi = inv(c.matrix())
        body = [feature(s, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]) for s in c.shapes]
        cuts, shops = [], []
        for s, Mc, note, shop in c.cuts:          # the cut's note names a seat ('pin hole 3.0 mm through the tube'); else the shape name
            f = feature(s, mul(Mi, Mc if Mc is not None else c.matrix()))
            f['name'] = note or s.name or '(unnamed cut)'
            cuts.append((f, shop))
            if shop:
                shops.append(f)
        printed = family(c.material or info.get('material')) == 'print'    # a printed part comes off the printer with every cut
        for (f, shop), cut in zip(cuts, c.cuts):
            if shop:
                continue
            if f['kind'] == 'revolve':
                f['asm'] = True                                              # its depth is cut to the part (hole_spans)
            if f['name'].startswith(TRIM_NOTE):                              # named exception: real 0.5 mm bands under the FIN-009 plates
                f.update(name='bulkhead edge trim under the in-plane plates [already in the DXF]', nocall=True,
                         text='0.5 mm trim along the top and bottom edge, x %.0f..%.0f, follows the plate: in the DXF (drawings/cut), do not trim again' % (f['lo'][0], f['hi'][0]))
            elif pid in DXF_PARTS and f['kind'] == 'revolve':                 # cut by the waterjet with the outline
                f.update(name=f['name'] + ' [already in the DXF]', nocall=True)
            elif f['name'] == STRIP_NOTE:                                    # named exception: a real pocket, with its true section
                lp = cut[0].loops[0]
                side = sorted(math.dist(lp[i - 1], lp[i]) * 1e3 for i in range(len(lp)))
                f.update(name='pocket for the %.0f x %.0f mm strip, under the skin' % (side[-1], side[0]), nocall=True,
                         text='%.1f wide x %.1f deep in the slanted back face, centred on it, y %.0f..%.0f' % (side[-1], side[0], f['lo'][1], f['hi'][1]))
            elif printed:                                                    # in the print file; only a cut that removes nothing is set apart
                f['clear'] = f['kind'] == 'revolve' and neighbour_space(f, body, shops)
                f['name'] += ' ' + NEIGHBOUR_TAG if f['clear'] else ('' if f['kind'] == 'revolve' else ' [in the print file; size = its bounds]')
            else:
                f['clear'] = neighbour_space(f, body, shops)
                f['name'] += ' ' + (NEIGHBOUR_TAG if f['clear'] else '[drill / cut on assembly]')
        cuts = sorted((f for f, _s in cuts), key=lambda f: f.get('clear', False))      # neighbour-space rows last
        rec = dict(part=pid, name=c.name, material=c.material or info.get('material'), mass_g=c.mass_g, matrix=c.matrix(),
                   bodies=[cad_source.shape_to_json(s) for s in c.shapes],
                   cuts=[[cad_source.shape_to_json(s), Mw] for s, Mw in c.world_cuts(shop_only=not printed and pid not in DXF_PARTS)],   # N-16: a DXF part is drawn with every cut its cut file has
                   gate_cuts=[[cad_source.shape_to_json(s), Mw] for s, Mw in c.world_cuts()],     # for the print-file check
                   body_features=body, cut_features=cuts, family=family(c.material or info.get('material')))
        groups.setdefault(base_id(pid), []).append(rec)
    out = []
    for b, recs in sorted(groups.items()):
        sig = {}
        for r in recs:
            sig.setdefault(json.dumps(signature(r['body_features'] + r['cut_features'])), []).append(r)
        for k, (s, rs) in enumerate(sorted(sig.items(), key=lambda kv: kv[1][0]['part'])):
            rs.sort(key=lambda r: r['part'])
            lead = rs[0]
            did = b if len(sig) == 1 else lead['part']
            rs.sort(key=lambda r: (not r['part'].endswith(('-R', '-UR', '-RU')), r['part']))   # show the right-hand part
            lead = rs[0]
            same = signed(lead['body_features'] + lead['cut_features'])
            lead.update(id=did, members=[r['part'] for r in rs], qty=len(rs),
                        mirrored=[r['part'] for r in rs[1:] if signed(r['body_features'] + r['cut_features']) != same],
                        member_jobs=[dict(id=r['part'], part=r['part'], matrix=r['matrix'], bodies=r['bodies'], cuts=r['cuts'], gate_cuts=r['gate_cuts'])
                                     for r in rs[1:]] if lead['family'] == 'print' else [])   # every printed part gets its own STL
            out.append(lead)
    shutil.rmtree(WORK, ignore_errors=True)        # never compose from an earlier run's meshes
    os.makedirs(WORK)
    with open(os.path.join(WORK, 'jobs.json'), 'w') as fh:
        json.dump(out, fh)
    print('stage 1: %d drawings for %d made parts' % (len(out), sum(j['qty'] for j in out)))
    return out


def ref_volumes():
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-P', os.path.join(HERE, 'ref_volumes_blender.py'),
                        '--', os.path.join(WORK, 'jobs.json'), os.path.join(WORK, 'ref_volumes.json')], capture_output=True, text=True)
    if r.returncode or not os.path.exists(os.path.join(WORK, 'ref_volumes.json')):
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise SystemExit('reference volumes (Blender) failed')


def check_outputs():
    stl_dir = os.path.join(OUT, 'stl')
    return check_print_volumes(stl_dir) + check_print_files(WORK, stl_dir)


def render():
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-P', os.path.join(HERE, 'render_drawings_blender.py'),
                        '--', os.path.join(WORK, 'jobs.json'), WORK], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith('drw ') or 'Error' in l or 'Traceback' in l]
    print('\n'.join(lines[-80:]))
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit('stage 2 (Blender) failed')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--compose', action='store_true')
    ap.add_argument('--jobs-only', action='store_true')
    ap.add_argument('--check-stl', action='store_true', help='only the print-file checks on out/stl (needs out/_work from a build)')
    a = ap.parse_args()
    if a.check_stl:
        raise SystemExit(1 if check_outputs() else 0)
    if not a.compose:
        jobs()
        if a.jobs_only:
            raise SystemExit
        render()
    import compose_drawings
    compose_drawings.main()
    ref_volumes()
    if check_outputs():
        raise SystemExit(1)
