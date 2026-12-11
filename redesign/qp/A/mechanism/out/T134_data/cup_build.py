"""T-134: build only the four CGE-003 cups through blender_backend (cuts + union), report closedness. 
blender -b --factory-startup -P this.py -- OUTDIR"""
import os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT + '/redesign/blender'); sys.path.insert(0, ROOT + '/redesign/fusion'); sys.path.insert(0, ROOT + '/redesign/interfaces')
sys.path.insert(0, ROOT + '/redesign/qp/A/cad'); sys.path.insert(0, ROOT + '/redesign/mechanism') 
import bpy, bmesh
import blender_backend as bb
sys.path.insert(0, ROOT + '/redesign/qp/A/mechanism/out/T134_data')
OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)
orig = bb.BlenderBackend._apply_cuts
def only_cups(self, pid, ob):
    if pid.startswith('CGE-003-'):
        return orig(self, pid, ob)
bb.BlenderBackend._apply_cuts = only_cups
be, ctx, graph, results = bb.build(False, ROOT + '/redesign/qp/A/cad/model', 'material', lambda *a: None)
print('UNION_FAILURES', bb.BlenderBackend.UNION_FAILURES)
import numpy as np, struct
from collections import Counter
rows = {}
for pid, ob in be.objects.items():
    if not pid.startswith('CGE-003-'): continue
    me = ob.data
    M = ob.matrix_world
    me.calc_loop_triangles()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    # local frame, mm
    P = np.array([(v.co.x, v.co.y, v.co.z) for v in bm.verts]) * 1000
    F = np.array([[v.index for v in f.verts] for f in bm.faces])
    key = np.round(P / 1e-4).astype(np.int64)            # weld by position (1e-4 mm), as the GLB / STL readers do
    uq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    P = uq * 1e-4
    F = inv[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    c = Counter()
    for a, b, d in F:
        for u, v in ((a, b), (b, d), (d, a)): c[(u, v)] += 1
    open_e, nonman = [], []; seen = set()
    for (u, v), k in c.items():
        if (v, u) in seen or (u, v) in seen: continue
        seen.add((u, v)); r = c.get((v, u), 0)
        if k == 1 and r == 1: continue
        (open_e if k + r == 1 else nonman).append((u, v, k, r))
    # components
    par = list(range(len(P)))
    def fd(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a, b, d in F: par[fd(a)] = fd(b); par[fd(b)] = fd(d)
    ncomp = len({fd(i) for i in set(F.ravel())})
    vol = bm.calc_volume(signed=True) * 1e9
    rows[pid] = dict(tris=len(F), comps=ncomp, open=len(open_e), nonman=len(nonman), vol=vol,
                     lo=P.min(0).round(3).tolist(), hi=P.max(0).round(3).tolist(),
                     open_xyz=[((P[u] + P[v]) / 2).round(3).tolist() for u, v, *_ in open_e[:12]],
                     nm_xyz=[((P[u] + P[v]) / 2).round(3).tolist() for u, v, *_ in nonman[:12]])
    # write STL (design frame, mm, local verts)
    tri = P[F]
    sys.path.insert(0, ROOT + '/redesign/manufacturing')
    import mesh_ops
    mesh_ops.write_stl(os.path.join(OUT, pid + '.stl'), tri, pid)
    bm.free()
json.dump(dict(rows=rows, union_failures=[list(x) for x in bb.BlenderBackend.UNION_FAILURES if x[0].startswith('CGE-003')]), open(os.path.join(OUT, 'cup_result.json'), 'w'), indent=1)
for k, v in rows.items(): print(k, {a: b for a, b in v.items() if a not in ('open_xyz', 'nm_xyz')})
