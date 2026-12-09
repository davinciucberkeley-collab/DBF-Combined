import json,sys,re,numpy as np
sys.path.insert(0,'../T154_data'); import analyze as A
exp=json.load(open('exp_b2.json')); rec=json.load(open('build_b2_out.json'))
D='C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
def step_ext(pid):
    t=open(D+pid+'.step').read()
    P=np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)",t)])
    P=P[np.abs(P).sum(1)>0]; return P.max(0)-P.min(0)
rows=[]
for b in rec['build']:
    k=b['key']
    if b['http']!=200 or k not in exp: continue
    m=A.meas(b['result']); t=json.loads(b['result'])['tjsData']; V=float(t['massProperties']['volume'])*1e9
    bb=np.array(m['api_bbox_mm']); ne=bb[3:]-bb[:3]
    e=exp[k]; se=step_ext(e['step'])
    dstep=np.abs(np.sort(ne)-np.sort(se)).max(); dcon=np.abs(np.sort(ne)-np.sort(e['ext'])).max()
    vd=(V/e['vol']-1)*100
    ok=dstep<=0.1 and abs(vd)<=1
    rows.append(dict(part=k,V=V,Vrepo=e['vol'],vd=vd,native_ext=np.round(ne,3).tolist(),step_ext=np.round(se,3).tolist(),dstep=dstep,dcon=dcon,res='PASS' if ok else 'MISS',mass=e.get('mass'),note=e.get('note','')))
    print(k,'V %.2f repo %.2f (%+.3f%%) native %s step %s dSTEP %.3f dCtor %.3f %s'%(V,e['vol'],vd,np.round(ne,2).tolist(),np.round(se,2).tolist(),dstep,dcon,'PASS' if ok else 'MISS'))
json.dump(rows,open('cmp_b2.json','w'),indent=1,default=float)
