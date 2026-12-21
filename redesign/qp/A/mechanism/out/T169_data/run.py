import sys, json, time, os, urllib.request, urllib.error
sys.dont_write_bytecode = True
sys.path.insert(0, 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/tools')
import davinci_native_probe as P, davinci_import_a as A
# usage: run.py <in.json> <out.json> [key ...]   (T-169: <=40 POSTs in total across all runs, count kept in posts.txt)
A.KEY = A.load_key()
src, out = sys.argv[1], sys.argv[2]
keys = sys.argv[3:]
HERE = os.path.dirname(os.path.abspath(__file__)); CNT = HERE + '/posts.txt'
used = int(open(CNT).read()) if os.path.exists(CNT) else 0
cands = json.load(open(src))
if keys: cands = {k: v for k, v in cands.items() if k in keys}
rec = {'usage_before': A.usage(), 'build': []}
s = P.session(); sid = s.get('sessionId') or s.get('id'); dp = s['dataPlane']
url = dp['url'].rstrip('/') + '/api/v1/hardware/build'
gid = A.oid('native-probe/r6/rect'); stop = False

def post(srcs):
    global used
    body = {'objectId': gid, 'source': srcs, 'preview': True, 'includeMassProperties': True}
    if dp.get('projectKey'): body['projectId'] = dp['projectKey']
    if dp.get('ownerId'): body['ownerLicenseKey'] = dp['ownerId']
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST', headers={'Authorization': 'Bearer ' + dp['token'], 'Content-Type': 'application/json', 'Accept': 'application/json'})
    used += 1; open(CNT, 'w').write(str(used))
    try:
        with urllib.request.urlopen(req, timeout=300) as r: return r.status, r.read().decode()
    except urllib.error.HTTPError as e: return e.code, e.read().decode(errors='replace')

try:
    for k, srcs in cands.items():
        if used >= 40: print('POST cap reached'); break
        c, o = post(srcs)
        if c == 429:
            print(k, '429, wait 60 s'); time.sleep(60)
            if used >= 40: break
            c, o = post(srcs)
        rec['build'].append({'key': k, 'code': srcs, 'http': c, 'result': o})
        if c != 200:
            try: print(k, c, json.loads(o)['error']['message'][:260])
            except Exception: print(k, c, o[:200])
        else: print(k, c, 'ok')
        if c >= 500 and 'CAD_' not in o:
            print('STOP: non-CAD 5xx, no retry'); stop = True; break
        time.sleep(2)
finally:
    A.call('close', 'DELETE', f"/projects/{P.PID}/sessions/{sid}")
rec['usage_after'] = A.usage()
print('usage', rec['usage_before'], '->', rec['usage_after'], 'posts used', used)
json.dump(rec, open(out, 'w'), indent=1)
