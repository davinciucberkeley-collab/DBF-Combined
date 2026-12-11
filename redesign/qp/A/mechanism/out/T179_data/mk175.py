import json, math, os, re, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T = HERE + '/../T171_data/native/'
S = {}
# ---- CGE-008 with the hub-collar seat (wing.py:1482). Collar: cylinder R POCKET_R 9.25 about the bridge axis (y 0, z BR_Z -2.0), x from HUB_x+15.5 (-62.5) to HUB_x+COL_X1 (-78+45 = -33) (wing.py:713, 710, 111; common.py:44-45). Tray starts x -54, so the cut is x -54..-33.
src = open(T + 'CGE-008.cadl.txt').read().split('\n')
out = []
for ln in src:
    if ln.startswith('sketch a1('): ln = ln.replace('rect(-54.0000, 6.8000, 65.2000, 1.2000)', 'rect(-54.0000, 6.8000, 21.0000, 1.2000)')
    if ln.startswith('sketch a3('): ln = ln.replace('rect(-44.0000, 6.0000, 55.2000, 0.8000)', 'rect(-44.0000, 6.0000, 11.0000, 0.8000)')
    out.append(ln)
    if ln.startswith('const x3 ='):
        out.append('// hub collar seat: disc R 9.25 about (y 0, z -2.0) on right_plane (sketch (u,v) -> world (y,z)), cut toward -x from the origin plane over x -54..0 while only the part x <= -33 exists')
        out.append('sketch rc(right_plane) { const cc = circle(0, -2.0000, 9.2500); }')
        out.append('const cc2 = new Extrude(rc, 54.5, { operation: "cut", direction: "reverse", target: x3 });')
        out.append('// the part of the plate and the centre rib aft of the collar mouth (x -33), added after the notch')
        out.append('sketch a1b(front_plane) { const r1b = rect(-33.0000, 6.8000, 44.2000, 1.2000); }')
        out.append('const x1b = new Extrude(a1b, 112.0000, { operation: "add", direction: "symmetric", target: cc2 });')
        out.append('sketch a3b(front_plane) { const r3b = rect(-33.0000, 6.0000, 44.2000, 0.8000); }')
        out.append('const x3b = new Extrude(a3b, 2.0000, { operation: "add", direction: "symmetric", target: x1b });')
t = '\n'.join(out)
t = t.replace('target: x3 });\n// hub', 'target: x3 });\n// hub')
# the next feature after x3 originally targets x3: retarget to x3b
t = re.sub(r'(const x4 = new Extrude\(a4, [^;]*?target: )x3( \}\);)', r'\1x3b\2', t)
S['CGE-008+seat'] = t
# ---- FIN-003-R+seat as 48-gons (the repo STEP carries every circle as a 48-gon with a vertex at angle 0: T-175 check of the STEP vertices on the ring)
def ngon(cx, cy, r, n=48):
    return '[' + ','.join('[%.5f,%.5f]' % (cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)) + ']'
f = f"""// FIN-003-R+seat with every circle as the 48-gon the repo STEP carries (vertices on the circle, one at angle 0; checked on the STEP ring points: 48 each at r 8.1 and 9.1, step 7.5 deg). Dimensions as FIN-003-R+seat.cadl.txt (T-171).
sketch pt(right_plane) {{ const d = polygon({ngon(0,0,12.3)}); }}
const plate = new Extrude(pt, 2.0000, {{ operation: "new", direction: "forward" }});
sketch rg(top_plane) {{ const o2 = polygon({ngon(8,-3,9.1)}); const i2 = polygon({ngon(8,-3,8.1)}); }}
const ring = new Extrude(rg, 38.0000, {{ operation: "add", direction: "symmetric", target: plate }});
sketch bo(top_plane) {{ const b = polygon({ngon(8,-3,8.1)}); }}
const bore = new Extrude(bo, 40.0000, {{ operation: "cut", direction: "symmetric", target: ring }});
sketch rb(right_plane) {{ const r1 = polygon({ngon(0,0,12.5)}); }}
const rib = new Extrude(rb, 32.0000, {{ operation: "cut", direction: "reverse", target: bore }});
"""
S['FIN-003-R+seat48'] = f
os.makedirs(HERE + '/native', exist_ok=True)
for k, v in S.items(): open(f'{HERE}/native/{k}.cadl.txt', 'w').write(v)
json.dump(S, open(HERE + '/build_in.json', 'w'), indent=1)
# ---- CGE-002-A with the three pin holes (wing.py:1476 stations UR s+8 / LL s-8 on tube A; wing.py:1483 crossing pin CGE-010-C s 0, both tubes), PIN_D 3.0 (wing.py:715)
HL = 276.2607
def tube(poly):
    o = ngon(0, 0, 5.0) if poly else None
    sk = (f"sketch s(front_plane) {{ const o = polygon({ngon(0,0,5.0)}); const i = polygon({ngon(0,0,4.0)}); }}" if poly else "sketch s(front_plane) { const o = circle(0, 0, 5.0000); const i = circle(0, 0, 4.0000); }")
    t = sk + "\nconst body = new Extrude(s, 552.5215, { operation: \"new\", direction: \"reverse\" });\n"
    prev = 'body'
    for k, (nm, y, r, dist, dr) in enumerate([('h1', HL + 18, 2.4, 7.5, 'forward'), ('h2', HL - 18, 2.4, 7.5, 'reverse'), ('p1', HL + 8, 1.5, 12, 'symmetric'), ('p2', HL - 8, 1.5, 12, 'symmetric'), ('p3', HL, 1.5, 12, 'symmetric')]):
        t += f"sketch {nm}(right_plane) {{ const c{nm} = circle({y:.4f}, 0, {r}); }}\nconst k{nm} = new Extrude({nm}, {dist}, {{ operation: \"cut\", direction: \"{dr}\", target: {prev} }});\n"
        prev = 'k' + nm
    return t
hdr = "// CGE-002-A 10x8 x 552.5215 arm tube with 2 exit holes (T-169 source) plus 3 pin holes 3.0 mm through both walls along x at s +8 (UR station pin), -8 (LL), 0 (crossing pin CGE-010-C), seats wing.py:1476 and :1483. Native y = s + 276.2607 (start face y 0).\n"
S['CGE-002-A+pins'] = hdr + tube(False)
S['CGE-002-A+pins48'] = hdr + "// tube circles as 48-gons with a vertex at 0 deg (STEP end face checked: 48 points, r 4/5, step 7.5 deg)\n" + tube(True)
for k in ('CGE-002-A+pins', 'CGE-002-A+pins48'): open(f'{HERE}/native/{k}.cadl.txt', 'w').write(S[k])
bi = json.load(open(HERE + '/build_in.json')); bi.update({k: S[k] for k in ('CGE-002-A+pins', 'CGE-002-A+pins48')})
json.dump(bi, open(HERE + '/build_in2.json', 'w'), indent=1)
