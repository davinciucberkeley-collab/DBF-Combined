import json,re,sys,math,numpy as np
sys.path.insert(0,'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad'); 
from amodel import wing as w, common as c
D='C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
def pts(pid):
    t=open(D+pid+'.step').read()
    P=np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)",t)])
    return P[np.abs(P).sum(1)>0]
def ext(P): return (P.max(0)-P.min(0))
def Rz(a): a=math.radians(a); return np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
def Rx(a): a=math.radians(a); return np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
an=json.load(open('an_b1.json'))
def nat(k): m=an[k]; b=m['api_bbox_mm']; return np.array(b[3:])-np.array(b[:3]), m['exact_vol_mm3']
rows=[]
def row(pid,key,stepsize,axmap,repoV,dens,repomass,note=''):
    ns,V=nat(key); ns=ns[list(axmap)]   # reorder native to repo axis order
    d=np.abs(ns-stepsize); vd=(V/repoV-1)*100
    rows.append((pid,key,V,repoV,vd,ns.round(3).tolist(),np.round(stepsize,3).tolist(),d.max(),V*dens/1000,repomass,note))
# axis-aligned parts: step extents in world axes
for pid in ['WNG-003-C','WNG-004-R','WNG-004-L','WNG-005-R','WNG-005-L']:
    P=pts(pid); V=math.pi*(4.9**2-2**2)*20
    row(pid,pid,ext(P),(0,1,2),V,1.27,1.42,'repo mass is the print basis (printed_mass.json), not density x volume')
for pid in ['FIN-002-R','FIN-002-L']:
    P=pts(pid); V=math.pi*(12.5**2-11.5**2)*215.5
    row(pid,pid,ext(P),(1,0,2),V,1.6,26.0)   # native (x,y,z)=(rad,axial,rad) -> repo (x=axial,y=rad,z=rad): native idx (1,0,2)
P=pts('CGE-010-C'); row('CGE-010-C','CGE-010-C',ext(P),(1,0,2),math.pi*1.5**2*37.5,1.6,0.42,'BUILD-GUIDE-A.md:64 gives a range 0.14-0.42')
P=pts('CGE-010-LL'); row('CGE-010-LL','CGE-010-LL',ext(P),(1,0,2),math.pi*1.5**2*13.0,1.6,0.15,'BUILD-GUIDE-A.md:285 (x2 = 0.3 g)')
# strut: local frame
ang=math.degrees(math.atan2(w.STRUT_E[1]-w.STRUT_S[1],w.STRUT_E[0]-w.STRUT_S[0]))
for sd,sg in (('R',1),('L',-1)):
    P=pts('CGE-005-'+sd); at=np.array([w.STRUT_S[0]*1e3,sg*w.STRUT_S[1]*1e3,0]); loc=(Rz(-sg*ang)@(P-at).T).T
    e=ext(loc); V=math.pi*(16-9)*289.952
    row('CGE-005-'+sd,'CGE-005-'+sd,e,(1,0,2),V,1.6,10.2,'local frame: STEP points transformed by the inverse of the CAD pose (at STRUT_S, rotate Z %s ang), radial extent from rim seam points only'%('+' if sg>0 else '-'))
# doublers
vrepo=w.dbl_volume_m3()*1e9
for pid,sg in (('CGE-009-LL',-1),('CGE-009-UR',1)):
    P=pts(pid); at=np.array([c.TUBE_X['A']*1e3,0,0]); loc=(Rx(-c.TUBE_PHI['A'])@(P-at).T).T
    ax=loc[:,1]; rad=np.hypot(loc[:,0],loc[:,2]); 
    e=np.array([2*rad.max(),ax.max()-ax.min(),2*rad.max()])
    lo=rad[np.abs(ax-ax.min())<0.01]; hi=rad[np.abs(ax-ax.max())<0.01]
    print(pid,'STEP local axial',ax.min().round(3),ax.max().round(3),'rmax',rad.max().round(3),'r at min-end',lo.round(3).tolist()[:6],'r at max-end',hi.round(3).tolist()[:6])
    row(pid,pid,e,(0,2,1),vrepo,1.6,1.7,'repo volume = wing.py:736 dbl_volume_m3 (no exit hole); STEP bbox has the exit hole but its points are inside; taper end checked above')
json.dump([list(map(lambda x:x if not isinstance(x,np.floating) else float(x),r)) for r in rows],open('cmp_b1.json','w'),indent=1,default=float)
print('repo dbl vol',vrepo)
for r in rows: print(r[0],'Vnat %.2f Vrepo %.2f d %.3f%% bbox nat %s step %s maxdiff %.3f mass_nat %.3f repo %s'%(r[2],r[3],r[4],r[5],r[6],r[7],r[8],r[9]))
