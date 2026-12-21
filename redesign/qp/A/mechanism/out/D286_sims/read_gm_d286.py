"""T-207: minimum gain margin over all tasks / in-band cases / throttle points / axes, per frequency-scale key, from a t152_gm result file (r_rll095.json = stored, gm_d286.json = new).
python -I read_gm_d286.py <result.json> [...]   (limit >= 2.0; the stored figure 2.127 = scale 1.0 minimum of r_rll095.json, T156 / D282 report)"""
import json, sys
for f in sys.argv[1:]:
    R = json.load(open(f)); m = {}; arg = {}
    for d in R:
        for lab, thr in d['hntch'].items():
            for t, axs in thr.items():
                for ax, ks in axs.items():
                    for k, v in ks.items():
                        if v < m.get(k, 99): m[k] = v; arg[k] = (d['name'], d['group'], d['kind'], lab, t, ax)
    print(f, len(R), 'tasks'); [print('  scale', k, 'min GM %.5f' % m[k], arg[k]) for k in sorted(m)]
