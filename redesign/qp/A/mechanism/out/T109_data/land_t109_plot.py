"""Explorer X1 (2026-12-02): foot-force time history of the CURRENT landing basis (D-267 / T-109): 1.918 kg EST, flying CG 26.87 mm, foam plateau
Fp 37.5 N, zeta 0.02 (the worst-stroke corner of land_t109.txt: 19.77 mm), stroke limit 20 mm, rib 25x23. Same simulate() call as land_t109.py job(),
with trace=True, for two of its ten cases. Writes ../T109_plots/landing_d267_1918kg-dark.png / -light.png (site/plotstyle.py).
usage (repo root): python -I redesign/qp/A/mechanism/out/T109_data/land_t109_plot.py"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SA = os.path.abspath(os.path.join(HERE, "..", "..", "..", "structures"))
SITE = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "site"))
OUT = os.path.abspath(os.path.join(HERE, "..", "T109_plots"))
os.makedirs(OUT, exist_ok=True)
os.environ.update(LAND_MASS_KG="1.918", LAND_MASS_MODEL="cad", LAND_PART_TABLE=os.path.join(HERE, "..", "T097_data", "cad_part_table_t097.json"),
                  LAND_RIB_OD="0.025", LAND_RIB_ID="0.023")
sys.path.insert(0, SA)
sys.path.insert(0, SITE)
import landing_a as L          # noqa: E402
import plotstyle               # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

CG, FP, ZETA = 26.87, 37.5, 0.02
CASES = {"hard level": dict(v_sink=1.2), "hard 10 narrow + drift .5": dict(v_sink=1.2, th_n=10, drift=0.5, drift_dir=0.0)}
RES = {n: L.simulate(Fp=FP, s_max=0.020, zeta=ZETA, cgdx=(CG - 22.049) * 1e-3, trace=True, T=0.6, **kw) for n, kw in CASES.items()}


def fig_():
    fig, ax = plt.subplots(len(CASES), 1, figsize=(8, 6), sharex=True)
    for a, (n, r) in zip(ax, RES.items()):
        tr = r["trace"]
        t = np.arange(len(tr)) * 1e-4
        for i in range(4):
            a.plot(t, np.abs(tr[:, 3 * i]), label=f"foot {i + 1}")
        a.set_ylabel("foot normal force (N)")
        a.set_title(f"{n}: stroke max {r['dmax_mm'].max():.1f} mm (limit 20), n {r['n_peak']:.1f} g (limit 12)", fontsize=9)
        a.grid(alpha=0.6)
        a.legend(fontsize=7, ncol=4)
    ax[-1].set_xlabel("time from first touch (s)")
    fig.suptitle("Current basis (D-267): 1.918 kg EST, CG 26.87 mm, foam plateau 37.5 N, zeta 0.02\nlanding_a rigid-body dynamics, EST foam", fontsize=11)
    fig.tight_layout()
    return fig


plotstyle.save(fig_, os.path.join(OUT, "landing_d267_1918kg"))
for n, r in RES.items():
    print(f"{n}: stroke {r['dmax_mm'].max():.2f} mm, n {r['n_peak']:.2f} g")
