import sys,json,math
sys.path.insert(0,'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/tools')
import davinci_import_a as A, davinci_native_probe as P
A.KEY=A.load_key(); A.PID,A.BRANCH=P.PID,P.BR
pk=A.oid("native-probe/pkg")
ids=json.load(open('t154_ids.json'))
ids['spar_s']=A.oid("t154/spar_s"); ids['arm_s']=A.oid("t154/arm_s")
S='{ operation: "new", direction: "symmetric" }'
def tube(od,idm,L): return f"sketch s(front_plane) {{\n  const o = circle(0, 0, {od/2});\n  const i = circle(0, 0, {idm/2});\n}}\nconst body = new Extrude(s, {L}, {S});\n"
A.post("t154 sym",{ids['spar_s']:dict(type="geometry",parent=pk,name="T154 spar tube (symmetric)",kind="code",data=tube(12,10,950)),
                   ids['arm_s']:dict(type="geometry",parent=pk,name="T154 arm tube (symmetric)",kind="code",data=tube(10,8,552.48))})
json.dump(ids,open('t154_ids.json','w'))
phi=round(math.degrees(math.atan2(0.156,0.228)),4)
src=(f'const spar = importPart(external("{ids["spar_s"]}"));\nconst armA = importPart(external("{ids["arm_s"]}"));\nconst armB = importPart(external("{ids["arm_s"]}"));\n'
     f'spar.place({{ at: [60, 0, 0] }});\narmA.place({{ at: [-84.5, 0, 0], rotate: [{phi}, 0, 0] }});\narmB.place({{ at: [-71.5, 0, 0], rotate: [{-phi}, 0, 0] }});')
json.dump({'asm3':src,'asm_one':f'const spar = importPart(external("{ids["spar_s"]}"));\nspar.place({{ at: [60, 0, 0] }});',
  'rot_order':f'const a = importPart(external("{ids["arm_s"]}"));\na.place({{ at: [0, 100, 0], rotate: [90, 0, 0] }});'},open('build_r13.json','w'),indent=1)
print(phi)
