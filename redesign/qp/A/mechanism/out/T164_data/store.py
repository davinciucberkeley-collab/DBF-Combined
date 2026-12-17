import sys, os, json, math
ROOT = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined'
sys.path.insert(0, ROOT + '/tools')
import davinci_import_a as A
import davinci_native_probe as P
OUT = ROOT + '/redesign/qp/A/mechanism/out/'
D = OUT + 'T164_data/'
BR = 'native-parts-2026-12-09'
FOLDER_NAME = 'Native parts (concept A, validated 2026-12-08)'
COMMIT_MSG = 'Native CAD Language parts, validated against the repo CAD (T-158, T-161)'
A.KEY = A.load_key(); A.PID = P.PID; A.BRANCH = BR
T154, T158, T161 = OUT + 'T154_data/native/', OUT + 'T158_data/native/', OUT + 'T161_data/native/'


def tube(od, i, L):
    return math.pi / 4 * (od * od - i * i) * L


cmp158 = {}
for r in json.load(open(OUT + 'T158_data/cmp_b1.json')):
    cmp158[r[0]] = r[2]
for r in json.load(open(OUT + 'T158_data/cmp_b2.json')):
    cmp158[r['part'].replace('_hole', '')] = r['V']
cmp161 = {r['part']: r['V'] for r in json.load(open(OUT + 'T161_data/cmp.json'))}
parts = [
    ('WNG-002', 'wing spar tube', T154 + 'WNG-002_spar.cadl.txt', tube(12, 10, 950)),
    ('CGE-002-A', 'arm tube', T154 + 'CGE-002_arm_tube.cadl.txt', tube(10, 8, 552.52)),
    ('CGE-002-B', 'arm tube', T154 + 'CGE-002_arm_tube.cadl.txt', tube(10, 8, 552.52)),
    ('FIN-001-L', 'fin tube', T154 + 'FIN-001_fin_tube.cadl.txt', tube(16, 14, 387.4)),
    ('FIN-001-R', 'fin tube', T154 + 'FIN-001_fin_tube.cadl.txt', tube(16, 14, 387.4)),
]
names158 = {'WNG-003-C': 'centre plug', 'WNG-004-R': 'plug', 'WNG-004-L': 'plug', 'WNG-005-R': 'plug', 'WNG-005-L': 'plug',
            'FIN-002-R': 'fin part', 'FIN-002-L': 'fin part', 'CGE-010-C': 'small plug', 'CGE-010-LL': 'small plug',
            'CGE-005-R': 'part', 'CGE-005-L': 'part', 'CGE-009-LL': 'doubler (taper, exit hole)',
            'CGE-009-UR': 'doubler (taper, exit hole)', 'CGE-010-LR': 'small plug', 'CGE-010-UL': 'small plug',
            'CGE-010-UR': 'small plug', 'CGE-004': 'tube part', 'GER-002-UR': 'gear part', 'GER-002-UL': 'gear part',
            'GER-002-LR': 'gear part', 'GER-002-LL': 'gear part', 'WNG-009-R': 'part', 'WNG-009-L': 'part',
            'WNG-010-R': 'part', 'WNG-010-L': 'part', 'WNG-015-R': 'tip rib', 'WNG-015-L': 'tip rib', 'WNG-016': 'rib'}
for k, n in names158.items():
    f = T158 + k + ('_with_hole' if k.startswith('CGE-009') else '') + '.cadl.txt'
    parts.append((k, n, f, cmp158.get(k)))
for k, n in (('FIN-006-R', 'fin fitting'), ('FIN-006-L', 'fin fitting'), ('FIN-010-R', 'fin fitting'),
             ('FIN-010-L', 'fin fitting'), ('WNG-013-R', 'centre bulkhead'), ('WNG-013-L', 'centre bulkhead')):
    parts.append((k, n, T161 + k + '.cadl.txt', cmp161.get(k)))

RES = D + 't164_results.json'
res = json.load(open(RES)) if os.path.exists(RES) else {'parts': {}}


def save():
    json.dump(res, open(RES, 'w'), indent=1)


fid = A.oid('t164/folder')
bad = 0


def post_obj(name, oid_, obj):
    global bad
    c, o = A.call(name, 'POST', f'/projects/{P.PID}/objects?branch={BR}', {'objects': {oid_: obj}})
    genuine = c >= 500 and 'CAD_' not in json.dumps(o)
    bad = bad + 1 if genuine else 0
    if bad >= 3:
        res['stopped'] = f'third consecutive 5xx at {name}'
        save()
        print('STOP', name)
        sys.exit(2)
    return c, o


if 'usage_before' not in res:
    res['usage_before'] = A.usage()
    save()
c, bl = A.call('branches', 'GET', f'/projects/{P.PID}/branches')
if BR not in [b['name'] for b in bl.get('branches', [])]:
    c, o = A.call('create_branch', 'POST', f'/projects/{P.PID}/branches', {'name': BR, 'sourceBranch': 'main'})
    res['create_branch'] = {'http': c, 'resp': o}
    save()
    if c not in (200, 201):
        print('branch creation failed; stop')
        sys.exit(3)
if 'folder' not in res or res['folder']['http'] != 201:
    c, o = post_obj('folder', fid, dict(type='package', parent=A.MODEL, name=FOLDER_NAME,
                    documentation='Validated native CAD Language parts, T-158 / T-161. Source: github.com/davinciucberkeley-collab/DBF-Combined'))
    res['folder'] = {'id': fid, 'http': c, 'resp': o}
    save()
    if c != 201:
        print('folder failed', c)
        sys.exit(4)
for pid, short, path, vol in parts:
    if pid in res['parts'] and res['parts'][pid]['http'] == 201:
        continue
    src = open(path, encoding='utf-8').read()
    oid_ = A.oid('t164/' + pid)
    c, o = post_obj(pid, oid_, dict(type='geometry', parent=fid, name=f'{pid} {short}', kind='code', data=src))
    res['parts'][pid] = {'id': oid_, 'name': f'{pid} {short}', 'src': os.path.relpath(path, ROOT).replace('\\', '/'),
                         'http': c, 'expected_V_mm3': vol, 'resp': o if c != 201 else None}
    save()
rb = {}
for pid, r in res['parts'].items():
    if r['http'] != 201:
        continue
    c, o = A.call('get ' + pid, 'GET', f"/projects/{P.PID}/objects/{r['id']}?branch={BR}")
    rb[pid] = {'http': c, 'obj': o}
json.dump(rb, open(D + 't164_readback.json', 'w'), indent=1)
res['readback_done'] = True
save()
c, o = A.call('commit', 'POST', f'/projects/{P.PID}/branches/{BR}/commits', {'message': COMMIT_MSG})
res['commit'] = {'http': c, 'resp': o}
save()
res['usage_after'] = A.usage()
save()
json.dump({'branch': BR, 'folder': fid, 'parts': {k: v['id'] for k, v in res['parts'].items()}},
          open(D + 't164_ids.json', 'w'), indent=1)
