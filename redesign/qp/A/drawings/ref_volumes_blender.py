"""ref_volumes_blender.py - the reference for the print-file check of make_drawings_a.py, runs INSIDE Blender:

    blender -b --factory-startup --python-exit-code 1 -P ref_volumes_blender.py -- <jobs.json> <out.json>

For every printed part: the volume of the solid as the collision gate builds it (blender_backend.py), in the AIRCRAFT pose and with
every cut the CAD has ('gate_cuts'), so it does not share the print file's pose or choice of cuts. Writes {part id: mm3}.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REDESIGN = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
for _p in (os.path.join(REDESIGN, 'manufacturing'), os.path.join(REDESIGN, 'blender'), os.path.join(REDESIGN, 'fusion')):
    sys.path.insert(0, _p)

import bmesh                      # noqa: E402
import bpy                        # noqa: E402
from mathutils import Matrix      # noqa: E402

import blender_backend as bb      # noqa: E402
import cad_source as cs           # noqa: E402

jobs_path, out = sys.argv[sys.argv.index('--') + 1:][:2]
res = {}
for job in json.load(open(jobs_path, encoding='utf-8')):
    if job['family'] != 'print':
        continue
    for k, mj in enumerate([job] + job['member_jobs']):
        pid = job['members'][0] if k == 0 else mj['part']
        bpy.ops.wm.read_factory_settings(use_empty=True)
        be = bb.BlenderBackend()
        be.shapes_of[pid] = [cs.shape_from_json(s) for s in mj['bodies']]
        be.cuts[pid] = [(cs.shape_from_json(s), M) for s, M in mj['gate_cuts']]
        me = bpy.data.meshes.new(pid)
        if len(be.shapes_of[pid]) == 1 and not be.cuts[pid]:
            bm = bmesh.new()
            bb.BUILDERS[be.shapes_of[pid][0].kind](bm, be.shapes_of[pid][0])
            bm.to_mesh(me)
            bm.free()
        ob = bpy.data.objects.new(pid, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = Matrix(mj['matrix'])
        bpy.context.view_layer.update()
        be._apply_cuts(pid, ob)
        if bb.BlenderBackend.CUT_FAILURES:
            raise RuntimeError('reference solid, cut not verified: %s' % bb.BlenderBackend.CUT_FAILURES)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        res[pid] = abs(bm.calc_volume(signed=True)) * 1e9
        bm.free()
json.dump(res, open(out, 'w', encoding='utf-8'), indent=1, sort_keys=True)
print('ref volumes: %d printed parts' % len(res))
