import json, math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'): sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
mm = 1e3; Q = '"'
S = {}
def pl(L, dx=0.0): return '[' + ','.join('[%.4f,%.4f]' % (a * mm - dx, b * mm) for a, b in L) + ']'
def ext(sk, d, op, dr, tgt=None):
    return f'{op_name}'
class B:
    """source builder: sketch + extrude lines, tracks the last body name"""
    def __init__(s): s.t = ''; s.n = 0; s.last = None
    def add(s, poly_or_src, dist, op, dr, note=''):
        s.n += 1; k = s.n
        sk, d = poly_or_src, dist
        tg = f', target: {s.last}' if s.last else ''
        s.t += f'sketch s{k}(front_plane) {{ const p{k} = {sk}; }}\nconst b{k} = new Extrude(s{k}, {d:.4f}, {{ operation: {Q}{op}{Q}, direction: {Q}{dr}{Q}{tg} }});\n'
        s.last = f'b{k}'
    def raw(s, sketchtxt, dist, op, dr):
        s.n += 1; k = s.n
        tg = f', target: {s.last}' if s.last else ''
        s.t += f'sketch s{k}({sketchtxt[0]}) {{ const p{k} = {sketchtxt[1]}; }}\nconst b{k} = new Extrude(s{k}, {dist:.4f}, {{ operation: {Q}{op}{Q}, direction: {Q}{dr}{Q}{tg} }});\n'
        s.last = f'b{k}'
def slab(b, poly, a, bb, side):
    """y-slab |y| in [a, bb] on side +1 (reverse = +y) or -1 (forward = -y): add [0,bb] then cut [0,a] (same polygon). Process in decreasing a."""
    dr = 'reverse' if side > 0 else 'forward'
    b.raw(('front_plane', poly), bb, 'new' if b.last is None else 'add', dr)
    if a > 1e-9: b.raw(('front_plane', poly), a, 'cut', dr)

# ---------------- AVN-008 bay cover (electrical.py:1376-1409). Native frame: x = repo x - X0 (X0 = annex aft wall mid), y = repo y, z = repo z.
X0 = (e.AN_XE - e.COV_T / 2) * mm
def avn008():
    b = B(); dx = X0
    cy, ct, ay = e.COV_Y * mm, e.COV_T * mm, e.AN_YI * mm
    P = lambda L: 'polygon(' + pl(L, dx) + ')'
    slab(b, P(e.an_side_loop()), ay, ay + ct, -1)            # annex outer end wall
    slab(b, P(e.an_loops()), cy, ay, -1)                      # annex roof band and aft wall
    for lp in e.cov_side_loops_neg(): slab(b, P(lp), cy, cy + ct, -1)   # -y end wall strip(s)
    slab(b, P(e.cov_side_loop()), cy, cy + ct, +1)            # +y end wall
    b.raw(('front_plane', P(e.cov_loops())), 2 * cy, 'add', 'symmetric')   # roof band, y -cy..cy
    # D-199 slots, +y end wall only: GPS lead slot and battery tail slot (bottom open, closed roof), y 25.5..27.9 -> cut [0, 27.9] (nothing else lies at 0 < y < 25.5 in these x ranges, checked numerically in this script)
    ya, yb = (e.COV_Y - 0.001) * mm, (e.COV_Y + e.COV_T + 0.001) * mm
    for xc, zt in ((0.0575 + e.AV_DX, 0.0198), (0.1160 + e.AV_DX, 0.0198)):
        hw = (0.0038 if abs(xc - (0.0575 + e.AV_DX)) < 1e-9 else 0.0041)
        z0 = e.zu(xc) * mm - 3.0
        b.raw(('front_plane', f'rect({(xc-hw)*mm-dx:.4f}, {z0:.4f}, {2*hw*mm:.4f}, {zt*mm-z0:.4f})'), yb, 'cut', 'reverse')
    # D-272 antenna slots in the annex aft wall (x AN_XE-COV_T..AN_XE): right_plane at native x 0 = wall mid, symmetric 0.4 + 0.2 mm
    for P_ in e.rx_antenna_paths():
        yq = min(P_, key=lambda p_: abs(p_[0] - (e.AN_XE - e.COV_T / 2)))[1] * mm
        z0 = e.zu(e.AN_XE) * mm - 3.0; z1 = e.zu(e.AN_XE) * mm + 4.5
        b.raw(('right_plane', f'rect({yq-e.HOOD_SLOT_W*mm/2:.4f}, {z0:.4f}, {e.HOOD_SLOT_W*mm:.4f}, {z1-z0:.4f})'), (e.COV_T + 0.0002) * mm, 'cut', 'symmetric')
    return ('// AVN-008 bay cover, electrical.py:1376-1409 (FC_SOFT True: no RX hood). Frame: native x = repo x - %.4f, y = repo y, z = repo z. Offset-y slabs: add [0,b] then cut [0,a] with the same polygon, processed in decreasing a; roof band last (symmetric); slots after.\n' % X0) + b.t
S['AVN-008'] = avn008()
if __name__ == '__main__':
    os.makedirs(HERE + '/native', exist_ok=True)
    sel = sys.argv[1:] or list(S)
    out = {k: S[k] for k in sel}
    for k, v in out.items(): open(f'{HERE}/native/{k}.cadl.txt', 'w').write(v)
    json.dump(out, open(HERE + '/build_in1.json', 'w'), indent=1)
    print({k: len(v) for k, v in out.items()})
