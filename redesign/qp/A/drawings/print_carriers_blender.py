"""print_carriers_blender.py - AVN-010 print set: the 14 R2 bosses / pads joined by thin breakaway carriers, one carrier per pattern.

    blender -b --factory-startup -P redesign/qp/A/drawings/print_carriers_blender.py -- <in AVN-010.stl> <out AVN-010-carriers.stl> <pads.json>

Why (2026-12-02, D-268): AVN-010 is 14 separate pads bonded to the skin. As one STL it was 14 loose pieces whose bases sit at
different heights (they follow the curved skin), so it could not lie flat on a bed, and the build step asked the team to bond 14
loose pads "at their CAD places" with nothing to locate them. All tops lie on the pad plane, so the set is printed UPSIDE DOWN on
that plane and each pattern is tied by 2 x 0.8 mm rails at the pad plane, joined to the pad SIDES (0.5 mm into the side). The team
bonds one carrier at a time (its pattern held exactly), then snips the rails flush after the glue cures. The carriers are a print
aid only: nothing changes in the aircraft CAD.

The pad places are NOT typed here: pads.json is the list of AVN-010 bodies from the CAD ([name, lo, hi] in the part frame, mm),
written by compose_drawings.py. A pattern = the first word of the body name (FC, ESC, GPS, RX). Within a pattern, pads in one row
or column are tied to the next one. compose_drawings.py stops the build if the piece count is not the expected one.
"""
import json
import sys

import bpy
import bmesh

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST, PADS = argv[0], argv[1], argv[2]
T, W, EMBED = 0.8, 2.0, 0.5                       # rail thickness, rail width, rail embed into the pad side (mm)
with open(PADS, encoding='utf-8') as fh:
    BODIES = json.load(fh)
Z1 = max(hi[2] for _n, _lo, hi in BODIES)         # the pad plane


def rails():
    groups = {}
    for name, lo, hi in BODIES:
        assert abs(hi[2] - Z1) < 0.01, 'pad not on the pad plane: %s' % name
        groups.setdefault(name.split()[0], []).append((lo, hi))
    out = []
    for pads in groups.values():
        for i, j in ((0, 1), (1, 0)):             # rails along x (pads in one row), then along y (pads in one column)
            rows = {}
            for lo, hi in pads:
                rows.setdefault(round((lo[j] + hi[j]) / 2, 1), []).append((lo, hi))
            for c, row in rows.items():
                row.sort(key=lambda p: p[0][i])
                for (_l0, h0), (l1, _h1) in zip(row, row[1:]):
                    r = (h0[i] - EMBED, c - W / 2, l1[i] + EMBED, c + W / 2)
                    out.append(r if i == 0 else (r[1], r[0], r[3], r[2]))
    return out


def box(name, x0, y0, z0, x1, y1, z1):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.wm.stl_import(filepath=SRC)
    except AttributeError:
        bpy.ops.import_mesh.stl(filepath=SRC)
    pads = bpy.context.selected_objects[0]
    for i, r in enumerate(rails()):
        rb = box('rail%d' % i, r[0], r[1], Z1 - T, r[2], r[3], Z1)
        mod = pads.modifiers.new('u%d' % i, 'BOOLEAN')
        mod.operation, mod.object, mod.solver = 'UNION', rb, 'EXACT'
        bpy.context.view_layer.objects.active = pads
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(rb)
    # upside down: the pad plane on the bed (z = 0), curved skin-side bases up
    for v in pads.data.vertices:
        v.co.z = Z1 - v.co.z
        v.co.y = -v.co.y                                           # mirror y with z so the part is rotated, not mirrored
    pads.data.update()                                             # z -> -z with y -> -y is a 180 deg turn about x: normals stay outward
    bpy.ops.object.select_all(action='DESELECT')
    pads.select_set(True)
    try:
        bpy.ops.wm.stl_export(filepath=DST, export_selected_objects=True, ascii_format=False)
    except AttributeError:
        bpy.ops.export_mesh.stl(filepath=DST, use_selection=True)
    print('CARRIERS', DST, len(pads.data.vertices), len(pads.data.polygons))


main()
