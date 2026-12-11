import json, sys
r = json.load(open('fin12d.json'))
labs = list(r[0]['cfg'])
L = ['| config | cases | mass kg | GM pit | GM rll | GM yaw | FC window 1 / 0.5 % | FC sweep 1 / 0.5 % | PASS (GM >= 2.0, window and sweep <= 30) |', '|---|---|---|---|---|---|---|---|---|']
for lab in labs:
    gm = {ax: min(min(o['cfg'][lab]['gm'][ax].values()) for o in r) for ax in ('pit', 'rll', 'yaw')}
    # per scale
    w = [max(o['cfg'][lab]['forced'][z]['window'] for o in r) for z in ('0.01', '0.005')]
    s = [max(o['cfg'][lab]['forced'][z]['sweep'] for o in r) for z in ('0.01', '0.005')]
    ok = min(gm.values()) >= 2.0 and max(w + s) <= 30
    L.append('| %s | %d | %.3f | %.2f | %.2f | %.2f | %.1f / %.1f | %.1f / %.1f | %s |' % (lab, len(r), max(o['mass'] for o in r), gm['pit'], gm['rll'], gm['yaw'], w[0], w[1], s[0], s[1], 'YES' if ok else 'no'))
    # which scale / case gives min pitch
    for ax in ('pit', 'rll', 'yaw'):
        worst = min(((v, o['group'], o['kind'], sc) for o in r for sc, v in o['cfg'][lab]['gm'][ax].items()), key=lambda t: t[0])
        L.append('|  worst %s | %.2f at group %s kind %s scale %s | | | | | | | |' % (ax, *worst))
open('fin12d_table.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
