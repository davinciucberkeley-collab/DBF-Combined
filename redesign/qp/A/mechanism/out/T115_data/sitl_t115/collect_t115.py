"""T-115: collect SITL summaries (fwd_sum.py for transition / cruise cases, result files for hover cases) into t115_results.json and print a table.
Run with the SITL venv python from redesign/qp/A/sitl:  <venv python> ../mechanism/out/T109_data/collect_t109.py PREFIX [PREFIX ...]"""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITL = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', 'sitl'))
KEYS = ['mass', 'pitch_use_15', 'elevon_max_deg', 't_elevon_sat_s', 't_to_1.3Vs_s', 'alt_peak_abs', 'alt_max_gain', 'u_max', 't_cap_run_s',
        't_ge85_s', 'roll_max_abs_after_fwdone', 'touch_in_flight']
out_path = os.path.join(HERE, 't115_results.json')
res = json.load(open(out_path)) if os.path.exists(out_path) else {}
for pre in sys.argv[1:]:
    for d in sorted(glob.glob(os.path.join(SITL, 'runs', pre + '*'))):
        if not os.path.isdir(d):
            continue
        tag = os.path.basename(d)
        if os.path.exists(os.path.join(d, 'case.fwd.csv')):
            p = subprocess.run([sys.executable, 'fwd_sum.py', tag], cwd=SITL, capture_output=True, text=True)
            try:
                s = json.loads(p.stdout.strip().splitlines()[-1])
            except Exception:
                res[tag] = {'error': (p.stdout + p.stderr)[-400:]}
                continue
            r = {k: s.get(k) for k in KEYS}
            if 'landing' in s:
                r['tipped_over'] = s['landing'].get('tipped_over'); r['qland_sink_peak'] = s['landing'].get('sink_peak_last1s_ms')
            res[tag] = r
        else:
            sm = [f for f in glob.glob(os.path.join(d, '*.json')) if os.path.basename(f) in ('sum.json', 'result.json', 'summary.json')]
            res[tag] = {'files': [os.path.basename(f) for f in sm]}
            for f in sm:
                try:
                    j = json.load(open(f))
                    res[tag].update({k: v for k, v in j.items() if isinstance(v, (int, float, bool, str)) and len(str(v)) < 60})
                except Exception:
                    pass
json.dump(res, open(out_path, 'w'), indent=1)
for k in sorted(res):
    if any(k.startswith(p) for p in sys.argv[1:]):
        v = res[k]
        print(k, {a: v.get(a) for a in ('pitch_use_15', 'elevon_max_deg', 't_elevon_sat_s', 't_to_1.3Vs_s', 'alt_peak_abs', 'u_max', 'tipped_over') if a in v} or v)
