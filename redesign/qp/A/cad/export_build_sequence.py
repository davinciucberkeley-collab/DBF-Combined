"""export_build_sequence.py - T-174: write the concept A build sequence (78 steps) as one JSON file for the dbf-hangar viewer.
Run: python -I redesign/qp/A/cad/export_build_sequence.py   -> redesign/qp/A/cad/out/build-sequence-a.json
No gate, no Blender, no sims. Sources: a_assembly_plan.STEPS (id, caption, parts, direction, travel, electrical edges, BENCH, SPAR_BENCH),
a_build_steps.BY_ID (short titles), out/assembly.json + assembly_bench.json + assembly_spar.json (swept-path result per step, written by a_assembly.py).
A field with no source is null. Exit 1 if a self-check fails."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, HERE)
import a_assembly_plan as ap          # noqa: E402
import a_build_steps as bs            # noqa: E402

OUT = os.path.join(HERE, 'out', 'build-sequence-a.json')
HANGAR_PLANE = os.environ.get('HANGAR_PLANE', os.path.join(ROOT, '..', 'dbf-hangar', 'designs', 'concept-a-reborn', 'plane.yaml'))
EXPECT = {'steps': 78, 'bench': 16, 'marker': 13, 'main': 49, 'spar_bench': 4, 'unique_parts': 138}   # 77 steps and 137 parts until D-292 (knowledge/build-steps-67-vs-77-2026-12-09.md); D-292 added the pack forward block PWR-004 with its own step


def load_gate():
    g = {}
    for f in ('assembly.json', 'assembly_bench.json', 'assembly_spar.json'):
        p = os.path.join(HERE, 'out', f)
        if os.path.exists(p):
            for s in json.load(open(p))['steps']:
                g[s['id']] = s
    return g


def inputs_digest(files):
    """sha256 over the content of the source files (LF-normalised), so the output changes only when a source does (T-186; was git describe, which changed at every commit)"""
    import hashlib
    h = hashlib.sha256()
    for f in files:
        try:
            h.update(open(os.path.join(ROOT, f), 'rb').read().replace(b'\r\n', b'\n'))
        except OSError:
            h.update(b'<missing>')
    return h.hexdigest()[:16]


def hangar_ids():
    """component ids of the hangar plane.yaml (top-level 'components:' entries '- id: x'); None if the file is not there"""
    if not os.path.exists(HANGAR_PLANE):
        return None
    ids, inside = set(), False
    for line in open(HANGAR_PLANE, encoding='utf-8'):
        if line.startswith('components:'):
            inside = True
            continue
        if inside and line and not line[0].isspace() and not line.startswith('-'):
            break
        s = line.strip()
        if inside and s.startswith('- id:'):
            ids.add(s[5:].strip().strip('"\''))
    return ids


def main():
    gate = load_gate()
    bench, sbench = set(ap.BENCH), set(ap.SPAR_BENCH)
    steps = []
    for n, t in enumerate(ap.STEPS, 1):
        sid, cap, parts, direction, travel = t[0], t[1], list(t[2]), t[3], t[4]
        elec = list(t[6]) if len(t) > 6 else None
        kind = 'marker' if not parts else ('bench' if sid in bench else 'main')
        run = 'd202-bench' if sid in bench else ('spar-bench' if sid in sbench else 'main')
        g = gate.get(sid)
        steps.append({
            'n': n, 'id': sid,
            'title': bs.BY_ID[sid]['title'] if sid in bs.BY_ID else None,
            'text': cap,
            'kind': kind,
            'bench': sid in bench or sid in sbench,
            'bench_run': run if run != 'main' else None,
            'run': run,
            'parts': parts,
            'component_ids': [p.lower() for p in parts],
            'direction': list(direction) if direction else None,
            'travel_mm': travel if parts else None,
            'electrical_edges': elec,
            'thread_before': getattr(ap, 'THREAD_BEFORE', {}).get(sid),
            'worst_mm': g['worst_mm'] if g else None,
            'path_clear': (g['worst_mm'] <= 0.05 and not g['pairs']) if g else None,
        })
    uniq = {p for s in steps for p in s['parts']}
    counts = {'steps': len(steps), 'main': sum(s['kind'] == 'main' for s in steps), 'bench': sum(s['kind'] == 'bench' for s in steps),
              'marker': sum(s['kind'] == 'marker' for s in steps), 'spar_bench': sum(s['run'] == 'spar-bench' for s in steps),
              'unique_parts': len(uniq), 'part_entries': sum(len(s['parts']) for s in steps),
              'with_gate_result': sum(s['path_clear'] is not None for s in steps)}
    doc = {'schema': 'dbf-build-sequence/1', 'design': 'concept-a',
           'source': {'files': ['redesign/qp/A/cad/a_assembly_plan.py', 'redesign/qp/A/cad/a_build_steps.py', 'redesign/qp/A/cad/out/assembly.json',
                                'redesign/qp/A/cad/out/assembly_bench.json', 'redesign/qp/A/cad/out/assembly_spar.json'],
                      },
           'notes': ['kind: marker = no parts; bench = the 16 D-202 cage-frame bench steps; main = the rest (the 4 spar-plug bench steps A2b, A3, A4, A5 are kind main with bench true and run spar-bench).',
                     'run: the swept-path run a step belongs to (main, d202-bench, spar-bench). A part id can be placed in two runs (bench, then docking); show it from its first appearance.',
                     'direction: unit vector in the CAD frame (z up, mm); null if the step has no rigid insertion path.'],
           'counts': counts, 'steps': steps}
    doc['source']['inputs_sha256_16'] = inputs_digest(doc['source']['files'])
    fails = []
    warns = []
    for k, v in (('steps', 'steps'), ('bench', 'bench'), ('marker', 'marker'), ('main', 'main'), ('spar_bench', 'spar_bench'), ('unique_parts', 'unique_parts')):
        if counts[k] != EXPECT[v]:
            fails.append('count %s = %d, expected %d' % (k, counts[k], EXPECT[v]))
    if [s['id'] for s in steps if s['run'] == 'spar-bench'] != ['A2b', 'A3', 'A4', 'A5']:
        fails.append('spar-bench steps differ')
    hid = hangar_ids()
    missing = None
    if hid is None:
        print('hangar plane.yaml not found at %s: component check skipped' % HANGAR_PLANE)
    else:
        missing = sorted({c for s in steps for c in s['component_ids']} - hid)
        if missing:   # the hangar clone is another repo on whatever branch it is on: a failure only with --strict-hangar (T-186)
            (fails if '--strict-hangar' in sys.argv else warns).append('component ids not in the hangar plane.yaml at %s: %s' % (HANGAR_PLANE, missing))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='\n') as fh:
        json.dump(doc, fh, indent=1)
    print(json.dumps(counts), 'plane.yaml components:', None if hid is None else len(hid), 'missing:', missing)
    print('wrote', OUT)
    hcopy = os.path.join(os.path.dirname(HANGAR_PLANE), 'build-sequence.json')
    if os.path.exists(hcopy):
        same = open(hcopy, 'rb').read().replace(b'\r\n', b'\n') == open(OUT, 'rb').read().replace(b'\r\n', b'\n')
        print('hangar copy %s: %s' % (hcopy, 'same as this export' if same else 'DIFFERS from this export (copy it across in a hangar commit; this script does not write there)'))
    else:
        print('hangar copy: none in the checked-out hangar branch')
    for f in warns:
        print('WARN', f)
    for f in fails:
        print('FAIL', f)
    sys.exit(1 if fails else 0)


main()
