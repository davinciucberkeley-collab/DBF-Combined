"""T-180 content check (read-only): every object of the two native branches read on source and copy, compared as JSON."""
import sys, os, json, hashlib, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..'))
sys.path.insert(0, ROOT + '/tools')
import davinci_import_a as A
import davinci_native_probe as P
A.KEY = A.load_key(); A.PID = P.PID
before = json.load(open(os.path.join(os.path.dirname(__file__), 'before.json'), encoding='utf-8'))
res = {}
def get(i, b):
    for k in range(6):
        time.sleep(1.2)
        c, o = A.call('o', 'GET', f'/projects/{P.PID}/objects/{i}?branch={b}')
        if c != 429: return c, o
        time.sleep(20)
    return c, o
def h(o): return hashlib.sha256(json.dumps(o, sort_keys=True).encode()).hexdigest()[:12]
for s, d in (('native-parts-2026-12-09', 'concept-a-native-parts'), ('native-probe-2026-12-04', 'concept-a-materials')):
    ids = list(before[s]['tree']); diff = []; dens = []; vols = 0
    for i in ids:
        c1, a = get(i, s)
        c2, b = get(i, d)
        if c1 != 200 or c2 != 200 or h(a) != h(b): diff.append((i, c1, c2))
        t = json.dumps(b)
        if '"density"' in t: dens.append((i, (b.get('object', b).get('physicalProperties') or {}).get('density')))
        if 'resolvedValues' in t and '"volume"' in t: vols += 1
    res[d] = {'objects': len(ids), 'different': diff, 'density': dens, 'with_resolved_volume': vols,
              'modified_before': before[s]['changes']['modified'], 'modified_all_identical': not [x for x in diff if x[0] in before[s]['changes']['modified']]}
json.dump(res, open(os.path.join(os.path.dirname(__file__), 'content.json'), 'w', encoding='utf-8'), indent=1)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'modified_before'} for k, v in res.items()})[:1500])
