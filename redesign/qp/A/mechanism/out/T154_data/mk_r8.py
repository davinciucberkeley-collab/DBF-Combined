import json
G='73b3d534-4030-598f-907e-12747c0e44f3'
G2='9f3b0c7c-fe02-54ce-9741-700792d92127'
N='{ operation: "new", direction: "forward" }'
def sk(body,n='s',p='front_plane'): return f"sketch {n}({p}) {{\n{body}\n}}\n"
c={}
c['place_only']="instance.place({ position: [10, 0, 0] });"
c['inst_fn']=f'const a = instance(external("{G}"));\na.place({{ position: [10, 0, 0] }});'
c['inst_new']=f'const a = new Instance(external("{G}"));\na.place({{ position: [10, 0, 0] }});'
c['inst_ext']=f'const a = external("{G}");\na.place({{ position: [10, 0, 0] }});'
c['inst_import']=f'const a = importPart(external("{G}"));\na.place({{ position: [10, 0, 0] }});'
c['inst_str']=f'const a = instance("{G}");'
c['inst_geom']=f'const a = geometry("{G}");'
c['inst_part']=f'const a = part("{G}");'
c['inst_ref']=f'const a = ref("{G}");'
c['inst_uuid']=f'const a = new Instance("{G}");'
c['inst_ext2']=f'const a = instance(external("{G}"));\ninstance.place({{ position: [10, 0, 0] }});'
c['wire_semi']=sk("  const a1 = arc(0, 0, 10, 0, 180);\n  const l1 = line(-10, 0, 10, 0);\n  const w = wire([a1, l1]);")+f"const body = new Extrude(s, 5, {N});"
c['wire_semi2']=sk("  const a1 = arc(0, 0, 10, 0, 180);\n  const l1 = line(a1.end, a1.start);")+f"const body = new Extrude(s, 5, {N});"
c['wire_spline']=sk("  const sp = spline([[0,0],[10,5],[20,0]]);\n  const l1 = line(20, 0, 0, 0);\n  const w = wire([sp, l1]);")+f"const body = new Extrude(s, 5, {N});"
c['wire_airfoil']=sk("  const up = spline([[0,0],[5,4],[20,2],[40,0]]);\n  const lo = spline([[0,0],[5,-3],[20,-1.5],[40,0]]);\n  const w = wire([up, lo]);")+f"const body = new Extrude(s, 5, {N});"
c['wire_airfoil_te']=sk("  const up = spline([[0,0],[5,4],[20,2],[40,0.5]]);\n  const lo = spline([[0,0],[5,-3],[20,-1.5],[40,-0.5]]);\n  const te = line(40, 0.5, 40, -0.5);\n  const w = wire([up, te, lo]);")+f"const body = new Extrude(s, 5, {N});"
json.dump(c,open('build_r8.json','w'),indent=1)
