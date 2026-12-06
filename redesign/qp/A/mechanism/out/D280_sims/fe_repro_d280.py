"""T-145 stage D check: modes of p3.json cases re-solved with the span-parametrised fe_a (A_SPAN env), compared with the stored p3.json first_modes / mass.
python fe_repro_d280.py <n cases> [out.json]   (user python, A_FC_SOFT=0; run with A_SPAN=0.90 for the reproduction)"""
import sys, os, json, random
T133 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T133_data')); sys.path.insert(0, T133)
import numpy as np
import t133_filt as C
import t135_d30b as D
X = C.X; L = X.L
P = json.load(open(os.path.join(T133, 'p3.json')))
random.seed(1); sel = random.sample(range(len(P)), int(sys.argv[1]))
rows = []
for i in sel:
    r = P[i]; cd = dict(X.CANDS[r['name']]); F, res = X.solve2(r['kind'], *r['group'], cd) if False else X.solve2(r['kind'], r['group'][0], r['group'][1], r['group'][2], cd)
    fm = [(float(a), float(cx), float(cy)) for (a, e, v, cx, cy) in res if a < 135 and max(cx, cy) > 0.3][:12]; f = [x[0] for x in fm]; f0 = [m[0] for m in r['first_modes']]
    strong = [float(a) for (a, e, v, cx, cy) in res if (cx >= 0.5 or cy >= 0.5) and 60 <= a <= 400]; s0 = [x[0] for x in r['strong']]
    rel = max(max(abs(a - b) / b for a, b in zip(f, f0)), max(abs(a - b) / b for a, b in zip(strong, s0)) if len(strong) == len(s0) else 9.99)
    m_fe = X.mass_fe(F); bi = X.base_I(tuple(r['group']), r['kind']); mass = X.M0 + (m_fe - bi['mass'])
    rows.append(dict(i=i, name=r['name'], group=r['group'], kind=r['kind'], max_rel_freq_diff=rel, f_new=f, f_old=f0, strong_new=strong, strong_old=s0, mass_new=mass, mass_old=r['mass']))
    print(i, r['name'][:30], r['kind'], 'max rel df %.4f' % rel, 'mass %.4f vs %.4f' % (mass, r['mass']), flush=True)
if len(sys.argv) > 2: json.dump(rows, open(sys.argv[2], 'w'), indent=1)
