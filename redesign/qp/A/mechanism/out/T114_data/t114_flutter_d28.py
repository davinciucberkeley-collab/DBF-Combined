"""T-114: damper x2.8 (35,000 cSt, a stock diff-oil grade, EST) with lead 10.0 and 12.8 g, 2-ply elevon 12.4 g, all corners, B hot / E half-fill (the governing cases), cf 0.25 / 0.35.
Reason: x4 passes flutter (flutter_d4_t114.md) but fails CL-A-SERVO-FACTOR / -COLD (T114_report.md Continuation). Output flutter_d28_t114.md."""
import os, sys, multiprocessing as mp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'structures')))
import fixes2_run as R
C1 = 2.8 * 1.0297e-3
if __name__ == "__main__":
    tasks = [(f"lead {ld} {c} cf {cf}", k, 0.0124, ld, 0.020, cf, f * C1) for ld in (10.0, 12.8) for cf in (0.25, 0.35) for (c, f) in (("B hot", 0.6), ("E half", 0.3)) for k in ("kd", "nom", "hi")]
    with mp.Pool(12) as pool: res = pool.map(R.run_case, tasks)
    L = ["| case | corner | f_h / f_a | verdict | band | zeta | onset |", "|---|---|---|---|---|---|---|"] + [R.fmt(r) for r in res]
    for ld in (10.0, 12.8):
        rr = [r for r in res if r["name"].startswith(f"lead {ld} ")]
        L.append("lead %.1f: all PASS %s, lowest onset %.1f m/s" % (ld, all(r["nunst"] == 0 for r in rr), min(r["vmin"] for r in rr)))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flutter_d28_t114.md"), "w").write("\n".join(L)); print("\n".join(L[-2:]))
