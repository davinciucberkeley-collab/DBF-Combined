"""python -I mk_t123.py <out.txt> <json> [<json> ...]: per candidate (name) and mount cfg: 72-case table (as mk_table13.py), gen_params vectors
(vib_fc_ms2 order kd 1 % / kd 0.5 % / nom 1 % / nom 0.5 % / hi 1 % / hi 0.5 %, max of sweep and window over the cases of that kind;
gm_* order pit / rll / yaw x kd / nom / hi, min over the cases at mode scale 1.0 / 0.8 / 1.2) for the first cfg (zeta 0.40), D-185 (a) info."""
import json, sys
out = sys.argv[1]; rows = []
for fn in sys.argv[2:]:
    rows += json.load(open(fn))
names = list(dict.fromkeys(o['name'] for o in rows))
L = []
for nm in names:
    r = [o for o in rows if o['name'] == nm]
    L += ['', '## %s  (%s, %d cases)' % (nm, ', '.join(sorted(set(sys.argv[2:]))), len(r)),
          '| config | cases | mass kg | GM pit | GM rll | GM yaw | FC window 1 / 0.5 % | FC sweep 1 / 0.5 % | worst sweep case (0.5 %) | PASS (GM >= 2.0, window and sweep <= 30) |', '|---|---|---|---|---|---|---|---|---|---|']
    for lab in r[0]['cfg']:
        gm = {ax: min(min(o['cfg'][lab]['gm'][ax].values()) for o in r) for ax in ('pit', 'rll', 'yaw')}
        w = [max(o['cfg'][lab]['forced'][z]['window'] for o in r) for z in ('0.01', '0.005')]
        s = [max(o['cfg'][lab]['forced'][z]['sweep'] for o in r) for z in ('0.01', '0.005')]
        ws = max(r, key=lambda o: o['cfg'][lab]['forced']['0.005']['sweep'])
        ok = min(gm.values()) >= 2.0 and max(w + s) <= 30
        L.append('| %s | %d | %.3f | %.2f | %.2f | %.2f | %.2f / %.2f | %.2f / %.2f | %s %s at %.0f rpm | %s |' % (lab, len(r), max(o['mass'] for o in r), gm['pit'], gm['rll'], gm['yaw'], w[0], w[1], s[0], s[1], ws['group'], ws['kind'], ws['cfg'][lab]['forced']['0.005']['rpm'], 'YES' if ok else 'no'))
        for ax in ('pit', 'rll', 'yaw'):
            wo = min(((v, o['group'], o['kind'], sc) for o in r for sc, v in o['cfg'][lab]['gm'][ax].items()), key=lambda t: t[0])
            L.append('|  worst GM %s | %.2f at group %s kind %s scale %s | | | | | | | | |' % (ax, *wo))
    lab = list(r[0]['cfg'])[0]
    vf = [round(max(max(o['cfg'][lab]['forced'][z]['sweep'], o['cfg'][lab]['forced'][z]['window']) for o in r if o['kind'] == k), 2) for k in ('kd', 'nom', 'hi') for z in ('0.01', '0.005')]
    gv = {sc: [round(min(o['cfg'][lab]['gm'][ax][sc] for o in r if o['kind'] == k), 2) for ax in ('pit', 'rll', 'yaw') for k in ('kd', 'nom', 'hi')] for sc in ('1.0', '0.8', '1.2')}
    L += ['', 'params (cfg %s): vib_fc_ms2 %s; gm_nominal %s; gm_shifted %s; gm_shifted_up %s' % (lab, vf, gv['1.0'], gv['0.8'], gv['1.2']),
          'D-185 (a) info: %d of %d cases flag a strong mode (cx or cy >= 0.5, 60-400 Hz) in the band; band %.1f-%.1f Hz; old fixed band 94-321 Hz: %d of %d' % (
              sum(o['d185_fail'] for o in r), len(r), min(o['band_lo'] for o in r), max(o['band_hi'] for o in r), sum(o['d185_fail_old_band'] for o in r), len(r))]
open(out, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
