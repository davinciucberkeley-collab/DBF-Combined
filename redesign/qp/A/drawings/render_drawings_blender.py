"""render_drawings_blender.py - stage 2 of make_drawings_a.py, runs INSIDE Blender:

    blender -b --factory-startup --python-exit-code 1 -P render_drawings_blender.py -- <jobs.json> <work dir>

For each drawing job: the part solid as the collision gate builds it (redesign/blender/blender_backend.py:
every cut in the job subtracted and verified, bodies united), in the part's design frame, in mm. Writes <work>/<id>.stl, four orthographic line renders <work>/<id>_<view>.png (Freestyle: visible edges black, hidden
edges dashed grey; white faces) and <work>/<id>.json (bounding box and the mm -> pixel mapping of each view).
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import intersect_ray_tri

HERE = os.path.dirname(os.path.abspath(__file__))
REDESIGN = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for _p in (os.path.join(REDESIGN, 'manufacturing'), os.path.join(REDESIGN, 'blender'), os.path.join(REDESIGN, 'fusion')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import blender_mesh  # noqa: E402
import mesh_ops      # noqa: E402

RES = 1100
VIEWS = {                              # name: (camera looks along, image right, image up) in the part frame
    'top': (Vector((0, 0, -1)), Vector((1, 0, 0)), Vector((0, 1, 0))),
    'front': (Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1))),
    'side': (Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
}


def setup_scene():
    scn = bpy.context.scene
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            scn.render.engine = eng
            break
        except TypeError:
            continue
    scn.render.resolution_x = scn.render.resolution_y = RES
    scn.render.film_transparent = False
    scn.view_settings.view_transform = 'Standard'
    scn.render.use_freestyle = True
    scn.render.line_thickness_mode = 'ABSOLUTE'
    scn.render.line_thickness = 1.4
    w = bpy.data.worlds.new('w')
    w.color = (1, 1, 1)
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    scn.world = w
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(150)
    fs.as_render_pass = False
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new('vis')
    ls.select_by_visibility = True
    ls.visibility = 'VISIBLE'
    for k in ('select_silhouette', 'select_border', 'select_crease'):
        setattr(ls, k, True)
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new('visible')
    ls.linestyle.color = (0, 0, 0)
    ls.linestyle.thickness = 1.5
    hd = fs.linesets.new('hidden')
    hd.select_by_visibility = True
    hd.visibility = 'HIDDEN'
    for k in ('select_silhouette', 'select_border', 'select_crease'):
        setattr(hd, k, True)
    st = bpy.data.linestyles.new('hidden')
    st.color = (0.55, 0.55, 0.55)
    st.thickness = 0.9
    st.use_dashed_line = True
    st.dash1, st.gap1 = 6, 4
    hd.linestyle = st
    mat = bpy.data.materials.new('white')
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (1, 1, 1, 1)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    cam_d = bpy.data.cameras.new('cam')
    cam_d.type = 'ORTHO'
    cam = bpy.data.objects.new('cam', cam_d)
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn, mat, cam


def clear_parts():
    for ob in list(bpy.data.objects):
        if ob.type == 'MESH':
            bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)


def solid(job):
    """(triangles, non-manifold count) of one part in its DESIGN frame (mm), cut and united by the collision gate's own code
    (blender_backend.py: every cut verified, MANIFOLD union, no overlap added). Design frame, not the aircraft pose, so identical
    parts give identical files (the old exact union in the aircraft pose lost the holes of one motor cup of four)."""
    clear_parts()
    bb = blender_mesh.bb
    Mi = Matrix(job['matrix']).inverted()
    be = bb.BlenderBackend()
    pid = job['id']
    be.shapes_of[pid] = [blender_mesh.cs.shape_from_json(s) for s in job['bodies']]
    be.cuts[pid] = [(blender_mesh.cs.shape_from_json(s), [[round(v, 9) for v in row] for row in (Mi @ Matrix(M))]) for s, M in job.get('cuts') or []]
    me = bpy.data.meshes.new(pid)
    if len(be.shapes_of[pid]) == 1 and not be.cuts[pid]:          # nothing to combine: the body as it is
        bm = bmesh.new()
        bb.BUILDERS[be.shapes_of[pid][0].kind](bm, be.shapes_of[pid][0])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-9)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)          # some single bodies are drawn inside out
        bm.to_mesh(me)
        bm.free()
    ob = bpy.data.objects.new(pid, me)
    bpy.context.scene.collection.objects.link(ob)
    before = len(bb.BlenderBackend.CUT_FAILURES)
    be._apply_cuts(pid, ob)
    if len(bb.BlenderBackend.CUT_FAILURES) > before:
        raise RuntimeError('cut not verified: %s' % bb.BlenderBackend.CUT_FAILURES[before:])
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    tris = [[tuple(1000.0 * c for c in ob.data.vertices[i].co) for i in p.vertices] for p in ob.data.polygons]
    nm = blender_mesh.non_manifold(ob.data)
    clear_parts()
    return tris, nm


def hole_spans(job, tris):
    """{cut feature index: [t0, t1]} for every assembly hole: the stretch of its axis (from 'start', mm) along which this part has
    material round it. 16 rays just outside the hole wall, inside/outside by crossing pairs. The CAD's cutter is as long as the
    neighbour part (a 290 mm strut); the hole is only as deep as this part."""
    out = {}
    T = [tuple(Vector(p) for p in t) for t in tris]
    for i, f in enumerate(job['cut_features']):
        if not f.get('asm') or f.get('clear'):
            continue
        a, s = Vector(f['axis']).normalized(), Vector(f['start'])
        u = a.orthogonal().normalized()
        v = a.cross(u)
        lo, hi = [], []
        for k in range(16):
            ang = 2 * math.pi * k / 16 + 0.137
            o = s + (f['d_out'] / 2 + 0.05) * (math.cos(ang) * u + math.sin(ang) * v) - 2000.0 * a
            hits = []
            for p0, p1, p2 in T:
                q = intersect_ray_tri(p0, p1, p2, a, o, True)
                if q is not None and (q - o).dot(a) > 0:
                    hits.append((q - o).dot(a) - 2000.0)
            hits.sort()
            hits = [h for n, h in enumerate(hits) if not n or h - hits[n - 1] > 1e-5]
            for t0, t1 in zip(hits[::2], hits[1::2]):
                t0, t1 = max(t0, 0.0), min(t1, f['length'])
                if t1 - t0 > 0.05:
                    lo.append(t0)
                    hi.append(t1)
        if lo:
            out[i] = [min(lo), max(hi)]
    return out


def look(cam, centre, d, right, up, dist):
    """Place the ortho camera at centre - d * dist looking along d with image axes right / up."""
    z = -d.normalized()
    x = right.normalized()
    y = up.normalized()
    R = Matrix((x, y, z)).transposed().to_4x4()
    cam.matrix_world = Matrix.Translation(centre - d.normalized() * dist) @ R


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    jobs_path, work = os.path.abspath(argv[0]), os.path.abspath(argv[1])
    os.makedirs(work, exist_ok=True)
    jobs = json.load(open(jobs_path, encoding='utf-8'))
    only = set(argv[2].split(',')) if len(argv) > 2 and argv[2] else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn, mat, cam = setup_scene()
    failed = []
    for job in jobs:
        if only and job['id'] not in only:
            continue
        try:
            loc, nm = solid(job)
        except Exception as e:  # keep going so every failure is listed; exit 1 at the end
            failed.append(job['id'])
            print('drw %-12s FAILED %s: %s' % (job['id'], type(e).__name__, e))
            clear_parts()
            continue
        mesh_ops.write_stl(os.path.join(work, job['id'] + '.stl'), loc, job['id'] + ' design frame mm')
        verts, faces, idx = [], [], {}
        for t in loc:
            f = []
            for p in t:
                k = tuple(round(c, 6) for c in p)
                if k not in idx:
                    idx[k] = len(verts)
                    verts.append(k)
                f.append(idx[k])
            faces.append(f)
        me = bpy.data.meshes.new(job['id'])
        me.from_pydata(verts, [], faces)
        me.update()
        ob = bpy.data.objects.new(job['id'], me)
        ob.data.materials.append(mat)
        scn.collection.objects.link(ob)
        lo = Vector([min(v[i] for v in verts) for i in range(3)])
        hi = Vector([max(v[i] for v in verts) for i in range(3)])
        c = (lo + hi) / 2
        ext = hi - lo
        meta = dict(id=job['id'], lo=list(lo), hi=list(hi), non_manifold=nm, views={}, hole_spans=hole_spans(job, loc))
        span = max(ext) * 1.12 + 2.0
        dist = max(ext) * 3 + 50
        cam.data.clip_end = dist * 4
        # views follow the part's own proportions: L = longest, M = middle, S = shortest design axis. FRONT looks along M (shows L x S),
        # TOP looks down S (L x M) above it, RIGHT SIDE looks along -L (end view) to its right: third-angle, long axis across the sheet.
        order = sorted(range(3), key=lambda i: -ext[i])
        E = [Vector([1.0 if j == i else 0.0 for j in range(3)]) for i in range(3)]
        Lv, Mv, Sv = (E[i] for i in order)
        fr_d, fr_u = Mv, Sv
        fr_r = fr_d.cross(fr_u)
        views = {'front': (fr_d, fr_r, fr_u), 'top': (-Sv, fr_r, (-Sv).cross(fr_r) * -1), 'side': (-fr_r, (-fr_r).cross(Sv), Sv)}
        meta['axes'] = dict(long='xyz'[order[0]], middle='xyz'[order[1]], short='xyz'[order[2]])
        for name, (d, r, u) in views.items():
            cam.data.ortho_scale = span
            look(cam, c, d, r, u, dist)
            scn.render.filepath = os.path.join(work, '%s_%s.png' % (job['id'], name))
            bpy.ops.render.render(write_still=True)
            meta['views'][name] = dict(centre=list(c), right=list(r), up=list(u), span=span, res=RES)
        d = Vector((-1, 1, -0.8)).normalized()
        r = d.cross(Vector((0, 0, 1))).normalized()
        u = r.cross(d).normalized()
        pts = [Vector(v) for v in verts]
        w = max(abs((p - c).dot(r)) for p in pts) * 2
        h = max(abs((p - c).dot(u)) for p in pts) * 2
        cam.data.ortho_scale = max(w, h) * 1.1 + 2.0
        look(cam, c, d, r, u, dist)
        scn.render.filepath = os.path.join(work, '%s_iso.png' % job['id'])
        bpy.ops.render.render(write_still=True)
        meta['views']['iso'] = dict(centre=list(c), right=list(r), up=list(u), span=cam.data.ortho_scale, res=RES)
        meta['stl'] = {job['members'][0]: job['id'] + '.stl'}
        for mj in job.get('member_jobs') or []:          # the other printed members (mirror images included): STL only
            try:
                mloc, n_ = solid(mj)
                fn = mj['id'] + '_member.stl'                  # not <id>.stl: a drawing id can equal the id of another member (WNG-008-LU)
                mesh_ops.write_stl(os.path.join(work, fn), mloc, mj['id'] + ' design frame mm')
                meta['stl'][mj['id']] = fn
                meta.setdefault('member_non_manifold', {})[mj['id']] = n_
            except Exception as e:
                failed.append(mj['id'])
                print('drw %-12s member %s FAILED %s: %s' % (job['id'], mj['id'], type(e).__name__, e))
            clear_parts()
        json.dump(meta, open(os.path.join(work, job['id'] + '.json'), 'w'))
        print('drw %-12s ok  %d tris, non-manifold %d, %.1f x %.1f x %.1f mm' % (job['id'], len(loc), nm, ext[0], ext[1], ext[2]))
        clear_parts()
    if failed:
        raise SystemExit('stage 2: FAILED %s' % ', '.join(failed))


main()
