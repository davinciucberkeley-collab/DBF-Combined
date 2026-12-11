"""F4 follow-up 2: does the attitude / rate loop couple with the cage flex modes (9-11 Hz, STRUCTURES iteration 2)?
Takes the iteration-2 FE (qp/A/structures fe_a.py + iter2_eval.py CFG, free-free, kd / nom / hi corners), builds the modal transfer function
 motor-pair torque (N m) -> body rate at the IMU node (rigid modes + flexible modes, damping zeta), closes the A.param rate loop around it
(P, I, D, D filter, gyro LPF, motor lag, delay) and reports closed-loop stability, gain margin, peak sensitivity, with and without a notch.
python -I fu_cage.py   (numpy, scipy; about 1 min).  All EST: FE inputs are STRUCTURES EST, zeta 1 % is a guess, T_full / lag / delay are plant EST.
Axes: copter pitch = about y (spar), lever arm Z_M, input = x-force pairs on the motors at +-z; copter roll = about z (belly), arm Y_M.
T-089 (2026-11-22): `configure("t089")` switches the plant constants to the current configuration (SunnySky X2216 V3 880KV on APC 9x4.5MR, Q_M_SPIN_MAX 1.0, prop_a.py T-083 model;
the FE frames come from the caller, see mechanism/out/T089_data/t089_gm.py).  The import default is the legacy "iter2" configuration (MN2212 aero via a_aero.motor, spin cap 0.90, KQ 0.0204),
so fu_cage.py, iter3_run.py and iter3_gmwindow.py reproduce the earlier numbers unchanged (copy of the pre-T-089 file: mechanism/out/T089_data/fu_cage_pre_t089.py)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "structures")); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np
import fe_a
from iter2_eval import FIN
import a_aero as AE

CFG = dict(spar_tube=(12e-3, 10e-3), arm_tube=(12e-3, 10e-3), rib_tube=(14e-3, 12e-3), bridge_cfg="single+V", bridge_tube=(12e-3, 10e-3),
           vtube=(6e-3, 4.5e-3), bridge_yv=0.30, fin_strip=None, fin_tube=(16e-3, 14e-3, 3e-3, 0.055), x_fin=0.294, foot_pad_m=0.0025)
CANT_DEG = 17.0     # D-189 (was 16, D-184): motor cant, deg
YM, ZM = fe_a.Y_M, fe_a.Z_M
RATE = dict(pit=dict(P=0.25, I=0.25, D=0.004, arm=ZM, dof=4), rll=dict(P=0.25, I=0.25, D=0.004, arm=YM, dof=5),
            yaw=dict(P=0.37, I=0.04, D=0.0, arm=math.hypot(YM, ZM) * math.sin(math.radians(CANT_DEG)) + 0.0204, dof=3, flte=2.5))   # A.param section 3
FLTD = 32.0; GYRO_LPF = 40.0; TAU_M = 0.04; DELAY = 0.004     # Q_A_RAT_*_FLTD, INS_GYRO_FILTER, plant TAU_M (EST), DShot + loop delay (EST)
rpm, T, Q, I = AE.motor(0.90 * 16.0, 0.0); TFULL = T * AE.DER * AE.DOWNLOAD   # per-motor full-scale thrust (0.90 cap, 16 V bus, x0.93 x0.97), N


CANT_TAN = True
KQ_SHAFT = 0.0204   # prop torque / thrust, m (a_plant.py KQ: sizing 65 N mm at 3.19 N, MN2212 era); used in modal() and the yaw arm
CONFIG = "iter2"
A_PARAM_D191_ORIG = {"pit": dict(gyro_lpf=60, fltd=60, P=0.12, D=0.0012), "rll": dict(gyro_lpf=60, fltd=32, P=0.20, D=0.003), "yaw": dict(gyro_lpf=60, fltd=32, P=0.37)}   # A.param lines 103-113, 189 (D-191), as iter3_run.py SET (kept for the record)
def ap_notch_q(f, bw):
    """ArduPilot NotchFilter::calculate_A_and_Q (libraries/Filter/NotchFilter.cpp, ArduPilot master,
    https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/Filter/NotchFilter.cpp, read 2026-12-05):
    octaves = 2 log2(f / (f - BW/2)), Q = sqrt(2^oct) / (2^oct - 1); depth at the centre A^2 = 10^(-ATT/20)."""
    o = 2.0 * math.log2(f / (f - bw / 2.0)); return math.sqrt(2.0 ** o) / (2.0 ** o - 1.0)


NOTCH_D274 = (120.0, ap_notch_q(120.0, 40.0), 10 ** (-30.0 / 20.0))   # D-274 (T-133 F14): A.param INS_HNTC2_* fixed gyro notch FREQ 120 Hz, BW 40 Hz (firmware Q 2.73; T-133 phase 2 p2 used q = FREQ / BW = 3.0, corrected in the review fixes, p3), ATT 30 dB (depth 10^(-ATT/20)); filters every gyro axis


def hntch_bank(throttle, freq=115.0, ref=0.42, bw=30.0, att=40.0, harmonics=(1, 2), fm_rat=1.0):
    """T-135 (N-M4): A.param INS_HNTCH (MODE 1 throttle tracking) as a list of (f, q, depth) notches.
    Tracking law AP_Vehicle::update_throttle_notch: f = FREQ * sqrt(max(0, throttle_out) / REF) (libraries/AP_Vehicle/AP_Vehicle.cpp, ArduPilot master,
    https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Vehicle/AP_Vehicle.cpp, read 2026-12-05).
    HarmonicNotchFilter::set_center_frequency (libraries/Filter/HarmonicNotchFilter.cpp, same date): harmonic n at n f; minimum n x FREQ x FM_RAT
    (FM_RAT default 1.0); below the minimum the centre is held at the minimum and A fades linearly to 1 (no notch) at 0.25 x minimum.
    Q and A from NotchFilter::calculate_A_and_Q at FREQ / BW (same Q for every harmonic); ATT default 40 dB (INS_HNTCH_ATT not set in A.param)."""
    f0 = freq * math.sqrt(max(0.0, throttle) / ref); q = ap_notch_q(freq, bw); A = 10 ** (-att / 40.0); out = []
    for n in harmonics:
        fn, fmin = n * f0, n * freq * fm_rat
        if fn < 0.25 * fmin: continue
        a = A if fn >= fmin else A + (1.0 - A) * (fmin - fn) / (fmin - 0.25 * fmin)
        out.append((max(fn, fmin), q, a * a))
    return out
# D-274: the model parameter set now matches A.param after T-133: fixed notch on all three axes (notch2) and Q_A_RAT_RLL_FLTD 32 -> 20. The throttle-tracking INS_HNTCH bank (A.param INS_HNTCH_*) IS modelled since T-135 (hntch_bank above, BW 30, throttle 0.42-1.00; not run below 0.42, down to Q_M_SPIN_MIN 0.23, where the notch fades).
A_PARAM_D191 = {"pit": dict(gyro_lpf=60, fltd=60, P=0.12, D=0.0012, notch2=NOTCH_D274), "rll": dict(gyro_lpf=60, fltd=20, P=0.20, D=0.003, notch2=NOTCH_D274), "yaw": dict(gyro_lpf=60, fltd=32, P=0.37, notch2=NOTCH_D274)}
A_PARAM_D274 = A_PARAM_D191   # name for the D-274 flight set; A_PARAM_D191_ORIG is the D-191 record (T-091 / T-115 / T-089 scripts read it)


def configure(name):
    """name 'iter2' (legacy: MN2212 aero, spin cap 0.90, KQ 0.0204) or 't089' (X2216 V3 880KV / APC 9x4.5MR, spin cap 1.0, KQ from the same model).  Sets TFULL, KQ_SHAFT, RATE['yaw']['arm']."""
    global TFULL, KQ_SHAFT, CONFIG
    if name == "iter2":
        rpm_, T_, Q_, I_ = AE.motor(0.90 * 16.0, 0.0); TFULL = T_ * AE.DER * AE.DOWNLOAD; KQ_SHAFT = 0.0204
    elif name == "t089":
        sys.path.insert(0, os.path.join(HERE, ".."))
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): import prop_a as PA      # T-083 propulsion model: X2216 V3 880KV (Kv 880, Rm 89 mohm, I0 0.5 A), APC 9x4.5MR static rows
        n_, I_, th_, pw_ = PA.run(1.00 * 16.0)                                      # spin cap 1.0 (A.param Q_M_SPIN_MAX, T-083) x 16.0 V bus (as the 0.90 x 16 V of the legacy line)
        TFULL = th_ * PA.DER * AE.DOWNLOAD                                          # x0.93 derate x0.97 download, as the legacy line
        KQ_SHAFT = (pw_ / (n_ * 2 * math.pi / 60)) / (th_ * PA.DER)                  # prop torque / delivered thrust at that point (same power, thrust derated)
    else: raise ValueError(name)
    RATE["yaw"]["arm"] = math.hypot(YM, ZM) * math.sin(math.radians(CANT_DEG)) + KQ_SHAFT
    CONFIG = name


def modal(F, node, dof_out, torque_split):
    idx = F._idx; V = F._V; K = F._K
    lam = np.einsum("ij,ij->j", V, K @ V)                 # V^T K V (V is M-orthonormal from eigh)
    mot = [m for m in idx if (m.startswith("m+") or m.startswith("m-")) and ">" not in m]
    b = np.zeros(V.shape[0])
    for m in mot:
        sy = 1 if m[1] == "+" else -1; sz = 1 if m[3] == "+" else -1
        q = torque_split(sy, sz)                                           # x-force on this motor (N per N m of demanded torque)
        b[6 * idx[m]] += q
        if CANT_TAN:                                                       # cant CANT_DEG: the tangential (swirl) component acts in y, z (derivation in the report)
            rho = math.hypot(YM, ZM); tc = math.tan(math.radians(CANT_DEG))
            b[6 * idx[m] + 1] += -q * tc * sy * ZM / rho; b[6 * idx[m] + 2] += q * tc * sz * YM / rho
            b[6 * idx[m] + 3] += sy * sz * KQ_SHAFT * q                    # shaft reaction torque about x (KQ_SHAFT m, plant)
    gin = V.T @ b; gout = V[6 * idx[node] + dof_out, :]
    return np.sqrt(np.maximum(lam, 0.0)) / (2 * math.pi), gin * gout


def ss_series(s1, s2):
    """series connection, y = s2(s1(u)); each = (A, B, C, D)"""
    A1, B1, C1, D1 = s1; A2, B2, C2, D2 = s2; n1, n2 = A1.shape[0], A2.shape[0]
    A = np.block([[A1, np.zeros((n1, n2))], [B2 @ C1, A2]]); B = np.vstack([B1, B2 @ D1]); C = np.hstack([D2 @ C1, C2]); D = D2 @ D1
    return A, B, C, D


def ss_par(s1, s2):
    A1, B1, C1, D1 = s1; A2, B2, C2, D2 = s2; n1, n2 = A1.shape[0], A2.shape[0]
    return (np.block([[A1, np.zeros((n1, n2))], [np.zeros((n2, n1)), A2]]), np.vstack([B1, B2]), np.hstack([C1, C2]), D1 + D2)


def tfss(num, den):
    from scipy.signal import tf2ss
    A, B, C, D = tf2ss(np.atleast_1d(num), np.atleast_1d(den)); return A, B, C, D


def plant(modes, zeta):
    """theta_dot / M: parallel modal sum (rigid f < 1 Hz is g / s since theta_dot = s theta, theta = g / s^2)"""
    sysm = None
    for f, g in modes:
        w = 2 * math.pi * f
        blk = tfss([g], [1.0, 0.0]) if f < 1.0 else tfss([g, 0.0], [1.0, 2 * zeta * w, w * w])
        sysm = blk if sysm is None else ss_par(sysm, blk)
    return sysm


def loop(modes, ax, zeta=0.01, notch=None, tfull_scale=1.0, kscale=1.0, gyro_lpf=GYRO_LPF, fltd=FLTD, P=None, D=None, notch2=None, notches=()):
    r = RATE[ax]; kt = 2 * TFULL * tfull_scale * r["arm"] * kscale      # N m per unit controller output (mixer factors +-0.5, four motors)
    A, B, C, Dm = plant(modes, zeta); sysl = (A, B * kt, C, Dm)
    p = r["P"] if P is None else P; d_ = r["D"] if D is None else D
    wd = 2 * math.pi * fltd
    # PID with first-order D filter: P + I/s + D s wd/(s + wd)
    cn = np.polyadd(np.polyadd(p * np.polymul([1, 0], [1 / wd, 1]), r["I"] * np.array([1 / wd, 1])), d_ * np.polymul([1, 0], [1, 0]))
    ctrl = tfss(cn, np.polymul([1, 0], [1 / wd, 1]))
    wg = 2 * math.pi * gyro_lpf
    chain = [ctrl, tfss([wg * wg], [1, math.sqrt(2) * wg, wg * wg]), tfss([1.0], [TAU_M, 1.0]), tfss([-DELAY / 2, 1.0], [DELAY / 2, 1.0])]
    for nt in (notch, notch2) + tuple(notches):      # notches: extra (f, q, depth) list, e.g. the INS_HNTCH harmonic bank (hntch_bank)
        if nt:
            fn, q, depth = nt; wn = 2 * math.pi * fn                      # notch: (s^2 + depth (wn/q) s + wn^2) / (s^2 + (wn/q) s + wn^2)
            chain.append(tfss([1, depth * wn / q, wn * wn], [1, wn / q, wn * wn]))
    sysL = sysl
    if r.get("flte"): chain.insert(0, tfss([1.0], [1 / (2 * math.pi * r["flte"]), 1.0]))     # yaw error filter (ArduPilot default Q_A_RAT_YAW_FLTE 2.5 Hz)
    for blk in chain: sysL = ss_series(sysL, blk)
    return sysL


def maxre(sysL, k=1.0):
    A, B, C, D = sysL
    return float(np.max(np.linalg.eigvals(A - k * (B @ C)).real))


def freq(sysL, w):
    A, B, C, D = sysL; n = A.shape[0]
    return np.array([(C @ np.linalg.solve(1j * x * np.eye(n) - A, B))[0, 0] + D[0, 0] for x in w])


def margins(sysL):
    up = float("inf"); lo = 0.0
    for k in np.geomspace(1.0, 100, 300):
        if maxre(sysL, k) >= -1e-9: up = float(k); break
    for k in np.geomspace(1.0, 0.01, 300):
        if maxre(sysL, k) >= -1e-9: lo = float(k); break
    w = 2 * math.pi * np.geomspace(0.3, 200, 3000); L = freq(sysL, w); Ms = float(np.max(1 / np.abs(1 + L)))
    a = np.abs(L); cr = [float(w[i] / 2 / math.pi) for i in range(1, len(w)) if (a[i - 1] - 1) * (a[i] - 1) < 0]
    band = (w / 2 / math.pi > 3) & (w / 2 / math.pi < 30); pk = float(np.max(a[band]))
    return up, lo, Ms, cr, pk


def cases_frame(F, k):
    """the 9 rows (3 axes x 2 IMU nodes) of one solved frame F (corner label k)"""
    res = []
    for ax in ("pit", "rll", "yaw"):
        r = RATE[ax]
        if ax == "pit": sg = lambda sy, sz, a=r["arm"]: sz / (4 * a)
        elif ax == "rll": sg = lambda sy, sz, a=r["arm"]: -sy / (4 * a)
        else: sg = lambda sy, sz, a=r["arm"]: sy * sz * math.cos(math.radians(CANT_DEG)) / (4 * a)     # unit yaw torque: th = -sy sz / (4 (rho sin c + KQ cos c)) per motor
        for node, nname in (("s+0.000", "spar centre"), ("hub", "cage hub")):
            f, g = modal(F, node, r["dof"], sg)
            rig = [(0.0, sum(gg for ff, gg in zip(f, g) if ff < 1.0))]       # the six rigid modes collapse to one gain 1 / I
            flex = [(ff, gg) for ff, gg in zip(f, g) if 1.0 <= ff < 250 and abs(gg) > 1e-9]
            res.append(dict(k=k, ax=ax, node=nname, modes=rig + flex, inv_I=sum(gg for ff, gg in rig), flex=flex))
    return res


def cases():
    res = []
    for k in ("kd", "nom", "hi"):
        F, info = fe_a.build(k, **CFG); F.solve(60)
        res += cases_frame(F, k)
    return res


if __name__ == "__main__":
    out = []

    def P(s=""): print(s); out.append(s)
    C = cases()
    P("Rigid inertia from the FE (1 / sum of rigid-mode gains), kg m2: " + ", ".join("%s %s %s %.4f" % (c["k"], c["ax"], c["node"], 1 / c["inv_I"]) for c in C if c["node"] == "cage hub"))
    P("TFULL per motor %.2f N" % TFULL)
    P("| axis | IMU at | corner | flex modes 3-30 Hz (Hz: gain / rigid gain) | zeta | thrust scale | notch | max Re(closed pole) | GM up / down | Ms | crossovers Hz | peak abs L in 3-30 Hz |")
    P("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in C:
        shown = ", ".join("%.1f: %+.2f" % (ff, gg / c["inv_I"]) for ff, gg in c["flex"] if 3 < ff < 30)
        for zeta in (0.01, 0.003):
            for ts in (1.0, 0.77):
                L = loop(c["modes"], c["ax"], zeta, None, ts)
                up, lo, Ms, cr, pk = margins(L)
                P("| %s | %s | %s | %s | %.3f | %.2f | - | %.3g | %.2f / %.2f | %.2f | %s | %.2f |" % (c["ax"], c["node"], c["k"], shown, zeta, ts, maxre(L), up, lo, Ms, ", ".join("%.1f" % x for x in cr), pk))
        # rigid-only baseline
    for c in C:
        if c["node"] == "hub" and c["k"] == "nom":
            L = loop([m for m in c["modes"] if m[0] < 1.0], c["ax"], 0.01, None, 1.0)
            up, lo, Ms, cr, pk = margins(L)
            P("rigid-only %s: GM up %.2f down %.2f Ms %.2f crossover %s Hz" % (c["ax"], up, lo, Ms, ", ".join("%.1f" % x for x in cr)))
    open(os.path.join(HERE, "fu_cage.md"), "w").write("\n".join(out))


# ---------------------------------------------------------------------------------------------- design sweep (python -I fu_cage.py sweep)
def pm_first(sysL):
    w = 2 * math.pi * np.geomspace(0.3, 100, 2500); L = freq(sysL, w); a = np.abs(L)
    for i in range(1, len(w)):
        if (a[i - 1] - 1) * (a[i] - 1) < 0:
            ph = math.degrees(np.angle(L[i])); return w[i] / 2 / math.pi, 180.0 + ph if ph < 0 else ph - 180.0
    return float("nan"), float("nan")


def evaluate(C, **kw):
    """worst case over every case: (min GM up over zeta 0.003 / 0.01 and thrust scales 0.77 / 1.0, min PM of the rigid crossover, min crossover Hz, any unstable)"""
    gm = 99.0; pmn = 999.0; fc = 99.0; bad = 0; msw = 0.0
    for c in C:
        for zeta in (0.003, 0.01):
            for ts in (0.77, 1.0):
                L = loop(c["modes"], c["ax"], zeta, tfull_scale=ts, **kw)
                if maxre(L) >= -1e-6: bad += 1; gm = min(gm, 1.0); continue
                up = margins(L)[0]; gm = min(gm, up)
                if zeta == 0.01:
                    f, pm = pm_first(L); pmn = min(pmn, pm); fc = min(fc, f)
                    w = 2 * math.pi * np.geomspace(0.3, 100, 1500); msw = max(msw, float(np.max(1 / np.abs(1 + freq(L, w)))))
    return gm, pmn, fc, bad, msw


if len(sys.argv) > 1 and sys.argv[1] == "sweep":
    C = cases(); out = []
    def P(s=""): print(s); out.append(s)
    P("| gyro LPF Hz | FLTD Hz | P | D | notch | min GM up (zeta 0.003-0.01, thrust x0.77-1.0) | min rigid PM deg | min crossover Hz | unstable cases of %d | max Ms |" % (len(C) * 4))
    P("|---|---|---|---|---|---|---|---|---|---|")
    for glp, fd, pp, dd, nt in ((40, 32, 0.25, 0.004, None), (40, 32, 0.25, 0.002, None), (30, 20, 0.20, 0.002, None), (20, 20, 0.20, 0.002, None), (20, 20, 0.15, 0.002, None),
                                (20, 15, 0.15, 0.0015, None), (15, 15, 0.15, 0.0015, None), (20, 20, 0.20, 0.002, (13.5, 1.2, 0.1)), (20, 20, 0.15, 0.002, (13.5, 1.2, 0.1)),
                                (40, 32, 0.25, 0.004, (13.5, 1.2, 0.1)), (30, 32, 0.20, 0.003, (13.5, 1.2, 0.1))):
        gm, pm, fc, bad, ms = evaluate(C, gyro_lpf=glp, fltd=fd, P=pp, D=dd, notch=nt)
        P("| %d | %d | %.2f | %.4f | %s | %.2f | %.0f | %.1f | %d | %.1f |" % (glp, fd, pp, dd, nt if nt else "-", gm, pm, fc, bad, ms))
    open(os.path.join(HERE, "fu_cage_sweep.md"), "w").write("\n".join(out))


# ---------------------------------------------------------------------------------------------- baseline vs final (python -I fu_cage.py final)
if len(sys.argv) > 1 and sys.argv[1] == "final":
    C = cases(); out = []
    def P(s=""): print(s); out.append(s)
    SETS = {"A.param before (P .25 / D .004 / FLTD 32, gyro 40)": {a: dict(gyro_lpf=40, fltd=32) for a in ("pit", "rll", "yaw")},
            "A.param now (pit .15 / .002 / 40, roll .20 / .003 / 32, yaw as before, gyro 60)": {"pit": dict(gyro_lpf=60, fltd=40, P=0.15, D=0.002), "rll": dict(gyro_lpf=60, fltd=32, P=0.20, D=0.003), "yaw": dict(gyro_lpf=60, fltd=32)}}
    P("Worst case over kd / nom / hi corners, zeta 0.3 % and 1 %, thrust scale 0.77 / 1.0 / 1.25 (36 loops per row). GM = factor on the loop gain before the first closed-loop pole crosses into the right half plane (1.00 = already unstable somewhere);")
    P("PM and crossover at zeta 1 %, thrust x1.0, worst corner. `unstable` counts the loops (of 18 per axis and IMU position) with a right-half-plane pole.\n")
    P("| settings | axis | IMU at | min GM | unstable loops of 18 | rigid PM deg | crossover Hz |"); P("|---|---|---|---|---|---|---|")
    for name, kw in SETS.items():
        for ax in ("pit", "rll", "yaw"):
            for nd in ("spar centre", "cage hub"):
                cs = [c for c in C if c["ax"] == ax and c["node"] == nd]
                gm = 99.0; bad = 0; pmn = 999.0; fcn = 99.0
                for c in cs:
                    for z in (0.003, 0.01):
                        for ts in (0.77, 1.0, 1.25):
                            L = loop(c["modes"], ax, z, tfull_scale=ts, **kw[ax])
                            if maxre(L) >= -1e-6: bad += 1; gm = min(gm, 1.0); continue
                            gm = min(gm, margins(L)[0])
                            if z == 0.01 and ts == 1.0:
                                f, pm = pm_first(L); pmn = min(pmn, pm); fcn = min(fcn, f)
                P("| %s | %s | %s | %.2f | %d | %s | %s |" % (name, ax, nd, gm, bad, "-" if pmn > 900 else "%.0f" % pmn, "-" if fcn > 90 else "%.1f" % fcn))
    open(os.path.join(HERE, "fu_cage_final.md"), "w").write("\n".join(out))
