import yaml,sys
D="C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/redesign/qp/A/mechanism/out/T196_data/"
m,p,f=[yaml.safe_load(open(D+n)) for n in("main_plane.yaml","pr16_plane.yaml","fresh_import_plane.yaml")]
for n,d in(("main",m),("pr16",p),("fresh",f)):
    seq=d["assembly"]["sequence"]; ids=[x for s in seq for x in s["add"]]
    tot=sum(i["qty"]*i["unit_cost_usd"] for i in d["bom"]["items"])
    print(n,"comps",len(d["components"]),"att",len(d["attachments"]),"bom",len(d["bom"]["items"]),round(tot,2),"steps",len(seq),"placed",len(ids),"uniq",len(set(ids)))
    print("  req",d["requirements"])
print(f["description"][:300])
fb={i["id"]:i for i in f["bom"]["items"]}; pb={i["id"]:i for i in p["bom"]["items"]}
print("fresh vs pr16 bom diffs:")
for k in sorted(set(fb)|set(pb)):
    if fb.get(k)!=pb.get(k): print(k, {x:(pb.get(k,{}).get(x),fb.get(k,{}).get(x)) for x in set(fb.get(k,{}))|set(pb.get(k,{})) if fb.get(k,{}).get(x)!=pb.get(k,{}).get(x)})
print([ (c["id"],c.get("propulsion",{}).get("max_thrust_n")) for c in f["components"] if c["id"].startswith("prp-001")])
print([k for k in f if k not in m])
print(f["assembly"]["sequence"][0]); print(f["assembly"]["sequence"][2])
