import json, math, os, sys
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'):
    sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
HERE = os.path.dirname(os.path.abspath(__file__)); mm = 1e3
S = {}; dims = {}
f = lambda v: '%.4f' % (v * mm)
pl = lambda L: '[' + ','.join('[%.4f,%.4f]' % (a * mm, b * mm) for a, b in L) + ']'
def W(k, v): S[k] = v

# ---- CGE-002-A  (wing.py:1420-1426, TUBE_RO/RI wing.py:691, TUBE_HL :692, HOLE_S/HOLE_R :714, SIG common.py:90)
HL = w.TUBE_HL * mm; L = 2 * HL
yu, yl = HL + w.HOLE_S * mm, HL - w.HOLE_S * mm   # UR: s=+18 sig +1 ; LL: s=-18 sig -1 (STN_S common.py)
dims['CGE-002-A'] = dict(L=L, yu=yu, yl=yl)
W('CGE-002-A', f"""// CGE-002-A arm tube 10x8 x {L:.4f} mm CF with two 4.8 mm phase-lead exit holes (wing.py:1420-1426): OD 2*TUBE_RO {2*w.TUBE_RO*mm:.1f}, ID 2*TUBE_RI {2*w.TUBE_RI*mm:.1f} (wing.py:691), length 2*TUBE_HL = {L:.4f} (wing.py:692), HOLE_R {w.HOLE_R*mm:.1f} at s = +-HOLE_S {w.HOLE_S*mm:.1f} (wing.py:714).
// Own origin: tube axis along native y, start face y=0 (extrude reverse = +y). Repo hole axis is tube-frame z (cylinder z 3.5..7.5 on the SIG side, wing.py:1425, _tube_cyl wing.py:1381); native hole axis is x (right_plane, a proven plane): native (x,y,z) = (repo tube z, repo y + TUBE_HL, repo tube x).
// UR hole: s=+18 (repo y +18) sig +1 -> native y {yu:.4f}, cut forward (+x); LL hole: s=-18, sig -1 -> native y {yl:.4f}, cut reverse (-x). The cut starts at the axis plane (the lumen is empty there), so it also removes wall slivers at z 3.2..3.5 on the hole edge that the repo cylinder (starting at 3.5) leaves: about 1-2 mm3 per hole.
sketch s(front_plane) {{ const o = circle(0, 0, {w.TUBE_RO*mm:.4f}); const i = circle(0, 0, {w.TUBE_RI*mm:.4f}); }}
const body = new Extrude(s, {L:.4f}, {{ operation: "new", direction: "reverse" }});
sketch h1(right_plane) {{ const c1 = circle({yu:.4f}, 0, {w.HOLE_R*mm:.4f}); }}
const cut1 = new Extrude(h1, 7.5, {{ operation: "cut", direction: "forward", target: body }});
sketch h2(right_plane) {{ const c2 = circle({yl:.4f}, 0, {w.HOLE_R*mm:.4f}); }}
const cut2 = new Extrude(h2, 7.5, {{ operation: "cut", direction: "reverse", target: cut1 }});
""")

# ---- GER-001-UR (electrical.py:1559-1562; FIN_OD common.py:50, FIN_H common.py:49)
ro, ri, hr, hc = 10.5, w.FIN_OD / 2 * mm, 12.0, 3.0
bx0, bx1 = 8.0, 13.5; bh = 15.0
W('GER-001-UR', f"""// GER-001-UR foot shoe (Onyx), electrical.py:1559-1562: ring tube('Z', (XFIN_T,YFIN,FIN_H-0.012), 0.012, ro 0.0105, ri FIN_OD/2 = {ri:.1f}) height {hr:.0f}; cap cylinder r {ro} h {hc:.0f} on the ring top (not bored); plate box x XFIN_T+0.0080..+0.0135, y YFIN +-0.0105, z FIN_H-0.012..FIN_H+0.003 (all mm; own origin = fin tube axis at the ring bottom).
// One Revolve (ring + cap, axis native z) then the box added with a symmetric Extrude on front_plane (sketch x = repo x offset from the axis, sketch y = z).
sketch s(front_plane) {{ const p = polygon([[{ri:.4f},0],[{ro:.4f},0],[{ro:.4f},{bh:.4f}],[0,{bh:.4f}],[0,{hr:.4f}],[{ri:.4f},{hr:.4f}]]); }}
const body = new Revolve(s, [0,0,1], 360, {{ operation: "new", direction: "forward" }});
sketch b(front_plane) {{ const r = rect({bx0:.4f}, 0, {bx1-bx0:.4f}, {bh:.4f}); }}
const plate = new Extrude(b, {2*ro:.4f}, {{ operation: "add", direction: "symmetric", target: body }});
""")

# ---- HRN-003-R (electrical.py:574-579; RW_* common.py:144-148; CD_WX electrical.py:436, CD_HW :428)
xo0, xi0, x1 = e.RW_XO0 * mm, e.RW_XI0 * mm, e.RW_X1 * mm
wx0, wx1 = e.CD_WX[0] * mm, e.CD_WX[1] * mm
yo, zo, yi, zi = [[v * mm for v in t] for t in (e.RW_YO, e.RW_ZO, e.RW_YI, e.RW_ZI)]
yu_w = e.RW_YU * mm + e.CD_HW * mm; yl_w = e.RW_YL * mm - e.CD_HW * mm
W('HRN-003-R', f"""// HRN-003-R phase-lead raceway (printed), electrical.py:574-579: x-prism of two nested rects (outer y {yo[0]:.4f}..{yo[1]:.4f}, z {zo[0]:.4f}..{zo[1]:.4f}; interior y {yi[0]:.4f}..{yi[1]:.4f}, z {zi[0]:.4f}..{zi[1]:.4f}; RW_* common.py:144-145) from x {xi0:.4f} to {x1:.4f} (common.py:147), front wall box x {xo0:.4f}..{xi0:.4f}, window cuts x {wx0:.4f}..{wx1:.4f} (CD_WX electrical.py:436): upper y {yi[0]:.4f}..{yu_w:.4f} z {zi[1]-0.0001:.4f}..{zo[1]+0.0001:.4f}; lower y {yl_w:.4f}..{yi[1]:.4f} z {zo[0]-0.0001:.4f}..{zi[0]+0.0001:.4f} (RW_YU/RW_YL common.py:148, CD_HW electrical.py:428).
// Own origin: x=0 at the window start (world x {wx0:.4f}); right_plane sketch (x,y) = world (y,z); forward = +x. Windows are cut first from the origin plane (forward), then the wall (solid, reverse {wx0-xo0:.4f}) is added and the interior reopened for the {wx0-xi0:.4f} mm in front of the origin (cut reverse): this avoids a cut that starts off the plane.
sketch s(right_plane) {{ const o = rect({yo[0]:.4f}, {zo[0]:.4f}, {yo[1]-yo[0]:.4f}, {zo[1]-zo[0]:.4f}); const i = rect({yi[0]:.4f}, {zi[0]:.4f}, {yi[1]-yi[0]:.4f}, {zi[1]-zi[0]:.4f}); }}
const body = new Extrude(s, {x1-wx0:.4f}, {{ operation: "new", direction: "forward" }});
sketch u(right_plane) {{ const r = rect({yi[0]:.4f}, {zi[1]-0.0001:.4f}, {yu_w-yi[0]:.4f}, {zo[1]-zi[1]+0.0002:.4f}); }}
const w1 = new Extrude(u, {wx1-wx0:.4f}, {{ operation: "cut", direction: "forward", target: body }});
sketch l(right_plane) {{ const r = rect({yl_w:.4f}, {zo[0]-0.0001:.4f}, {yi[1]-yl_w:.4f}, {zi[0]-zo[0]+0.0002:.4f}); }}
const w2 = new Extrude(l, {wx1-wx0:.4f}, {{ operation: "cut", direction: "forward", target: w1 }});
sketch f(right_plane) {{ const r = rect({yo[0]:.4f}, {zo[0]:.4f}, {yo[1]-yo[0]:.4f}, {zo[1]-zo[0]:.4f}); }}
const wall = new Extrude(f, {wx0-xo0:.4f}, {{ operation: "add", direction: "reverse", target: w2 }});
sketch k(right_plane) {{ const r = rect({yi[0]:.4f}, {zi[0]:.4f}, {yi[1]-yi[0]:.4f}, {zi[1]-zi[0]:.4f}); }}
const open = new Extrude(k, {wx0-xi0:.4f}, {{ operation: "cut", direction: "reverse", target: wall }});
""")
dims['HRN-003-R'] = dict(xo0=xo0, wx0=wx0, x1=x1)

# ---- MEC-008-R keeper (electrical.py:1520-1523, keeper_loops electrical.py:936, ARM_Z1 :830, KEEP_Z0 :858, KEEP_T :857)
sp, br, hl = e.keeper_loops(1)
t1 = (e.KEEP_Z0 - e.ARM_Z1) * mm; t2 = e.KEEP_T * mm
lshape = [(139.0, 189.9), (142.1, 189.9), (142.1, 202.0), (142.0, 202.0), (142.0, 193.5), (139.0, 193.5)]
assert [tuple(round(v * mm, 4) for v in p) for p in sp] == [(139.0, 202.0), (139.0, 193.5), (142.0, 193.5), (142.0, 202.0)]
assert [tuple(round(v * mm, 4) for v in p) for p in br] == [(139.0, 202.0), (139.0, 189.9), (142.1, 189.9), (142.1, 202.0)]
W('MEC-008-R', f"""// MEC-008-R Z-bend keeper (printed), electrical.py:1520-1523: spacer prism (loop keeper_loops(1)[0], electrical.py:936) z ARM_Z1 {e.ARM_Z1*mm:.4f}..KEEP_Z0 {e.KEEP_Z0*mm:.4f} (thickness {t1:.4f}), bridge prism (loop [1]) KEEP_Z0..+KEEP_T {t2:.4f} (electrical.py:857-858), both with the 12-gon hole loop [2].
// Own origin z=0 at the spacer base. front_plane sketch (x,y) = repo (x,y) -> world (x,z); forward = -y native = +repo z. native (X,Y,Z) = (repo x, -(repo z - {e.ARM_Z1*mm:.4f}), repo y).
// Offset bridge by cut-back: the bridge loop is extruded over the full height {t1+t2:.4f}, then the L-shaped difference (bridge loop minus spacer loop) is cut away over the spacer height {t1:.4f}; the hole is cut through.
sketch s(front_plane) {{ const p = polygon({pl(br)}); }}
const body = new Extrude(s, {t1+t2:.4f}, {{ operation: "new", direction: "forward" }});
sketch t(front_plane) {{ const q = polygon([{','.join('[%.4f,%.4f]' % p for p in lshape)}]); }}
const cut1 = new Extrude(t, {t1:.4f}, {{ operation: "cut", direction: "forward", target: body }});
sketch h(front_plane) {{ const g = polygon({pl(hl)}); }}
const cut2 = new Extrude(h, {t1+t2:.4f}, {{ operation: "cut", direction: "forward", target: cut1 }});
""")
dims['MEC-008-R'] = dict(t1=t1, t2=t2)

# ---- MEC-004-R / MEC-009-R horn (electrical.py:1530-1541; profiles electrical.py:898-935; HORN_* electrical.py:837-849)
ck = e.horn_cheek_profile(); rb = e.horn_rib_profile()
assert rb[0] == rb[-1]; rb = rb[:-1]
hxh, hz, hr_ = e.HORN_XH * mm, e.ROD_Z * mm, e.HORN_HOLE_D * mm / 2
ct, rt, cft = e.HORN_CORE_T * mm, e.HORN_T * mm, e.HORN_CF_T * mm
W('MEC-004-R', f"""// MEC-004-R control horn core (printed PETG), electrical.py:1530-1535: y-prism of horn_cheek_profile() ({len(ck)} points, electrical.py:898) with a hole d {2*hr_:.4f} at (HORN_XH {hxh:.4f}, ROD_Z {hz:.4f}) (electrical.py:833,838,846), thickness HORN_CORE_T {ct:.4f} (electrical.py:849), plus the rib prism horn_rib_profile() ({len(rb)} points after dropping the repeated closing point, electrical.py:908) thickness HORN_T {rt:.4f} (electrical.py:839). Both are centred on y = hy, so own origin y = hy and both extrudes are symmetric.
// front_plane sketch (x,z) = repo (x,z); forward = -y native.
sketch s(front_plane) {{ const p = polygon({pl(ck)}); const h = circle({hxh:.4f}, {hz:.4f}, {hr_:.4f}); }}
const body = new Extrude(s, {ct:.4f}, {{ operation: "new", direction: "symmetric" }});
sketch r(front_plane) {{ const q = polygon({pl(rb)}); }}
const rib = new Extrude(r, {rt:.4f}, {{ operation: "add", direction: "symmetric", target: body }});
""")
W('MEC-009-R', f"""// MEC-009-R horn CF cheeks x2 (0.5 mm), electrical.py:1536-1541: two y-prisms of horn_cheek_profile() + hole (electrical.py:898, 846) at y hy+0.5..hy+1.0 and hy-1.0..hy-0.5 (HORN_CORE_T/2 {ct/2:.4f}, HORN_T/2 {rt/2:.4f}, HORN_CF_T {cft:.4f}; electrical.py:839,848-849). Own origin y = hy.
// Offset bodies by cut-back: extrude the profile symmetric over the full {rt:.4f} mm, cut the middle {ct:.4f} mm (same outline, symmetric) out of it.
sketch s(front_plane) {{ const p = polygon({pl(ck)}); const h = circle({hxh:.4f}, {hz:.4f}, {hr_:.4f}); }}
const body = new Extrude(s, {rt:.4f}, {{ operation: "new", direction: "symmetric" }});
sketch t(front_plane) {{ const q = polygon({pl(ck)}); }}
const cut1 = new Extrude(t, {ct:.4f}, {{ operation: "cut", direction: "symmetric", target: body }});
""")

# ---- WNG-007-R balance (wing.py:1175-1179; loops wing.py:444-455; BAL_* wing.py:428-432)
al, ll = w.bal_arm_loop(), w.bal_lead_loop(); bw = w.BAL_W * mm; aw = w.BAL_ARM_W * mm; ady = w.BAL_ARM_DY * mm
W('WNG-007-R', f"""// WNG-007-R elevon balance (lead block + 2 tabs), wing.py:1175-1179: lead prism bal_lead_loop() (wing.py:452) y BAL_YC +- BAL_W/2 (BAL_W {bw:.1f}, wing.py:428); two horn tabs bal_arm_loop() (wing.py:444) at BAL_YC +- BAL_ARM_DY {ady:.1f} (wing.py:429), width BAL_ARM_W {aw:.1f} (wing.py:432). Own origin y = BAL_YC (285); front_plane sketch (x,z); forward = -y.
// Tabs by cut-back: the tab loop is extruded symmetric over 2*(BAL_ARM_DY + W/2) = {2*(ady+aw/2):.1f} and the middle {2*(ady-aw/2):.1f} is cut away (same loop), leaving y +-{ady-aw/2:.1f}..+-{ady+aw/2:.1f}.
sketch a(front_plane) {{ const p = polygon({pl(ll)}); }}
const lead = new Extrude(a, {bw:.4f}, {{ operation: "new", direction: "symmetric" }});
sketch t(front_plane) {{ const q = polygon({pl(al)}); }}
const tabs = new Extrude(t, {2*(ady+aw/2):.4f}, {{ operation: "new", direction: "symmetric" }});
sketch m(front_plane) {{ const q2 = polygon({pl(al)}); }}
const cut1 = new Extrude(m, {2*(ady-aw/2):.4f}, {{ operation: "cut", direction: "symmetric", target: tabs }});
""")

# ---- AVN-011 FC carrier (electrical.py:1315-1322; _car_pieces :667; car_webs :683; CAR_T :640; CAR_HW :638; FC_HOLES :630)
pcs = e._car_pieces(); wbs = [wp for wp, wl in e.car_webs()]
cT, cHW = e.CAR_T * mm, e.CAR_HW * mm
s = f"""// AVN-011 FC carrier (0.5 mm CF), electrical.py:1315-1322: 5 cap plates _car_pieces() (electrical.py:667; central 37 x 37 + 4 arm caps), thickness CAR_T {cT:.1f} (electrical.py:640); 4 webs car_webs() (electrical.py:683) CAR_HW {cHW:.1f} deep under the caps (electrical.py:638); 4 M2 clearance holes d 2.2 at FC_HOLES (electrical.py:630).
// Own origin z=0 at the cap underside (SB_ZC {e.SB_ZC*mm:.4f}); front_plane sketch (x,y) = repo (x,y); forward = repo +z (caps), reverse = repo -z (webs). native (X,Y,Z) = (repo x, -(repo z - SB_ZC), repo y).
"""
s += f"sketch p0(front_plane) {{ const a = polygon({pl(pcs[0])}); }}\nconst c0 = new Extrude(p0, {cT:.4f}, {{ operation: \"new\", direction: \"forward\" }});\n"
for i in range(1, 5):
    s += f"sketch p{i}(front_plane) {{ const a = polygon({pl(pcs[i])}); }}\nconst c{i} = new Extrude(p{i}, {cT:.4f}, {{ operation: \"add\", direction: \"forward\", target: c{i-1} }});\n"
s += "sketch wb(front_plane) { " + ' '.join(f"const w{i} = polygon({pl(wp)});" for i, wp in enumerate(wbs)) + " }\n"
s += f"const webs = new Extrude(wb, {cHW:.4f}, {{ operation: \"add\", direction: \"reverse\", target: c4 }});\n"
s += "sketch hh(front_plane) { " + ' '.join(f"const h{i} = circle({a*mm:.4f}, {b*mm:.4f}, 1.1);" for i, (a, b) in enumerate(e.FC_HOLES)) + " }\n"
s += f"const holes = new Extrude(hh, {cT:.4f}, {{ operation: \"cut\", direction: \"forward\", target: webs }});\n"
W('AVN-011', s)

os.makedirs(HERE + '/native', exist_ok=True)
for k, v in S.items():
    open(f'{HERE}/native/{k}.cadl.txt', 'w').write(v)
json.dump(S, open(HERE + '/build_in.json', 'w'), indent=1)
json.dump(dims, open(HERE + '/dims.json', 'w'), indent=1)
print(list(S), {k: len(v) for k, v in S.items()})
