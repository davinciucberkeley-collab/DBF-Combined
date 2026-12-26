"""T-432: which verdicts of a round change with R32 and R33 (review T-429). Judges every flight with the signed scripts of round FN7 (before432_*.py, md5 1638994d and 056ad74d) and with those of today.
usage: python -B -I rulediff_t432.py 'FN7_*' [name]   -> rulediff_t432_<name>.json, prints every change"""
import json, os, sys, types
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import results_t353 as X, final_t353 as F, before432_results_t353 as X0
s = open(os.path.join(H, "before432_final_t353.py"), encoding="utf-8").read(); a = "import results_t353 as X"; assert s.count(a) == 1
F0 = types.ModuleType("F0"); F0.__file__ = os.path.join(H, "before432_final_t353.py"); exec(compile(s.replace(a, "import before432_results_t353 as X"), F0.__file__, "exec"), F0.__dict__)
def verdict(tag, T): g, o = T.judge(tag); return dict(group=g, misses=sorted({f[1] for f in o["fails"] if T.counting(f[1], g)}) if g in T.COUNTS else None)
if __name__ == "__main__":
    pat = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else pat.split("_")[0]; log = open(os.path.join(H, "..", "T336_sims", "sitl_%s.log" % name), encoding="utf-8", errors="replace").read(); F.set_card(log); F0.set_card(log); out = []; bad = []
    for d in F.collect(pat):
        t = os.path.basename(d)
        if not os.path.exists(os.path.join(d, "result.json")) or not os.path.exists(os.path.join(d, "case.fwd.csv")): continue
        try: out.append(dict(run=t, before=verdict(t, F0), now=verdict(t, F)))
        except Exception as e: bad.append((t, repr(e)[:160]))
    n = lambda k: sum(bool(o[k]["misses"]) for o in out); ch = [o for o in out if o["before"] != o["now"]]
    json.dump(dict(flights=out, not_judged=bad), open(os.path.join(H, "rulediff_t432_%s.json" % name), "w"), indent=0)
    print(len(out), "flights compared, not judged", bad, "| flights with a miss before", n("before"), "now", n("now"), "| changed", len(ch))
    for o in ch: print(o["run"], "|", o["before"]["misses"], "->", o["now"]["misses"])
