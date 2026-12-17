"""T-114 conductor sweep (2026-12-02): which elevon skin / lead / damper combination passes flutter (worst corner kd, hot B and half-fill E cases).
Same section model as t114_flutter.py (fixes2_run.run_case); cf = elevon CG fraction of chord passed to setup() (0.25 in the T-077 runs;
EST here: 1-ply glass 0.30, 2-ply 0.35, as the uniform skin moves the CG aft of the foam wedge). Damper scale k multiplies DMP_C 1.0297e-3."""
import os, sys, multiprocessing as mp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'structures')))
import fixes2_run as R
C0 = 1.0297e-3
V = [("1ply lead10 d1", 0.0085, 10.0, 0.30, 1.0), ("1ply lead12.8 d1", 0.0085, 12.8, 0.30, 1.0), ("1ply lead10 d1.5", 0.0085, 10.0, 0.30, 1.5),
     ("2ply lead15.6 d1", 0.0124, 15.6, 0.35, 1.0), ("2ply lead10 d2", 0.0124, 10.0, 0.35, 2.0), ("2ply lead15.6 d1.5", 0.0124, 15.6, 0.35, 1.5),
     ("base 6.7 lead10 d1 cf.25", 0.0067, 10.0, 0.25, 1.0)]
if __name__ == "__main__":
    tasks = [(f"{n} | {c}", "kd", me, ld, 0.020, cf, f * k * C0) for (n, me, ld, cf, k) in V for (c, f) in (("B hot", 0.6), ("E half", 0.3))]
    with mp.Pool(7) as pool: res = pool.map(R.run_case, tasks)
    L = ["| variant / case | corner | f_h / f_a | verdict | band | zeta | onset |", "|---|---|---|---|---|---|---|"] + [R.fmt(r) for r in res]
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flutter_sweep_t114.md"), "w").write("\n".join(L)); print("\n".join(L))
