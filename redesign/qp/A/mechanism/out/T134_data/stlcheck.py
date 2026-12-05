import sys, struct, numpy as np
from collections import Counter
def load(p):
    b = open(p,'rb').read()
    if b[:5]==b'solid' and b'facet' in b[:300]:
        import re
        v = np.array(re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)', b), dtype=float).reshape(-1,3,3)
        return v
    n = struct.unpack('<I', b[80:84])[0]
    d = np.frombuffer(b[84:84+50*n], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return d['v'].astype(float).reshape(-1,3,3)
def analyze(tri, tol=1e-6):
    pts = tri.reshape(-1,3)
    key = np.round(pts/tol).astype(np.int64)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    f = inv.reshape(-1,3)
    f = f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    P = uniq*tol
    c = Counter(); 
    for a,b,cc in f:
        for u,v in ((a,b),(b,cc),(cc,a)):
            c[(u,v)] += 1
    open_e=[]; nonman=[]; seen=set()
    for (u,v),k in c.items():
        if (v,u) in seen or (u,v) in seen: continue
        seen.add((u,v)); r=c.get((v,u),0)
        if k==1 and r==1: continue
        if k==1 and r==0 or k==0 and r==1: open_e.append((u,v))
        else: nonman.append((u,v,k,r))
    vol = np.einsum('ij,ij->', tri[:,0], np.cross(tri[:,1],tri[:,2]))/6
    bb = (tri.reshape(-1,3).min(0), tri.reshape(-1,3).max(0))
    return dict(tris=len(tri), verts=len(P), open=len(open_e), nonman=len(nonman), vol=vol, bb=bb, P=P, open_e=open_e, nm=nonman)
if __name__=='__main__':
    for p in sys.argv[1:]:
        r = analyze(load(p))
        print(p.split('/')[-1], 'tris',r['tris'],'open',r['open'],'nonman',r['nonman'],'vol %.1f'%r['vol'],'bb',np.round(r['bb'][0],3),np.round(r['bb'][1],3))
