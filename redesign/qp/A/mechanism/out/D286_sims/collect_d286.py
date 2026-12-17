"""T-207 (D-286): collect the D286 round (mass 1.9788 kg) and compare with D282 (SITL, 1.9625 kg) and D279 (landing, 1.9625 kg).
python -I collect_d286.py   -> d286_results.json, side_by_side_d286.md, roll_metric_d286.txt (run from anywhere). No limit is defined here that the earlier reports did not state."""
import json, os, re, subprocess, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(os.path.join(HERE, '..'))
SITL = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'sitl')); PY = sys.executable
KEYS = ['pitch_use_15', 'elevon_max_deg', 't_elevon_sat_s', 't_to_1.3Vs_s', 'u_max', 't_cap_run_s', 'roll_max_abs_after_fwdone']
TR = ['Z5', 'Z5b', 'T074', 'T074b', 'T074c', 'RQ4', 'RQ4b', 'RQ5', 'RQ5b', 'NP43_T074', 'FWDCG_T074', 'FWDCG_RQ4', 'Z5_lua', 'T074_lua', 'T074_lua_fresh', 'T074_lua_nobatt']
HV = ['h60', 'h60s2', 'h60s3', 'h70', 'h90', 'h70s2', 'h80', 'belly5']
res = {'sitl': {}, 'hover': {}, 'landing': {}, 'exit_codes': {}, 'rib': {}}

def fwd(tag):
    p = subprocess.run([PY, '-I', 'fwd_sum.py', tag], cwd=SITL, capture_output=True, text=True)
    try:
        s = json.loads(p.stdout.strip().splitlines()[-1]); r = {k: s.get(k) for k in KEYS}
        if 'landing' in s: r['tipped_over'] = s['landing'].get('tipped_over')
        return r
    except Exception:
        return {'error': (p.stdout + p.stderr)[-200:]}
for t in TR:
    res['sitl'][t] = {pre: fwd(pre + '_' + t) for pre in ('D282', 'D286')}
for h in HV:
    d = {}
    for pre in ('D282', 'D286'):
        f = os.path.join(SITL, 'runs', pre + '_' + h, 'result.json')
        try: d[pre] = json.load(open(f))['summary']
        except Exception as e: d[pre] = {'error': str(e)}
    res['hover'][h] = d
# roll metric
rm = subprocess.run([PY, '-I', os.path.join(OUT, 'T133_sitl', 'roll_metric.py'), os.path.join(SITL, 'runs', 'D286_TU09_T074')], capture_output=True, text=True)
open(os.path.join(HERE, 'roll_metric_d286.txt'), 'w').write(rm.stdout + rm.stderr)
m = re.search(r'peak \|p\| after t_c3g0 ([\d.]+) deg/s .*60 deg change ([\d.]+|not reached)', rm.stdout)
res['roll'] = {'D282': {'peak': 61.6, 'bank60_s': 1.47}, 'D286': {'peak': float(m.group(1)) if m else None, 'bank60_s': (float(m.group(2)) if m and m.group(2) != 'not reached' else m.group(2) if m else None)}}
# exit codes
for lg in ('sitl_d286_roll.log', 'sitl_d286_hover.log', 'sitl_d286.log'):
    p = os.path.join(HERE, lg)
    if os.path.exists(p):
        for ln in open(p):
            mm = re.match(r'(\S+).*exit (\d+) wall (\d+) s', ln)
            if mm: res['exit_codes'][mm.group(1)] = (int(mm.group(2)), int(mm.group(3)))
            elif ln.strip() in ('ALLDONE', 'SITLDONE'): res['exit_codes'].setdefault('_end_' + lg, ln.strip())
# landing (worst over the 10 cases per corner, as land_d279.py prints)
def corners(path):
    R = json.load(open(path)); out = {}
    for cg in (22.96, 27.53):
        for Fp in (37.5, 39.0):
            for z in (0.02, 0.05):
                g = [r for r in R if r['cg_mm'] == cg and r['Fp'] == Fp and r['zeta'] == z]
                out['%.2f|%.1f|%.2f' % (cg, Fp, z)] = dict(stroke=max(r['stroke_mm'] for r in g), n=max(r['n_g'] for r in g), tilt=max(r['tilt_deg'] for r in g), rf=min(r['rib_rf'] for r in g), n_cases=len(g))
    return out
for pre, f in (('D279', os.path.join(OUT, 'D279_sims', 'land_d279.json')), ('D286', os.path.join(HERE, 'land_d286.json'))):
    try: res['landing'][pre] = corners(f)
    except Exception as e: res['landing'][pre] = {'error': str(e)}
# Cn_beta
def cnb(path):
    try:
        t = open(path).read(); j = json.loads(t[:t.index('\n}') + 2]); return {k: j[k] for k in ('Cn_beta', 'Cn_beta_model', 'Cn_beta_prop')}
    except Exception as e: return {'error': str(e)}
res['cn_beta'] = {'D280/D281 (1.9625)': cnb(os.path.join(OUT, 'D280_sims', 'latdir_d280.txt')), 'D286 (1.9788)': cnb(os.path.join(HERE, 'latdir_d286.txt'))}
# rib rows R1 / R2 (x2.23, minimum over the judged zetas)
def rib(folder, pre, tag, suf):
    out = {}
    for z in ('z002', 'z005', 'z002005010'):
        f = os.path.join(folder, 'strength_%s_%s_%s.json' % (pre, tag, z))
        try:
            rows = json.load(open(f))['rows']; v = [r['x223'] for r in rows if r['row'].startswith(('R1 ', 'R2 '))]
            out[z] = min(v) if v else None
        except Exception as e: out[z] = 'missing'
    return out
for tag in ('fly', 'fwd'):
    res['rib'][tag] = {'D279': rib(os.path.join(OUT, 'D279_sims'), 'd279', tag, ''), 'D286': rib(HERE, 'd286', tag, '')}
json.dump(res, open(os.path.join(HERE, 'd286_results.json'), 'w'), indent=1)

# ---------------- side-by-side table
def f2(x, n=2):
    return 'n/a' if x is None else (('%.' + str(n) + 'f') % x if isinstance(x, (int, float)) else str(x))
L = ['# D286 side by side (T-207): mass 1.9788 kg vs D282 (SITL) / D279 (landing) at 1.9625 kg', '',
     'Verdict column: against the limit stated in D282_sims/REPORT.md / D279_sims/REPORT.md; "info" = no pass line in those reports.', '',
     '## Checks of the D282 report table', '', '| Check | D282 | D286 | Limit | Verdict |', '|---|---|---|---|---|']
S = res['sitl']
def worst(keys, k, f=max):
    v = lambda p: [S[t][p].get(k) for t in keys if S[t][p].get(k) is not None]
    a, b = v('D282'), v('D286'); return (f(a) if a else None, f(b) if b else None)
L.append('| Gain margin, min of 432 cases | 2.127 | RUNNING, result to follow (gm_d286.log; read with read_gm_d286.py) | >= 2.0 | pending |')
rl = res['roll']
L.append('| Roll peak rate, deg/s | %s | %s | >= 44.8 | %s |' % (rl['D282']['peak'], f2(rl['D286']['peak'], 1), 'PASS' if rl['D286']['peak'] and rl['D286']['peak'] >= 44.8 else 'FAIL'))
b = rl['D286']['bank60_s']
L.append('| Roll 60 deg bank change, s | %s | %s | <= 1.7 | %s |' % (rl['D282']['bank60_s'], b, 'PASS' if isinstance(b, float) and b <= 1.7 else 'FAIL'))
a, bb = worst(['T074', 'T074b', 'T074c', 'Z5', 'Z5b'], 'pitch_use_15')
L.append('| Pitch use, T074 / b / c and Z5 / Z5b, worst | %s | %s | <= 0.60 | %s |' % (f2(a), f2(bb), 'PASS' if bb is not None and bb <= 0.60 else 'FAIL'))
a, bb = worst(['RQ4', 'RQ4b'], 'elevon_max_deg')
L.append('| Elevon peak, RQ4 / RQ4b, worst, deg | %s | %s | < 20 | %s |' % (f2(a, 1), f2(bb, 1), 'PASS' if bb is not None and bb < 20 else 'FAIL'))
for k, lab, lim, ok in (('lean_max', 'Hover wind, 8 runs: worst lean, deg', '- (D279 report: <= 40)', lambda v: v <= 40), ('u_max', 'Hover wind: worst u max', 'info', None), ('t_ge85_s', 'Hover wind: time at u >= 0.85, worst, s', '0 (D282) / <= 0.5 (D279 limit)', lambda v: v == 0), ('t_cap_s', 'Hover wind: time at cap, worst, s', '0', lambda v: v == 0)):
    vals = {p: [res['hover'][h][p].get(k) for h in HV if isinstance(res['hover'][h][p], dict) and res['hover'][h][p].get(k) is not None] for p in ('D282', 'D286')}
    a, bb = (max(vals['D282']) if vals['D282'] else None), (max(vals['D286']) if vals['D286'] else None)
    L.append('| %s | %s | %s | %s | %s |' % (lab, f2(a, 3 if k == 'u_max' else 1), f2(bb, 3 if k == 'u_max' else 1), lim, 'info' if ok is None else ('PASS' if bb is not None and ok(bb) else 'FAIL')))
tp = [S[t]['D286'].get('tipped_over') for t in ('Z5', 'Z5b', 'Z5_lua')]
L.append('| Tip-over on landing (Z5, Z5b, Z5_lua) | none | %s | none | %s |' % (tp, 'PASS' if all(x in (False, None, 0) for x in tp) and any(x is not None for x in tp) else 'CHECK'))
L += ['', '## Other D282 rows (informational / forward-CG rows carry no pass line)', '', '| Run | metric | D282 | D286 |', '|---|---|---|---|']
for t in TR:
    for k in KEYS + ['tipped_over']:
        a, bb = S[t]['D282'].get(k), S[t]['D286'].get(k)
        if a is None and bb is None: continue
        L.append('| %s | %s | %s | %s |' % (t, k, f2(a, 3), f2(bb, 3)))
    for p in ('D282', 'D286'):
        if 'error' in S[t][p]: L.append('| %s | ERROR %s | %s | |' % (t, p, S[t][p]['error'].replace('\n', ' ')[:150]))
L += ['', '## Hover wind, per run (lean_max deg / u_max / t_ge85 s)', '', '| run | D282 | D286 |', '|---|---|---|']
for h in HV:
    r = lambda p: ('%s / %s / %s' % (res['hover'][h][p].get('lean_max'), res['hover'][h][p].get('u_max'), res['hover'][h][p].get('t_ge85_s'))) if 'error' not in res['hover'][h][p] else 'ERROR'
    L.append('| %s | %s | %s |' % (h, r('D282'), r('D286')))
L += ['', '## Landing (D279 table; worst over the 10 cases per corner). Limits: stroke <= 22 mm, n <= 12 g, tilt <= 3 deg, rib RF >= 1', '',
      '| CG mm | Fp N | zeta | stroke mm D279 / D286 | n g D279 / D286 | tilt deg D279 / D286 | rib RF (landing_a) D279 / D286 | verdict D286 |', '|---|---|---|---|---|---|---|---|']
for k in sorted(res['landing'].get('D286', {})):
    a = res['landing']['D279'].get(k); bb = res['landing']['D286'].get(k)
    if not isinstance(bb, dict) or not isinstance(a, dict): continue
    ok = bb['stroke'] <= 22 and bb['n'] <= 12 and bb['tilt'] <= 3 and bb['rf'] >= 1
    cg, Fp, z = k.split('|')
    L.append('| %s | %s | %s | %.2f / %.2f | %.2f / %.2f | %.2f / %.2f | %.2f / %.2f | %s |' % (cg, Fp, z, a['stroke'], bb['stroke'], a['n'], bb['n'], a['tilt'], bb['tilt'], a['rf'], bb['rf'], 'PASS' if ok else 'FAIL'))
L += ['', 'Claimed (flying CG 27.53, Fp 37.5, zeta 0.02): stroke D279 20.35 -> D286 %s mm vs 22 mm usable.' % (f2(res['landing']['D286'].get('27.53|37.5|0.02', {}).get('stroke'))), '',
      '## Fin-rib rows R1 / R2 (x2.23, T-083 method; limit RF >= 1; stored claim basis = flying CG, all zeta)', '', '| CG | zeta judged | D279 | D286 |', '|---|---|---|---|']
for tag in ('fly', 'fwd'):
    for z, lab in (('z002', '0.02'), ('z005', '0.05'), ('z002005010', 'all (0.02/0.05/0.10)')):
        L.append('| %s | %s | %s | %s |' % (tag, lab, f2(res['rib'][tag]['D279'].get(z), 3), f2(res['rib'][tag]['D286'].get(z), 3)))
L += ['', '## Cn_beta (latdir_a.py 18 27.53 0.3 mass; limit >= 0.03)', '', '| | Cn_beta |', '|---|---|']
for k, v in res['cn_beta'].items(): L.append('| %s | %s |' % (k, f2(v.get('Cn_beta'), 5) if isinstance(v, dict) else v))
L += ['', '## Run exit codes (non-zero listed first)', '']
ec = res['exit_codes']
L.append('Non-zero: %s' % ([k for k, v in ec.items() if isinstance(v, tuple) and v[0] != 0] or 'none'))
L.append('Count of exit-0 runs: %d (expected 25 SITL)' % sum(1 for v in ec.values() if isinstance(v, tuple) and v[0] == 0))
L += ['', '| run | exit | wall s |', '|---|---|---|'] + ['| %s | %s | %s |' % (k, v[0], v[1]) for k, v in sorted(ec.items()) if isinstance(v, tuple)]
open(os.path.join(HERE, 'side_by_side_d286.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:30]))
