import json, re, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, '../T154_data'); import analyze as A
rec = json.load(open('build_out.json')); d = json.load(open('dims.json'))
D = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/cad/step/parts/'
def step_pts(pid):
    t = open(D + pid + '.step').read()
    P = np.array([[float(x) for x in m.groups()] for m in re.finditer(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)", t)])
    return P[np.abs(P).sum(1) > 0]
vref = {'FIN-006': d['vol_ref_mm3']['FIN-006'], 'FIN-010': d['vol_ref_mm3']['FIN-010'], 'WNG-013-R': d['wng_V_ref']['R'], 'WNG-013-L': d['wng_V_ref']['L']}
rows = []
for b in rec['build']:
    k = b['key']; m = A.meas(b['result']); t = json.loads(b['result'])['tjsData']
    V = float(t['massProperties']['volume']) * 1e9
    bb = np.array(m['api_bbox_mm']); lo, hi = bb[:3], bb[3:]
    P = step_pts(k); slo, shi = P.min(0), P.max(0)
    if k.startswith('FIN'):
        # native (x axial from 0, y offset from rib axis, z world) -> world x + 70.5, y +- 383 (R +, L -)
        sg = 1 if k.endswith('R') else -1
        nlo = np.array([lo[0] + 70.5, sg * 383 + lo[1], lo[2]]); nhi = np.array([hi[0] + 70.5, sg * 383 + hi[1], hi[2]])
        vr = vref[k[:7]]
    else:
        # native y -0.5..0 ; STEP y 60..60.5 (R) or -60.5..-60 (L)
        ylo, yhi = (60.0, 60.5) if k.endswith('R') else (-60.5, -60.0)
        nlo = np.array([lo[0], ylo, lo[2]]); nhi = np.array([hi[0], yhi, hi[2]])
        vr = vref[k]
    dm = max(np.abs(nlo - slo).max(), np.abs(nhi - shi).max())
    dext = np.abs((nhi - nlo) - (shi - slo)).max()
    vd = (V / vr - 1) * 100
    rows.append(dict(part=k, V=V, Vref=vr, vd=vd, nlo=np.round(nlo, 3).tolist(), nhi=np.round(nhi, 3).tolist(), slo=np.round(slo, 3).tolist(), shi=np.round(shi, 3).tolist(), dmax=float(dm), dext=float(dext), solids=t.get('summary',{}).get('solidCount')))
    print(k, 'V %.2f ref %.2f (%+.2f%%) dmax(abs bounds) %.3f dext %.3f solids %s' % (V, vr, vd, dm, dext, rows[-1]['solids']))
    print('  native', np.round(nlo, 3).tolist(), np.round(nhi, 3).tolist()); print('  step  ', np.round(slo, 3).tolist(), np.round(shi, 3).tolist())
json.dump(rows, open('cmp.json', 'w'), indent=1, default=float)
