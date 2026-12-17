import sys, math, json, re
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad')
from amodel import common as c
# analytic exact volumes of the repo dimensions (not the STEP facets)
def seg(r, d): return r*r*math.acos(d/r) - d*math.sqrt(r*r-d*d)
ger = (math.pi*(10.5**2-8**2)+5.5*21-seg(10.5, 8))*12 + (math.pi*10.5**2+5.5*21-seg(10.5, 8))*3
print('GER-001-UR exact analytic', ger)
# tube minus 2 hole cylinders: numeric (grid over each hole disc: wall thickness along the hole axis between z=3.5 repo start and outer surface)
tube = math.pi*(25-16)*552.5215
def hole_removed(z0, ln=4.0):  # repo: cylinder z z0..z0+4, r 2.4 on tube wall (axis along y) ; wall material at lateral offset t, along-axis offset u
    n = 1500; g = (np.arange(n)+.5)/n*4.8-2.4; U, T = np.meshgrid(g, g)   # T across (tube x), U along tube y
    m = U**2+T**2 <= 2.4**2
    zo = np.sqrt(np.maximum(25-T**2, 0)); zi = np.sqrt(np.maximum(16-T**2, 0))
    lo = np.maximum(zi, z0); hi = np.minimum(zo, z0+ln)    # material between inner/outer surfaces inside the cylinder z range
    return float(np.where(m, np.maximum(hi-lo, 0), 0).sum()*(4.8/n)**2)
print('CGE-002-A exact analytic: tube', tube, 'holes (repo z 3.5..7.5)', 2*hole_removed(3.5), '->', tube-2*hole_removed(3.5), ' native-style z>=0 cut', tube-2*hole_removed(0, 7.5))
# STEP circle segment count at the axial min end (local frame)
t = open('C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/CGE-002-A.step').read()
P = np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)", t)])
P = P[np.abs(P).sum(1) > 0]
phi = math.radians(c.TUBE_PHI['A']); R = np.array([[1,0,0],[0,math.cos(-phi),-math.sin(-phi)],[0,math.sin(-phi),math.cos(-phi)]])
L = (R @ (P-np.array([c.TUBE_X['A']*1e3,0,0])).T).T
e0 = L[np.abs(L[:,1]-L[:,1].min()) < 0.01]; r = np.hypot(e0[:,0], e0[:,2])
print('STEP end-face points', len(e0), 'outer r', np.unique(np.round(r[r > 4.5], 3)), 'n outer', int((r > 4.5).sum()))
