"""Builds t151d_subset.json from the stored worst cases of T145_data/t145d_095.json (27 GM minima + 6 vib_fc worst cases).
Rule: for each worst case (name, group, kind): (a) that name x that group x all 3 kinds, (b) all 6 names x that group x that kind.
python -I t151d_subset.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('A_FC_SOFT', '0'); os.environ.setdefault('T135_BW', '30')
sys.path.insert(0, HERE); import t151d_run as R
d = json.load(open(os.path.join(HERE, '..', 'T145_data', 't145d_095.json')))
KINDS = ('kd', 'nom', 'hi'); full = {n.split(' [')[0]: n for n in R.NAMES}
worst = []
for k in ('gm_nominal_cases', 'gm_shifted_cases', 'gm_shifted_up_cases'):
    for i, c in enumerate(d[k]): worst.append((c[1], c[3], KINDS[i % 3]))
for i, c in enumerate(d['vib_fc_worst_cases']): worst.append((c[1], c[3], KINDS[(i // 2) % 3]))
grp = {'/'.join(g): g for g in R.L.GROUPS}
keep = set()
for nm, g, kd in worst:
    gg = tuple(grp[g])
    for k in KINDS: keep.add((full[nm], gg, k))
    for n in R.NAMES: keep.add((n, gg, kd))
out = sorted([list(t[:1]) + [list(t[1])] + [t[2]] for t in keep], key=str)
json.dump(out, open(os.path.join(HERE, 't151d_subset.json'), 'w'), indent=0); print(len(worst), 'worst entries ->', len(out), 'tasks (of 432)')
