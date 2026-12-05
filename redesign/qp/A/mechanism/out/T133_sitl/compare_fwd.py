"""T-133 review fixes M4: compare the T133_* forward-flight SITL runs (D-274 A.param) with their D272_* records (fwd_sum.py on each run; keys as D272_sims/collect_d272.py).
python -I compare_fwd.py   (run with any python; calls sitl/fwd_sum.py with the SITL venv python if SCR is set)"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SITL = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'sitl'))
PY = os.path.join(os.environ['SCR'], 'venv', 'Scripts', 'python.exe') if os.environ.get('SCR') else sys.executable
KEYS = ['pitch_use_15', 'elevon_max_deg', 't_elevon_sat_s', 't_to_1.3Vs_s', 'alt_max_gain', 'u_max', 't_ge85_s', 'roll_max_abs_after_fwdone', 'touch_in_flight']
CASES = ['Z5', 'Z5b', 'T074', 'T074b', 'T074c', 'RQ4', 'RQ4b', 'RQ5', 'RQ5b', 'NP44_T074', 'FWDCG_T074', 'FWDCG_RQ4']


def summ(tag):
    p = subprocess.run([PY, 'fwd_sum.py', tag], cwd=SITL, capture_output=True, text=True)
    return json.loads(p.stdout.strip().splitlines()[-1])


out = {}
print('| case | ' + ' | '.join(KEYS) + ' |'); print('|---' * (len(KEYS) + 1) + '|')
for c in CASES:
    a, b = summ('T133_' + c), summ('D272_' + c); out[c] = dict(T133={k: a.get(k) for k in KEYS}, D272={k: b.get(k) for k in KEYS})
    print('| %s | ' % c + ' | '.join('%s / %s' % (a.get(k), b.get(k)) for k in KEYS) + ' |')
json.dump(out, open(os.path.join(HERE, 'compare_fwd.json'), 'w'), indent=1)
