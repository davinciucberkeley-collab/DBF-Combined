"""T-115 stage 5 (AM-106 forced-response rule): D-271 elevons in the base, real-part outer-wing swaps, realistic 4-pad FC carrier mount.  Registered into X.CANDS on import."""
import math
import t115_lib as X
import t115_extra as E
from t115_extra import BASE6, lump_nodes

# ---- 1. D-271 elevons: +5.7 g each, uniform over |y| 0.040-0.350 m, lumped at the spar nodes (half of each segment's overlap to either end node)
ELEV_G = 5.7
YN = [0.0, 0.075, 0.150, 0.228, 0.285, 0.300, 0.380]


def elev_mod(F, kind):
    y0, y1 = 0.040, 0.350
    dens = ELEV_G/(y1-y0)
    for sy in (1, -1):
        for a, b in zip(YN, YN[1:]):
            ov = max(0.0, min(b, y1)-max(a, y0))
            for y in (a, b):
                F.lump('s+0.000' if y == 0 else 's%+.3f' % (sy*y), dens*ov/2*1e-3)
ELEV_DM = 2*ELEV_G


def chain(*fs):
    def mod(F, kind):
        for f in fs:
            if f:
                f(F, kind)
    return mod


# ---- 3. FC carrier mount: X-shaped 0.8 mm CF carrier plate (8 mm wide diagonal strips, FC M2 25 x 25 holes on the diagonals), 4 Sorbothane 50 pads at the diagonal ends on a square of side d
FC_G, FC_X, FC_Y, FC_Z = 28.0, 0.030, 0.045, 0.0135     # Kakute H743-Wing 28 g, 30 x 45 x 13.5 mm (AVN-002); x chord, y span; uniform box (EST)
PL_T, PL_W, RHO_CF = 0.8e-3, 8e-3, 1.6e3                # carrier plate thickness, strip width, CF sheet density 1.6 g/cm3 (ACP PDS, as BOM T2)
PAD_T = 3.0e-3                                          # pad thickness (the drawn foam-tape pads are 3.0 mm)
H_FC = PAD_T/2 + PL_T + 2.0e-3 + 5.0e-3                 # FC CG above the pad mid-plane: half pad + plate + 2 mm standoff + 5 mm (EST)


def mount(d, ft=30.0):
    """f_rot = f_trans * d / (2 rho) for in-plane rotations (pads at +-d/2, vertical stiffness k/4 each: K_rot = k d^2 / 4, I = m rho^2);
    yaw f = f_trans * d / (sqrt2 rho_z) (pads at d/sqrt2 from the centre, in-plane stiffness k/4 each: K = k d^2 / 2); k isotropic = m (2 pi ft)^2 (EST)."""
    Ls = d*math.sqrt(2)+PL_W
    ms = Ls*PL_W*PL_T*RHO_CF*1e3     # g per strip
    mp = 2*ms
    m = FC_G+mp
    hp = PAD_T/2+PL_T/2
    Ix_fc = FC_G*((FC_Y**2+FC_Z**2)/12+H_FC**2)*1e6     # g mm2 about the pad mid-plane axes
    Iy_fc = FC_G*((FC_X**2+FC_Z**2)/12+H_FC**2)*1e6
    Iz_fc = FC_G*(FC_X**2+FC_Y**2)/12*1e6
    Ixs = mp*((Ls**2/12+PL_W**2/12)/2*1e6) + mp*hp**2*1e6     # two diagonal strips: each (Ls^2/12 sin^2 + w^2/12 cos^2) about x at 45 deg
    Izs = mp*(Ls**2+PL_W**2)/12*1e6
    Ix, Iy, Iz = Ix_fc+Ixs, Iy_fc+Ixs, Iz_fc+Izs
    rx, ry, rz = (math.sqrt(I/m) for I in (Ix, Iy, Iz))      # mm
    dmm = d*1e3
    f_ax = ft*dmm/(2*rx)
    f_ay = ft*dmm/(2*ry)
    f_z = ft*dmm/(math.sqrt(2)*rz)
    kz = m*1e-3*(2*math.pi*ft)**2                            # N/m total
    E50 = 1.14e6
    G50 = E50/3                                              # Sorbothane 50: dynamic E at 30 Hz 165 psi (data sheet 101); G = E/3 EST
    return dict(d=dmm, m_plate_g=mp, m_iso_g=m, rho=(rx, ry, rz), f_rot=(f_ax, f_ay, f_z), k_total=kz, A_t_comp_mm=kz/E50*1e3, A_t_shear_mm=kz/G50*1e3)


def frot_dict(d, ft=30.0):
    mt = mount(d, ft)
    fi = min(mt['f_rot'][0], mt['f_rot'][1])     # axis mapping of pitch / roll to the board axes is not fixed: both get the lower in-plane value (conservative)
    return {'pit': fi, 'rll': fi, 'yaw': mt['f_rot'][2]}, mt


def mnt_cfg(d, node='s+0.075', ft=30.0, z=0.3):
    fd, mt = frot_dict(d, ft)
    return ('mnt d%d@%s' % (round(d*1e3), node), node, ft, z, dict(frot=fd, zrot=z))


DS = (0.030, 0.045, 0.060, 0.080)
BASES = {
    'E0 as drawn (arms 12x10, pack as drawn)': dict(),
    'E1 arms 12x10 + pack -10 mm': dict(pack=dict(x=X.T.XP-10e-3)),
    'E2 arms 10x8 (RMRC) + pack -10 mm': dict(over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=X.T.XP-10e-3)),
    'E3 arms 9x7 (no US vendor) + pack -10 mm': BASE6,
    'E4 arms 8x6 (RMRC) + pack -10 mm': dict(over=dict(arm_tube=(0.008, 0.006)), pack=dict(x=X.T.XP-10e-3)),
    'E5 arms 10x8 (RMRC), pack as drawn': dict(over=dict(arm_tube=(0.010, 0.008))),
}
CFG_ALL = [('rigid@0.075', 's+0.075', None), ('C6 iso30 rot=30 @0.075', 's+0.075', 30.0, 0.3),
           ('C7b mount t30 rot rigid@0.075', 's+0.075', 30.0, 0.3, dict(frot=-1))] + [mnt_cfg(d) for d in DS]
for nm, kw in BASES.items():
    X.reg(nm, 'screen', 'stage 5: D-271 elevons in the base; mounts d 30 / 45 / 60 / 80', cfg=CFG_ALL, mod=elev_mod, detail=True, **kw)

for nm in ('E2 arms 10x8 (RMRC) + pack -10 mm', 'E3 arms 9x7 (no US vendor) + pack -10 mm', 'E1 arms 12x10 + pack -10 mm'):
    cfg = []
    for node in ('s+0.000', 's+0.075', 's+0.150'):
        for d in (0.045, 0.060):
            cfg.append(mnt_cfg(d, node))
    X.reg('ST ' + nm, 'screen', 'FC station sweep', cfg=cfg, mod=elev_mod, detail=True, **dict(BASES[nm]))


def sw(name, over=None, mod=None):
    b = dict(BASES['E2 arms 10x8 (RMRC) + pack -10 mm'])
    ov = dict(b['over'])
    ov.update(over or {})
    X.reg(name, 'subtract', 'real-part swap, see report', cfg=[mnt_cfg(0.045), mnt_cfg(0.060), ('rigid@0.075', 's+0.075', None)], mod=chain(elev_mod, mod), over=ov, pack=b['pack'], detail=True)


sw('O1 E2 + fin tube 14x12 (was 16x14)', over=dict(fin_tube=(0.014, 0.012, 3e-3, 0.055)))
sw('O2 E2 + fin rib tube 12x10 (was 14x12)', over=dict(rib_tube=(0.012, 0.010)))
sw('O3 E2 + fin fairing foam 2 mm (was 3)', over=dict(fin_tube=(0.016, 0.014, 2e-3, 0.055)))
sw('O4 E2 + root fitting pocketed -4 g each', mod=lump_nodes(['f+1r', 'f-1r'], -8))
sw('O5 E2 + O1 + O2 + O3 + O4', over=dict(fin_tube=(0.014, 0.012, 2e-3, 0.055), rib_tube=(0.012, 0.010)), mod=lump_nodes(['f+1r', 'f-1r'], -8))
sw('O6 E2 + foot shoes -1 g each (4)', mod=lump_nodes(['f+1+1', 'f+1-1', 'f-1+1', 'f-1-1'], -4))


# ---- stage 5b: E2 (arms 10x8 RMRC, stock) with higher-frequency / further-out mounts
_b = dict(BASES['E2 arms 10x8 (RMRC) + pack -10 mm'])
_cf = []
for node in ('s+0.075', 's+0.150'):
    for d, ft, z in ((0.080, 30.0, 0.3), (0.080, 40.0, 0.3), (0.060, 40.0, 0.3), (0.100, 30.0, 0.3), (0.100, 40.0, 0.3), (0.080, 30.0, 0.5)):
        c = mnt_cfg(d, node, ft, z)
        _cf.append(('mnt d%d ft%g z%g@%s' % (round(d*1e3), ft, z, node),) + c[1:])
X.reg('F2 E2 mount sweep (d, f_trans, zeta, station)', 'screen', 'stage 5b', cfg=_cf, mod=elev_mod, detail=True, **_b)

# conductor 2026-12-02 (AM-106): E5 = E2 without the pack move (no CG change), with the passing mounts of F2
_cf5 = []
for d, ft, z, node in ((0.080, 40.0, 0.3, 's+0.075'), (0.080, 50.0, 0.3, 's+0.075'), (0.100, 40.0, 0.3, 's+0.075')):
    c = mnt_cfg(d, node, ft, z)
    _cf5.append(('mnt d%d ft%g z%g@%s' % (round(d*1e3), ft, z, node),) + c[1:])
X.reg('F5 E5 arms 10x8, pack as drawn, mount sweep', 'screen', 'stage 5c (conductor)', cfg=_cf5, mod=elev_mod, detail=True, **dict(BASES['E5 arms 10x8 (RMRC), pack as drawn']))
_cf6 = []
for d, ft, z, node in ((0.080, 35.0, 0.3, 's+0.075'), (0.090, 35.0, 0.3, 's+0.075'), (0.080, 35.0, 0.3, 's+0.150'), (0.065, 35.0, 0.3, 's+0.075')):
    c = mnt_cfg(d, node, ft, z)
    _cf6.append(('mnt d%d ft%g z%g@%s' % (round(d*1e3), ft, z, node),) + c[1:])
X.reg('F6 E5 arms 10x8, pack as drawn, 35 Hz mounts', 'screen', 'stage 5c (conductor)', cfg=_cf6, mod=elev_mod, detail=True, **dict(BASES['E5 arms 10x8 (RMRC), pack as drawn']))
