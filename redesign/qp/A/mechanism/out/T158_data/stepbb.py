import re,sys,numpy as np
D='C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
for pid in sys.argv[1:]:
    t=open(D+pid+'.step').read()
    P=np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)",t)])
    nz=P[np.abs(P).sum(1)>0]
    print(pid,len(P),len(nz),nz.min(0).round(3).tolist(),nz.max(0).round(3).tolist())
