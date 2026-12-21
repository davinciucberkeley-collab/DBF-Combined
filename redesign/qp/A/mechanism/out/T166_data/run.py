import sys, json, time
ROOT = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined'
sys.path.insert(0, ROOT + '/tools')
import davinci_import_a as A
import davinci_native_probe as P
D = ROOT + '/redesign/qp/A/mechanism/out/T166_data/'
A.KEY = A.load_key(); A.PID = P.PID
stopped = False
def get(name, path):
    c, o = A.call(name, 'GET', path)   # GET only
    if c == 429:
        time.sleep(60); c, o = A.call(name + ' retry', 'GET', path)
    time.sleep(1)
    return c, o
c, u0 = get('usage0', '/usage')
out = {'usage_before': u0}
B1 = 'native-probe-2026-12-04'; B2 = 'native-parts-2026-12-09'
c, m = get('material', f"/projects/{P.PID}/objects/4395d28c-be50-5fbf-aeec-9d76eb608e0f?branch={B1}")
json.dump({'http': c, 'obj': m}, open(D + 'material.json', 'w'), indent=1)
c, g = get('plug', f"/projects/{P.PID}/objects/440ec1d6-db49-5431-9893-4a0298ebad2b?branch={B1}")
json.dump({'http': c, 'obj': g}, open(D + 'plug.json', 'w'), indent=1)
ids = json.load(open(ROOT + '/redesign/qp/A/mechanism/out/T164_data/t164_ids.json'))['parts']
parts = {}
for k, i in ids.items():
    c, o = get(k, f"/projects/{P.PID}/objects/{i}?branch={B2}")
    parts[k] = {'id': i, 'http': c, 'obj': o}
    if c >= 500:
        print('5xx, stop'); break
json.dump(parts, open(D + 'parts_raw.json', 'w'), indent=1)
c, u1 = get('usage1', '/usage')
out['usage_after'] = u1
json.dump(out, open(D + 'usage.json', 'w'), indent=1)
