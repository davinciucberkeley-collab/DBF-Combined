"""T-196: build the plane design apply edit list (run with the hangar python, -I -B). Reads only."""
import yaml,re
R="C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/"
D=R+"redesign/qp/A/mechanism/out/T196_data/"
f=yaml.safe_load(open("designs/concept-a-reborn/plane.yaml"))
m=yaml.safe_load(open(D+"main_plane.yaml")); p=yaml.safe_load(open(D+"pr16_plane.yaml"))
g={}; exec(open(R+"redesign/qp/A/cad/a_build_steps.py",encoding="utf-8").read(),g); BY=g["BY_ID"]
E=[]; log=[]
# 1 zero-qty BOM line (same as T-162)
E.append({"remove":"bom.items[r09]"})
# 2 description: PR16 / D-283 text (ours, current); main's is the D-264 text
E.append({"set":"description","value":p["description"]})
# 3 verified records: keep main's newer vendor read where unit price agrees and fresh record is not newer
fb={i["id"]:i for i in f["bom"]["items"]}
for i in m["bom"]["items"]:
    k=i["id"]; v=i.get("verified") or {}
    if k in fb and str(v.get("by","")).startswith("W35-S2") and abs(fb[k]["unit_cost_usd"]-i["unit_cost_usd"])<1e-9 and fb[k]["verified"]["date"]<=v["date"]:
        E.extend([{"set":f"bom.items[{k}].verified.by","value":v["by"]},{"set":f"bom.items[{k}].verified.date","value":v["date"]},{"set":f"bom.items[{k}].verified.method","value":v["method"]},{"add":f"bom.items[{k}].verified.evidence","value":v["evidence"]}]); log.append(("kept main verified",k,v["date"],fb[k]["verified"]["date"]))
    elif k in fb and str(v.get("by","")).startswith("W35-S2"):
        log.append(("main webfetch NOT kept",k,"price" if abs(fb[k]["unit_cost_usd"]-i["unit_cost_usd"])>1e-9 else "fresh read not older",i["unit_cost_usd"],fb[k]["unit_cost_usd"],fb[k]["verified"]["date"]))
# 4 assembly: drop duplicate placements (bench steps A2b,A3,A4,A5 repeat the spar and plugs that A2 adds) and renumber
seq=f["assembly"]["sequence"]
# no CLI verb removes a sequence element (apply: "remove by index is not supported"; set on a list of dicts refused), so the importer's 49 steps and its 6 duplicate placements stay.
for i,s in enumerate(seq):
    sid=s["note"].split(":")[0].strip()
    if sid in BY:
        r=BY[sid]; E.append({"set":f"assembly.sequence[{i}].note","value":f"{sid}: {r['title']} | {r['line']} | Check: {r['check']}"}); E.append({"add":f"assembly.sequence[{i}].tool","value":r["tools"]}); log.append(("text",sid))
    else: log.append(("no a_build_steps record, note kept",sid))
yaml.safe_dump(E,open(D+"edits.yaml","w"),sort_keys=False,allow_unicode=True,width=200)
open(D+"make_edits_log.txt","w").write("\n".join(map(str,log)))
print(len(E),"edits"); print("\n".join(map(str,[l for l in log if l[0]!="text"])))
