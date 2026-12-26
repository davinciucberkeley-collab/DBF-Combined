"""Read-only what-if on CALC-A-ENDURANCE (CL-A-CRUISE-AVAIL). Nothing is written to the repo."""
import json, sys, importlib.util
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.dont_write_bytecode = True
for p in (str(ROOT / "redesign" / "proofs"), str(ROOT / "redesign/qp/A/proofs")):
    sys.path.insert(0, p)
spec = importlib.util.spec_from_file_location("c1", ROOT / "redesign/qp/A/proofs/claims_a1_flight.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
g = json.load(open(ROOT / "redesign/qp/A/proofs/out/graph.json", encoding="utf-8"))
nodes = {n["id"]: n for n in g["nodes"]}
base = dict(nodes["CALC-A-ENDURANCE"]["input_values"])
need = nodes["CALC-A-CRUISE-NEED"]["outputs"]["need_s"]
f = getattr(m.endurance, "__wrapped__", m.endurance)
def run(**kw):
    a = dict(base); a.update(kw)
    r = f(**a)
    return r["cruise_s"] if isinstance(r, dict) else r
def row(name, **kw):
    m0 = kw.get("m", base["m"]); d0 = kw.get("der", base["der"])
    v = [run(**kw), run(**{**kw, "m": m0 * 1.03}), run(**{**kw, "der": d0 * 0.97}), run(**{**kw, "m": m0 * 1.03, "der": d0 * 0.97})]
    print("%-46s" % name, " ".join("%7.1f (%+5.1f%%)" % (x, 100 * (x / need - 1)) for x in v))
print("need %.1f s; base m %.4f kg pack %.2f Ah hover %.1f s derate %.2f (drag build-up, middle case, D-290)" % (need, base["m"], base["pack_ah"], base["hover_s"], base["der"]))
print("%-46s %s" % ("case", "nominal         mass+3%         thrust-3%       both"))
row("baseline")
for dm in (-20, -40, -60, -100):
    row("mass %+d g" % dm, m=base["m"] + dm / 1000)
for ah, dm in ((3.0, 0), (3.0, 20), (3.3, 30), (3.3, 50)):
    row("pack %.1f Ah, %+d g" % (ah, dm), pack_ah=ah, m=base["m"] + dm / 1000)
for h in (100, 150, 170):
    row("hover %d s" % h, hover_s=float(h))
for k in (0.71, 1.25):
    row("drag x %.2f" % k, items=[[r[0], r[1]] + [c * k for c in r[2:]] for r in base["items"]])
# break-even solves
def solve(key, lo, hi, target, extra=None):
    for _ in range(60):
        mid = (lo + hi) / 2
        kw = {key: mid}; kw.update(extra or {})
        x = run(**kw)
        if (x > target) == (run(**{key: hi, **(extra or {})}) > target): hi = mid
        else: lo = mid
    return mid
both = dict(der=base["der"] * 0.97)
print("pack Ah needed at same mass for pass at mass+3%% and thrust-3%%: %.2f" % solve("pack_ah", 2.8, 5.0, need, {"m": base["m"] * 1.03, **both}))
print("d cruise_s per gram: %.3f ; per mAh: %.4f ; per hover second: %.3f" % ((run(m=base["m"] + 0.01) - run()) / 10, (run(pack_ah=base["pack_ah"] + 0.1) - run()) / 100, run(hover_s=base["hover_s"] - 1) - run()))
