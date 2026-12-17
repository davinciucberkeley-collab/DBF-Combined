import sys, math
sys.dont_write_bytecode = True
CAD = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'
for p in (CAD, CAD + '/../../../fusion', CAD + '/../../..'): sys.path.insert(0, p)
from amodel import wing as w, common as c, electrical as e
mm=1e3
def area(L): return 0.5 * sum(L[i][0] * L[(i + 1) % len(L)][1] - L[(i + 1) % len(L)][0] * L[i][1] for i in range(len(L)))
fl = w.fin_fairing_loop(); print('fin loop', len(fl), area(fl)*1e6, 'FIN_H', w.FIN_H*mm, 'YFIN', c.YFIN*mm, 'vol', abs(area(fl))*2*w.FIN_H*1e9)
print('x range', min(p[0] for p in fl)*mm, max(p[0] for p in fl)*mm, 'y', min(p[1] for p in fl)*mm, max(p[1] for p in fl)*mm)
print('XH', w.XH*mm, 'XFIN_T', c.XFIN_T*mm, 'RIB_Y', w.RIB_Y*mm, 'RIB_OD', w.RIB_OD*mm, 'FIN_OD', c.FIN_OD*mm)
print('groove vol', math.pi*(w.RIB_OD/2+0.0015)**2*(c.XFIN_T-w.XH)*1e9)
sl = w.strip_loop(); print('strip', len(sl), area(sl)*1e6, 'SKIN_Y', w.SKIN_Y*mm, 'vol', abs(area(sl))*2*w.SKIN_Y*1e9)
print('strip loop', [(round(a*mm,3),round(b*mm,3)) for a,b in sl][:40])
print('CN', 'CN_Y', w.CN_Y*mm, 'CN_SLV_A', w.CN_SLV_A*mm, 'CN_FL_T', w.CN_FL_T*mm, 'CN_FL_X', [v*mm for v in w.CN_FL_X], 'CN_FL_Z', w.CN_FL_Z*mm, 'CN_SK_RO', w.CN_SK_RO*mm, 'CN_SK_X0', w.CN_SK_X0*mm, 'BR_Z', c.BR_Z*mm if hasattr(c,'BR_Z') else w.BR_Z*mm, 'SPAR_X', c.SPAR_X*mm, 'CN_BORE', w.CN_BORE*mm)
