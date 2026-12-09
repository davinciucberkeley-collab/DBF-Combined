import json
N='{ operation: "new", direction: "forward" }'
def ex(n='s',d=5,o=N,v='body'): return f"const {v} = new Extrude({n}, {d}, {o});"
def sk(body,n='s',p='front_plane'): return f"sketch {n}({p}) {{\n{body}\n}}\n"
plate=sk("  const r = rect(-20, -20, 40, 40);")+ex()+"\n"
c={}
c['rev_a']=sk("  const r = rect(5, 0, 5, 10);")+"const rv = new Revolve(s, 360, 'x', "+N+");"
c['rev_b']=sk("  const r = rect(5, 0, 5, 10);\n  const ax = line(0,0,0,10);")+"const rv = new Revolve(s, 360, ax, "+N+");"
c['rev_c']=sk("  const r = rect(5, 0, 5, 10);\n  const ax = line(0,0,0,10);")+"const rv = new Revolve(s, 360, s.ax, "+N+");"
c['rev_d']=sk("  const r = rect(5, 0, 5, 10);")+"const rv = new Revolve(s, 360, 'z', "+N+");"
c['rev_e']=sk("  const r = rect(5, 0, 5, 10);")+"const rv = new Revolve(s, 360, [0,0,1], "+N+");"
c['fillet_fn']=plate+"const f = fillet(body, 2);"
c['chamfer_fn']=plate+"const f = chamfer(body, 2);"
c['hole_fn']=plate+"const f = hole(body, 5);"
c['loft_fn']=sk("  const r = rect(-10,-10,20,20);")+sk("  const r = rect(-5,-5,10,10);",'s2','top_plane')+"const f = loft(s, s2);"
c['sweep_fn']=sk("  const r = circle(0,0,5);")+"const f = sweep(s, s);"
c['shell_cls']=plate+"const f = new Shell(body, 1);"
c['pattern_cls']=plate+"const f = new LinearPattern(body, 2, 10);"
c['mirror_cls']=plate+"const f = new Mirror(body, front_plane);"
c['fillet_opts']=plate+"const f = new Fillet(body, 2, {});"
c['plane_off_arg']="sketch s(front_plane, 10) {\n  const r = rect(10, 20);\n}\n"+ex()
c['plane_off_obj']="sketch s(front_plane, { offset: 10 }) {\n  const r = rect(10, 20);\n}\n"+ex()
c['plane_plus']="sketch s(front_plane + 10) {\n  const r = rect(10, 20);\n}\n"+ex()
c['unit_mm']=sk("  const r = rect(10mm, 20mm);")+ex()
c['extrude_sketch_on_face']=plate+"sketch s2(body.face1) {\n  const r = rect(5,5);\n}\n"+ex('s2',3,'{ operation: "add", direction: "forward", target: body }','b2')
c['extrude_dist_target_through']=plate+sk("  const c = circle(0,0,3);",'h')+"const h1 = new Extrude(h, 10, { operation: \"cut\", direction: \"symmetric\", target: body });"
c['two_cuts']=plate+sk("  const c = circle(-10,-10,2);\n  const d = circle(10,10,2);",'h')+"const h1 = new Extrude(h, 5, { operation: \"cut\", direction: \"forward\", target: body });"
c['spline_closed']=sk("  const l = line(0,0,20,0);\n  const sp = spline([[20,0],[10,8],[0,0]]);")+ex()
c['spline_fit']=sk("  const sp = spline([[20,0],[10,8],[0,0]], true);")+ex()
c['arc_loop']=sk("  const l1 = line(0,0,20,0);\n  const a1 = arc(20,0,0,0,10,10);\n  const k = new Coincident(l1.end, a1.start);")+ex()
c['arc_loop2']=sk("  const l1 = line(-10,0,10,0);\n  const a1 = arc(10,0,-10,0,0,10);")+ex()
c['circle_dim']=sk("  const c = circle(0,0,5);\n  const d = new Dimension(c, 10);")+ex()
json.dump(c,open('build_r4.json','w'),indent=1)
