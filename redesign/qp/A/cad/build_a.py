"""build_a.py - concept A CAD: generate interfaces (2 passes), stub-build, then run check.py on model/.
    python -I redesign/qp/A/cad/build_a.py            # generate + check
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REDESIGN = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(REDESIGN, 'fusion'))
sys.path.insert(0, os.path.join(REDESIGN, 'interfaces'))
import gen_interfaces as gi   # noqa: E402
import build_all              # noqa: E402
from backends.stub_backend import StubBackend  # noqa: E402

MODEL = os.path.join(HERE, 'model')


def centroids():
    ctx, _, results = build_all.build(StubBackend(), MODEL, os.path.join(MODEL, 'modules.txt'), log=lambda *a: None)
    bad = [r for r in results if not r[2]]
    for r in bad:
        print('MODULE FAILED', r[0], r[4])
    cg = {}
    for pid, c in ctx.components.items():
        if c.shapes:
            v = c.volume_centroid()[1]
            if v:
                cg[pid] = [round(x, 4) for x in v]
    m = gi.m
    for pid in ('WNG-007-R', 'WNG-007-L'):      # T-335, T-349b N1: lead, carbon and flock differ 7:1 in density, so the volume centroid (9 mm too far aft) is replaced by the mass centroid
        l_, t_, f_ = m.bal_masses(); k = l_ + t_ + f_
        cg[pid] = [round((l_ * (m.XH - m.BAL_REACH) + t_ * (m.XH + (m.BAL_BURY - m.BAL_REACH) / 2) + f_ * (m.XH + m.BAL_BURY / 2)) / k, 5), cg[pid][1],
                   round((l_ * (m.HINGE_Z + m.BAL_DZ) + (t_ + f_) * (m.HINGE_Z - 0.0040)) / k, 5)]
    return cg


def cg_check(cg):
    """T-349b N1: the CG a reader gets from the model files must be the one the simulations use (sitl/cad_mass.json, block 'flying')."""
    s = [0.0, 0.0]
    for sub in gi.m.SUBS:
        f = os.path.join(MODEL, sub, 'interfaces.json')
        for q in json.load(open(f, encoding='utf-8'))['parts'] if os.path.exists(f) else []:
            s[0] += q['mass_g']; s[1] += q['mass_g'] * q['cg_xyz_m'][0]
    fly = json.load(open(os.path.join(HERE, '..', 'sitl', 'cad_mass.json')))['flying']; x = s[1] / s[0]
    ok = abs(x - fly['cg_x_m']) < 1e-4 and abs(s[0] - fly['basic_g']) < 0.1
    print('CG over the model files %.2f mm, mass %.1f g; sitl/cad_mass.json %.2f mm, %.1f g: %s' % (1e3 * x, s[0], 1e3 * fly['cg_x_m'], fly['basic_g'], 'PASS' if ok else 'FAIL (run sitl/cad_mass.py after a CAD change)'))
    return ok


if __name__ == '__main__':
    gi.write()
    cg = centroids()
    gi.write(cg)
    r = subprocess.run([sys.executable, '-I', os.path.join(REDESIGN, 'fusion', 'check.py'), '--root', MODEL])
    sys.exit(r.returncode or (0 if cg_check(cg) else 1))
