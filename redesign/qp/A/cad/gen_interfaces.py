"""gen_interfaces.py - writes model/<sub>/interfaces.json, model/<sub>/fusion/<sub>.py stubs, modules.txt, mass_budget.json.
Two passes (build_a.py): pass 1 without CGs, pass 2 with the CAD volume centroids (declared CG = CAD centroid, as K09-L)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a_model as m  # noqa: E402

MODEL = os.path.join(HERE, 'model')
STUB = '''import os, sys
CAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if CAD not in sys.path:
    sys.path.insert(0, CAD)
import a_model


def build(ctx):
    a_model.build_%s(ctx)
'''


def write(cgs=None):
    cgs = cgs or {}
    for sub in m.SUBS:
        d = os.path.join(MODEL, sub)
        os.makedirs(os.path.join(d, 'fusion'), exist_ok=True)
        with open(os.path.join(d, 'fusion', sub + '.py'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(STUB % sub)
        parts = []
        for pid, p in m.PARTS.items():
            if p['subsystem'] != sub:
                continue
            q = dict(id=pid, name=p['name'], subsystem=sub, status='MODELLED', mass_g=p['mass_g'], material=p['material'],
                     cg_xyz_m=p['cg'] or cgs.get(pid), make_or_buy=p['make_or_buy'])
            if p.get('electrical'):
                q['electrical'] = p['electrical']
            for k in ('mass_proxy', 'carried'):
                if p.get(k):
                    q[k] = True
            q['notes'] = 'concept A CAD (qp/A/cad/a_model.py); mass per MASS-GATE / STRUCTURES iteration 2 or vendor page (EST where marked in a_model.py)'
            parts.append(q)
        edges, acks = [], set()
        for e in m.EDGES:
            if e['owner'] == sub:
                edges.append(e)
            else:
                subs = {m.PARTS[e['part_a']]['subsystem'], m.PARTS[e['part_b']]['subsystem']}
                if sub in subs:
                    acks.add(e['id'])
        doc = {'schema': 'dbf-interfaces/1', 'subsystem': sub, 'parts': parts, 'edges': edges,
               'acknowledges': sorted(acks)}
        if parts or edges:
            with open(os.path.join(d, 'interfaces.json'), 'w', encoding='utf-8', newline='\n') as f:
                json.dump(doc, f, indent=1)
    with open(os.path.join(MODEL, 'modules.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(m.SUBS) + '\n')
    # Mass numbers come from the proof graph (redesign/qp/A/proofs/out/graph.json, claims CL-A-MASS-PRED and
    # CL-A-WINDOW-MASS, read 2026-12-09, T-168); never typed here. graph.json is built separately from this file.
    with open(os.path.join(HERE, '..', 'proofs', 'out', 'graph.json'), encoding='utf-8') as f:
        claims = {n['id']: n for n in json.load(f)['nodes'] if n.get('type') == 'claim'}
    pred_kg = claims['CL-A-MASS-PRED']['value']
    fly_kg = claims['CL-A-WINDOW-MASS']['value']
    # CG band from redesign/qp/A/params-A.json (req.cg_lo_mm, req.cg_hi_mm, req.cg_hard_aft_mm), not typed here (review 2026-12-09 M-1).
    with open(os.path.join(HERE, '..', 'params-A.json'), encoding='utf-8') as f:
        _p = json.load(f)
    cg_lo, cg_hi, cg_hard = (_p['req'][k]['value'] for k in ('cg_lo_mm', 'cg_hi_mm', 'cg_hard_aft_mm'))
    note = ('concept A: predicted mass %.4f kg (EST, CL-A-MASS-PRED) against the %.3f kg flying limit with the D-277 motor spin-cap script '
            '(CL-A-WINDOW-MASS); limit_g is that flying limit, not a design gate (the 1.47 kg gate of D-190 is retired, mass is not a gate, '
            'AM-103 / D-273); CG band %.1f..%.2f mm aft of the LE (A-P4, D-280; hard aft %.2f mm), pack travel forward stop to 29 mm aft '
            '(D-272; fly at the aft stop)' % (pred_kg, fly_kg, cg_lo, cg_hi, cg_hard))
    with open(os.path.join(MODEL, 'mass_budget.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'_note': note, 'limit_g': round(fly_kg * 1000), 'allocations_g': {}, 'cg_x_m': [round(cg_lo / 1000, 6), round(cg_hi / 1000, 6)]}, f, indent=1)


if __name__ == '__main__':
    write()
