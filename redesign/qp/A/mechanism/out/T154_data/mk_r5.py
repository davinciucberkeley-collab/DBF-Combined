import json
N='{ operation: "new", direction: "forward" }'
def ex(n='s',d=5,o=N,v='body'): return f"const {v} = new Extrude({n}, {d}, {o});"
def sk(body,n='s',p='front_plane'): return f"sketch {n}({p}) {{\n{body}\n}}\n"
plate=sk("  const r = rect(-20, -20, 40, 40);")+ex()+"\n"
prof=sk("  const r = rect(5, 0, 5, 10);")
c={}
c['rev_f']=prof+"const rv = new Revolve(s, 360, path.line([0,0,0],[0,0,1]), "+N+");"
c['rev_g']=prof+"const rv = new Revolve(s, 360, [[0,0,0],[0,0,1]], "+N+");"
c['rev_h']=prof+"const rv = new Revolve(s, 360, { origin: [0,0,0], direction: [0,0,1] }, "+N+");"
c['rev_i']=prof+"const rv = new Revolve(s, 360, vec3(0,0,1), "+N+");"
c['rev_j']=prof+"const rv = new Revolve(s, 360, [0,0,0], "+N+");"
c['rev_k']=prof+"const rv = new Revolve(s, 360, [0,0,1,0,0,0], "+N+");"
c['rev_l']=prof+"const rv = new Revolve(s, 360, [0mm,0mm,1mm], "+N+");"
c['hole_opts']=plate+"const f = hole(body, { diameter: 5, at: [0, 0], depth: 5 });"
c['hole_opts2']=plate+"const f = hole(body, { diameter: 5, at: [0, 0, 0], axis: [0,-1,0], depth: 5 });"
c['sweep_line']=sk("  const r = circle(0,0,5);")+"const f = sweep(s, path.line([0,0,0],[0,-50,0]), "+N+");"
c['sweep_pts']=sk("  const r = circle(0,0,5);")+"const f = sweep(s, [[0,0,0],[0,-50,0]], "+N+");"
c['loft_arr']=sk("  const r = rect(-10,-10,20,20);")+sk("  const r = rect(-5,-5,10,10);",'s2')+"const f = loft([s, s2], "+N+");"
c['loft_arr0']=sk("  const r = rect(-10,-10,20,20);")+sk("  const r = rect(-5,-5,10,10);",'s2')+"const f = loft([s, s2]);"
c['plane_fn']="const p2 = plane([0,0,10],[0,0,1]);\n"+sk("  const r = rect(10, 20);",'s','p2')+ex()
c['plane_path']="const p2 = path.plane([0,0,10],[0,1,0]);\n"+sk("  const r = rect(10, 20);",'s','p2')+ex()
c['translate']=plate+"const m = translate(body, [10,0,0]);"
c['translate2']=plate+"const m = move(body, 10, 0, 0);"
c['rotate']=plate+"const m = rotate(body, [0,0,1], 90);"
c['union']=plate+sk("  const c = circle(0,0,5);",'h')+ex('h',10,N,'b2')+"\nconst u = union(body, b2);"
c['add_target']=plate+sk("  const c = circle(0,0,5);",'h')+"const b2 = new Extrude(h, 10, { operation: \"add\", direction: \"reverse\", target: body });"
c['intersect_target']=plate+sk("  const c = circle(0,0,5);",'h')+"const b2 = new Extrude(h, 10, { operation: \"intersect\", direction: \"forward\", target: body });"
c['fillet_body_edge']=plate+"const f = fillet(body, 2, { edges: [] });"
c['param_list']="const w = parameter(10, 1, 100, 1);\nconst t = parameter(0.5, 0.1, 2, 0.1);\n"+sk("  const r = rect(w, 2*w);")+ex('s','t')
c['param_expr']="const w = parameter(10, 1, 100, 1);\n"+sk("  const r = rect(w, w * 2 + 1);")+ex('s','w / 2')
json.dump(c,open('build_r5.json','w'),indent=1)
