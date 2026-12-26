"""T-407: which verdicts change because a judging rule was changed after round FN6 had started (2026-12-24 16:54).
Every flight is judged twice: with the rules as they stood at the start (start_results_t353.py, start_final_t353.py) and with the rules of today (results_t353.py, final_t353.py).
usage: python -B -I rulediff_t353.py <tag pattern> [out name]   -> rulediff_<name>.json, rulediff_<name>.md"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import results_t353 as X, final_t353 as F, start_results_t353 as X0, start_final_t353 as F0
def set_card(log):
    """T-410 S8: both sets of rules judge against the limits of the round, otherwise a flight at a new edge of the window was "information" at the start and a lost miss cannot show"""
    F.set_card(log); F0.ROWS = F.ROWS; F0.MASS_FLY, F0.WIND, F0.LO, F0.HI, F0.WIND_HOVER = F.MASS_FLY, F.WIND, F.LO, F.HI, F.WIND_HOVER
def verdict(tag, M, T, count):
    """misses = None: the flight is information, no limit counts"""
    g, o = T.judge(tag) if hasattr(T, "judge") else (T.group(M.load(os.path.join(M.RUNS, tag))), M.one(tag)); return dict(group=g, misses=sorted({f[1] for f in o["fails"] if count(f[1], g)}) if g in T.COUNTS else None)
def change(a, b):
    n = lambda x: "information" if x["misses"] is None else "miss" if x["misses"] else "pass"
    return "%s -> %s" % (n(a), n(b)) if n(a) != n(b) else "miss for another reason" if a["misses"] != b["misses"] else ""
def compare(tag): a = verdict(tag, X0, F0, lambda k, g: F0.counting(k)); b = verdict(tag, X, F, F.counting); return dict(run=tag, start=a, now=b, change=change(a, b))
if __name__ == "__main__":
    pat = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else pat.split("_")[0]; out = []; bad = []
    lg = os.path.join(X.H, "..", "T336_sims", "sitl_%s.log" % pat.split("_")[0]); set_card(open(lg, encoding="utf-8", errors="replace").read() if os.path.exists(lg) else "")      # the limits of the round
    for d in F.collect(pat):
        t = os.path.basename(d)
        if not os.path.exists(os.path.join(d, "result.json")) or not os.path.exists(os.path.join(d, "case.fwd.csv")): continue
        try: out.append(compare(t))
        except Exception as e: bad.append((t, repr(e)[:160]))
    json.dump(dict(flights=out, not_judged=bad), open(os.path.join(X.H, "rulediff_%s.json" % name), "w"), indent=0); ch = [o for o in out if o["change"]]; s = lambda v: "information (%s)" % v["group"] if v["misses"] is None else "; ".join(v["misses"]) or "pass"; k = lambda w: sum(bool(o[w]["misses"]) for o in out)
    L = ["%d flights judged with both sets of rules. Flights with a miss that counts: %d with the rules of the start, %d with the rules of today. Verdict or reason changed: %d. Could not be judged: %s." % (len(out), k("start"), k("now"), len(ch), "; ".join("%s (%s)" % b for b in bad) or "none"), "",
         "| Flight | Change | Rules of the start | Rules of today |", "|---|---|---|---|"] + ["| `%s` | %s | %s | %s |" % (o["run"], o["change"], s(o["start"]), s(o["now"])) for o in ch]
    open(os.path.join(X.H, "rulediff_%s.md" % name), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("\n".join(L))
