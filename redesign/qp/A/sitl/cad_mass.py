"""cad_mass.py - mass properties of the AS-DRAWN aircraft from the CAD (QP-4 7.2 #2): CG, inertias about the CG, prop plane, elevon hinge inertia.
    python -I redesign/qp/A/sitl/cad_mass.py        -> cad_mass.json (read by a_plant.py)
Method: every part at its CAD volume centroid (declared lumps at their declared CG) as a point mass, plus the own inertia of the long parts
(wing core plate, spar, fin tubes and fairings, arms, bridge, elevons). Body axes of the plant: x forward (= -x_cad), y right, z down (= -z_cad);
the products of inertia (Ixz from the 6.6 mm CG height) are dropped, as in the plant. Masses are the CAD declared masses (basic, no growth).
T-335: the CAD now draws the pack at its flying position (TRIM_FLY aft of the forward stop). cg_x_m, cg_y_m, cg_z_m and I_cad_axes_kgm2 keep their old meaning (pack at the FORWARD stop, the zero of trim_m);
the block "flying" is the aircraft as drawn, pack at trim_fly_m.
Labels: EST except where the CAD part table cites a source."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(HERE, "..", "cad")
sys.path.insert(0, CAD)
import build_a as b          # noqa: E402
import a_model as m          # noqa: E402

cg = b.centroids()
items = []
for pid, p in m.PARTS.items():
    c = cg.get(pid) or p.get("cg")
    items.append((pid, p["mass_g"] / 1000.0, c))
M = sum(i[1] for i in items)
# T-335: the pack cells and the balance plug slide with the trim; the XT90 half on its lead stays on the skin (volume share, as the CAD centroid is a volume centroid)
_vx = 20.8e-3 * 9.9e-3 * m.XT90_L; _vp = m.PACK_L * m.PACK_W * m.PACK_H
PACK_SHIFT = m.TRIM_FLY * _vp / (_vp + _vx)
items_fwd = [(p, ms, (c[0] - PACK_SHIFT, c[1], c[2]) if p == "PWR-001" else c) for p, ms, c in items]


def point_props(its):
    """CG and point-mass inertias about the CG, CAD axes (x aft, y right, z up): diagonal terms only."""
    X = [sum(i[1] * i[2][k] for i in its) / M for k in range(3)]
    J = [0.0, 0.0, 0.0]
    for pid, mass, c in its:
        dx, dy, dz = c[0] - X[0], c[1] - X[1], c[2] - X[2]
        J[0] += mass * (dy * dy + dz * dz); J[1] += mass * (dx * dx + dz * dz); J[2] += mass * (dx * dx + dy * dy)
    return X, J


X, I = point_props(items_fwd)            # pack at the forward stop (meaning of the existing keys)
X_FLY, I_FLY = point_props(items)        # pack as drawn = flying
_I0 = list(I)                            # the own inertias of the long parts are added to I below; the same sums go on I_FLY
mass_of = lambda pid: m.PARTS[pid]["mass_g"] / 1000.0
# own inertias
mw = mass_of("WNG-001"); I[0] += mw * m.B ** 2 / 12; I[1] += mw * m.C ** 2 / 12; I[2] += mw * (m.B ** 2 + m.C ** 2) / 12
ms = mass_of("WNG-002"); I[0] += ms * m.B ** 2 / 12; I[2] += ms * m.B ** 2 / 12   # D-278: spar length = span B
if "WNG-016" in m.PARTS:      # D-279: centre strip, box L = 2 x STRIP16_Y1 x chord-aft, about its centroid
    mt = mass_of("WNG-016"); Ls = 2 * m.STRIP16_Y1; cs = m.C - m.XH
    I[0] += mt * Ls * Ls / 12; I[1] += mt * cs * cs / 12; I[2] += mt * (Ls * Ls + cs * cs) / 12
if "WNG-015-R" in m.PARTS:      # D-278: fixed TE strips: own inertia about their centroid (point mass already counted); box approx L x chord-aft
    for s in "RL":
        mt = mass_of("WNG-015-" + s); Ls = m.B / 2 - m.STRIP_Y0; cs = m.C - m.XH
        I[0] += mt * Ls * Ls / 12; I[1] += mt * cs * cs / 12; I[2] += mt * (Ls * Ls + cs * cs) / 12
for s in "RL":
    mt = mass_of("FIN-001-" + s); L = 2 * m.FIN_H; I[0] += mt * L * L / 12; I[1] += mt * L * L / 12
    mf = mass_of("FIN-004-" + s); h = 2 * m.FIN_H; cw = m.XFIN_T - m.XH
    I[0] += mf * h * h / 12; I[1] += mf * (cw * cw + h * h) / 12; I[2] += mf * cw * cw / 12
for t_, sgn in (("A", 1), ("B", -1)):     # D-202: two continuous arm tubes (A: UR-LL, B: LR-UL), each 2 x R_M long through the hub; direction (0, cos phi, +-sin phi)
    ma = mass_of("CGE-002-" + t_); L = 2 * m.R_M; uy, uz = m.YM / m.R_M, sgn * m.ZM / m.R_M
    k = ma * L * L / 12; I[0] += k; I[1] += k * (1 - uy * uy); I[2] += k * (1 - uz * uz)
mb = mass_of("CGE-004"); LB = m.BR_X1 - m.BR_X0; I[1] += mb * LB ** 2 / 12; I[2] += mb * LB ** 2 / 12   # D-202: bridge 114 mm (was 154)
for s in "RL":
    me = mass_of("WNG-006-" + s); ce = m.C - m.XH; span = m.ELEV_Y1 - m.ELEV_Y0
    I[0] += me * span * span / 12; I[1] += me * ce * ce / 12; I[2] += me * (span * span + ce * ce) / 12
# T-335 (docs/audits/2026-12-24-harness-cg-check.md s4, s5): own inertia of the harness rows about their centroid, and of the glass skins and fin ribs (boxes / thin tube, EST)
OWN = {}
_h = [0.0, 0.0, 0.0]
for _n, _g, _c in m.HRN_ROWS:
    dx, dy, dz = [_c[k] - m.HRN_CG[k] for k in range(3)]; _k = _g / 1000.0
    _h[0] += _k * (dy * dy + dz * dz); _h[1] += _k * (dx * dx + dz * dz); _h[2] += _k * (dx * dx + dy * dy)
OWN["harness"] = _h
_s = [0.0, 0.0, 0.0]
for _p, _ly, _lx in (("WNG-011", 2 * m.SKIN_Y, m.XH), ("WNG-012", 2 * m.SKIN_Y, 0.0), ("WNG-014-R", m.SKN2_Y[1] - m.SKN2_Y[0], m.XH), ("WNG-014-L", m.SKN2_Y[1] - m.SKN2_Y[0], m.XH)):
    _k = mass_of(_p); _s[0] += _k * _ly ** 2 / 12; _s[1] += _k * _lx ** 2 / 12; _s[2] += _k * (_ly ** 2 + _lx ** 2) / 12
OWN["glass skins"] = _s
_k = 2 * mass_of("FIN-002-R"); _l = m.RIB_X1 - m.RIB_X0; _r2 = (m.RIB_OD ** 2 + m.RIB_ID ** 2) / 8
OWN["fin ribs"] = [_k * _r2, _k * (_l ** 2 / 12 + _r2 / 2), _k * (_l ** 2 / 12 + _r2 / 2)]
for _v in OWN.values():
    for _i in range(3):
        I[_i] += _v[_i]
# prop plane: hub of the prop (motor frame x -0.0475 from the station along the motor axis)
hub = tuple(sum(m.mworld(st, (-0.0475, 0.0, 0.0))[k] for st in m.ST) / 4.0 for k in range(3))   # D-202: mean over the four stations (UR / LL at -6.5 mm, LR / UL at +6.5 mm in x)
# elevon hinge inertia (one elevon, about the hinge axis): foam + tape 8.5 g plate (ce wide), balance horn + lead
ce = m.C - m.XH
# T-346b (2026-12-24): elevon core CG and hinge inertia from the drawn section: glass skin (D-271, 8.0 g EST) spread over both faces and the nose, the rest over the section area.
# Before: a flat plate (m ce^2 / 3) with the CG typed at 0.35 ce, which do not agree with each other and are older than the glass skin.
_P = [(x * m.C, z * m.C) for x, z in m.COORDS]; _i = min(range(len(_P)), key=lambda k: _P[k][0])
def _zi(side, x):
    q = sorted(side)
    for (xa, za), (xb_, zb_) in zip(q, q[1:]):
        if xa <= x <= xb_:
            return za + (zb_ - za) * (x - xa) / ((xb_ - xa) or 1.0)
    return q[-1][1]
_N = 2000; _t = [abs(_zi(_P[:_i + 1], m.XH + ce * k / _N) - _zi(_P[_i:], m.XH + ce * k / _N)) for k in range(_N + 1)]
_w = [(0.5 if k in (0, _N) else 1.0) * ce / _N for k in range(_N + 1)]
_a0 = sum(w * t for w, t in zip(_w, _t)); _a1 = sum(w * t * ce * k / _N for k, (w, t) in enumerate(zip(_w, _t))); _a2 = sum(w * t * (ce * k / _N) ** 2 for k, (w, t) in enumerate(zip(_w, _t)))
_mg = 0.0080; _mf = mass_of("WNG-006-R") - _mg; _faces = _mg * 2 * ce / (2 * ce + _t[0])      # kg: glass skin; foam, tape, glue; glass on the two faces (the rest is on the nose at the hinge)
Ih_elevon = _mf * _a2 / _a0 + _faces * ce * ce / 3
_lead_g, _tab_g, _flk_g = m.bal_masses()   # T-335: lead net of its slots (20 mm ahead of the hinge), 2 carbon tabs (x -20 .. +15 mm about the hinge), 2 flock ties (x 0 .. +15 mm); caps sit on the wing, not the elevon
lead_kg, tab_kg, flk_kg = _lead_g / 1000, _tab_g / 1000, _flk_g / 1000
_xa, _xb = m.BAL_REACH, m.BAL_BURY
x_tab = (_xb - _xa) / 2                    # tab CG aft of the hinge (uniform plate, EST)
vx, vz = m.BAL_REACH, m.HINGE_Z - (m.HINGE_Z + m.BAL_DZ)
Ih_bal = lead_kg * (vx * vx + vz * vz) + tab_kg * (_xa ** 3 + _xb ** 3) / (3 * (_xa + _xb)) + flk_kg * _xb ** 2 / 3
# elevon CG offset from the hinge (+ aft) with and without the balance
xe = (_mf * _a1 / _a0 + _faces * ce / 2) / mass_of("WNG-006-R")   # T-346b: was typed 0.35 ce
mb_ = lead_kg + tab_kg + flk_kg
cg_off_unbal = xe
cg_off_bal = (mass_of("WNG-006-R") * xe - lead_kg * m.BAL_REACH + tab_kg * x_tab + flk_kg * _xb / 2) / (mass_of("WNG-006-R") + mb_)
I_FLY = [I_FLY[k] + I[k] - _I0[k] for k in range(3)]
out = dict(mass_basic_kg=M, cg_x_m=X[0], cg_y_m=X[1], cg_z_m=X[2],
           I_cad_axes_kgm2=dict(Ixx=I[0], Iyy=I[1], Izz=I[2]),
           motor_station_x_m=sum(m.mworld(st, (0.0, 0.0, 0.0))[0] for st in m.ST) / 4.0,      # T-364: arm end; the leaning thrust line starts here
           prop_hub_x_aft_of_LE_m=hub[0], motor_station_y=m.YM, motor_station_z=m.ZM, x_ground_m=m.X_GROUND, fin_y_m=m.YFIN, fin_h_m=m.FIN_H,
           elevon=dict(hinge_inertia_one_elevon_kgm2=Ih_elevon, hinge_inertia_balance_one_kgm2=Ih_bal, hinge_inertia_total_kgm2=Ih_elevon + Ih_bal,
                       cg_aft_of_hinge_unbalanced_m=cg_off_unbal, cg_aft_of_hinge_balanced_m=cg_off_bal, y0=m.ELEV_Y0, y1=m.ELEV_Y1, lim_deg=m.ELEV_LIM,
                       balance_mass_each_g=m.PARTS["WNG-007-R"]["mass_g"]),   # lead 9.9 + carbon tabs 0.44 + flock ties 0.58 g (T-335); caps are WNG-008, damper WNG-009/010,
           pack_x_m=list(m.PACK_X), trim_m=m.TRIM, trim_fwd_m=m.TRIM_FWD, trim_fly_m=m.TRIM_FLY,
           flying=dict(basic_g=M * 1000, cg_x_m=X_FLY[0], cg_y_m=X_FLY[1], cg_z_m=X_FLY[2], Ixx=I_FLY[0], Iyy=I_FLY[1], Izz=I_FLY[2]))   # T-335: pack at trim_fly_m; CAD axes, no growth
json.dump(out, open(os.path.join(HERE, "cad_mass.json"), "w"), indent=1)
sys.path.insert(0, os.path.join(HERE, ".."))
import planform_a   # T-145: refresh sitl/planform_a.json (SITL venv has no numpy) from the same CAD definition
if os.environ.get("A_SPAN") is None:
    planform_a.write_json(); _d = json.load(open(planform_a._JSON)); _d["default"] = "%.4f" % planform_a.B; json.dump(_d, open(planform_a._JSON, "w"), indent=1)
else:
    planform_a.write_json()
print(json.dumps(out, indent=1))
for _n, _v in OWN.items():
    print("own inertia added, %-11s Ixx %.3e  Iyy %.3e  Izz %.3e kg m2" % ((_n,) + tuple(_v)), file=sys.stderr)
print("harness CG (mm) %.1f %.1f %.1f" % tuple(1e3 * v for v in m.HRN_CG), file=sys.stderr)
