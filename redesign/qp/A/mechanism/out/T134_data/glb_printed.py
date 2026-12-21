import sys
sys.path.insert(0, 'redesign/qp/A/mechanism/out/T134_data')
from glbcheck import glb, prim_tris
from stlcheck import analyze
js, b = glb('redesign/site/assets/concept-a.glb')
n_ok = 0
for n in js['nodes']:
    if 'mesh' not in n: continue
    ex = n.get('extras', {}); m = (ex.get('material') or '') + ' ' + (ex.get('name') or '')
    if not ('PETG' in m or 'printed' in m.lower()): continue
    r = analyze(prim_tris(js, b, n['mesh']) * 1000, 1e-4)
    ok = r['open'] == 0 and r['nonman'] == 0
    n_ok += ok
    print('%-14s %-5s tris %5d open %2d nonman %2d vol %9.1f  %s' % (n['name'], 'OK' if ok else 'OPEN', r['tris'], r['open'], r['nonman'], abs(r['vol']), ex.get('material')))
print('closed', n_ok)
