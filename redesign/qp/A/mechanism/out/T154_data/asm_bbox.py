import json,sys
import numpy as np
def bbox(res):
    t=json.loads(res)['tjsData']['tjs']
    geos={g['uuid']:g for g in t['geometries']}
    out=[]
    def walk(o,M):
        m=np.array(o.get('matrix',np.eye(4).flatten())).reshape(4,4).T if 'matrix' in o else np.eye(4)
        M2=M@m
        if o.get('type')=='Mesh' and o.get('geometry') in geos:
            d=geos[o['geometry']]['data']
            if 'normal' in d['attributes']:
                p=np.array(d['attributes']['position']['array']).reshape(-1,3)
                out.append((M2@np.c_[p,np.ones(len(p))].T).T[:,:3])
        for c in o.get('children',[]): walk(c,M2)
    walk(t['object'],np.eye(4))
    P=np.vstack(out); return P.min(0).round(2).tolist(),P.max(0).round(2).tolist()
if __name__=='__main__':
    for b in json.load(open(sys.argv[1]))['build']:
        if b['http']==200: print(b['key'],bbox(b['result']))
