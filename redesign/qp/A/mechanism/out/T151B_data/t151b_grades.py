"""T-151B: damper fluid grade 30,000 / 35,000 (reference) / 50,000 cSt at the CURRENT design (span 0.95 m, D-279). Analysis only, method unchanged.
Flutter: structures/fixes2_run.run_case imported unchanged, same task list as T143 / T114 flutter_d28full (2-ply elevon 12.4 g, lead 10 g, arm 20 mm,
cf 0.25 / 0.35, cases B hot 0.6, C nominal 1.0, D cold 1.71, E half 0.3 x the damper c), c = f * (cSt / 12500) * 1.0297e-3 (c proportional to viscosity, EST;
12,500 cSt is the 1.0297e-3 N m s/rad base of wing.DMP_C, so 35,000 -> x2.8 as stored).
Servo: proofs/claims_a2_struct.py servo_factors() formulas and mechanism/linkage_loads_check.py servo_speed() formulas, inputs from params-A.json, damper slew
scaled by cSt / 12500 (0.0098 N m at 12,500 cSt; x2.8 = 0.02744 stored; cold x1.71 as stored).  Output: t151b_raw.json, t151b_stdout.txt.
Usage: python -I t151b_grades.py"""
import os, sys, json, math, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); QPA = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(QPA, 'structures')); sys.path.insert(0, HERE)
import fixes2_run as R
C12500 = 1.0297e-3
def refutas_vbn(v): return 14.534*math.log(math.log(v+0.8))+10.975
def refutas_inv(vbn): return math.exp(math.exp((vbn-10.975)/14.534))-0.8
def blend():
    a, b, t = 30000., 50000., 35000.
    xr = (refutas_vbn(t)-refutas_vbn(a))/(refutas_vbn(b)-refutas_vbn(a))          # mass fraction of the 50,000 grade
    xl = (math.log(t)-math.log(a))/(math.log(b)-math.log(a))                      # log-mixing (Arrhenius / Kendall-Monroe form)
    return dict(refutas_x50=xr, logmix_x50=xl, visc_at_refutas_x_by_logmix=math.exp((1-xr)*math.log(a)+xr*math.log(b)), visc_at_logmix_x_by_refutas=refutas_inv((1-xl)*refutas_vbn(a)+xl*refutas_vbn(b)))
CASES = (("B hot", 0.6), ("C nominal", 1.0), ("D cold", 1.71), ("E half", 0.3))
def servo(cst):
    P = json.load(open(os.path.join(QPA, 'params-A.json')))['servo']; v = {k: P[k]['value'] for k in P}
    L = json.load(open(os.path.join(QPA, 'mechanism', 'out', 'linkage_loads_check.json')))['servo_speed_torque_T056']
    g = L['gearing_at_end_points_max']; omega = math.radians(60.0)/0.13; tau60 = 0.333
    slew = 0.0098*cst/12500.; cold = 1.71*slew
    req = v['load_factor']*(v['hinge_vd_nm']+v['preload_nm']+slew); reqc = v['load_factor']*(v['hinge_vd_nm']+v['preload_nm']+cold)
    rate = lambda ts: math.degrees(g*omega*(1-g*(v['hinge_vd_nm']+v['preload_nm']+slew)/ts))
    return dict(damper_slew_nm=slew, damper_slew_cold_nm=cold, factor_25c=v['stall_72_nm']/req, factor_0c_real_arms=v['stall_72_nm']*v['horn_mm']/v['arm_mm']/reqc,
                speed_margin_R2_6V=rate(tau60)/(2*math.pi*2.2*11), speed_margin_R1_6V=rate(tau60)/(20/0.25), tau_loaded_6V=g*(v['hinge_vd_nm']+v['preload_nm']+slew))
if __name__ == "__main__":
    grades = {"30000": 30000., "35000": 35000., "50000": 50000.}
    tasks = []
    for gname, cst in grades.items():
        for cf in (0.25, 0.35):
            for (c, f) in CASES:
                for k in ("kd", "nom", "hi"): tasks.append((gname, f"{c} cf {cf}", k, 0.0124, 10.0, 0.020, cf, f*C12500*cst/12500.))
    with mp.Pool(10) as pool: res = pool.map(R.run_case, [(t[1],)+t[2:] for t in tasks])
    out = dict(blend=blend(), servo={g: servo(c) for g, c in grades.items()}, flutter=[])
    for t, r in zip(tasks, res): out["flutter"].append(dict(grade=t[0], **{k: r[k] for k in ("name","corner","fh","fa","zr","kz","nunst","band","vmin","kv")}))
    json.dump(out, open(os.path.join(HERE, "t151b_raw.json"), "w"), indent=1)
    print(json.dumps(out["blend"], indent=1)); print(json.dumps(out["servo"], indent=1))
    for o in out["flutter"]: print(o["grade"], o["name"], o["corner"], "nunst", o["nunst"], "band", o["band"], "onset", o["vmin"], "at K", o["kv"])
