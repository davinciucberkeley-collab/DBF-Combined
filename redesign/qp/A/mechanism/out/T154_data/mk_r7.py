import json
T=json.load(open('plate_topo.json'))
N='{ operation: "new", direction: "forward" }'
def ex(n='s',d=5,o=N,v='body'): return f"const {v} = new Extrude({n}, {d}, {o});"
def sk(body,n='s',p='front_plane'): return f"sketch {n}({p}) {{\n{body}\n}}\n"
plate=sk("  const r = rect(-20, -20, 40, 40);")+ex()+"\n"
F6=T['body_face6']; F5=T['body_face5']; E1=T['body_edge1']
c={}
c['face_sketch']=plate+f"sketch s2({F6}) {{\n  const c = circle(0, 0, 5);\n}}\nconst b2 = new Extrude(s2, 10, {{ operation: \"add\", direction: \"forward\", target: body }});"
c['face_sketch_rev']=plate+f"sketch s2({F6}) {{\n  const c = circle(0, 0, 5);\n}}\nconst b2 = new Extrude(s2, 10, {{ operation: \"add\", direction: \"reverse\", target: body }});"
c['face_sketch_cut']=plate+f"sketch s2({F5}) {{\n  const c = circle(5, 5, 3);\n}}\nconst b2 = new Extrude(s2, 2, {{ operation: \"cut\", direction: \"forward\", target: body }});"
c['fillet_edge']=plate+"const f = fillet(body, 2, { edges: ["+E1+"] });"
c['chamfer_edge']=plate+"const f = chamfer(body, 1, { edges: ["+E1+"] });"
c['arc_semi']=sk("  const a1 = arc(10, 0, 0, 10, -10, 0);\n  const l1 = line(-10, 0, 10, 0);\n  const k1 = new Coincident(a1.end, l1.start);\n  const k2 = new Coincident(l1.end, a1.start);")+ex()
c['arc_c_r']=sk("  const a1 = arc(0, 0, 10, 0, 180);")+ex()
c['arc_semi_nocon']=sk("  const a1 = arc(10, 0, 0, 10, -10, 0);\n  const l1 = line(-10, 0, 10, 0);")+ex()
c['spline_closed']=sk("  const sp = spline([[0,0],[10,5],[20,0],[10,-5]], { closed: true });")+ex()
c['spline_line']=sk("  const sp = spline([[0,0],[10,5],[20,0]]);\n  const l1 = line(20, 0, 0, 0);\n  const k1 = new Coincident(sp.end, l1.start);\n  const k2 = new Coincident(l1.end, sp.start);")+ex()
c['spline_two']=sk("  const up = spline([[0,0],[10,5],[20,0]]);\n  const lo = spline([[20,0],[10,-3],[0,0]]);\n  const k1 = new Coincident(up.end, lo.start);\n  const k2 = new Coincident(lo.end, up.start);")+ex()
c['spline_through']=sk("  const sp = spline([[0,0],[10,5],[20,0]], { through: true, degree: 3 });\n  const l1 = line(20, 0, 0, 0);\n  const k1 = new Coincident(sp.end, l1.start);\n  const k2 = new Coincident(l1.end, sp.start);")+ex()
c['point_a']=sk("  const p = point(1, 2);\n  const c = circle(0,0,3);")+ex()
c['svg_top']='const prof = svg("M0 0 L10 0 L10 10 L0 10 Z");\n'+ex('prof')
c['svg_sketch']=sk('  const p = svg("M0 0 L10 0 L10 10 L0 10 Z");')+ex()
c['svg_import']='const prof = importSvg("<svg xmlns=\\"http://www.w3.org/2000/svg\\"><path d=\\"M0 0 L10 0 L10 10 L0 10 Z\\"/></svg>");\n'+ex('prof')
c['svg_cls']='const prof = new SVG("M0 0 L10 0 L10 10 L0 10 Z");\n'+ex('prof')
c['place_a']=plate+"body.place({ position: [10, 0, 0] });"
c['place_b']=plate+"instance.place({ position: [10, 0, 0] });"
c['place_c']=plate+"instance.fix();"
c['color']=plate+'colorOverride({ color: "#ff0000" });'
c['place_import']='const a = importShape(external("e137e088-e905-4197-acae-58cd7c177378"));\ninstance.place({ position: [10, 0, 0] });'
c['use_sketch']=sk("  const r = rect(-20,-20,40,40);\n  const u = use(r);")+ex()
json.dump(c,open('build_r7.json','w'),indent=1)
