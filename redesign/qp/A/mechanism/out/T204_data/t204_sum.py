import sys, os, json
os.environ["PYTHONDONTWRITEBYTECODE"]="1"; sys.dont_write_bytecode=True
import yaml
HG = sys.argv[1]; CAD = sys.argv[2]; OUT = sys.argv[3]
d = yaml.safe_load(open(HG))
hang = {}
for c in d["components"]:
    hang[c["id"].upper()] = float(c.get("mass_g", 0) or 0)
print("hangar components", len(hang), "sum g", round(sum(hang.values()), 4))
keys = set()
for c in d["components"]:
    keys |= set(c)
print("component keys", sorted(keys))
sys.path.insert(0, CAD)
import a_model as m
ours = {k.upper(): float(p["mass_g"]) for k, p in m.PARTS.items()}
print("ours parts", len(ours), "sum g", round(sum(ours.values()), 4))
rows = []
for k in sorted(set(hang) | set(ours)):
    h, o = hang.get(k), ours.get(k)
    if h is None or o is None or abs(h - o) > 1e-9:
        rows.append((k, h, o))
print("differences", len(rows))
for r in rows: print(r)
json.dump({"hang": hang, "ours": ours}, open(OUT, "w"), indent=1)
