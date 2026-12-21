"""T-151A: collect D281 (notch on) runs and put them beside D280 (notch off). Run with system python from anywhere:
  python -I collect_d281.py   -> d281_results.json, side_by_side.md
Transition runs: sitl/fwd_sum.py (as collect_d280.py); hover runs: runs/<tag>/result.json summary (lean_max, u_max, t_ge85_s); roll: mechanism/out/T133_sitl/roll_metric.py.
D280 values: D280_sims/d280_results.json (transition), runs/D280_h*/result.json (hover), D280_sims/roll_d280.txt (roll)."""
import json, os, subprocess, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
SITL = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'sitl'))
PY = sys.executable
KEYS = ['pitch_use_15', 'elevon_max_deg', 't_elevon_sat_s', 't_to_1.3Vs_s', 'u_max', 't_cap_run_s', 'roll_max_abs_after_fwdone']
d280 = json.load(open(os.path.join(HERE, '..', 'D280_sims', 'd280_results.json')))
TR = ['Z5', 'Z5b', 'T074', 'T074b', 'T074c', 'RQ4', 'RQ4b', 'RQ5', 'RQ5b', 'NP43_T074', 'FWDCG_T074', 'FWDCG_RQ4', 'Z5_lua', 'T074_lua', 'T074_lua_fresh', 'T074_lua_nobatt']
HV = ['h60', 'h60s2', 'h60s3', 'h70', 'h70s2', 'h80', 'h90', 'belly5']
res = {'transition': {}, 'hover': {}, 'roll': {}}
for t in TR:
    tag = 'D281_' + t
    p = subprocess.run([PY, 'fwd_sum.py', tag], cwd=SITL, capture_output=True, text=True)
    try:
        s = json.loads(p.stdout.strip().splitlines()[-1]); res['transition'][t] = {k: s.get(k) for k in KEYS}
        if 'landing' in s: res['transition'][t]['tipped_over'] = s['landing'].get('tipped_over')
    except Exception:
        res['transition'][t] = {'error': (p.stdout + p.stderr)[-300:]}
def hov(pre, t):
    f = os.path.join(SITL, 'runs', pre + t, 'result.json')
    if not os.path.exists(f): return None
    j = json.load(open(f)); s = j.get('summary') or {}
    return {k: s.get(k) for k in ('lean_max', 'u_max', 't_ge85_s', 'pos_err_max', 'yaw_err_max')}
for t in HV: res['hover'][t] = {'D281': hov('D281_', t), 'D280': hov('D280_', t)}
for pre in ('D281_', 'D280_'):
    d = os.path.join(SITL, 'runs', pre + 'TU09_T074')
    p = subprocess.run([PY, '-I', os.path.join(HERE, '..', 'T133_sitl', 'roll_metric.py'), d], capture_output=True, text=True)
    res['roll'][pre[:-1]] = (p.stdout + p.stderr).strip()
json.dump(res, open(os.path.join(HERE, 'd281_results.json'), 'w'), indent=1)
L = ['| case | metric | D280 (notch bank 1 off) | D281 (INS_HNTCH loaded) | limit |', '|---|---|---|---|---|']
LIM = {'pitch_use_15': '<= 0.60 (T074, Z5)', 'elevon_max_deg': '< 20 deg (RQ4)', 'u_max': '-', 't_to_1.3Vs_s': '-', 'roll_max_abs_after_fwdone': '-'}
for t in TR:
    a = d280.get('D280_' + t, {}); b = res['transition'][t]
    for k in ('pitch_use_15', 'elevon_max_deg', 't_to_1.3Vs_s', 'u_max'):
        L.append(f'| {t} | {k} | {a.get(k)} | {b.get(k)} | {LIM[k]} |')
for t in HV:
    h = res['hover'][t]
    for k, lim in (('lean_max', '<= 40 deg'), ('u_max', '-'), ('t_ge85_s', '<= 0.5 s')):
        L.append(f"| hover {t} | {k} | {(h['D280'] or {}).get(k)} | {(h['D281'] or {}).get(k)} | {lim} |")
L.append(f"| roll TU09_T074 | peak p / 60 deg change | {res['roll']['D280']} | {res['roll']['D281']} | >= 44.8 deg/s / <= 1.7 s |")
open(os.path.join(HERE, 'side_by_side.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
