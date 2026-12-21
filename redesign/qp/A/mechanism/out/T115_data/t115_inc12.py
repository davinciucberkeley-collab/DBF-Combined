"""T-115 / D-272 sub-decision E: INCLINED (focalised) Sorbothane-30 pads.  Extends t115_mount12 (same pad_k, carrier beam FE, rigid FC; EST flags in that header).
Pad i: compression axis n_i in the vertical plane through the pad-centroid radius, tilted phi above horizontal, pointing in toward the centroid; K_i = ks I + (kc - ks) n n^T
(kc = compression stiffness, ks = shear stiffness of the square block, both from pad_k).  Geometry (drawn, EST): post 6 x 6 mm at the pad coordinate with a printed PETG wedge on top, pad PAD_T long along n
(rises inward by PAD_T sin(phi), runs inward by PAD_T cos(phi)), a second wedge under the carrier tip; pad centre = run / 2 inboard of the post centre, carrier tip = run inboard of the post centre.
Arms: T section (8 mm cap + 5 mm web of the same 0.5 mm sheet) from the plate edge to web_stop before the tip, flat cap for the last web_stop (the web would hit the wedge and the pad).
Symmetric 4-pad layout, pads on the +-45 deg radii: Kxx = Kyy = 4 ks + 2 (kc - ks) cos^2(phi), Kzz = 4 ks + 4 (kc - ks) sin^2(phi); equal when tan^2(phi) = 1/2 (phi 35.26 deg) for ANY r = kc / ks
(the conductor's (r + 1)/(3 r + 3) = 1/3 form; derived and checked numerically in scan below)."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from t115_mount12 import *          # noqa
from t115_mount12 import pad_k, tsec, beam_K, rot2, E_CF, G_CF, RHO_CF, FC_G, FC_X, FC_Y, FC_Z, SPC_H, FC_CG_H, PAD_T, MM


def skew(r):
    return np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])


def model_inc(pads_xy, fc_c, phi_deg=35.26, pad_s=4.0 * MM, t_car=0.5 * MM, w_arm=8 * MM, hw=5 * MM, web_stop=8 * MM, pl=37 * MM, e_cf=E_CF, g_cf=G_CF,
              h_spring=None, rigid_carrier=False, pin_z_only=False):
    ph = math.radians(phi_deg)
    kx, ky, kz, S = pad_k(pad_s)
    ks, kc = ky, kz
    fcx, fcy = fc_c
    cxp = sum(q[0] for q in pads_xy) / 4
    cyp = sum(q[1] for q in pads_xy) / 4
    run = PAD_T * math.cos(ph)
    h = (t_car / 2 + 2.5 * MM + 0.5 * PAD_T * math.sin(ph)) if h_spring is None else h_spring      # carrier cap mid-plane to the pad centre
    A_t, Io_t, Ii_t, J_t, zc_t, Atot_t = tsec(w_arm, t_car, hw)
    A_f, Io_f, Ii_f, J_f, _, Atot_f = tsec(w_arm, t_car, 0.0)
    nd = 6 * 9
    K = np.zeros((nd, nd)); M = np.zeros((nd, nd))
    m_arms = 0.0
    for i, (px, py) in enumerate(pads_xy):
        rx_, ry_ = cxp - px, cyp - py
        rl = math.hypot(rx_, ry_)
        uin = np.array([rx_ / rl, ry_ / rl])
        tip = np.array([px, py]) + uin * run - np.array([fcx, fcy])
        Lf = float(np.hypot(*tip)); ax = tip / Lf
        s_ = max(abs(tip[0]), abs(tip[1])) / (pl / 2)
        L0 = Lf / s_ if s_ > 1 else 0.0
        Lweb = max(Lf - L0 - web_stop, 0.0)
        nmid, ntip = 6 * (1 + 2 * i), 6 * (2 + 2 * i)
        segs = [(0, nmid, L0, Lweb, (A_t, Io_t, Ii_t, J_t), Atot_t), (nmid, ntip, L0 + Lweb, Lf - L0 - Lweb, (A_f, Io_f, Ii_f, J_f), Atot_f)]
        for (na, nb, s0, L, sec, At_) in segs:
            if L <= 1e-9:
                continue
            A, Io, Ii, Jt = sec
            ke = beam_K(L, e_cf * (1e4 if rigid_carrier else 1), g_cf, A, Io, Ii, Jt)
            R = rot2(ax[0], ax[1]); ke_g = R.T @ ke @ R
            if na == 0:
                r0 = np.array([ax[0] * s0, ax[1] * s0, 0.0])
                T = np.zeros((12, 12)); T[6:, 6:] = np.eye(6); T[:3, :3] = np.eye(3); T[:3, 3:6] = -skew(r0); T[3:6, 3:6] = np.eye(3)
                ke_g = T.T @ ke_g @ T
            dofs = list(range(na, na + 6)) + list(range(nb, nb + 6))
            for a_, da in enumerate(dofs):
                for b_, db in enumerate(dofs):
                    K[da, db] += ke_g[a_, b_]
            ma = L * At_ * RHO_CF
            m_arms += ma
            for q in range(3):
                M[nb + q, nb + q] += ma * 0.5; M[na + q, na + q] += ma * 0.5
        m_arms += Atot_f * RHO_CF * 4 * MM           # 4 mm of strip past the carrier wedge (mass only)
        if Lweb <= 1e-9:   # no web segment: tie nmid to centre rigidly-free (nmid is then only the start of the flat segment) -> connect via the flat segment from the centre
            pass
        pr = np.array([-uin[0] * run / 2, -uin[1] * run / 2, -h])
        Tp = np.zeros((3, 6)); Tp[:, :3] = np.eye(3); Tp[:, 3:] = -skew(pr)
        n_ = np.array([math.cos(ph) * uin[0], math.cos(ph) * uin[1], math.sin(ph)])
        Kp = ks * np.eye(3) + (kc - ks) * np.outer(n_, n_)
        if pin_z_only:
            Kp = np.diag([1e-3, 1e-3, 1e9])
        K[ntip:ntip + 6, ntip:ntip + 6] += Tp.T @ Kp @ Tp
        for nn_ in (nmid, ntip):
            M[nn_ + 3:nn_ + 6, nn_ + 3:nn_ + 6] += np.eye(3) * 1e-12
    m_plate = (pl * pl - 4 * math.pi * (1.1 * MM) ** 2) * t_car * RHO_CF * 1e3
    m_wedge = 8 * 0.5 * 2.9 * 4.1 * 6.0 * 1.27e-3        # g: 8 PETG wedges 2.9 x 4.1 x 6 mm triangular (EST)
    m_arms_g = m_arms * 1e3
    zc_fc = t_car / 2 + SPC_H + FC_CG_H
    Mc = np.zeros((6, 6)); mfc = FC_G * 1e-3; mpl = (m_plate + m_wedge) * 1e-3
    Mc[:3, :3] = np.eye(3) * (mfc + mpl)
    r = np.array([0, 0, zc_fc]); S_ = skew(r)
    Mc[:3, 3:] += -mfc * S_; Mc[3:, :3] += mfc * S_
    Mc[3:, 3:] += mfc * np.diag([(FC_Y ** 2 + FC_Z ** 2) / 12, (FC_X ** 2 + FC_Z ** 2) / 12, (FC_X ** 2 + FC_Y ** 2) / 12]) + mfc * (r @ r * np.eye(3) - np.outer(r, r))
    Mc[3:, 3:] += mpl * np.diag([pl ** 2 / 12, pl ** 2 / 12, pl ** 2 / 6])
    M[:6, :6] += Mc
    # nodes without stiffness (no web segment) would be singular; give every unused node a tiny stiffness
    for d in range(nd):
        if K[d, d] == 0.0:
            K[d, d] = 1e-9
    from scipy.linalg import eigh
    w2, V = eigh(K, M)
    f = np.sqrt(np.abs(w2)) / (2 * math.pi)
    modes = []
    for j in range(16):
        v = V[:, j]; Mv = M @ v
        modes.append(dict(f=float(f[j]), share=[float(v[d] * Mv[d] / (v @ Mv)) for d in range(6)]))
    return dict(f_modes=[float(x) for x in f[:16]], modes=modes, m_plate_g=m_plate, m_arms_g=m_arms_g, m_wedge_g=m_wedge, m_car_g=m_plate + m_arms_g + m_wedge,
                m_tot_g=FC_G + m_plate + m_arms_g + m_wedge, pad_s_mm=pad_s * 1e3, ks=ks, kc=kc, S=S, phi=phi_deg, h_mm=h * 1e3, run_mm=run * 1e3, sect=dict(A=A_t, I_out=Io_t))


def per_axis_inc(o, tol=0.25):
    names = ['x', 'y', 'z', 'rx', 'ry', 'rz']
    res = {}
    for d, nm in enumerate(names):
        cand = [m['f'] for m in o['modes'] if m['share'][d] >= tol]
        res[nm] = min(cand) if cand else None
    return res


if __name__ == '__main__':
    fc = (0.047, -0.075)
    pads = [(0.027, -0.035), (0.107, -0.035), (0.027, -0.115), (0.107, -0.115)]
    o = model_inc(pads, fc, pin_z_only=True)
    print('pads pinned z only (plate modes):', [round(x) for x in o['f_modes'][:10]])
    for phi in (35.26,):
        for s in (3.8e-3, 3.9e-3, 4.0e-3, 4.1e-3, 4.2e-3):
            o = model_inc(pads, fc, phi_deg=phi, pad_s=s)
            pa = per_axis_inc(o)
            print(phi, round(s * 1e3, 2), [round(pa[k], 1) for k in ('x', 'y', 'z')], 'rot', [round(pa[k]) for k in ('rx', 'ry', 'rz')], 'car g', round(o['m_car_g'], 2), 'modes', [round(x) for x in o['f_modes'][6:12]])
