# T-181 A.1 / A.2: STEP checks with gmsh (read-only): CGE-006 sewing + volume, FIN-004-R body contact, WNG-012 13 bodies.
import sys, math, collections
sys.dont_write_bytecode = True
import numpy as np, gmsh
D = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
gmsh.initialize(['-noenv']); gmsh.option.setNumber('General.Terminal', 0)
occ = gmsh.model.occ
def load(pid):
    gmsh.clear(); gmsh.model.add(pid); occ.importShapes(D + pid + '.step'); occ.synchronize()
# ---- CGE-006
load('CGE-006')
surf = gmsh.model.getEntities(2); print('CGE-006: surfaces', len(surf), 'volumes', len(gmsh.model.getEntities(3)), 'bbox', [round(x, 3) for x in gmsh.model.getBoundingBox(-1, -1)])
# facet triangles straight from the STEP: each planar face is a triangle (4892 tris, 350 faces?) -> mesh with the face's own vertices
gmsh.option.setNumber('Mesh.MeshSizeMax', 1e9); gmsh.option.setNumber('Mesh.MeshSizeMin', 0); gmsh.option.setNumber('Mesh.MeshSizeFromPoints', 0); gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary', 0); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature', 0)
gmsh.model.mesh.generate(2)
T = []
for d, s in surf:
    for et, _, en in zip(*gmsh.model.mesh.getElements(2, s)):
        if et == 2:
            tags, xyz, _ = gmsh.model.mesh.getNodes(2, s, True)
            pos = {int(t): xyz[3 * i:3 * i + 3] for i, t in enumerate(tags)}
            allt, allx, _ = gmsh.model.mesh.getNodes()
            P = {int(t): allx[3 * i:3 * i + 3] for i, t in enumerate(allt)}
            for a, b, c in np.array(en, dtype=np.int64).reshape(-1, 3): T.append((P[int(a)], P[int(b)], P[int(c)]))
T = np.array(T)
print('triangles', len(T))
for tol in (1e-4, 1e-3, 1e-2):
    key = lambda p: tuple(np.round(p / tol).astype(np.int64))
    ids = {}; tri = []
    for t in T: tri.append([ids.setdefault(key(p), len(ids)) for p in t])
    E = collections.Counter()
    for a, b, c in tri:
        for u, v in ((a, b), (b, c), (c, a)): E[(u, v)] += 1
    open_ = sum(1 for (u, v), n in E.items() if E.get((v, u), 0) != n)
    dup = sum(1 for (u, v), n in E.items() if n > 1)
    V = sum(np.dot(T[i][0], np.cross(T[i][1], T[i][2])) for i in range(len(T))) / 6
    print('tol %g mm: verts %d, directed edges with no opposite %d, repeated directed edges %d, signed volume %.3f mm3' % (tol, len(ids), open_, dup, V))
# ---- FIN-004-R bodies
load('FIN-004-R'); vs = gmsh.model.getEntities(3); print('FIN-004-R volumes', [(t, round(occ.getMass(3, t), 3), [round(x, 3) for x in occ.getBoundingBox(3, t)]) for _, t in vs])
if len(vs) == 2:
    a, b = vs[0][1], vs[1][1]
    out, _ = occ.intersect([(3, a)], [(3, b)], removeObject=False, removeTool=False); occ.synchronize()
    print('  common volume of the two bodies', sum(occ.getMass(3, t) for _, t in out), 'n', len(out))
    out2, _ = occ.fragment([(3, a)], [(3, b)], removeObject=False, removeTool=False); occ.synchronize()
    fa = {abs(f) for _, f in gmsh.model.getBoundary([(3, a)], False, False)}; fb = {abs(f) for _, f in gmsh.model.getBoundary([(3, b)], False, False)}
    print('  fragment bodies', len(out2), 'volumes', [round(occ.getMass(3, t), 3) for _, t in gmsh.model.getEntities(3)])
    load('FIN-004-R'); vs = gmsh.model.getEntities(3)
    ba = occ.getBoundingBox(3, vs[0][1]); bb = occ.getBoundingBox(3, vs[1][1]); print('  bbox A', [round(x, 3) for x in ba], ' bbox B', [round(x, 3) for x in bb])
# ---- WNG-012
load('WNG-012'); vs = gmsh.model.getEntities(3)
print('WNG-012 bodies', len(vs), 'surfaces', len(gmsh.model.getEntities(2)))
rows = []
for _, t in vs:
    bb = occ.getBoundingBox(3, t); v = occ.getMass(3, t); rows.append((bb[1], bb, v, len(gmsh.model.getBoundary([(3, t)], False, False))))
for y0, bb, v, nf in sorted(rows):
    L = bb[4] - bb[1]; print('  y %9.3f..%9.3f  len %8.3f  bbox x %.3f..%.3f z %.3f..%.3f  V %9.4f  mean section %.4f mm2 faces %d' % (bb[1], bb[4], L, bb[0], bb[3], bb[2], bb[5], v, v / L if L > 0 else float('nan'), nf))
print('  sum V', sum(r[2] for r in rows))
gmsh.finalize()
