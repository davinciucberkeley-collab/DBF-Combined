"""T-122 pass check (stdlib). Usage: python -I tools/check_mfg_strategy.py
Loads redesign/qp/A/BOM-A.csv (the machine-readable BOM read by bom_a.py) and redesign/qp/A/out/mfg_strategy.json; exit 1 on any failure."""
import csv, json, os, sys
from decimal import Decimal as D
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "redesign", "qp", "A")
FIELDS = ["id", "name", "qty", "spec", "unit_cost", "total_cost", "supplier_or_method", "class", "lead_time",
          "reusable_after_crash", "replacement_cost", "design_dependencies", "readiness", "order"]
CLASSES = {"purchased", "manufactured-at-Jacobs", "3d-printed", "consumable", "test-gear", "shipping-tax"}
READY = {"READY", "LONG-LEAD", "NEEDS-VALIDATION", "HOLD", "TEST-PRINT"}
errs = []
def c(x): return D(str(x)).quantize(D("0.01"))
try:
    bom = list(csv.DictReader(open(os.path.join(A, "BOM-A.csv"), encoding="utf-8")))
    js = json.load(open(os.path.join(A, "out", "mfg_strategy.json"), encoding="utf-8"))
except Exception as e:
    print("FAIL: cannot load inputs:", e); sys.exit(1)
lines = js.get("lines", [])
ids = [l.get("id") for l in lines]
for r in bom:
    n = ids.count(r["id"])
    if n != 1: errs.append(f"BOM id {r['id']} appears {n} times in JSON")
for i in set(ids) - {r["id"] for r in bom}: errs.append(f"JSON id {i} not in BOM")
bom_total = sum(c(D(r["qty"]) * D(r["unit_usd"])) for r in bom)
by_id = {l["id"]: l for l in lines if "id" in l}
if sum(c(l.get("total_cost", 0)) for l in lines) != bom_total:
    errs.append(f"line totals {sum(c(l.get('total_cost', 0)) for l in lines)} != BOM total {bom_total}")
for l in lines:
    for f in FIELDS:
        if f not in l or str(l[f]).strip() == "": errs.append(f"{l.get('id')}: field {f} empty")
    if l.get("class") not in CLASSES: errs.append(f"{l.get('id')}: bad class {l.get('class')}")
    if l.get("readiness") not in READY: errs.append(f"{l.get('id')}: bad readiness {l.get('readiness')}")
for name, s in js.get("scenarios", {}).items():
    m = s.get("members", {})
    if c(s.get("total", -1)) != sum(c(v) for v in m.values()): errs.append(f"scenario {name}: total != member sum")
    for i, v in m.items():
        if i not in by_id or c(v) > c(by_id[i]["total_cost"]) or c(v) < 0: errs.append(f"scenario {name}: member {i} bad cost {v}")
if not js.get("scenarios"): errs.append("no scenarios")
print("\n".join(errs) if errs else f"PASS: {len(bom)} BOM lines, goods ${bom_total}, {len(js['scenarios'])} scenarios")
sys.exit(1 if errs else 0)
