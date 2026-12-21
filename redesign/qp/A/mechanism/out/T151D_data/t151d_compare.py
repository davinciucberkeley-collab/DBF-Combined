"""python -I t151d_compare.py t151d_sub.json  -> t151d_compare.txt: new (subset, 1.9625 kg) vs stored T-145D (full 432 set, 1.9305 kg) vib_fc_ms2 and gm_* vectors with limits."""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__)); n = json.load(open(sys.argv[1])); o = json.load(open(os.path.join(H, '..', 'T145_data', 't145d_095.json')))
K = ('kd', 'nom', 'hi'); lab = [(z, k) for k in K for z in ('1 %', '0.5 %')]
print('| quantity | stored T-145D (1.9305 kg, 432 tasks) | new (1.9625 kg, subset) | limit | verdict |'); print('|---|---|---|---|---|')
vo, vn = o['vib_fc'], n['vib_fc']
for i, (z, k) in enumerate(lab): print('| vib_fc %s zeta %s | %.2f | %.2f | 30 m/s2 | %s |' % (k, z, vo[i], vn[i], 'PASS' if vn[i] <= 30 else 'FAIL'))
print('| vib_fc worst | %.2f | %.2f | 30 | %s |' % (max(vo), max(vn), 'PASS' if max(vn) <= 30 else 'FAIL'))
AX = ('pit', 'rll', 'yaw')
for nm in ('gm_nominal', 'gm_shifted', 'gm_shifted_up'):
    for i in range(9):
        print('| %s %s %s | %.2f | %.2f | >= 2.0 | %s |' % (nm, AX[i // 3], K[i % 3], o[nm][i], n[nm][i], 'PASS' if n[nm][i] >= 2.0 else 'FAIL'))
    print('| %s min | %.2f | %.2f | >= 2.0 | %s |' % (nm, min(o[nm]), min(n[nm]), 'PASS' if min(n[nm]) >= 2.0 else 'FAIL'))
print(); print('worst new vib cases:'); [print(' ', c) for c in n['vib_fc_worst_cases']]; [print(' added', c) for c in n['vib_fc_added_cases']]
for nm in ('gm_nominal', 'gm_shifted', 'gm_shifted_up'):
    print(nm, 'min case new:', min(n[nm + '_cases'], key=lambda x: x[0])); print(nm, 'min case old:', min(o[nm + '_cases'], key=lambda x: x[0]))
for k in ('mass_kg_min_max', 'rpm_lo_min_max', 'rpm_lean_min_max', 'band_lo_hz_min_max', 'band_hi_hz_min_max', 'd185_fail_count', 'strong_in_band_hz_min_max'): print(k, 'old', o[k], 'new', n[k])
