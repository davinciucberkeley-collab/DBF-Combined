import json, math, os, sys
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'):
    sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
HERE = os.path.dirname(os.path.abspath(__file__)); mm = 1e3
S = {}; dims = {}
pl = lambda L, dx=0.0: '[' + ','.join('[%.4f,%.4f]' % (a * mm - dx, b * mm) for a, b in L) + ']'
def W(k, v): S[k] = v
Q = '"'

# ---- FIN-003-R root fitting (wing.py:1311-1319; consts wing.py:140 FB_*, :136 BLK_X0, :120-122 RIB_*, :161 RIB_X1; common.py:49-50 XFIN_T/YFIN/FIN_OD)
fr_ = w.FIN_OD / 2 + w.FB_GAP; rp_ = w.RIB_ID / 2 - w.FB_GAP
X0 = w.RIB_X1 * mm; Y0 = w.RIB_Y * mm            # own origin: x at the rib end (plate rear face), y on the rib axis, z 0
rx, ry = (w.XFIN_T - w.RIB_X1) * mm, (w.YFIN - w.RIB_Y) * mm     # fin tube axis in own frame (+8, -3)
lp = (w.RIB_X1 - w.BLK_X0) * mm                    # plug length 31
W('FIN-003-R', f"""// FIN-003-R root fitting (6061), wing.py:1311-1319, own origin = (RIB_X1 {X0:.3f}, RIB_Y {Y0:.3f}, 0) in repo mm; native (x,y,z) = (repo x - {X0:.3f}, repo y - {Y0:.3f}, repo z).
// plug tube r {rp_*mm:.4f}/{(rp_-w.FB_TP)*mm:.4f} x {lp:.1f} (BLK_X0 {w.BLK_X0*mm:.1f}..RIB_X1, wing.py:1313), end plate r {w.FB_RD*mm:.2f} x {w.FB_TE*mm:.1f} (wing.py:1314), ring r {(fr_+w.FB_TR)*mm:.4f}/{fr_*mm:.4f} z +-{w.FB_HR/2*mm:.0f} on the fin tube (wing.py:1312), fin bore r {fr_*mm:.4f} (wing.py:1315), rib-wall annulus out to RIB_OD/2+0.00005 = {(w.RIB_OD/2+0.00005)*mm:.5f} (wing.py:1316-1317), plug bore (wing.py:1318).
// Ring axis is z, so its circles are on top_plane (T-171 probe: top_plane (x,y) -> world (x,y), extrusion along z); plug axis x on right_plane (sketch (x,y) -> world (y,z), forward +x).
sketch pg(right_plane) {{ const o = circle(0, 0, {rp_*mm:.4f}); const i = circle(0, 0, {(rp_-w.FB_TP)*mm:.4f}); }}
const plug = new Extrude(pg, {lp:.4f}, {{ operation: "new", direction: "reverse" }});
sketch pt(right_plane) {{ const d = circle(0, 0, {w.FB_RD*mm:.4f}); }}
const plate = new Extrude(pt, {w.FB_TE*mm:.4f}, {{ operation: "add", direction: "forward", target: plug }});
sketch rg(top_plane) {{ const o2 = circle({rx:.4f}, {ry:.4f}, {(fr_+w.FB_TR)*mm:.4f}); const i2 = circle({rx:.4f}, {ry:.4f}, {fr_*mm:.4f}); }}
const ring = new Extrude(rg, {w.FB_HR*mm:.4f}, {{ operation: "add", direction: "symmetric", target: plate }});
sketch bo(top_plane) {{ const b = circle({rx:.4f}, {ry:.4f}, {fr_*mm:.4f}); }}
const bore = new Extrude(bo, {(w.FB_HR+0.002)*mm:.4f}, {{ operation: "cut", direction: "symmetric", target: ring }});
sketch an(right_plane) {{ const a1 = circle(0, 0, {(w.RIB_OD/2+0.00005)*mm:.5f}); const a2 = circle(0, 0, {rp_*mm:.4f}); }}
const ann = new Extrude(an, {lp+1.0:.4f}, {{ operation: "cut", direction: "reverse", target: bore }});
sketch pb(right_plane) {{ const b2 = circle(0, 0, {(rp_-w.FB_TP)*mm:.4f}); }}
const pbore = new Extrude(pb, {lp+1.0:.4f}, {{ operation: "cut", direction: "reverse", target: ann }});
""")

W('FIN-003-R+seat', f"""// FIN-003-R as the repo STEP carries it: constructor (wing.py:1311-1319) trimmed by the seats ctx.seat('FIN-003-R', 'FIN-001-R') and ('FIN-003-R', 'FIN-002-R') (wing.py:1365-1366): the rib tube FIN-002-R filled (r {w.RIB_OD/2*mm:.1f}, x RIB_X0..RIB_X1) removes the whole plug and the part of the ring ahead of x RIB_X1; the fin tube filled (r {w.FIN_OD/2*mm:.0f}) lies inside the fin bore. Own origin as FIN-003-R.
sketch pt(right_plane) {{ const d = circle(0, 0, {w.FB_RD*mm:.4f}); }}
const plate = new Extrude(pt, {w.FB_TE*mm:.4f}, {{ operation: "new", direction: "forward" }});
sketch rg(top_plane) {{ const o2 = circle({rx:.4f}, {ry:.4f}, {(fr_+w.FB_TR)*mm:.4f}); const i2 = circle({rx:.4f}, {ry:.4f}, {fr_*mm:.4f}); }}
const ring = new Extrude(rg, {w.FB_HR*mm:.4f}, {{ operation: "add", direction: "symmetric", target: plate }});
sketch bo(top_plane) {{ const b = circle({rx:.4f}, {ry:.4f}, {fr_*mm:.4f}); }}
const bore = new Extrude(bo, {(w.FB_HR+0.002)*mm:.4f}, {{ operation: "cut", direction: "symmetric", target: ring }});
sketch rb(right_plane) {{ const r1 = circle(0, 0, {w.RIB_OD/2*mm:.4f}); }}
const rib = new Extrude(rb, {lp+1.0:.4f}, {{ operation: "cut", direction: "reverse", target: bore }});
""")

# ---- FIN-009-R in-plane plates (wing.py:1335-1337; plate_loop wing.py:327; FNP_X/FNP_HY wing.py:128; rib seat wing.py:1369 = FIN-002 rib tube RIB_OD/2 wing.py:120, x RIB_X0..RIB_X1)
RX0 = w.RIB_X0 * mm
pu, plw = w.plate_loop('U'), w.plate_loop('L')
W('FIN-009-R', f"""// FIN-009-R two 0.5 mm CF in-plane plates, wing.py:1335-1337 (plate_loop('U') / ('L'), wing.py:327), each y RIB_Y +-FNP_HY = +-{w.FNP_HY*mm:.0f} (wing.py:128), notched by the rib FIN-002 (seat wing.py:1369; rib tube OD {w.RIB_OD*mm:.0f} on axis y RIB_Y z 0, x from RIB_X0 {RX0:.1f}, wing.py:120-122).
// Own origin = (x RIB_X0 {RX0:.2f}, y RIB_Y {Y0:.2f}, z 0); front_plane sketch (x,z) = (repo x - {RX0:.2f}, repo z), y symmetric. The notch is a circle r {w.RIB_OD/2*mm:.1f} on right_plane extruded +x from the origin plane (past the plate end x 168), cut on each plate separately (a cut hits only its target).
sketch u(front_plane) {{ const p = polygon({pl(pu, RX0)}); const q = polygon({pl(plw, RX0)}); }}
const up = new Extrude(u, {2*w.FNP_HY*mm:.4f}, {{ operation: "new", direction: "symmetric" }});
sketch n1(right_plane) {{ const r1 = circle(0, 0, {w.RIB_OD/2*mm:.4f}); }}
const cu = new Extrude(n1, 100, {{ operation: "cut", direction: "forward", target: up }});
""")

# ---- FIN-005-R fin node bulkheads (wing.py:1339-1350; bulkhead_loop wing.py:317; FNB_* wing.py:125-126; trims seat wing.py:1367-1368 = FIN-009 plates + spar WNG-002 r SPAR_OD/2 at x SPAR_X)
bl = w.bulkhead_loop(w.FNB_X1)
yin = (w.RIB_OD / 2 + w.FNB_GAP + w.FNB_T) * mm; yo_ = (w.RIB_OD / 2 + w.FNB_GAP) * mm
W('FIN-005-R', f"""// FIN-005-R fin-node bulkheads, wing.py:1339-1350: two 0.5 mm CF sheets of bulkhead_loop(FNB_X1 = {w.FNB_X1*mm:.0f}) ({len(bl)} points) at y RIB_Y -{yin:.2f}..-{yo_:.2f} and +{yo_:.2f}..+{yin:.2f} (FNB_GAP, FNB_T wing.py:125; RIB_OD/2 wing.py:120).
// Trimmed as the repo seats do (wing.py:1367-1368): spar hole r {c.SPAR_OD/2*mm:.0f} at x {c.SPAR_X*mm:.0f} (WNG-002, common.py:39) and the two FIN-009 plate bands (plate_loop U / L, |y - RIB_Y| <= {w.FNP_HY*mm:.0f}). Not applied: the I2C hole (L side only, electrical.py:1890). Own origin y = RIB_Y; both sheets from one symmetric extrude with the middle cut out.
sketch b(front_plane) {{ const p = polygon({pl(bl)}); }}
const sheets = new Extrude(b, {2*yin:.4f}, {{ operation: "new", direction: "symmetric" }});
sketch m(front_plane) {{ const q = polygon({pl(bl)}); }}
const gap = new Extrude(m, {2*yo_:.4f}, {{ operation: "cut", direction: "symmetric", target: sheets }});
sketch sp(front_plane) {{ const h = circle({c.SPAR_X*mm:.4f}, 0, {c.SPAR_OD/2*mm:.4f}); }}
const sph = new Extrude(sp, {2*yin+0.2:.4f}, {{ operation: "cut", direction: "symmetric", target: gap }});
sketch t1(front_plane) {{ const u = polygon({pl(pu)}); }}
const tu = new Extrude(t1, {2*w.FNP_HY*mm:.4f}, {{ operation: "cut", direction: "symmetric", target: sph }});
sketch t2(front_plane) {{ const l = polygon({pl(plw)}); }}
const tl = new Extrude(t2, {2*w.FNP_HY*mm:.4f}, {{ operation: "cut", direction: "symmetric", target: tu }});
""")

# ---- AVN-010 mounting posts (electrical.py:1276-1297; ZP electrical.py; skin_pts electrical.py:340)
posts = []
for hx_, hy_ in (e.SB_XY if e.FC_SOFT else e.FC_HOLES): posts.append((hx_, hy_, 6 * e.MM, 6 * e.MM))
(ex0, ey0, _a), (ex1, ey1, _b) = e.ESC_B
for sx in (1, -1):
    for sy in (1, -1): posts.append(((ex0 + ex1) / 2 + sx * e.ESC_HOLE_PITCH / 2, sy * e.ESC_HOLE_PITCH / 2, 6 * e.MM, 6 * e.MM))
(gx0, gy0), (gx1, gy1) = e.GPS_B
for gx in (gx0 + 4.5 * e.MM, gx1 - 4.5 * e.MM):
    for gy in (gy0 + 4.5 * e.MM, gy1 - 4.5 * e.MM): posts.append((gx, gy, 6 * e.MM, 6 * e.MM))
(rx0, ry0), (rx1, ry1) = e.RX_B
for rx_ in (rx0 + 3.5 * e.MM, rx1 - 3.5 * e.MM): posts.append((rx_, (ry0 + ry1) / 2, 5 * e.MM, ry1 - ry0 - 2 * e.MM))
s = f"""// AVN-010 mounting posts, electrical.py:1276-1297 (post(), posts: {len(posts)} = 4 FC pads at SB_XY electrical.py:1283, 4 ESC bosses 1286-1289, 4 GPS pads 1292-1295, 2 RX strip pads 1296-1297): each a y-prism of skin_pts(x0, x1) + [(x1, ZP), (x0, ZP)] (electrical.py:340, 1282), pad plane ZP {e.ZP*mm:.4f}. Native frame = repo frame (origin at the repo origin).
// Every post is at its own y, none touches the y = 0 plane: each is extruded from the origin plane past its far face (new) and cut back to its near face with the same polygon (a cut hits only its own target).
"""
n = 0; straddle = []
for (cx, cy, hx, hy) in posts:
    x0, x1 = cx - hx / 2, cx + hx / 2; y0, y1 = (cy - hy / 2) * mm, (cy + hy / 2) * mm
    poly = e.skin_pts(x0, x1) + [(x1, e.ZP), (x0, e.ZP)]
    P = pl(poly)
    s += f"sketch s{n}(front_plane) {{ const p{n} = polygon({P}); }}\n"
    if y0 >= 0:   # +y side: reverse = +y
        s += f"const b{n} = new Extrude(s{n}, {y1:.4f}, {{ operation: {Q}new{Q}, direction: {Q}reverse{Q} }});\n"
        if y0 > 1e-9:
            s += f"sketch k{n}(front_plane) {{ const q{n} = polygon({P}); }}\nconst c{n} = new Extrude(k{n}, {y0:.4f}, {{ operation: {Q}cut{Q}, direction: {Q}reverse{Q}, target: b{n} }});\n"
    elif y1 <= 0:   # -y side: forward = -y
        s += f"const b{n} = new Extrude(s{n}, {-y0:.4f}, {{ operation: {Q}new{Q}, direction: {Q}forward{Q} }});\n"
        s += f"sketch k{n}(front_plane) {{ const q{n} = polygon({P}); }}\nconst c{n} = new Extrude(k{n}, {-y1:.4f}, {{ operation: {Q}cut{Q}, direction: {Q}forward{Q}, target: b{n} }});\n"
    else:
        straddle.append((n, y0, y1))
        s += f"const b{n} = new Extrude(s{n}, {y1:.4f}, {{ operation: {Q}new{Q}, direction: {Q}reverse{Q} }});\n"
        s += f"sketch k{n}(front_plane) {{ const q{n} = polygon({P}); }}\nconst c{n} = new Extrude(k{n}, {-y0:.4f}, {{ operation: {Q}add{Q}, direction: {Q}forward{Q}, target: b{n} }});\n"
    n += 1
W('AVN-010', s); dims['AVN-010'] = dict(posts=[[round(v * mm, 4) for v in p] for p in posts], straddle=straddle)

# ---- WNG-008-RL lens cap, lower, right (wing.py:1180-1189; loops wing.py:569-618; CAP_* wing.py:498-499, 607; BOSS_W :501; BAL_* :428-429)
def cap(sd):
    arch = w.cap_loop(sd)[0]; endl = w.cap_end_loop(sd); boss = w.boss_loop(sd); fb, ff = w.cap_flange_loops(sd)
    L = (w.CAP_Y1 - w.CAP_Y0) * mm; wl = w.CAP_WALL * mm; FL = w.CAP_FL_W * mm; ad = w.BAL_ARM_DY * mm; bw = w.BOSS_W * mm
    return f"""// WNG-008-R{sd} lens cap, wing.py:1180-1189 (side '{sd}'): arch cap_loop('{sd}')[0] y CAP_Y0+wall..CAP_Y1-wall (CAP_Y0/1 = BAL_YC -+ (BAL_W/2+2), wing.py:499), end walls cap_end_loop('{sd}') (wall CAP_WALL {wl:.1f}), 2 stop bosses boss_loop('{sd}') width BOSS_W {bw:.0f} at BAL_YC +-BAL_ARM_DY {ad:.0f}, side flanges and fore flange cap_flange_loops('{sd}') (CAP_FL_W {FL:.0f}, wing.py:607). All y-symmetric about BAL_YC {w.BAL_YC*mm:.0f}: own origin y = BAL_YC, front_plane (x,z) = repo (x,z).
// Offset bodies by symmetric extrude + cut of the middle with the same loop. Order matters because a middle cut hits everything in its loop: side flange strips, end walls, bosses, fore flange, last the arch.
sketch f1(front_plane) {{ const a = polygon({pl(fb)}); }}
const fl = new Extrude(f1, {L+2*FL:.4f}, {{ operation: "new", direction: "symmetric" }});
sketch f2(front_plane) {{ const b = polygon({pl(fb)}); }}
const fm = new Extrude(f2, {L:.4f}, {{ operation: "cut", direction: "symmetric", target: fl }});
sketch e1(front_plane) {{ const c = polygon({pl(endl)}); }}
const ew = new Extrude(e1, {L:.4f}, {{ operation: "add", direction: "symmetric", target: fm }});
sketch e2(front_plane) {{ const d = polygon({pl(endl)}); }}
const em = new Extrude(e2, {L-2*wl:.4f}, {{ operation: "cut", direction: "symmetric", target: ew }});
sketch b1(front_plane) {{ const g = polygon({pl(boss)}); }}
const bs = new Extrude(b1, {2*ad+bw:.4f}, {{ operation: "add", direction: "symmetric", target: em }});
sketch b2(front_plane) {{ const h = polygon({pl(boss)}); }}
const bm = new Extrude(b2, {2*ad-bw:.4f}, {{ operation: "cut", direction: "symmetric", target: bs }});
sketch g1(front_plane) {{ const i = polygon({pl(ff)}); }}
const fo = new Extrude(g1, {L+2*FL:.4f}, {{ operation: "add", direction: "symmetric", target: bm }});
sketch a1(front_plane) {{ const j = polygon({pl(arch)}); }}
const ar = new Extrude(a1, {L-2*wl:.4f}, {{ operation: "add", direction: "symmetric", target: fo }});
"""
W('WNG-008-RL', cap('L')); W('WNG-008-RU', cap('U'))

# ---- WNG-006-R elevon (wing.py:1172-1174; k09kit.elevon fusion/k09kit.py:416 = section_loop(COORDS, C, hinge .. 1.0, 8) lofted between two equal sections; slot electrical.py:1541)
import k09kit as k9
hinge = 1 - c.ELEV_FRAC; ya, yb = c.ELEV_Y0 + w.GAP_Y, c.ELEV_Y1 - w.GAP_Y
aft = k9.section_loop(c.COORDS, c.C, (0.0, 0.0), hinge, 1.0, 8)
hy = e.ROD_Y(1)
ya_, yb_ = (ya - hy) * mm, (yb - hy) * mm
assert ya_ < 0 < yb_
sx0, sx1 = e.HORN_SLOT_X[0] * mm, e.HORN_SLOT_X[1] * mm
W('WNG-006-R', f"""// WNG-006-R elevon, wing.py:1172-1174 via k09kit.elevon (fusion/k09kit.py:416): aft section_loop(COORDS, chord C {c.C*mm:.0f}, x {hinge:.2f}..1.0, n=8) ({len(aft)} points, polyline; the repo lofts two equal sections 'smooth=True', the native is the straight prism of the same polyline), y ELEV_Y0+GAP_Y .. ELEV_Y1-GAP_Y = {ya*mm:.1f}..{yb*mm:.1f} (common.py:36, wing.py:14). Horn rib slot cut_box x {sx0:.2f}..{sx1:.2f} (HORN_SLOT_X electrical.py:845), y hy +-{e.HORN_SLOT_W/2*mm:.1f} (hy = ROD_Y(1) = {hy*mm:.3f}, electrical.py:1529, 1541), z -12..4 (electrical.py:1541).
// Own origin y = hy; front_plane (x,z) = repo (x,z); reverse = +y, forward = -y. Prism = reverse {yb_:.3f} (new) + forward {-ya_:.3f} (add).
sketch s(front_plane) {{ const p = polygon({pl(aft)}); }}
const e1 = new Extrude(s, {yb_:.4f}, {{ operation: "new", direction: "reverse" }});
sketch t(front_plane) {{ const q = polygon({pl(aft)}); }}
const e2 = new Extrude(t, {-ya_:.4f}, {{ operation: "add", direction: "forward", target: e1 }});
sketch k(front_plane) {{ const r = rect({sx0:.4f}, -12, {sx1-sx0:.4f}, 16); }}
const slot = new Extrude(k, {e.HORN_SLOT_W*mm:.4f}, {{ operation: "cut", direction: "symmetric", target: e2 }});
""")

# ---- CGE-008 pack tray (wing.py:926-963 _tray_solids, TRAY_ADD / TRAY_CUT; wing.py:1522-1526)
add, cut = w.TRAY_ADD, w.TRAY_CUT
f4 = lambda v: '%.4f' % (v * mm)
def rectxz(lo, hi): return f"rect({f4(lo[0])}, {f4(lo[2])}, {f4(hi[0]-lo[0])}, {f4(hi[2]-lo[2])})"
s = f"""// CGE-008 pack tray (printed), wing.py:1522-1526: boxes TRAY_ADD ({len(add)}) minus window boxes TRAY_CUT ({len(cut)}) (wing.py:926-963: plate z {(0.008-w.TRAY_PLATE_T)*mm:.1f}..8.0, root pad, centre rib, two end walls y +-({w.TRAY_YI*mm:.0f}..{w.TRAY_YO*mm:.0f}), 2 rear lip tabs, plate windows, end-wall windows). Native frame = repo frame.
// Every box is y-symmetric or a mirror pair: front_plane (x,z) rectangle, symmetric extrude over the outer |y|; mirror pairs have the middle cut out with the same rectangle. Plate windows (z through the plate) are rectangles on top_plane (x,y) cut symmetric in z (+-8.1, nothing else lies in those windows).
"""
sym = [(lo, hi, nm) for lo, hi, nm in add if abs(lo[1] + hi[1]) < 1e-9]
pairs = {}
for lo, hi, nm in add:
    if abs(lo[1] + hi[1]) < 1e-9: continue
    key = (round(lo[0], 6), round(lo[2], 6), round(hi[0], 6), round(hi[2], 6))
    pairs.setdefault(key, []).append((lo, hi))
prev = None; i = 0
def feat(sk, dist, op, name, tgt):
    t = f', target: {tgt}' if tgt else ''
    return f"const {name} = new Extrude({sk}, {dist:.4f}, {{ operation: {Q}{op}{Q}, direction: {Q}symmetric{Q}{t} }});\n"
for lo, hi, nm in sym:
    i += 1
    s += f"sketch a{i}(front_plane) {{ const r{i} = {rectxz(lo, hi)}; }}\n"
    nmv = f"x{i}"; s += feat(f"a{i}", (hi[1] - lo[1]) * mm, 'new' if prev is None else 'add', nmv, prev); prev = nmv
for key, lst in pairs.items():
    lo, hi = lst[0]
    ys = sorted([abs(l[1]) for l, h in lst] + [abs(h[1]) for l, h in lst]); yin, yout = ys[0], ys[-1]
    i += 1
    s += f"sketch a{i}(front_plane) {{ const r{i} = {rectxz(lo, hi)}; }}\n"
    nmv = f"x{i}"; s += feat(f"a{i}", 2 * yout * mm, 'add', nmv, prev); prev = nmv
    i += 1
    s += f"sketch a{i}(front_plane) {{ const r{i} = {rectxz(lo, hi)}; }}\n"
    nmv = f"x{i}"; s += feat(f"a{i}", 2 * yin * mm, 'cut', nmv, prev); prev = nmv
pw = [(lo, hi) for lo, hi, nm in cut if nm == 'plate window']
ew = [(lo, hi) for lo, hi, nm in cut if nm == 'end wall window']
s += "sketch pw(top_plane) { " + ' '.join(f"const w{k} = rect({f4(lo[0])}, {f4(lo[1])}, {f4(hi[0]-lo[0])}, {f4(hi[1]-lo[1])});" for k, (lo, hi) in enumerate(pw)) + " }\n"
s += feat('pw', 16.2, 'cut', 'cpw', prev); prev = 'cpw'
yv = max(max(abs(l[1]), abs(h[1])) for l, h in ew)
ewu = {(round(l[0], 6), round(l[2], 6), round(h[0], 6), round(h[2], 6)): (l, h) for l, h in ew}
s += "sketch ew(front_plane) { " + ' '.join(f"const e{k} = {rectxz(lo, hi)};" for k, (lo, hi) in enumerate(ewu.values())) + " }\n"
s += feat('ew', 2 * yv * mm, 'cut', 'cew', prev)
W('CGE-008', s)
dims['CGE-008'] = dict(n_add=len(add), n_pw=len(pw), n_ew=len(ew), n_ew_unique=len(ewu), tray_volume_mm3=w.tray_volume_m3() * 1e9, sym=len(sym), pairs=list(map(str, pairs)))
dims['FIN-003-R'] = dict(ref_voxel_mm3=w.fin_block_volume_m3() * 1e9)

os.makedirs(HERE + '/native', exist_ok=True)
for k, v in S.items(): open(f'{HERE}/native/{k}.cadl.txt', 'w').write(v)
json.dump(S, open(HERE + '/build_in.json', 'w'), indent=1)
json.dump(dims, open(HERE + '/dims.json', 'w'), indent=1)
print({k: len(v) for k, v in S.items()}); print({k: v for k, v in dims.items() if k != 'AVN-010'}); print(dims['AVN-010']['straddle'])
