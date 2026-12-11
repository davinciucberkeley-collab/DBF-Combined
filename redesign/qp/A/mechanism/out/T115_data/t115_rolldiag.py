"""python -I t115_rolldiag.py : which mode limits the roll gain margin of C6 in the PETG hub bound (hi corner, nominal cell, pad nom)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t115_lib as X, t115_extra  # noqa
import numpy as np
L = X.L
name = 'C6 arms 9x7 + pack -10 mm + isolator 30 Hz zeta 0.3 at s+0.075'
cd = X.CANDS[name]
for hub in ('al6061', 'petg'):
    grp = ('nominal', hub, L.PAD_NOM)
    F, res = X.solve2('hi', *grp, cd); bi = X.base_I(grp, 'hi')
    c = L.axis_case(F, 's+0.075', 'rll') if 's+0.075' in F._idx else None
    print(hub, 'nodes', [n for n in F._idx if n.startswith('s+0.0')])
    g, lim = X.gm_node(F, 's+0.075', bi, 30.0, 1.0, 0.3, detail=True)
    print(' gm', {a: {k: round(v, 2) for k, v in g[a].items()} for a in g}); print(' limiting-mode Hz', lim)
    g0, lim0 = X.gm_node(F, 's+0.075', bi, None, 1.0, 0.1, detail=True)
    print(' no isolator gm', {a: {k: round(v, 2) for k, v in g0[a].items()} for a in g0}, lim0)
    cc = L.axis_case(F, 's+0.075', 'rll')
    print(' roll flex modes (f, g/|g_rigid|) top 8 by |g|:')
    rg = abs(cc['inv_I'])
    for ff, gg in sorted(cc['flex'], key=lambda t: -abs(t[1]))[:8]:
        j = min(range(len(res)), key=lambda i: abs(res[i][0]-ff)); e = res[j][1]
        print('   %.1f Hz  g/ginv_I %.3f  %s' % (ff, gg/rg, ', '.join('%s %.0f%%' % (k, 100*v) for k, v in sorted(e.items(), key=lambda kv: -kv[1])[:3])))
