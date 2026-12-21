"""T-142 stage 3: rib-root RF envelope as structures_a.py s5 (21 cases x zeta 0.02 / 0.05 / 0.10 x mu 0.40 / 0.30; rib 25x23, rigid-body landing_a rib_rf, x2.23 DAF),
with the CURRENT drawn 33 mm pad (landing_a default x_foot = X_GROUND 0.3405) at mass 1.9625 kg, plateau 37.5 N / usable stroke 22 mm (D-277 / D-243 foam corner), CAD part table cad_part_table_d279.json,
CG as landing_a (flying CG via cgdx 0, forward as drawn).  Not structures_a.py itself (it writes structures_run.md and uses the T-083 analysis pad).
python -I rib_d279.py <out.json> [nproc]"""
import sys, os, json, math
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); SA = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'structures'))
S_ = math.pi/2
CASES = [("hard level", dict(v_sink=1.2)), ("hard 10 narrow", dict(v_sink=1.2, th_n=10)), ("hard 10 narrow neg", dict(v_sink=1.2, th_n=-10)),
         ("hard 10 wide", dict(v_sink=1.2, th_w=10)), ("hard 7/7 combo", dict(v_sink=1.2, th_n=7, th_w=7)),
         ("hard 10 narrow + drift .5", dict(v_sink=1.2, th_n=10, drift=0.5, drift_dir=0.0)), ("hard 10 wide + drift .5 y", dict(v_sink=1.2, th_w=10, drift=0.5, drift_dir=S_)),
         ("normal level .5", dict(v_sink=0.5)), ("normal 10 narrow .5", dict(v_sink=0.5, th_n=10)), ("normal 10 wide .5 + drift", dict(v_sink=0.5, th_w=10, drift=0.5, drift_dir=S_))]
for n_, lean, lat, sink in (("Tb_h5", 16.5, 0.09, 0.31), ("Ta_h5", 18.8, 0.11, 0.30), ("Z5_b45", 17.2, 0.21, 0.32), ("Lb_5e", 12.1, 0.45, 0.32), ("Z5_gb45", 11.0, 0.50, 0.32)):
    CASES.append((f"SITL {n_} wide (y drift)", dict(v_sink=sink, th_w=lean, drift=lat, drift_dir=S_)))
    CASES.append((f"SITL {n_} narrow (z drift)", dict(v_sink=sink, th_n=lean, drift=lat, drift_dir=0.0)))
CASES.append(("hard 16 wide + drift .5 y", dict(v_sink=1.2, th_w=16, drift=0.5, drift_dir=S_)))


def job(a):
    zeta, mu, name, kw = a
    os.environ.update(LAND_MASS_KG="1.9625", LAND_MASS_MODEL="cad", LAND_PART_TABLE=os.path.join(HERE, "cad_part_table_d279.json"), LAND_RIB_OD="0.025", LAND_RIB_ID="0.023")
    sys.path.insert(0, SA)
    import landing_a as L
    r = L.simulate(Fp=37.5, s_max=0.022, zeta=zeta, mu=mu, dt=2e-4, T=1.5, **kw)
    return dict(zeta=zeta, mu=mu, case=name, stroke_mm=float(r['dmax_mm'].max()), tilt=float(r['tilt_end']), n=float(r['n_peak']), rf=float(r['rib_rf']))


if __name__ == '__main__':
    T = [(z, mu, n, kw) for z in (0.02, 0.05, 0.10) for mu in (0.40, 0.30) for n, kw in CASES]
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as p: R = p.map(job, T)
    json.dump(R, open(sys.argv[1], 'w'), indent=1)
    print(len(R), 'runs; x2.23 DAF')
    print('| zeta | mu | worst stroke mm | worst tilt deg | peak n g | min rib-root RF (RB) | min RF x2.23 | MS |')
    for z in (0.02, 0.05, 0.10):
        for mu in (0.40, 0.30):
            g = [r for r in R if r['zeta'] == z and r['mu'] == mu]; rf = min(r['rf'] for r in g)
            print(f"| {z} | {mu} | {max(r['stroke_mm'] for r in g):.1f} | {max(r['tilt'] for r in g):.2f} | {max(r['n'] for r in g):.1f} | {rf:.2f} | {rf/2.23:.2f} | {rf/2.23-1:+.2f} |")
    print('min over all', min(r['rf'] for r in R)/2.23, ' min over zeta <= 0.05', min(r['rf'] for r in R if r['zeta'] <= 0.05)/2.23)
