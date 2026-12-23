"""check_build_guide_stock.py - BUILD-GUIDE-A.md tube stock vs CAD (wing.py / common.py) and BOM-A.csv (T-123b, audit C2).
    python -I redesign/qp/A/check_build_guide_stock.py      (exit 1 on any mismatch)
    An optional argument names another guide file to check."""
import csv, math, os, re, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'cad'))
import a_model as m                                  # CAD constants (wing.py, common.py)
from amodel.common import tube_g                     # CF density 1600 kg/m3 used by the CAD
BOM = {r['id']: r for r in csv.DictReader(open(os.path.join(HERE, 'BOM-A.csv'), encoding='utf-8'))}
G = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'BUILD-GUIDE-A.md'), encoding='utf-8').read().split('\n')
sz = lambda o, i: '%dx%d' % (round(o * 1e3), round(i * 1e3))
EXP = {'Arm tubes': sz(m.ARM_OD, m.ARM_ID), 'Doublers': sz(2 * m.DBL_RO, m.ARM_OD),
       'V struts': sz(m.STRUT_OD, m.STRUT_ID), 'Fin ribs': sz(m.RIB_OD, m.RIB_ID)}
def stock(s):
    return [i for i, r in BOM.items() if 'tube %s mm' % s in r['item'] and int(r['qty']) > 0]
err = []
EID = {}
for k, s in EXP.items():
    ids = stock(s)
    if not ids:
        err.append('%s: no BOM row with qty > 0 for tube %s' % (k, s))
    EID[k] = ids[0] if ids else '?'
arm_g = tube_g(2 * m.R_M, m.ARM_OD, m.ARM_ID)
ALLSZ = re.compile(r'\b\d{1,2}x\d{1,2}(?:\.\d)?\b')
KEY = {'Arm tube': 'Arm tubes', 'CGE-002': 'Arm tubes', 'Doubler': 'Doublers', 'CGE-009': 'Doublers',
       'V strut': 'V struts', 'CGE-005': 'V struts', 'Fin rib': 'Fin ribs', 'FIN-002': 'Fin ribs'}
for n, ln in enumerate(G, 1):
    for w, k in KEY.items():                                      # (a) size and BOM id beside each tube part
        if ln.lstrip('|- ').startswith(w) or ('`%s' % w) in ln.split('|')[1:2].__str__():
            for t in ALLSZ.findall(ln):
                if t != EXP[k] and t not in ('16x14',):
                    err.append('L%d (a) %s names %s, CAD %s: %s' % (n, k, t, EXP[k], ln[:90]))
            for b in re.findall(r'\|\s*(R\d\d)\b', ln):
                if b != EID[k] and ln.count('|') > 4:
                    err.append('L%d (a) %s names %s, BOM %s: %s' % (n, k, b, EID[k], ln[:90]))
    for w, t in re.findall(r'(Fin rib tube|V strut|Arm tube [AB]?|Doubler) (\d+x\d+(?:\.\d)?)', ln):
        if t != EXP[KEY[w.strip()]]:
            err.append('L%d (a) %s names %s, CAD %s' % (n, w, t, EXP[KEY[w.strip()]]))
    for b, t in re.findall(r'(R\d\d) \(?(\d+x\d+(?:\.\d)?)', ln):
        if b in BOM and ('tube ' + t + ' mm') not in BOM[b]['item'] and ' tube' in BOM[b]['item']:
            err.append('L%d (a) %s %s does not match the BOM item' % (n, b, t))
    for b, r in BOM.items():                                      # (b) qty 0 ids are not stock
        if int(r['qty']) == 0 and re.search(r'\b%s\b' % b, ln) and r['subsystem'] == 'airframe':
            err.append('L%d (b) %s has BOM qty 0 but is named: %s' % (n, b, ln[:90]))
    for b, s, q in re.findall(r'\b(R\d\d) \((\d+x\d+) x (\d+)\)', ln):    # (c) quantities
        if b in BOM and int(q) != int(BOM[b]['qty']):
            err.append('L%d (c) %s x %s vs BOM qty %s' % (n, b, q, BOM[b]['qty']))
    for b, q in re.findall(r'\b(R\d\d), (\d+) tubes in all', ln):
        if b in BOM and int(q) != int(BOM[b]['qty']):
            err.append('L%d (c) %s %s tubes vs BOM qty %s' % (n, b, q, BOM[b]['qty']))
    for q, b in re.findall(r'(\d+) x \d+x\d+ tubes of BOM (R\d\d)', ln):
        if b in BOM and int(q) != int(BOM[b]['qty']):
            err.append('L%d (c) %s x %s vs BOM qty %s' % (n, b, q, BOM[b]['qty']))
    for g in re.findall(r'(\d+\.\d) g each, CALC', ln) + re.findall(r'Arm tubes[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| ([\d.]+) g each', ln):
        if abs(float(g) - arm_g) > 0.5:
            err.append('L%d (d) arm mass %s g vs %.2f g computed' % (n, g, arm_g))
    for g in re.findall(r'Weigh the two arm tubes: ([\d.]+) g', ln):
        if abs(float(g) - 2 * arm_g) > 1.0:
            err.append('L%d (d) arm pair %s g vs %.2f g computed' % (n, g, 2 * arm_g))
# (e) tube cut list: the spar is cut to B; every piece and each BOM tube line's total fit the stock bought
used, spar, on = {}, [], False
for n, ln in enumerate(G, 1):
    if ln.startswith('#'):
        on = ln.startswith('### Tube cut list')
    c = [x.strip() for x in ln.split('|')]
    b = re.search(r'\b(R\d\d)\b', c[2]) if on and len(c) > 5 else None
    if not b:
        continue
    b = b.group(1)
    r = BOM.get(b)
    s_ = re.search(r'(\d+(?:\.\d+)?) m\b', r['item']) if r else None
    if not s_:
        err.append('L%d (e) %s: no BOM row with a stock length in m' % (n, b))
        continue
    stock_mm = float(s_.group(1)) * 1e3
    lens = [max(float(v) for v in x.split('-')) for x in c[3].split('/')]
    qtys = [int(x) for x in c[4].split('+')]
    if len(lens) != len(qtys) or max(lens) > stock_mm:
        err.append('L%d (e) %s: lengths %s / qty %s do not fit %.0f mm stock' % (n, b, c[3], c[4], stock_mm))
    used[b] = used.get(b, 0.0) + sum(l * q for l, q in zip(lens, qtys))
    if c[1].startswith('Spar'):
        spar.append((n, lens[0]))
if not spar:
    err.append('(e) no spar row in the tube cut list')
for n, l in spar:
    if abs(l - m.B * 1e3) > 0.5:
        err.append('L%d (e) spar cut %.1f mm, CAD B %.1f mm' % (n, l, m.B * 1e3))
for b, t in used.items():
    have = int(BOM[b]['qty']) * float(re.search(r'(\d+(?:\.\d+)?) m\b', BOM[b]['item']).group(1)) * 1e3
    if t > have:
        err.append('(e) %s: cuts total %.1f mm, stock %s x = %.0f mm' % (b, t, BOM[b]['qty'], have))
print('\n'.join(err) if err else 'PASS: stock %s, arm %.2f g' % (EXP, arm_g))
sys.exit(1 if err else 0)
