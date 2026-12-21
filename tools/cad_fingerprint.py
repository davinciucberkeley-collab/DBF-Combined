"""cad_fingerprint.py - per-part geometry / appearance / properties digests of the concept A CAD, without running a gate (T-125).

    python -I tools/cad_fingerprint.py --out redesign/.refresh_work/fingerprint.json

Builds the model once with the stub backend (the same call collide_a.py, cad_mass.py and build_a.py make; no Blender, no kernel) and writes
    digests: geometry   shapes, cuts, placement (matrix), proxy / flight flags, wires, joints, datums, keepouts, seats, graph edges (ids, ends, via,
                        wire block), part ids and the ELEC edge set: everything the collision / build-sequence gates read from the model
             appearance rgb, material, status and subsystem per part (what the GLB export colours by)
             properties name, mass_g, cg, make_or_buy, notes and every other interfaces.json field, edge notes, params
             constants  simple-typed module constants of a_model (span, chord, station coordinates ...) that scripts import directly
    parts:   id -> geometry / appearance / properties digests, volume_mm3, bbox, centroid, matrix  (the per-part fingerprint the film cache keys on)
refresh.py reads the digests through the '@geometry', '@appearance', '@properties', '@constants' input tokens (early cutoff: a colour edit moves
only the appearance digest, so the 3-D gates stay current). Floats are rounded to 1e-9 m so numeric noise does not move a digest."""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CADDIR = os.path.join(ROOT, 'redesign', 'qp', 'A', 'cad')
RED = os.path.join(ROOT, 'redesign')
sys.dont_write_bytecode = True
for p in (CADDIR, os.path.join(RED, 'fusion'), os.path.join(RED, 'interfaces')):
    sys.path.insert(0, p)
MODEL = os.path.join(CADDIR, 'model')


def canon(o):
    """JSON-able, order-stable form of o (numpy arrays, tuples, sets, shapes handled; floats rounded)."""
    if isinstance(o, bool) or o is None or isinstance(o, (int, str)):
        return o
    if isinstance(o, float):
        r = round(o, 9)
        return 0.0 if r == 0 else r
    if hasattr(o, 'tolist'):
        return canon(o.tolist())
    if isinstance(o, dict):
        return {str(k): canon(v) for k, v in sorted(o.items(), key=lambda kv: str(kv[0]))}
    if isinstance(o, (list, tuple)):
        return [canon(v) for v in o]
    if isinstance(o, (set, frozenset)):
        return sorted(canon(v) for v in o)
    if hasattr(o, '__dict__'):
        d = {k: v for k, v in vars(o).items() if k not in ('native', 'ctx')}
        return dict(_t=type(o).__name__, **canon(d))
    return repr(o)


def dig(o):
    return hashlib.sha256(json.dumps(canon(o), sort_keys=True, separators=(',', ':')).encode()).hexdigest()[:16]


def simple(v, depth=0):
    if isinstance(v, (bool, int, float, str)) or v is None:
        return True
    if depth < 4 and isinstance(v, (list, tuple)):
        return all(simple(x, depth + 1) for x in v)
    if depth < 4 and isinstance(v, dict):
        return all(isinstance(k, (str, int)) and simple(x, depth + 1) for k, x in v.items())
    return False


def compute():
    import build_all
    from backends.stub_backend import StubBackend
    import a_model as m
    ctx, graph, results = build_all.build(StubBackend(), MODEL, os.path.join(MODEL, 'modules.txt'), log=lambda *a: None)
    bad = [r for r in results if not r[2]]
    if bad:
        raise SystemExit('modules failed: %s' % bad)
    parts = {}
    for pid in sorted(ctx.components):
        c = ctx.components[pid]
        geo = dict(matrix=c.matrix(), proxy=c.proxy, flight=c.flight, shapes=c.shapes,
                   cuts=[(s, mx, shop) for s, mx, _n, shop in c.cuts])
        app = dict(rgb=c.rgb, material=c.material, status=c.status, subsystem=c.subsystem)
        prop = dict(info=ctx.parts_info.get(pid), mass_g=c.mass_g, cg=c.cg_declared, name=c.name, make_or_buy=c.make_or_buy)
        e = dict(subsystem=c.subsystem, geometry=dig(geo), appearance=dig(app), properties=dig(prop))
        if c.shapes:
            vol, cen = c.volume_centroid()
            bb = c.bbox()
            e.update(volume_mm3=round(vol * 1e9, 3), centroid_m=[round(x, 6) for x in cen] if cen else None,
                     bbox_m=[[round(x, 6) for x in b] for b in bb] if bb else None)
        e['matrix'] = canon(c.matrix())
        parts[pid] = e
    edges = [{k: ed.get(k) for k in ('id', 'part_a', 'part_b', 'via', 'wire')} for ed in graph.edges.values()]
    tables = dict(part_ids=sorted(m.PARTS), mass_proxy=sorted(k for k, p in m.PARTS.items() if p.get('mass_proxy')),
                  edges=sorted(((e['id'], e['part_a'], e['part_b'], e['via']) for e in m.EDGES), key=str), elec=sorted(m.ELEC))
    world = dict(components={k: v['geometry'] for k, v in parts.items()}, wires=ctx.wires, joints=ctx.joints, datums=ctx.datums,
                 keepouts=ctx.keepouts, seats=ctx.seats, envelope=ctx.envelope, edges=edges, tables=tables)
    consts = {k: v for k, v in vars(m).items() if not k.startswith('__') and simple(v) and 'RGB' not in k.upper() and 'COLOR' not in k.upper()
              and 'COLOUR' not in k.upper()}
    full_props = dict(parts={k: v['properties'] for k, v in parts.items()}, edges=graph.edges, contacts=ctx.contacts, params=ctx.params)
    return dict(schema='refresh-fingerprint/1',
                digests=dict(geometry=dig(world), appearance=dig({k: v['appearance'] for k, v in parts.items()}),
                             properties=dig(full_props), constants=dig(consts)),
                parts=parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    fp = compute()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(fp, f, indent=1, sort_keys=True)
    print('fingerprint: %d parts; %s' % (len(fp['parts']), ', '.join('%s %s' % kv for kv in fp['digests'].items())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
