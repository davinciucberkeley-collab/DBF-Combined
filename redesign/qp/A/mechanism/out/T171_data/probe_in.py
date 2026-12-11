import json
S={}
S['P1_top_plane']='''sketch s(top_plane) { const r = rect(10, 20, 5, 5); }
const b = new Extrude(s, 4, { operation: "new", direction: "symmetric" });
'''
S['P2_disjoint_add']='''sketch s(front_plane) { const r = rect(0, 0, 5, 5); }
const b = new Extrude(s, 4, { operation: "new", direction: "symmetric" });
sketch t(front_plane) { const q = rect(20, 0, 5, 5); }
const c = new Extrude(t, 4, { operation: "add", direction: "symmetric", target: b });
sketch u(front_plane) { const q2 = rect(0, 0, 5, 5); }
const d = new Extrude(u, 2, { operation: "cut", direction: "symmetric", target: c });
'''
json.dump(S,open('probe_in.json','w'),indent=1)
