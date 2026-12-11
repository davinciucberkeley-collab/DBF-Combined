import json
N='{ operation: "new", direction: "forward" }'
def ex(n='s',d=5,o=N): return f"const body = new Extrude({n}, {d}, {o});"
def sk(body,n='s',p='front_plane'): return f"sketch {n}({p}) {{\n{body}\n}}\n"
c={}
c['rect_ctr_a']=sk("  const r = rect(10, 20, 5, 5);")+ex()
c['rect_ctr_b']=sk("  const r = rect(10, 20, { center: [5, 5] });")+ex()
c['rect_ctr_c']=sk("  const r = rect(5, 5, 15, 25);")+ex()
c['circ_ctr_a']=sk("  const c = circle(5, 10, 10);")+ex()
c['circ_ctr_b']=sk("  const c = circle(5, { center: [10, 10] });")+ex()
c['poly_a']=sk("  const p = polygon([[0,0],[10,0],[0,10]]);")+ex()
c['poly_b']=sk("  const p = polygon(0,0,10,0,0,10);")+ex()
c['poly_c']=sk("  const p = polyline([[0,0],[10,0],[0,10]]);")+ex()
c['lines_loop']=sk("  const a = line(0,0,10,0);\n  const b = line(10,0,0,10);\n  const c = line(0,10,0,0);")+ex()
c['spline_a']=sk("  const s1 = spline([[0,0],[10,5],[20,0],[10,-5]]);")+ex()
c['arc_a']=sk("  const a = arc(0,0,10,0,0,10);")
c['two_circ_ring']=sk("  const a = circle(6);\n  const b = circle(5);")+ex()
c['sym']=sk("  const r = rect(10, 20);")+ex('s',10,'{ operation: "new", direction: "symmetric" }')
c['cut_plate']=sk("  const r = rect(40, 40);")+ex('s',5)+"\n"+sk("  const c = circle(5);",'h')+"const hole1 = new Extrude(h, 5, { operation: \"cut\", direction: \"forward\" });"
c['add_two']=sk("  const r = rect(40, 40);")+ex('s',5)+"\n"+sk("  const c = circle(5);",'h')+"const boss = new Extrude(h, 10, { operation: \"add\", direction: \"forward\" });"
c['two_new']=sk("  const r = rect(10, 10);")+ex('s',5)+"\n"+sk("  const c = circle(5, 30, 0);",'h')+"const body2 = new Extrude(h, 5, "+N+");"
c['revolve_a']=sk("  const r = rect(5, 10, 5, 0);")+"const rv = new Revolve(s, 360, { operation: \"new\" });"
c['hole_a']=sk("  const r = rect(40, 40);")+ex('s',5)+"\nconst hh = new Hole(body, 5);"
c['fillet_a']=sk("  const r = rect(40, 40);")+ex('s',5)+"\nconst ff = new Fillet(body, 2);"
c['chamfer_a']=sk("  const r = rect(40, 40);")+ex('s',5)+"\nconst cc = new Chamfer(body, 2);"
c['loft_a']=sk("  const r = rect(40, 40);")+sk("  const r = rect(20, 20);",'s2','top_plane')+"const lf = new Loft(s, s2);"
c['sweep_a']=sk("  const r = circle(5);")+sk("  const l = line(0,0,0,50);",'pth','top_plane')+"const sw = new Sweep(s, pth);"
c['param_a']="const w = 10;\n"+sk("  const r = rect(w, 20);")+ex()
c['param_b']="param w = 10;\n"+sk("  const r = rect(w, 20);")+ex()
c['param_c']="const w = parameter(10);\n"+sk("  const r = rect(w, 20);")+ex()
c['param_d']="const w = param(\"w\", 10);\n"+sk("  const r = rect(w, 20);")+ex()
c['offset_plane']="const p2 = offsetPlane(front_plane, 10);\n"+sk("  const r = rect(10, 20);",'s','p2')+ex()
c['offset_plane_b']="const p2 = new OffsetPlane(front_plane, 10);\n"+sk("  const r = rect(10, 20);",'s','p2')+ex()
c['offset_plane_c']=sk("  const r = rect(10, 20);",'s','front_plane.offset(10)')+ex()
c['offset_plane_d']=sk("  const r = rect(10, 20);",'s','offset(front_plane, 10)')+ex()
json.dump(c,open('build_r2.json','w'),indent=1)
c['loop_coinc']=sk("  const line1 = line(0, 0, 56, 0);\n  const line2 = line(56, 0, 56, 34);\n  const line3 = line(56, 34, 0, 34);\n  const line4 = line(0, 34, 0, 0);\n  const coincident1 = new Coincident(line1.end, line2.start);\n  const coincident2 = new Coincident(line2.end, line3.start);\n  const coincident3 = new Coincident(line3.end, line4.start);\n  const coincident4 = new Coincident(line4.end, line1.start);\n  const horizontal1 = new Horizontal(line1);\n  const horizontal2 = new Horizontal(line3);\n  const vertical1 = new Vertical(line2);\n  const vertical2 = new Vertical(line4);")+ex()
c['loop_tri_nocon']=sk("  const l1 = line(0, 0, 10, 0);\n  const l2 = line(10, 0, 0, 10);\n  const l3 = line(0, 10, 0, 0);\n  const k1 = new Coincident(l1.end, l2.start);\n  const k2 = new Coincident(l2.end, l3.start);\n  const k3 = new Coincident(l3.end, l1.start);")+ex()
json.dump(c,open('build_r2.json','w'),indent=1)
