"""T-151B follow-up (conductor): grades between 35,000 and the cold-servo cap. Same method as t151b_grades.py: all 24 rows per grade."""
import json, os, multiprocessing as mp
import t151b_grades as G
if __name__ == "__main__":
    grades = {"37500": 37500., "40000": 40000., "42500": 42500., "44000": 44000.}
    tasks = [(g, f"{c} cf {cf}", k, 0.0124, 10.0, 0.020, cf, f*G.C12500*cst/12500.) for g, cst in grades.items() for cf in (0.25, 0.35) for (c, f) in G.CASES for k in ("kd", "nom", "hi")]
    with mp.Pool(6) as pool: res = pool.map(G.R.run_case, [(t[1],)+t[2:] for t in tasks])
    out = dict(servo={g: G.servo(c) for g, c in grades.items()}, flutter=[dict(grade=t[0], name=r["name"], corner=r["corner"], nunst=r["nunst"], band=r["band"], vmin=r["vmin"], kv=r["kv"]) for t, r in zip(tasks, res)])
    json.dump(out, open(os.path.join(G.HERE, "t151b_mid_raw.json"), "w"), indent=1)
    for g in grades:
        rows = [o for o in out["flutter"] if o["grade"] == g]
        s = out["servo"][g]
        print(g, "min onset all 24:", min(o["vmin"] for o in rows), "unstable pts max:", max(o["nunst"] for o in rows), "| servo 25C %.4f cold %.4f speed R2 %.4f" % (s["factor_25c"], s["factor_0c_real_arms"], s["speed_margin_R2_6V"]))
        for o in rows:
            if o["name"].startswith("E") : print("   ", o["name"], o["corner"], o["vmin"], o["nunst"])
