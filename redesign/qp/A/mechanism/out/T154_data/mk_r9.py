import sys,json,urllib.request,urllib.error
sys.path.insert(0,'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/tools')
import davinci_import_a as A, davinci_native_probe as P
A.KEY=A.load_key(); A.PID,A.BRANCH=P.PID,P.BR
pk=A.oid("native-probe/pkg")
ids={k:A.oid("t154/"+k) for k in ("spar","arm","asm")}
N='{ operation: "new", direction: "forward" }'
def tube(od,idm,L): return f"sketch s(front_plane) {{\n  const o = circle(0, 0, {od/2});\n  const i = circle(0, 0, {idm/2});\n}}\nconst body = new Extrude(s, {L}, {N});\n"
objs={ids["spar"]:dict(type="geometry",parent=pk,name="T154 spar tube",kind="code",data=tube(12,10,950)),
      ids["arm"]:dict(type="geometry",parent=pk,name="T154 arm tube",kind="code",data=tube(10,8,552.52)),
      ids["asm"]:dict(type="assembly",parent=pk,name="T154 asm probe",kind="code",data="")}
A.post("t154 objs",objs)
json.dump(ids,open('t154_ids.json','w'))
c,o=A.call("get asm","GET",f"/projects/{P.PID}/objects/{ids['asm']}?branch={P.BR}")
print(json.dumps(o)[:900])
