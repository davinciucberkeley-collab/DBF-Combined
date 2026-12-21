"""T-180: DaVinci has no branch rename. Commit the two native branches, create clearly named copies, compare.
Token from the git-ignored .env via tools/davinci_import_a.load_key(); never printed. Never writes main. No agent calls. Deletes nothing."""
import sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..'))
sys.path.insert(0, ROOT + '/tools')
import davinci_import_a as A
import davinci_native_probe as P
A.KEY = A.load_key(); A.PID = P.PID
PAIRS = [('concept-a-snapshot-fc08af93', 'concept-a-current'), ('native-parts-2026-12-09', 'concept-a-native-parts'), ('native-probe-2026-12-04', 'concept-a-materials')]
MSG = {'native-parts-2026-12-09': 'Commit open work before the copy to concept-a-native-parts (T-180)', 'native-probe-2026-12-04': 'Commit open work before the copy to concept-a-materials (T-180)'}
out = {}
def tree(b):
    c, t = A.call('tree', 'GET', f'/projects/{P.PID}/tree?branch={b}')
    objs = (t.get('objects') or t.get('tree') or t.get('nodes') or []) if isinstance(t, dict) else []
    return c, {o['id']: (o.get('type'), o.get('name')) for o in objs if isinstance(o, dict) and o.get('id')}
def usage():
    c, u = A.call('usage', 'GET', '/usage'); return c, u
step = sys.argv[1]
if step == 'before':
    out['usage'] = usage()
    for s, _ in PAIRS:
        c, ch = A.call('changes', 'GET', f'/projects/{P.PID}/branches/{s}/changes'); c2, t = tree(s)
        out[s] = {'changes': ch, 'tree_code': c2, 'tree_n': len(t), 'tree': t}
if step == 'commit':
    for s, m in MSG.items():
        c, o = A.call('commit', 'POST', f'/projects/{P.PID}/branches/{s}/commits', {'message': m})
        c2, ch = A.call('changes', 'GET', f'/projects/{P.PID}/branches/{s}/changes')
        out[s] = {'commit_code': c, 'commit': o, 'changes_after': ch}
if step == 'copy':
    c, bl = A.call('branches', 'GET', f'/projects/{P.PID}/branches'); have = [b['name'] for b in bl.get('branches', [])]
    for s, d in PAIRS:
        assert d != 'main' and s in have
        if d in have: out[d] = {'skipped': 'exists'}; continue
        c, o = A.call('create_branch', 'POST', f'/projects/{P.PID}/branches', {'name': d, 'sourceBranch': s})
        out[d] = {'code': c, 'resp': o}
if step == 'check':
    for s, d in PAIRS:
        c1, ts = tree(s); c2, td = tree(d)
        c3, ch = A.call('changes', 'GET', f'/projects/{P.PID}/branches/{d}/changes')
        out[d] = {'src': s, 'codes': [c1, c2], 'n_src': len(ts), 'n_dst': len(td), 'same_ids': set(ts) == set(td), 'same_type_name': ts == td,
                  'only_src': sorted(set(ts) - set(td))[:10], 'only_dst': sorted(set(td) - set(ts))[:10], 'dst_changes': ch}
    c, bl = A.call('branches', 'GET', f'/projects/{P.PID}/branches'); out['branches'] = [b['name'] for b in bl.get('branches', [])]
    out['usage'] = usage()
json.dump(out, open(os.path.join(os.path.dirname(__file__), f'{step}.json'), 'w', encoding='utf-8'), indent=1, default=str)
small = {k: ({kk: vv for kk, vv in v.items() if kk != 'tree'} if isinstance(v, dict) else v) for k, v in out.items()}
print(json.dumps(small, default=str)[:3000])
