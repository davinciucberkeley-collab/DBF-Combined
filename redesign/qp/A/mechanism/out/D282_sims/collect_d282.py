"""T-152 (AM-134): D281 (old roll gains) vs D282 (roll gains x 0.95) transition runs, same metrics as collect_d281.py (sitl/fwd_sum.py)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SITL = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'sitl')); PY = sys.executable
KEYS = ['pitch_use_15', 'elevon_max_deg', 't_elevon_sat_s', 't_to_1.3Vs_s', 'u_max', 't_cap_run_s', 'roll_max_abs_after_fwdone']
TR = ['Z5', 'Z5b', 'T074', 'T074b', 'T074c', 'RQ4', 'RQ4b', 'RQ5', 'RQ5b', 'NP43_T074', 'FWDCG_T074', 'FWDCG_RQ4', 'Z5_lua', 'T074_lua', 'T074_lua_fresh', 'T074_lua_nobatt']
res = {}
for t in TR:
    res[t] = {}
    for pre in ('D281_', 'D282_'):
        p = subprocess.run([PY, 'fwd_sum.py', pre + t], cwd=SITL, capture_output=True, text=True)
        try:
            s = json.loads(p.stdout.strip().splitlines()[-1]); r = {k: s.get(k) for k in KEYS}
            if 'landing' in s: r['tipped_over'] = s['landing'].get('tipped_over')
        except Exception:
            r = {'error': (p.stdout + p.stderr)[-200:]}
        res[t][pre[:-1]] = r
json.dump(res, open(os.path.join(HERE, 'd282_results.json'), 'w'), indent=1)
L = ['| run | metric | D281 (old roll gains) | D282 (roll gains x 0.95) |', '|---|---|---|---|']
for t in TR:
    for k in KEYS + ['tipped_over']:
        a, b = res[t]['D281'].get(k), res[t]['D282'].get(k)
        if a is None and b is None: continue
        L.append('| %s | %s | %s | %s |' % (t, k, a, b))
    for pre in ('D281', 'D282'):
        if 'error' in res[t][pre]: L.append('| %s | ERROR %s | %s | |' % (t, pre, res[t][pre]['error'].replace('\n', ' ')[:150]))
open(os.path.join(HERE, 'side_by_side_d282.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(l for l in L if 'pitch_use' in l or 'elevon_max' in l or 'ERROR' in l or 'tipped' in l))
