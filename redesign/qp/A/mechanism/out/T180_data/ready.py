"""T-180 read-only: is each old branch safe to delete? Uncommitted work, and objects the kept branches do not hold."""
import sys, os, json, time, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..'))
sys.path.insert(0, ROOT + '/tools')
import davinci_import_a as A
import davinci_native_probe as P
A.KEY = A.load_key(); A.PID = P.PID
def call(*a):
    for k in range(5):
        time.sleep(1.5); c, o = A.call(*a)
        if c != 429: return c, o
        time.sleep(30)
    return c, o
def tree(b):
    c, t = call('tree', 'GET', f'/projects/{P.PID}/tree?branch={b}')
    objs = (t.get('objects') or t.get('tree') or t.get('nodes') or []) if isinstance(t, dict) else []
    return c, {o['id']: (o.get('type'), o.get('name')) for o in objs if isinstance(o, dict) and o.get('id')}
KEEP = ['main', 'concept-a-current', 'concept-a-native-parts', 'concept-a-materials']
OLD = {'concept-a-snapshot-fc08af93': 'concept-a-current', 'native-parts-2026-12-09': 'concept-a-native-parts', 'native-probe-2026-12-04': 'concept-a-materials',
       'concept-a-snapshot-990bce6e': None, 'concept-a-snapshot-559a54f8': None, 'concept-a-snapshot-be7a25b5': None, 'concept-a-snapshot-2aba012d': None, 'verify-a-78ecff17-8': None}
c, bl = call('branches', 'GET', f'/projects/{P.PID}/branches'); names = [b['name'] for b in bl.get('branches', [])]
kept = {}; res = {'branches': names}
for k in KEEP:
    c, kept[k] = tree(k); res[k] = {'tree_code': c, 'n': len(kept[k])}
allkept = {}
for k in KEEP: allkept.update(kept[k])
keptnames = collections.Counter((t, n) for t, n in allkept.values())
for b, twin in OLD.items():
    c1, ch = call('changes', 'GET', f'/projects/{P.PID}/branches/{b}/changes'); c2, t = tree(b)
    only = {i: v for i, v in t.items() if i not in allkept}
    only_by_name = {i: v for i, v in only.items() if (v[0], v[1]) not in keptnames}
    res[b] = {'codes': [c1, c2], 'n': len(t), 'hasChanges': ch.get('hasChanges') if isinstance(ch, dict) else None,
              'open_changes': ch.get('totalObjectChanges') if isinstance(ch, dict) else None, 'committedHash': (ch.get('committedHash') or '')[:8] if isinstance(ch, dict) else None,
              'twin': twin, 'same_as_twin': (t == kept[twin]) if twin else None,
              'ids_not_in_kept': len(only), 'types_not_in_kept': dict(collections.Counter(v[0] for v in only.values())),
              'not_in_kept_by_type_and_name': len(only_by_name), 'by_name_types': dict(collections.Counter(v[0] for v in only_by_name.values())),
              'by_name_examples': [list(v) for v in list(only_by_name.values())[:8]]}
json.dump(res, open(os.path.join(os.path.dirname(__file__), 'ready.json'), 'w', encoding='utf-8'), indent=1)
for b in OLD: print(b, json.dumps(res[b])[:700])
print({k: res[k] for k in KEEP})
