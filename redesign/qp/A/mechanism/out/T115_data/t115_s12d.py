"""T-115 / D-272 fin12: forced-response + gain-margin sweep for the AS-DRAWN design with the ANISOTROPIC Sorbothane-30 shear mount (conductor sub-decisions C, D, 2026-12-02).
Mount model: t115_mount12.py (6-DOF rigid FC on the beam-FE carrier of the real shape, 4 pads at the real coordinates (27, 107) x (-35, -115) mm, FC CG at (47, -75): 20 mm FORWARD of the pad centroid (67, -75),
pads 4.74 mm square x 6.35 mm, shear kx ~ ky ~ 486 N/m (with block bending), compression kz 2,493 N/m, tan delta 0.8 -> zeta 0.40).  Per-axis translation frequencies (x, y, z) feed the forced response
(SDOF transmissibility per FE axis on the FC node), per-axis rotation frequencies (about x, y, z) feed the gyro-seen rotation filter of the gain margins (as stage 5).  The eigen modes of the mount include the CG offset,
the carrier flexibility and the coupling of pitch with x and z (lowest mode with >= 25 % kinetic-energy share in the axis is used: conservative).
Base as fin10 / fin11: E2 (arms 10x8, pack -8 mm), cups / doublers +4.9 g at the motors, mount net mass at the FC node (from fc_layout_fin12.json).
Run: python -I t115_run12.py <names> fin12.json all"""
import os, json, math
import numpy as np
import t115_lib as X
import t115_s5 as S
from t115_extra import lump_nodes
HERE = os.path.dirname(os.path.abspath(__file__))
LY = json.load(open(os.path.join(HERE, 'fc_layout_fin12.json')))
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
    lump_nodes(['s+0.075'], LY['mount_net_g'])(F, kind)


def cfgz(fz, z=0.40, node='s+0.075'):
    fd = dict(pit=FW['ry'], rll=FW['rx'], yaw=FW['rz']); fiso = (FW['x'], FW['y'], fz)
    return ('DIAG fz%g zeta%g f_trans %s Hz f_rot %s Hz@%s' % (fz, z, '/'.join('%.0f' % f for f in fiso), '/'.join('%.0f' % fd[k] for k in ('rll', 'pit', 'yaw')), node), node, fiso, z, dict(frot=fd, zrot=z))
_cf = [cfgz(fz) for fz in (40.0, 50.0, 60.0, 70.0)]
X.reg('F12D diagnostic (z frequency swept, x y rot as fin12): arms 10x8, pack -8 mm, anisotropic Sorbothane-30 shear mount at real pads, cups / doublers', 'as drawn', 'fin12d', cfg=_cf, mod=mod_all, detail=True,
      over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=X.T.XP - 8e-3))
