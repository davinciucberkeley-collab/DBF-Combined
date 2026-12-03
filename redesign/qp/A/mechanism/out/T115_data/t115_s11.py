"""T-115 / D-272 fin11: pitch pad spacing dx swept at the REAL drawn coordinates (per-axis mount model, no min substitution): FC centre moved aft so the inboard pad row stays at x 27,
dx = 53 (inboard pads 27..80: the RX hood starts at x 84.5), 60, 70, 80 mm; dy = 80 mm; layouts dumped from cad/amodel/electrical.py (A_FC_SOFT=1, A_FC_DX, A_SB_DX) into fc_layout_fin11_dx*.json.
Base as fin10 (E2: arms 10x8, pack -8 mm, cups / doublers +4.9 g at the motors, mount +2.3 g at the FC node).  The model puts the FC mass and the mount at the beam node s+0.075 (y): the FC x shift is not in the beam FE
(the FE has no chordwise position for it) and the pad centroid is on the FC CG (x and y), so the FC-CG / pad-centroid offset is zero by construction in x (pads symmetric about the FC) and in y (rows at FC y +-40).
"""
import os, json, math
import t115_lib as X
import t115_s5 as S
from t115_extra import lump_nodes
HERE = os.path.dirname(os.path.abspath(__file__))
FC_G, FC_X, FC_Y, FC_Z = 28.0, 0.030, 0.045, 0.0135
E50 = 1.14e6
def mount_rect(dx, dy, ft=40.0, per_axis=True, LY=None):
    PL_T, PAD_T = LY['CAR_T'], LY['SB_T']
    H_FC = PAD_T/2 + PL_T + LY['SPC_H'] + 5.0e-3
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



def cfg(LYd, ft, z, node='s+0.075'):
    dx, dy = LYd['SB_DX'], LYd['SB_DY']
    fd, info = mount_rect(dx, dy, ft, True, LYd)
    return ('mnt dx%g dy%g ft%g z%g axis@%s' % (round(dx*1e3), round(dy*1e3), ft, z, node), node, ft, z, dict(frot=fd, zrot=z)), info


def mod_all(F, kind):
    S.elev_mod(F, kind)
    lump_nodes(['m+1+1', 'm+1-1', 'm-1+1', 'm-1-1'], 6.1 - 1.2)(F, kind)
    lump_nodes(['s+0.075'], 2.3)(F, kind)


INFO = {}
_cf = []
for dxs in ('0.053', '0.060', '0.070', '0.080'):
    LYd = json.load(open(os.path.join(HERE, 'fc_layout_fin11_dx%s.json' % dxs)))
    c, info = cfg(LYd, 40.0, 0.3)
    _cf.append(c); INFO[c[0]] = info
X.reg('F11 as drawn: arms 10x8, pack -8 mm, pad dx sweep (dy80), +2.3 g mount, cups / doublers', 'as drawn', 'fin11', cfg=_cf, mod=mod_all, detail=True,
      over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=X.T.XP - 8e-3))
if __name__ == '__main__':
    print(json.dumps({k: dict(f_x=v['f_about_x'], f_y=v['f_about_y'], f_z=v['f_yaw']) for k, v in INFO.items()}, indent=1))
