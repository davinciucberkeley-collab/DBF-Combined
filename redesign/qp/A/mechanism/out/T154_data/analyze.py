import json,sys
import numpy as np
def meas(res):
    t=json.loads(res)['tjsData']
    P=[];V=0.0
    for g in [g for g in t['tjs']['geometries'] if 'normal' in g['data']['attributes']]:
        d=g['data']; p=np.array(d['attributes']['position']['array']).reshape(-1,3)
        i=np.array(d['index']['array']).reshape(-1,3) if 'index' in d else np.arange(len(p)).reshape(-1,3)
        P.append(p); a,b,c=p[i[:,0]],p[i[:,1]],p[i[:,2]]
        V+=np.einsum('ij,ij->',a,np.cross(b,c))/6
    rv=t['resolvedValues']; bb=rv['boundingBox']
    mp=t['massProperties']
    out=dict(n_solids=t['summary']['solidCount'],mesh_bbox_mm=(np.vstack(P).min(0).round(3).tolist(),np.vstack(P).max(0).round(3).tolist()),mesh_vol_mm3=round(V,3),
      api_bbox_mm=[round(float(bb[k])*1e3,3) for k in('minX','minY','minZ','maxX','maxY','maxZ')],api_vol_mm3=round(float(rv['volume'])*1e9,3))
    return out
if __name__=='__main__':
    rec=json.load(open(sys.argv[1])); keys=sys.argv[2:]
    for b in rec['build']:
        if keys and b['key'] not in keys: continue
        if b['http']!=200: continue
        try: print(b['key'],meas(b['result']))
        except Exception as e: print(b['key'],'no mesh/',repr(e)[:80], json.loads(b['result'])['tjsData']['summary'])
