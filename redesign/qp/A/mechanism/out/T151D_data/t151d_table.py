"""T-145D: stored quantities (vib_fc_ms2 vector, 27 gain margins, frequency rows) from a t145d_run.py result file or, for the OLD basis, from the stored files
T133_data/p3.json + t135_d30b.json (forced, as mk_t135.py) and t135_gm_bw30.json (GM with INS_HNTCH, BW 30).
python -I t145d_table.py old|<result.json> <out.json>"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); T133 = os.path.join(HERE, '..', 'T133_data')
KINDS = ('kd', 'nom', 'hi'); AX = ('pit', 'rll', 'yaw'); SC = (('1.0', 'gm_nominal'), ('0.8', 'gm_shifted'), ('1.2', 'gm_shifted_up')); THR = ('0.42', '0.50', '0.75', '1.00')


def inband(lab):
    z = float(lab.split('zeta')[1].split()[0]); s = float(lab.split(' s')[1].split()[0])
    return s <= 1.0 or z <= 0.07


def load(src):
    if src == 'old':
        P = json.load(open(os.path.join(T133, 'p3.json'))); D = json.load(open(os.path.join(T133, 't135_d30b.json'))); P = P + [d['base'] for d in D]
        G = json.load(open(os.path.join(T133, 't135_gm_bw30.json')))
        return P, G, []
    R = json.load(open(src))
    return [r['base'] for r in R], [dict(name=r['name'], group=r['group'], kind=r['kind'], cfg=r['hntch']) for r in R], R


def main(src, outp):
    P, G, R = load(src); out = {}
    vec = []; wor = []; addv = []; addw = []
    for k in KINDS:
        for z in ('0.01', '0.005'):
            best = (-1,)
            for r in P:
                if r['kind'] != k: continue
                for l, c in r['cfg'].items():
                    if not inband(l): continue
                    f = c['forced'][z]
                    for key, val in (('sweep', f['sweep']), ('window', f['window'])):
                        if val > best[0]: best = (val, r['name'].split(' [')[0], l.split(' f_trans')[0], '/'.join(r['group']), f['rpm'] if key == 'sweep' else 'window')
            vec.append(round(best[0], 2)); wor.append(best)
            if R:
                ba = (-1,)
                for r in R:
                    if r['kind'] != k: continue
                    for l, c in r['added'].items():
                        v = c[z]['sweep']
                        if v > ba[0]: ba = (v, r['name'].split(' [')[0], l.split(' f_trans')[0], '/'.join(r['group']), c[z]['rpm'])
                addv.append(round(ba[0], 2)); addw.append(ba)
    out['vib_fc_main_range'] = vec; out['vib_fc_worst_cases'] = wor
    out['vib_fc_added_range'] = addv; out['vib_fc_added_cases'] = addw
    out['vib_fc'] = [max(a, b) for a, b in zip(vec, addv)] if addv else vec
    out['n_band_rows_x_cases'] = sum(1 for r in P for l in r['cfg'] if inband(l))
    out['vib_fc_worst_fwd_stop_0.005'] = round(max(max(c['forced']['0.005']['sweep'], c['forced']['0.005']['window']) for r in P if '| fwd' in r['name'] for l, c in r['cfg'].items() if inband(l)), 2)
    for sc, nm in SC:
        v = []; w = []
        for ax in AX:
            for k in KINDS:
                m = min(((c[t][ax][sc], r['name'].split(' [')[0], l.split(' f_trans')[0], '/'.join(r['group']), t) for r in G if r['kind'] == k for l, c in r['cfg'].items() if inband(l) for t in THR), key=lambda x: x[0])
                v.append(round(m[0], 2)); w.append(m)
        out[nm] = v; out[nm + '_cases'] = w
    seen = {}
    for r in P:
        if r['name'].startswith('C1d D30b+'): continue
        seen[(r['name'].split(' [')[0], tuple(r['group']), r['kind'])] = r
    rr = list(seen.values())
    out['n_freq_cases'] = len(rr)
    out['mass_kg_min_max'] = [round(min(r['mass'] for r in rr), 4), round(max(r['mass'] for r in rr), 4)]
    out['rpm_lo_min_max'] = [round(min(r['rpm_lo'] for r in rr), 1), round(max(r['rpm_lo'] for r in rr), 1)]
    out['rpm_lean_min_max'] = [round(min(r['rpm_lean'] for r in rr), 1), round(max(r['rpm_lean'] for r in rr), 1)]
    out['band_lo_hz_min_max'] = [round(min(r['band_lo'] for r in rr), 2), round(max(r['band_lo'] for r in rr), 2)]
    out['band_hi_hz_min_max'] = [round(min(r['band_hi'] for r in rr), 2), round(max(r['band_hi'] for r in rr), 2)]
    out['d185_fail_count'] = [sum(1 for r in rr if r['d185_fail']), len(rr)]
    out['d185_fail_by_kind'] = {k: [sum(1 for r in rr if r['d185_fail'] and r['kind'] == k), sum(1 for r in rr if r['kind'] == k)] for k in KINDS}
    st = [s[0] for r in rr for s in r['strong'] if r['band_lo'] <= s[0] <= r['band_hi'] and max(s[1], s[2]) >= 0.5]
    out['strong_in_band_hz_min_max'] = [round(min(st), 1), round(max(st), 1)] if st else None
    below = {k: [] for k in KINDS}; above = {k: [] for k in KINDS}
    for r in rr:
        for s in r['strong']:
            if s[0] < r['band_lo']: below[r['kind']].append(s[0])
            elif s[0] > r['band_hi']: above[r['kind']].append(s[0])
    out['strong_below_band_max_hz'] = {k: (round(max(v), 1) if v else None) for k, v in below.items()}
    out['strong_above_band_min_hz'] = {k: (round(min(v), 1) if v else None) for k, v in above.items()}
    fm = [[m[0] for m in r['first_modes'] if 10 < m[0] < 60] for r in rr]
    fl = [x for f in fm for x in f]
    out['modes_10_60_hz_min_max'] = [round(min(fl), 2), round(max(fl), 2)]
    labs = {}
    for r in P:
        for l in r['cfg']:
            if inband(l):
                key = l.split(' f_trans')[0] + ' f_trans' + l.split(' f_trans')[1].split(' f_rot')[0]
                labs.setdefault(key, []).append(float(l.split(' f_trans')[1].split()[0].split('/')[0]))
    out['band_row_trans_freq_x_range_hz'] = {k: [min(v), max(v)] for k, v in sorted(labs.items())}
    json.dump(out, open(outp, 'w'), indent=1, default=str)
    for k, v in out.items():
        if not k.endswith('_cases') and k not in ('band_row_trans_freq_x_range_hz', 'vib_fc_worst_cases'): print(k, v)
    print('worst vib cases', wor)


if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
