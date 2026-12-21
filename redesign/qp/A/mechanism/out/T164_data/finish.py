import sys, os, json, time
ROOT = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined'
sys.path.insert(0, ROOT + '/tools')
import davinci_import_a as A
import davinci_native_probe as P
D = ROOT + '/redesign/qp/A/mechanism/out/T164_data/'
BR = 'native-parts-2026-12-09'
A.KEY = A.load_key(); A.PID = P.PID; A.BRANCH = BR
res = json.load(open(D + 't164_results.json'))
rb = json.load(open(D + 't164_readback.json'))


def retry(name, method, path, body=None):
    for _ in range(6):
        c, o = A.call(name, method, path, body)
        if c != 429:
            return c, o
        time.sleep(45)
    return c, o


for pid, r in res['parts'].items():
    if pid in rb and rb[pid]['http'] == 200:
        continue
    c, o = retry('get ' + pid, 'GET', f"/projects/{P.PID}/objects/{r['id']}?branch={BR}")
    rb[pid] = {'http': c, 'obj': o}
    time.sleep(1)
json.dump(rb, open(D + 't164_readback.json', 'w'), indent=1)
if res.get('commit', {}).get('http') not in (200, 201):
    c, o = retry('commit', 'POST', f'/projects/{P.PID}/branches/{BR}/commits',
                 {'message': 'Native CAD Language parts, validated against the repo CAD (T-158, T-161)'})
    res['commit'] = {'http': c, 'resp': o}
c, u = retry('usage', 'GET', '/usage')
t = u.get('totals', {}) if isinstance(u, dict) else {}
res['usage_after'] = {'usd': t.get('amountUsd'), 'events': t.get('eventCount'), 'asOf': u.get('asOf') if isinstance(u, dict) else None, 'http': c}
json.dump(res, open(D + 't164_results.json', 'w'), indent=1)
json.dump({'branch': BR, 'folder': res['folder']['id'], 'parts': {k: v['id'] for k, v in res['parts'].items()}},
          open(D + 't164_ids.json', 'w'), indent=1)
