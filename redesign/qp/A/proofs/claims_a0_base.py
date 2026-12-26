"""Concept A proof chain, part 0: requirements, sources, assumptions and planned tests (no claims).

    python -I redesign/qp/A/proofs/run_all.py        # gen_params_a, claims_a0..a3, then the strict build into proofs/out/

Requirement ids are REQUIREMENTS-A.md ids (A-U1 ... A-D11). Only requirements with a numeric or pass / fail basis get a
node; the ones without (settings, procedures, `—` unknowns) are listed in the docstring of run_all.py, because a requirement
no claim verifies fails the strict build.
Source `checked` = the date the value was compared with that repo file (2026-11-15, the day this graph was built). The
vendor pages behind a file's numbers are named in `where`; they were read by the file's author on the date the file gives,
not re-read here.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "proofs"))     # redesign/proofs
import proofkit as pk  # noqa: E402

kit = pk.Kit(__file__, params=["../params-A.json"], out="claims.a0_base.json")
D = "2026-11-15"
GH = "https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/"


def src(id, title, url, where, kind="repo", checked=D, note=None):
    kit.source(id, title, kind, url=url if url.startswith("http") else "redesign/" + url, checked=checked, where=where, note=note)   # viewer links are repo-root relative


# ---------------------------------------------------------------- sources (concept A files; url given relative to redesign/)
src("SRC-A-USER", "Project constraints (root CLAUDE.md)", GH + "CLAUDE.md", "Hard constraints: $2,000, 2027-04-30, one car trunk, < 25 kg, 3-D physics simulation (user wording; computed as interference + swept insertion checks)", kind="file")
src("SRC-A-REQ", "Concept A requirements (REQUIREMENTS-A.md)", "qp/A/REQUIREMENTS-A.md", "limits of A-U1 ... A-D12; status PROPOSED, owner A2")
src("SRC-A-MASSGATE", "Mass gate, concept A (MASS-GATE.md)", "qp/A/MASS-GATE.md", "s1 verdict, s4 overrun, s5 CG, s7 QP-4 FIXES2 update")
src("SRC-A-MISSION", "Mission definition, concept A", "qp/A/MISSION.md", "s1 speeds, s2 racetrack")
src("SRC-A-MGATE", "mission_gate_a.py (mission and mass-gate arithmetic)", "qp/A/mission_gate_a.py", "items list, stall, T/W, energy and cruise-to-BATT_LOW lines", kind="code")
src("SRC-A-PROPA", "prop_a.py (APC 9x4.5MR + SunnySky X2216 880KV model)", "qp/A/prop_a.py", "static rows of apcprop.com PER3_9x45MR.dat (read 2026-11-14 by the file's author), SunnySky page Kv / Rm; I0, pack R and the 0.93 derate are estimates", kind="code")
src("SRC-A-BENCH", "bench_analysis.py (yaw authority and bench limits)", "qp/A/bench/bench_analysis.py", "CANT_TERM, AUTH_PASS 0.35 / AUTH_FAIL 0.30, Q_MIN 55 N mm", kind="code")
src("SRC-A-BOM", "BOM-A.csv (single BOM)", "qp/A/BOM-A.csv", "vendor price per line; date_checked column 2026-11-14 / 15 / 18 for verified lines", kind="file")
src("SRC-A-BOMPY", "bom_a.py (cost basis and G7)", "qp/A/bom_a.py", "tax 10.25 %, FAA $5, shipping by group (EST), +30 % on unverified lines, reserve rule", kind="code")
src("SRC-A-SEDAN", "Sedan trunk sizes (scout note 2026-12-24)", "../knowledge/2026-12-24-sedan-trunk-and-faa.md", "Part 1 tables; aggregator pages S1 to S6, partly estimates")
src("SRC-A-SCHEDPY", "schedule_a.py (schedule model)", "qp/A/schedule_a.py", "gates 2/5/4/3/5/3, share of flyable mornings per gate 0.66 / 0.58, crash loop 11 d, deadline 30 Apr", kind="code")
src("SRC-A-CADMASS", "CAD mass and CG (sitl/cad_mass.json)", "qp/A/sitl/cad_mass.json", "mass_basic_kg, cg_x_m, cg_y_m (written by sitl/cad_mass.py from the CAD part table)", kind="file")
src("SRC-A-COLL", "Collision gate output (cad/out/report*.json, REPORT.md)", "qp/A/cad/out/REPORT.md", "report_d212r3_pose20 / report_d212r3_pose21 / report.json: 96 parts, 444 bodies, tolerance 0.05 mm (2026-11-15, D-194)", kind="file")
src("SRC-A-ASSY", "Build-sequence check output (cad/out/assembly.json, ASSEMBLY.md)", "qp/A/cad/out/ASSEMBLY.md", "step and part counts are computed from assembly.json; T-099 gates record 2026-11-23: 66 steps, 129 of 129 parts placed", kind="file")
src("SRC-A-SIZING", "SIZING-A.md (QP-1 sizing of concept A)", "review/QP-1/SIZING-A.md", "s4 fin-tip landing: 33.2 deg static tip angle")
src("SRC-A-BOARD4", "QP-4 board re-sit (BOARD.md)", "review/QP-4/BOARD.md", "s1 structure ceiling 494 g, s3 pitch-use basis (G5 basis superseded by D-245, 15 deg), G1-G10")
src("SRC-A-FIXES", "QP-4 fixes (FIXES.md)", "review/QP-4/FIXES.md", "s1.3 wing flutter, s2 roll rate, s5 SITL re-run")
src("SRC-A-FIXES2", "QP-4 fixes 2 (FIXES2.md, supersedes FIXES where they differ)", "review/QP-4/FIXES2.md", "s1 flutter with damper, s2 servo, s3 gates, s6 foam, s7 mass and cost")
src("SRC-A-CDAMP", "Elevon flutter with the hinge damper (fixes2_cdamp.md)", "qp/A/structures/fixes2_cdamp.md", "lowest onset over the K grid, hot / nominal / cold, kd / nom / hi", kind="file")
src("SRC-A-FOAM103", "Foam checks at 103 kPa (foam_103.md)", "qp/A/structures/foam_103.md", "MS at the 103 kPa basis (compressive 103 V data sheet; tension 129, shear 86 EST)", kind="file")
src("SRC-A-LINKLOADS", "Elevon linkage strength checks, D-212 rev 3 (linkage_loads_check.json)", "qp/A/mechanism/out/linkage_loads_check.json", "hand calculations + 1-D beam-on-foundation FE of the horn rib; stall force 51.0 N quasi-static; factors KP 2.156 hold, 1.4375 stall (printed / bonded)", kind="file")
src("SRC-A-LINKKIN", "Elevon linkage kinematics, D-212 rev 3 (linkage_kinematics.json)", "qp/A/mechanism/out/linkage_kinematics.json", "free_play_budget_deg: hole clearances / horn radius + Z-bend freedom (K7)", kind="file")
src("SRC-A-SERVOMD", "QP-4 servo review (SERVO.md)", "review/QP-4/SERVO.md", "s4: free play <= 1 deg (flutter target)")
src("SRC-A-ARMCUP", "Arm and motor-cup checks (arm_cup_checks.md)", "qp/A/structures/arm_cup_checks.md", "MS table, limit loads x 1.5 x 1.15 (x 1.25 printed/bonded); allowables EST", kind="file")
src("SRC-A-D206BR", "Bridge tube torsion sizing, D-206 (bridge_torsion_d206.md)", "qp/A/structures/bridge_torsion_d206.md", "roll moments from the hub FEA load set; tau = M r / J; strut share bounds", kind="file")
src("SRC-A-ITER2M", "Structures iteration 2 margins (iter2_margins.md)", "qp/A/structures/iter2_margins.md", "MS table at 1.5 x limit", kind="file")
src("SRC-A-ITER3", "Structures iteration 3 (iter3_run.md, D-185 as ruled)", "qp/A/structures/iter3_run.md", "modes vs rotor bands, forced response, control-band GM, C1 loads at VD 24", kind="file")
src("SRC-A-STRUCT-RUN", "Structures run at span 0.95 m, 1.9625 kg (structures_run.md)", "qp/A/structures/structures_run.md", "s2 C1 loads, s4 modes vs rotor orders, band 96-328 Hz, forced-response sweep; beam FE fe_a.py", kind="file")
src("SRC-A-T085", "T-085 D-185 FE upgrade, D-236 (T085_report.md)", "qp/A/mechanism/out/T085_report.md", "s3 strong modes in the band under credible pad / tray / hub / cell bounds; FEA-lite beam FE, EST springs bounded", kind="file")
src("SRC-A-T133SITL", "T-133 / D-274 SITL re-run with the D-274 A.param (INS_HNTC2 120 / 40 / 30, Q_A_RAT_RLL_FLTD 20): 8 hover-wind, 12 transition / gust / forward-CG and the D-255 A1 roll run", "qp/A/mechanism/out/T133_sitl.md", "tables s3 (hover) and s5 (forward flight, roll); runs sitl/runs/T133_*; ArduPlane SITL with the JSON plant (EST model); the build loaded all seven INS_HNTC2_* values (dataflash PARM read-back)", kind="file")
src("SRC-A-T133", "T-133 / D-274 FC vibration fix: drawn T-arm carrier posts 27 / 107 mm, 4 inclined silicone Shore 30A pads 6.35 mm thick at 35.26 deg, cut and trimmed to 32.5 Hz (2.865 mm square at 1.142 MPa Gent, 3.35 mm at 0.731 MPa BS 903; EST), INS_HNTC2 fixed notch 120 / 40 / 30 dB (firmware Q 2.73) and Q_A_RAT_RLL_FLTD 20 (F14); run p3: Gent variant nine bench-band rows (zeta 0.035 / 0.07 / 0.14 x f x0.9 / 1.0 / 1.1), BS 903 variant three rows, x 72 FE bound cases x both pack stops", "qp/A/mechanism/out/T133_screen.md", "Phase 2 specification and review fixes; data T133_data/p3.json, p3_table.txt, mk_p3.py (p2 = history, notch q 3.0); FEA-lite beam FE + linear control + modal forced response, A_FC_SOFT=0 + mount lump; pad modulus and damping EST, TP-10b step 7b is the gate", kind="file")
src("SRC-A-T115", "T-115 / D-272 vibration as drawn (sub-decision E, superseded for the FC mount by D-274 / SRC-A-T133): arms 10x8 + pack -8 mm + FC on a T-arm carrier on 4 inclined Sorbothane 30 pads, 72 FE bound cases (T115_impl.md E1)", "qp/A/mechanism/out/T115_data/fin13_table.txt", "row F13 as drawn [mnt12 zeta0.4 f_trans 39/40/39 Hz f_rot 95/155/95 Hz@s+0.075]: GM min pitch 5.97 / roll 2.68 / yaw 2.37, FC window 4.4 / 4.5, FC sweep 17.7 / 29.6 m/s2 at zeta 1 / 0.5 % (0.5 % margin 1.3 %); mount model t115_mount12.py / t115_inc12.py; FEA-lite beam FE + linear control + modal forced response, EST inputs", kind="file")
src("SRC-A-T084", "T-084 static tip-over on the drawn pads (fin ends at FIN_H 0.1937, option T3)", "qp/A/mechanism/out/T084_data/tipover_t084.txt", "minimum over the drawn and tallied CG and both pack-trim ends; pivot = outer pad edge on the CG z side (D-215 s4)", kind="file")
src("SRC-A-D195", "QP-5 analyses (ANALYSES.md): S5010 aero, mass decision, flutter, SITL at cant 17, G7", "review/QP-5/ANALYSES.md", "results with sources and open items")
src("SRC-A-D195SITL", "QP-5 SITL runs R5_* (sitl/results_fwd.jsonl, runs/R5_*)", "qp/A/sitl/jobs_qp5.txt", "cant 17, D-191 gains, CAD mass / CG / inertia 2026-11-15, S5010 aero; batch_qp5.sh", kind="file")
src("SRC-A-AR017", "Analysis record AR-017 (T-101 C3 controls, SITL transition pitch use at the 0.25 elevon chord)", GH + "docs/analysis-records.md", "AR-017 result: C3 elevon pitch use on the 15 deg basis 0.554 / 0.571 / 0.651 / 0.605 (Z5, Z5 Lua, T-074, T-074 Lua); worst 0.651 (T-074 without Lua)", kind="file")
src("SRC-A-LATDIR", "Lateral-directional stability script (D-260)", GH + "redesign/qp/A/sitl/latdir_a.py", "Cn_beta 0.17626 /rad at 18 m/s, CG 27.06 mm, 1.9810 kg (fins + wing 0.21075, propellers -0.03449); spiral +0.250 /s (time to double 2.8 s), Dutch roll 8.00 rad/s, zeta 0.174; run 2026-12-24 after E1-11 (T-307b)", kind="file")
src("SRC-A-D255A1", "D-255 configuration A1 SITL roll / gust run T101TU09_T074 (review-D255.md)", "qp/A/mechanism/out/T101_data/sitl_T101TU09_T074/case.fwd.csv", "A1 trim, cruise 18 m/s, RLL2SRV_RMAX 45 / TCONST 0.9, 1.881 kg, CG 23.49 mm: peak roll rate 62.4 deg/s, 60 deg bank change 1.50 s (D-255 definition; 1.81 s command to command); docs/audits/2026-11-24-review-D255.md", kind="file")
src("SRC-A-D277SIMS", "D-277 sim round (D277_sims/REPORT.md, T-142, AM-118)", "qp/A/mechanism/out/D277_sims/REPORT.md", "1.949 kg, flying CG 26.92 mm (forward stop 22.32 mm), 33 mm foot pad (usable 22 mm), voltage-scheduled spin cap spin_cap.lua: transition, hover wind, roll, latdir, Lua read-back, 80 landing runs (land_d277.txt), rib envelope (rib_d277.txt), vibration added range 11,400-11,667 rpm (sweep_d277.py)", kind="file")
src("SRC-A-D275SIMS", "D-275 SITL / hover / landing round (D275_sims/REPORT.md, T-136, AM-115)", "qp/A/mechanism/out/D275_sims/REPORT.md", "1.949 kg, flying CG 26.87 mm (forward stop 22.26 mm), current A.param: transition, hover wind, roll, latdir, 80 landing runs (land_d275.txt)", kind="file")
src("SRC-A-D272SIMS","D-272 SITL / hover / landing round (D272_sims/REPORT.md, AM-110)", "qp/A/mechanism/out/D272_sims/REPORT.md", "1.934 kg, flying CG 27.76 mm (forward stop 23.12 mm): transition, hover wind, latdir, 80 landing runs (land_d272.txt)", kind="file")
src("SRC-A-T335", "T-335 CAD batch: tray, stop tab, lens caps (2026-12-24)", GH + "docs/audits/2026-12-24-T335-cad-batch.md", "stop force at servo stall 22.7 N per boss, cap pads, pull on the foam (structures/stop_tab_a.py)", kind="file", checked="2026-12-24")
src("SRC-A-T346", "T-346 bridge torsion and elevon flutter on the settled CAD (2026-12-24)", GH + "docs/audits/2026-12-24-T346-structure-reruns.md", "bridge torsion with the corrected motor cant; elevon flutter with the new balance strip and the elevon CG and inertia from the drawn section", kind="file", checked="2026-12-24")
src("SRC-A-T337", "T-337 landing runs on the settled aircraft (2026-12-24)", GH + "docs/audits/2026-12-24-T337-landing.md", "1.9810 kg, CG 27.04 and 21.57 mm: 2 x 80 landing runs and the x 2.23 load-path rows", kind="file", checked="2026-12-24")
src("SRC-A-FN5", "Final simulator round of 2026-12-24 and 25 (T-356, T-430: rounds FN7 and its supplement, 809 flights)", GH + "docs/audits/2026-12-24-decision-fixes.md", "about 250 flights on the settled files, 1.9810 kg and the heaviest aircraft of the card; per-limit table mechanism/out/T353_table/final_FN7b.json", kind="file", checked="2026-12-24")
src("SRC-A-T347", "T-347 vibration and gain margin on the settled aircraft (2026-12-24)", GH + "docs/audits/2026-12-24-T347-vibration-gain.md", "432 cases at 1.9810 kg", kind="file", checked="2026-12-24")
src("SRC-A-D286SIMS", "D-286 sim round (D286_sims/REPORT.md, T-207)", "qp/A/mechanism/out/D286_sims/REPORT.md", "1.9788 kg, flying CG 27.53 mm, NP 45.9 mm EST, D-282 roll gains: transition, hover wind, roll, 80 landing runs, fin-rib rows; review docs/audits/2026-12-10-T207-T210-review.md", kind="file", checked="2026-12-22")
src("SRC-A-T293", "T-293 re-runs of the stale analyses (T293_report.md)", "qp/A/mechanism/out/T293_report.md", "bridge torsion, foam at stall, elevon flutter with the CAD wing mass; outputs in T293_sims/", kind="file", checked="2026-12-22")
src("SRC-A-T115CUP", "Motor-cup FE (T115_cup_fea.md, Review M1 response)", "qp/A/mechanism/out/T115_cup_fea.md", "strike S2 13.28 MPa of 20 at 0.08 mm cells (0.66); layer strength 0.75 EST of 9.5 MPa, scaled, not run", kind="file", checked="2026-12-22")
src("SRC-A-PARAM", "Flight controller settings (A.param)", "qp/A/A.param", "THR_MAX, FWD_BAT_VOLT_MAX, landing speeds, fence", kind="file", checked="2026-12-24")
src("SRC-A-AERO", "Aerodynamic model of the flight simulation (a_aero.py)", "qp/A/sitl/a_aero.py", "S5010 zero-lift angle, lift slope", kind="code")
src("SRC-A-APCFWD", "APC 9x4.5MR at forward speed (a_apc_data.py)", "qp/A/sitl/a_apc_data.py", "PER3_9x45MR.dat of apcprop.com, downloaded 2026-11-15", kind="code")
src("SRC-A-V1", "Double-check V1 of the 2026-12-22 audit", GH + "docs/audits/2026-12-22-audit-verification-V1.md", "H1-1 cant sense, E1-5 added-mass rule, E1-6 static margin", kind="file", checked="2026-12-22")
src("SRC-A-V2", "Double-check V2 of the 2026-12-22 audit", GH + "docs/audits/2026-12-22-audit-verification-V2.md", "E2-3 damper line, E2-7 motor-cup joint", kind="file", checked="2026-12-22")
src("SRC-A-RAYCHEM", "Raychem wire technical reference: conductor sizes, resistance, current-carrying capacity", "https://www.hep.ucl.ac.uk/~mp/ELECTRONICS/Raychem_wire_tech_ref.pdf", "p. 1 table: 12 AWG 37/28, 2.01 ohm per 1000 ft tin-plated, 37.5 A; 60 C rise, single wire in free air at 40 C", kind="web", checked="2026-12-24")
src("SRC-A-V3", "Double-check V3 of the 2026-12-22 audit", GH + "docs/audits/2026-12-22-audit-verification-V3.md", "s6 item 2: battery wire 12 AWG, 44 A steady", kind="file", checked="2026-12-22")
src("SRC-A-V4", "Double-check V4 of the 2026-12-22 audit", GH + "docs/audits/2026-12-22-audit-verification-V4.md", "S1-2 foam, S1-3 flutter with the CAD mass and zone stiffness, S1-7 bridge", kind="file", checked="2026-12-22")
src("SRC-A-CADCOMMON", "CAD shared constants (cad/amodel/common.py)", "qp/A/cad/amodel/common.py", "CSENSE, motor_R, cant_yaw_sum()", kind="code", checked="2026-12-22")
src("SRC-A-CADELEC", "CAD harness constants (cad/amodel/electrical.py)", "qp/A/cad/amodel/electrical.py", "WIRE_G_PER_M: 12 AWG copper 3.31 mm2, 8.96 g/cm3", kind="code", checked="2026-12-22")
src("SRC-A-RECALLED", "Textbook values recalled, not looked up", "qp/A/proofs/gen_params_a.py", "copper resistivity 1.72e-8 ohm m and heat capacity 385 J/(kg K); no page was read", kind="code", checked="2026-12-22")
src("SRC-A-WIREINV", "Wire lengths from the CAD routes (wire_inventory.json)", "qp/A/cad/out/wire_inventory.json", "total_strand_m per harness edge", kind="file", checked="2026-12-22")
src("SRC-A-AR015", "Analysis records AR-015 / AR-016 (SITL transition pitch use, landing foam region)", GH + "docs/analysis-records.md", "AR-015 result (pitch use 0.69-0.79 of 15 deg, 0.52-0.59 of 20 deg); AR-016 result (landing: record run 17.2 mm at Fp 37.5 N / zeta 0.05; accepted region Fp 37.5-39.0 N, zeta 0.02-0.05)", kind="file")
src("SRC-A-FLUTTER", "QP-4 flutter / divergence (FLUTTER.md)", "review/QP-4/FLUTTER.md", "verdict table: divergence, wing flutter, reversal")
src("SRC-A-SITL2", "QP-2 SITL wind study (SITL.md)", "review/QP-2/SITL.md", "hover wind lean vs Q_A_ANGLE_MAX")
src("SRC-A-WIND", "QP-2 wind levers (WIND.md)", "review/QP-2/WIND.md", "arm x1.2 + cant 16 turbulence runs; motors peak 0.87")
src("SRC-A-CLAIMSFIX", "QP-4 claims fix (CLAIMS-FIX.md): cant 17, gate 1.47 kg, pitch / yaw rate gains, 4 m/s hover wind", "review/QP-4/CLAIMS-FIX.md", "s1 window gate, s2 yaw, s3 wind output, s4 gain margin; SITL runs N4_* in qp/A/sitl/results.jsonl")
src("SRC-A-D184", "D-184 yaw levers (D184.md)", "review/QP-2/D184.md", "model Q 59.7 N mm gives 0.346 N m authority (marginally under 0.35)")
src("SRC-A-TRANSPORT", "Configuration-study transport requirement C3", "config-study/requirements/REQUIREMENTS.md",
    "C3(a): one box <= 1.2 x 0.5 x 0.4 m fits a mid-size sedan trunk (the team's car trunk is not measured)")

# ---------------------------------------------------------------- assumptions (estimates the A files label EST)
kit.assumption("ASM-A-CLMAX", "Clean CLmax 0.75, trimmed wing", "CLmax 0.75 of the trimmed wing (elevons up as far as the balance needs) sets every stall number",
               basis="EST. Measured section data exist: UIUC wind-tunnel tests of the S5010 give section CLmax 1.137 at Re 201,500 and 1.165 at Re 302,300 (https://m-selig.ae.illinois.edu/pd/pub/lsat/vol2/, read 2026-12-22, audit E1-10). For the trimmed wing the range is 0.75 to 0.91 (EST; a rough hand-laid skin lowers it). The value stays 0.75; TP-11 decides. The flight simulation is more careful: its wing has 0.726 with straight elevons and 0.54 trimmed (sitl/a_aero.py, T-435, 2026-12-25), so the simulated flights do not lean on this value",
               value=0.75, unit="-", status="UNVERIFIED")
kit.assumption("ASM-A-NP", "Neutral point 45.9 mm aft of LE (D-280: D-265 method on the drawn 0.95 m planform, band 45.2-49.7, design band from 43.0)", "Static margin uses NP 45.9 mm",
               basis="D-280 (T-145, AM-120): the D-265 method re-run on the DRAWN planform at 0.95 m with strips WNG-015 and WNG-016 (S 0.2262; mechanism/out/T145_data/aero_t145.json, np_d280.txt): VLM wing NP 55.3 mm, CLa 3.621 per rad, band 45.2-49.7 mm (old rectangle 46.3-51.1, the script gives 46.3 where D-265 printed 46.2); point at the same position in the band as 47 was in 46.2-51.1 (0.163) = 45.9 mm; design band lower end = 45.2 minus the same 2.2 mm allowance = 43.0. VLM spanwise resolution 8 / 16: wing NP 55.9 / 55.3 mm (finer than 16 is numerically singular on the tapered model). EST. Previous basis, D-265 (AM-084): VLM wing NP 56.8 mm (AeroSandbox, aero_am084.json) with the propeller normal force of Ribner NACA Rep 819 and Leng et al. AIAA 2019-1331 at the prop plane x -121 mm gives 46-51 mm (AM084_data/SCOUT-PROP-NORMAL-FORCE*.md); 47 mm taken (arms, pods and hub ahead not modelled). Was 38.2 from the uncited a_p = 4 x 0.6 pi R^2 rule. Measured on the aircraft by the trim-elevon gradient (TP-11).",
               value=45.9, unit="mm", status="UNVERIFIED")
kit.assumption("ASM-A-CUTS", "41.6 g of EST cuts are real", "The structure mass (CL-A-STRUCT-MASS) holds only if the foam (25 kg/m3), printed parts and hardware lump weigh in at their cut values",
               basis="BOARD QP-4 s1 and FIXES2 s5: none of the three cuts is weighed; the foam row alone (16.6 g) was the first line; M11 weighs a FOAMULAR 150 block",
               status="UNVERIFIED")
kit.assumption("ASM-A-HUB-WALL", "Printed hub socket walls (2.0 mm, D-196) carry the prop-strike couple", "The 0.48 socket margin is a bond margin; the wall hoop check passes the crude ring model only with a 12 mm bearing patch",
               basis="D-196, structures/qp5_checks.md s2/s2b: arm-socket wall raised 0.8 -> 2.0 mm over the 12 mm mouth zone, bridge sleeve 1.2 mm (hub 13.1 -> 17.7 g). Ring model (hoop 2F/(pi l t), F 332 N, allowable 20 MPa EST): MS +0.05 at l 12 mm, -0.47 at l 6 mm; sleeve +0.44 / -0.28. Unproven until the bench coupon: print a socket at 2.0 mm, bond a 12 mm tube, load to 1.5 x 332 N",
               status="UNVERIFIED")
kit.assumption("ASM-A-FOAM-ALLOW", "Foam tension 129 kPa and shear 86 kPa", "Foam shear and tension allowables are the old 150 / 100 kPa scaled by 103 / 120",
               basis="FIXES2 s6: the FOAMULAR 150 data sheet has no tension or shear row (searched 2026-11-15); the 103 kPa compressive value is the data sheet (OC, ASTM D1621)",
               status="UNVERIFIED")
kit.assumption("ASM-A-ROD-GRADE", "The M02 pushrod is music wire (ASTM A228) or as strong", "The 1.83 mm M02 rod (DuBro 2-56, D-269) has a bending allowable >= the stress the Z-bend leg and the beam-column check need at 1.5 x the 56.9 N stall force (CL-A-ROD-LEG-STALL, CL-A-ROD-COLUMN-STALL)",
               basis="D-212 rev 3: RMRC publishes 'steel' only; the A228 constants (S_ut = 2211 / d^0.145 MPa, bending 0.78 S_ut, Shigley Tables 10-4 / 10-6) are RECALLED, not re-read. Receipt test: 77 N along the formed rod, 10 s, no permanent set over 0.2 mm, else A228 wire",
               status="UNVERIFIED")
kit.assumption("ASM-A-PETG-ALLOW", "Printed PETG 20 MPa in-layer and bearing", "Printed PETG (Prusament, R03) carries 20 MPa in the layer plane and in hole bearing",
               basis="structures/fea_arm.py ALLOW['petg'] and arm_cup_checks.py PETG_BEAR: EST, no coupon yet; the horn is printed lying flat so its bending and bearing are in the layer plane",
               status="UNVERIFIED")
kit.assumption("ASM-A-TRUNK", "The packed box fits the team's car trunk", "A one-piece packed box 0.95 x 0.50 x 0.39 m (long axis = the span) fits one standard trunk",
               basis="A-U3: trunk size is `—` (no car measured); the proxy is the configuration-study box limit 1.2 x 0.5 x 0.4 m (C3a)",
               status="UNVERIFIED")
kit.assumption("ASM-A-DAMPER-T", "Damper viscosity vs temperature (x0.6 hot, x2 cold)", "Silicone damper c at 50 C is 0.6 x and at 0 C is 2 x the 25 C value",
               basis="FIXES2 s1.3: both factors are EST (PDMS viscosity-temperature coefficient not looked up); TP-22 measures the damping at 25 C, about 50 C and about 0 C",
               status="UNVERIFIED")
kit.assumption("ASM-A-RELIABLE", "Cap and damper drag and damper leak mitigations hold", "A half-filled damper (onset 27.0 m/s at the kd corner on spar and tape stiffness only) is excluded by O-rings and a preflight fill check",
               basis="FIXES2 s1.3 and s9 item 2: a leaking damper loses the margin; seal with a strip cut from the BOM S1 silicone sheet, check the fill every preflight",
               status="UNVERIFIED")

# ---------------------------------------------------------------- requirements (REQUIREMENTS-A.md rows with a numeric or pass / fail basis)
RQ = "qp/A/REQUIREMENTS-A.md"
for rid, title, text in [
    ("A-U1", "Total spend and the G7 gate", "Total physical spend <= $2,000 incl. tax, shipping, packs, charger, radio, test gear, tools, crash reserve; gate G7: total <= $1,800 and +30 % margin on the unverified lines >= $100"),
    ("A-U2", "Built and flight-tested by 2027-04-30", "Built and flight-tested by 2027-04-30 on the baseline schedule (5 booked mornings a week, 66 % of them flyable for hover and 58 % for flights with a transition, one crash loop)"),
    ("A-U3", "Packed aircraft fits one car trunk", "Multi-piece allowed; the packed aircraft fits one standard car trunk (two pieces at most)"),
    ("A-U4", "3-D gates pass (interference + swept insertion checks)", "No part interpenetration (interference check, static, at neutral and at the elevon stops), no open wire ends, every build step passes the swept insertion check (straight-line build-step paths)"),
    ("A-U5", "Mass under 25 kg", "Take-off mass < 25 kg (55 lb)"),
    ("A-D2", "Mission: hover phases at the flight settings, cruise 2 laps + go-around at 18.5 m/s", "D-290 and D-300 (AM-458): hover budget 136.6 s (climb to 35 m, 15 s hold, descent from laps at 45 m, one 40 s go-around; EST until flown), cruise settle + 2 laps + 1 go-around + run-in on 75 m legs with 25 deg turns at 18.5 m/s (132.3 s, <= 3.5 min), 20 % reserve; cruise to BATT_LOW lasts longer than the mission needs"),
    ("A-P1", "Flyable mass: predicted mass within the transition-window mass, T/W at that mass", "D-273 (AM-103): predicted / weighed mass <= CL-A-WINDOW-MASS (largest mass with the +-5 % window, sagged pack, spin cap); T/W fresh >= 2.0 and sag >= 1.6 at the predicted mass with Q_M_SPIN_MAX 0.94. The 1.47 kg gate (D-190) is retired."),
    ("A-D3", "Carryable mass (about 20 kg); structure <= 494 g", "D-273 (AM-103): predicted mass incl. growth and overrun <= the team carry figure about 20 kg (user cap 25 kg); the 1.470 kg target (D-208) is retired; structure ceiling 494 g (BOARD QP-4 s1)"),
    ("A-P2", "Hover T/W >= 2.0 fresh, >= 1.6 worst pack state", "Hover T/W >= 2.0 fresh, >= 1.6 at the worst pack state (20 % rest, 3.73 V/cell)"),
    ("A-P3", "Transition window >= +-5 %", "Transition entry window >= +-5 % of the weight-ratio entry thrust, checked twice: static sizing (entry >= 1.33 W, <= 0.80 x T/W sag) for the mass limit, and simulated at the wind limit of the flight card (2.0 m/s read at 2 m, growing with height, D-300) with every flight limit met for the throttle to fly (1.30 to 1.44 W on a pack of at least 15.65 V at rest, D-307). The thrust is set by the script entry.lua at 1.37 W: the window has to reach +-5 % and at least twice the setting error of the script (2.3 %, EST) to each side"),
    ("A-P4", "CG band, static margin, lateral CG", "CG 19-30.35 mm aft of LE, hard aft 30.75 mm, forward flying limit 24.0 mm (simulated, D-293), static margin >= 5 % chord, lateral CG <= 5 mm. The pack is placed where the balance reads 24 to 30.35 mm (TEST-PLAN-O4B.md Flight settings)"),
    ("A-P5", "Pack retained at 12 g crash", "Pack retained at 12 g crash deceleration (MS >= 0 on the bridge and tray)"),
    ("A-P6", "Stall: 1.3 Vs below cruise", "Clean stall: 1.3 Vs <= cruise (18.5 m/s) at the predicted mass"),
    ("A-P7", "Hover yaw authority >= 0.35 N m", "Hover yaw authority >= 0.35 N m at +-0.10 throttle (R2 below 0.30), rotor reaction Q >= 55 N mm; the four cants cancel at equal thrust (audit H1-1)"),
    ("A-P8", "Wind limits", "Read 2 m above open ground, mean of 60 s: hover-only flights <= 2.5 m/s, highest reading 4.1 m/s (D-301; was 4 / 6.4, D-192); flights with a transition <= 2.0 m/s, highest 3.3 m/s (D-300); hover lean <= Q_A_ANGLE_MAX 45 deg (40 deg with margin); no motor above 85 % output for more than 0.5 s wherever the motors steer, 1.0 s right after the forward hand-over where they only push; none at full output in any phase (D-295)"),
    ("A-P9", "Fin-tip landing: tip-over angle, and standing after an automatic landing in wind", "Static tip-over angle >= 30 deg on the fin tips; after every automatic landing in wind up to the card limit the aircraft stands, largest lean after contact <= static angle / 1.5 (D-294)"),
    ("A-P10", "Vibration judged on forced response (AM-106, D-272)", "(b) forced response FC <= 30 m/s2 over the operating window and the 6,000-11,415 rpm sweep at zeta 1 / 0.5 %, all 72 FE bound cases; (c) rate-loop gain margin >= 2 with the modes at x0.8 / 1.0 / 1.2; (a) mode placement (strongly coupled modes >= 20 % from the rotor bands, D-185) is information only"),
    ("A-P11", "Cruise control authority", "Roll: 60 deg bank change <= 1.7 s (about 45 deg/s) within +-20 deg; pitch use <= 0.60 of 15 deg in every flight phase; servo torque factor >= 1.5 at the 8 V rail"),
    ("A-P13", "Loads and flutter (G8)", "MS >= 0 at 1.5 x limit; limit +3.4 g; VD 24 m/s; flutter, divergence and reversal >= 1.2 VD = 28.8 m/s; landing crush <= 22 mm on the 33 mm foot pad"),
    ("A-P15", "Directional stability", "Cn_beta >= 0.03 per rad (CL-A-CNBETA); spiral half not a claim: the bare airframe diverges (time to double 2.8 s, EST), so it is flown only in roll-stabilized modes (D-260)"),
    ("A-P16", "Motor and ESC current", "Winding, ESC, wire and connector current within rating; prop rpm <= 11,667"),
    ("A-P24", "Fence and run-out", "Every normal flight stays inside the fence (`FENCE_RADIUS`); with battery and radio both lost on the way out the aircraft stays inside the 350 m clear circle of the flight card. Transition and first turn into the wind"),
    ("A-D8", "First tethered hover by 2027-02-18", "First tethered hover by 2027-02-18 (latest-safe date on the baseline schedule)"),
]:
    kit.requirement(rid, title, text, ref=RQ + f"#{rid.lower()}")

# ---------------------------------------------------------------- planned hardware tests (nothing is bought, built or flown)
kit.test("T-A-BENCH-THRUST", "TP-1: bench thrust and derate, one SunnySky X2216 880KV + APC 9x4.5MR", ["CL-A-TW-FRESH-PRED", "CL-A-TW-SAG-PRED", "CL-A-WINDOW-PRED"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-1: about 14.9 V rest up to 94 %, fresh pack (16.8 V rest) up to 93 % only; log gf, A, V, rpm. Record thrust, V, A and rpm at the hover thrust 533 gf and 549 gf. Derate 0.889 or more passes; 0.855 to 0.889 only if the weighed mass is at or below 1.981 kg; below 0.855 fails. The watts line is open (decision D1)")
kit.test("T-A-BENCH-MOTOR", "TP-1: one-motor current, rpm and motor-base temperature", ["CL-A-MOTOR-I", "CL-A-PROP-RPM"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-1: one motor alone, model values EST: 15.7 A at about 10,520 rpm (sagged pack, 94 %) and 18.8 A at 11,577 rpm (fresh pack, 93 %), measured within 10 %; limit 24.9 A; rpm <= 11,667; motor base stop at 55 C (EST) in a 5 min hold at 533 gf")
kit.test("T-A-BENCH-YAW", "TP-21: hover yaw authority, aircraft hung on a cord", ["CL-A-YAW-MODEL", "CL-A-YAW-Q", "CL-A-CANT-YAW-SUM"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-21: 1 kg cell at a measured arm, +-0.10 throttle difference: 0.35 N m or more passes; 0.30 to 0.35 lowers the wind limit; below 0.30 no free hover")
kit.test("T-A-ELEVON-E1", "TP-22: hinge damper on each elevon, at 25 C, about 50 C and about 0 C", ["CL-A-FLUTTER-ELEVON-HOT", "CL-A-FLUTTER-ELEVON-NOM", "CL-A-FLUTTER-ELEVON-COLD", "CL-A-SERVO-COLD"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-22: three weight steps, filmed at 240 fps. 25 C: c 2.0e-3 to 3.6e-3 N m s/rad and step ratio 0.85 or more. About 50 C: c 1.2e-3 or more and step ratio 0.75 or more. About 0 C: torque at the servo slew rate 0.0536 N m or less. Run once on a dry damper first: it must fail")
kit.test("T-A-HORN-RIB", "TP-16 to TP-18: elevon horn rib coupon, stall step, elevon-section torsion coupon, built stall test",
         ["CL-A-HORN-RIB-COUPON", "CL-A-HORN-STALL-STEP", "CL-A-ELEVON-TORSION-COUPON", "CL-A-HORN-STALL-BENCH", "CL-A-HORN-SHEAROUT-STALL"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-16: 36.8 N / 30 s, then 56.9 N / 5 s, no crack, no slip, set < 0.5 deg, hole growth <= 0.1 mm (a 1.17 mm pin must not enter). TP-17: 0.166 N m / 30 s, 0.521 N m / 5 s, one specimen 0.75 N m, twist set < 0.5 deg. TP-18: 56.9 N / 5 s against a fixture that holds the horn, never against the balance tab. 3 coupons, lowest governs")
kit.test("T-A-FREEPLAY", "TP-15 (TEST-PLAN-O4B.md, T-094): elevon linkage free play, dial gauge or long pointer at the trailing edge, bench coupon then built elevon", ["CL-A-LINKAGE-FREEPLAY"], state="planned",
         procedure="Servo locked at neutral, push the TE to both ends of the play, free play = atan(travel / radius); pass <= 1.0 deg (SERVO.md s4) on each of 3 coupons and each built elevon")
kit.test("T-A-HORN-FOAM-COUPON", "TP-16 / TP-17 (T-094): horn-rib and elevon-torsion foam coupons, n = 3 each, 10 kg cell on the lever rig", ["CL-A-HORN-RIB-FOAM-HOLD", "CL-A-HORN-RIB-FOAM-STALL", "CL-A-ELEVON-TORSION-FOAM", "CL-A-HORN-BEARING-STALL"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-16: 36.8 N / 30 s then 56.9 N / 5 s along the chord, no crack, no slip, set < 0.5 deg, hole growth <= 0.1 mm; TP-17: 0.166 N m / 30 s, then 0.521 N m / 5 s, no debond, twist set < 0.5 deg; lowest of 3 governs")
kit.test("T-A-HORN-BENCH-STALL", "TP-18: stall of each built elevon, 56.9 N / 5 s against a fixture that holds the horn (BUILD D5b)", ["CL-A-HORN-RIB-FOAM-STALL", "CL-A-HORN-BEARING-STALL"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-18: servo at 8 V, never against the balance tab: hole growth <= 0.1 mm (1.17 mm pin), no crack in horn, rib, slot tape or keeper, TE set < 0.5 deg")
kit.test("T-A-SERVO-RAIL", "Servo rail voltage under two-servo load (M12)", ["CL-A-SERVO-FACTOR"], state="planned",
         procedure="TEST-PLAN-O4B.md TP-2: Kakute Vx jumper at 8 V, >= 7.8 V measured under two-servo load")
kit.test("T-A-WEIGH", "Weigh-in: foam block, printed parts, epoxy joint, lead strip, one servo, then the aircraft", ["CL-A-MASS-PRED", "CL-A-STRUCT-MASS", "CL-A-MASS-GATE-ROOM"], state="planned",
         procedure="Weigh each part and assembly as built, then the aircraft (TEST-PLAN-O4B.md W-1 and the weigh-and-balance rule); the flying limit is CL-A-WINDOW-MASS with the spin-cap script")
kit.test("T-A-CG-BREADBOARD", "CG breadboard on a knife edge (M5, M6)", ["CL-A-CG", "CL-A-CG-HI", "CL-A-CG-FLY", "CL-A-SM", "CL-A-CG-LATERAL", "CL-A-CG-ADDED-LO", "CL-A-CG-ADDED-HI"], state="planned",
         procedure="Weigh and balance after every build stage that adds mass (TEST-PLAN-O4B.md Flight settings). Pack where the balance reads 24 to 30.35 mm aft of the leading edge, strapped tight; hard aft limit 30.75 mm; no transition outside the band")
kit.test("T-A-TAP", "Tap test: built cage and fin against the FE modes", ["CL-A-VIB-LOW", "CL-A-VIB-HIGH", "CL-A-VIB-IN-BAND", "CL-A-VIB-GM-SHIFT"], state="planned",
         procedure="TP-10b (TEST-PLAN-O4B.md): rule applied to the measured modes with pack and motors installed (T-085, D-236). Measured modes against the FE (T-089 / T-091): rate-loop band 16-18 / 26.8-29.7 / 42-47 Hz (the 26.8-29.7 Hz symmetric wing-flap / cage mode limits the pitch gain margin) and the 94.6-108.7 Hz wing-flap / cage-bounce mode (D-185, VIB-FC); fin f1 within +-20 % of FE, else re-tune (BOARD QP-4, STRUCTURES-R). With the FC 75 mm off centre (D-239) the pitch-rate mode shape at the FC site is measured here; the FC benefit is credited only after this test / the tether hover")
kit.test("T-A-TETHER-VIBE", "First tethered hover, IMU VIBE", ["CL-A-VIB-FC"], state="planned", procedure="IMU VIBE < 30 m/s2 in the first tethered hover (A-P10(d))")
kit.test("T-A-FIRST-CRUISE", "TP-11: first cruise, roll rate and measured stall", ["CL-A-ROLL-GATE", "CL-A-STALL-PRED"], state="planned",
         procedure="Roll: 60 deg bank change <= 1.7 s. Stall (TEST-PLAN-O4B.md TP-11): measured CLmax 0.747 or more at 1.981 kg, 0.769 at mass +3 %; it replaces 0.75")
kit.test("T-A-C3-PITCHOVER", "C3 time-domain pitch-over run at the as-weighed mass", ["CL-A-WINDOW-PRED", "CL-A-WINDOW-WIND"], state="planned",
         procedure="The run at the as-weighed mass must show an entry window of +-5 % or more")
kit.test("T-A-WIND-HEADING", "Tethered hover, heading hold, vane off, light turbulence (M9)", ["CL-A-WIND-OUTPUT", "CL-A-WIND-LEAN", "CL-A-LAND-UPRIGHT"], state="planned",
         procedure="BOARD QP-4 s7: heading excursion > 15 deg imposes the 4 m/s card; log motor output (peak <= 0.85)")

if __name__ == "__main__":
    kit.write()
