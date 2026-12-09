import json
N='{ operation: "new", direction: "forward" }'
plate="sketch s(front_plane) {\n  const r = rect(-20, -20, 40, 40);\n}\nconst body = new Extrude(s, 5, "+N+");"
json.dump({'plate':plate,'plate2':plate},open('build_r7a.json','w'))
