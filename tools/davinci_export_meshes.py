"""T-037 / AM-080: per-part mesh JSON from the gated GLB, for davinci_step_build.py (was a scratch script, 2026-11-24).
Run: blender.exe -b --factory-startup --python tools/davinci_export_meshes.py -- <concept-a.glb> <viewer-data.json> <out mesh dir>
Writes <part id>.json = {"v": mm vertices (world), "f": triangles, "glb_bbox": [[min,max]x3] mm, "nonmanifold_edges": n}."""
import bpy, json, os, sys, bmesh
glb, vdp, out = sys.argv[sys.argv.index("--") + 1:][:3]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
ids = {p["id"] for p in json.load(open(vdp))["parts"]}
summ = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name not in ids:
        continue
    me = o.data
    raw = [o.matrix_world @ v.co for v in me.vertices]
    bb = [[min(p[i] for p in raw) * 1000, max(p[i] for p in raw) * 1000] for i in range(3)]
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    bm.verts.ensure_lookup_table()
    idx = {v.index: i for i, v in enumerate(bm.verts)}
    V = [[c * 1000 for c in v.co] for v in bm.verts]
    F = [[idx[v.index] for v in f.verts] for f in bm.faces if len(set(v.index for v in f.verts)) == 3]
    json.dump({"v": V, "f": F, "glb_bbox": bb, "nonmanifold_edges": nonman}, open(os.path.join(out, o.name + ".json"), "w"))
    summ[o.name] = (len(V), len(F), nonman); bm.free()
print("EXPORTED", len(summ), "tris", sum(v[1] for v in summ.values()), "missing", sorted(ids - set(summ)))
