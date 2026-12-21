import json
N='{ operation: "new", direction: "forward" }'
def ex(n='s',d=5,o=N,v='body'): return f"const {v} = new Extrude({n}, {d}, {o});"
def sk(body,n='s',p='front_plane'): return f"sketch {n}({p}) {{\n{body}\n}}\n"
c={}
c['rect_ctr_a']=sk("  const r = rect(10, 20, 5, 5);")+ex()
c['rect_ctr_c']=sk("  const r = rect(5, 5, 15, 25);")+ex()
c['circ_ctr_a']=sk("  const c = circle(10, 20, 5);")+ex()
c['poly_a']=sk("  const p = polygon([[0,0],[10,0],[0,10]]);")+ex()
c['sym']=sk("  const r = rect(10, 20);")+ex('s',10,'{ operation: "new", direction: "symmetric" }')
c['rect_hole_same_sketch']=sk("  const r = rect(40, 40);\n  const c = circle(0, 0, 5);")+ex()
c['two_circ_ring']=sk("  const a = circle(6);\n  const b = circle(5);")+ex()
c['cut_plate']=sk("  const r = rect(40, 40);")+ex()+"\n"+sk("  const c = circle(0, 0, 5);",'h')+"const hole1 = new Extrude(h, 5, { operation: \"cut\", direction: \"forward\" });"
c['cut_target']=sk("  const r = rect(40, 40);")+ex()+"\n"+sk("  const c = circle(0, 0, 5);",'h')+"const hole1 = new Extrude(h, 5, { operation: \"cut\", direction: \"forward\", target: body });"
c['cut_same_name']=sk("  const r = rect(40, 40);")+ex()+"\n"+sk("  const c = circle(0, 0, 5);",'h')+"const body = new Extrude(h, 5, { operation: \"cut\", direction: \"forward\" });"
c['cut_merge']=sk("  const r = rect(40, 40);")+ex()+"\n"+sk("  const c = circle(0, 0, 5);",'h')+"const body = new Extrude(h, 5, { operation: \"cut\", direction: \"forward\", targets: [body] });"
c['revolve_opts']=sk("  const r = rect(5, 10, 7, 0);")+"const rv = new Revolve(s, 360, { operation: \"new\" }, 1);"
c['revolve_axis']=sk("  const r = rect(5, 10);")+"const rv = new Revolve(s, 360, 'x', { operation: \"new\" });"
c['param_ok']="const w = param(10, 1, 100, 1);\n"+sk("  const r = rect(w, 20);")+ex()
c['param_ok2']="const w = parameter(10, 1, 100, 1);\n"+sk("  const r = rect(w, 20);")+ex()
c['param_ok3']="const w = number(10, 1, 100, 1);\n"+sk("  const r = rect(w, 20);")+ex()
c['two_bodies']=sk("  const r = rect(10, 10);")+ex()+"\n"+sk("  const c = circle(30, 0, 5);",'h')+ex('h',5,N,'body2')
c['mirror']=sk("  const r = rect(10, 10);\n  const m = new Mirror(r, line(0,0,0,1));")
c['arc3']=sk("  const l1 = line(0,0,10,0);\n  const a1 = arc(10,0,0,0,5,5);")
json.dump(c,open('build_r3.json','w'),indent=1)
