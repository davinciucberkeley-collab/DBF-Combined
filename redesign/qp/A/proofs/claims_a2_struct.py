"""Concept A proof chain, part 2: flutter, divergence, loads and margins, vibration (D-185), servo torque, foam at 103 kPa.

Structural margins, flutter onsets and the modal / forced-response numbers come from heavy runs (FE, p-method sweep, Ritz): they
are read from the stored output files through `read_value`, and the minimum / maximum / ratio that decides a limit is computed
here. Servo torque is re-computed from the load terms. Run via run_all.py.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "proofs"))     # redesign/proofs
import proofkit as pk  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from claimhelp_a import make_stored, pin, read_value  # noqa: E402,F401

kit = pk.Kit(__file__, params=["../params-A.json"], out="claims.a2_struct.json")
stored = make_stored(kit)


def lowest(x):
    return min(x)


def highest(x):
    return max(x)


# ================================================================ the G8 line
@kit.calc("CALC-A-FLUTTER-LINE", equation="line = 1.2 x VD", inputs={"k": "P:req.flutter_factor", "vd": "P:req.vd_ms"}, units={"vd": "m/s"}, output="v_ms")
def flutter_line(k, vd):
    return k * vd


kit.claim("CL-A-FLUTTER-LINE", "Flutter / divergence line, 1.2 x VD", calc="CALC-A-FLUTTER-LINE", output="v_ms", unit="m/s", verifies=["A-P13"],
          how="A-P13 / G8: every flutter, divergence and reversal speed is compared with this value (28.8 m/s at VD 24).")

# ================================================================ elevon flutter with the hinge damper (p-method sweep, stored)
ELEVON_HOW = ("TP-22 (TEST-PLAN-O4B.md): damping c 2.0e-3 to 3.6e-3 N m s/rad at 25 C and at least 1.2e-3 at about 50 C, each elevon; below 8.9e-4 the model flutters under 28.8 m/s (audit E2-3). "
              "seal strips from the BOM S1 silicone sheet, fill checked every preflight.")
PARTS_EL = ["WNG-006-R", "WNG-006-L", "WNG-007-R", "WNG-007-L", "WNG-009-R", "WNG-009-L", "WNG-010-R", "WNG-010-L"]
for cid, title, param, extra in [
        ("CL-A-FLUTTER-ELEVON-NOM", "Elevon flutter onset with the hinge damper, nominal 25 C (lowest of kd / nom / hi)", "P:sim.flutter_nom_ms", []),
        ("CL-A-FLUTTER-ELEVON-HOT", "Elevon flutter onset with the hinge damper, hot 50 C (lowest of kd / nom / hi)", "P:sim.flutter_hot_ms", ["ASM-A-DAMPER-T"]),
        ("CL-A-FLUTTER-ELEVON-COLD", "Elevon flutter onset with the hinge damper, cold 0 C (lowest of kd / nom / hi)", "P:sim.flutter_cold_ms", ["ASM-A-DAMPER-T"])]:
    calc = "CALC-" + cid[3:]
    kit.calc(calc, inputs={"x": param}, equation="min over the three wing corners (kd / nom / hi) of the lowest onset over the K grid 0.01-20 N m/rad, "
             "read from the file named by the parameter (p-method K sweep, 40,000 cSt fluid); not re-run",
             assumes=extra + ["ASM-A-RELIABLE"], output="v_ms")(lowest)
    kit.claim(cid, title, calc=calc, output="v_ms", unit="m/s", limit=(">=", "CL-A-FLUTTER-LINE"), verifies=["A-P13"], parts=PARTS_EL,
              assumes=extra + ["ASM-A-RELIABLE"], how=ELEVON_HOW)
stored("CL-A-FLUTTER-HALF", "Elevon flutter onset with a half-filled (leaking) damper, kd corner", "P:sim.flutter_half_kd_ms", "m/s", parts=PARTS_EL, assumes=["ASM-A-RELIABLE"],
       how="Onset is 27.0 m/s (0.5 m/s grid) on spar and tape stiffness only, which is under the 28.8 line. With the calculated skin stiffness it is 37.0. The wing twist test decides. Seal with two strips cut from the silicone sheet (BOM S1) and check the fill at every preflight.",
       note="Fault case, no limit: a limit waits for a run on a finer speed grid (E2-17). The skin stiffness is calculated, not measured.",
       equation="lowest onset with the damper half filled, kd corner; read from docs/audits/2026-12-24-T346-structure-reruns.md s8")

# ================================================================ wing flutter, divergence, reversal, gust
def wing_flutter_lowest(base, nofin):
    return min(min(base), min(nofin))


kit.calc("CALC-A-FLUTTER-WING", inputs={"base": "P:sim.wing_flutter_ms", "nofin": "P:sim.wing_flutter_nofin_ms"}, output="v_ms",
         equation="min over kd / nom (hi not run) of the base case and of the fins-off sensitivity (Ritz + strip Theodorsen, CAD wing mass, stiffness per span zone); 100 means no onset up to 100 m/s; read from docs/audits/2026-12-22-audit-verification-V4.md S1-3, not re-run")(wing_flutter_lowest)
kit.claim("CL-A-FLUTTER-WING", "Wing bending-torsion flutter speed, lowest case (fin on the tip, nominal corner)", calc="CALC-A-FLUTTER-WING", output="v_ms", unit="m/s",
          limit=(">=", "CL-A-FLUTTER-LINE"), verifies=["A-P13"], parts=["WNG-001", "WNG-002", "FIN-001-R", "FIN-001-L"],
          note="Without the skin stiffness (spar and tape only) the fin-on case is 39.3 m/s and the fins-off case 25.9 m/s, under the 28.8 m/s line: without the skin this claim FAILS.",
          how="Wing twist test (TEST-PLAN-O4B.md): 0.36 deg or less at 1.96 N m over y 0.052 to 0.40. The skin stiffness in this result is calculated, not measured; the twist test decides.")
stored("CL-A-DIVERGENCE", "Torsional divergence speed (kd corner, EA 0.10 c aft)", "P:sim.divergence_ms", "m/s", limit=(">=", "CL-A-FLUTTER-LINE"), verifies=["A-P13"],
       parts=["WNG-001", "WNG-002"], how="Wing twist test (TEST-PLAN-O4B.md): 0.36 deg or less at 1.96 N m, GJ about 109 N m2 from y 0.052 to 0.40. Divergence alone needs only > 0.2 N m2.",
       equation="flutter_a.q_div at span 0.95 m, kd GJ 4.48 N m2, e/c 0.10 (mechanism/out/T143_data/flutter_wing_t143.md); read, not re-run")
kit.calc("CALC-A-REVERSAL", inputs={"x": "P:sim.reversal_3d_ms"}, output="v_ms",
         equation="min over kd / nom (3-D lift basis, y 0.04-0.35, e/c 0.10); read from mechanism/out/T143_data/flutter_wing_t143.md, not re-run")(lowest)
kit.claim("CL-A-REVERSAL", "Control reversal speed, 3-D lift basis (kd corner)", calc="CALC-A-REVERSAL", output="v_ms", unit="m/s",
          limit=(">=", "CL-A-FLUTTER-LINE"), verifies=["A-P13"], parts=["WNG-006-R", "WNG-006-L"],
          how="Measure elevon effectiveness vs airspeed on the first cruise sorties.",
          note="The board ruled the 3-D basis (BOARD QP-4 s3). On the 2-D strip bound the speeds are 26.7 / 30.3 m/s (kd / nom): the kd value is below the 28.8 line, so this claim FAILS on that basis.")
stored("CL-A-GUST-N", "Gust load factor at VD 24 (U 4 m/s)", "P:sim.gust_n_vd", "g", limit=("<=", "P:req.n_limit"), verifies=["A-P13"], parts=["WNG-002"],
       how="Airspeed limit VD 24 m/s on the flight card; the wing stalls at n 3.11 (structures_run.md s2).", equation="structures_run.md s2 C1 table (ASM-C1-UDE-D-FRAC half rule); read, not recomputed")

# ================================================================ structural margins at 1.5 x limit (stored tables)
for cid, title, param, parts, reqs in [
        ("CL-A-MS-SPAR", "Spar 12x10 root bending, MS at 1.5 x n 3.4", "P:struct.ms_spar", ["WNG-002"], ["A-P13"]),
        ("CL-A-MS-BOND", "Fin node FIN-005 / FIN-009 bonds and straps (N1-N6), MS", "P:struct.ms_bond_thin", ["FIN-005-R", "FIN-005-L", "WNG-002"], ["A-P13"]),
        ("CL-A-MS-ARM", "Motor arm 10x8 under a 30 N prop strike, MS", "P:struct.ms_arm_strike", ["CGE-002-A", "CGE-002-B"], ["A-P13"]),
        ("CL-A-MS-CUP-HEADPULL", "Motor cup PETG under the M3 nyloc nuts in the 30 N prop strike, MS", "P:struct.ms_cup_headpull_strike", ["CGE-003-UR", "CGE-003-UL", "CGE-003-LR", "CGE-003-LL"], ["A-P13"]),
        ("CL-A-MS-CUP-STRIKE", "Motor cup stress under the 30 N prop strike, MS: lower of the layer strength (0.75 EST of 9.5 MPa) and the in-layer FE (0.66 of 20 MPa)", "P:struct.ms_cup_plate_strike", ["CGE-003-UR", "CGE-003-UL", "CGE-003-LR", "CGE-003-LL"], ["A-P13"]),
        ("CL-A-MS-CUP-HOLE", "Motor cup screw-hole bearing on four M3 at 12 mm from the axes under a 2.4 N m blade stop, MS", "P:struct.ms_cup_screw_hole_s3", ["CGE-003-UR", "CGE-003-UL", "CGE-003-LR", "CGE-003-LL"], ["A-P13"]),
        ("CL-A-MS-CUP-BOND", "Motor cup to arm bond under strike torsion + torque, MS", "P:struct.ms_cup_bond_strike", ["CGE-003-UR", "CGE-003-UL", "CGE-003-LR", "CGE-003-LL"] + ["CGE-002-A", "CGE-002-B"], ["A-P13"]),
        ("CL-A-MS-ARM-BLADE", "Motor arm 10x8 root bending with the blade-offset strike lever, MS", "P:struct.ms_arm_strike_blade", ["CGE-002-A", "CGE-002-B"], ["A-P13"]),
        ("CL-A-MS-FATIGUE-HUBWALL", "Hub arm-socket wall, 2000 cycles to the cap thrust, MS (PETG allowable, conservative for 6061)", "P:struct.ms_fatigue_hub_wall", ["CGE-001"], ["A-P13"]),
        ("CL-A-MS-FATIGUE-ARM", "Arm tube bending amplitude at 4e6 cycles of 1P, MS", "P:struct.ms_fatigue_arm", ["CGE-002-A", "CGE-002-B"], ["A-P13"]),
        ("CL-A-MS-RIB", "Fin rib 25x23 under the landing foot loads (R1, R2), MS", "P:struct.ms_rib_torsion", ["FIN-002-R", "FIN-002-L"], ["A-P13"]),
        ("CL-A-MS-FIN", "Fin tube 16x14 in-plane bending at the foot load, MS", "P:struct.ms_fin_inplane", ["FIN-001-R", "FIN-001-L"], ["A-P13"]),
        ("CL-A-MS-PACK-CRASH", "Bridge under pack + hub at the 12 g crash, MS (pack retention)", "P:struct.ms_bridge_crash", ["CGE-004", "CGE-008", "PWR-001"], ["A-P5", "A-P13"])]:
    stored(cid, title, param, "-", limit=(">=", "P:req.ms_min"), verifies=reqs, parts=parts, assumes=[],   # AM-071: CL-A-MS-ARM-SOCKET retired (PETG socket no longer exists; the 6061 hub is judged by CL-A-MS-FATIGUE-HUBWALL and the T-076c hub FE)
          
           how="Coupon tests TP-4, TP-5 and TP-7 (TEST-PLAN-O4B.md) before the parts are bonded or printed; re-run the script of the source file after a geometry change.",
           equation="MS = allowable / design stress - 1 from the file named by the parameter (stress already carries the factors); read, not re-run")
# ================================================================ bridge torsion (D-206)
def bridge_tau(od, idd, m, k):
    j = math.pi / 32 * (od ** 4 - idd ** 4)            # mm4
    return k * m * 1e3 * (od / 2) / j                    # MPa


BR_IN = {"od": "P:struct.bridge_od_mm", "idd": "P:struct.bridge_id_mm"}
kit.calc("CALC-A-BRIDGE-TAU-F2", equation="tau = k x M x (OD / 2) / J, J = pi / 32 (OD^4 - ID^4)", inputs=dict(BR_IN, m="P:struct.bridge_roll_f2_nm", k="P:struct.k_cf"),
         units={"od": "mm", "idd": "mm", "m": "N m"}, output="tau_mpa")(bridge_tau)
kit.calc("CALC-A-BRIDGE-TAU-S2", equation="tau = 1.0 x M x (OD / 2) / J (damage case, D-202)", inputs=dict(BR_IN, m="P:struct.bridge_roll_s2_nm", k="P:struct.k_strike"),
         units={"od": "mm", "idd": "mm", "m": "N m"}, output="tau_mpa")(bridge_tau)
kit.claim("CL-A-BRIDGE-TORSION-F2", "Bridge 16x14 torsion shear, F2 motor fault at the CFRP factor (bridge alone)", calc="CALC-A-BRIDGE-TAU-F2", output="tau_mpa", unit="MPa",
          limit=("<=", "P:struct.cf_shear_mpa"), verifies=["A-P13"], parts=["CGE-004", "CGE-001", "CGE-006"],
          how="Roll moment 2.94 N m from the X2216 load set with the corrected motor cant (T-346 s3). A torsion coupon on the 16x14 offcut would replace the 30 MPa EST.")
kit.claim("CL-A-BRIDGE-TORSION-S2", "Bridge 16x14 torsion shear, 30 N prop strike in the disc plane (factor 1.0, bridge alone)", calc="CALC-A-BRIDGE-TAU-S2", output="tau_mpa", unit="MPa",
          limit=("<=", "P:struct.cf_shear_mpa"), verifies=["A-P13"], parts=["CGE-004", "CGE-001", "CGE-006"],
          how="As CL-A-BRIDGE-TORSION-F2.")

stored("CL-A-LANDING-STROKE", "Landing crush stroke at 1.2 m/s sink and 0.70 m/s of side drift on the fin-tip feet, forward flying CG limit", "P:struct.landing_stroke_mm", "mm", limit=("<=", "P:struct.landing_stroke_max_mm"), verifies=["A-P13"],
       parts=["GER-001-UR", "GER-001-UL", "GER-001-LR", "GER-001-LL", "GER-002-UR", "GER-002-UL", "GER-002-LR", "GER-002-LL"],
       how="TP-3: foam force-stroke curve and drop test at 1.2 m/s. 22 mm usable of the 33 mm pad is a 2/3 convention, not measured. Foam plateau and damping are EST (accepted region Fp 37.5-39.0 N, zeta 0.02-0.05). At 0.65 m/s: 21.22 mm, 21.08 mm at the flying CG 27.06 mm, 21.38 mm with the pack at the forward stop (21.57 mm, not a flight position). Peak foot force 59.1 N: over the 56 N line of TP-3, so the load-path rows were run again at this mass (T-337); a measured pad curve decides. At 0.91 m/s of side drift, the largest without the landing script, 21.87 mm.", note="The flight card asks for 0.5 m/s of drift or less; 0.70 covers the largest simulated drift with the landing script (D-293, D-294).",
       equation="landing runs at 1.9810 kg, CG 24.0 mm, 33 mm pad (mechanism/out/T351_trim/land_cg240_v0.65.txt, docs/audits/2026-12-24-T337-landing.md); read, not re-run")

# ================================================================ foam at the 103 kPa basis (stored MS)
for cid, title, param, parts, extra in [
        ("CL-A-FOAM-FIN-SLOT", "Foam bearing at the fin slot, MS at 103 kPa", "P:struct.foam_ms_fin_slot", ["WNG-001", "FIN-003-R", "FIN-003-L"], []),
        ("CL-A-FOAM-TRAY", "Pack tray on the LE slot floor, 12 g crash, quarter floor carrying, MS at 103 kPa", "P:struct.foam_ms_tray_quarter", ["WNG-001", "CGE-008", "PWR-001"], []),
        ("CL-A-FOAM-SERVO", "Servo stalled into the stop, epoxy on four pocket walls, MS (shear)", "P:struct.foam_ms_servo_stall", ["WNG-001", "MEC-001-R", "MEC-001-L"], ["ASM-A-FOAM-ALLOW"]),
        ("CL-A-FOAM-CAP-PEEL", "Stop reaction pulling a lens cap off the skinned foam, load spread over the bond, MS on the foam (tension)", "P:struct.foam_ms_cap_peel", ["WNG-008-RU", "WNG-008-RL", "WNG-008-LU", "WNG-008-LL"], ["ASM-A-FOAM-ALLOW"])]:
    stored(cid, title, param, "-", limit=(">=", "P:req.ms_min"), verifies=["A-P13"], parts=parts, assumes=extra,
           how="Weigh and test a FOAMULAR 150 block (M11); pull coupon for the cap bond (TEST-PLAN-O4B.md TP-18b): with no spreading, one wedge alone would see 0.78 MPa against 0.129."
               + (" The foam-to-spar bond claim was retired: slip fit, not a load path since D-226." if cid == "CL-A-FOAM-CAP-PEEL" else ""),
           equation="MS from structures/foam_103.py (compressive 103 kPa data sheet; tension 129 / shear 86 EST), output file named by the parameter; read, not re-run")

# ================================================================ vibration, D-185
def stored_calc_in_band():
    kit.calc("CALC-A-VIB-IN-BAND-READ", inputs={"v": "P:sim.vib_inband_corners"}, equation="count of corners with a strong mode in the band, read from structures_run.md s4 and T085_report.md s3.1 (not re-run)",
             title="Stored result: strong modes in the band", output="v")(read_value)
    return "CALC-A-VIB-IN-BAND-READ"


@kit.calc("CALC-A-VIB-LOW-LIMIT", equation="limit = hover 1P low edge / 1.2 = (6,945 rpm / 60) / 1.2", inputs={"rpm": "P:sim.hover_1p_rpm_lo", "sep": "P:req.band_sep"}, output="f_hz")
def vib_low_limit(rpm, sep):
    return rpm / 60 / sep


@kit.calc("CALC-A-VIB-HIGH-LIMIT", equation="limit = highest 2P edge x 1.2 = (8,193 rpm hover lean / 60 x 2 = 273.1 Hz) x 1.2", inputs={"f": "P:sim.hover_lean_2p_hz", "sep": "P:req.band_sep"}, output="f_hz")
def vib_high_limit(f, sep):
    return f * sep


kit.claim("CL-A-VIB-LOW-LIMIT", "Upper edge allowed for strongly coupled modes below the rotor bands", calc="CALC-A-VIB-LOW-LIMIT", output="f_hz", unit="Hz", verifies=["A-P10"],
          how="Lowest hover 1P 116 Hz (6,945 rpm, structures_run.md s4), 20 % separation rule (A-P10(a)); band 96-328 Hz.")
kit.claim("CL-A-VIB-HIGH-LIMIT", "Lower edge allowed for strongly coupled modes above the rotor bands", calc="CALC-A-VIB-HIGH-LIMIT", output="f_hz", unit="Hz", verifies=["A-P10"],
          how="Highest 2P 273 Hz (hover lean, 8,193 rpm, structures_run.md s4), 20 % separation rule (A-P10(a)); band 96-328 Hz.")
kit.calc("CALC-A-VIB-LOW", inputs={"x": "P:sim.vib_below_hz"}, output="f_hz",
         equation="highest strongly coupled (coupling >= 0.5) mode below the bands over kd / nom / hi; FE run read from structures/structures_run.md s4 (T-084 rerun, spar-only beam FE), not re-run; excludes the in-band strong mode (CL-A-VIB-IN-BAND)")(highest)
kit.calc("CALC-A-VIB-HIGH", inputs={"x": "P:sim.vib_above_hz"}, output="f_hz",
         equation="lowest strongly coupled mode above the bands over kd / nom / hi; FE run read from structures/structures_run.md s4 (T-084 rerun, spar-only beam FE), not re-run")(lowest)
kit.claim("CL-A-VIB-LOW", "Highest strongly coupled mode below the rotor bands (hi corner)", calc="CALC-A-VIB-LOW", output="f_hz", unit="Hz",
          limit=("<=", "CL-A-VIB-LOW-LIMIT"), verifies=["A-P10"], parts=["CGE-002-A", "CGE-002-B", "CGE-004", "WNG-002"],
          how="Tap test of the built cage (T-A-TAP): modes within +-20 % of FE or re-tune. This claim alone does NOT show D-185 (a) met: see CL-A-VIB-IN-BAND.")
kit.claim("CL-A-VIB-HIGH", "Lowest strongly coupled mode above the rotor bands (kd corner, fin f1)", calc="CALC-A-VIB-HIGH", output="f_hz", unit="Hz",
          limit=(">=", "CL-A-VIB-HIGH-LIMIT"), verifies=["A-P10"], parts=["FIN-001-R", "FIN-001-L"], how="Fin tap test at build (T-A-TAP): lowest strong mode above the band 404 to 490 Hz in FE (structures_run.md s4).")
kit.claim("CL-A-VIB-IN-BAND", "Corners (kd / nom / hi) with a strongly coupled mode inside the rotor band (information only since AM-106 / D-272: vibration is judged on forced response, CL-A-VIB-FC / -GM)",
          calc=stored_calc_in_band(), output="v", unit="-", verifies=["A-P10"], parts=["CGE-002-A", "CGE-002-B", "CGE-004", "WNG-002"],
          how="CARRIED FAIL of the mode-placement rule D-185 (a), which wants 0 (information only since AM-106). T151D_report.md s2: the strong mode is at 96.1 / 98.7 / 104.2 Hz (kd / nom / hi); 3 of 3 corners are in the older T-085 band, 2 of 3 in the current band 96-328 Hz (kd is 0.36 Hz under the edge); the worse count is stored. TP-10b (T-A-TAP) on the built airframe decides.")
kit.calc("CALC-A-VIB-FC", inputs={"x": "P:sim.vib_fc_ms2"}, output="a_ms2",
         equation="worst FC acceleration (sum of axes) over 6,000-11,415 rpm, U 1.0 g mm per rotor, zeta 1 % and 0.5 %, kd / nom / hi; T-347: 432 cases on the settled CAD at 1.9810 kg, mechanism/out/T347_sims; model T-085 (wing cell, tray, hub joint); the spar-only values of structures_run.md s4 were 22.7-26.6")(highest)
kit.claim("CL-A-VIB-FC", "Flight-controller vibration, worst of the forced-response sweep", calc="CALC-A-VIB-FC", output="a_ms2", unit="m/s2",
          limit=("<=", "P:req.vibe_max_ms2"), verifies=["A-P10"], parts=["AVN-002", "AVN-010", "AVN-007"],
          how="T-347 (2026-12-24, 1.9810 kg, settled CAD): worst 25.36 m/s2 at 6,025 rpm, pack at the flying stop. Earlier record: D-274 (T-133 phase 2): FC on the drawn T-arm carrier with four inclined silicone Shore 30A pads 2.865 x 2.865 x 6.35 mm (32.5 Hz EST), INS_HNTC2 fixed notch 120 Hz / BW 40 / 30 dB and Q_A_RAT_RLL_FLTD 20 (A.param); 72 FE bound cases x nine bench-band rows (mount zeta 0.035-0.14, frequency x0.9-x1.1) x both pack stops (T133_screen.md Phase 2, T133_data/p3.json). T-135 (audit N-M6): judged over the TP-10b 7b BENCH BAND only (translations 29.3-32.5 Hz at zeta 0.035-0.14; 32.5-35.8 Hz only at zeta <= 0.07): 32 rows (p3 + T133_data/t135_d30b.json), both variants, both stops: worst 25.26 m/s2 (D30 zeta 0.07 x1.1, flying stop, 6,025 rpm; D30b worst 25.01). The p3 value 29.79 (zeta 0.14 x1.1) lies outside the bench band and is not accepted on the built mount. Was (run p3, all rows): worst 29.79, nominal row 20.66, forward stop worst 12.31. Residual risk: the governing case is family B (hub-pitch / wing-bending mode about 100 Hz) hit by 1P at the sweep start 6,025 rpm (below the lowest hover 1P 6,789 rpm; lower rpm in descent / landing not analysed); T-135 (N-M5): the T-133 spin-up figure (88.9-208 m/s2 at 1,025 rpm) was a 2P artefact (prop_a.prop clamps rpm at the 5,000 rpm row) and is withdrawn; with the corrected thrust law the 1P unbalance on the mount and a 36 Hz structural mode gives up to 231 m/s2 steady state at 1,725-2,600 rpm, so Q_M_SPIN_MIN 0.15 -> 0.23 (A.param) keeps the minimum-flight rpm at 2,842-3,217 (at most 6.6 m/s2) and armed idle at 1,236-1,406 (at most 8.0 m/s2); the band is crossed in spin-up only (information, T133_data/t135_env2.txt, T135_report.md s4). Pad modulus and damping are EST: TP-10b step 7b (mount modes 29.3-35.8 Hz, zeta <= 0.14) on the built airframe is the gate, then IMU VIBE < 30 m/s2 in the first tethered hover (T-A-TETHER-VIBE). Was T-123a: 66.34 FAIL (Sorbothane 30, 39 Hz, zeta 0.40, pack at the flying stop). History, T-089 (D-237): FAILS on the upgraded model. The governing 94.6-108.7 Hz wing-flap / cage-bounce mode (T-085) is excited at its 1P resonance 5,676-6,521 rpm, below the lowest operating rpm 6,789, so the sweep (6,000-11,415 rpm) catches its flank: 82.7-97.9 m/s2 at zeta 1 %, 157-187 at 0.5 %; inside the operating window 6,789-8,028 rpm the same runs read 19.3-32.9 m/s2 (T089_report.md s3). Spar-only model (structures_run.md s4, no mode there): 22.7-26.6. IMU VIBE < 30 m/s2 in the first tethered hover (T-A-TETHER-VIBE) and the tap test (T-A-TAP) decide. Conservative method (modes summed in absolute value, sum of axes, four rotors in worst phase, zeta a guess); limit unchanged.")
kit.calc("CALC-A-VIB-GM", inputs={"x": "P:sim.gm_nominal"}, output="gm", equation="smallest gain margin over pitch / roll / yaw x kd / nom / hi at the nominal mode frequencies (T-347 / T-369: 432 cases, X2216 / APC 9x4.5MR plant, T-085 FE at 1.9810 kg, torque of the leaning motors, D-282 roll gains, 20 Hz pitch D filter D-296)")(lowest)
kit.claim("CL-A-VIB-GM", "Rate-loop gain margin, minimum over axes and corners (nominal modes)", calc="CALC-A-VIB-GM", output="gm", unit="-",
          limit=(">=", "P:req.gm_min"), verifies=["A-P10"], parts=["AVN-002", "CGE-004", "CGE-002-A"], how="D-296 (2026-12-24): pitch 3.03, roll 2.37, yaw 2.40. The older pitch margins (2.667 at D-286, 2.094 on the CAD of 2026-12-24) were about 12 % too high because the code did not count the 17 deg lean of the motors; the right value of the second was 1.856, a fail. The older smallest margins 2.13 and 2.119 were roll, where the code was 12 % too low. The pitch margin is cured by the 20 Hz pitch D filter. Rests on the modelled frame and pads (EST): TP-10b decides. Earlier record: D-274 (T-133 phase 2): FC on the drawn T-arm carrier with four inclined silicone Shore 30A pads 2.865 x 2.865 x 6.35 mm (32.5 Hz EST), INS_HNTC2 fixed notch 120 Hz / BW 40 / 30 dB and Q_A_RAT_RLL_FLTD 20 (A.param); 72 FE bound cases x nine bench-band rows (mount zeta 0.035-0.14, frequency x0.9-x1.1) x both pack stops (T133_screen.md Phase 2, T133_data/p3.json). T-135 (audit N-M4 / N-M6): re-judged over the TP-10b 7b bench band rows (p3 band rows + six D30b rows) WITH the throttle-tracking INS_HNTCH modelled (fu_cage.hntch_bank, throttle points 0.42-1.00; below 0.42 (down to Q_M_SPIN_MIN 0.23), where the notch fades, is not run): BW 40 failed (roll 1.97 at modes -20 %, throttle 0.42), so INS_HNTCH_BW 40 -> 30 (filters only, gains unchanged): PASSES, minimum 2.03 nominal (roll, D30 x0.9, throttle 0.42), 2.06 at -20 %, 2.09 at +20 % (T133_data/t135_gm_bw30.json). Was (run p3, INS_HNTCH not modelled): minimum 2.06 (roll, Gent variant, mount frequency x0.9, zeta 0.14), pitch 2.30, yaw 2.09. The fixed notch removes the pitch cliff where the hub-pitch mode meets the mount pitch-rotation resonance; roll FLTD 20 lifts the 35 Hz roll mode margin. Re-run with the TP-10b 7b measured mount frequencies. History: T-092 (D-239): FC hard-mounted 75 mm off the wing centre gave pitch GM 2.52-4.00 on the beam FE (T091_report.md). T-089 (D-237 proposed): FAILS on the rebuilt model (pitch 1.13-1.36, roll 2.68-2.81, yaw 2.44-2.48; limit 2.0, D-191 method unchanged). The pitch loop at P 0.12 / D 0.0012 / FLTD 60 has too little margin against the first symmetric wing-flap / cage mode (26.7-29.6 Hz at kd / nom / hi, pitch gain 0.23-0.25 of the rigid gain; the limiting closed-loop pole is at 27-33 Hz, T089_report.md s2) with the X2216 thrust (TFULL 14.17 N per motor) and the heavier 1.88 kg airframe; the 94-109 Hz mode is not the limit. Re-run with the built-cage tap-test frequencies (T-A-TAP) and, if the built mode is as modelled, re-tune the pitch rate gains or add a notch before flight (T089_report.md s2, illustrative sensitivities only); hard-mounted FC.")


@kit.calc("CALC-A-VIB-GM-SHIFT", equation="smallest gain margin with all flexible modes shifted -20 % and +20 % (tap-test tolerance)", inputs={"lo": "P:sim.gm_shifted", "hi": "P:sim.gm_shifted_up"}, output="gm")
def gm_shifted(lo, hi):
    return min(min(lo), min(hi))


# ================================================================ elevon linkage strength, D-212 rev 3 (review r2 C-1, M-1..M-4). Failing claims stay failing.
LINK_PARTS = ["MEC-003-R", "MEC-003-L", "MEC-004-R", "MEC-004-L", "MEC-009-R", "MEC-009-L", "WNG-006-R", "WNG-006-L"]
LINK_EQ = "read from mechanism/out/linkage_loads_check.json (python -I redesign/qp/A/mechanism/linkage_loads_check.py); model, validity and allowable source in that script's header"
COUPON = ("The allowable is EST: the test claims CL-A-HORN-RIB-COUPON, CL-A-HORN-STALL-STEP, CL-A-ELEVON-TORSION-COUPON and CL-A-HORN-STALL-BENCH decide (TEST-PLAN-O4B.md TP-16 to TP-18: 36.8 N / 30 s, 56.9 N / 5 s, "
          "0.166 N m / 30 s then 0.521 N m / 5 s, stall of the built elevon against a fixture that holds the horn). Fallback if they fail: a spanwise CF torsion tube along the hinge line (trade table D-212 rev 3, row J).")
for cid, title, param, lim, extra, how in [
        ("CL-A-HORN-RIB-FOAM-HOLD", "Foam shear beside the horn rib in the glass-skinned elevon at 1.5 x VD hold (x 2.156), rib strapped to the skin cell (D-271; foam-only FE value kept as the superseded record)", "P:linkage.rib_foam_hold_kpa", "P:linkage.foam_shear_kpa", ["ASM-A-FOAM-ALLOW"], COUPON),
        ("CL-A-HORN-RIB-FOAM-STALL", "Foam shear beside the horn rib in the glass-skinned elevon at the 56.9 N servo stall force (x 1.4375), D-271", "P:linkage.rib_foam_stall_kpa", "P:linkage.foam_shear_kpa", ["ASM-A-FOAM-ALLOW"], COUPON),
        ("CL-A-ELEVON-TORSION-FOAM", "Elevon foam shear in the glass-skin closed cell (foam share of the torsion beside the horn), 1.5 x VD hold (x 2.156), D-271", "P:linkage.elevon_torsion_hold_kpa", "P:linkage.foam_shear_kpa", ["ASM-A-FOAM-ALLOW"], COUPON),
        ("CL-A-HORN-BLADE-HOLD", "Printed horn blade bending at 1.5 x VD hold (x 2.156), printed lying flat (in-layer)", "P:linkage.blade_root_hold_mpa", "P:linkage.petg_allow_mpa", ["ASM-A-PETG-ALLOW"], COUPON),
        ("CL-A-HORN-BLADE-STALL", "Printed horn blade bending at the 56.9 N stall force (x 1.4375)", "P:linkage.blade_root_stall_mpa", "P:linkage.petg_allow_mpa", ["ASM-A-PETG-ALLOW"], COUPON),
        ("CL-A-HORN-BEARING-HOLD", "Clevis pin bearing on the 0.5 mm CF cheeks of the horn head at 1.5 x VD hold (x 2.156), PETG core ignored (D-271)", "P:linkage.bearing_hold_mpa", "P:linkage.cf_bearing_allow_mpa", ["ASM-A-PETG-ALLOW"], COUPON),
        ("CL-A-HORN-BEARING-STALL", "Clevis pin bearing on the 0.5 mm CF cheeks of the horn head at the 56.9 N servo stall force (x 1.4375), PETG core ignored (D-271)", "P:linkage.bearing_stall_mpa", "P:linkage.cf_bearing_allow_mpa", ["ASM-A-PETG-ALLOW"], COUPON),
        ("CL-A-ROD-LEG-STALL", "Z-bend leg: yield needed at 1.5 x the 56.9 N stall force, rod lifted against the keeper (e 2.21 mm), vs the A228 music-wire allowable", "P:linkage.rod_yield_req_mpa", "P:linkage.a228_allow_mpa", ["ASM-A-ROD-GRADE"],
         "Receipt test of a formed M02 rod (DuBro 2-56, 1.83 mm) at 99 N (1.5 x 56.9 N x e_hi / e_lo = 2.21 / 1.91, rod lifted against the keeper, review r3 m-3) along the rod, 10 s, no permanent set over 0.2 mm; else A228 music wire of the same 1.83 mm diameter (never thinner, D-269).")]:
    stored(cid, title, param, "kPa" if "kpa" in param else "MPa", limit=("<=", lim), verifies=["A-P13"], parts=LINK_PARTS, assumes=extra, how=how, equation=LINK_EQ)
stored("CL-A-ROD-COLUMN-STALL", "Pushrod as a beam-column at 1.5 x the servo stall force, load entering off-axis at the Z-bend (rod lifted against the keeper), vs the A228 music-wire allowable", "P:linkage.rod_column_sigma_mpa", "MPa",
       limit=("<=", "P:linkage.a228_allow_mpa"), verifies=["A-P13"], parts=LINK_PARTS, assumes=["ASM-A-ROD-GRADE"],
       how="D-269: replaces the 2026-11-15 Euler-only check (qp5_checks.md s1, 34.8 N, no eccentricity). Bench: the rod receipt test loads a formed rod along its axis at 1.5 x stall x e_hi / e_lo; a rod that buckles or takes a set fails.",
       equation="sigma = F/A + M_max c / I,  M_max = max_x F e sin(k (L - x)) / sin(k L),  k = sqrt(F / (E I)),  F = 1.5 F_stall")
stored("CL-A-HORN-SHEAROUT-STALL", "Horn hole shear-out on the CF cheeks (1.97 mm ligament) at the 56.9 N stall force (x 1.4375); allowable CF 30 MPa EST (D-271)", "P:linkage.shearout_stall_mpa", "MPa",
       limit=("<=", "P:linkage.shearout_allow_mpa"), verifies=["A-P13"], parts=LINK_PARTS, assumes=["ASM-A-PETG-ALLOW"],
       how="D-271 (T-114): shear-out is checked on the two 0.5 mm CF cheeks only (PETG ignored); the allowable is EST (low end of the CF short-beam shear range), so the stall step of the horn-rib coupon (CL-A-HORN-STALL-STEP) and the bench stall test decide it.", equation=LINK_EQ)
stored("CL-A-ELEVON-SKIN-HOLD", "Elevon 2-ply glass skin shear (closed cell, q = T / 2A) at 1.5 x VD hold (x 2.156); allowable 25 MPa EST (D-271)", "P:linkage.elevon_skin_hold_mpa", "MPa",
       limit=("<=", "P:linkage.skin_shear_allow_mpa"), verifies=["A-P13"], parts=LINK_PARTS, assumes=["ASM-A-FOAM-ALLOW"],
       how="The allowable is EST (no sourced value for a wet-layup 0/90 E-glass in-plane shear): the horn-rib coupon (CL-A-HORN-RIB-COUPON) and the elevon torsion coupon (CL-A-ELEVON-TORSION-COUPON) on the glass-skinned elevon decide it.", equation=LINK_EQ)
stored("CL-A-ELEVON-SKIN-STALL", "Elevon 2-ply glass skin shear at the 56.9 N servo stall force (whole stall torque into the outboard stop, x 1.4375); allowable 25 MPa EST (D-271)", "P:linkage.elevon_skin_stall_mpa", "MPa",
       limit=("<=", "P:linkage.skin_shear_allow_mpa"), verifies=["A-P13"], parts=LINK_PARTS, assumes=["ASM-A-FOAM-ALLOW"],
       how="As CL-A-ELEVON-SKIN-HOLD; the stall step of the coupon (CL-A-HORN-STALL-STEP) and the bench stall test (CL-A-HORN-STALL-BENCH) decide it.", equation=LINK_EQ)
stored("CL-A-HORN-STRAP-STALL", "Horn rib strap bond (2 laps x 8 mm x 52.7 mm x 2 edges) at the 56.9 N stall force plus the hole-height couple (x 1.4375); allowable 5 MPa EST (D-271)", "P:linkage.strap_stall_mpa", "MPa",
       limit=("<=", "P:linkage.strap_allow_mpa"), verifies=["A-P13"], parts=LINK_PARTS, assumes=["ASM-A-FOAM-ALLOW"],
       how="The epoxy / glass lap shear allowable is EST; the coupon stall step (CL-A-HORN-STALL-STEP) and the bench stall test decide it. Inspect the straps for a white line after the stall test.", equation=LINK_EQ)
stored("CL-A-KEEPER-BRIDGE-STALL", "Keeper bridge (MEC-008) bending at the 56.9 N stall force (x 1.4375), rod lifted against the keeper; allowable PETG 20 MPa EST", "P:linkage.keeper_bridge_stall_mpa", "MPa",
       limit=("<=", "P:linkage.petg_allow_mpa"), verifies=["A-P13"], parts=["MEC-008-R", "MEC-008-L", "MEC-004-R", "MEC-004-L"], assumes=["ASM-A-PETG-ALLOW"],
       how="Passes with 19 % to spare on an EST allowable (16.2 vs 20 MPa at stall, D-269 rod), a thin margin. Creep and preload loss are '-' (not analysed): retorque and inspect the keeper screw at BUILD D2a, D5b and every preflight; the bench stall test (CL-A-HORN-STALL-BENCH) loads it too, inspect the keeper for a crack afterwards (review r3 m-4).", equation=LINK_EQ)
stored("CL-A-SERVO-SPEED", "Elevon servo speed margin: loaded rate over the 152 deg/s of the +-11 deg, 2.2 Hz roll sinusoid (AR-005, 6.0 V pair)", "P:linkage.servo_speed_margin_r2", "-",
       limit=(">=", "P:linkage.servo_speed_margin_min"), verifies=["A-P11"], parts=["MEC-001-R", "MEC-001-L", "MEC-002-R", "MEC-002-L", "MEC-004-R", "MEC-004-L"],
       how="Hand calculation (AR-005): linear torque-speed line, gearing 0.909-0.928 from the solved linkage, end-point load. Required rates are EST; 7.2 V speed is not published so the 6 V no-load speed is used. Bench ramp of the built rail at BUILD D5b closes it. The full-throw sinusoid R3 (0.84) is not a required case.",
       equation="read from mechanism/out/linkage_loads_check.json servo_speed_torque_T056 (python -I redesign/qp/A/mechanism/linkage_loads_check.py)")

# ---- test-form claims (review r3 M-1): value "-" until the test is run, so they stay PROPOSED, never FAIL. Pass criteria are numeric. When a test
# ---- passes, the analysis FAIL claim it supersedes is re-pointed at the test claim by a logged edit (A-P13 then rests on the test).
TEST_PARTS = ["MEC-004-R", "MEC-004-L", "MEC-009-R", "MEC-009-L", "WNG-006-R", "WNG-006-L"]
kit.claim("CL-A-HORN-RIB-COUPON", "Horn-rib coupon: load held 30 s without damage, over the required 36.8 N (2.156 x the 17.05 N hold force)", unit="-", limit=(">=", 1.0), value="-",
          verifies=["A-P13"], parts=TEST_PARTS, assumes=[],
          how="TP-16: 100 mm of the real 2-ply glass elevon with rib, horn and clevis pin, clamps 50 mm each side of the rib; 36.8 N along the chord for 30 s. Value = held load / 36.8 N, pass >= 1.0 with no crack, no slip, set < 0.5 deg. Local result only (about 160 mm of elevon in flight).")
kit.claim("CL-A-HORN-STALL-STEP", "Horn-rib coupon, stall step: 56.9 N held 5 s, hole elongation and cracks", unit="mm", limit=("<=", 0.1), value="-",
          verifies=["A-P13"], parts=TEST_PARTS,
          how="TP-16, after the 36.8 N step: 56.9 N (servo stall, 0.440 N m at 8 V / (8.5 mm x 0.910)) along the chord for 5 s. Value = hole growth, pass <= 0.1 mm (a 1.17 mm pin must not enter) with no crack and set < 0.5 deg. 3 coupons, lowest governs.")
kit.claim("CL-A-ELEVON-TORSION-COUPON", "Elevon-section torsion coupon: torque held over the TP-17 step 1 load 0.166 N m (the requirement is 2.156 x 74.65 N mm = 0.161 N m)", unit="-", limit=(">=", 1.0), value="-",
          verifies=["A-P13"], parts=["WNG-006-R", "WNG-006-L"],
          how="TP-17: about 160 mm of the real 2-ply glass elevon, root clamped, torque through the horn hole (force x 9.155 mm): 0.166 N m for 30 s, then 0.521 N m for 5 s, one specimen 0.75 N m. Value = held torque / 0.166 N m, pass >= 1.0 with no crack or debond and twist set < 0.5 deg.")
kit.claim("CL-A-HORN-STALL-BENCH", "Stall test of each built elevon: 56.9 N for 5 s against a fixture that holds the horn, hole growth", unit="mm", limit=("<=", 0.1), value="-",
          verifies=["A-P13"], parts=TEST_PARTS + ["MEC-001-R", "MEC-001-L"],
          how="TP-18: servo at 8 V stalled against a fixture that holds the horn, never against the balance tab, which cannot carry the stop load (audit E2-2). Value = hole growth, pass <= 0.1 mm (1.17 mm pin) with no crack in horn, rib, slot tape or keeper and trailing-edge set < 0.5 deg.")

stored("CL-A-LINKAGE-FREEPLAY", "Elevon linkage free play from the hole clearances and the Z-bend freedom (clevis cheek holes '-')", "P:linkage.free_play_deg", "deg",
       limit=("<=", "P:linkage.free_play_guide_deg"), verifies=["A-P13"], parts=["MEC-002-R", "MEC-002-L", "MEC-003-R", "MEC-003-L", "MEC-004-R", "MEC-004-L", "MEC-008-R", "MEC-008-L"],
       how="BASIS = FLUTTER (review r3 m-7): the 1 deg limit is the SERVO.md s4 flutter guide, the only sourced number; a control-precision limit has none. BUILD D5b / TP-15: measure the BUILT trailing-edge free play with the servo powered at neutral (dial gauge, +-0.05 mm); the budget excludes servo gear backlash and the clevis cheek holes (both '-'). The hinge damper (FIXES2 s1) removes the linear flutter dependence on K, but a free-play limit cycle is nonlinear and not covered, so a measured value above 1 deg stays a FAIL; the +-20 deg endpoints (1 deg short of the 21 deg stop) prevent a servo-driven stall only.",
       equation="read from mechanism/out/linkage_kinematics.json free_play_budget_deg (python -I redesign/qp/A/mechanism/elevon_linkage.py)")

kit.claim("CL-A-VIB-GM-SHIFT", "Rate-loop gain margin with the cage modes shifted +-20 %", calc="CALC-A-VIB-GM-SHIFT", output="gm", unit="-",
          limit=(">=", "P:req.gm_min"), verifies=["A-P10"], parts=["AVN-002", "CGE-004", "CGE-002-A"],
          how="D-296 (2026-12-24): lowest 2.16 (yaw, modes -20 %, kd corner), roll 2.56, pitch 3.00. Earlier record: D-274 (T-133 phase 2): FC on the drawn T-arm carrier with four inclined silicone Shore 30A pads 2.865 x 2.865 x 6.35 mm (32.5 Hz EST), INS_HNTC2 fixed notch 120 Hz / BW 40 / 30 dB and Q_A_RAT_RLL_FLTD 20 (A.param); 72 FE bound cases x nine bench-band rows (mount zeta 0.035-0.14, frequency x0.9-x1.1) x both pack stops (T133_screen.md Phase 2, T133_data/p3.json). PASSES with every flexible mode shifted -20 % / +20 % (run p3, firmware notch Q, both pad-modulus variants): minimum 2.13 (yaw +20 %; -20 % minimum 2.16). History: T-092 (D-239) FC hard-mounted off-centre (T091_report.md). T-089 (D-237 proposed): FAILS on the rebuilt model with the modes shifted -20 % and +20 % (min 1.05, pitch +20 %); the 9-17 Hz / 21-43 Hz window of iter3_run.md belonged to the iteration-2 cage and is superseded. Tap test of the built cage (T-A-TAP) gives the real frequencies; re-tune the rate loop if the built mode is in the modelled range (T089_report.md s2).",
          note="Values from T-347, T-365 and T-369 at 1.9810 kg (docs/audits/2026-12-24-T347-vibration-gain.md).")


# ================================================================ servo torque at the 8 V rail (AM-071; was 7.2 V, FIXES2 s2)
@kit.calc("CALC-A-SERVO", equation="factor = servo torque / (1.5 x (hinge moment at VD + preload + damper at slew)); cold case with the real arm ratio 9.155 / 8.5 (D-212 rev 2; the gearing of the solved linkage is 0.906 to 0.929, 1 / 1.077 = 0.929); ratio = servo / hinge",
          inputs=pin("servo", "stall_72_nm", "hinge_vd_nm", "preload_nm", "damper_slew_nm", "damper_slew_cold_nm", "load_factor", "arm_mm", "horn_mm"))
def servo_factors(stall_72_nm, hinge_vd_nm, preload_nm, damper_slew_nm, damper_slew_cold_nm, load_factor, arm_mm, horn_mm):
    req = load_factor * (hinge_vd_nm + preload_nm + damper_slew_nm)
    req_cold = load_factor * (hinge_vd_nm + preload_nm + damper_slew_cold_nm)
    return {"factor_25c": stall_72_nm / req, "factor_0c_equal_arms": stall_72_nm / req_cold,
            "factor_0c_real_arms": stall_72_nm * horn_mm / arm_mm / req_cold, "ratio_to_hinge": stall_72_nm / hinge_vd_nm}


SERVO_PARTS = ["MEC-001-R", "MEC-001-L", "MEC-002-R", "MEC-002-L", "MEC-004-R", "MEC-004-L"]
kit.claim("CL-A-SERVO-FACTOR", "Servo torque factor at 8 V, 25 C (ES3054HV)", calc="CALC-A-SERVO", output="factor_25c", unit="-", limit=(">=", "P:req.servo_factor_min"),
          verifies=["A-P11"], parts=SERVO_PARTS, how="TP-2: Vx jumper at 8 V, >= 7.8 V under two-servo load; at 6.0 V the factor fails.")
kit.claim("CL-A-SERVO-COLD", "Servo torque factor at 8 V, damper at 0 C, real arm ratio", calc="CALC-A-SERVO", output="factor_0c_real_arms", unit="-", limit=(">=", "P:req.servo_factor_min"),
          verifies=["A-P11"], parts=SERVO_PARTS, assumes=["ASM-A-DAMPER-T"], how="TP-22: damper torque at the servo slew rate at about 0 C <= 0.0536 N m.",
          note="Bounding case: VD hinge moment, full slew and 0 C together, real arm ratio 9.155 / 8.5.")
kit.claim("CL-A-SERVO-RATIO", "Servo stall torque over the hinge moment at VD (A-P11 wording)", calc="CALC-A-SERVO", output="ratio_to_hinge", unit="-", limit=(">=", "P:req.servo_ratio_min"),
          verifies=["A-P11"], parts=SERVO_PARTS, how="Bench: stall torque of the flight servo at 8 V.")

if __name__ == "__main__":
    kit.write()
