"""compare repro.json with ../T115_data/fin13.json case by case (first cfg = zeta 0.40 nominal mount, plus all cfgs)"""
import json, sys
f13 = json.load(open('../T115_data/fin13.json')); rp = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'repro.json'))
key = lambda o: (tuple(o['group']), o['kind'])
ref = {key(o): o for o in f13}
for o in rp:
    r = ref[key(o)]
    for lab in o['cfg']:
        a, b = o['cfg'][lab], r['cfg'][lab]
        s = ' '.join('%s sw %.2f/%.2f win %.2f/%.2f' % (z, a['forced'][z]['sweep'], b['forced'][z]['sweep'], a['forced'][z]['window'], b['forced'][z]['window']) for z in ('0.01', '0.005'))
        g = ' '.join('%s %.2f/%.2f' % (ax, min(a['gm'][ax].values()), min(b['gm'][ax].values())) for ax in ('pit', 'rll', 'yaw'))
        print('%-28s | %s %s %s | mass %.4f/%.4f | %s | GM %s' % (o['name'][:28], o['group'][0], o['group'][1], o['group'][2][:12] + ' ' + o['kind'], o['mass'], r['mass'], s, g))
