"""Write redesign/qp/A/params-A.json, the inputs of the concept A claims.

    python -I redesign/qp/A/proofs/gen_params_a.py

Every number is read from a concept A file (the machine-readable ones: BOM-A.csv, sitl/cad_mass.json, cad/out/report*.json,
cad/out/assembly.json) or typed here from the cited concept A document (the `source` of each value is a SRC- id declared in
claims_a0_base.py; section / line in `note`). Nothing is recalled. Values the A documents label EST / U / "—" carry
"status": "UNVERIFIED" so that every claim built on them says so. Unknown values are not written.
Stdlib only.
"""
import csv
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
A = HERE.parent                                   # redesign/qp/A


def _bom_ship():
    """SHIP table of bom_a.py (parsed, not executed; single source, D-230)."""
    import ast
    src = (A / "bom_a.py").read_text(encoding="utf-8")
    m = next(n for n in ast.parse(src).body if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "SHIP" for t in n.targets))
    return [list(kv) for kv in sorted(ast.literal_eval(m.value).items())]

OUT = A / "params-A.json"

# D-278 (T-143c): span, chord and DRAWN planform area come from the CAD (planform_a -> common.B, common.C, common.wing_area_drawn()); no typed 0.22 m2 / 0.90 m.
sys.path.insert(0, str(A))
import planform_a as PF  # noqa: E402
from amodel import propulsion as _PRP  # noqa: E402  (planform_a puts cad/ on the path)


def _cant_yaw_errors():
    """[size of the summed yaw moment per newton of the four cants, summed size of the cants that work against the reaction torque of their own propeller] (m).
    Yaw is positive counter-clockwise seen from above in hover; a clockwise propeller (propulsion.MRP) pushes the airframe counter-clockwise."""
    c, m = PF._c, {}
    for st in c.ST:
        R, s = c.motor_R(st), c.station(st)
        m[st] = (s[1] - c.HUB[1]) * R[2][0] - (s[2] - c.HUB[2]) * R[1][0]
    assert abs(sum(m.values()) - c.cant_yaw_sum()) < 1e-9, "per-motor yaw moments do not add up to common.cant_yaw_sum()"
    return [abs(round(sum(m.values()), 6)), round(sum(abs(v) for st, v in m.items() if v * (1 if st in _PRP.MRP else -1) < 0), 6)]


def _param(name):
    """One value of the flight-controller parameter file A.param."""
    for ln in (A / "A.param").read_text(encoding="utf-8").splitlines():
        if ln.startswith(name + ","):
            return float(ln.split(",")[1].split("#")[0])
    raise KeyError(name)


def _drag_items():
    """Cruise drag build-up (D-290): [part, area m2, Cd low, Cd middle, Cd high]. Areas from the CAD constants (common.py) and the V1 hand take-off
    (docs/audits/2026-12-22-audit-verification-V1.md E1-1, mechanism/out/T286_data/V1/drag_v1.py). Coefficients: circular cylinder 1.13 to 1.20 (Norberg 1987),
    finite length 0.77 (NACA TN 2960 fig. 8), blunt body end-on 0.81 (aerospaceweb.org q0231), flat plate 1.28 (NASA shape effects); the rest EST."""
    c = PF._c
    motor = 4 * math.pi / 4 * 0.0277 ** 2
    pack = 0.107 * 0.035                                                   # pack width x height above the wing skin (EST height)
    n_s = math.sin(math.atan2(0.266, 0.132))                               # strut sweep, cross-flow rule Cd x sin^3
    return [[n, round(a, 6), lo, mid, hi] for n, a, lo, mid, hi in (
        ("arm tubes 10 mm", 4 * (c.R_M - 0.025 - 0.032) * 0.010, 0.89, 1.05, 1.20),
        ("fin tubes 16 mm behind the 3 mm plate", 2 * (2 * c.FIN_H - 0.027) * c.FIN_OD, 0.50, 0.75, 0.95),
        ("hub sleeves", 4 * 0.032 * 0.016 - 0.016 * 0.016, 0.50, 0.90, 1.10),
        ("cup plates and motor mounts", 4 * 0.0475 * 0.033 * math.cos(math.radians(c.CANT)) - motor, 0.60, 0.90, 1.20),
        ("motors end-on", motor, 0.40, 0.65, 0.81),
        ("pack, tray, bay cover", pack + max(0.0, 0.150 * 0.033 - 0.107 * 0.033), 0.50, 0.80, 1.05),
        ("struts ahead of the wing", 2 * math.hypot(0.266, 0.132) * (0.078 / 0.132) * 0.008, round(0.5 * n_s ** 3, 4), round(0.85 * n_s ** 3, 4), round(1.1 * n_s ** 3, 4)),
        ("feet", 4 * 0.015 * 0.0165, 0.50, 0.90, 1.20),
        ("wing section on the wing area", PF.S, 0.0097, 0.0115, 0.0150))]


def _apc_fwd():
    """[[rpm, [[J, CT, CP], ...]], ...] of the APC 9x4.5MR at forward speed, J up to 0.8 (sitl/a_apc_data.py, vendor file PER3_9x45MR.dat)."""
    ns = {}
    exec((A / "sitl" / "a_apc_data.py").read_text(encoding="utf-8"), ns)      # data file only: three dictionaries of numbers
    return [[r, [[j, ct, cp] for j, ct, cp in zip(ns["J"][r], ns["CT"][r], ns["CP"][r]) if j <= 0.8]] for r in ns["RPMS"]]


V = lambda value, unit, source, note=None, est=False: {k: v for k, v in (
    ("value", value), ("unit", unit), ("source", source), ("note", note),
    ("status", "UNVERIFIED" if est else None)) if v is not None}


def build():
    bom = list(csv.DictReader(open(A / "BOM-A.csv", encoding="utf-8")))
    cm = json.loads((A / "sitl" / "cad_mass.json").read_text(encoding="utf-8"))
    out = A / "cad" / "out"
    reps = {k: json.loads((out / f"report{k}.json").read_text(encoding="utf-8")) for k in ("", "_d212r3_pose20", "_d212r3_pose21")}
    asm = json.loads((out / "assembly.json").read_text(encoding="utf-8"))
    _wires = {r["edge"]: r for r in json.loads((out / "wire_inventory.json").read_text(encoding="utf-8"))["rows"]}
    wire12_loop_m = round(sum(_wires[e]["total_strand_m"] for e in ("E-HRN-12", "E-HRN-15")), 4)
    tol = asm["tol_mm"]
    # D-202: the cage frame is swept in its own bench run (assembly_bench.json, nothing else placed); its steps count as steps, its parts are placed again by B1 in the main run (not counted twice)
    bench_f = out / "assembly_bench.json"
    # T-123c (audit m2): the real plan steps. ASSEMBLY.md lists every step of a_assembly_plan.py (main run + bench run + spar-plug run, including the
    # steps that place no part); a step passes when its row says Path ok, no blocking pair and nothing unsupported. The plan count is the number the
    # build guide states ("follows the N steps of qp/A/cad/a_assembly_plan.py"), so a step dropped from ASSEMBLY.md lowers the passing count below it.
    import re as _re
    _md = (out / "ASSEMBLY.md").read_text(encoding="utf-8").splitlines()
    _rowre = _re.compile(r"^\| ([A-Z][A-Za-z0-9]*) \|.*\|\s*([^|]*?)\s*\|\s*([0-9.]+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")
    _plan_rows = [m.groups() for m in (_rowre.match(l) for l in _md) if m and m.group(1) != "Step"]
    plan_steps_ok = sum(1 for r in _plan_rows if r[1] == "ok" and r[3] == "-" and r[4] == "-")
    _gm = _re.search(r"follows the (\d+) steps of", (A / "BUILD-GUIDE-A.md").read_text(encoding="utf-8")[:3000])
    plan_steps = int(_gm.group(1)) if _gm else len(asm["steps"]) + len(asm_bench)
    asm_bench = json.loads(bench_f.read_text(encoding="utf-8"))["steps"] if bench_f.exists() else []
    # reachable poses: neutral and +-21 deg from report_d212r3_pose21.json (D-212 rev 3 geometry, same poses and depths as report.json; review r3 m-9: the
    # old report_pose21.json, 0.042 mm, predates D-212); +-20 deg (the commanded endpoints, BUILD D5b) from report_d212r3_pose20.json (D-212 rev 3, rerun 2026-11-19, T-020);
    # +-22 is past the stop
    depths, n_over = [], 0
    for key in ("_d212r3_pose20", "_d212r3_pose21"):
        for p in reps[key]["poses"]:
            for h in p["hits"]:
                depths.append(h["depth_mm"])
                n_over += h["depth_mm"] > tol
    P = {}
    P["_note"] = ("Inputs of the concept A claims (redesign/qp/A/proofs/claims_a*.py). Generated by proofs/gen_params_a.py; "
                  "re-run it after a source file changes, then the claims scripts (run_all.py). EST values are marked UNVERIFIED.")

    # ---------------------------------------------------------------- environment
    P["env"] = {"g_ms2": V(9.807, "m/s2", "SRC-A-MGATE", "mission_gate_a.py G (also prop_a.py)"),
                "rho_kgm3": V(1.20, "kg/m3", "SRC-A-MISSION", "MISSION.md s1: rho 1.20 for the stall and cruise numbers")}

    # ---------------------------------------------------------------- limits and thresholds (each from REQUIREMENTS-A or a board report)
    R = "SRC-A-REQ"
    P["req"] = {
        "mass_gate_kg": V(1.47, "kg", R, "retired gate (D-273, AM-103): no claim uses it; kept because the hangar importer reads it"),
        "mass_target_kg": V(1.470, "kg", R, "A-D3 (D-208, user 2026-11-18): design target <= 1.470 kg predicted incl. growth and overrun, now equal to the 1.47 kg gate (D-195: 1.46; D-205: 1.465; D-207: 1.467; the D-207 hub added 1.3 g, the D-208 pitot lines and the 0.5 m airspeed lead 3.3 g basic)"),
        "mass_carry_kg": V(20.0, "kg", "SRC-A-USER", "AM-103 (user 2026-12-02): mass is not a hard constraint as long as it flies; the team can carry up to about 20 kg (user cap 25 kg, A-U5)"),
        "mass_user_max_kg": V(25.0, "kg", "SRC-A-USER", "A-U5: hard cap under 25 kg (55 lb)"),
        "structure_ceiling_g": V(494.0, "g", "SRC-A-BOARD4", "BOARD QP-4 s1: structure line becomes a ceiling of 494 g, weighed"),
        "tw_fresh_min": V(2.0, "-", R, "A-P1, A-P2"), "tw_sag_min": V(1.6, "-", R, "A-P1, A-P2 (worst pack state 20 % rest, 3.73 V/cell)"),
        "window_min_pct": V(5.0, "%", R, "A-P3: window >= +-5 % (R2 floor)"),
        "entry_low_w": V(1.33, "-", R, "A-P3: entry thrust >= 1.33 W"), "entry_high_frac": V(0.80, "-", R, "A-P3: entry <= 0.80 x T/W sag"),
        "sm_min_pct": V(5.0, "% chord", R, "A-P4"), "cg_lo_mm": V(19.0, "mm", R, "A-P4 band 19-26 mm aft of LE (D-195: forward edge 20 -> 19; SITL transition and roll at CG 19.3 pass, pitch use 0.59)"),
        "cg_hi_mm": V(30.35, "mm", R, "A-P4: 0.4 mm inside the hard aft limit (D-280, same offset as D-265; was 31.35 at D-265 and 25.5 with NP 38.2)"), "cg_hard_aft_mm": V(30.75, "mm", R, "A-P4 hard aft limit = design-band lower end 43.0 mm - 0.05 x 245 mm chord (D-280: 43.0 = lowest NP estimate on the drawn 0.95 m planform 45.2 less the D-265 allowance 2.2 mm; D-265 was 44 = 46.2 less the same allowance, limit 31.75 for the arms, pods and hub ahead, not modelled; was 25.9 with NP 38.2)"),
        "cg_fly_fwd_mm": V(24.0, "mm", R, "A-P4: forward flying limit 24.0 mm (D-293): the most forward CG at which every simulated flight limit was met, still air, the wind limit of the flight card and high drag; was 26 mm, EST between two D-272 points", est=True),
        "cant_yaw_sum_max_m": V(0.002, "m", "SRC-A-V1", "audit H1-1, double-check V1: the drawn cups gave -0.3215 m per N, the corrected cups +0.0010 m per N from the meshes; the line is twice that"),
        "wire12_steady_a": V(37.5, "A", "SRC-A-RAYCHEM", "Raychem conductor table, 12 AWG: 37.5 A for a 60 C rise, one wire in free air at 40 C ambient. The seller of the bought silicone wire (RMRC, W11) states no rating. Was 44 A (the hangar's 55 A x 0.8, no data sheet)", est=True),
        "cg_lateral_max_mm": V(5.0, "mm", R, "A-P4"),
        "cruise_ratio": V(1.3, "-", R, "A-P6: 1.3 Vs < cruise"), "cruise_need_max_min": V(3.5, "min", R, "A-D2: requirement 3.5 min (MISSION s2)"),
        "motor_rating_a": V(24.94, "A", R, "AM-071 (audit m-4): the A-P16 line I_MOTOR_MAX of prop_a.py = 26.8 A (SunnySky X2216 V3 880KV 450 W max continuous / 16.8 V; 32 A / 30 s; sunnyskyusa.com read 2026-11-21) x 12.1 / 13 margin; was 26.8. The page gives power, not a continuous current: EST", est=True),
        "prop_rpm_max": V(11667.0, "rpm", R, "AM-071: APC MR limit 105,000 / diameter in = 105,000 / 9 (apcprop.com/technical-information/rpm-limits, read 2026-11-29 by the AM-070 audit; RMRC 86771 lists Max RPM 11,667)"),
        "esc_rating_a": V(35.0, "A", "SRC-A-BOM", "BOM-A.csv P04: 35 A continuous per channel"),
        "connector_factor": V(1.25, "-", R, "A-P16: connector >= 1.25 x peak"),
        "roll_change_max_s": V(1.7, "s", "SRC-A-AR015", "D-254 / D-255: Category B, 60 deg bank change in 1.7 s (MIL-F-8785C Class I Level 1; docs/audits/2026-11-24-T101-reserve.md); limit unchanged by T-123c"),
        "roll_min_degs": V(44.8, "deg/s", "SRC-A-AR015", "D-254 / D-255: derived cruise roll requirement, MIL-F-8785C Class I Level 1 Category B (60 deg in 1.7 s; steady 44.8 deg/s, docs/audits/2026-11-24-T101-reserve.md table); replaces the underived 90 deg/s of A-P11 (G5); the D-195 SITL 106.9 / 106.4 deg/s stay as records"), "pitch_use_max": V(0.60, "-", "SRC-A-AR015", "D-245 (2026-11-23): <= 0.60 of the 15 deg basis (SITL-FLIGHT.md l.25); D-245 supersedes BOARD QP-4 s3 G5 (20 deg stop basis), which has no A-specific roll / gust reserve derivation (ASDRAWN s3 asks the board to state the basis; review round 10 98-4)"),
        "servo_factor_min": V(1.5, "-", "SRC-A-FIXES2", "FIXES2 s2: factor >= 1.5 on the required torque (1.5 x load)"),
        "servo_ratio_min": V(1.5, "-", R, "A-P11: servo stall torque >= 1.5 x hinge moment"),
        "yaw_pass_nm": V(0.35, "N m", R, "A-P7"), "yaw_r2_nm": V(0.30, "N m", R, "A-P7: below 0.30 the 5 m/s card is reopened (R2)"),
        "yaw_q_min_nmm": V(55.0, "N mm", R, "A-P7: rotor reaction Q >= 55 N mm"),
        "lean_max_deg": V(40.0, "deg", "SRC-A-SITL2", "SITL.md s70: Q_A_ANGLE_MAX 45 less 5 deg margin = 40 deg; A-P8 lean <= 45"),
        "motor_out_line": V(0.85, "-", R, "A-P8 / A-P20: the 85 % output line (SITL-FLIGHT.md pass line: no motor at or above it for more than the time below)"),
        "motor_ge85_s_max": V(0.5, "s", R, "A-P8 (D-192): time above the 0.85 line <= 0.5 s per run (QP-3 SITL-FLIGHT.md used 1 s); basis in review/QP-4/CLAIMS-FIX.md s3"),
        "motor_cap_s_max": V(0.0, "s", R, "A-P8 (D-192): no time at the 0.90 spin cap (the saturation line)"),
        "cn_beta_min": V(0.03, "1/rad", R, "A-P15: directional stability Cn_beta >= 0.03 per rad"),
        "tipover_min_deg": V(30.0, "deg", R, "A-P9"),
        "tip_lean_factor": V(1.5, "-", R, "A-P9 (D-294): a standing aircraft may lean to the static tip-over angle divided by 1.5"),
        "vd_ms": V(24.0, "m/s", R, "A-P13: VD 24 m/s (D-186)"), "vd_over_vh": V(1.25, "-", R, "D-186: VD at least 1.25 times the highest level speed"), "flutter_factor": V(1.2, "-", R, "A-P13 / G8: flutter and divergence >= 1.2 VD"),
        "n_limit": V(3.4, "g", R, "A-P13: limit +3.4 g floor"), "ms_min": V(0.0, "-", R, "A-P13: MS >= 0 at 1.5 x limit"),
        "vibe_max_ms2": V(30.0, "m/s2", R, "A-P10(b): FC <= 30 m/s2"), "gm_min": V(2.0, "-", R, "A-P10(c): gain margin >= 2"),
        "band_sep": V(1.2, "-", R, "A-P10(a): >= 20 % from every rotor band"),
        "fence_bound_m": V(_param("FENCE_RADIUS"), "m", R, "A-P24 (D-300): a normal flight stays inside FENCE_RADIUS; the breach is recorded at the radius itself (V4 S1-9). Was 240 m"),
        "clear_circle_m": V(350.0, "m", R, "A-P24 (D-300): circle around home without people or buildings; the field is not chosen"),
        "vne_over_vd": V(0.9, "-", R, "never-exceed speed = 0.9 x design dive speed, 14 CFR 23.1505"),
        "turn_med_min": V(1.21, "-", R, "D-300: median stall margin in level turns, speed over the stall speed at that bank and mass (docs/audits/2026-12-24-T390-cruise-rule.md)"),
        "turn_low_min": V(1.13, "-", R, "D-300: lowest moment in a turn; an upward gust of 0.315 x the hand wind at CLmax 0.70 and 1.99 kg still leaves lift (mechanism/out/T352_tip/line395.txt)"),
        "g7_total_usd": V(1800.0, "USD", R, "A-U1 / gate G7: total <= $1,800"), "g7_margin_usd": V(100.0, "USD", R, "A-U1 / gate G7: +30 % margin >= $100"),
        "budget_usd": V(2000.0, "USD", "SRC-A-USER", "CLAUDE.md: $2,000 total physical budget"),
        "box_limit_m": V([1.2, 0.5, 0.4], "m", "SRC-A-TRANSPORT",
                         "config-study/requirements/REQUIREMENTS.md C3(a): one box <= 1.2 x 0.5 x 0.4 m fits a mid-size sedan trunk; the trunk itself is not measured (A-U3: `—`)"),
        "coll_tol_mm": V(tol, "mm", "SRC-A-COLL", "collide.py error threshold, assembly.json tol_mm"),
    }

    # ---------------------------------------------------------------- mass, CG
    P["mass"] = {
        "basic_cad_kg": V(cm["mass_basic_kg"], "kg", "SRC-A-CADMASS", "cad_mass.json mass_basic_kg (CAD, no growth)"),
        "growth_factor": V(1.1174, "-", "SRC-A-MASSGATE", "MASS-GATE s7: predicted = basic x 1.1174 / (1 - overrun_frac) (was + 48 g; AM-230, D-286; growth by maturity, ASM-A3-MGA)", est=True),
        "overrun_frac": V(0.032, "-", "SRC-A-MASSGATE", "MASS-GATE s4: build overrun 3.2 % (K09-L ratio 84 / 2,600). Basis: of predicted mass (AM-230, D-286); was of the 1.47 kg gate (47.04 g). m = basic x growth / (1 - 0.032)", est=True),
        "est_cuts_g": V(41.6, "g", "SRC-A-FIXES2", "FIXES2 s5, s7: 41.6 g of EST cuts already in the CAD basic mass (foam 16.6, printed 18.0, hardware 7.0)", est=True),
        "itemised_g_growth": V([[221.7, .20], [116.6, .20], [260, .05], [44.2, .05], [28.8, .10], [20.04, .20], [270, 0.0], [3.0, .20], [101.18, .20], [47.54, .05],
                                [119.2, .20], [26.08, .20]], "g, fraction", "SRC-A-MGATE",
                               "mission_gate_a.py `items` (D-195, cage +3.6 g D-196 hub walls; D-198: bay cover, bottom-up harness, cup collars; D-199: raceways, hub conduits, shorter phase extensions, 20 mm strap, drawn pad; CAD 2026-11-15): [basic g, growth fraction by maturity]: wing, fins + feet, motors, props, adapters + spinner nuts (CALC 10 %), ESC, pack, strap, avionics + harness, servos, cage, hardware", est=True),
        "structure_groups_g": V([221.7, 108.2, 8.4, 26.1, 119.2], "g", "SRC-A-CADMASS",
                                "D-195: CAD part table 2026-11-15: wing 221.7 + fins 108.2 (D-200) + feet 8.4 + hardware HRD-001 26.08 + cage 119.2 (D-196: hub 17.7 g, was 13.1; D-198: cup collars +1.2 g) = 484.9 g with the EST cuts", est=True),
        "pack_g": V(273.4, "g", "SRC-A-CADMASS", "CAD part PWR-001: 270 g listing (BOM W01) + 3.4 g EST for the XT90 conversion (cad/amodel/electrical.py)", est=True),
        "pack_slide_g": V(round((cm["flying"]["cg_x_m"] - cm["cg_x_m"]) * cm["mass_basic_kg"] * 1000 / cm["trim_fly_m"], 1), "g", "SRC-A-CADMASS", "the part of PWR-001 that slides with the trim: cells and balance plug; the XT90 half on its lead stays taped on the skin. From cad_mass.json: (flying CG - forward-stop CG) x basic mass / trim_fly_m", est=True),
        "pack_trim_mm": V(cm.get("trim_m", 0.029) * 1000, "mm", "SRC-A-CADMASS", "D-292 (T-335): mechanical end of the pack travel 37 mm (tray plate to x 19.2 mm). D-267 (T-109): 29 mm (was 10 mm, FIXES2 s7): tray plate TRAY_X1 19.2 mm, strap channels cut through the wing core at |y| 24.5-45.5 mm so the strap loop clears the LE (strap outer face 21.1 mm, need 281.8 of 300 mm); collide_a / collide_glb_a / a_assembly PASS (mechanism/out/T109_data/TRAY-T109-RESULT.md); cad_mass.json trim_m. D-265 tried 28 mm without the channel: strap crossed the LE, reverted"),
        "pack_trim_fly_mm": V(cm["trim_fly_m"] * 1000, "mm", "SRC-A-CADMASS", "D-292 (T-335): pack position as flown, aft of the forward stop; a foam block ahead of the pack holds it there (PWR-004), cut to length at the weigh-in; cad_mass.json trim_fly_m", est=True),
        "pack_trim_fwd_mm": V(cm.get("trim_fwd_m", 0.010) * 1000, "mm", "SRC-A-CADMASS", "D-205: forward pack travel 6 mm (D-202: 1 mm; D-199: 6 mm; D-196: 8 mm) (tray front lip 2 mm aft); cad_mass.json trim_fwd_m"),
        "cg_x_mm": V(cm["cg_x_m"] * 1000, "mm", "SRC-A-CADMASS", "cad_mass.json cg_x_m, aft of the wing leading edge"),
        "cg_y_mm": V(abs(cm["cg_y_m"]) * 1000, "mm", "SRC-A-CADMASS", "cad_mass.json cg_y_m (lateral)"),
    }
    P["cg"] = {"np_mm": V(45.9, "mm", "SRC-A-MASSGATE", "D-280 (T-145, AM-120): D-265 method on the drawn planform (0.95 m, WNG-015 + WNG-016, S 0.2262): AeroSandbox VLM wing NP 55.3 mm, CLa 3.621 per rad, band 45.2-49.7 mm (Ribner a_p 0.0084 / 0.0027 per prop); point 45.9 = the same fractional position (0.163) as 47 in 46.2-51.1; mechanism/out/T145_data/np_d280.txt (VLM resolution 8 / 16: wing NP 55.9 / 55.3 mm; EST). Was 47.0 (D-265). Old note: D-265 (AM-084): NP 47 mm EST (cited estimates 46.2-51.1; design band 44-51 with an EST 2 mm allowance for the bodies ahead): VLM wing (AeroSandbox, aero_am084.json) + propeller normal force from Ribner NACA Rep 819 and Leng et al. AIAA 2019-1331 at the prop plane x -121 mm (AM084_data/SCOUT-PROP-NORMAL-FORCE*.md); was 38.2 from the uncited 0.6 pi R^2 rule"),
               "chord_mm": V(245.0, "mm", "SRC-A-MASSGATE", "MASS-GATE s5: chord 245 mm")}

    # ---------------------------------------------------------------- propulsion (prop_a.py)
    P["prop"] = {
        "apc_table": V([[5000, 2.674, 20.063], [6000, 3.859, 34.224], [7000, 5.264, 53.842], [8000, 6.892, 79.836], [9000, 8.746, 113.149],
                        [10000, 10.830, 154.758], [11000, 13.149, 205.680], [12000, 15.706, 266.981], [13000, 18.507, 339.781], [14000, 21.559, 425.273]], "rpm, N, W", "SRC-A-PROPA",
                       "prop_a.py T: APC 9x4.5MR static rows of the vendor file PER3_9x45MR.dat (apcprop.com, read 2026-11-14; 13,000 and 14,000 rows from the saved copy mechanism/out/T286_data/E1/src/per3.dat, E1-13), rho 1.225, V = 0", est=True),
        "apc_fwd": V(_apc_fwd(), "rpm, J, CT, CP", "SRC-A-APCFWD", "APC 9x4.5MR at forward speed: thrust and power coefficients over advance ratio at 4,000 to 10,000 rpm (D-290)", est=True),
        "avionics_w": V(7.4, "W", "SRC-A-V1", "flight controller, GPS, receiver, servos in cruise: 0.5 A at 14.8 V, EST (sitl/fu_level.py)", est=True),
        "dia_m": V(0.2286, "m", "SRC-A-PROPA", "prop_a.py D: 9 in"),
        "thr_rule": V([67, 71, 74], "%", "SRC-A-MISSION", "D-300: THR_MAX from the second flight on = throttle reading of the first level flight + 4, rounded down, at most 75; the readings expected at low / middle / high drag are 63.4, 67.0 and 70.5 (mechanism/out/T352_tip/card390.py)", est=True),
        "speed_err_ms": V(0.5, "m/s", "SRC-A-MISSION", "error of the airspeed held against the airspeed asked for, the calibration line of the flight card (D-300)", est=True),
        "thr_max": V(_param("THR_MAX"), "%", "SRC-A-PARAM", "A.param THR_MAX: throttle ceiling in forward flight; FWD_BAT_VOLT_MAX keeps the motor voltage at the ceiling the same on every pack"),
        "v_cruise_start": V(16.5, "V", "SRC-A-V1", "pack resting voltage when cruise starts: 16.8 - (16.8 - 14.92) x (4.7 Wh / 41.4 Wh) / 0.80, a straight line between the two pack states used here (full, and 20 % left); 4.7 Wh = 18 s hover climb to 35 m, height energy and transition (CALC-A-ENDURANCE terms). A real pack drops faster at first, so this is on the high side", est=True),
        "fwd_bat_v": V(_param("FWD_BAT_VOLT_MAX"), "V", "SRC-A-PARAM", "A.param FWD_BAT_VOLT_MAX"),
        "kv": V(880.0, "rpm/V", "SRC-A-PROPA", "prop_a.py KV (T-083): SunnySky X2216 V3 880KV page (sunnyskyusa.com, read 2026-11-21)"),
        "rm_ohm": V(0.106, "ohm", "SRC-A-PROPA", "AM-071 (audit M-4): effective motor resistance = winding 89 mohm (SunnySky X2216 V3 880KV page, read 2026-11-21) + two phase-lead extensions in series, 2 x 0.419 m mean (EXPOSED-WIRING.md E-HRN-02..05 0.502-0.537 m minus the 0.10 m stock lead) x 20.4 mohm/m (M22759/32-18, 6.23 ohm / 1000 ft, AM-071 vendor scout) = 17.1 mohm; was 0.089 (leads not modelled)", est=True),
        "i0_a": V(0.5, "A", "SRC-A-PROPA", "prop_a.py I0 (T-083): SunnySky page 0.5 A at 10 V (read 2026-11-21); used at all voltages (EST); bench step M1 measures it", est=True),
        "rp_ohm": V(0.030, "ohm", "SRC-A-PROPA", "prop_a.py rp: pack resistance 30 mohm EST (SIZING-A)", est=True),
        "derate": V(0.93, "-", "SRC-A-PROPA", "prop_a.py DER: BOARD R3 derate, real thrust = 0.93 x APC table; a guess until bench M1", est=True),
        "cant_deg": V(17.0, "deg", "SRC-A-PROPA", "prop_a.py CANT (D-189; was 16, D-184)"), "download": V(0.97, "-", "SRC-A-PROPA", "prop_a.py hover: x 0.97 download"),
        "hot_sag": V(0.97, "-", "SRC-A-MGATE", "mission_gate_a.py: hot x0.97 on the sag case", est=True),
        "spin_cap": V(0.94, "-", "SRC-A-PROPA", "AM-071 (audit M-3): A.param Q_M_SPIN_MAX 0.94 holds one saturated motor on a fresh pack at or below the APC MR limit 105,000 / 9 in = 11,667 rpm (apcprop.com rpm limits, read 2026-11-29 by the AM-070 audit; CL-A-PROP-RPM); was 0.993 (the duty at which four motors reach Q_M_BAT_CURR_MAX 72 A, T-083)", est=True),
        "v_limit": V(15.64, "V", "SRC-A-PROPA", "D-277 (T-141, AM-117; 2 % margin by the T-141 review M-4): voltage constant of the Lua schedule sitl/lua/spin_cap.lua: Q_M_SPIN_MAX = clamp(V_limit / V_rest, 0.90, 1.0), V_rest = battery:voltage_resting_estimate(0). DERIVATION (prop_a.py model, APC PER3_9x45MR static rows, Kv 880, Rm 0.106, I0 0.5 A, pack R 30 mohm EST, one motor at duty d + three at hover 1.50 kg): the fresh pack (16.8 V) reaches the APC MR suggestion 105,000 / 9 in = 11,667 rpm at d = 0.9543, i.e. V_limit(exact) = 0.9543 x 16.8 = 16.03 V (rpm 11,524 at 0.94, 12,118 at 1.0, 20.5 A at 1.0). The value used gives 2.0 % rpm margin for the error of the resting-voltage estimate: the duty at which the fresh pack is 2 % under (11,434 rpm) is 0.9310 x 16.8 = 15.64 V. Schedule (loaded rpm / duty): 16.8 V 0.931 11,433; 16.4 V 0.954 11,411; 16.0 V 0.978 11,387; 15.64 V and below 1.0, 11,363 at 15.64 V, 10,895 at the 14.92 V sag, 8,902 at 12 V. The model rpm falls monotonically along the schedule, so the maximum scheduled rpm is the fresh-pack 11,433. STATIC FALLBACK (script not loaded / stopped before any write): A.param Q_M_SPIN_MAX 0.94 = prop.spin_cap, 11,524 rpm (+1.2 %, the AM-071 margin; it has no resting-voltage estimator in the path, so the 2 % estimator margin is not needed; it is judged in CL-A-PROP-RPM as the worst of script and fallback), static-cap window mass 1.971 kg (CL-A-WINDOW-MASS-STATIC)", est=True),
        "v_fresh": V(16.8, "V", "SRC-A-PROPA", "4S fresh, 4.2 V/cell"), "v_sag_rest": V(14.92, "V", "SRC-A-PROPA", "prop_a.py: 3.73 V/cell rest (20 % left) x 4"),
        "esc_eff": V(0.98, "-", "SRC-A-PROPA", "prop_a.py hover: input power = V I / 0.98", est=True),
        "ctrl_margin": V(1.10, "-", "SRC-A-PROPA", "prop_a.py hover: x 1.10 control margin (MISSION s4)", est=True),
        "wire12_area_mm2": V(3.31, "mm2", "SRC-A-CADELEC", "12 AWG copper area (cad/amodel/electrical.py WIRE_G_PER_M)"),
        "wire12_loop_m": V(wire12_loop_m, "m", "SRC-A-WIREINV", "strand length of E-HRN-12 + E-HRN-15 (both conductors), cad/out/wire_inventory.json total_strand_m"),
        "cu_rho_ohm_m": V(1.72e-8, "ohm m", "SRC-A-RECALLED", "copper at 20 C, recalled, not looked up", est=True),
        "cu_dens_kgm3": V(8960.0, "kg/m3", "SRC-A-CADELEC", "copper 8.96 g/cm3 (cad/amodel/electrical.py WIRE_G_PER_M)"),
        "cu_cp_jkgk": V(385.0, "J/(kg K)", "SRC-A-RECALLED", "copper, recalled, not looked up", est=True),
        "wire_peak_s": V(10.0, "s", "SRC-A-FN7b", "stated peak time for the temperature rise, EST, far above the 0.65 s a motor stays at 0.85 or more in the final round", est=True),
        "hover_mass_ref_kg": V(1.50, "kg", "SRC-A-PROPA", "prop_a.py one_motor(m=1.50): 30 g above the 1.47 kg gate, so the one-motor current is conservative"),
    }

    # ---------------------------------------------------------------- cruise drag (D-290, audit E1-1 / decision D1)
    P["drag"] = {
        "items": V(_drag_items(), "part, m2, Cd low, middle, high", "SRC-A-V1", "drag build-up by part, areas from the CAD, coefficients from V1 E1-1 (cited there; hub, cups, struts and feet EST). The claims use the middle column. Replaces CD0 0.0356 (drag area 0.0081 m2, an allowance from before the arms and fins were drawn)", est=True),
        "e_oswald": V(0.8, "-", "SRC-A-MGATE", "span efficiency of the induced drag, EST", est=True),
        "alpha0_deg": V(-0.52, "deg", "SRC-A-AERO", "S5010 zero-lift angle (sitl/a_aero.py A0)"),
    }

    # ---------------------------------------------------------------- mission (mission_gate_a.py, MISSION.md)
    P["mission"] = {
        "s_m2": V(round(PF.S, 5), "m2", "SRC-A-MGATE", "D-278 (T-143c): drawn planform, common.wing_area_drawn(), D-278 (span %.2f m, chord to the hinge 0.18375 m, elevons |y| 0.04-0.35, fixed trailing-edge strips |y| 0.403-%.3f and the centre strip WNG-016 |y| <= 0.0395 (D-279, T-143e) at full chord 0.245 m; the gap 0.35-0.403 aft of the hinge and the 0.5 mm elevon end clearances are not counted). The old 0.22 m2 (mission_gate_a.py S, SIZING-A s2) was the B x C rectangle (0.9 x 0.245 = 0.2205); the drawn 0.90 m wing was 0.2034 m2. Follows env A_SPAN." % (PF.B, PF.SEMI), est=True), "clmax": V(0.75, "-", "SRC-A-MGATE", "CLmax 0.75 EST; measured stall replaces it (MISSION s1)", est=True),
        "span_m": V(PF.B, "m", "SRC-A-CADCOMMON", "wing span, cad/amodel/common.py B"),
        "cruise_ms": V(_param("AIRSPEED_CRUISE"), "m/s", "SRC-A-PARAM", "D-300: A.param AIRSPEED_CRUISE. Was 18 (D-255), 17 (MISSION s1)"), "bank_deg": V(_param("ROLL_LIMIT_DEG"), "deg", "SRC-A-PARAM", "D-300: A.param ROLL_LIMIT_DEG, one bank limit for laps and returns. Was 30"),
        "lap_alt_m": V(45.0, "m", "SRC-A-MISSION", "D-300: height of the laps; the descent starts there"),
        "leg_m": V(75.0, "m", "SRC-A-MISSION", "D-300: racetrack leg 75 m with 25 deg of bank; the lap is as long as the 120 m leg with 30 deg that AM-458 decision D8 set (620 m, 33.5 s). The leg that is flown is the leg the need is worked out on (D-290)"),
        "settle_s": V(15.0, "s", "SRC-A-MISSION", "MISSION.md s2: settle to trimmed cruise (A2 EST)", est=True),
        "laps": V(2.0, "-", "SRC-A-MISSION", "MISSION s2: 2 laps"), "goaround_laps": V(1.0, "-", "SRC-A-MISSION", "MISSION s2: 1 go-around lap"),
        "runin_laps": V(0.5, "-", "SRC-A-MISSION", "MISSION s2: run-in <= 1/2 lap"),
        "pack_ah": V(2.8, "Ah", "SRC-A-MGATE", "T-083: O4b pack RDQ 2800 mAh 4S 100C (racedayquads.com, read 2026-11-19, BOM W01); was Tattu 2300 (stale, config study CS-5)"), "pack_v": V(14.8, "V", "SRC-A-MGATE", "4S nominal"),
        "floor_frac": V(0.90, "-", "SRC-A-MGATE", "usable after the 0.90 floor"), "reserve_frac": V(0.80, "-", "SRC-A-MGATE", "20 % reserve"),
        "start_alt_m": V(35.0, "m", "SRC-A-USER", "AM-458 decision D8 (2026-12-24): height at which the forward transition starts. Was 50 m"),
        "climb_ms": V(2.0, "m/s", "SRC-A-MISSION", "MISSION s3: vertical climb 2 m/s (A2)", est=True),
        "hold_s": V(15.0, "s", "SRC-A-MISSION", "D-288 (AM-404): start the transition within 15 s of reaching the start height; flight-procedure limit", est=True),
        "back_gain_m": V(8.0, "m", "SRC-A-D286SIMS", "height gained in the back-transition: 97.6 to 105.4 m in run D286_Z5, 108.2 to 115.4 m in D286_Z5_lua (case.fwd.csv, read 2026-12-24)", est=True),
        "desc_ms": V(_param("Q_WP_SPD_DN"), "m/s", "SRC-A-PARAM", "A.param Q_WP_SPD_DN"), "final_alt_m": V(_param("Q_LAND_FINAL_ALT"), "m", "SRC-A-PARAM", "A.param Q_LAND_FINAL_ALT"),
        "final_ms": V(_param("Q_LAND_FINAL_SPD"), "m/s", "SRC-A-PARAM", "A.param Q_LAND_FINAL_SPD"),
        "detect_s": V(5.0, "s", "SRC-A-MISSION", "MISSION s3: landing detection (ardupilot.org qland-mode.html, read 2026-12-02)"), "goaround_s": V(40.0, "s", "SRC-A-MISSION", "MISSION s3: one hover go-around, flight card 4b", est=True),
        "trans_wh_ref": V(1.56, "Wh", "SRC-A-MGATE", "both transitions at 1.37 kg, EST; taken first from the pack energy (MISSION.md s4); the script line it came from is gone", est=True), "climb_wh_ref": V(0.29, "Wh", "SRC-A-MGATE", "climb at 1.37 kg, EST; as trans_wh_ref", est=True),
        "ref_mass_kg": V(1.37, "kg", "SRC-A-MGATE", "reference mass of the two lines above"),
        "trans_exp": V(1.5, "-", "SRC-A-MGATE", "transition energy scales as (m / 1.37)^1.5, EST", est=True),
        "far_m": V(225.7, "m", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; farthest point from home over every flight inside the card, FN7_ab2_10_calm. Not in it (see far_breach_m): the circle down after a low battery, flights over the fence on purpose, and a failed airspeed sensor. Longest way after a low-battery warning in cruise 229 m (T430h_glb15_a340_s2). Was leg/2 + radius + a run-out of 110.2 m, which left breaching flights out", est=True),
        "far_breach_m": V(333.9, "m", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; farthest point from home in the circle down after a low battery, with a failed airspeed sensor, and in flights over the fence on purpose, the flights that lose battery and radio on the way out just inside the fence included: FN7_snx_rtl", est=True),
        "fence_m": V(_param("FENCE_RADIUS"), "m", "SRC-A-PARAM", "A.param FENCE_RADIUS: ArduPilot records the breach at the radius itself (V4 S1-9). Was 250"), "fence_margin_m": V(_param("FENCE_MARGIN"), "m", "SRC-A-PARAM", "A.param FENCE_MARGIN: warning distance only"),
        "hover_w_measured": V(384.0, "W", "SRC-A-V1", "hover pack power from the electrical input measured by the University of Alabama in Huntsville on the same propeller (T-Motor MT2216, 900 rpm/V), at 1.9788 kg with the 1.10 control margin (V1 E1-2). Information until TP-1", est=True),
        "hover_w_measured_kg": V(1.9788, "kg", "SRC-A-V1", "mass of the line above"),
    }

    # ---------------------------------------------------------------- hover yaw (bench_analysis.py, D184.md)
    P["yaw"] = {"cant_yaw_err_m": V(_cant_yaw_errors(), "m", "SRC-A-CADCOMMON", "two errors per newton of thrust, from the CAD at every run (D-289): size of the summed yaw moment of the four cants (common.py cant_yaw_sum()); summed size of the cants that work against the reaction torque of their own propeller (spin from propulsion.py MRP: UR, LL clockwise)"),
                "cant_term_ref_nm": V(0.201, "N m", "SRC-A-BENCH", "bench_analysis.py: SIZING-A s4 cant term 0.201 N m (EST) at arm x1, cant 14 deg", est=True),
                "arm_factor": V(1.2, "-", "SRC-A-BENCH", "arm x1.2 (D-184)"), "cant_deg": V(17.0, "deg", "SRC-A-BENCH", "CANT 17 deg (D-189; was 16, D-184)"),
                "cant_ref_deg": V(14.0, "deg", "SRC-A-BENCH", "cant of the 0.201 N m figure"),
                "q_model_nmm": V(59.7, "N mm", "SRC-A-D184", "D184.md: model rotor reaction Q 59.7 N mm (EST until bench M3)", est=True),
                "q_gain": V(1.2, "-", "SRC-A-BENCH", "authority = cant term + 1.2 Q (WIND.md s5, bench_analysis.py)")}

    # ---------------------------------------------------------------- stored simulation / analysis results (read, not re-run)
    P["sim"] = {
        "roll_a1_peak_degs": V(87.6, "deg/s", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; lowest peak roll rate of roll100, roll125 (elevons 25 % stronger) and roll100_high (high drag). Was 61.8", est=True),
        "roll_a1_bank_change_s": V(1.05, "s", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; longest of the three roll runs, 60 deg from the bank at the commanded reversal (D-255 definition). Was 1.47", est=True),
        "roll_141_degs": V(106.9, "deg/s", "SRC-A-D195SITL", "D-195: SITL case=roll, 1.455 kg (target), cant 17, D-191 gains, CAD CG 21.47, S5010 aero, FBWA throttle held (rollthr 1650, 16.3-19 m/s), run R5_rt65: 6,126 / 57.3. Roll steps at the old 1500 stick decelerate to 14.4 m/s and give 86.7 deg/s (R5_roll, elevon at its stop): not a cruise state"),
        "roll_150_degs": V(106.4, "deg/s", "SRC-A-D195SITL", "D-195: SITL case=roll, 1.47 kg (the gate), same conditions, run R5_rt65g (106.7 at the forward trim end CG 19.3, R5_rt65f); D-255: with RLL2SRV_RMAX 45 / TCONST 0.9 the commanded rate is capped: A1-trim SITL at 1.881 kg peaked at 62 deg/s and made the 60 deg change in 1.50 s (T101TU09_T074, Category B 1.7 s); these D-195 values (RMAX 150) are records"),
        "elevon_peak_deg": V(11.5, "deg", "SRC-A-D195SITL", "D-195: worst elevon peak in the transition runs at the CAD CG, 1.455 / 1.47 kg (R5_t0, R5_g0 11.5; wind 4 m/s 10.3; CG 19.3 forward trim end 12.0, R5_cgf)"),
        "pitch_use_15_worst": V(0.573, "-", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; worst of every flight, phase and CG from 24.0 to 30.75 mm: T430h_b0_cg24.0_high_a350_s2, return. Largest mean of the two elevons over 15 deg. The older 0.50 left out the return and the 0.72 of its own round", est=True),
        "lean_belly_5ms_deg": V(28.6, "deg", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; run FN7_belly5. Was 28.5", est=True),
        "wind_ge85_s": V(0.65, "s", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; worst of all flights and hover runs, every phase: FN7_ab2_10_calm, return (hover runs 0.00 s). Was 0 s from hover runs only", est=True),
        "wind_cap_s": V(0.20, "s", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; every phase, up to the wind limits of the flight card (belly5: 5 m/s)", est=True),
        "cn_beta": V(0.17626, "1/rad", "SRC-A-LATDIR", "python -I sitl/latdir_a.py 18 27.06 0.3 1.9810, 2026-12-24: fins + wing 0.21075, propellers -0.03449; propeller slope 0 to 0.6 gives 0.211 to 0.142. Was 0.17652", est=True),
        "wind_peak": V(0.791, "-", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; highest motor output in the pure hover runs, FN7_h60s1", est=True),
        "land_after_deg": V(6.1, "deg", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; largest lean from first contact to the end of the log over 756 landings, FN7_grip_calm_s2; 0 fell", est=True),
        "turn_med": V(1.195, "-", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; lowest median over the flights: T430h_gcr2_turn_a20", est=True),
        "turn_low": V(1.132, "-", "SRC-A-FN7b", "mechanism/out/T353_table/final_FN7b.json (2026-12-24, docs/audits/2026-12-24-decision-fixes.md): 1.9810 kg and the heaviest aircraft of the card (D-297), flying CG 27.06 mm, CG 4.19 mm to the left and 7.03 mm to the back as drawn; lowest moment over the flights: FN7_sd_mf_cg24.0_a340_s5", est=True),
        "entry_wind_lo_w": V(1.30, "-", "SRC-A-FN7b", "docs/audits/2026-12-24-T354-phase-limits.md: lowest entry thrust flown and passed, still air, high drag and 2.0 m/s of wind (read at 2 m, growing with height) up to 20 deg off the heading", est=True),
        "entry_wind_hi_w": V(1.44, "-", "SRC-A-FN7b", "docs/audits/2026-12-24-T354-phase-limits.md: highest entry thrust that keeps every limit in 2.0 m/s of wind (read at 2 m, growing with height) up to 20 deg off the heading", est=True),
        "mass_limit_fly_kg": V(2.020, "kg", "SRC-A-FN7b", "docs/audits/2026-12-24-T370-mass-limit.md: heaviest built aircraft that keeps every limit from 1.30 to 1.44 x weight in 2.0 m/s of wind (read at 2 m, growing with height) up to 20 deg off the heading, CG and thrust line as drawn; forward transition on a fresh pack (15.65 V at rest), return on a used one (14.92 V)", est=True),
        "mass_limit_static_kg": V(2.000, "kg", "SRC-A-FN7b", "docs/audits/2026-12-24-T370-mass-limit.md: the same with the fixed motor cap 0.94 (spin_cap.lua not running), flights T379_*", est=True),
        "tipover_deg": V(30.74, "deg", "SRC-A-T337", "docs/audits/2026-12-24-T352-tip-over.md, mechanism/out/T351_trim/tip_2704.txt: outer pad edge toward the CG, pack at the forward stop (21.57 mm); 30.93 at 24.0 mm, 31.18 as flown. Was 30.77", est=True),
        "gust_n_vd": V(2.74, "g", "SRC-A-STRUCT-RUN", "D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s2 gust U 4 m/s at VD 24: n 2.74 (stall line 3.11); was 2.73 / 3.04 at 1.9611 kg (D-278 in-memory run). Old: (was 2.73) D-278 (T-143c): structures_a.py s2 re-run at span 0.95 m, S 0.22136, 1.9611 kg: gust U 4 m/s at VD 24, n 2.73 (stall line 3.04; was 2.71 / 3.16 at 0.90 m and 1.8796 kg). Old: structures_run.md s2 (T-084 rerun, 1.8796 kg): gust U 4 m/s at VD 24, n 2.71 (stall line 3.16); was 3.01 / 3.96 in iter3_run.md (MN2212 era)"),
        "flutter_hot_ms": V([34.5, 37.0, 40.0], "m/s", "SRC-A-T346", "mechanism/out/T346_sims/flutter_t346b.log, docs/audits/2026-12-24-T346-structure-reruns.md s8 (T-346b, 2026-12-24: 40,000 cSt fluid, wing parts 241.9 g, 9.90 g balance strip, elevon CG and inertia from the drawn section; spar and tape stiffness only, so a lower bound; with the calculated glass-skin stiffness 47.5 or more): hot 50 C, lowest of cf 0.25 / 0.35, kd / nom / hi. Was 36.5 / 39.0 / 43.0", est=True),
        "flutter_nom_ms": V([38.5, 41.5, 46.5], "m/s", "SRC-A-T346", "mechanism/out/T346_sims/flutter_t346b.log, docs/audits/2026-12-24-T346-structure-reruns.md s8 (T-346b, 2026-12-24: 40,000 cSt fluid, wing parts 241.9 g, 9.90 g balance strip, elevon CG and inertia from the drawn section; spar and tape stiffness only, so a lower bound; with the calculated glass-skin stiffness 56.5 or more): 25 C, kd / nom / hi. Was 39.5 / 42.5 / 47.5", est=True),
        "flutter_cold_ms": V([41.5, 44.5, 50.5], "m/s", "SRC-A-T346", "mechanism/out/T346_sims/flutter_t346b.log, docs/audits/2026-12-24-T346-structure-reruns.md s8 (T-346b, 2026-12-24: 40,000 cSt fluid, wing parts 241.9 g, 9.90 g balance strip, elevon CG and inertia from the drawn section; spar and tape stiffness only, so a lower bound; with the calculated glass-skin stiffness no onset up to 99): 0 C, kd / nom / hi. Was 41.0 / 44.5 / 50.5", est=True),
        "flutter_half_kd_ms": V(27.0, "m/s", "SRC-A-T346", "mechanism/out/T346_sims/flutter_t346b.log, docs/audits/2026-12-24-T346-structure-reruns.md s8 (T-346b, 2026-12-24: 40,000 cSt fluid, wing parts 241.9 g, 9.90 g balance strip, elevon CG and inertia from the drawn section; spar and tape stiffness only, so a lower bound; with the calculated glass-skin stiffness 37.0): damper half filled, kd corner: first unstable step of a 0.5 m/s grid. Was 29.0", est=True),
        "wing_flutter_ms": V([91.2, 91.1], "m/s", "SRC-A-V4", "docs/audits/2026-12-22-audit-verification-V4.md S1-3 (mechanism/out/T286_data/V4/flutter_gjy_span.txt): CAD wing mass 263.4 g, stiffness per span zone 39.56 / 109.36 / 4.65 N m2 (T084_data/cell_props.txt lower bound, calculated, not measured): fin on the tip, kd / nom (hi not run). Spar and tape only: kd 39.3", est=True),
        "wing_flutter_nofin_ms": V([100.0, 100.0], "m/s", "SRC-A-V4", "docs/audits/2026-12-22-audit-verification-V4.md S1-3 (mechanism/out/T286_data/V4/flutter_gjy_span.txt): CAD wing mass 263.4 g, stiffness per span zone 39.56 / 109.36 / 4.65 N m2 (T084_data/cell_props.txt lower bound, calculated, not measured): fins off, kd / nom, no onset up to 100 m/s, stored as 100 = over 100. Spar and tape only: kd 25.9, BELOW the 28.8 line, so this case rests on the skin stiffness and the wing twist test", est=True),
        "divergence_ms": V(118.0, "m/s", "SRC-A-FLUTTER", "D-278 (T-143c): flutter_a.q_div at span 0.95 m, CLa 3.916 (Helmbold, drawn S), kd GJ 4.48, e/c 0.10 = 118 m/s, T143_data/flutter_wing_t143.md (was 128). Old: FLUTTER.md verdict: divergence 286-383 / 181-242 / 128-171 m/s; lowest, kd, e/c 0.10"),
        "reversal_3d_ms": V([33.8, 38.4], "m/s", "SRC-A-FIXES", "D-278 (T-143c): flutter_a.reversal at span 0.95 m, y 0.04-0.35, kd / nom = 33.8 / 38.4 (was 37.0 / 42.0), T143_data/flutter_wing_t143.md. Old: FIXES s1.3: control reversal y 0.04-0.35, 3-D lift, e/c 0.10, kd / nom (2-D strip bound 28 / 32 m/s)"),
        "reversal_2d_ms": V([26.7, 30.3], "m/s", "SRC-A-FIXES", "D-278 (T-143c): 2-D strip bound at 0.95 m, kd / nom = 26.7 / 30.3 (was 28 / 32), T143_data/flutter_wing_t143.md. Old: FIXES s1.3: the 2-D strip bound, kd / nom"),
        "vib_below_hz": V([44.0, 47.0, 54.0], "Hz", "SRC-A-STRUCT-RUN", "D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s4 spar-only beam FE, highest strongly coupled mode below the band (96-328 Hz at the new rpm schedule): kd 44 / nom 47 / hi 54 Hz (limit 96). The previous structures_run.md already printed 45 / 48 / 54, so the stored 66 / 69 / 81 did not match its own source file (a pre-existing mismatch; not explained). Old: (was [66.0, 69.0, 81.0]) structures_run.md s4 (T-084 rerun, X2216, spar-only beam FE): highest strongly coupled mode below the band, kd / nom / hi; was 63 / 67 / 77 (iter3_run.md). Does not include the in-band strong mode: see vib_inband_corners"),
        "vib_above_hz": V([404.0, 432.0, 490.0], "Hz", "SRC-A-STRUCT-RUN", "D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s4 lowest strongly coupled mode above the band: kd 404 / nom 432 / hi 490 Hz (limit 328); the previous file printed 429 / 459 / 521. Old: (was [438.0, 474.0, 532.0]) structures_run.md s4 (T-084 rerun, X2216, spar-only beam FE): lowest strongly coupled mode above the band, kd / nom / hi; was 432 / 462 / 524 (iter3_run.md)"),
        "vib_inband_corners": V(3, "-", "SRC-A-T085", "T-151D (2026-12-08, mechanism/out/T151D_report.md s2): T-085 method re-run at span 0.95 m (t151d_corners.py -> t151d_corners.txt): credible-bound modes 96.1 / 98.7 / 104.2 Hz; 3 of 3 corners in band with the T-085 band 94-321 Hz (stored value 3 reproduced); 2 of 3 with the current band at 1.9625 kg, 96.46-327.74 Hz (kd 96.1 Hz falls 0.36 Hz below the edge). Limit D-185 (a): 0 strong modes in band: FAIL under both bands (known condition, limit unchanged). Value kept at the T-085-band count 3 (the worse of the two). Before: D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s4 spar-only model again has one strong in-band mode (cy 0.55) at every corner: kd 197 / nom 211 / hi 239 Hz (FAIL at 3 of 3). The stored count itself is the credible-bound upgraded-model count of T-085, which was NOT re-run: still STALE. Old: (was 3) structures_run.md s4: spar-only model has a strong mode (cy 0.52) IN the 94-321 Hz band at kd 201 / nom 215 / hi 244 Hz (FAIL at all 3 corners); T085_report.md s3.1 and D-236: the upgraded model (pad / tray / hub bounds) has the governing strong mode at 94.6-108.7 Hz (cx 0.74-0.85, cy 1.12-1.35), D-185 (a) FAIL in 23 of 24 bound groups, the one passing group by 0.1 Hz. Count of corners (kd / nom / hi) with a strong mode in the band, credible bound (cell nominal, 6061 hub, nominal pad)", est=True),
        "hover_1p_rpm_lo": V(6945.0, "rpm", "SRC-A-STRUCT-RUN", "D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s4 hover derate 1.0 at 1.9625 kg (prop_a.py hover): 6,945 rpm, 1P 116 Hz; band edge 96 Hz. Old: (was 6789.0) structures_run.md s4: lowest of the five operating rpm, hover derate 1.0 at 1.8796 kg with the SunnySky X2216 prop schedule (prop_a.py), 1P 113 Hz; was 6,018 (A-P10(a), MN2212 era); gives the band edge 94.3 Hz (structures_run.md: 94 Hz)"),
        "hover_lean_2p_hz": V(273.1, "Hz", "SRC-A-STRUCT-RUN", "D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s4 hover lean 1.3 W: 8,193 rpm / 60 x 2 = 273.1 Hz (cruise 2P 248 Hz); band edge 328 Hz. Old: (was 267.6) structures_run.md s4: highest 2P of the five operating rpm = hover lean 1.3 W, 8,028 rpm / 60 x 2 (the cruise 2P is 248 Hz; renamed from cruise_2p_hz_hi in review round 3 m-E); gives the band edge 321 Hz (structures_run.md: 94-321 Hz); was 253 Hz (A-P10(a), MN2212 era)"),
        "vib_fc_ms2": V([9.83, 16.72, 10.04, 17.15, 13.28, 25.36], "m/s2", "SRC-A-T347", "docs/audits/2026-12-24-T347-vibration-gain.md, mechanism/out/T347_sims: 432 cases at 1.9810 kg on the settled CAD (D-292), roll rate gains x 0.95 (D-282), Q_A_RAT_PIT_FLTD 20 (D-296); order kd / nom / hi, each at 1 % then 0.5 % structural damping; masses not grown (the larger). Worst: pack at the flying stop, 6061 hub, nominal pad, 6,025 rpm. Was 25.11 (T-145D)", est=True),
        "gm_nominal": V([3.10, 3.05, 3.03, 2.90, 2.60, 2.37, 2.44, 2.44, 2.40], "-", "SRC-A-T347", "docs/audits/2026-12-24-T347-vibration-gain.md, mechanism/out/T347_sims: 432 cases at 1.9810 kg on the settled CAD (D-292), roll rate gains x 0.95 (D-282), Q_A_RAT_PIT_FLTD 20 (D-296); Order pitch / roll / yaw, each kd, nom, hi. PITCH: every task computed with the torque of the leaning motors (pit_full_t369.py, 9,216 records, refined). ROLL: sweep value divided by 0.882, the share of the demanded torque the leaning motors give in roll (gm_t365.py), and by 1.0155 for the grid step; the lowest one refined. YAW: sweep value divided by 1.0155; the lowest one refined. All pitch margins before D-296 (2.667 at D-286, 2.094 on the CAD of 2026-12-24) were about 12 % too high; 2.13 and 2.119 were roll margins, about 12 % too low: the code scaled the motors to 1 N m per N m of demand, they give 1.12 in pitch. Correct value with the old 60 Hz D filter: 1.856, a fail. The propeller notch reference (0.42 or 0.343) and the throttle (0.30 to 0.75) change these by less than 0.12 (gm_t375.txt). Modes at their nominal frequency", est=True),
        "gm_shifted": V([3.10, 3.05, 3.00, 5.05, 3.43, 2.56, 2.16, 2.36, 2.44], "-", "SRC-A-T347", "docs/audits/2026-12-24-T347-vibration-gain.md, mechanism/out/T347_sims: 432 cases at 1.9810 kg on the settled CAD (D-292), roll rate gains x 0.95 (D-282), Q_A_RAT_PIT_FLTD 20 (D-296); Order pitch / roll / yaw, each kd, nom, hi. PITCH: every task computed with the torque of the leaning motors (pit_full_t369.py, 9,216 records, refined). ROLL: sweep value divided by 0.882, the share of the demanded torque the leaning motors give in roll (gm_t365.py), and by 1.0155 for the grid step; the lowest one refined. YAW: sweep value divided by 1.0155; the lowest one refined. All pitch margins before D-296 (2.667 at D-286, 2.094 on the CAD of 2026-12-24) were about 12 % too high; 2.13 and 2.119 were roll margins, about 12 % too low: the code scaled the motors to 1 N m per N m of demand, they give 1.12 in pitch. Correct value with the old 60 Hz D filter: 1.856, a fail. The propeller notch reference (0.42 or 0.343) and the throttle (0.30 to 0.75) change these by less than 0.12 (gm_t375.txt). Modes shifted -20 %; pitch kd and nom are lower bounds (the record keeps the lowest of the three shifts)", est=True),
        "gm_shifted_up": V([3.10, 3.05, 3.00, 2.72, 2.64, 2.64, 2.44, 2.22, 2.22], "-", "SRC-A-T347", "docs/audits/2026-12-24-T347-vibration-gain.md, mechanism/out/T347_sims: 432 cases at 1.9810 kg on the settled CAD (D-292), roll rate gains x 0.95 (D-282), Q_A_RAT_PIT_FLTD 20 (D-296); Order pitch / roll / yaw, each kd, nom, hi. PITCH: every task computed with the torque of the leaning motors (pit_full_t369.py, 9,216 records, refined). ROLL: sweep value divided by 0.882, the share of the demanded torque the leaning motors give in roll (gm_t365.py), and by 1.0155 for the grid step; the lowest one refined. YAW: sweep value divided by 1.0155; the lowest one refined. All pitch margins before D-296 (2.667 at D-286, 2.094 on the CAD of 2026-12-24) were about 12 % too high; 2.13 and 2.119 were roll margins, about 12 % too low: the code scaled the motors to 1 N m per N m of demand, they give 1.12 in pitch. Correct value with the old 60 Hz D filter: 1.856, a fail. The propeller notch reference (0.42 or 0.343) and the throttle (0.30 to 0.75) change these by less than 0.12 (gm_t375.txt). Modes shifted +20 %; pitch values are lower bounds (the record keeps the lowest of the three shifts)", est=True),
    }

    # ---------------------------------------------------------------- servo (FIXES2 s2, SERVO.md)
    P["servo"] = {"stall_72_nm": V(0.440, "N m", "SRC-A-FIXES2", "AM-071 (audit M-2): ES3054HV at 8.0 V (Kakute H743-Wing Vx jumper 8 V; the board has no 7.2 V setting), linear between 3.4 kgf cm at 6.0 V and 4.7 at 8.4 V (EST); key name kept from the 7.2 V basis (was 0.397)", est=True),
                  "hinge_vd_nm": V(0.151, "N m", "SRC-A-FIXES2", "FIXES2 s2: hinge moment at VD, +-20 deg (0.146 x 0.31 / 0.30)", est=True),
                  "preload_nm": V(0.0, "N m", "SRC-A-FIXES2", "D-271 (T-114, AM-104 subtract): hinge preload strips removed (were 0.0093 N m, FIXES2 s2): free play now 0.863 deg <= 1.0 with the #58 / 1.90 mm holes and flutter is checked for any hinge stiffness K 0.01-20 N m/rad, so the strips no longer carry a check"),
                  "damper_slew_nm": V(0.03136, "N m", "SRC-A-FIXES2", "D-283 (T-156): 40,000 cSt fluid: 0.0098 N m x 40,000 / 12,500 = 0.03136 N m (t151b_mid_raw.json servo 40000 damper_slew_nm 0.03136; mechanism/out/T151B_report.md; c proportional to viscosity, EST). Before: FIXES2 s2: damper at servo slew, 25 C, 0.0098 N m with the 12,500 cSt fluid (no-load slew 8.0-9.5 rad/s, a bounding basis); x2.8 = 0.02744 for the 35,000 cSt fluid (D-271, T-114: DMP_C x2.8, c proportional to viscosity, EST)", est=True),
                  "damper_slew_cold_nm": V(0.053626, "N m", "SRC-A-FIXES2", "D-283 (T-156): 40,000 cSt fluid, 0 C: 1.71 x 0.03136 = 0.0536256 N m (t151b_mid_raw.json servo 40000 damper_slew_cold_nm 0.053625599999999995; stored at 5 significant digits as 0.053626). Before: D-271: damper at 0 C = 1.71 x the 25 C value (PDMS viscosity-temperature coefficient VTC 0.60 = 1 - eta(99 C) / eta(38 C), Dow XIAMETER PMX-0210 data sheet (galindberg.se copy, read 2026-12-02), Arrhenius fit E/R 1739 K -> eta(0 C) / eta(25 C) = 1.71; was x2 EST): 1.71 x 0.02744 = 0.04692 N m", est=True),
                  "load_factor": V(1.5, "-", "SRC-A-FIXES2", "required = 1.5 x load (SERVO.md s1)"),
                  "arm_mm": V(8.5, "mm", "SRC-A-FIXES2", "D-212 rev 2: servo arm hole 8.5 mm (CAD ARM_R; was 12 mm, FIXES2 s1.3); arm hole row of the ES3054HV arm not published", est=True), "horn_mm": V(9.155, "mm", "SRC-A-FIXES2", "D-212 rev 2: horn hole 9.155 mm directly above the hinge axis (CAD HORN_R = ROD_Z - HINGE_Z; was 12.9 mm on the 44 deg line, FIXES2 s1.3)", est=True)}

    # ---------------------------------------------------------------- structures and foam (stored MS, read from the tables)
    P["struct"] = {
        "ms_spar": V(1.70, "-", "SRC-A-STRUCT-RUN", "D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s3 row 1: unrelieved ult x fitting 11.4 N m, 129.5 MPa vs 350, MS +1.70 (unchanged); tip deflection 9.2 mm of 475 mm (1.9 %, limit 5 %). The run_all warning 'stored 1.7 against 1.966 computed' was the stress transcribed in proofs/explain_a.py (118 MPa, the 1.8796 kg / 0.90 m value): the stored 1.70 was right, the transcription was fixed. Old: (was 1.70) D-278 (T-143c): structures_a.py sections 1-3 re-run in memory (mechanism/out/T143_data/structures_s1_s3_t143.md) at span 0.95 m, drawn S 0.22136 m2 and the predicted mass 1.9611 kg (cad_mass.json): unrelieved ult x fitting 11.4 N m, 129 vs 350 MPa, tip deflection 9.2 mm of 475 mm (1.9 %); was 1.98 at 0.90 m and 1.8796 kg (the span and mass change are not separated). Old: AM-071 (audit M-7): structures_run.md s3 row 1, spar 12x10 root bending, ult x fitting, unrelieved 10.3 N m at 1.8796 kg, 118 vs 350 MPa; was 2.73 (iter2, 1.50 kg, 4.78 N m)"),
        "ms_bond_thin": V(0.11, "-", "SRC-A-STRUCT-RUN", "T-151D (2026-12-08, mechanism/out/T151D_report.md s3): t083_path.py (copy t151d_path.py, D279 inputs: 0.95 m, 1.9625 kg, CG 27.53 / 22.96 mm) re-run at zeta 0.05: N4a RF x 2.23 = 1.11 (fly) and 1.11 (fwd) (path_t151d_fly_z005.txt, path_t151d_fwd_z005.txt), MS +0.11 unchanged, limit RF >= 1: PASS (thin); the landing demand itself was not re-run (D279 demand_d279_* is the input); the row at zeta 0.10 stays 0.94 (D279 file), outside the claim. Before: AM-071 (audit M-7): the PETG rib saddle no longer exists (D-226 fin node); structures_run.md s6 fin node FIN-005 / FIN-009 / straps N1-N6, min RF 1.11 at pad zeta 0.05 (x2.23) -> MS +0.11; was 0.34 (iter2 saddle)", est=True),
        "ms_arm_strike": V(0.2, "-", "SRC-A-STRUCT-RUN", "T-115 / D-272: arm 10x8 prop strike, 9.8 N m, 291 MPa vs 350 (arm_cup_checks.md re-run with the real 10x8 section: ARM = 0.010 / 0.008); was 0.82 at 12x10; PREVIOUS NOTE: AM-071 (audit M-7): structures_run.md s4 mount table, arm 12x10 prop strike 30 N at lever 0.246 + 0.080 m = 9.8 N m, 192 vs 350 MPa (t083_cup_checks.md +0.82); was 1.41 (iter2)", est=True),
        "ms_bridge_crash": V(5.24, "-", "SRC-A-STRUCT-RUN", "AM-071 (audit M-7): structures_run.md s4 mount table, bridge 16x14, pack + hub + tray + doublers at 12 g crash (355 g, 5.4 N m), 56 vs 350 MPa; was 2.87 (iter2 12x10). Old note: the D-206 16x14 bridge is stiffer and stronger, so this stands as a lower bound"),
        "bridge_od_mm": V(16.0, "mm", "SRC-A-D206BR", "D-206: bridge 16x14 (cad/amodel/wing.py BR_OD)"),
        "bridge_id_mm": V(14.0, "mm", "SRC-A-D206BR", "D-206: bridge 16x14 (cad/amodel/wing.py BR_ID)"),
        "bridge_roll_f2_nm": V(2.94, "N m", "SRC-A-T346", "docs/audits/2026-12-24-T346-structure-reruns.md s3 (mechanism/out/T346_sims/bridge_t346.txt): worst uncapped motor fault with the corrected motor cant of D-289, X2216 load set, bridge alone (no struts, tray pad or inertia relief). Was 5.16 with the old cant", est=True),
        "bridge_roll_s2_nm": V(7.93, "N m", "SRC-A-D206BR", "bridge_torsion_d206.md: S2 prop strike 30 N in the disc plane, roll moment about the bridge axis, bridge alone"),
        "cf_shear_mpa": V(30.0, "MPa", "SRC-A-D206BR", "fea_arm.py ALLOW cf_shear (EST, no coupon)", est=True),
        "k_cf": V(1.725, "-", "SRC-A-D206BR", "structures_a.py KF = 1.5 x 1.15 (CFRP)"),
        "k_strike": V(1.0, "-", "SRC-A-D206BR", "D-202: prop strike is a damage case at factor 1.0"),
        "ms_rib_torsion": V(0.010, "-", "SRC-A-T337", "docs/audits/2026-12-24-T337-landing.md (mechanism/out/T337_land/strength_d286_fly_z002005010.json): 1.9810 kg, flying CG 27.04 mm; fin-rib rows R1 / R2 x 2.23, lowest RF over zeta 0.02 / 0.05 / 0.10 = 1.010; thin. At zeta 0.05 or less 1.13. Was 1.028", est=True),
        "ms_fin_inplane": V(1.90, "-", "SRC-A-ITER2M", "D-280 (T-145E, 2026-12-06): structures_a.py run in full at span 0.95 m, 1.9625 kg (cad_mass.json), CAD part table D279 (redesign/qp/A/structures/structures_run.md; previous file mechanism/out/T145_data/structures_run_before.md). s5 envelope: worst peak foot load at pad zeta <= 0.05 is now 60 N (zeta 0.05, mu 0.30; was 57 N) at 37.5 N plateau / 22 mm / 33 mm pad: 60 N x 0.1937 m = 11.62 N m -> 120.5 MPa (78.8 MPa x 11.62 / 7.6 N m) vs 350 -> MS +1.90 (same scaling, EST); was 2.06 / 114.5 MPa. Old: (was 2.06) AM-071 (audit M-7): iter2 fin tube 16x14 (same tube) in-plane, 78.8 MPa at 42 N x 0.18 m = 7.6 N m, scaled to the current worst foot load at pad zeta <= 0.05, 57 N (structures_run.md s5 envelope), at the fin length FIN_H 0.1937 m (T-084): 11.0 N m -> 114.5 MPa vs 350 -> MS +2.06 (stress linear in moment, EST); was 3.44", est=True),
                "ms_cup_headpull_strike": V(round(20.0 / (22.0 / 17.0) - 1, 2), "-", "SRC-A-V2", "docs/audits/2026-12-22-audit-verification-V2.md E2-7: 30 N strike, 22 N per M3 screw on about 17 mm2 of PETG under the nyloc nut = 1.3 MPa, against 20 MPa EST", est=True),
        "ms_cup_plate_strike": V(round(1 / 0.75 - 1, 2), "-", "SRC-A-T115CUP", "T115_cup_fea.md, Review M1 response: 30 N strike, layer-strength utilisation 0.75 EST of 9.5 MPa (scaled, not run) -> +0.33, the lower one; in-layer FE utilisation 0.66 of 20 MPa -> +0.52", est=True),
        "ms_cup_screw_hole_s3": V(round(20.0 / 2.4 - 1, 2), "-", "SRC-A-V2", "docs/audits/2026-12-22-audit-verification-V2.md E2-7 and mechanism/out/T286_data/E2/hand.txt row 16: 2.4 N m blade stop on four M3 at radius 17 mm, 35 N per screw, 2.4 MPa in the 5 mm PETG hole, against 20 MPa EST", est=True),
        "ms_cup_bond_strike": V(1.14, "-", "SRC-A-ARMCUP", "T-115: arm_cup_checks.md cup-to-arm bond 0.94 vs 2.0 MPa on the 10 mm tube; was 1.88; PREVIOUS NOTE: arm_cup_checks.md: cup-to-arm bond, strike torsion + torque couple, 0.69 vs 2.0 MPa (EST)", est=True),
        "ms_arm_strike_blade": V(0.2, "-", "SRC-A-ARMCUP", "T-115 / D-272: arm 10x8 root bending with the blade offset, 291 vs 350 MPa; was 0.82; PREVIOUS NOTE: arm_cup_checks.md: arm root bending with the blade offset (30 N x 0.326 m = 9.8 N m), 192 vs 350 MPa", est=True),
        "ms_fatigue_hub_wall": V(0.64, "-", "SRC-A-ARMCUP", "arm_cup_checks.md: hub arm-socket wall, 0 to cap thrust, 2000 cycles, 6.11 MPa against 10 MPa. The 10 MPa is a PETG allowable (EST), conservative for the 6061 hub; no cited 6061 endurance value is in the repo", est=True),
        "ms_fatigue_arm": V(8.87, "-", "SRC-A-ARMCUP", "T-115: arm tube 10x8 bending amplitude 14.2 vs 140 MPa at 4e6 cycles; was 15.32; PREVIOUS NOTE: arm_cup_checks.md: arm tube bending amplitude 8.6 vs 140 MPa at 4e6 cycles (knock-down 0.40 EST)", est=True),
        "landing_stroke_mm": V(21.45, "mm", "SRC-A-T337", "docs/audits/2026-12-24-T337-landing.md, mechanism/out/T351_trim: 1.9810 kg, CG 24.0 mm (forward flying limit), 1.2 m/s sink, 0.70 m/s side drift, worst corner of the accepted foam region. 21.22 at 0.65 m/s, 21.38 at the forward stop. Foam plateau and damping unmeasured (TP-3): EST. Was 20.62 without side drift", est=True),
        "landing_stroke_max_mm": V(22.0, "mm", "SRC-A-REQ", "D-277 (T-141, AM-117): A-P13 basis 22 mm usable crush on the 33 mm foot pad (CAD X_GROUND 0.3405, GER-002 12x15x33); was 20 mm on the 30 mm pad. The 22 of 33 is the D-243 2/3 crush CONVENTION (20 of 30, TP-3 fallback 24 of 36), not a measured densification strain: TP-3 must measure the usable stroke on the 33 mm pad"),
        "foam_ms_fin_slot": V(0.81, "-", "SRC-A-FOAM103", "foam_103.md: bearing at the fin slot, 57 vs 103 kPa (compressive 103 kPa, data sheet)"),
        "foam_ms_tray_quarter": V(0.36, "-", "SRC-A-FOAM103", "foam_103.md: pack tray, 12 g crash, a quarter of the slot floor carrying, 76 vs 103 kPa"),
        "foam_ms_servo_stall": V(0.51, "-", "SRC-A-T293", "T293_sims/foam_t293.md, confirmed in V4 S1-2: servo stall 0.440 N m, epoxy on four walls, 57 against 86 kPa (shear EST)", est=True),
        "foam_ms_cap_peel": V(0.38, "-", "SRC-A-T335", "structures/stop_tab_a.py (T-335, 2026-12-24): 2 x 22.7 N stop force x 1.4375 on 698 mm2 = 93.5 against 129 kPa (tension EST), load spread evenly; one wedge alone without spreading 0.78 MPa, a fail: coupon TP-18b decides. Was 0.19 with the old stop", est=True),
    }

    # ---------------------------------------------------------------- elevon linkage strength (D-212 rev 3), read from the machine-readable check outputs
    ll = json.loads((A / "mechanism" / "out" / "linkage_loads_check.json").read_text(encoding="utf-8"))
    kin = json.loads((A / "mechanism" / "out" / "linkage_kinematics.json").read_text(encoding="utf-8"))
    rib, bl, el, leg = ll["horn_rib_foam"], ll["horn_blade"], ll["elevon_torsion_foam_only"], ll["z_bend_leg"]
    gc, rg, sb = ll["glass_cell_D271"], ll["horn_rib_foam_glass_D271"], ll["horn_strap_bond_D271"]      # D-271 (T-114): glass-skin load path replaces the foam-only / PETG-only numbers (kept in the JSON as the superseded record)
    kb, sp = ll["keeper_bridge_MEC008"], ll["servo_speed_torque_T056"]["cases"]["6.0V_pair_0.333"]
    S = "SRC-A-LINKLOADS"
    P["linkage"] = {
        "f_hold_n": V(round(ll["inputs"]["F_hold_N"], 2), "N", S, "rod force at the VD hinge moment, max over +-20 deg (elevon_dynamics.py)", est=True),
        "f_stall_n": V(round(ll["inputs"]["F_stall_N"], 2), "N", S, "servo stalled into the stop / jammed elevon: 0.440 N m at 8 V / (8.5 mm x min arm lever 0.910, +21 deg; lever from linkage_loads_check.json)", est=True),
        "rib_foam_hold_kpa": V(round(rg["hold"]["factored_kPa"], 2), "kPa", S, "D-271: horn rib strapped to the 2-ply glass skin cell, so the foam beside it strains only with the cell twist (Bredt-Batho cell + foam in parallel, G_skin 3.0 GPa EST, t 2 x 0.05 mm, foam E 10 MPa), hold x 2.156; superseded foam-only beam-on-foundation value %.0f kPa (tape skin not credited)" % rib["hold"]["factored_kPa_max"], est=True),
        "rib_foam_stall_kpa": V(round(rg["stall"]["factored_kPa"], 2), "kPa", S, "D-271: same glass-cell foam share at the whole stall torque, x 1.4375; superseded foam-only value %.0f kPa" % rib["stall"]["factored_kPa_max"], est=True),
        "elevon_torsion_hold_kpa": V(round(gc["hold"]["foam_factored_kPa"], 2), "kPa", S, "D-271: elevon foam shear in the glass-skinned closed cell (foam share of the twist), outboard share %.2f of the VD hinge moment, x 2.156; superseded foam-only Saint-Venant value %.0f kPa (tape skin not credited)" % (el["outboard_span_fraction"], el["hold"]["factored_kPa"]), est=True),
        "elevon_skin_hold_mpa": V(round(gc["hold"]["skin_factored_MPa"], 2), "MPa", S, "D-271: skin shear q = T / (2 A), tau = q / t in the 2-ply 1080 glass cell (A %.1f mm2, t 2 x 0.05 mm), hold x 2.156" % gc["A_mm2"], est=True),
        "elevon_skin_stall_mpa": V(round(gc["stall"]["skin_factored_MPa"], 2), "MPa", S, "D-271: same skin shear at the whole stall torque F_stall x 9.155 mm, x 1.4375", est=True),
        "skin_shear_allow_mpa": V(round(gc["skin_allow_MPa_EST"], 1), "MPa", S, "0/90 wet-layup E-glass in-plane shear allowable, EST (no sourced value found, '-' source; elevon-load-path-2026-12-02.md)", est=True),
        "strap_stall_mpa": V(round(sb["tau_MPa"], 2), "MPa", S, "D-271: horn strap bond at stall, (F + F h / L_rib) x 1.4375 = %.1f N over 2 laps x 8 mm x %.1f mm x 2 edges = %.0f mm2" % (sb["force_factored_N"], sb["L_rib_mm"], sb["area_mm2"]), est=True),
        "strap_allow_mpa": V(round(sb["allow_MPa_EST"], 1), "MPa", S, "epoxy / glass lap shear allowable, EST", est=True),
        "blade_root_hold_mpa": V(round(bl["hold"]["root_factored_MPa"], 2), "MPa", S, "horn blade governing section, in-layer, x 2.156", est=True),
        "blade_root_stall_mpa": V(round(bl["stall"]["root_factored_MPa"], 2), "MPa", S, "horn blade governing section at 56.9 N, x 1.4375", est=True),
        "bearing_hold_mpa": V(round(bl["hold"]["cf"]["bearing_factored_MPa"], 2), "MPa", S, "D-271: 1.0 mm clevis pin bearing on the two 0.5 mm CF cheeks (PETG ignored), x 2.156; superseded PETG-only %.1f MPa" % bl["hold"]["bearing_factored_MPa"], est=True),
        "bearing_stall_mpa": V(round(bl["stall"]["cf"]["bearing_factored_MPa"], 2), "MPa", S, "D-271: same on the CF cheeks at 56.9 N, x 1.4375; superseded PETG-only %.1f MPa" % bl["stall"]["bearing_factored_MPa"], est=True),
        "cf_bearing_allow_mpa": V(round(bl["stall"]["cf"]["bearing_allow_MPa_EST"], 0), "MPa", S, "CF cheek pin bearing allowable 220 MPa, EST: NCAMP 3K plain-weave pin bearing B-basis 551 MPa (autoclave prepreg, knowledge/elevon-load-path-2026-12-02.md) x 0.4 for a thin press sheet, e/D about 2.3, drilled hole", est=True),
        "shearout_stall_mpa": V(round(bl["stall"]["cf"]["shearout_factored_MPa"], 2), "MPa", S, "D-271: horn hole shear-out on the CF cheeks F / (2 x 1.0 mm x e), ligament 1.97 mm, at 56.9 N, x 1.4375; superseded PETG-only %.1f MPa" % bl["stall"]["shearout_factored_MPa"], est=True),
        "shearout_allow_mpa": V(round(bl["stall"]["cf"]["shearout_allow_MPa_EST"], 1), "MPa", S, "CF cheek shear-out allowable 30 MPa, EST: low end of the 30-41 MPa CF short-beam shear (knowledge/elevon-load-path-2026-12-02.md); was PETG 20 MPa / sqrt(3) = 11.55", est=True),
        "rod_yield_req_mpa": V(round(leg["required_yield_MPa_governing"], 0), "MPa", S, "Z-bend leg yield needed at 1.5 x 56.9 N with the curved-wire factor 1.625, rod lifted against the keeper (e 2.21 mm with the 1.83 mm rod, D-269; 1.9 mm with the old 1.2 mm rod, review r3 m-3); stall basis: 0.440 N m at 8 V (AM-071), valid with the Kakute H743-Wing Vx jumper at 8 V (6 V default; 8.4 V not available)", est=True),
        "rod_column_sigma_mpa": V(round(ll["rod_column"]["sigma_governing_MPa"], 0), "MPa", S, "D-269: whole pushrod as a beam-column (pinned-pinned, L %.2f mm, d %.1f mm, E 200 GPa EST): axial force 1.5 x the %.1f N stall force entering %.1f mm off the rod axis at the Z-bend end; peak sigma = F/A + M_max c / I, M_max from the exact solution M0 sin(k(L-x))/sin(kL); Euler load %.0f N (linkage_loads_check.py rod_column)" % (ll["rod_column"]["L_mm"], ll["rod_column"]["d_mm"], ll["inputs"]["F_stall_N"], leg["e_hi_mm"], ll["rod_column"]["Pcr_N"]), est=True),
        "a228_allow_mpa": V(round(leg["A228_bending_allow_MPa_recalled"], 0), "MPa", S, "A228 music wire bending allowable 0.78 S_ut at 1.2 mm (Shigley constants RECALLED, not re-read)", est=True),
        "keeper_bridge_stall_mpa": V(round(kb["stall"]["factored_MPa"], 2), "MPa", S, "keeper bridge (MEC-008, 0.8 x 3.1 mm section, 2.0 mm cantilever) bending at the 56.9 N stall force, rod lifted (e 2.21 mm), V = F e / L (L 43.25 mm), x 1.4375; allowable is the printed PETG 20 MPa EST; creep and preload loss '-'", est=True),
        "servo_speed_margin_r2": V(round(sp["speed_margin_R2"], 3), "-", S, "D-283 (T-156): damper at 40,000 cSt (T151B_data/t151b_mid_raw.json: speed margin R2, 6.0 V pair, 1.3850 at 40,000 cSt, was 1.4135 at 35,000); value regenerated from linkage_loads_check.json by python -I mechanism/linkage_loads_check.py after the damper_slew_nm change. AR-005: loaded elevon rate (210.6 deg/s at 40,000 cSt, T-157 from linkage_loads_check.json elevon_rate_loaded_deg_s, was 191.6 at 35,000 cSt; 6.0 V pair, stall 0.333 N m, 0.13 s / 60 deg, linear torque-speed line, end-point load 0.151 N m + preload + damper torque from wing.DMP_C (40,000 cSt, x3.2 = 40,000 / 12,500, D-283; was 35,000 cSt, x2.8, D-271 / D-272 review M3); was 231 deg/s, 1.52 with the 12,500 cSt damper) over the 152 deg/s needed for +-11 deg at the 2.2 Hz crossover (EST); the 8 V EST stall case (1.61) is not used (8 V speed unpublished)", est=True),
        "servo_speed_margin_min": V(1.0, "-", S, "AR-005 acceptance criterion: speed margin >= 1.0 for the R2 sinusoid (set before the run)"),
        "foam_shear_kpa": V(round(rib["allowable_kPa_EST"], 1), "kPa", "SRC-A-FOAM103", "foam shear 100 x 103/120 kPa (EST, foam_103.py)", est=True),
        "petg_allow_mpa": V(20.0, "MPa", "SRC-A-ARMCUP", "printed PETG in-layer / bearing allowable (EST, arm_cup_checks.py PETG_BEAR, fea_arm.py ALLOW)", est=True),
        "free_play_deg": V(round(kin["free_play_budget_deg"]["total_known_deg"], 3), "deg", "SRC-A-LINKKIN", "D-271: arm hole 1.90 mm (0.071 mm on the 1.83 mm rod) + horn hole #58 1.067 mm (0.067 mm on the 1.0 mm pin) over the 9.155 mm horn + Z-bend freedom; clevis cheek holes '-'; was 1.239 deg at 0.1 + 0.1 mm", est=True),
        "free_play_guide_deg": V(1.0, "deg", "SRC-A-SERVOMD", "SERVO.md s4: free play <= 1 deg (FLUTTER basis, review r3 m-7; FIXES2 s1: with the hinge damper the linear flutter result does not depend on K; free-play limit cycles not covered)"),
    }

    # ---------------------------------------------------------------- cost (BOM-A.csv rows, bom_a.py basis)
    P["cost"] = {
        "bom_rows": V([[r["id"], r["subsystem"], r["ship_group"], float(r["qty"]), float(r["unit_usd"]), r["status"] == "unverified"] for r in bom],
                      "id, subsystem, ship group, qty, USD each, unverified", "SRC-A-BOM", "all rows of BOM-A.csv (status U / EST = unverified)"),
        "tax": V(0.1025, "-", "SRC-A-BOMPY", "bom_a.py TAX 10.25 % on goods"), "faa_usd": V(5.0, "USD", "SRC-A-BOMPY", "bom_a.py FAA"),
        "bump": V(0.30, "-", "SRC-A-BOMPY", "bom_a.py BUMP: +30 % on the unverified lines (gate G7)"),
        "ship_usd": V(_bom_ship(), "USD", "SRC-A-BOMPY",
                      "bom_a.py SHIP per distinct ship group, read from bom_a.py (single source, D-230), EST", est=True),
        "reserve_ship_usd": V([10.71, 15.0, 10.71], "USD", "SRC-A-BOMPY", "bom_a.py reserve(): 3 shipments at the original EST (definition unchanged, AM-018)", est=True),
        "reserve_tube_ids": V([[r["id"], float(r["qty"]) - float(r["spares"])] for r in bom if r["id"] in ("R02", "R08", "R10", "R15", "R16")], "id, tubes in one airframe set", "SRC-A-BOMPY",
                              "bom_a.py reserve(): one carbon-tube set beyond the BOM spares (AM-018); R15 is a 2-pack with 1 spare (D-291)"),
    }

    # ---------------------------------------------------------------- schedule (schedule_a.py)
    P["sched"] = {
        "gates": V([2, 5, 4, 3, 5, 3], "mornings", "SRC-A-SCHEDPY", "schedule_a.py GATES: F01-F06 = 22 flown mornings (H2 plan numbers)", est=True),
        "start": V("2027-02-17", "date", "SRC-A-SCHEDPY", "schedule_a.py f01_start(): Jacobs closed 13 to 15 Feb (checks that need no shop fall there), 40 team hours a week (AM-458 D16), 48 h EST of coupon tests included, the main order placed after TP-1 on 22 Jan (AM-458 D2), 7 d lead EST; Jacobs reopening 19 Jan assumed (AM-458 D13, check after the break)", est=True), "deadline": V("2027-04-30", "date", "SRC-A-USER", "CLAUDE.md: built and flight-tested by the end of April 2027"),
        "repair_days": V(11, "d", "SRC-A-SCHEDPY", "crash repair loop after F04 (K09-L CR1 10.5 d rounded up)", est=True), "redo": V(3, "mornings", "SRC-A-SCHEDPY", "F04 repeated after the repair", est=True),
        "recess": V(["2027-03-22", "2027-03-26"], "date", "SRC-A-SCHEDPY", "spring recess books +1 morning (third-party calendar, not confirmed)", est=True),
        "closed": V([["2027-02-13", "2027-02-15"], ["2027-03-20", "2027-03-28"]], "date", "SRC-A-SCHEDPY", "schedule_a.py CLOSED: Jacobs closed, jacobsinstitute.berkeley.edu/making-at-jacobs/, read 2026-12-24"),
        "booked": V(5, "mornings/wk", "SRC-A-SCHEDPY", "5 booked mornings a week (D-300: the wind limit for a transition leaves about three mornings in five). Was 4 (BOARD G9)"),
        "p_fly": V([0.66, 0.66, 0.58, 0.58, 0.58, 0.58], "-", "SRC-A-SCHEDPY", "share of mornings under the wind limit of the flight card, per gate F01 to F06: 2.5 m/s hover only (D-301, T-405), 2.0 m/s with a transition; Oakland airport records, 446 mornings, 7 to 11 h, the lower of Oakland and Concord (docs/audits/2026-12-24-T390-cruise-rule.md, mechanism/out/T352_tip/wx390.txt). Field wind unmeasured. Was 0.72 for all", est=True),
        "p_fly_sens": V([0.66, 0.66, 0.45, 0.45, 0.45, 0.45], "-", "SRC-A-SCHEDPY", "sensitivity: the Oakland share at 1.5 m/s for F03 to F06 (wx390.txt)", est=True),
        "latest_safe_f01": V("2027-02-18", "date", "SRC-A-REQ", "A-D8: first tethered hover by 2027-02-18 (R4 trigger, revised by BOARD QP-3)"),
    }

    # ---------------------------------------------------------------- transport
    P["box"] = {"packed_m": V([round(PF.B, 3), 0.498, 0.394], "m", "SRC-A-REQ", "0.498 m with the props parked (docs/audits/2026-12-22-audit-verification-V3.md H1-12; was rounded to 0.50). D-278 (T-143c): long axis = the span, common.B (" + format(PF.B, ".2f") + " m; was 0.90). A-U3: A is one piece, span x 0.50 x 0.394 m, props on (T-084: fin pads reach z +-196.7 mm = FIN_H 0.1937 + 3 mm, 393.4 mm, was 0.39 m; t083_bbox.py on the T-084 CAD: x 490.9 mm; D-277: the 33 mm pad moves the aft-most face (X_GROUND) 3 mm aft, x about 493.9 mm of 500 EST (1.2 % margin; BOX-FIT stays 1.0 because 0.50 is the rounded value, so it cannot show the +3 mm); t083_bbox.py not re-run, the conductor re-measures from the CAD; y and z unchanged); the trunk: sedan_open_m below (AM-458 D7)"),
                "sedan": V([["Toyota Camry 2025+", 44.5, 39.0, 20.7, 44.9, 18.5], ["Honda Accord 2023+", 42.5, 39.4, 18.5, 43.3, 18.0], ["Nissan Altima 2019+", 40.9, 42.9, 20.5, 42.1, 21.7], ["Honda Civic 2022+", 40.0, 39.4, 22.4, 42.1, 18.5], ["Nissan Sentra 2020+", 40.0, 35.0, 19.0, 39.0, 17.0], ["Hyundai Elantra 2021+", 40.0, 28.0, 17.0, 44.5, 16.0], ["Toyota Corolla 2020+", 37.0, 35.0, 17.0, 38.0, 17.0]], "in", "SRC-A-SEDAN",
                           "trunk inside width, floor length, height, lid opening width and height; itemfits.com pages read 2026-12-24 (a secondary site that mixes measured and estimated figures; no maker sheet gives all five). First three: mid-size", est=True),
                "sedan_mid": V(3, "-", "SRC-A-SEDAN", "the first three cars of the list are the mid-size (standard) sedans of AM-458 D7; the other four are compact cars"),
                "sedan_opening_factor": V(0.95, "-", "SRC-A-SEDAN", "the same site takes 5 % off a lid opening for its taper and seals (read by review T-342, 2026-12-24)", est=True)}

    # ---------------------------------------------------------------- 3-D gates (stored output of collide_a.py / a_assembly.py)
    P["cad3d"] = {
        "n_over_tol": V(n_over, "-", "SRC-A-COLL", "cad/out/report_d212r3_pose21.json (neutral and +-21 deg) + report_d212r3_pose20.json (+-20 deg), both D-212 rev 3: overlaps deeper than the tolerance"),
        "max_depth_mm": V(max(depths) if depths else 0.0, "mm", "SRC-A-COLL", "deepest overlap at any reachable pose: 0.034 mm static at neutral and +-21 deg (report_d212r3_pose21.json, D-212 rev 3; was 0.042 mm in the pre-D-212 report_pose21.json); the +-20 deg poses (report_d212r3_pose20.json, rev 3) show 0 hits over tolerance, static identical"),
        "wire_ends_open": V(len(reps[""]["wire_ends"]), "-", "SRC-A-COLL", "report.json wire_ends: wire ends not seated in a part (strand count: see wire_inventory.json, 44 strands in the T-099 GLB probe)"),
        "wire_kinks": V(len(reps[""]["kinks"]), "-", "SRC-A-COLL", "report.json kinks (wire folds)"),
        "parts": V(reps[""]["parts"], "-", "SRC-A-COLL", "report.json parts checked"),
        "assy_steps": V(plan_steps, "-", "SRC-A-ASSY", "T-123c (audit m2), 2026-12-04: DEFINITION = the plan steps, the number the build guide states it follows (BUILD-GUIDE-A.md header, 'the N steps of qp/A/cad/a_assembly_plan.py'; 77): main run + D-202 bench run + spar-plug bench run, including the steps that place no part. Was the count of assembly.json + assembly_bench.json steps (60: it left out the 4 spar-bench steps and the 13 steps that place no part), and the limit was that same count, so a dropped step could not fail it"),
        "assy_steps_ok": V(plan_steps_ok, "-", "SRC-A-ASSY",
                           "T-123c (audit m2): rows of cad/out/ASSEMBLY.md (every plan step) whose path is ok with no blocking pair and nothing unsupported; computed from the generated table. Previously the count of assembly.json + assembly_bench.json steps with no blocking pair (60)"),
        "assy_steps_json": V(len(asm["steps"]) + len(asm_bench), "-", "SRC-A-ASSY", "record: the earlier count, assembly.json steps + assembly_bench.json steps (60); not a claim input since T-123c"),
        "assy_parts_placed": V(sum(len(s["parts"]) for s in asm["steps"]), "-", "SRC-A-ASSY", "assembly.json parts placed (computed; current a_assembly run per T-099 gates record: 129 of 129)"),
    }
    # D-278 (T-143c): values derived from runs at span 0.90 m that were NOT re-run at 0.95 m (SITL, FE vibration / gain margin, landing, rib / fin loads): flagged, numbers unchanged.
    _STALE = {"sim": ("roll_141_degs", "roll_150_degs", "elevon_peak_deg"),
              "struct": ()}   # T-156: vib_inband_corners and ms_bond_thin re-run by T-151D (T151D_report.md s2 / s3), un-flagged;   # D-280 (T-145E): structures_a.py re-run in full; vib_below_hz, vib_above_hz, hover_1p_rpm_lo, hover_lean_2p_hz, ms_fin_inplane re-run and un-flagged
    # T-144 (D-279 sim round): SITL, landing and rib rows re-run at 0.95 m (pitch use, hover wind, cn_beta, roll A1, landing stroke, ms_rib_torsion): flags removed; FE vibration / gain margin NOT re-run (fe_a.py is a 0.90 m model), tip-over, elevon peak record, ms_fin_inplane, ms_bond_thin not re-run: still flagged.
    for _sec, _keys in _STALE.items():
        for _k in _keys:
            _e = P[_sec][_k]
            _e["note"] = "STALE since D-278: computed at span 0.90 m / S 0.22 m2 (not re-run at 0.95 m; T-144 / T-145 re-ran SITL, landing and the rib rows; T-145 stage D stopped: FE vibration / gain margin: vib_fc_ms2 and gm_* re-run at 0.95 m by T-145D (un-flagged); vib_inband_corners (T-085 count) not re-run; the stored p3.json differed from the current model by up to 1.5 % at 0.90 m (motor_g 104.34 -> 107.72 g), see mechanism/out/T145_report.md; the elevon-peak and roll_141 / roll_150 records are D-195 runs that cannot be reproduced, the fin / bond rows need structures_a.py s5-s6 which rewrites structures_run.md). " + str(_e.get("note") or "")
    return P


if __name__ == "__main__":
    OUT.write_text(json.dumps(build(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
