"""T-115 / D-272 fin10: forced-response sweep for the AS-DRAWN design (conductor 2026-12-02, sub-decision C).
Base = E2 of stage 5 (T-091 tooling imported, unchanged): D-271 elevons, arms 10x8 (FE section, -11.1 g), FC node s+0.075, with
  - pack 8 mm toward the hub (x = XP - 8e-3; the CAD PACK_X moved by common.T115_PACK_DX = -0.008),
  - cups +6.1 g and doublers -1.2 g (CAD part table vs the T-115 baseline: CGE-003 10.48 vs 8.96 g x4, CGE-009 1.71 vs 2.01 g x4), lumped at the four motors,
  - FC soft mount net +2.3 g (CAD part table, A_FC_SOFT=1 vs 0), lumped at the FC node.
Mount: the pad coordinates and the carrier plate of the CAD (fc_layout_fin10.json, dumped from cad/amodel/electrical.py): pads at FC centre +- 20 mm (x) and +- 40 mm (y), 3 mm Sorbothane 50, translation 40 Hz (EST),
zeta 0.3.  Rotation frequencies as stage 5 (pads at +-dx/2, +-dy/2, vertical stiffness k/4 each, k = m (2 pi ft)^2 isotropic) but PER AXIS:
  about x (roll)  f = ft dy / (2 rho_x);  about y (pitch)  f = ft dx / (2 rho_y);  yaw  f = ft sqrt(dx^2 + dy^2) / (2 rho_z),
with rho from the mass distribution of the FC box + the drawn carrier (raster inertia of the CAD polygon).  Variant 'min' = stage 5 mapping (both pitch and roll get the lower in-plane value).
Run:  python -I t115_run.py <names> fin10.json all   (names: F10 ...)"""
import os, json, math
import t115_lib as X
import t115_s5 as S
from t115_extra import lump_nodes

HERE = os.path.dirname(os.path.abspath(__file__))
LY = json.load(open(os.path.join(HERE, 'fc_layout_fin10.json')))
FC_G, FC_X, FC_Y, FC_Z = 28.0, 0.030, 0.045, 0.0135
PL_T, PAD_T = LY['CAR_T'], LY['SB_T']
H_FC = PAD_T/2 + PL_T + LY['SPC_H'] + 5.0e-3      # FC CG above the pad mid-plane: half pad + plate + spacer + 5 mm (EST, as stage 5)
E50 = 1.14e6


def mount_rect(dx, dy, ft=40.0, per_axis=True):
    mp = LY['CAR_G']
    m = FC_G + mp
    a = LY['CAR_AREA']
    hp = PAD_T/2 + PL_T/2
    Ix_fc = FC_G*((FC_Y**2 + FC_Z**2)/12 + H_FC**2)*1e6          # g mm2 about the pad mid-plane axes (x chordwise, y spanwise)
    Iy_fc = FC_G*((FC_X**2 + FC_Z**2)/12 + H_FC**2)*1e6
    Iz_fc = FC_G*(FC_X**2 + FC_Y**2)/12*1e6
    Ix_p = mp*(LY['CAR_IXX']/a)*1e6 + mp*hp**2*1e6
    Iy_p = mp*(LY['CAR_IYY']/a)*1e6 + mp*hp**2*1e6
    Iz_p = mp*((LY['CAR_IXX'] + LY['CAR_IYY'])/a)*1e6
    rx, ry, rz = (math.sqrt(I/m) for I in (Ix_fc + Ix_p, Iy_fc + Iy_p, Iz_fc + Iz_p))      # mm
    f_x = ft*dy*1e3/(2*rx)       # rotation about x: pads at y = +-dy/2
    f_y = ft*dx*1e3/(2*ry)       # rotation about y: pads at x = +-dx/2
    f_z = ft*math.hypot(dx, dy)*1e3/(2*rz)
    kz = m*1e-3*(2*math.pi*ft)**2
    fd = dict(pit=f_y, rll=f_x, yaw=f_z) if per_axis else dict(pit=min(f_x, f_y), rll=min(f_x, f_y), yaw=f_z)
    return fd, dict(m_iso_g=m, rho_mm=(rx, ry, rz), f_about_x=f_x, f_about_y=f_y, f_yaw=f_z, k_total=kz, A_pad_mm2=kz/4/E50*PAD_T*1e6)


def cfg(dx, dy, ft, z, per_axis, node='s+0.075'):
    fd, info = mount_rect(dx, dy, ft, per_axis)
    return ('mnt dx%g dy%g ft%g z%g %s@%s' % (dx*1e3, dy*1e3, ft, z, 'axis' if per_axis else 'min', node), node, ft, z, dict(frot=fd, zrot=z)), info


def mod_all(F, kind):
    S.elev_mod(F, kind)
    lump_nodes(['m+1+1', 'm+1-1', 'm-1+1', 'm-1-1'], 6.1 - 1.2)(F, kind)
    lump_nodes(['s+0.075'], 2.3)(F, kind)


DX, DY = LY['SB_DX'], LY['SB_DY']
INFO = {}
_cf = []
for pa in (True, False):
    c, info = cfg(DX, DY, 40.0, 0.3, pa)
    _cf.append(c); INFO[c[0]] = info
_c80, info80 = cfg(0.080, 0.080, 40.0, 0.3, False)      # fin7 reference (square d80, stage 5 mapping): reconciles with fin7 (pack -10, no extra masses)
_cf.append(_c80); INFO[_c80[0]] = info80
X.reg('F10 as drawn: arms 10x8, pack -8 mm, pads dx40 x dy80, +2.3 g mount, cups / doublers', 'as drawn', 'fin10', cfg=_cf, mod=mod_all, detail=True,
      over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=X.T.XP - 8e-3))
if __name__ == '__main__':
    print(json.dumps(INFO, indent=1))
