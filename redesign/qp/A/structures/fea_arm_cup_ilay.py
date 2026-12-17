"""T-115 / D-272: cup PETG principal-stress direction and the stress component along two candidate layer-normal axes, for the strike cases.
Re-solves the tagged mesh (fea_arm.run) and reports, for S1/S2/S3 and the flight cases, the cup max principal stress p1 and, at that point,
the angle of the p1 direction to (a) the arm axis y (layer normal if the cup is printed sleeve-axis up) and (b) the plate normal (cup frame x,
layer normal if printed plate-flat), plus the normal stress sigma_nn on each of those two axes (what an interlayer allowable would be judged on),
max over all Gauss points of the cup and over the cup points outside a 1 mm sphere of the hot spot.
usage: python -I fea_arm_cup_ilay.py TAG  (mesh out_fea/mesh_L0_<TAG>.npz must exist, tag as used by fea_arm.py --variant current)"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fea_arm as F  # noqa: E402

tag = sys.argv[1]
res = F.run(0, 'current' + tag)
M, S, xg = res['M'], res['S'], res['xg']
cm = M == 2
xr = xg[cm].reshape(-1, 3)
basis = np.vstack([res['n'], res['t1'], res['t2']])
c, s = math.cos(math.radians(F.CANT)), math.sin(math.radians(F.CANT))
rot, n, P = F.motor_frame()
ax_y = np.array([0.0, 1.0, 0.0])
ax_n = -n                                      # plate normal (cup frame x), global
out = {}
for name, fl, combos in F.load_cases():
    kp = 1.0 if not fl else F.KP
    best = None
    for Fv, Mo in combos:
        cvec = np.concatenate([basis @ Fv, basis @ Mo])
        sig = np.einsum('k,kegs->egs', cvec, S[:, cm]).reshape(-1, 6)
        T = np.zeros((len(sig), 3, 3))
        T[:, 0, 0], T[:, 1, 1], T[:, 2, 2] = sig[:, 0], sig[:, 1], sig[:, 2]
        T[:, 1, 2] = T[:, 2, 1] = sig[:, 3]; T[:, 0, 2] = T[:, 2, 0] = sig[:, 4]; T[:, 0, 1] = T[:, 1, 0] = sig[:, 5]   # Voigt order of fea_arm.principal: yz, xz, xy
        w, v = np.linalg.eigh(T)
        p1 = w[:, 2]
        k = int(np.argmax(p1))
        e1 = v[k, :, 2]
        snn_y = float(np.einsum('i,ij,j->', ax_y, T[k], ax_y)); snn_n = float(np.einsum('i,ij,j->', ax_n, T[k], ax_n))
        # interlayer: max normal stress over all cup Gauss points on each axis
        sy = np.einsum('i,eij,j->e', ax_y, T, ax_y); sn = np.einsum('i,eij,j->e', ax_n, T, ax_n)
        far = np.linalg.norm(xr - xr[k], axis=1) >= 1.0
        rec = dict(p1=float(p1[k]), at=[round(float(a), 2) for a in xr[k]],
                   ang_to_arm_axis_deg=round(math.degrees(math.acos(min(1, abs(float(e1 @ ax_y))))), 1),
                   ang_to_plate_normal_deg=round(math.degrees(math.acos(min(1, abs(float(e1 @ ax_n))))), 1),
                   sigma_nn_arm_axis_at_peak=round(snn_y, 2), sigma_nn_plate_normal_at_peak=round(snn_n, 2),
                   max_sigma_arm_axis_all=round(float(sy.max()), 2), max_sigma_plate_normal_all=round(float(sn.max()), 2),
                   max_sigma_arm_axis_outside_1mm=round(float(sy[far].max()), 2), max_sigma_plate_normal_outside_1mm=round(float(sn[far].max()), 2),
                   factor=kp)
        if best is None or rec['p1'] > best['p1']:
            best = rec
    out[name[:2]] = best
json.dump(out, open(os.path.join(F.OUT, 'cup_ilay%s.json' % tag), 'w'), indent=1)
for k, v in out.items():
    print(k, v)
