"""A bench analysis: turns stand logs into pass/fail lines for the X2216 880KV + APC 9x4.5MR and the four arms.
   python -I bench_analysis.py LOG.csv [LOG2.csv ...] [--mass WEIGHED_KG]
   python -I bench_analysis.py --selftest   (synthetic data; checks the script only)
stdlib only. Columns: DATASHEET-TEMPLATE.csv. condition: zero_start | zero_end | fresh | sag | hold | arm.
A row counts only with a run value and one of these conditions; a log with no such row exits 2.
sag = pack at 14.92 V rest; its highest-throttle rows give the derate. arm rows: arm, tap_hz, defl_mm (at 0.90 kg).
Every limit carries its source; EST = estimate. Motor rows are grouped by (motor, prop).
Exit 1 if any FAIL, else 2 if the derate is OPEN or a log is empty, else 0.
"""
import contextlib, csv, io, json, math, os, sys, tempfile

G = 9.80665
# ---- design values (../params-A.json) ------------------------------------------------------------
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "params-A.json"), encoding="utf-8") as _fh:
    _P = json.load(_fh)


def p(group, key):
    return _P[group][key]["value"]


M_PRED = round(p("mass", "basic_cad_kg") * p("mass", "growth_factor") / (1 - p("mass", "overrun_frac")), 4)   # 1.9788 kg (proof chain)
CANT = math.radians(p("prop", "cant_deg"))
T_HOVER = M_PRED * 1000 / (4 * math.cos(CANT) * p("prop", "download"))   # 533 gf per motor
T_HOVER3 = 1.03 * T_HOVER                                                # 549 gf, mass +3 %
I_MAX = p("req", "motor_rating_a")                                       # 24.94 A phase
APC = p("prop", "apc_table")                                             # [rpm, N, W] at 1.225 kg/m3
# ---- limits (source) ------------------------------------------------------------------------------
DER_PASS, DER_FAIL = 0.889, 0.855   # audit-verification-V2 E4-5 (reference 10,209 rpm, 1,151 gf, 14.92 V rest)
I_30S = 32.0                        # maker, 32 A for 30 s (prop_a.py header)
TAP_HZ, TAP_SPREAD = (23.0, 35.0), 0.08   # audit-verification-V2 E2-8
DEFL_MAX, DEFL_CLAMP = 2.9, 1.6     # mm at 0.90 kg at the motor; V2 E2-8
# Yaw: SIZING-A s4 cant term (EST) scaled to arm x1.2 and cant 17 (D-184 / D-189); wind moment 0.178 N m.
CANT_TERM = p("yaw", "cant_term_ref_nm") * p("yaw", "arm_factor") * math.sin(CANT) / math.sin(math.radians(p("yaw", "cant_ref_deg")))
WIND_M, Q_GAIN = 0.178, p("yaw", "q_gain")
Q_MIN_NMM = 55.0                    # WIND.md s5 rotor-reaction pass line
AUTH_PASS, AUTH_FAIL = 0.35, 0.30   # N m yaw authority at +-0.10 throttle, WIND.md s5
ZERO_DRIFT = 0.005                  # H1 GT-01
CAN_STOP = 80.0                     # TEST-PLAN-QP1 interim stop
BASE_STOP = 55.0                    # motor base, EST (TEST-PLAN-O4B TP-1)
I_TOL = 0.10                        # motor current vs model at the same rpm (TEST-PLAN-O4B TP-1)
RPM_MAX = p("req", "prop_rpm_max")   # APC MR limit
CONDITIONS = ("zero_start", "zero_end", "fresh", "sag", "hold", "arm")


def table_gf(rpm):
    """APC thrust at rpm: nearest table row scaled by rpm^2"""
    n, newtons, _ = min(APC, key=lambda r: abs(r[0] - rpm))
    return newtons * (rpm / n) ** 2 / G * 1000


def model_a(rpm):
    """model motor current at rpm: APC shaft power from the nearest row (x rpm^3), Kv and I0 (prop_a.py, EST)"""
    n, _, watts = min(APC, key=lambda r: abs(r[0] - rpm))
    kt = 60 / (2 * math.pi * p("prop", "kv"))
    return watts * (rpm / n) ** 3 / (rpm * 2 * math.pi / 60) / kt + p("prop", "i0_a")


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def rho(r):
    t, p, rh = f(r["ambient_c"]), f(r["pressure_hpa"]), f(r["rh_pct"]) or 0.0
    if t is None or p is None:
        return 1.225
    es = 6.1078 * 10 ** (7.5 * t / (t + 237.3)) * 100
    pv = rh / 100 * es
    pd = p * 100 - pv
    T = t + 273.15
    return pd / (287.05 * T) + pv / (461.5 * T)


def load(paths):
    out = []
    for p in paths:
        with open(p, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if not r.get("run") or r.get("condition") not in CONDITIONS:
                    continue
                r["_rho"] = rho(r)
                T = f(r["thrust_gf"])
                r["_T"] = None if T is None else T * 1.225 / r["_rho"]   # H1: T_corr = T x 1.225/rho
                for k in ("throttle_pct", "hold_s", "torque_gf_100mm", "rpm_telem", "rpm_audio", "v_esc", "i_a", "can_c", "base_c", "tap_hz", "defl_mm"):
                    r["_" + k] = f(r.get(k))
                out.append(r)
    return out


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def interp(x, xs, ys):
    pts = sorted((a, b) for a, b in zip(xs, ys) if a is not None and b is not None)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return None


def rd(x, n=0):
    return "-" if x is None else f"{x:.{n}f}"


lines = []


def line(tag, name, value, limit, ok, src):
    res = ok if isinstance(ok, str) else "NOT RUN" if ok is None else ("PASS" if ok else "FAIL")
    lines.append((tag, res, name, value, limit, src))


def derate(tag, rows, mass):
    pts = [r for r in rows if r["condition"] == "sag" and r["_T"] and (r["_rpm_telem"] or r["_rpm_audio"]) and r["_throttle_pct"]]
    limit = f">= {DER_PASS}; {DER_FAIL} to {DER_PASS} only if weighed mass <= {M_PRED} kg"
    if not pts:
        line(tag, "Thrust derate factor", "no sag row with throttle, thrust and rpm", limit, "OPEN", "V2 E4-5")
        return
    top = [r for r in pts if r["_throttle_pct"] >= max(q["_throttle_pct"] for q in pts) - 0.5]
    rpm = mean([r["_rpm_telem"] or r["_rpm_audio"] for r in top])
    k = mean([r["_T"] / table_gf(r["_rpm_telem"] or r["_rpm_audio"]) for r in top])
    got = f"{k:.3f} ({mean([r['_T'] for r in top]):.0f} gf / {table_gf(rpm):.0f} gf at {rpm:.0f} rpm, {rd(mean([r['_v_esc'] for r in top]), 2)} V)"
    if k >= DER_PASS:
        res = True
    elif k < DER_FAIL:
        res = False
    else:
        res = "OPEN" if mass is None else mass <= M_PRED
        got += "; give --mass" if mass is None else f"; weighed {mass} kg, team reviews"
    line(tag, "Thrust derate factor", got, limit, res, "V2 E4-5; APC table in params-A.json")


def analyse(key, rows, mass):
    tag = f"{key[0]}+{key[1]}"
    ok = "X2216" in key[0].upper() and "9X45MR" in key[1].upper().replace(".", "")
    line(tag, "Parts under test", tag, "X2216 880KV + APC 9x4.5MR / MRP", ok, "D-227, D-183")
    zs, ze = ([r for r in rows if r["condition"] == c] for c in ("zero_start", "zero_end"))
    tmax = max([r["_T"] or 0 for r in rows])
    limit = f"<= {100*ZERO_DRIFT:.1f} %"
    if zs and ze and tmax:
        d = abs(mean([r["_T"] for r in ze]) - mean([r["_T"] for r in zs]))
        line(tag, "Zero drift start to end", f"{d:.1f} gf = {100*d/tmax:.2f} % of max thrust", limit, d <= ZERO_DRIFT * tmax, "H1 GT-01")
    else:
        line(tag, "Zero drift start to end", "no zero_start / zero_end rows", limit, None, "H1 GT-01")
    mx = max([r["_can_c"] or 0 for r in rows])
    line(tag, "Can temperature never above stop", f"max {mx:.0f} C", f"<= {CAN_STOP:.0f} C", mx <= CAN_STOP, "TEST-PLAN-QP1 QP-P19")
    base = max([r["_base_c"] for r in rows if r["_base_c"] is not None], default=None)
    line(tag, "Motor base temperature", f"max {rd(base)} C", f"<= {BASE_STOP:.0f} C (EST)", None if base is None else base <= BASE_STOP, "TEST-PLAN-O4B TP-1")
    rpm = max([r["_rpm_telem"] or r["_rpm_audio"] or 0 for r in rows])
    line(tag, "Highest rpm", f"{rpm:.0f} rpm" if rpm else "no rpm", f"<= {RPM_MAX:.0f} rpm", rpm <= RPM_MAX if rpm else None, "CL-A-PROP-RPM")
    top = []
    for c in ("sag", "fresh"):
        pts = [r for r in rows if r["condition"] == c and r["_i_a"] and r["_throttle_pct"] and (r["_rpm_telem"] or r["_rpm_audio"])]
        top += [r for r in pts if r["_throttle_pct"] >= max(q["_throttle_pct"] for q in pts) - 0.5]
    err = [r["_i_a"] * 100 / r["_throttle_pct"] / model_a(r["_rpm_telem"] or r["_rpm_audio"]) - 1 for r in top]
    worst = max(err, key=abs, default=None)
    line(tag, "Motor current vs model, top-throttle sag and fresh rows", "no row with current and rpm" if worst is None else f"{100*worst:+.1f} %", f"within {100*I_TOL:.0f} %", None if worst is None else abs(worst) <= I_TOL, "prop_a.py model (EST); meter A / throttle")
    derate(tag, rows, mass)

    for gf in (T_HOVER, T_HOVER3):
        got = None
        for cond in ("hold", "sag", "fresh"):
            c = [r for r in rows if r["condition"] == cond and r["_T"]]
            v, a, n = (interp(gf, [r["_T"] for r in c], [r[k] for r in c]) for k in ("_v_esc", "_i_a", "_rpm_telem"))
            n = n or interp(gf, [r["_T"] for r in c], [r["_rpm_audio"] for r in c])
            if v is not None and a is not None:
                got = f"{gf:.0f} gf, {v:.2f} V, {a:.2f} A, {rd(n)} rpm, {v*a:.1f} W ({cond} rows)"
                break
        line(tag, f"Record at {gf:.0f} gf: thrust, V, A, rpm, W", got or "rows do not bracket it", "no pass line: waits for decision D1, cruise drag", "INFO" if got else None, "V1 E1-8")

    # watt meter reads bus current; phase = bus / throttle (linear-voltage EST, prop_a.py)
    amps = [(r["_i_a"] * 100 / r["_throttle_pct"], r) for r in rows if r["_i_a"] and r["_throttle_pct"]]
    for name, limit_a, sel in (("Peak motor (phase) current", I_MAX, amps), ("Peak current of rows held 30 s or less", I_30S, [x for x in amps if (x[1]["_hold_s"] or 0) <= 30])):
        peak = max([a for a, r in sel], default=None)
        line(tag, name, f"{rd(peak, 2)} A", f"<= {limit_a} A", None if peak is None else peak <= limit_a, "params-A.json motor_rating_a" if limit_a == I_MAX else "maker 32 A / 30 s")

    tq = [r for r in rows if r["_torque_gf_100mm"] is not None and r["_T"]]
    Qgf = interp(T_HOVER, [r["_T"] for r in tq], [r["_torque_gf_100mm"] for r in tq])
    if Qgf is None:
        line(tag, "Rotor reaction torque Q", f"no torque_gf_100mm rows bracketing {T_HOVER:.0f} gf", f">= {Q_MIN_NMM:.0f} N mm", None, "SIZING-A s4")
        return
    Q = Qgf / 1000 * G * 0.100 * 1000
    auth = CANT_TERM + Q_GAIN * Q / 1000
    line(tag, f"Rotor reaction torque Q at {T_HOVER:.0f} gf", f"{Q:.1f} N mm", f">= {Q_MIN_NMM:.0f} N mm", Q >= Q_MIN_NMM, "WIND.md s5")
    line(tag, f"Hover yaw ratio with measured Q (cant term {CANT_TERM:.3f} N m, EST)", f"{auth/WIND_M:.2f}", ">= 1.5", auth / WIND_M >= 1.5, "SIZING-A s4")
    line(tag, f"Yaw authority at +-0.10 throttle (below {AUTH_FAIL}: 5 m/s card reopened)", f"{auth:.3f} N m", f">= {AUTH_PASS} N m", auth >= AUTH_PASS, "WIND.md s5")


def arms(rows):
    hz = {r["arm"]: r["_tap_hz"] for r in rows if r["_tap_hz"] is not None}
    limit = f"{TAP_HZ[0]:.0f} to {TAP_HZ[1]:.0f} Hz"
    for name, v in hz.items():
        line(f"arm {name}", "Tap frequency", f"{v:.1f} Hz", limit, TAP_HZ[0] <= v <= TAP_HZ[1], "V2 E2-8")
    spread = (max(hz.values()) - min(hz.values())) / min(hz.values()) if len(hz) == 4 else None
    line("arms", "Four arms within 8 % of each other", "needs four arms" if spread is None else f"{100*spread:.1f} %", "<= 8 % (max - min) / min", None if spread is None else spread <= TAP_SPREAD, "V2 E2-8")
    for r in rows:
        d = r["_defl_mm"]
        if d is None:
            continue
        low = d < DEFL_CLAMP
        line(f"arm {r['arm']}", "Deflection, 0.90 kg at the motor", f"{d:.2f} mm" + (": check the clamp" if low else ""), f"<= {DEFL_MAX} mm (below {DEFL_CLAMP}: check the clamp)", None if low else d <= DEFL_MAX, "V2 E2-8")


def report(paths, mass):
    lines.clear()
    rows = []
    for path in paths or [""]:
        got = load([path]) if path else []
        if not got:
            print(f"OPEN: no usable row in {path or '(no log given)'}: each row needs a run value and a condition from {', '.join(CONDITIONS)}")
            return 2
        rows += got
    groups = {}
    for r in rows:
        if r["condition"] != "arm":
            groups.setdefault((r["motor"], r["prop"]), []).append(r)
    for k, v in groups.items():
        analyse(k, v, mass)
    arm_rows = [r for r in rows if r["condition"] == "arm"]
    if arm_rows:
        arms(arm_rows)
    print("| Config | Result | Check | Measured | Limit | Source |\n|---|---|---|---|---|---|")
    for l in lines:
        print("| " + " | ".join(l) + " |")
    n = {k: sum(1 for l in lines if l[1] == k) for k in ("PASS", "FAIL", "OPEN", "NOT RUN")}
    print("\n" + ", ".join(f"{v} {k}" for k, v in n.items()))
    return 1 if n["FAIL"] else 2 if n["OPEN"] else 0


def selftest():
    hdr = "run,condition,motor,prop,throttle_pct,hold_s,thrust_gf,rpm_telem,v_esc,i_a,can_c,base_c,ambient_c,pressure_hpa,rh_pct,arm,tap_hz,defl_mm\n"
    path = os.path.join(tempfile.mkdtemp(), "selftest.csv")

    def log(k=0.93, prop="9x4.5MR", rpm=10209, amp=1.0, base=45):
        m, air = f"X2216,{prop}", "15,1013.25,0"
        rows = [f"1,zero_start,{m},0,5,0.5,,16.8,0,25,25,{air},,,\n", f"1,zero_end,{m},0,5,1.0,,16.8,0,25,25,{air},,,\n"]
        rows += [f"1,sag,{m},{thr},3,{table_gf(n)*k:.1f},{n},{v},{model_a(n)*thr/100*amp:.2f},45,{base},{air},,,\n" for thr, n, v in ((50, 7000, 14.6), (94, rpm, 13.9))]
        rows += [f"1,arm,,,,,,,,,,,,,,{a},{hz},2.4\n" for a, hz in zip("ABCD", (28, 29, 28.5, 29.5))]
        return "".join(rows)

    cases = [("good X2216 data", log(), 0), ("thrust 20 % low", log(k=0.93 * 0.8), 1), ("factor 0.87, no weighed mass", log(k=0.87), 2)]
    cases += [(f"prop written {n}", log(prop=n), 0) for n in ("APC 9x4.5MR", "9x45MR", "9x4.5MRP")]
    cases += [("wrong prop", log(prop="10x4.5MR"), 1), ("motor base 56 C", log(base=56), 1), ("rpm 11,700", log(rpm=11700), 1),
              ("current 15 % high", log(amp=1.15), 1), ("current 15 % low", log(amp=0.85), 1), ("empty log", "", 2)]
    bad = 0
    for name, text, want in cases:
        with open(path, "w") as fh:
            fh.write(hdr + text)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            got = report([path], None)
        print(f"{name}: exit {got}, expected {want}, {'ok' if got == want else 'WRONG'}")
        if got != want:
            bad += 1
            print(out.getvalue())
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    argv, mass = list(argv), None
    if "--mass" in argv:
        i = argv.index("--mass")
        mass = float(argv[i + 1])
        del argv[i:i + 2]
    return report(argv, mass)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
