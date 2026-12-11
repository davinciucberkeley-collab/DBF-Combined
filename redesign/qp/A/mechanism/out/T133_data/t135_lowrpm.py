"""T-135 (N-M5, information only): rotor speeds below the 6,000 rpm sweep and the FC forced response there.
1) Operating rpm from A.param (Q_M_SPIN_ARM default 0.10, Q_M_SPIN_MIN 0.15, Q_M_SPIN_MAX 0.94, Q_M_THST_EXPO 0.55, THR_MIN 10) and the prop_a.py motor model.
   Actuator law (AP_MotorsMulticopter / AP_Motors_Thrust_Linearization, ArduPilot master, read 2026-12-05): actuator = spin_min + (spin_max - spin_min) x curve(thrust),
   curve(t) = ((e - 1) + sqrt((1 - e)^2 + 4 e t)) / (2 e); armed idle on the ground = SPIN_ARM (default 0.10, AP_MotorsMulticopter.h AP_MOTORS_SPIN_ARM_DEFAULT).
   Motor terminal voltage = actuator x Vbus (EST, linear ESC); rpm from Kv / Rm / I0 of prop_a.py with the APC 5,000 rpm row scaled as n^2 / n^3 below 5,000 (EST).
2) FC acceleration at those rpm and the sweep max from the lowest steady rpm to 6,000 rpm for the four t133_spinup cases (incl. the governing
   nominal / al6061 / pad stiff / hi) at both stops, D30 (Gent) and D30b (BS 903), the three bench rows zeta 0.035 x0.9 / 0.07 x1.0 / 0.14 x1.1 and the
   T-135 band rows.  Same formula as t133_spinup.spin (1P + 2P, structural zeta 0.5 %).   python -I t135_lowrpm.py   (A_FC_SOFT=0)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')))
import numpy as np
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import prop_a as PA
import t133_filt as F
import t133_spinup as SP
import t089_fvib as FV
X = SP.X; S = SP.S; D = SP.D


def rpm_at(vm):
    th5, pw5 = PA.T[5000]; lo, hi = 1.0, 14000.0
    for _ in range(80):
        n = (lo + hi) / 2
        pw = pw5 * (n / 5000.0) ** 3 if n < 5000 else PA.prop(n)[1]
        i = pw / (n * 2 * math.pi / 60) / PA.KT + PA.I0; v = n / PA.KV + i * PA.RM
        lo, hi = (n, hi) if v < vm else (lo, n)
    return n


def curve(t, e=0.55):
    return ((e - 1) + math.sqrt((1 - e) ** 2 + 4 * e * t)) / (2 * e)


SMIN, SMAX, SARM = 0.15, 0.94, 0.10
print('## operating points (EST)')
for vb in (16.8, 14.8):
    print('Vbus %.1f V: SPIN_ARM 0.10 -> %.0f rpm; SPIN_MIN 0.15 -> %.0f rpm; FW THR_MIN 10 %% through the thrust curve -> actuator %.3f -> %.0f rpm' % (
        vb, rpm_at(SARM * vb), rpm_at(SMIN * vb), SMIN + (SMAX - SMIN) * curve(0.10), rpm_at((SMIN + (SMAX - SMIN) * curve(0.10)) * vb)))
for thr in (0.42, 0.50):
    a = SMIN + (SMAX - SMIN) * curve(thr)
    print('throttle_out %.2f -> actuator %.3f -> %.0f rpm at 16.8 V, %.0f at 14.8 V' % (thr, a, rpm_at(a * 16.8), rpm_at(a * 14.8)))


def resp(f, zi, case, x, rpms, z=0.005):
    cd = dict(cfg=S._cf[:1], mod=S.mod_all, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=x))
    Fe, res = X.solve2(case[3], case[0], case[1], D.pname(case[2]), cd)
    M = FV.Modal(Fe, res); idx = Fe._idx; V = np.array([r[2] for r in res]); wi = 2 * math.pi * M.f
    phi = np.array([[abs(v[6 * idx['s+0.075'] + q]) for q in range(3)] for v in V]); fiso = (f['x'], f['y'], f['z'])
    out = []
    for rpm in rpms:
        om = rpm / 60 * 2 * math.pi; thr = FV.thrust_static(rpm); a = np.zeros(3)
        for mult, fm, g in ((1, FV.UUN * om ** 2, M.g1), (2, 0.05 * thr, M.g2)):
            w = mult * om; h = 1.0 / np.sqrt((wi * wi - w * w) ** 2 + (2 * z * wi * w) ** 2); c = w * w * fm * g * h
            tq = np.array([X.tz(w, fi, zi) for fi in fiso]); a += (c[:, None] * phi * tq[None, :]).sum(axis=0)
        out.append(float(a.sum()))
    return out


if __name__ == '__main__':
    ops = [round(rpm_at(SARM * 14.8)), round(rpm_at(SARM * 16.8)), round(rpm_at(SMIN * 14.8)), round(rpm_at(SMIN * 16.8))]
    sweep = list(np.arange(1900.0, 6000.0 + 1, 25.0))
    print('## FC response (m/s2, sum of axes, structural zeta 0.5 %%) at rpm %s and max over 1,900-6,000 rpm' % ops)
    rows = [('D30', 0.035, 0.9), ('D30', 0.07, 1.0), ('D30', 0.14, 1.1), ('D30', 0.07, 0.95), ('D30', 0.14, 0.95), ('D30b', 0.035, 0.9), ('D30b', 0.07, 1.0), ('D30b', 0.14, 1.1)]
    for key, zi, sc in rows:
        g = F.GEO[key]; f = dict(g, x=g['x'] * sc, y=g['y'] * sc, z=g['z'] * sc)
        for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
            parts = []
            for c in SP.CASES:
                r = resp(f, zi, c, x, ops + sweep)
                a_ops = r[:len(ops)]; sw = r[len(ops):]; k = int(np.argmax(sw))
                parts.append('%s ops %s | max %.1f @ %.0f rpm' % ('/'.join(c), '/'.join('%.1f' % v for v in a_ops), sw[k], sweep[k]))
            print('%s zeta %.3f x%.2f %s: %s' % (key, zi, sc, pos, ' || '.join(parts)), flush=True)
