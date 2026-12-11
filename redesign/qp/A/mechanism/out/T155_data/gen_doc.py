"""Generate docs/integration/davinci-native-classification.md (T-155). Run from the repo root: python -I redesign/qp/A/mechanism/out/T155_data/gen_doc.py"""
import os
import json
import collections

ROOT = os.getcwd()
PARTS = os.path.join(ROOT, 'redesign/qp/A/cad/step/parts')
reg = json.load(open(os.path.join(ROOT, 'redesign/qp/A/mechanism/out/T155_data/parts_registry.json')))
step_ids = sorted(f[:-5] for f in os.listdir(PARTS) if f.endswith('.step'))
W, E_, P_, K = 'wing.py', 'electrical.py', 'propulsion.py', 'redesign/fusion/k09kit.py'
A = 'redesign/qp/A/cad/amodel/'


def s(f, l):
    return (K + ':%s' % l) if f == K else '%s%s:%s' % (A, f, l)


rows = {}


def add(ids, name, shape, verdict, limit, src, tags=(), mb=None):
    for i in ids:
        rows[i] = dict(id=i, name=name, mb=mb or reg[i]['make_or_buy'], shape=shape, verdict=verdict, limit=limit, src=src, tags=tags)


def LR(p):
    return [p + '-L', p + '-R']


def ST4(p):
    return [p + '-' + x for x in ('LL', 'LR', 'UL', 'UR')]


OFF = 'offset-plane workaround (extrude then cut back)'
# ---- wing
add(['WNG-001'], 'Wing core (XPS)', 'constant-chord S5010 prism along y (not tapered) plus about 30 box/prism pockets, slots, grooves', 'STEP',
    'pockets and slots with floors or starts off the base planes, "open below" cuts (extrude direction other than forward/symmetric untested), round groove on an oblique axis (revolve cut about a rotated axis); the outer prism alone is native (closed spline/polygon airfoil built in T-154)', s(W, '1154-1262'), ('OFFSET', 'OBLIQUE', 'MANYCUTS'))
add(['WNG-011'], 'Glass skin shell, ply 1', 'airfoil shell prism (two nested loops, 0.054 mm wall) with the same openings as the core', 'STEP',
    'same openings as the core (23 guest seats cut as pockets); 0.054 mm wall also near the tessellation limit; outer shell alone is native', s(W, '1266'), ('OFFSET', 'OBLIQUE', 'MANYCUTS'))
add(LR('WNG-014'), 'Glass skin plies 2-3', 'airfoil shell prism |y| 52..400 with the same openings', 'STEP',
    'same openings as the core; outer shell alone is native', s(W, '1275'), ('OFFSET', 'OBLIQUE', 'MANYCUTS'))
add(['WNG-012'], 'Cove CF strip', 'extruded 6 x 0.5 mm profile, y +-400, interrupted for guests', 'NATIVE-EFFORT',
    'native outline; the interruptions are box cuts at offsets (workaround)', s(W, '1268'), ('OFFSET',))
add(LR('WNG-015'), 'Fixed trailing-edge strip', 'constant section prism along y (polygon), tape skin not modelled', 'NATIVE', '', s(W, '1161-1163'))
add(['WNG-016'], 'Fixed trailing-edge strip, centre', 'constant section prism, symmetric about y = 0', 'NATIVE', '', s(W, '1165-1166'))
add(['WNG-002'], 'Spar CF tube 12x10 x 950', 'tube', 'NATIVE', 'built and mass-checked in T-154 (9.3)', s(W, '1167-1168'))
add(['WNG-003-C', 'WNG-004-L', 'WNG-004-R', 'WNG-005-L', 'WNG-005-R'], 'Spar plug', 'short tube along y', 'NATIVE', '', s(W, '1169-1171'))
add(LR('WNG-006'), 'Elevon', 'aft section prism along y (k9.elevon, same loop at both ends, so a prism not a loft) with a 2.2 mm horn rib slot cut', 'NATIVE-EFFORT',
    'prism and slot are native; the slot starts off the base plane (workaround); glass skin is not drawn separately', s(W, '1172-1174') + ' ; ' + K + ':416', ('OFFSET',))
add(LR('WNG-007'), 'Elevon balance (lead block + 2 tabs)', 'three y-prisms of polygon loops at y offsets', 'NATIVE-EFFORT', OFF + ' for the three bodies', s(W, '1175-1179'), ('OFFSET',))
add(['WNG-008-LL', 'WNG-008-LU', 'WNG-008-RL', 'WNG-008-RU'], 'Lens cap with stop bosses', 'about 8 y-prisms of polygon loops (arch, end walls, bosses, flanges) added together', 'NATIVE-EFFORT',
    OFF + ' for each prism; many add steps', s(W, '1180-1189'), ('OFFSET', 'MANYCUTS'))
add(LR('WNG-009'), 'Hinge damper stator', 'coaxial revolve (housing, end disc, pin) about the y axis', 'NATIVE', 'one revolve profile, then placed', s(W, '1206-1209'))
add(LR('WNG-010'), 'Hinge damper rotor', 'coaxial revolve (sleeve + flange)', 'NATIVE', 'one revolve profile', s(W, '1202-1204'))
add(LR('WNG-013'), 'Centre bulkhead 0.5 mm CF', 'airfoil-cell polygon plate with 12 mm spar hole', 'NATIVE', 'polygon extrude plus a circle cut; slot and I2C hole as extra cuts', s(W, '1280-1281'))
# ---- fins
add(LR('FIN-001'), 'Fin tube 16x14 x 387', 'tube', 'NATIVE', 'built in T-154 (9.3)', s(W, '1305'))
add(LR('FIN-002'), 'Fin rib tube 25x23', 'tube', 'NATIVE', '', s(W, '1308'))
add(LR('FIN-003'), 'Fin root fitting (machined)', 'ring on z + plug tube on x + end plate + two bore cuts', 'NATIVE-EFFORT', 'axes z and x need two sketch planes with offsets (workaround); one revolve cut', s(W, '1311-1319'), ('OFFSET',))
add(LR('FIN-004'), 'Fin fairing (XPS)', 'fairing outline prism along z (symmetric) with a rib groove', 'NATIVE-EFFORT', 'rib groove starts off the plane (workaround)', s(W, '1321-1322'), ('OFFSET',))
add(LR('FIN-005'), 'Fin node bulkheads (2 plates)', 'two airfoil-cell plates 0.5 mm at y offsets, spar holes', 'NATIVE-EFFORT', OFF, s(W, '1339-1350'), ('OFFSET',))
add(LR('FIN-006'), 'Upper rib fairing', 'half-round prism along x with a groove cylinder cut', 'NATIVE', '', s(W, '1324-1328'))
add(LR('FIN-010'), 'Lower rib fairing', 'half-round prism along x with a groove cylinder cut', 'NATIVE', '', s(W, '1330-1333'))
add(LR('FIN-009'), 'Fin node in-plane plates', 'two bent-to-airfoil polygon plates, notched by the rib', 'NATIVE-EFFORT', 'rib notch is a cylinder cut on a different axis (workaround)', s(W, '1335-1337'), ('OFFSET',))
# ---- cage
add(['CGE-001'], 'Hub (machined 6061)', 'OpenCASCADE mesh body (centre block with 3 mm edge radii, two octagonal sleeves on tilted 34.4 deg axes, 1.5-2 mm junction fillets), bores, strut sockets by loft', 'STEP',
    'fillets on chosen edges (edgeIndex not stable), loft of the strut socket boss, sleeves on a tilted axis (only sketch planes through the origin), the body is a mesh in the source', s(W, '1403-1404') + ' ; ' + A + 'hub_body.py', ('FILLET', 'LOFT', 'OBLIQUE', 'MESH'))
add(['CGE-002-A', 'CGE-002-B'], 'Arm tube 10x8 x 552.5', 'tube with two 4.8 mm exit holes through one wall', 'NATIVE-EFFORT', 'tube proven in T-154; holes cut from the base plane (extrude direction sign untested); placed with rotate about x', s(W, '1420-1426'), ('OFFSET',))
add(ST4('CGE-003'), 'Motor cup (printed)', 'plates + sleeve + collar + 2 mm fillets + loft transition + cone + 4 bolt holes', 'STEP', 'loft (sleeve to collar), fillets drawn as swept prisms, three coupled planes; STEP is open sheets', s(W, '1444-1470'), ('LOFT', 'FILLET'))
add(['CGE-004'], 'Bridge tube 16x14 (chamfered end)', 'revolve with a 0.8 mm chamfer', 'NATIVE', 'one revolve profile', s(W, '1485-1486'))
add(LR('CGE-005'), 'V strut 8x6', 'tube', 'NATIVE', '', s(W, '1492-1494'))
add(['CGE-006'], 'Centre node (machined)', 'octagon prism, two end flanges, bridge boss cylinder on x, bore cut on y', 'NATIVE-EFFORT', 'polygon prism plus x-axis boss (two planes); flanges at offsets (workaround); STEP is open sheets', s(W, '1507-1514'), ('OFFSET',))
add(LR('CGE-007'), 'Strut clamp on spar', 'OCC mesh body (ring, tubular socket at the strut angle, R4 fillet) plus a clip slot', 'STEP', 'oblique socket axis, fillet on chosen edges, mesh body in the source', s(W, '1516-1520') + ' ; ' + A + 'occ_bodies.py', ('FILLET', 'OBLIQUE', 'MESH'))
add(['CGE-008'], 'Pack tray (printed)', 'about 5 disjoint boxes (plate, root pad, rib, end walls, tab) with about 36 window cuts, all z-stacked rectangles', 'NATIVE-EFFORT', 'only rectangles, but z levels are offsets (workaround) and about 36 window cuts', s(W, '1522-1526') + ' ; ' + A + 'wing.py:926-963', ('OFFSET', 'MANYCUTS'))
add(ST4('CGE-009'), 'Doubler 12x10 x 36 (tapered end)', 'revolve with taper plus exit hole cut', 'NATIVE-EFFORT', 'taper in the revolve profile (not yet written); hole cut one wall', s(W, '1429-1436'), ('OFFSET',))
add(ST4('CGE-010'), 'Pin 3 mm carbon rod x 13', 'cylinder', 'NATIVE', '', s(W, '1471-1473'))
add(['CGE-010-C'], 'Crossing pin 3 mm x 38', 'cylinder', 'NATIVE', '', s(W, '1479-1480'))
# ---- harness / printed
add(LR('HRN-003'), 'Phase-lead raceway (printed)', 'x-prism of two nested rectangles + front wall box + 2 window cuts', 'NATIVE-EFFORT', 'rectangles only; wall and windows at offsets (workaround)', s(E_, '574-579'), ('OFFSET',))
add(ST4('HRN-004'), 'Hub conduit (printed)', 'x-prism of a loop + corner boxes + interior cuts + relief cut (loop shapes in the CD table not inspected)', 'NATIVE-EFFORT', 'prisms and boxes only (unknown: the run loops are not inspected); offsets (workaround)', s(E_, '582-596'), ('OFFSET', 'MANYCUTS'))
add(['AVN-008'], 'Bay cover (printed)', 'airfoil-following y-prisms (roof band, end walls, annex) + antenna slot cuts', 'NATIVE-EFFORT', 'polygons following the skin; walls at y offsets (workaround); about 8 prisms', s(E_, '1376-1405'), ('OFFSET', 'MANYCUTS'))
add(['AVN-010'], 'Mounting bosses (printed)', 'about 16 small y-prisms (6 x 6 mm posts with airfoil-shaped feet) at different (x, y)', 'NATIVE-EFFORT', 'each post at its own y offset (workaround); many bodies', s(E_, '1281-1290'), ('OFFSET', 'MANYCUTS'))
add(['AVN-011'], 'FC carrier (0.5 mm CF)', 'z-prisms: 37 x 37 plate, 4 arm caps and 4 on-edge webs, 4 holes', 'NATIVE-EFFORT', 'polygons; z offset (workaround); webs are on-edge strips along tilted arms (unknown angle)', s(E_, '1315-1322'), ('OFFSET',))
add(['AVN-013'], 'Pad wedges x8 (printed)', 'tilted trapezoid prisms built as a mesh (sz_prism_mesh)', 'STEP', 'polygon in a tilted (non-base) plane, mesh body in the source', s(E_, '1326-1331'), ('OBLIQUE', 'MESH'))
add(LR('MEC-004'), 'Control horn core (printed)', 'y-prism of a 10-point profile + hole, plus a 2 mm rib prism', 'NATIVE-EFFORT', 'two prisms at y offsets (workaround)', s(E_, '1530-1535'), ('OFFSET',))
add(LR('MEC-008'), 'Z-bend keeper (printed)', 'two stacked z-prisms with a hole', 'NATIVE-EFFORT', 'stack offset (workaround)', s(E_, '1520-1523'), ('OFFSET',))
add(LR('MEC-009'), 'Horn CF cheeks x2', 'two y-prisms of the horn profile on either side of the core', 'NATIVE-EFFORT', 'offset (workaround)', s(E_, '1536-1541'), ('OFFSET',))
add(ST4('GER-001'), 'Foot shoe (Onyx)', 'z-ring + cap cylinder (one revolve) + plate box', 'NATIVE-EFFORT', 'revolve plus a box add at an offset; the four are mirrors, each built with its own signs', s(E_, '1559-1562'), ('OFFSET',))
add(ST4('GER-002'), 'Foot pad EVA/PE 12x15x33', 'box', 'NATIVE', '', s(E_, '1563-1564'))
# ---- bought
VEN = 'vendor geometry (fidelity rule: stays STEP)'
BUY = [
    (['AVN-002'], 'Flight controller Kakute H743-Wing', s(E_, '1334'), VEN + '; PCB only'),
    (['AVN-003'], 'Receiver RP3 V2', s(E_, '1351'), VEN),
    (['AVN-004'], 'GPS TBS M10Q', s(E_, '1361'), VEN),
    (['AVN-005'], 'Airspeed sensor MS4525', s(E_, '1368'), VEN),
    (['AVN-006'], 'Pitot probe', s(E_, '1406'), VEN + ' (size EST)'),
    (['AVN-007'], 'Silicone 30A pads x4', s(E_, '1304-1314'), 'vendor part drawn as a tilted mesh prism'),
    (['AVN-009-S', 'AVN-009-T'], 'Pitot silicone tubing', s(E_, '1485'), '3-D swept route (sweep works only along a straight line)'),
    (['AVN-012'], 'M2 nylon spacers x4', s(E_, '1323-1325'), 'bought; a plain ring primitive, could be native later'),
    (['HRN-002'], 'XT90 female + tail', s(E_, '1803'), VEN),
    (['HWC-001'], 'M2 pan screws x4', s(E_, '1341'), 'bought hardware (k9.hw_screw); standard fastener, could be native later'),
    (LR('HWC-002'), 'Servo arm screw M2x8', s(E_, '1525-1526'), 'bought hardware; standard fastener, could be native later'),
    (['HWC-003'], 'M2 thin nuts x4', s(E_, '1345'), 'bought hardware; standard fastener, could be native later'),
    (LR('MEC-001'), 'Servo EMAX ES3054HV', s(E_, '1511-1513'), VEN),
    (LR('MEC-002'), 'Servo arm', s(E_, '1516-1519'), 'bought; spline hub and hole row (could be a native prism later)'),
    (LR('MEC-003'), 'Pushrod DuBro 2-56 + clevis', s(E_, '1545-1552'), 'bought; rod and clevis cheeks (STEP is open sheets)'),
    (LR('MEC-005'), 'Clevis pin 1.0 x 4.4', s(E_, '1553-1555'), 'bought; plain cylinder, could be native later'),
    (ST4('PRP-001'), 'Motor SunnySky X2216', s(P_, '262-272'), VEN),
    (ST4('PRP-002'), 'Prop APC 9x4.5', s(P_, '306-308'), VEN + ': lofted blades'),
    (['PRP-003'], 'ESC SpeedyBee BLS 35A', s(P_, '315-320'), VEN),
    (ST4('PRP-004'), 'Prop adapter + washer', s(P_, '290-300'), VEN),
    (ST4('PRP-005'), 'M5 nyloc nut', s(P_, '301-305'), 'bought hardware; hex prism, could be native later'),
    (ST4('PRP-006'), 'X-mount 34 x 34', s(P_, '274-289'), VEN + ' (plate with screws and nuts)'),
    (['PWR-001'], 'Pack 4S 2800 mAh', s(E_, '1185'), VEN),
    (['PWR-002'], 'Pack straps x2', s(E_, '1199'), 'bought; webbing loop (could be a native sweep, unverified)'),
    (['PWR-003'], 'Anti-slip pad 100 x 30 x 1', s(E_, '1196'), 'bought; plain slab, could be native later')]
for ids, nm, src, why in BUY:
    add(ids, nm, 'vendor model' if 'vendor' in why else 'bought part', 'STEP', why, src, ('VENDOR',), mb='buy')

missing = [i for i in step_ids if i not in rows]
extra = [i for i in rows if i not in step_ids]
assert not missing and not extra, (missing, extra)
n = len(rows)
cnt = collections.Counter()
for r in rows.values():
    cnt['BOUGHT' if r['mb'] == 'buy' else r['verdict']] += 1
tagcnt = collections.Counter()
for r in rows.values():
    if r['mb'] != 'buy' and r['verdict'] == 'STEP':
        for t in r['tags']:
            tagcnt[t] += 1
effort_tag = collections.Counter(t for r in rows.values() if r['verdict'] == 'NATIVE-EFFORT' for t in r['tags'])
simple_buy = [i for i, r in rows.items() if r['mb'] == 'buy' and 'could be native' in r['limit']]


def row(r):
    return '| %s | %s | %s | %s | %s | %s | %s |' % (r['id'], r['name'], 'bought' if r['mb'] == 'buy' else 'made', r['shape'].replace('|', '/'),
                                                     r['verdict'], (r['limit'] or '-').replace('|', '/'), r['src'])


out = []
out.append("# Concept A parts in DaVinci's native CAD Language: classification (T-155)\n")
out.append('Date 2026-12-08. Rule: build everything natively unless it cannot be. Read-only analysis: each verdict comes from reading the part\'s constructor in `redesign/qp/A/cad/amodel/` against the grammar limits in `docs/integration/davinci-native-rebuild.md` section 9 (T-154). No part was built natively for this table. "NATIVE" means every feature is inside the grammar proven by the T-154 builds, "NATIVE-EFFORT" means it should work but needs several steps or a workaround nobody has built yet, "STEP" means a blocker was found. Data and generator: `redesign/qp/A/mechanism/out/T155_data/`.\n')
out.append('**Row-count check:** table rows = %d, STEP files in `redesign/qp/A/cad/step/parts/` = %d (the folder also holds `step_check.csv`, which is not a part). Missing ids: %s; extra ids: %s.\n' % (n, len(step_ids), missing or 'none', extra or 'none'))
out.append('## 1. Summary\n')
out.append('| Class | Parts | Meaning |\n|---|---|---|')
out.append('| NATIVE (now) | %d | every feature inside the proven grammar (tube, rod, prism, revolve, hole) |' % cnt['NATIVE'])
out.append('| NATIVE-EFFORT | %d | within the grammar but multi-step: several bodies at offsets built with extrude-then-cut-back, many cuts, or a revolve profile not yet written |' % cnt['NATIVE-EFFORT'])
out.append('| STEP, made, cannot be native | %d | blocked by a missing feature (reasons below) |' % cnt['STEP'])
out.append('| STEP, bought vendor parts | %d | stay STEP for fidelity (%d of them are plain primitives that could go native later) |' % (cnt['BOUGHT'], len(simple_buy)))
out.append('| Total | %d | |\n' % sum(cnt.values()))
out.append('Reasons for the %d made parts that stay STEP (a part may carry more than one): ' % cnt['STEP'] + '; '.join('%s %d' % (k, v) for k, v in sorted(tagcnt.items())) + '. Tag key: OFFSET = starts or floors off a base plane, OBLIQUE = tilted axis or plane, MANYCUTS = many separate cuts, FILLET = fillets on chosen edges, LOFT, MESH = the source part is a mesh body.\n')
out.append('Key assumption (not tested in T-154): a body that must sit off a base plane can be made by extruding past the target and cutting the near part back with a second extrude, or by choosing the part origin so the body starts on a plane. "Open below" cuts also need an extrude direction other than forward or symmetric, which was not tested. Parts that lean on this are NATIVE-EFFORT with "workaround" in the limit column.\n')
out.append('The repo STEPs are faceted exports of the Python CAD (`redesign/qp/A/cad/step/README.md`); a native rebuild would be parametric, so volumes may differ by 0.1-0.2 % (tessellation, T-154 9.2). Whether the exported STEPs include the seat cuts (pockets in core, skin and strips) was not checked: unknown.\n')
out.append('## 2. Parts table (one row per STEP file)\n')
out.append('| Part id | Name | Made / bought | Shape class | Verdict | Blocking limit / note | Constructor (file:line) |\n|---|---|---|---|---|---|---|')
for i in step_ids:
    out.append(row(rows[i]))
out.append('')
nat = [i for i in step_ids if rows[i]['verdict'] == 'NATIVE' and rows[i]['mb'] != 'buy']
eff = [i for i in step_ids if rows[i]['verdict'] == 'NATIVE-EFFORT']
out.append('## 3. Recommended build order\n')
out.append('Model each part about its own origin (the planes pass through the origin). Build the right-hand part and write the left as its own geometry with negated coordinates (no mirror call). Then place in an assembly document with `importPart` and `place({ at, rotate })`. Batches of about 10, simplest first. NATIVE parts: %d; NATIVE-EFFORT parts: %d.\n' % (len(nat), len(eff)))
order_native = ['WNG-002', 'FIN-001-R', 'FIN-001-L', 'FIN-002-R', 'FIN-002-L', 'CGE-005-R', 'CGE-005-L', 'WNG-003-C', 'WNG-004-L', 'WNG-004-R', 'WNG-005-L', 'WNG-005-R',
                'CGE-010-LL', 'CGE-010-LR', 'CGE-010-UL', 'CGE-010-UR', 'CGE-010-C', 'CGE-004', 'GER-002-LL', 'GER-002-LR', 'GER-002-UL', 'GER-002-UR',
                'WNG-010-L', 'WNG-010-R', 'WNG-009-L', 'WNG-009-R', 'FIN-006-L', 'FIN-006-R', 'FIN-010-L', 'FIN-010-R', 'WNG-015-L', 'WNG-015-R', 'WNG-016', 'WNG-013-L', 'WNG-013-R']
assert sorted(order_native) == sorted(nat), set(nat) ^ set(order_native)
for b in range(0, len(order_native), 10):
    out.append('- NATIVE batch %d: %s' % (b // 10 + 1, ', '.join(order_native[b:b + 10])))
out.append('')
out.append('Then the NATIVE-EFFORT parts, simplest first. Test the offset workaround on the first part of batch 2 (the keepers) before the rest:\n')
order_eff = ['CGE-002-A', 'CGE-002-B', 'CGE-009-LL', 'CGE-009-LR', 'CGE-009-UL', 'CGE-009-UR', 'MEC-008-L', 'MEC-008-R', 'MEC-004-L', 'MEC-004-R',
             'MEC-009-L', 'MEC-009-R', 'WNG-007-L', 'WNG-007-R', 'FIN-004-L', 'FIN-004-R', 'FIN-005-L', 'FIN-005-R', 'FIN-009-L', 'FIN-009-R',
             'FIN-003-L', 'FIN-003-R', 'GER-001-LL', 'GER-001-LR', 'GER-001-UL', 'GER-001-UR', 'WNG-012', 'WNG-006-L', 'WNG-006-R', 'CGE-006',
             'HRN-003-L', 'HRN-003-R', 'CGE-008', 'AVN-011', 'AVN-008', 'AVN-010', 'HRN-004-LL', 'HRN-004-LR', 'HRN-004-UL', 'HRN-004-UR',
             'WNG-008-LL', 'WNG-008-LU', 'WNG-008-RL', 'WNG-008-RU']
assert sorted(order_eff) == sorted(eff), set(eff) ^ set(order_eff)
for b in range(0, len(order_eff), 10):
    out.append('- NATIVE-EFFORT batch %d: %s' % (b // 10 + 1, ', '.join(order_eff[b:b + 10])))
out.append('')
out.append('Sub-assemblies that could be placed natively once the batches exist (anything still STEP is placed as an imported STEP):\n')
out.append('- Spar group: WNG-002 plus 5 plugs (NATIVE now); placement proven in T-154 9.6.')
out.append('- Arm group: 2 arm tubes, 4 doublers, 5 pins; the hub CGE-001 and cups CGE-003 stay STEP, so the cage is a mixed assembly.')
out.append('- Fin group, each side: tube, rib tube, root fitting, fairing, 2 rib fairings, node bulkheads, node plates, foot shoes and pads (all native or effort). The fairing slots depend on the wing core, which stays STEP.')
out.append('- Elevon group, each side: elevon, balance, 2 caps, damper rotor and stator, horn core and cheeks, keeper; servo, arm, pushrod, clevis are bought STEP.')
out.append('- Not nativeable as a group: the wing (core, skin, plies stay STEP), propulsion (vendor parts), avionics bay (vendor boards, with native printed bosses, carrier and cover).\n')
out.append('## 4. What DaVinci would need to add\n')
out.append('Counts are made parts only (bought parts excluded). "Blocks" counts STEP parts blocked by the gap; "makes harder" counts NATIVE-EFFORT parts that rely on a workaround for the same gap.\n')
out.append('| Missing feature | Blocks (STEP) | Makes harder (NATIVE-EFFORT) | What it would unlock |\n|---|---|---|---|')
desc = [('OFFSET', 'Offset / datum plane, or a start-offset option on extrude (also sketch on face)', 'removes the extrude-and-cut-back workaround; makes the wing core pockets reachable'),
        ('OBLIQUE', 'Sketch on an arbitrary plane or revolve about a tilted axis', 'hub sleeves, strut sockets, pad wedges, strut groove in the core'),
        ('LOFT', 'Working loft between parallel sketches (needs offset planes)', 'cup and hub transitions'),
        ('FILLET', 'Reliable edge selection for fillet and chamfer (stable ids, or select by face)', 'hub, cups, clamps'),
        ('MESH', 'Native route for source mesh bodies (none today)', 'hub, clamps, pad wedges'),
        ('MANYCUTS', 'Pattern or multi-body sketch cuts (LinearPattern, Mirror); many separate cuts today', 'core pockets, tray windows, bosses')]
for t, d, u in desc:
    out.append('| %s | %d | %d | %s |' % (d, tagcnt.get(t, 0), effort_tag.get(t, 0), u))
out.append('\nThe STEP counts sum to more than %d because some parts have more than one cause. Other gaps from section 9.7 that touch this table: no translate/rotate/mirror inside a geometry (left and right parts are each built with negated coordinates), the `place` spelling is undocumented, SVG import is not available as a call, vendor parts have no source-level equivalent.\n' % cnt['STEP'])
out.append('## Method limits\n\nVerdicts are judgements from reading code, not builds. Unknown: whether seat cuts are in the exported STEPs; the shapes of the HRN-004 conduit loops and the AVN-011 carrier webs (marked in the table); whether the extrude-then-cut-back workaround and cuts in the negative direction work in DaVinci. Suggested next step: build WNG-007-R natively to test the workaround.\n')
open(os.path.join(ROOT, 'docs/integration/davinci-native-classification.md'), 'w', encoding='utf-8').write('\n'.join(out))
print(n, len(step_ids), dict(cnt), dict(tagcnt), dict(effort_tag))
