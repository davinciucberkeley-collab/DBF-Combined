"""T-133 copy of T115_data/t115_s13.py with the two T-123a model defects fixed (see the T-133 fix comments)."""
"""T-115 / D-272 fin13: forced-response + gain-margin sweep for the AS-DRAWN design with the ANISOTROPIC Sorbothane-30 shear mount (conductor sub-decisions C, D, 2026-12-02).
Mount model: t115_mount12.py (6-DOF rigid FC on the beam-FE carrier of the real shape, 4 pads at the real coordinates (27, 107) x (-35, -115) mm, FC CG at (47, -75): 20 mm FORWARD of the pad centroid (67, -75),
pads 4.74 mm square x 6.35 mm, shear kx ~ ky ~ 486 N/m (with block bending), compression kz 2,493 N/m, tan delta 0.8 -> zeta 0.40).  Per-axis translation frequencies (x, y, z) feed the forced response
(SDOF transmissibility per FE axis on the FC node), per-axis rotation frequencies (about x, y, z) feed the gyro-seen rotation filter of the gain margins (as stage 5).  The eigen modes of the mount include the CG offset,
the carrier flexibility and the coupling of pitch with x and z (lowest mode with >= 25 % kinetic-energy share in the axis is used: conservative).
Base as fin10 / fin11: E2 (arms 10x8, pack -8 mm), cups / doublers +4.9 g at the motors, mount net mass at the FC node (from fc_layout_fin13.json).
Run: python -I t115_run12.py <names> fin13.json all"""
import os, json, math
import numpy as np
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "T115_data")))
import t115_lib as X
import t115_s5 as S
from t115_extra import lump_nodes
HERE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T115_data'))
LY = json.load(open(os.path.join(HERE, 'fc_layout_fin13.json')))
FW = LY['freq']      # Hz per axis from the mount eigen analysis


def forced12(F, res, node, win, fiso=None, zetas=(0.01, 0.005), ziso=0.1, zpad=None):
    """as t115_lib.forced, but the isolator is per FE axis (fiso = (fx, fy, fz) Hz, SDOF transmissibility with damping ratio ziso on each axis)"""
    import t089_fvib as FV
    M = FV.Modal(F, res); idx = F._idx; V = np.array([r[2] for r in res])
    phi = np.array([[abs(v[6*idx[node]+q]) for q in range(3)] for v in V]); wi = 2*math.pi*M.f; out = {}
    sh = np.array([r[1].get('pad', 0.0) for r in res])
    for z in zetas:
        zv = z if zpad is None else z*(1-sh)+zpad*sh
        tot = []
        for rpm in X.RR:
            om = rpm/60*2*math.pi; thr = FV.thrust_static(rpm); a = np.zeros(3)
            for mult, fm, g in ((1, FV.UUN*om**2, M.g1), (2, 0.05*thr, M.g2)):
                w = mult*om; h = 1.0/np.sqrt((wi*wi-w*w)**2+(2*zv*wi*w)**2); c = w*w*fm*g*h
                if fiso:
                    tq = np.array([X.tz(w, f, ziso) for f in fiso]) if isinstance(fiso, (tuple, list)) else np.array([X.tz(w, fiso, ziso)]*3)
                    a += (c[:, None]*phi*tq[None, :]).sum(axis=0)
                else:
                    a += (c[:, None]*phi).sum(axis=0)
            tot.append(a.sum())
        tot = np.array(tot); k = int(np.argmax(tot)); lo, hi = win
        out[str(z)] = dict(sweep=float(tot[k]), rpm=float(X.RR[k]), window=float(tot[(X.RR >= lo) & (X.RR <= hi)].max()), sweep_from_hover=float(tot[X.RR >= lo].max()))
    return out
X.forced = forced12


def cfg(z, ft_scale=1.0, node='s+0.075', tag=''):
    fd = dict(pit=FW['ry']*ft_scale, rll=FW['rx']*ft_scale, yaw=FW['rz']*ft_scale)
    fiso = (FW['x']*ft_scale, FW['y']*ft_scale, FW['z']*ft_scale)
    return ('mnt12 zeta%g%s f_trans %s Hz f_rot %s Hz@%s' % (z, tag, '/'.join('%.0f' % f for f in fiso), '/'.join('%.0f' % fd[k] for k in ('rll', 'pit', 'yaw')), node), node, fiso, z, dict(frot=fd, zrot=z))


def mod_all(F, kind):
    S.elev_mod(F, kind)
    lump_nodes(['m+1+1', 'm+1-1', 'm-1+1', 'm-1-1'], 6.1 - 1.2)(F, kind)
    if MOUNT_LUMP: lump_nodes(['s+0.075'], LY['mount_net_g'])(F, kind)


# T-133 fix 2 (A_FC_SOFT double count): with A_FC_SOFT=1 (CAD default) avionics_g already holds the drawn soft mount (+3.28 g), so the
# mount_net_g lump is added only when the CAD is read with A_FC_SOFT=0 (the fin13 / T-123a method).  T-133 runs use A_FC_SOFT=0 + lump.
MOUNT_LUMP = os.environ.get('A_FC_SOFT', '1') == '0'


_cf = [cfg(0.40), cfg(0.30, tag=' sens'), cfg(0.40, 0.9, tag=' f x0.9 sens')]
# T-133 fix 1 (double-counted pack move): X.T.XP is read from the CAD PACK_X, which already contains T115_PACK_DX = -0.008,
# so the original 'X.T.XP - 8e-3' placed the pack at -45 mm.  The forward stop is X.T.XP (-37 mm), the flying (aft) stop X.T.XP + TRIM (-8 mm).
X_FWD = X.T.XP; X_FLY = X.T.XP + X.T.m.TRIM
X.reg('F13 as drawn: arms 10x8, pack -8 mm, INCLINED (focalised) Sorbothane-30 pads, T-carrier, cups / doublers', 'as drawn', 'fin13', cfg=_cf, mod=mod_all, detail=True,
      over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=X_FWD))
