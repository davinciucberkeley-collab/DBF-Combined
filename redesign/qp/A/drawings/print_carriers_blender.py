"""print_carriers_blender.py - AVN-010 print set: the 14 R2 bosses / pads joined by thin breakaway carriers, one carrier per pattern.

    blender -b --factory-startup -P redesign/qp/A/drawings/print_carriers_blender.py -- <in AVN-010.stl> <out AVN-010-carriers.stl>

Why (2026-12-02, D-268): AVN-010 is 14 separate pads bonded to the skin. As one STL it was 14 loose pieces whose bases sit at
different heights (they follow the curved skin), so it could not lie flat on a bed, and the build step asked the team to bond 14
loose pads "at their CAD places" with nothing to locate them. All 14 tops lie on the pad plane (z 13.88 mm), so the set is printed
UPSIDE DOWN on that plane and each pattern is tied by 2 x 0.8 mm rails at the pad plane, joined to the pad SIDES (0.5 mm into the
side, clear of the 2.2 mm holes and 4.2 mm nut pockets). The team bonds one carrier at a time (its screw pattern held exactly),
then snips the rails flush after the glue cures. The carriers are a print aid only: nothing changes in the aircraft CAD.
Clash screen (aircraft frame, every CAD part mesh against the rails): only parts fitted AFTER step E2 (ESC, FC foam pads, M2
screws, receiver) touch them, so the carriers are off the aircraft before those go in.
Groups (pad centres, mm, aircraft frame, from the CAD features of AVN-010): FC 25 x 25, ESC 20 x 20, GPS 16 x 16, RX 15 apart.
"""
import sys

import bpy
import bmesh

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = argv[0], argv[1]
Z1, T, W, EMBED = 13.88, 0.8, 2.0, 0.5            # pad plane, rail thickness, rail width, rail embed into the pad side (mm)
HALF = {'FC': 3.0, 'ESC': 3.0, 'GPS': 3.0, 'RX': (2.5, 5.5)}   # pad half sizes (x, y) in mm
GROUPS = {'FC': ([34.5, 59.5], [-87.5, -62.5]), 'ESC': ([74.5, 94.5], [-10.0, 10.0]), 'GPS': ([34.5, 50.5], [32.0, 48.0])}


def rails():
    out = []
    for g, (xs, ys) in GROUPS.items():
        h = HALF[g]
        (x0, x1), (y0, y1) = xs, ys
        for y in (y0, y1):                                         # rails along x between the two pads of a row
            out.append((x0 + h - EMBED, y - W / 2, x1 - h + EMBED, y + W / 2))
        for x in (x0, x1):                                         # rails along y between the two pads of a column
            out.append((x - W / 2, y0 + h - EMBED, x + W / 2, y1 - h + EMBED))
    hx, _hy = HALF['RX']
    out.append((90.5 + hx - EMBED, -46.0 - W / 2, 105.5 - hx + EMBED, -46.0 + W / 2))   # RX: one rail between the two strips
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
