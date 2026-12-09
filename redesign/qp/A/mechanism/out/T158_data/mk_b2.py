import json, math, re, os, sys
import numpy as np
sys.path.insert(0, 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad')
from amodel import wing as w, common as c
os.chdir('C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/mechanism/out/T158_data')
mm = 1e3
S = {}      # key -> source
E = {}      # key -> dict(step, vol, ext (native-axis extents from the constructor), mass notes)


def shoelace(P):
    a = 0.0; cx = 0.0; cy = 0.0
    for i in range(len(P)):
        x0, y0 = P[i - 1]; x1, y1 = P[i]
        k = x0 * y1 - x1 * y0
        a += k; cx += (x0 + x1) * k; cy += (y0 + y1) * k
    a /= 2
    return a, cx / (6 * a), cy / (6 * a)


def pts_txt(P):
    return '[' + ','.join('[%.4f,%.4f]' % (x, y) for x, y in P) + ']'


def rod(key, hdr, D, L, step):
    S[key] = f"""{hdr}
// D {D} mm solid rod, length {L} mm. Own origin: centre of one end face; axis along native -y (front_plane forward).
const D = parameter({D}, 0.5, 100, 0.01);
const L = parameter({L}, 1, 2000, 0.01);
sketch s(front_plane) {{ const c = circle(0, 0, D / 2); }}
const body = new Extrude(s, L, {{ operation: "new", direction: "forward" }});
"""
    E[key] = dict(step=step, vol=math.pi * (D / 2) ** 2 * L, ext=[D, L, D], mass=(math.pi * (D / 2) ** 2 * L * 1.6e-3, 'CF 1.6 g/cm3 (common.py:217-218)'))


def revolve(key, hdr, P, step, mass=None, extra=''):
    """P: closed profile (r, axial) in mm, revolved about native z."""
    A, cr, ca = shoelace(P)
    V = 2 * math.pi * abs(A) * cr
    rmax = max(p[0] for p in P); amin = min(p[1] for p in P); amax = max(p[1] for p in P)
    S[key] = f"""{hdr}
// Revolve about native z (sketch x = radius, sketch y = axial). Own origin: axial 0 at the first axial end listed in the profile.
sketch s(front_plane) {{ const p = polygon({pts_txt(P)}); }}
const body = new Revolve(s, [0,0,1], 360, {{ operation: "new", direction: "forward" }});
{extra}"""
    E[key] = dict(step=step, vol=V, ext=[2 * rmax, 2 * rmax, amax - amin], mass=mass)


# ---- 1. doubler with exit hole (HOLE_S wing.py:714, HOLE_R wing.py:714, hole z range wing.py:1434-1435, SIG common.py:90)
RO, RI, RT, T, L = 6.0, 5.1, 5.3, 5.0, 36.0
HR = w.HOLE_R * mm
for key, sg, sig in (('CGE-009-LL', -1, -1), ('CGE-009-UR', 1, 1)):
    a = (sg * w.HOLE_S * mm) - (sg * w.DBL_S0 * mm if sg > 0 else -w.DBL_S1 * mm)   # axial position of the hole from the start of the doubler
    prof = '[[RI,0],[RT,0],[RO,T],[RO,L],[RI,L]]' if sg < 0 else '[[RI,0],[RO,0],[RO,L-T],[RT,L],[RI,L]]'
    direction = 'forward' if sig > 0 else 'reverse'
    S[key + '_hole'] = f"""// {key} doubler 12x10 CF, 5 mm taper (wing.py:728-733) and the 4.8 mm exit hole through one wall.
// Dimensions: RO 6.0 RI 5.1 (wing.py:696), L 36 = DBL_S1-DBL_S0 (wing.py:697), taper 5 (wing.py:704), RT 5.3 (wing.py:725).
// Hole: HOLE_R 2.4 mm and HOLE_S 18 mm (wing.py:714) => radius 2.4 at s = {sg * 18} => {a:.1f} mm from the start face; the repo cuts a cylinder along the tube-frame Z from
// {sig * 4.0} to {sig * 7.5} mm (wing.py:1434-1435, SIG common.py:90 = {sig} for {key[-2:]}); here native x = tube-frame Z; the tool starts at x = 0 because r < 5.1 inside the bore there (empty), so it removes the same material.
const RO = parameter(6.0, 1, 100, 0.01);
const RI = parameter(5.1, 1, 100, 0.01);
const RT = parameter(5.3, 1, 100, 0.01);
const T = parameter(5, 0.1, 100, 0.01);
const L = parameter(36, 1, 2000, 0.01);
sketch s(front_plane) {{ const p = polygon({prof}); }}
const body = new Revolve(s, [0,0,1], 360, {{ operation: "new", direction: "forward" }});
sketch h(right_plane) {{ const c = circle(0, {a:.3f}, {HR}); }}
const hole1 = new Extrude(h, 7.5, {{ operation: "cut", direction: "{direction}", target: body }});
"""
    # removed volume by quadrature: wall between r 5.1 and 6.0 over the hole disc (cylinder along x from 0)
    ys = np.linspace(-HR, HR, 200001); wy = 2 * np.sqrt(np.maximum(HR ** 2 - ys ** 2, 0))
    dx = np.sqrt(np.maximum(RO ** 2 - ys ** 2, 0)) - np.sqrt(np.maximum(RI ** 2 - ys ** 2, 0))
    rem = np.trapezoid(dx * wy, ys)
    V0 = w.dbl_volume_m3() * 1e9
    E[key + '_hole'] = dict(step=key, vol=V0 - rem, ext=[12, 12, 36], mass=((V0 - rem) * 1.6e-3, 'CF 1.6 g/cm3'), note='hole removed %.2f mm3 (quadrature)' % rem)

# ---- 2. pins CGE-010-LR/UL/UR (PIN_L wing.py:720, PIN_D wing.py:715)
for st in ('LR', 'UL', 'UR'):
    Lp = round(w.PIN_L[st] * mm, 3)
    rod('CGE-010-' + st, f"// CGE-010-{st} pin, 3 mm CF rod: PIN_D wing.py:715; length PIN_L[{st}] = {Lp} mm (wing.py:720; PIN_X0 wing.py:719; build wing.py:1472)", 3.0, Lp, 'CGE-010-' + st)

# ---- 3. bridge CGE-004 (wing.py:1487, BR_* wing.py:109-113, BR_CHAMFER wing.py:722)
Lb = (w.BR_X1 - w.BR_X0) * mm; RIb = w.BR_RI * mm; ROb = w.BR_RO * mm; CH = w.BR_CHAMFER * mm
Pb = [(RIb, 0), (RIb, Lb), (ROb, Lb), (ROb, CH), (RIb + 0.2, 0)]
revolve('CGE-004', f"// CGE-004 bridge tube 16x14 CF with a 0.8 x 45 deg outside chamfer on the start end: BR_RI {RIb} BR_RO {ROb} (wing.py:109-110), length BR_X1-BR_X0 = {Lb:.3f} mm (wing.py:109,112-113), chamfer {CH} (wing.py:722); profile as wing.py:1487 [(0,RI),(L,RI),(L,RO),(CH,RO),(0,RI+0.0002)] (axial, radius)", Pb, 'CGE-004', mass=None)

# ---- 4. foot pads GER-002 (electrical.py:1564, XFIN_T common.py:49, X_GROUND electrical.py:622, FIN_H)
Lx = (0.3405 - (c.XFIN_T + 0.0135)) * mm
for st in ('UR', 'UL', 'LR', 'LL'):
    S['GER-002-' + st] = f"""// GER-002-{st} foot pad (EVA/PE), box: x XFIN_T+13.5 = {(c.XFIN_T + 0.0135) * mm:.1f} .. X_GROUND 340.5 = {Lx:.1f} mm, |y - YFIN| 7.5 => 15 mm, z 12 mm (FIN_H-9 .. FIN_H+3) (electrical.py:1564 `pd.box`, X_GROUND electrical.py:622; XFIN_T/YFIN/FIN_H common.py:49). L/R and U/L are mirrors (electrical.py:1566-1568), the body is identical.
// Own origin: centre of the start face; axis (33 mm) along native -y.
sketch s(front_plane) {{ const r = rect(15, 12); }}
const body = new Extrude(s, {Lx:.1f}, {{ operation: "new", direction: "forward" }});
"""
    E['GER-002-' + st] = dict(step='GER-002-' + st, vol=15 * 12 * Lx, ext=[15, Lx, 12], mass=None)

# ---- 5. hinge damper (wing.py:633-636 DMP_*, builders wing.py:1203-1209)
DY = w.DMP_YE * mm
r_out, r_bore, r_slv, t_slv, r_pin, r_pin_i = [x * mm for x in (w.DMP_R_OUT, w.DMP_R_BORE, w.DMP_R_SLV, w.DMP_T_SLV, w.DMP_R_PIN, w.DMP_R_PIN_I)]
H = (w.DMP_H1 - w.DMP_H0) * mm
Pst = [(r_pin_i, 1.0 + 0.0), (r_pin, 1.0), (r_pin, H - 0.8), (r_bore, H - 0.8), (r_bore, 0), (r_out, 0), (r_out, H), (0, H), (0, H - 0.8), (r_pin_i, H - 0.8)]
# pin tube runs from H1-0.8 toward -y by 16.5 (wing.py:1209): axial H-0.8-16.5 .. H-0.8
Pst[0] = (r_pin_i, H - 0.8 - 16.5); Pst[1] = (r_pin, H - 0.8 - 16.5)
for sd in 'RL':
    revolve('WNG-009-' + sd, f"// WNG-009-{sd} hinge damper stator (PETG): housing tube R {r_out}/{r_bore} y H0..H1 (axial 0..{H:.1f}; wing.py:633,636,1207), end disc R {r_out} the last 0.8 mm (wing.py:1208), pin tube R {r_pin}/{r_pin_i} from H1-0.8 back 16.5 mm (wing.py:1209), all coaxial; one revolve profile. Axial 0 = housing start (DMP_H0).", Pst, 'WNG-009-' + sd, mass=(None, 'repo DMP_STATOR_G %.1f g (wing.py:640)' % w.DMP_STATOR_G))
Prt = [(0, 0), (5.6, 0), (5.6, 1.0), (r_slv + t_slv / 2, 1.0), (r_slv + t_slv / 2, 18.0), (r_slv - t_slv / 2, 18.0), (r_slv - t_slv / 2, 1.0), (0, 1.0)]
for sd in 'RL':
    revolve('WNG-010-' + sd, f"// WNG-010-{sd} hinge damper rotor (PETG): flange disc R 5.6 x 1 mm at DMP_YE (wing.py:634,1204), sleeve R {r_slv} +- {t_slv / 2} (wall {t_slv}) y DMP_YE+1..+18 (wing.py:633,635,1203); one revolve profile, axial 0 = flange face.", Prt, 'WNG-010-' + sd, mass=(None, 'repo DMP_ROTOR_G %.1f g (wing.py:642)' % w.DMP_ROTOR_G))

# ---- 6. rib fairings (wing.py:1325-1332, RIBF_R wing.py:897, RIBF_X1 wing.py:898)
R = w.RIBF_R * mm; th0 = math.asin(0.0005 / w.RIBF_R); Lf = (w.RIBF_X1 - w.RIB_X0) * mm; Rg = (w.RIB_OD / 2 + 0.0002) * mm
up = [(R * math.cos(th0 + (math.pi - 2 * th0) * k / 24), R * math.sin(th0 + (math.pi - 2 * th0) * k / 24)) for k in range(25)]
Aup = abs(shoelace(up)[0]); hh = R * math.sin(th0)
seg = Rg ** 2 * math.acos(hh / Rg) - hh * math.sqrt(Rg ** 2 - hh ** 2)
Vf = (Aup - seg) * Lf
for key, sgn in (('FIN-006', 1), ('FIN-010', -1)):
    for sd in 'RL':
        P = [(x, sgn * z) for x, z in up]
        S[f'{key}-{sd}'] = f"""// {key}-{sd} rib fairing (XPS), half-round R {R:.1f} mm (RIBF_R wing.py:897) about the rib axis with a 12.7 mm radius groove (wing.py:1328/1332), x length RIBF_X1-RIB_X0 = {Lf:.2f} mm (wing.py:898, 120; XH common.py:35), 25 arc points from th0 = asin(0.5/R) (wing.py:1325-1326), {'upper' if sgn > 0 else 'lower'} (z {'+' if sgn > 0 else '-'}).
// Own origin: rib axis (y = z = 0) at the start face; the sketch is on right_plane (sketch x = world y offset from the rib axis, sketch y = z); forward extrude runs +x (T158 probe). L and R are identical about the own origin.
sketch s(right_plane) {{ const p = polygon({pts_txt(P)}); }}
const body = new Extrude(s, {Lf:.3f}, {{ operation: "new", direction: "forward" }});
sketch g(right_plane) {{ const c = circle(0, 0, {Rg:.2f}); }}
const cut1 = new Extrude(g, {2 * Lf + 4:.3f}, {{ operation: "cut", direction: "symmetric", target: body }});
"""
        E[f'{key}-{sd}'] = dict(step=f'{key}-{sd}', vol=Vf, ext=[Lf, 2 * R * math.cos(th0), R - hh], mass=None)

# ---- 7. fixed trailing-edge strips (wing.py:1161-1166; strip15_loop wing.py:243-248; STRIP_Y0 common.py:169, STRIP15_Y1 wing.py:237, STRIPC_Y1 common.py:172)
lp = [(x * mm, z * mm) for x, z in w.strip15_loop()]
A15 = abs(shoelace(lp)[0]); L15 = (w.STRIP15_Y1 - c.STRIP_Y0) * mm; L16 = 2 * c.STRIPC_Y1 * mm
xs = [p[0] for p in lp]; zs = [p[1] for p in lp]
for sd in 'RL':
    S['WNG-015-' + sd] = f"""// WNG-015-{sd} fixed trailing-edge strip (XPS), polygon section from strip15_loop() (wing.py:243-248; {len(lp)} points, x,z in mm), length STRIP15_Y1 - STRIP_Y0 = {L15:.1f} mm (wing.py:237; common.py:169; loft with identical ends wing.py:1162, tape skin not modelled). Own origin: section in the xz plane as in the repo, start face at y = 0, axis along -y.
sketch s(front_plane) {{ const p = polygon({pts_txt(lp)}); }}
const body = new Extrude(s, {L15:.3f}, {{ operation: "new", direction: "forward" }});
"""
    E['WNG-015-' + sd] = dict(step='WNG-015-' + sd, vol=A15 * L15, ext=[max(xs) - min(xs), L15, max(zs) - min(zs)], mass=(A15 * L15 * 25e-6, 'XPS 25 kg/m3 foam only (wing.py:251); repo 2.3 g incl. tape and bond, BUILD-GUIDE-A.md:128'))
S['WNG-016'] = f"""// WNG-016 centre fixed trailing-edge strip (XPS): same section as WNG-015 (strip15_loop wing.py:243-248), symmetric about y = 0, total length 2 x STRIPC_Y1 = {L16:.1f} mm (common.py:172; wing.py:1166).
sketch s(front_plane) {{ const p = polygon({pts_txt(lp)}); }}
const body = new Extrude(s, {L16:.3f}, {{ operation: "new", direction: "symmetric" }});
"""
E['WNG-016'] = dict(step='WNG-016', vol=A15 * L16, ext=[max(xs) - min(xs), L16, max(zs) - min(zs)], mass=(A15 * L16 * 25e-6, 'XPS foam only; repo 1.3 g incl. tape (BUILD-GUIDE-A.md:129)'))

# ---- 8. material probes on the plug (effective density 1.42 g / 1257.27 mm3)
plug = open('native/WNG-003-C.cadl.txt').read()
base = plug.replace('{ operation: "new", direction: "forward" }', '{ operation: "new", direction: "forward"%s }')
M = {}
M['mat_opt_material'] = base % ', material: "PETG"'
M['mat_opt_density'] = base % ', density: 1129.4'
M['mat_fn_material'] = plug + '\nconst m = material("PETG", { density: 1129.4 });\n'
M['mat_fn_setMaterial'] = plug + '\nsetMaterial(body, { density: 1129.4 });\n'
M['mat_prop_assign'] = plug + '\nbody.material = "PETG";\n'
M['mat_colorOverride'] = plug + '\ncolorOverride({ color: "#00ff00", density: 1129.4 });\n'
M['mat_new_Material'] = plug + '\nconst m = new Material({ name: "PETG", density: 1129.4 });\n'
M['mat_param_density'] = plug + '\nconst density = parameter(1129.4, 1, 20000, 1);\n'

for k, v in S.items():
    open('native/' + k.replace('_hole', '_with_hole') + '.cadl.txt', 'w').write(v)
for k, v in M.items():
    open('native/PROBE_' + k + '.cadl.txt', 'w').write(v)
json.dump({**S, **M}, open('build_b2.json', 'w'), indent=1)
json.dump(E, open('exp_b2.json', 'w'), indent=1, default=float)
print(len(S), len(M), 'doubler hole a', {k: E[k]['note'] for k in E if 'note' in E[k]})
