import sys, math
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'): sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
mm=1e3
for st in e.ST:
    cd = e.CD[st]
cd = e.CD['UR']
for k, v in cd.items(): print(k, str(v)[:600])
