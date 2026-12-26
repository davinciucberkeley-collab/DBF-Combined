"""Concept A forward-flight aerodynamics and APC 9x4.5MR / X2216 (or MN2212) / pack model for a_plant.py (QP-3 SITL-FLIGHT). Pure stdlib.
Every constant is EST unless a source is named. Body frame FRD in cruise attitude: x nose (chord), y right wing, z belly. u, v, w = body velocity relative to the air.
Self test: python a_aero.py  (prints Vs, L/D at 17 m/s, trim, prop thrust and power vs airspeed)."""
import os, math, bisect
import a_apc_data as D

# T-336 (2026-12-24, audit E1-1, E1-3, E1-4, E1-12): elevon chord counted once, section Cm0 -0.007, drag area from params-A.json, motor and air density from params-A.json.
#   env A_AERO=d286 restores the constants of the D-286 round (elevon, Cm0, CD0, rho 1.225, X2216 resistance 0.089); env A_MOTOR=mn2212 gives the old motor; env A_DRAG or cfg drag = low | mid | high.
LEGACY = os.environ.get("A_AERO", "").lower() == "d286"
import json as _json
PA = _json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "params-A.json"), encoding="utf-8"))
def pv(group, key): return PA[group][key]["value"]
RHO = 1.225 if LEGACY else pv("env", "rho_kgm3")
# ---------------- planform. D-278 (T-143c): span and chord from the CAD (common.B, common.C) and S = the DRAWN planform common.wing_area_drawn()
# (0.22136 m2 at 0.95 m); was the typed S 0.22, b 0.90, c 0.245 (SIZING-A / sizing_a.py; 0.22 was the B x C rectangle, the drawn 0.90 m wing was 0.2034 m2). Fins 2 x 0.36 x 0.12.
# NOTE: only the A_AERO=d286 CD0 is calibrated to a fixed drag of 1.87 N at 17 m/s (MISSION s1); the default CD0 is the drag build-up (T-336).
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # redesign/qp/A (planform_a.py)
import planform_a as _pf
S_W, B_W, C_W = _pf.S, _pf.B, _pf.C
AR = B_W ** 2 / S_W
CLA = 2 * math.pi * AR / (2 + math.sqrt(4 + AR ** 2))     # finite-wing lift slope per rad (Helmbold), EST: about 3.7
CLMAX = 0.75                                               # MISSION.md s1 (EST); Vs 12.19 m/s at 1.50 kg
ASTALL, WSTALL = math.radians(17.0), 0.03                  # attached-to-plate blend centre and width, rad (EST, tuned so peak CL = CLMAX)
PCLIP = 12                                                  # soft clip sharpness of the attached CL curve
CDW = 2.0                                                  # plate Cd for the post-stall branch (sizing 2.0-2.05; identical to the hover plant)
# CD0 calibrated to MISSION.md s1: L/D 7.19 at CL 0.352 (1.37 kg, 17 m/s) with e = 0.8
E_OSW = 0.8
def drag_area(case):
    """parasite drag area, m2: sum of area x Cd over params-A.json drag.items (the CL-A-DRAG-AREA sum), column low | mid | high."""
    k = {"low": 2, "mid": 3, "high": 4}[case]
    return sum(r[1] * r[k] for r in pv("drag", "items"))
DRAG = os.environ.get("A_DRAG", "mid").lower()
def set_drag(case):
    global CD0, DRAG
    DRAG = case; CD0 = drag_area(case) / S_W
if LEGACY: CD0 = 1.87 / (0.5 * 1.20 * 17 ** 2 * S_W) - 0.352 ** 2 / (math.pi * E_OSW * AR)
else: set_drag(DRAG)
SM = 0.065                                                 # static margin MASS-GATE: AC 0.065 c behind the CG (replaced by the CAD CG below: NP 40.7 mm EST, CAD.md s4)
import json as _json, os as _os
_cp = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "cad_mass.json")
CADM = _json.load(open(_cp)) if _os.path.exists(_cp) else None
NP_X = float(_os.environ.get('A_NP_X', 0.0459))   # D-280 (T-145): NP 45.9 mm EST = D-265 method on the drawn 0.95 m planform (was 0.0470 at D-265; 0.0382 before)             # neutral point aft of the LE, m (SIZING-A, EST; the M5 CG breadboard measures it); AM-084: env A_NP_X for the NP bracket runs
CG_X = CADM["cg_x_m"] if CADM else 0.0246
if CADM: SM = (NP_X - CG_X) / C_W
CM0 = 0.008 if LEGACY else -0.007                                                # S5010 section Cm0 about c/4, +0.0080 (aerodesign.de profile_s.htm, read 2026-11-15; own panel check 0.007, aero_s5010.py); D-195. T-336: -0.007 = viscous section value at cruise lift, NeuralFoil -0.0067 to -0.0071 (audit E1-4, verification V1)
A0 = math.radians(-0.52)                                   # S5010 zero-lift angle, -0.52 deg (same table; own panel check -0.51 deg); wing CL = CLA (alpha - A0)
CMQ, CLP = -1.0, -0.30                                     # pitch and roll damping, nondimensional (EST: thin-airfoil -pi/2 reduced for AR; Helmbold-type Clp)
CLB = -0.04                                                # dihedral effect per rad (EST)
# ---------------- elevons (EST, not in REQUIREMENTS-A or SIZING-A: only "2 elevons")
EL_CF = 0.25                                               # chord fraction (K09-L wing.elevon.chord_frac scale, EST)
EL_Y0, EL_Y1 = 0.04, 0.35                                  # span stations each side, m: the drawn elevon (CAD a_model.py ELEV_Y0/Y1; fin root at 0.34-0.38). QP-4 fold-in, BOARD s1 item 3 (was 0.10-0.40); QP-4 FIXES item 2: 0.34 -> 0.35
EL_S = 2 * (EL_Y1 - EL_Y0) * EL_CF * C_W                   # both elevons, m2
EL_TAU = 0.5                                               # flap effectiveness tau at cf/c 0.25 (thin airfoil)
# T-336 (audit E1-3): EL_TAU already accounts for the 25 % flap chord, so the lift uses the full-chord wing strip in front of the elevons, not EL_S. The lift acts at the wing quarter chord; the
#   camber change adds a section moment EL_CMD about it. Roll arm EL_YR 0.148 m (V1: lifting line x 0.75 for real flow). Checks per rad: pitch about the CG 0.489 (V1 0.507), roll 0.203 (V1 0.203).
CLD = CLA * EL_TAU * (EL_S / S_W if LEGACY else 2 * (EL_Y1 - EL_Y0) * C_W / S_W)      # dCL per rad of mean deflection, EST
EL_CMD = 0.0 if LEGACY else -0.31                          # dCm about c/4 per rad, TE down positive: -0.413 x 0.75 (audit E1-3), EST
def _el_x(cg): return -(0.875 * C_W - cg) if LEGACY else -(0.25 * C_W - cg)
EL_X = _el_x(CG_X)                                         # point of action of the elevon lift, m forward of the CG (negative = aft); D-286: elevon centroid 0.875 c
EL_Y = 0.5 * (EL_Y0 + EL_Y1) if LEGACY else 0.148          # roll arm, m (T-336)
EL_MAX = math.radians(20.0)                                # physical stops +-20 deg = CAD ELEV_LIM (QP-4 fold-in, BOARD s1 item 3; was 25). Plant needs a re-run: roll arm 0.19 vs 0.25 m
EL_RATE = math.radians(300.0)                              # servo rate limit (ES3352HV 0.1 s / 60 deg class), EST
EL_LAG = 0.04                                              # s
EL_IH = CADM["elevon"]["hinge_inertia_total_kgm2"] if CADM else 1.1e-5   # one elevon about its hinge incl. D-187 balance horn + 10.7 g lead (cad_mass.py), kg m2; plant has no hinge dynamics: servo torque check in fwd_checks.py

def set_cg(x):
    """Re-reference the aerodynamic arms to a CG at x aft of the LE (pack trim runs)."""
    global SM, EL_X, FIN_X, CG_X
    CG_X = x; SM = (NP_X - x) / C_W; EL_X = _el_x(x); FIN_X = -(0.24 - x)
POSTSTALL_EL = 0.30                                        # elevon effectiveness in separated flow, EST (B3 K09-L uses its own curve)
SLIP = 0.0                                                 # fraction of the prop-wash dynamic pressure the elevons see; the props are above and below the wing plane (z +-0.156 m),
#                                                            gap about 0.04 m, so 0 by default (no credit, as K09-L and sizing). Sensitivity via cfg.
# ---------------- fins
FIN_S = 2 * 0.36 * 0.12
FIN_X = -(0.24 - CG_X)                                   # fin centre, m forward of CG (aft = negative), as a_plant.py
CLAF = 2.5                                                 # effective fin lift slope per rad (AR 3, wing as end plate), EST
CDF = 2.0
HINGE_CH = -0.60                                           # hinge-moment coefficient per rad of deflection (EST), for the servo check

def clip(x, a, b): return a if x < a else (b if x > b else x)
def sgn(x): return 1.0 if x >= 0 else -1.0

def cl_att(a):
    x = CLA * (a - A0) / CLMAX
    return CLMAX * x / (1 + abs(x) ** PCLIP) ** (1.0 / PCLIP)

def fatt(a, u):
    if u <= 0: return 0.0
    z = (abs(a) - ASTALL) / WSTALL
    return 0.0 if z > 40 else 1.0 / (1.0 + math.exp(z))

def airframe(u, v, w, p, q, r, dl, dr, wash=0.0):
    """Forces (N) and moments (N m) about the CG in body axes for wing + elevons + fins. dl, dr elevon deflection, rad, TE down positive.
    wash = extra dynamic-pressure velocity squared seen by the elevons (m2/s2). Returns F, T, diag dict."""
    V2 = u * u + w * w; V = math.sqrt(V2)
    a = math.atan2(w, u)
    qb = 0.5 * RHO * V2
    f = fatt(a, u)
    dm = 0.5 * (dl + dr)
    # ---- wing, attached branch at the AC
    cl = cl_att(a); cd = CD0 + cl * cl / (math.pi * E_OSW * AR) + 0.08 * dm * dm
    L = qb * S_W * cl; Dg = qb * S_W * cd
    sa, ca = math.sin(a), math.cos(a)
    Fx_a = L * sa - Dg * ca; Fz_a = -L * ca - Dg * sa
    # ---- wing, plate branch (identical to the hover plant): normal force on the z component, small axial force
    # plate normal coefficient: Cd90 sin^2(alpha), with a soft-stall plateau 0.55 for attached-side flow (EST: foam wing does not drop to a bare plate)
    cnp = max(CDW * math.sin(a) ** 2, 0.55 if u > 0 else 0.0)
    Fz_p = -qb * S_W * cnp * sgn(w) if V > 1e-6 else 0.0
    Fx_p = -0.5 * RHO * S_W * 0.10 * abs(u) * u
    Fx = f * Fx_a + (1 - f) * Fx_p; Fz = f * Fz_a + (1 - f) * Fz_p
    x_ac = -SM * C_W; x_cp = -(0.5 * C_W - 0.0246)
    ycp = -0.25 * B_W * clip(-v / (2.75 * abs(w) + 1e-6) * -1.0, -1.0, 1.0) if abs(w) > 1e-3 else 0.0
    ycp = -0.25 * B_W * clip((-v) / (2.75 * abs(w) + 1e-6), -1.0, 1.0) if abs(w) > 1e-3 else 0.0
    # moments: attached force at AC, plate force at CP; r x F with r = (x, y, 0): Mx = y Fz, My = -x Fz (+ z Fx = 0)
    Mx = (1 - f) * ycp * Fz_p
    My = -x_ac * f * Fz_a - x_cp * (1 - f) * Fz_p
    My += f * (CM0 * qb * S_W * C_W)
    # damping and dihedral effect (attached part only)
    if V > 1.0:
        My += f * CMQ * qb * S_W * C_W * (q * C_W / (2 * V))
        Mx += f * CLP * qb * S_W * B_W * (p * B_W / (2 * V))
        beta = math.asin(clip(v / max(V, 1e-3), -1, 1))
        Mx += f * CLB * qb * S_W * B_W * beta
    # ---- elevons: normal force changes at the elevon centroid; effectiveness falls in separated flow
    fe = POSTSTALL_EL + (1 - POSTSTALL_EL) * f
    qe = 0.5 * RHO * (V2 + wash)
    FzR = -qe * S_W * CLD * dr * 0.5 * fe; FzL = -qe * S_W * CLD * dl * 0.5 * fe
    Fz += FzR + FzL
    My += -EL_X * (FzR + FzL) + EL_CMD * qe * S_W * C_W * dm * fe
    Mx += EL_Y * FzR - EL_Y * FzL
    Fx += -0.5 * qe * S_W * 0.04 * (abs(dl) + abs(dr)) * 0.0   # elevon drag already in 0.08 dm^2
    # ---- fins: velocity at the fin includes the yaw rate (rotation about z_b is r)
    vf = v + r * FIN_X
    fa = fatt_f(vf, u)
    qf = 0.5 * RHO * (u * u + vf * vf)
    bf = math.atan2(vf, abs(u) + 1e-6)
    cy = CLAF * clip(bf, -0.35, 0.35)
    Fy_att = -qf * FIN_S * cy
    Fy_pl = -0.5 * RHO * FIN_S * CDF * abs(vf) * vf
    Fy = fa * Fy_att + (1 - fa) * Fy_pl
    Mz = FIN_X * Fy            # r x F: Mz = x Fy - y Fx
    # ---- hinge moment on one elevon (both alike), N m, for the servo check
    ce = EL_CF * C_W; se = (EL_Y1 - EL_Y0) * ce
    hing = abs(HINGE_CH) * qe * se * ce * max(abs(dl), abs(dr))
    return (Fx, Fy, Fz), (Mx, My, Mz), dict(alpha=a, V=V, cl=cl, f=f, hinge=hing)

def fatt_f(vf, u):
    if u <= 0: return 0.0
    z = (abs(math.atan2(vf, u)) - math.radians(18)) / 0.06
    return 0.0 if z > 40 else 1.0 / (1.0 + math.exp(z))

# ---------------- APC 9x4.5MR, MN2212 KV780, pack
# T-336 (audit E1-12): SunnySky X2216 V3 880KV from params-A.json `prop` is the default (Rm 0.106 = winding 0.089 + phase leads); A_MOTOR=mn2212 gives the MN2212 KV780 of the old runs.
MOTOR = os.environ.get("A_MOTOR", "x2216").lower()
DIA = pv("prop", "dia_m")
if MOTOR == "mn2212": KV, RM, I0 = 780.0, 0.173, 0.5
else: KV, RM, I0 = pv("prop", "kv"), (0.089 if LEGACY else pv("prop", "rm_ohm")), pv("prop", "i0_a")
KT = 60 / (2 * math.pi * KV)
DER = pv("prop", "derate")          # thrust derate (same rpm, same power)
DOWNLOAD = pv("prop", "download")   # slipstream download

def _interp(xs, ys, x):
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]:
        k = (ys[-1] - ys[-4]) / (xs[-1] - xs[-4]); return ys[-1] + k * (x - xs[-1])   # linear extrapolation into windmilling (EST)
    i = bisect.bisect_right(xs, x); t = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[i - 1] + t * (ys[i] - ys[i - 1])

def ct_cp(J, rpm):
    ks = D.RPMS
    rpm = clip(rpm, ks[0], ks[-1])
    i = max(0, min(len(ks) - 2, bisect.bisect_right(ks, rpm) - 1)); t = (rpm - ks[i]) / (ks[i + 1] - ks[i])
    c = [(_interp(D.J[k], D.CT[k], J), _interp(D.J[k], D.CP[k], J)) for k in (ks[i], ks[i + 1])]
    return c[0][0] + t * (c[1][0] - c[0][0]), c[0][1] + t * (c[1][1] - c[0][1])

def prop_at(rpm, V):
    n = rpm / 60.0; J = V / (n * DIA) if n > 1 else 0.0
    ct, cp = ct_cp(clip(J, 0.0, 1.0), rpm)         # J limited to 1.0: windmilling drag beyond the table is held (EST)
    T = ct * RHO * n * n * DIA ** 4
    Q = cp * RHO * n * n * DIA ** 5 / (2 * math.pi)       # P = Cp rho n^3 D^5, Q = P / (2 pi n)
    return T, Q

def motor_solve(Vm, V):
    """terminal voltage Vm (duty x bus) and axial airspeed V -> rpm, thrust (APC table N), shaft torque, phase current."""
    if Vm <= 0.05: return 0.0, 0.0, 0.0, 0.0
    lo, hi = 300.0, 16000.0
    for _ in range(45):
        n = 0.5 * (lo + hi); T, Q = prop_at(n, V); i = Q / KT + I0; vv = n / KV + i * RM
        lo, hi = (n, hi) if vv < Vm else (lo, n)
    n = 0.5 * (lo + hi); T, Q = prop_at(n, V); i = Q / KT + I0
    if i < 0:          # free-wheeling: ESC does not regenerate; solve Q = -Kt I0 (no phase current beyond the iron loss)
        lo2, hi2 = 300.0, 16000.0
        for _ in range(45):
            m = 0.5 * (lo2 + hi2); T2, Q2 = prop_at(m, V)
            lo2, hi2 = (m, hi2) if Q2 < -KT * I0 else (lo2, m)
        n = 0.5 * (lo2 + hi2); T, Q = prop_at(n, V); i = 0.0
    return n, T, Q, i

VM_MAX, VM_STEP, V_MAX, V_STEP = 17.5, 0.25, 40.0, 2.0
_GRID = None
def grid():
    global _GRID
    if _GRID is None:
        nv = int(VM_MAX / VM_STEP) + 1; na = int(V_MAX / V_STEP) + 1
        _GRID = [[motor_solve(i * VM_STEP, j * V_STEP) for j in range(na)] for i in range(nv)]
    return _GRID

def motor(Vm, V):
    """bilinear lookup -> (rpm, T table N, Q N m, I phase A)"""
    g = grid()
    x = clip(Vm / VM_STEP, 0, len(g) - 1.001); y = clip(V / V_STEP, 0, len(g[0]) - 1.001)
    i, j = int(x), int(y); fx, fy = x - i, y - j
    a, b, c, d = g[i][j], g[i + 1][j], g[i][j + 1], g[i + 1][j + 1]
    return tuple((a[k] * (1 - fx) + b[k] * fx) * (1 - fy) + (c[k] * (1 - fx) + d[k] * fx) * fy for k in range(4))

if __name__ == "__main__":
    print("CLA %.2f /rad, CD0 %.4f, CLD %.3f /rad, elevon area %.4f m2, CLmax of the blended curve:" % (CLA, CD0, CLD, EL_S))
    for a in (0, 4, 8, 11, 13, 15, 17, 20, 25, 30, 45, 60, 90):
        F, T, dg = airframe(10 * math.cos(math.radians(a)), 0, 10 * math.sin(math.radians(a)), 0, 0, 0, 0, 0)
        L = -F[2] * math.cos(math.radians(a)) + F[0] * math.sin(math.radians(a)); qS = 0.5 * RHO * 100 * S_W
        print("alpha %2d: CL %.3f  CN-ish Fz/qS %.3f  Cm %.4f" % (a, L / qS, -F[2] / qS, T[1] / (qS * C_W)))
    for m in (1.381, 1.50):
        W = m * 9.807
        # Vs: V where max over alpha of L = W
        def Lmax(V):
            return max((-airframe(V * math.cos(math.radians(a)), 0, V * math.sin(math.radians(a)), 0, 0, 0, 0, 0)[0][2] * math.cos(math.radians(a))
                        + airframe(V * math.cos(math.radians(a)), 0, V * math.sin(math.radians(a)), 0, 0, 0, 0, 0)[0][0] * math.sin(math.radians(a))) for a in [x * 0.5 for x in range(0, 60)])
        lo, hi = 5.0, 30.0
        for _ in range(40):
            mid = 0.5 * (lo + hi); lo, hi = (mid, hi) if Lmax(mid) < W else (lo, mid)
        print("m %.3f: model Vs %.2f m/s (MISSION 11.70 / 12.19), 1.3 Vs %.2f" % (m, lo, 1.3 * lo))
        V = 17.0; qS = 0.5 * 1.2 * V * V * S_W; cl = W / qS
        print("   at 17 m/s: CL %.3f; trim drag from the model: " % cl, end="")
        lo, hi = 0.0, 15.0
        for _ in range(40):
            al = math.radians(0.5 * (lo + hi)); F = airframe(V * math.cos(al), 0, V * math.sin(al), 0, 0, 0, 0, 0)[0]
            Lf = -F[2] * math.cos(al) + F[0] * math.sin(al); lo, hi = (0.5 * (lo + hi), hi) if Lf < W else (lo, 0.5 * (lo + hi))
        al = math.radians(lo); F = airframe(V * math.cos(al), 0, V * math.sin(al), 0, 0, 0, 0, 0)[0]
        Dr = -F[0] * math.cos(al) - F[2] * math.sin(al)
        print("alpha %.1f deg, drag %.2f N, L/D %.2f" % (lo, Dr, W / Dr))
    print("APC 9x4.5MR x0.93 x0.97 thrust per motor (N) at airspeed, duty 0.35..0.9, bus 14.9 V:")
    for V in (0, 5, 10, 15, 17, 20):
        row = []
        for duty in (0.35, 0.5, 0.7, 0.9):
            n, T, Q, i = motor(duty * 14.9, V); row.append("%.2f N %.0f rpm %.1f A" % (T * DER * DOWNLOAD, n, i))
        print("  V %2d:" % V, " | ".join(row))
