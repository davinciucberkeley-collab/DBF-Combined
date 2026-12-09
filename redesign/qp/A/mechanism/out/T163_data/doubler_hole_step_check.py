"""T-163 M-3: count STEP points on the CGE-009 exit hole in the tube frame. Stdlib + numpy, reads STEP text only.
Run: python -I doubler_hole_step_check.py   (from any directory)"""
import re, math, numpy as np
D = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
XA = -84.5                      # TUBE_X['A'] mm: HUB x -0.069 + CAGE_DX (-0.012 + T083_DX 0.003) - TUBE_DX 0.0065 (common.py:43-45,85)
phi = math.atan2(0.156, 0.228)  # TUBE_PHI['A'] (common.py:88), YM, ZM = 0.228, 0.156
for key, sg in (('LL', -1), ('UR', 1)):
    t = open(D + 'CGE-009-%s.step' % key).read()
    P = np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)", t)])
    P = P[np.abs(P).sum(1) > 0]; P[:, 0] -= XA
    c, s = math.cos(phi), math.sin(phi)
    Q = np.c_[P[:, 0], P[:, 1] * c + P[:, 2] * s, -P[:, 1] * s + P[:, 2] * c]
    d = np.hypot(Q[:, 0], Q[:, 1] - sg * 18.0); m = d <= 2.45
    print(key, 'points', len(P), 'tube-frame s range %.3f..%.3f' % (Q[:, 1].min(), Q[:, 1].max()), '| on hole (within 2.45 of s=%+d, x=0):' % (sg * 18), int(m.sum()),
          '| centroid x %.4f s %.4f | dist %.4f..%.4f mm | z %.3f..%.3f' % (Q[m, 0].mean(), Q[m, 1].mean(), d[m].min(), d[m].max(), Q[m, 2].min(), Q[m, 2].max()))
