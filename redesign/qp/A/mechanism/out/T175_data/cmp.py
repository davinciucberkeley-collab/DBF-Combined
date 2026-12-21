import json, re, sys, csv
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, '../T154_data'); import analyze as A
inp = sys.argv[1:] or ['build_out_r1.json']
D = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
sv = {r['part']: float(r['step_volume_mm3']) for r in csv.DictReader(open(D + 'step_check.csv')) if r['step_volume_mm3']}
stepid = {'WNG-008-RU': 'WNG-008-RU'}
def step_pts(pid):
    t = open(D + pid + '.step').read()
    P = np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)", t)])
    return P[np.abs(P).sum(1) > 0]
rows = []
for fn in inp:
    rec = json.load(open(fn))
    for b in rec['build']:
        k = b['key']
        if b['http'] != 200: rows.append(dict(part=k, err=b['http'], msg=b['result'][:300])); print(k, b['http'], b['result'][:300]); continue
        m = A.meas(b['result']); t = json.loads(b['result'])['tjsData']
        V = float(t['massProperties']['volume']) * 1e9
        bb = np.array(m['api_bbox_mm']); ne = bb[3:] - bb[:3]
        P = step_pts(k.split('+')[0]); re_ = P.max(0) - P.min(0)
        de = np.abs(ne - re_)
        vs = sv.get(k.split('+')[0]); vd = (V / vs - 1) * 100 if vs else None
        ok = (vd is not None and abs(vd) <= 0.1 and de.max() <= 0.05)
        rows.append(dict(part=k, V=V, Vstep=vs, vd=vd, ne=np.round(ne, 3).tolist(), re=np.round(re_, 3).tolist(), dext=float(de.max()), solids=t['summary'].get('solidCount'), ok=bool(ok)))
        print(k, 'V %.3f step %s (%s) ext nat %s step %s dext %.3f solids %s %s' % (V, vs, ('%+.4f%%' % vd) if vs else 'n/a', rows[-1]['ne'], rows[-1]['re'], de.max(), rows[-1]['solids'], 'PASS' if ok else 'MISS/INFO'))
json.dump(rows, open('cmp.json', 'w'), indent=1, default=float)
