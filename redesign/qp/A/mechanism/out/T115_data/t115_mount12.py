"""T-115 / D-272 fin12 mount model (conductor sub-decisions C, D, 2026-12-02): anisotropic Sorbothane-30 SHEAR mount, real pad coordinates, FC CG off the pad centroid.
Rigid FC (28 g box 30 x 45 x 13.5 mm, CG 5 mm above the board underside) on spacers on a CF carrier (beam FE of the real carrier: T2 0.5 mm sheet), on 4 Sorbothane pads
bonded between the carrier and the posts.  Each pad = three translation springs (kx = ky = shear with the bending of the tall block, kz = compression with shape factor) at the pad mid-height.
6-DOF rigid FC + elastic carrier: eigen modes -> per-axis translation / rotation frequencies for the gain-margin model and the forced response (fin12).
Sources / EST flags: knowledge/fc-soft-mount-2026-12-02.md (Sorbothane Data Sheet 101: 30 duro dynamic E 76 / 86 / 100 psi at 30 Hz, 95 / 105 / 119 psi at 50 Hz for 10 / 15 / 20 % strain, tan delta 0.80);
G = E / 3 EST (not a vendor value); compression modulus E_c = E (1 + 2 S^2), S = loaded / free area (Gent, Engineering with Rubber, small-S form: EST, not re-read);
tall-block shear = Timoshenko series (shear + bending, ends held parallel): 1/k = t/(G A) + t^3/(12 E I) (textbook beam theory, EST for a rubber block); CF sheet E 50 GPa, G 4 GPa EST (vendor: none); density 1.6 g/cm3 (as BOM T2 note), Sorbothane 1.3 g/cm3 EST.
Run:  python -I t115_mount12.py   -> fc_layout_fin12.json"""
import math, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MM = 1e-3
# ---- Sorbothane 30 duro at 40 Hz, 15 % strain (EST interpolation between 30 and 50 Hz, Data Sheet 101)
PSI = 6894.757
E30 = 0.5 * (86 + 105) * PSI            # Pa, 40 Hz linear between 30 and 50 Hz at 15 % strain: 95.5 psi = 0.658 MPa
G30 = E30 / 3.0                         # Pa (EST)
ETA = 0.80                              # tan delta (Data Sheet 101, 30 duro 30-50 Hz); zeta = eta / 2 = 0.40 (viscous-equivalent EST)
ZETA = ETA / 2
PAD_T = 6.35 * MM                       # 0.25 in sheet (sorbothane.com stock thickness)
RHO_SB = 1.3e3
FT = 40.0                               # design translation frequency x, y (conductor)
E_CF, G_CF, RHO_CF = 50e9, 4e9, 1.6e3   # EST
FC_G, FC_X, FC_Y, FC_Z = 28.0, 0.030, 0.045, 0.0135
SPC_H = 2.0 * MM
FC_CG_H = 5.0 * MM                      # FC CG above the board underside (EST as stage 5)


def pad_k(s, t=PAD_T, a=None):
    """square pad s x s (or s x a): (kx, ky, kz) N/m."""
    a = s if a is None else a
    A = s * a
    Ix = a * s ** 3 / 12.0      # bending of the block for a force along the s-side direction (width s in that direction)
    Iy = s * a ** 3 / 12.0
    # force along x: bending about y-axis uses the x-width s: I = a s^3 / 12 ; force along y: I = s a^3 / 12
    kx = 1.0 / (t / (G30 * A) + t ** 3 / (12 * E30 * Ix))
    ky = 1.0 / (t / (G30 * A) + t ** 3 / (12 * E30 * Iy))
    S = A / (2 * (s + a) * t)
    kz = E30 * (1 + 2 * S * S) * A / t
    return kx, ky, kz, S


def size_pad(k_target):
    """smallest square pad whose kx = ky = k_target (series shear + bending)"""
    lo, hi = 1e-3, 20e-3
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if pad_k(mid)[0] < k_target: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)


# ---- beam FE of the carrier + 6-DOF rigid FC
def beam_K(L, E, G, A, Iy, Iz, J):
    """12x12 Euler-Bernoulli space beam along local x; DOF (u v w tx ty tz) x 2.  Iz: bending in the local x-y plane (v), Iy: out of plane (w)."""
    k = np.zeros((12, 12))
    a = E * A / L; t = G * J / L
    k[0, 0] = k[6, 6] = a; k[0, 6] = k[6, 0] = -a
    k[3, 3] = k[9, 9] = t; k[3, 9] = k[9, 3] = -t
    def bend(i_v, i_t, I):
        c1, c2, c3, c4 = 12 * E * I / L ** 3, 6 * E * I / L ** 2, 4 * E * I / L, 2 * E * I / L
        return c1, c2, c3, c4
    c1, c2, c3, c4 = bend(0, 0, Iz)          # v, tz
    idx = [1, 5, 7, 11]
    m = np.array([[c1, c2, -c1, c2], [c2, c3, -c2, c4], [-c1, -c2, c1, -c2], [c2, c4, -c2, c3]])
    for i in range(4):
        for j in range(4): k[idx[i], idx[j]] += m[i, j]
    c1, c2, c3, c4 = bend(0, 0, Iy)          # w, ty
    idx = [2, 4, 8, 10]
    m = np.array([[c1, -c2, -c1, -c2], [-c2, c3, c2, c4], [-c1, c2, c1, c2], [-c2, c4, c2, c3]])
    for i in range(4):
        for j in range(4): k[idx[i], idx[j]] += m[i, j]
    return k


def rot2(ux, uy):
    c = np.array([[ux, uy, 0], [-uy, ux, 0], [0, 0, 1]])
    R = np.zeros((12, 12))
    for i in range(4): R[3 * i:3 * i + 3, 3 * i:3 * i + 3] = c
    return R


def tsec(cap_w, t, hw):
    """T section: cap cap_w x t on top, web t x hw hanging below.  returns A, I_out_of_plane (about the section centroid), I_in_plane, J (about the arm axis), z_centroid below the cap mid-plane"""
    if hw <= 0:
        return cap_w * t, cap_w * t ** 3 / 12, t * cap_w ** 3 / 12, cap_w * t ** 3 / 3, 0.0, cap_w * t
    Ac, Aw = cap_w * t, t * hw
    zc = (Ac * 0 + Aw * (t / 2 + hw / 2)) / (Ac + Aw)
    I = cap_w * t ** 3 / 12 + Ac * zc ** 2 + t * hw ** 3 / 12 + Aw * (t / 2 + hw / 2 - zc) ** 2
    Iin = t * cap_w ** 3 / 12 + hw * t ** 3 / 12
    J = cap_w * t ** 3 / 3 + hw * t ** 3 / 3
    return Ac + Aw, I, Iin, J, zc, Ac + Aw


def model(pads_xy, fc_c, fc_off_h, t_car=0.5 * MM, w_arm=8 * MM, hw=5 * MM, pl=37 * MM, pad_s=None, k_target=None,
          e_cf=E_CF, g_cf=G_CF, pad_kx=None, return_parts=False, rigid_carrier=False, arm_len_tip=4 * MM, phi_deg=0.0, wedge_h=1.0 * MM):
    """pads_xy: list of (x, y) pad centres (m); fc_c: FC centre (x, y).  Carrier = central plate pl x pl at fc_c (rigid, mass) + four arms (T section) from the plate edge region to the pad centres.
    Returns dict with masses, carrier mass, mode table."""
    fcx, fcy = fc_c
    # carrier mass (CF, EST density): central plate (minus 4 M2 holes) + arms (cap from the plate to the pad centre + 4 mm, web under the cap)
    arm_geo = []
    for (px, py) in pads_xy:
        vx, vy = px - fcx, py - fcy
        # arm starts where the diagonal leaves the central plate square (half side pl/2)
        s = max(abs(vx), abs(vy)) / (pl / 2)
        L_full = math.hypot(vx, vy)
        L0 = L_full / s if s > 1 else 0.0       # distance from the FC centre along the arm to the plate boundary
        arm_geo.append((L0, L_full, vx / L_full, vy / L_full))
    A, Iout, Iin, Jt, zc, Atot = tsec(w_arm, t_car, hw)
    m_plate = (pl * pl - 4 * math.pi * (1.1 * MM) ** 2) * t_car * RHO_CF * 1e3             # g
    m_arms = sum(((Lf - L0) + arm_len_tip) * Atot * RHO_CF * 1e3 for (L0, Lf, _, _) in arm_geo)   # g
    m_car = m_plate + m_arms
    m_tot_g = FC_G + m_car
    if pad_s is None:
        k_target = (m_tot_g * 1e-3 * (2 * math.pi * FT) ** 2) / 4.0 if k_target is None else k_target
        pad_s = size_pad(k_target)
    kx, ky, kz, S = pad_k(pad_s)
    if pad_kx is not None: kx, ky, kz = pad_kx
    # ---- FE
    # nodes: 0 = centre (FC + plate, rigid body, DOF about the carrier mid-plane at the centre), 1..4 pad ends; arm element from the plate boundary node to the pad node; the plate is rigid (rigid link)
    # unknowns: centre node 6 DOF + 4 pad nodes 6 DOF = 30; rigid link between centre and arm root node (offset r0 in plan): u_root = u_c + th_c x r0 ; th_root = th_c
    ndof = 30
    K = np.zeros((ndof, ndof)); M = np.zeros((ndof, ndof))
    def skew(r): return np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
    for i, ((px, py), (L0, Lf, ux, uy)) in enumerate(zip(pads_xy, arm_geo)):
        n = 6 * (i + 1)
        L = Lf - L0
        ke = beam_K(L, e_cf, g_cf, A, Iout, Iin, Jt) if not rigid_carrier else beam_K(L, e_cf * 1e4, g_cf * 1e4, A, Iout, Iin, Jt)
        # local axes: x along (ux, uy); local y = (-uy, ux) in plan (in-plane bending Iz uses Iin: v), local z = vertical (out of plane: Iy = Iout)
        ke_g = rot2(ux, uy).T @ ke @ rot2(ux, uy)
        # transformation: [root(6); pad node(6)] from [centre(6); pad node(6)]
        r0 = np.array([ux * L0, uy * L0, 0.0])
        T = np.zeros((12, 12)); T[6:, 6:] = np.eye(6); T[:3, :3] = np.eye(3); T[:3, 3:6] = -skew(r0); T[3:6, 3:6] = np.eye(3)
        ke_t = T.T @ ke_g @ T
        dofs = list(range(0, 6)) + list(range(n, n + 6))
        for a_, da in enumerate(dofs):
            for b_, db in enumerate(dofs): K[da, db] += ke_t[a_, b_]
        # arm mass lumped at the pad node (CF cap + web, plus the 4 mm tip) : half at the pad node, half at the centre (small); keep all at the pad node
        ma = (L + arm_len_tip) * Atot * RHO_CF
        for q in range(3): M[n + q, n + q] += ma * 0.5; M[0 + q, 0 + q] += ma * 0.5
        # pad springs at the pad node: pad mid-plane is (t_pad/2 + t_car/2 + web below?) the carrier-line is the cap mid-plane; pad bonded to the cap underside
        ph = math.radians(phi_deg)
        h = PAD_T / 2 * math.sin(ph) + t_car / 2 + (wedge_h if phi_deg else 0.0) if phi_deg else PAD_T / 2 + t_car / 2
        Tp = np.zeros((3, 6)); Tp[:, :3] = np.eye(3); Tp[0, 4] = -h; Tp[1, 3] = h        # u_pad = u + th x (0,0,-h)
        if phi_deg:      # D-272 sub-decision E: compression axis n in the vertical plane through the pad-centroid radius, tilted phi above horizontal, pointing in toward the centroid
            cxp = sum(q[0] for q in pads_xy) / 4; cyp = sum(q[1] for q in pads_xy) / 4
            rx_, ry_ = cxp - px, cyp - py; rl = math.hypot(rx_, ry_)
            n_ = np.array([math.cos(ph) * rx_ / rl, math.cos(ph) * ry_ / rl, math.sin(ph)])
            Kp = ky * np.eye(3) + (kz - ky) * np.outer(n_, n_)       # kz = compression kc, kx = ky = shear ks
        else:
            Kp = np.diag([kx, ky, kz])
        K[n:n + 6, n:n + 6] += Tp.T @ Kp @ Tp
    # centre mass: FC (28 g, box about its CG) + plate + spacers; CG above the carrier mid-plane by zc
    zc_fc = t_car / 2 + SPC_H + FC_CG_H
    Mc = np.zeros((6, 6))
    mfc = FC_G * 1e-3
    mpl = m_plate * 1e-3
    Mc[:3, :3] = np.eye(3) * (mfc + mpl)
    r = np.array([0, 0, zc_fc])
    # FC: mass at (0,0,zc), inertia about its CG (box): coupling terms
    S_ = skew(r)
    Mc[:3, 3:] += -mfc * S_
    Mc[3:, :3] += mfc * S_
    Ifc = mfc * np.diag([(FC_Y ** 2 + FC_Z ** 2) / 12, (FC_X ** 2 + FC_Z ** 2) / 12, (FC_X ** 2 + FC_Y ** 2) / 12])
    Mc[3:, 3:] += Ifc + mfc * (r @ r * np.eye(3) - np.outer(r, r))
    # plate inertia about the centre (plan): square plate
    Ip = mpl * np.diag([pl ** 2 / 12, pl ** 2 / 12, pl ** 2 / 6])
    Mc[3:, 3:] += Ip
    M[:6, :6] += Mc
    # pad-node rotary inertia: tiny; give the pad node rotations a small mass to keep M positive definite
    for i in range(4):
        n = 6 * (i + 1)
        M[n + 3:n + 6, n + 3:n + 6] += np.eye(3) * 1e-12
    # eigen
    from scipy.linalg import eigh
    w2, V = eigh(K, M)
    f = np.sqrt(np.abs(w2)) / (2 * math.pi)
    modes = []
    for j in range(12):
        v = V[:, j]
        Mv = M @ v
        ke_tot = 0.5 * v @ Mv
        # shares of the centre-body kinetic energy by DOF family (0..5)
        sh = [float(v[d] * Mv[d] / (v @ Mv)) for d in range(6)]
        modes.append(dict(f=float(f[j]), share=sh))
    out = dict(f_modes=[float(x) for x in f[:12]], modes=modes[:12], m_car_g=m_car, m_plate_g=m_plate, m_arms_g=m_arms, m_tot_g=m_tot_g, pad_s_mm=pad_s * 1e3,
               kx=kx, ky=ky, kz=kz, S=S, k_target=k_target, arm_len_mm=[(Lf - L0) * 1e3 for (L0, Lf, _, _) in arm_geo], sect=dict(A=A, I_out=Iout, I_in=Iin, J=Jt, zc=zc))
    out['K'] = K; out['M'] = M
    return out


def summarise(o, label=''):
    lines = [label]
    for j, m in enumerate(o['modes'][:8]):
        s = m['share']
        lines.append('  mode %d  %7.1f Hz  KE share x %.2f y %.2f z %.2f | rx %.2f ry %.2f rz %.2f' % (j + 1, m['f'], *s))
    return '\n'.join(lines)


def per_axis(o):
    """From the six lowest modes: per-axis frequency = the lowest mode whose centre-body KE share in that DOF >= 0.25 (conservative: the softest mode that moves the axis).
    translation x, y, z ; rotation about x (roll), y (pitch), z (yaw)."""
    names = ['x', 'y', 'z', 'rx', 'ry', 'rz']
    res = {}
    for d, nm in enumerate(names):
        cand = [m['f'] for m in o['modes'][:8] if m['share'][d] >= 0.25]
        res[nm] = min(cand) if cand else None
    return res


if __name__ == '__main__':
    fcx, fcy = 0.047, -0.075
    pads = [(0.027, -0.035), (0.107, -0.035), (0.027, -0.115), (0.107, -0.115)]
    print('E30 %.3f MPa  G30 %.3f MPa' % (E30 / 1e6, G30 / 1e6))
    for lab, kw in (('flat 0.5 mm X arms (no web)', dict(hw=0.0)), ('T arms 0.5 mm, web 5 mm', dict(hw=5 * MM)), ('T arms web 5, rigid carrier', dict(hw=5 * MM, rigid_carrier=True))):
        o = model(pads, (fcx, fcy), 0, **kw)
        print(summarise(o, '%s: pad %.2f mm square, kx %.0f ky %.0f kz %.0f N/m (S %.3f), carrier %.2f g (plate %.2f arms %.2f), total %.2f g' % (lab, o['pad_s_mm'], o['kx'], o['ky'], o['kz'], o['S'], o['m_car_g'], o['m_plate_g'], o['m_arms_g'], o['m_tot_g'])))
        print('  per axis', per_axis(o))
