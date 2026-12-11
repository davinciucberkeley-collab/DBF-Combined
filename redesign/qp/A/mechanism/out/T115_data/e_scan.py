import sys; sys.path.insert(0,'.')
import numpy as np, t115_mount12 as T
fc=(0.047,-0.075)
pads=[(0.027,-0.035),(0.107,-0.035),(0.027,-0.115),(0.107,-0.115)]
best=None
for phi in (30,35.26,40):
  for s in np.arange(3.0e-3,5.01e-3,0.1e-3):
    o=T.model(pads,fc,0,hw=5e-3,pad_s=s,phi_deg=phi); pa=T.per_axis(o)
    fs=[pa['x'],pa['y'],pa['z']]
    print(phi,round(s*1e3,2),[round(f,1) for f in fs],'rot',[round(pa[k]) for k in ('rx','ry','rz')],'kc/ks',round(o['kz']/o['kx'],2))
