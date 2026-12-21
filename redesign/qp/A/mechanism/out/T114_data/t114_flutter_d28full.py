"""T-114 / D-271 confirmation: 2-ply glass elevon 12.4 g (EST), lead 10.0 g, damper fluid x2.8 (DMP_C x2.8: 35,000 cSt for 12,500 cSt; cold 0 C x1.71 from the PDMS VTC 0.60 + Arrhenius, Dow XIAMETER PMX-0210 data sheet, same hardware;
c scales with viscosity, EST), all corners, cases B hot (x0.6), C nominal, D cold (x2), E half-fill (x0.3) of the NEW damper, elevon CG fraction 0.25 (T-077
convention) and 0.35 (EST, glass skin moves the CG aft). Limit: no instability <= 28.8 m/s (1.2 VD). Output flutter_d28full_t114.md."""
import os, sys, multiprocessing as mp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'structures')))
import fixes2_run as R
C1 = 2.8 * 1.0297e-3
if __name__ == "__main__":
    tasks = [(f"{c} cf {cf}", k, 0.0124, 10.0, 0.020, cf, f * C1) for cf in (0.25, 0.35) for (c, f) in (("B hot", 0.6), ("C nominal", 1.0), ("D cold", 1.71), ("E half", 0.3)) for k in ("kd", "nom", "hi")]
    with mp.Pool(8) as pool: res = pool.map(R.run_case, tasks)
    L = ["| case | corner | f_h / f_a | verdict | band | zeta | onset |", "|---|---|---|---|---|---|---|"] + [R.fmt(r) for r in res]
    L.append(""); L.append("All PASS: %s; lowest onset %.1f m/s" % (all(r["nunst"] == 0 for r in res), min(r["vmin"] for r in res)))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flutter_d28full_t114.md"), "w").write("\n".join(L)); print("\n".join(L[-1:]))
