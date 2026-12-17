import json, re, sys, csv, math
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, '../T154_data'); import analyze as A
sys.path.insert(0, 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad')
from amodel import common as c
inp = sys.argv[1:] or ['build_out_r1.json']
D = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
sv = {r['part']: float(r['step_volume_mm3']) for r in csv.DictReader(open(D + 'step_check.csv')) if r['step_volume_mm3']}
def step_pts(pid):
    t = open(D + pid + '.step').read()
    P = np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)", t)])
    return P[np.abs(P).sum(1) > 0]
def Rx(a): a = math.radians(a); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
# native axis -> repo axis index permutation (native extent n[i] compares with repo extent r[perm[i]])
perm = {'CGE-002-A': None, 'GER-001-UR': (0, 1, 2), 'HRN-003-R': (0, 1, 2), 'MEC-008-R': (0, 2, 1), 'MEC-004-R': (0, 1, 2), 'MEC-009-R': (0, 1, 2), 'WNG-007-R': (0, 1, 2), 'AVN-011': (0, 2, 1)}
step_id = {'CGE-002-A': 'CGE-002-A'}
rows = []
for fn in inp:
    rec = json.load(open(fn))
    for b in rec['build']:
        k = b['key']
        if b['http'] != 200: rows.append(dict(part=k, err=b['http'])); continue
        m = A.meas(b['result']); t = json.loads(b['result'])['tjsData']
        V = float(t['massProperties']['volume']) * 1e9
        bb = np.array(m['api_bbox_mm']); ne = bb[3:] - bb[:3]
        P = step_pts(k)
        if k == 'CGE-002-A':   # remove the CAD pose: at=(TUBE_X[A],0,0), rotate X TUBE_PHI['A']
            P = (Rx(-c.TUBE_PHI['A']) @ (P - np.array([c.TUBE_X['A'] * 1e3, 0, 0])).T).T
            re_ = P.max(0) - P.min(0); re_ = np.array([re_[0], re_[1], re_[2]])
            # native (x,y,z)=(rad,axial,rad) ; repo local y axial
            pm = (0, 1, 2) if abs(re_[0] - ne[0]) < abs(re_[0] - ne[2]) or True else None
        else:
            re_ = P.max(0) - P.min(0); pm = perm[k]
        # compare native i with repo pm[i]
        rep = np.array([re_[pm[i]] for i in range(3)])
        de = np.abs(ne - rep); vd = (V / sv[k] - 1) * 100
        rows.append(dict(part=k, V=V, Vstep=sv[k], vd=vd, ne=np.round(ne, 3).tolist(), re=np.round(rep, 3).tolist(), dext=float(de.max()), solids=t['summary'].get('solidCount'),
                         ok=bool(abs(vd) <= 0.1 and de.max() <= 0.05)))
        print(k, 'V %.3f step %.3f (%+.4f%%) ext nat %s step %s dext %.3f solids %s %s' % (V, sv[k], vd, rows[-1]['ne'], rows[-1]['re'], de.max(), rows[-1]['solids'], 'PASS' if rows[-1]['ok'] else 'MISS'))
json.dump(rows, open('cmp.json', 'w'), indent=1, default=float)
