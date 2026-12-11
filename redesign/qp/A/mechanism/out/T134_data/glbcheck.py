import sys, json, struct, numpy as np
sys.path.insert(0, 'redesign/qp/A/mechanism/out/T134_data')
from stlcheck import analyze
def glb(path):
    b = open(path,'rb').read()
    jl, = struct.unpack('<I', b[12:16]); js = json.loads(b[20:20+jl]); off = 20+jl+8
    return js, b[off:]
def prim_tris(js, bin_, mesh):
    out=[]
    for p in js['meshes'][mesh]['primitives']:
        a = js['accessors'][p['attributes']['POSITION']]; bv = js['bufferViews'][a['bufferView']]
        o = bv.get('byteOffset',0)+a.get('byteOffset',0); st = bv.get('byteStride',12)
        pos = np.frombuffer(bin_, dtype='<f4', count=a['count']*3, offset=o).reshape(-1,3) if st==12 else None
        ia = js['accessors'][p['indices']]; ib = js['bufferViews'][ia['bufferView']]
        dt = {5121:'u1',5123:'<u2',5125:'<u4'}[ia['componentType']]
        idx = np.frombuffer(bin_, dtype=dt, count=ia['count'], offset=ib.get('byteOffset',0)+ia.get('byteOffset',0)).astype(int).reshape(-1,3)
        out.append(pos[idx].astype(float))
    return np.concatenate(out)
if __name__=='__main__':
    js, bin_ = glb(sys.argv[1])
    for n in js['nodes']:
        if 'mesh' in n and any(n.get('name','').startswith(x) for x in sys.argv[2:]):
            t = prim_tris(js, bin_, n['mesh'])*1000
            r = analyze(t, 1e-4)
            print(n['name'], 'tris', r['tris'], 'open', r['open'], 'nonman', r['nonman'], 'vol %.1f'%abs(r['vol']), r['bb'][0].round(2), r['bb'][1].round(2))
            for u,v in r['open_e'][:8]: print('  open', ((r['P'][u]+r['P'][v])/2).round(3))
            for u,v,k,rr in r['nm'][:8]: print('  nonman', ((r['P'][u]+r['P'][v])/2).round(3),k,rr)
