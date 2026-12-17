"""secure_a.py - how each build step's parts are SECURED, from the CAD interface edges (a_model.EDGES, connection type 'via').

Film audit F11 (2026-12-02, Dillon: "show better how things are secured (screws, epoxy, etc)"). For every step of a_assembly_plan.STEPS that places
parts, the mechanical edges between those parts and the parts already placed (or each other) are grouped by connection type and named in plain
words. Read by make_build_guide_a.py (a "Secured by" line per step) and render_build_a.py (the SECURE banner after the part moves in), so the
written guide and the film say the same thing. Run directly to print the table:  python -I redesign/qp/A/cad/secure_a.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# connection type -> plain words (method as the build guide states it; cure times from the step data)
VIA_WORDS = {
    'CT-EPOXY': 'epoxy',
    'CT-CA': 'foam-safe CA',
    'CT-TAPE-FOAM': 'foam tape',
    'CT-HW-SEATED': 'screws / pins seated',
    'CT-A-PROP-NUT': 'M5 nyloc on the stud',
    'CT-CLEVIS': 'clevis pin / Z-bend',
    'CT-A-M3-CSK-MOTOR': '4 x M3 countersunk + threadlocker',
    'CT-A-M3-BOLT-MOUNT': '4 x M3x14 + nyloc',
    'CT-A-PROP-ADAPTER': '3 x M2 + threadlocker',
    'CT-PITOT-TUBING': 'tubing pushed 4 mm on',
    'CT-STRAP-VELCRO': 'buckle strap',
    'CT-TAPE-HINGE': 'tape hinge',
    'CT-GEL-PAD': 'foam pad',
    'CT-SERVO-SPLINE': 'spline press-fit',
}
ORDER = list(VIA_WORDS)


# joints the CAD lists that are not a bond / fastener made by the team, or that are made in a later step than the part is placed
SKIP_EDGES = {'E-WNG-6R', 'E-WNG-6L'}          # damper rotor in the stator's fluid annulus: it must turn, it is not glued (review AM-098 M-6)
EDGE_STEP = {}                                  # edge id -> step that makes the joint (filled from VIA_STEP below)
VIA_STEP = {('PWR-001', 'CT-STRAP-VELCRO'): 'E5',          # the pack is held by the straps fitted in E5, not when it is laid in E4
            ('AVN-005', 'CT-TAPE-FOAM'): 'E3d',            # the airspeed board is seated dry in E3g and taped in E3d
            ('AVN-009-T', 'CT-TAPE-FOAM'): 'E3d', ('AVN-009-S', 'CT-TAPE-FOAM'): 'E3d'}


def short(name):
    s = name.split(',')[0].split('(')[0].strip()
    if len(s) <= 34:
        return s
    cut = s[:35].rsplit(' ', 1)[0]
    return cut.rstrip(' .-')


def compute():
    """{step id: [(words, [partner short names]), ...]} in the plan order; marker steps (no parts) are left out."""
    import a_model as m
    import a_assembly_plan as ap
    mech = [e for e in m.EDGES if e['id'] not in m.ELEC and e['via'] != 'CT-TIE' and e['id'] not in SKIP_EDGES]
    late = {}                                   # step -> [(via, partner)] joints made in a later step (VIA_STEP)
    runs = {sid: 'cage' for sid in getattr(ap, 'BENCH', ())}
    runs.update({sid: 'spar' for sid in getattr(ap, 'SPAR_BENCH', ())})
    bench_built = {p for s in ap.STEPS if s[0] in runs for p in s[2]}
    placed, out = {}, {}                                     # run name ('main', 'cage', 'spar') -> parts placed in that run so far
    for s in ap.STEPS:
        sid, parts = s[0], list(s[2])
        if not parts:
            continue
        run = runs.get(sid, 'main')
        here = placed.setdefault(run, set())
        mine = set(parts)
        dock = run == 'main' and bool(mine & bench_built)      # B1 / A2 dock a bench-built unit: only its joints to the aircraft count here
        groups = {}
        for e in mech:
            a, b = e['part_a'], e['part_b']
            for x, y in ((a, b), (b, a)):
                if x in mine and x not in here and (y in here or (y in mine and not dock)):
                    later = VIA_STEP.get((x, e['via']))
                    if later and later != sid:
                        late.setdefault(later, []).append((e['via'], y))
                        continue
                    groups.setdefault(e['via'], set()).add(y)
        for via, y in late.pop(sid, []):
            groups.setdefault(via, set()).add(y)
        rows = []
        for via in sorted(groups, key=lambda v: ORDER.index(v) if v in ORDER else 99):
            names = sorted({short(m.PARTS[p]['name']) for p in groups[via] if p in m.PARTS})
            rows.append((VIA_WORDS.get(via, via), names[:3] + (['+%d more' % (len(names) - 3)] if len(names) > 3 else [])))
        out[sid] = rows
        here |= mine
    return out


def banner(rows, cure=''):
    """One line for the film banner: 'epoxy: Wing core, Spar  |  4 x M3x14 + nyloc: Motor cup'; cure added when the step has one."""
    txt = '  |  '.join('%s: %s' % (w, ', '.join(n)) if n else w for w, n in rows)
    if cure and any(w in ('epoxy', 'foam-safe CA') for w, _ in rows):
        txt += '  |  cure: ' + cure.split(' (')[0]
    return txt


if __name__ == '__main__':
    for sid, rows in compute().items():
        print(sid.ljust(6), banner(rows))
