"""Read-only use of dbf-hangar's importer functions (venv python). usage: hangar_check.py dump.json PID [PID...]
Reports per-body manifold status (manifold3d, as _boolean checks it) then the part_mesh() result."""
import sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, '../dbf-hangar/core')
import numpy as np, manifold3d as m
from hangar.importers import dbf_geometry as geo
d = json.load(open(sys.argv[1]))
comps = {c['id']: c for c in d['comps']}
def bad_edges(mesh):
    from collections import Counter
    c = Counter()
    for a, b, e in mesh.faces:
        for u, v in ((a, b), (b, e), (e, a)): c[(u, v)] += 1
    out = []
    for (u, v), k in c.items():
        if u < v or (v, u) not in c:
            r = c.get((v, u), 0)
            if not (k == 1 and r == 1): out.append((k, r, ((mesh.vertices[u] + mesh.vertices[v]) / 2).round(3).tolist()))
    return out
for pid in sys.argv[2:]:
    comp = comps[pid]
    print('==', pid, 'bodies', len(comp['bodies']), 'cuts', len(comp.get('cuts', [])))
    for i, b in enumerate(comp['bodies']):
        for pp in (False, True):
            try:
                lm = geo.body_mesh(b, pair_pass=pp)
            except Exception as e:
                print('  body', i, b['kind'], (b.get('name') or '')[:50], 'pair_pass', pp, 'BUILD FAIL', e); continue
            st = geo._manifold(lm).status()
            be = bad_edges(lm)
            if st != m.Error.NoError or be or pp is False and False:
                print('  body %d %-6s %-50s pp=%s manifold=%s wt=%s vol=%.1f badedges=%d %s' % (i, b['kind'], (b.get('name') or '')[:50], pp, st, lm.is_watertight, lm.volume, len(be), be[:3]))
    try:
        mesh, info = geo.part_mesh(comp)
        print('  part_mesh OK watertight', mesh.is_watertight, 'vol %.2f' % mesh.volume, 'bounds', mesh.bounds.round(3).tolist(), info['bodies'], 'bodies')
    except Exception as e:
        print('  part_mesh FAIL:', e)
