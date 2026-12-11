"""python -I t115_diag.py <candidate name> <cell> <hub> <pad-name-prefix> <kind> : strong modes (cx or cy >= 0.5, 60-400 Hz) with energy groups and pack / hub participation."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t115_lib as X, t115_extra  # noqa
import numpy as np
L = X.L
def find_pad(pfx): return [p for p in L.PAD_NAMES if p.startswith(pfx)][0]
def diag(name, cell, hub, pad, kind, lo=60, hi=400, fmin_all=False):
    cd = dict(X.CANDS[name]) if name in X.CANDS else dict(X.EXTRA[name])
    F, res = L.solve(kind, cell, hub, pad, cd, nmodes=400)
    rp = X.rpms(X.M0); bi = X.base_I((cell, hub, pad), kind); mass = X.M0 + X.mass_fe(F) - bi['mass']; rp = X.rpms(mass)
    print(name, cell, hub, pad, kind, 'mass %.3f band %.1f-%.1f' % (mass, rp['band_lo'], rp['band_hi']))
    idx = F._idx; pk = 'pk' if 'pk' in idx else ('pack' if 'pack' in idx else None)
    for f, e, v, cx, cy in res:
        if not (lo <= f <= hi): continue
        if not (cx >= 0.5 or cy >= 0.5 or fmin_all): continue
        top = sorted(e.items(), key=lambda kv: -kv[1])[:4]
        pm = np.linalg.norm([v[6*idx[pk]+q] for q in range(3)]) if pk else 0.0
        hm = np.linalg.norm([v[6*idx['hub']+q] for q in range(3)])
        hr = np.linalg.norm([v[6*idx['hub']+3+q] for q in range(3)])
        print('  %.1f Hz %s cx %.2f cy %.2f | %s | pack %.2f hub %.2f hubrot %.2f' % (f, '*' if rp['band_lo'] <= f <= rp['band_hi'] else ' ', cx, cy, ', '.join('%s %.0f%%' % (g, 100*x) for g, x in top), pm, hm, hr))
    return F, res
if __name__ == '__main__':
    name, cell, hub, pfx, kind = sys.argv[1:6]
    diag(name, cell, hub, find_pad(pfx), kind)
