# T-145 report (D-280 implementation)

STATUS 2026-12-06: A, B, C, E (partly), F, G done; D stopped by the 1 % rule (vibration / gain-margin values are being handled by the separate T-145D task and are not in this report). run_all exit 0, fails 0. Not committed.

## A. Neutral point (EST)
Scripts: `T145_data/aero_t145.py` (AeroSandbox VLM, user-site python, not -I) -> `aero_t145.json`; `T145_data/np_d280.py` -> `np_d280.txt` (rules applied mechanically).
Planform: full chord for |y| <= 0.0395 (WNG-016) and on the elevons to |y| 0.35, hinge chord 0.35-0.403, strips WNG-015 full chord from STRIP_Y0 0.403 to the tip 0.475; stations and S ref 0.22620 m2 from CAD common.py (via planform_a). 12 mm chord tapers (as T-143c; 1 mm steps make the VLM singular).
- Rectangle 0.90 x 0.245: CLa 3.572, wing NP 56.8 mm (reproduced). D-265 formula (in aero_t143.py, np_d265_method): NP = (a_w (AC-3.3) - 4 a_p 121) / (a_w + 4 a_p), a_w = CLa x S, a_p 0.0027 / 0.0084 per prop: **51.1 / 46.3 mm**. The 51.1 reproduces exactly; the lower end is 46.3 not the printed 46.2 (46.2 needs a_p 0.00857, i.e. unrounded inputs behind the printed 0.0084). I used the documented a_p 0.0084; an a_p of 0.00857 would lower the new band ends by about 0.1 mm. Stated, not tuned.
- Drawn 0.95 m without the centre strip: CLa 3.571, wing NP 53.3, band 43.0 - 47.7 (T-143c value reproduced).
- Drawn 0.95 m with WNG-016 (S 0.2262): CLa 3.621, wing NP 55.3 mm, **band 45.2 - 49.7 mm**.
- Resolution sensitivity (spanwise, drawn 0.95): res 6/8/10/12/14/16 -> wing NP 56.0/55.9/55.8/55.7/55.7/55.3; res 18, 20, 22, 24 are numerically singular on the tapered model (CLa 2.8, -26, -1185, -53360; NP 43-104 mm: not usable). So 24 cannot be reported; spread over the valid 8-16 is 0.6 mm in wing NP, band 45.9-50.4 at res 8 vs 45.2-49.7 at res 16 (about 0.7 mm). Res 16 is the convention that reproduces the rectangle. Finding: the step from 14 to 16 (55.7 -> 55.3) is already the onset of the singularity, so 45.2 is possibly 0.3-0.7 mm low (conservative side).
- D-280 rules: fraction of 47 in 46.2-51.1 = 0.1633; point 45.2 + 0.1633 x 4.5 = **45.9 mm**; allowance 46.2 - 44 = 2.2 -> design band lower end **43.0 mm**; cg_hard_aft = 43.0 - 0.05 x 245 = **30.75 mm**; cg_hi = 30.75 - 0.40 = **30.35 mm**.

| Item | Old | New |
|---|---|---|
| cg.np_mm / ASM-A-NP / mission_gate_a NP | 47.0 | 45.9 |
| a_aero.NP_X (SITL plant, only place the plant takes it; env A_NP_X) | 0.0470 | 0.0459 |
| cg_hi_mm | 31.35 | 30.35 |
| cg_hard_aft_mm | 31.75 | 30.75 |
| A-P4 text, CL-A-CG-HI / TRIM-AFT how and explain text | 19-31.35 / 31.75 | 19-30.35 / 30.75 |
Flying CG 27.53 mm vs hard aft 30.75: still inside (SM at 45.9: 7.5 %).
Edited: proofs/gen_params_a.py, claims_a0_base.py, claims_a1_flight.py, explain_a.py, sitl/a_aero.py, mission_gate_a.py.

## B. SITL numpy dependency
`planform_a.py` now: with numpy it imports the CAD common.py as before; without numpy (SITL venv) it reads `sitl/planform_a.json`, written from the same common.py (B, C, wing_area_drawn()) by `python planform_a.py --write`, which `sitl/cad_mass.py` also calls at the end (cad_mass target). The JSON holds one entry per span plus the sha256 of common.py; missing file, missing A_SPAN entry or changed common.py is a hard RuntimeError naming the fix. Entries written now: 0.90, 0.95 (default), 1.00. No typed copy of B/C/S. Check: SITL venv python prints B 0.95 / S 0.2262 (A_SPAN=1.00 gives 0.23845; A_SPAN=0.8 errors with the message). `import a_aero` works in the SITL venv without PYTHONPATH.

## C. SITL at NP 45.9 mm EST (done)
24 runs exit 0 (sitl_d280.log), roll run exit 0 (sitl_d280_roll.log), stock scripts without the numpy workaround. Raw: D280_sims/d280_results.json (collect_d280.py), hover_d280_wsum.txt, latdir_d280.txt, roll_d280.txt, lua_readback.txt, run_d280.sh, run_d280_roll.sh. Same mass 1.9625 kg, flying CG 27.53 mm, forward 22.96 mm. One sample per case; INS_HNTCH still not loaded by the runner. The NP-44 sensitivity case of T-144 is now NP 43.0 (design-band lower end).
| Case | Limit | T-142 (0.90 m, NP 47) | T-144 (0.95 m, NP 47) | T-145 (0.95 m, NP 45.9) | Verdict now |
|---|---|---|---|---|---|
| T074 / b / c pitch use | <= 0.60 | 0.57 / 0.59 / 0.57 | 0.53 / 0.53 / 0.53 | 0.51 / 0.49 / 0.51 | PASS (0.09 margin) |
| Z5 / Z5b | <= 0.60 | 0.53 / 0.51 | 0.48 / 0.51 | 0.45 / 0.44 | PASS; u max 0.852, no tip-over |
| RQ5 / b (gust, info) | - | 0.67 | 0.63 / 0.63 | 0.60 / 0.59 | not a claimed quantity |
| RQ4 / b elevon peak | < 20 deg, sat <= 1 s | 0.77 | 18.6 / 18.6 | 17.9 / 18.6, sat 0 s | PASS |
| low-NP case (T074) | - | NP 44: 0.46 | NP 44: 0.43 | NP 43.0: 0.39 | PASS |
| FWDCG T074 (22.96) | <= 0.60 | 0.73 | 0.69 | 0.63 | FAIL, informational (forward stop not a flight configuration) |
| FWDCG RQ4 | < 20 deg | 0.87 | 0.85 at stop, 0.25 s | 0.82, 20.0 deg, 0.2 s | FAIL at the stop, informational |
| Lua cases pitch use (Z5 / T074 / fresh / nobatt) | - | - | 0.49 / 0.43 / - | 0.43 / 0.41 / 0.49 / 0.49 | cap read-back 1.0 / 1.0 / 0.931-0.944 / 0.94 static; T074_lua u max 0.905 (0.1 s style case as D279) |
| Hover wind 8 runs: lean / u max | lean <= 40, t>=0.85 <= 0.5 s | belly5 28.2, 0.791 | belly5 28.6, 0.800 | belly5 28.6, h60s2 18.0, others 11.0-18.7; u max 0.767-0.800; 0 s | 8 / 8 PASS |
| Roll peak / 60 deg change | >= 44.8 deg/s / <= 1.7 s | 65.3 / 1.37 | 61.8 / 1.42 | 61.8 / 1.47 | PASS |
| Cn_beta | >= 0.03 | 0.204 | 0.188 | 0.188 (dutch roll 9.09 rad/s, zeta 0.149) | PASS (model has no NP input) |
Reading: moving the NP forward 1.1 mm reduces the NP-CG distance and the pitch use by about 0.02-0.06 (T074 0.53 -> 0.51); all pass. Static margin at the flying CG is (45.9 - 27.53) / 245 = 7.5 %, at the forward CG 9.4 %. This is a stability-side improvement in the sim only because the sim plant uses the same NP; the NP itself is a VLM + cited-prop estimate (EST), unmeasured.

## D. Vibration / gain margin: stopped
- `structures/fe_a.py` build() now takes `span=None` (default planform_a.B, env A_SPAN): spar nodes at +-span/2 (was +-0.45) and the wing lump spreads over span (was 0.90). Wing mass already comes from the CAD part table (t084_modes_probe.fekw: mg("WNG") + CGE-007, which includes the tip core, WNG-015 and WNG-016 when A_SPAN > 0.90).
- Check 1: with A_SPAN=0.90 the new fe_a is identical to the committed fe_a (max relative frequency difference 0.0 over 30 modes, kd / nom / hi; scratchpad compare script).
- Check 2 (the one the brief asks for): the chain's solve2 for a p3.json case (C1d D30 | fly, nominal / al6061 / pad soft 30A, kd) at A_SPAN=0.90 vs the stored p3.json: mass 1.9305 vs 1.9305 kg (exact), but modes differ by up to 1.52 % (mount modes 16-39 Hz: -0.95 to -1.52 %; strong modes 77.6 / 88.6 / 285.8 / 381.8 / 386.9 vs 77.8 / 89.0 / 286.3 / 383.0 / 387.8 Hz, up to 0.3 %). Files D280_sims/fe_repro_d280.py, fe_repro_d280_span090_n1.json. One case checked. The difference is not from the span edit (check 1), so the stored p3.json was made with some other input that has since changed or is not in the repo state; I did not find which.
- Rule applied: reproduction > 1 %, so stage D stopped. No 0.95 m sweep or gain margin was run; vib_fc_ms2, gm_*, vib frequency rows stay flagged STALE since D-278 (flag text now says why). The fe_a change is kept (harmless at 0.90, needed later).

## E. Remaining flagged values
- tipover_deg: re-run with T141_data/tipover_t141.py -> T145_data/tipover_t145.txt. A static formula with no span input; the stored claim value (basis A) 30.765 deg unchanged; basis B (current cad_mass CG z 6.78 vs 6.84 mm) 30.725 / 31.197 / 30.833 deg (was 30.717 / 31.189 / 30.825). Flag removed, note added. The script types CG x 20.96 mm (not the current CG).
- elevon_peak_deg, roll_141_degs, roll_150_degs: D-195 records (1.455 / 1.47 kg, D-191 gains, RMAX 150) with no script; not reproducible; flags kept. (The D280 transition runs give a current elevon peak; roll A1 rows are separate.)
- ms_fin_inplane, ms_bond_thin: come from structures_a.py sections 5-6 (structures_run.md), which rewrite a markdown file; not run (scope). Flags kept.

## D2. Vibration and gain margin at 0.95 m (T-145D)
STATUS (2026-12-06): COMPLETE for the 0.95 m run; the 0.90 m baseline was NOT run (conductor stopped it), so the span effect and the motor-mass effect are not separated.
- Cause search: p3.json was made before the solid motor cups (D-275, T-134 / T-135). Reading the FE inputs of t084_modes_probe.fekw() at commit 31fb9fc6 (p3 commit, archived to scratch) vs now at A_SPAN=0.90: wing_g 320.04 = 320.04, avionics / centre / pack / hub / root / foot pad identical, motor_g (one motor + prop + cup, mass of the UR corner) 104.34 g -> 107.72 g (+3.38 g per corner, solid cups, CGE-003). The stored total mass matches because solve2 reports M0 + (m_fe - base_I mass), and base_I rebuilds from the same fekw, so a uniform input change cancels in the mass. FOUND: stale basis = motor corner mass 104.34 g (old, hollow cup) vs 107.72 g (current). (Not separately re-solved with the old motor_g to prove 1.52 %; the mount modes moving by -1 to -1.5 % under +3.2 % motor mass is the right sign and size.) At A_SPAN=0.95 wing_g becomes 331.91 g (tip cores).
- Method: T145_data/t145d_run.py (one task = candidate x FE bound group x modulus kind; X.do as p3 / t135_d30b, INS_HNTCH GM at BW 30 and throttle 0.42 / 0.50 / 0.75 / 1.00 as t135_gm.py, added rpm range 11,400-11,667 as sweep_d277.py; band rows only for the last two; 432 tasks = p3 288 + D30b band rows 144). T145_data/t145d_table.py builds the stored quantities; run on the OLD stored files (`t145d_table.py old`, output T145_data/t145d_old.json) it reproduces the stored vib_fc_ms2 [11.39, 20.06, 12.11, 21.04, 13.21, 25.26] and all 27 gain margins exactly, so the aggregation is the stored one.
- Runs started 2026-12-06 04:05 local, two in parallel (A_SPAN=0.90 and A_SPAN=0.95, 10 workers each, A_FC_SOFT=0, T135_BW=30), outputs in the scratch dir C:\Users\dillo\AppData\Local\Temp\claude\s\138491285484\scratchpad\t145d\ (r090.json / r095.json when finished; r09x.jsonl partial, restart skips done tasks: rerun the same command `python -I t145d_run.py <scratch>\r095.json 10` from T145_data with env A_SPAN, A_FC_SOFT=0, T135_BW=30, OPENBLAS/MKL/OMP_NUM_THREADS=1). Speed: 10 of 432 tasks per ~450 s, estimate 5 h for both.
- Caveat seen at the first result: the `mass` field of a task is M0 + (m_fe - base_I mass), so it is 1.9305 kg at 0.95 too; the span only enters through the FE stiffness / wing lump, not the rpm schedule (rpm_lo / rpm_lean unchanged). The real CAD mass at 0.95 m is the wing_g +11.87 g (331.91 vs 320.04 g) already inside the FE.
- TODO when runs finish: `python -I t145d_table.py <scratch>\r090.json T145_data\t145d_090.json` and the same for r095 (-> t145d_095.json), fill the three-column table, edit gen_params_a.py (vib_fc_ms2, gm_*; remove STALE only for those; frequency rows vib_below_hz / vib_above_hz / vib_inband_corners / hover_1p_rpm_lo / hover_lean_2p_hz come from structures_run.md, the spar-only model of structures_a.py, which rewrites a markdown file: NOT re-run, stay STALE; upgraded-model equivalents are in t145d_*.json), then set STATUS here.

## F. Chain
`python -I redesign/qp/A/proofs/gen_params_a.py` then `run_all.py` (D280_sims/run_all_d280.txt): exit 0, fails 0 (the CAD cad/out files were present). Edits: new source SRC-A-D280SIMS (claims_a0_base.py); pitch_use_15_worst 0.53 -> 0.51 (re-pointed), roll / hover / cn_beta entries got a D-280 note (values unchanged: roll peak 61.8 record kept, bank record 1.50 s kept, new 1.47 s).
- Failing claims: none.
- Within 5 % of the limit (run_all margins): CL-A-STRUCT-MASS +2 %, CL-A-PROP-RPM +1 %, CL-A-CRUISE-NEED +4 %, CL-A-CRUISE-AVAIL +3 % (207.7 vs 201.6 s), CL-A-STALL-PRED +1 % (17.88 vs 18), CL-A-YAW-MODEL +4 %, CL-A-TIPOVER +3 %, CL-A-VIB-GM +1 % (2.03; stale 0.90 m value), CL-A-VIB-GM-SHIFT +3 % (stale), CL-A-COST-TOTAL, BOX-FIT, ASSY-STEPS, ASSY-PARTS +0 % (at the limit by definition). CG claims: CL-A-CG-HI 22.96 vs 30.35 (+24 %), CL-A-CG-TRIM-AFT 27.53 vs 30.75 (+10 %), CL-A-SM 9.36 % at the CAD CG (limit 5).
- Still flagged "STALE since D-278" in params-A.json: roll_141_degs, roll_150_degs, elevon_peak_deg, ms_bond_thin, ms_fin_inplane, plus the vibration / gain-margin entries (vib_*, gm_*, hover_1p_rpm_lo, hover_lean_2p_hz) that the T-145D task owns (still flagged when this was run).
- Pre-existing warning in run_all: CL-A-MS-SPAR stress 118.0 / allowable 350 gives MS 1.966, stored 1.7 (transcribed number out of date); not changed here.
- Robustness (robust_d280.py / .txt, tools/sensitivity_a.py as a module; NP does not enter these claims, so the numbers equal T-143e): CL-A-STALL-PRED 17.88 (+0.7 %) / mass +3 % 18.14 (-0.8 % FAIL) / derate 0.90 17.88 / both 18.14 (FAIL); CL-A-CRUISE-AVAIL 207.7 (+3.1 %) / 192.1 (-4.7 % FAIL) / 196.5 (-2.5 % FAIL) / 180.7 (-10.4 % FAIL). Cruise robustness stays open.

## Not run / not demonstrated
Vibration and gain margin at 0.95 m (D stopped; p3.json not reproducible within 1 % at 0.90 m, one case checked); INS_HNTCH in SITL; landing sweeps (no NP input, kept at T-144); elevon_peak / roll_141 / roll_150 records; ms_fin_inplane / ms_bond_thin; VLM spanwise resolution above 14-16 (singular), so the NP carries about 0.6 mm numerical spread; NP not measured. 3-D gates and refresh.py not run. Not committed.

## E2. Structures at 0.95 m (T-145E)
Run: `python -I redesign/qp/A/structures/structures_a.py` in full, exit 0 (about 6 min); output `structures/structures_run.md` (rewritten), console copy `T145_data/structures_run_t145e.out`, old file `T145_data/structures_run_before.md`. Chain: `gen_params_a.py` exit 0, `run_all.py` exit 0, `T145_data/run_all_t145e.txt`: status UNVERIFIED 266, PROPOSED 20, CHECKED 319; **fails 0**; four non-numeric warnings only (HORN-RIB-COUPON, HORN-STALL-STEP, ELEVON-TORSION-COUPON, HORN-STALL-BENCH); the CL-A-MS-SPAR warning is gone. Not run: SITL, vibration FE sweep, 3-D gates, refresh.py. Not committed.

### Inputs of sections 4-6 (changes in `structures/structures_a.py`)
Already current before this task: span / area (planform_a, line 102-103), mass M_PRED from cad_mass.json (line 15 -> 1.9625 kg), CG and inertia (landing_a from cad_mass.json), s4 FE (fe_a span default planform_a.B). Still old and fixed (no allowable, factor or limit changed):
| Line | Old | New |
|---|---|---|
| ~303 part table | T084_data/cad_part_table_T084.json (131 parts, T-084 CAD) | D279_sims/cad_part_table_d279.json (139 parts, as land_d279.py) |
| ~309 FP, SMAX | 36.0 N, 0.024 m | 37.5 N, 0.022 m (D-279 landing corner, 33 mm pad) |
| ~311-312 XF, ZF | analysis pad 0.3415 + 1.5 (SMAX - 0.020), z from 30.5 deg | landing_a.geom() x_foot 0.3405, z_foot 0.1907 (drawn pad) |
| 343 verdict | `stroke > 24` | `stroke > SMAX*1e3` |
| 64, 330, 335, demand text | "36 N / 24 mm", "of 24" | "37.5 N / 22 mm", "of 22" |
Not recomputed by the script (typed carried rows in section 6, T-083 / T-083b records at 1.873-1.913 kg, plus a typed 'Static' text): left as records.

### Old vs new
| Item | Old stored | Full run | Limit | Result |
|---|---|---|---|---|
| gust n at VD (s2) | 2.73 | 2.74 (stall line 3.11) | 3.4 | PASS (+19 %) |
| ms_spar (s3) | 1.70 | 1.70 (129.5 MPa vs 350) | >= 0 | PASS |
| tip deflection | 9.2 mm | 9.2 mm of 475 (1.9 %) | 5 % | PASS |
| landing envelope zeta <= 0.05 | stroke 20.6-18.0 (old table) | stroke 20.9 mm of 22 (zeta 0.02, mu 0.4), tilt 2.74 deg of 3.0, n 10.4 g of 12, peak foot 60 N | | PASS (stroke within 5 % of 22; tilt within 9 %); zeta 0.10 fails n 12.8 g (outside the accepted foam region, as before) |
| ms_fin_inplane | 2.06 (57 N, 114.5 MPa) | 1.90 (60 N x 0.1937 = 11.62 N m, 120.5 MPa) | >= 0 | PASS; same scaling formula, new worst foot load |
| vib_below_hz kd/nom/hi | 66 / 69 / 81 | 44 / 47 / 54 | < 96 | PASS (the previous structures_run.md already printed 45 / 48 / 54, so the stored value did not match its own source: pre-existing, cause not found) |
| vib_above_hz | 438 / 474 / 532 | 404 / 432 / 490 | > 328 | PASS (+23 % at kd) |
| hover_1p_rpm_lo | 6789 | 6945 | | band edge 96.5 Hz (was 94.3) |
| hover_lean_2p_hz | 267.6 | 273.1 (8,193 rpm) | | band edge 327.7 Hz (was 321) |
| vib_inband_corners | 3 | spar-only model: strong in-band mode again at all 3 corners (197 / 211 / 239 Hz) | 0 | FAIL, as before; stored count is the T-085 upgraded-model count, not re-run: stays STALE |

### Edits (file:line)
- `proofs/gen_params_a.py`: gust_n_vd (~215), vib_below_hz (225), vib_above_hz (226), vib_inband_corners (227, note only), hover_1p_rpm_lo (228), hover_lean_2p_hz (229), ms_spar (247, value same, note), ms_fin_inplane (259); notes begin "D-280 (T-145E, 2026-12-06)" with the old note kept after "Old:". `_STALE` tuple (~355) reduced to roll_141_degs, roll_150_degs, elevon_peak_deg, vib_inband_corners, vib_fc_ms2, gm_nominal, gm_shifted, gm_shifted_up, ms_bond_thin. vib_fc_ms2 and gm_* values untouched.
- `proofs/explain_a.py`: CL-A-MS-SPAR transcription 118.0 MPa -> 129.5 (line 231); CL-A-MS-FIN 114.5 -> 120.5 (line 244). `proofs/claims_a2_struct.py` lines 138 / 143: equation text 6,789 -> 6,945 rpm, 8,028 / 267.6 -> 8,193 / 273.1 Hz (text only).

### CL-A-MS-SPAR warning
Stored 1.70 was right: it is the 0.95 m, 1.9611 / 1.9625 kg result (11.4 N m, 129.5 MPa). The wrong number was the stress transcribed in explain_a.py (118 MPa = 0.90 m, 1.8796 kg), which gave 1.966. Fixed the transcription; no tuning.

### Rib (ms_rib_torsion 0.025)
The full run prints no computed R1 / R2 rows. Its section 6 row "Rib FIN-002 (R1, R2) 1.14 / 1.16 / 1.06" is a typed T-083 record (1.913 kg), not a result; section 5 prints the rib-root RF at x 70.5 mm (a different station): min x2.23 RF 1.12 / 1.16 at zeta 0.02 / 0.05 and 1.05 at zeta 0.10 (mu 0.4). Both reported; the stored 0.025 (T-144, R1 / R2 re-run like-for-like, 1.025 at flying CG) was kept because replacing it with the typed 1.06 would be an older number. Not tuned.

### Roll / elevon records (step 3)
elevon_peak_deg, roll_141_degs, roll_150_degs are used by no current claim (no P: reference in proofs/claims*.py; only mentioned in the how-text of CL-A-ROLL-141 / CL-A-ROLL-GATE as D-195 records, and in gen_params_a.py 205-207). No like-for-like current value, flags kept:
- roll_141 / roll_150: a D-195 steady roll rate with RLL2SRV_RMAX 150 at 1.455 / 1.47 kg; the current runs use RMAX 45 (roll_a1_peak 61.8 deg/s), so a replacement would need a SITL roll run with RMAX 150 and the D-191 gains at the present mass, or the records should simply be retired.
- elevon_peak: D-195 worst peak over its own transition runs (no wind, 4 m/s wind, forward CG, D-191 gains). Current D280_sims/d280_results.json has D280_T074 7.7 deg and D280_FWDCG_T074 9.5 deg (nominal, forward stop) and RQ4 17.9 / 18.6 deg (stress case), none with the D-195 case set; a replacement would be the same three transition runs (nominal, 4 m/s wind, forward stop) at the current gains and mass.

### Limits and results
Failing claims: none. Claims within 5 % of the limit: CL-A-STRUCT-MASS +2 % (reads the D-195 group list), CL-A-PROP-RPM +1 %, CL-A-CRUISE-NEED +4 %, CL-A-CRUISE-AVAIL +3 %, CL-A-STALL-PRED +1 % (17.88 vs 18), CL-A-YAW-MODEL +4 %, CL-A-TIPOVER +3 % (30.77), CL-A-VIB-GM +1 % (2.03, STALE), CL-A-VIB-GM-SHIFT +3 % (STALE), CL-A-MS-RIB 0.025 (2.5 %), CL-A-COST-TOTAL / BOX-FIT / ASSY-STEPS / ASSY-PARTS +0 %. Warnings: only the four non-numeric ones.
Still flagged "STALE since" (9): roll_141_degs, roll_150_degs, elevon_peak_deg (no reproducible run, see above); vib_inband_corners (upgraded-model count, needs the T-145D FE run); vib_fc_ms2, gm_nominal, gm_shifted, gm_shifted_up (T-145D owns); ms_bond_thin (FIN-005 / FIN-009 N1-N6 rows are a carried T-083 record, section 6 does not recompute them; re-running needs the T-083 strength scripts at the D-279 inputs as T-144 did for R1 / R2).
Caveat for T-145D: the full run's hover rpm schedule is 6,945 / 8,193 rpm at 1.9625 kg; the T145D FE run states its rpm_lo / rpm_lean were unchanged, so its rpm sweep and these rows use different schedules.

### D2 results (2026-12-06; r095 run 5,576 s wall, 432 tasks, 10 workers; raw: T145_data/t145d_095.json, t145d_old.json, run_all_t145d.txt; the full result file r095.json is in the scratch dir only)
Columns: stored (old inputs, p3 / t135_d30b / t135_gm_bw30, reproduced exactly by t145d_table.py old) and the current model at 0.95 m. The current-model-at-0.90-m column was NOT run (baseline stopped by the conductor): the 0.95 m change is the sum of the span effect (wing_g 320.04 -> 331.91 g, spar span) and the motor-mass effect (motor_g 104.34 -> 107.72 g, solid cups); they are NOT separated.

| quantity (element) | stored (old inputs) | current model 0.90 m | current model 0.95 m | worst case at 0.95 m (rpm) |
|---|---|---|---|---|
| vib_fc kd, 1 % | 11.39 | not run | 9.48 | D30b zeta 0.14 x1.0 fly, nominal/petg/rigid, 11,400 |
| vib_fc kd, 0.5 % | 20.06 | not run | 15.72 | same, 11,400 |
| vib_fc nom, 1 % | 12.11 | not run | 8.61 | same, 11,667 (added range; main sweep 6.76) |
| vib_fc nom, 0.5 % | 21.04 | not run | 13.84 | D30b zeta 0.14 x1.0 fly, lower/petg/rigid, 11,550 (added; main 10.30) |
| vib_fc hi, 1 % | 13.21 | not run | 13.12 | D30b zeta 0.07 x1.1 fly, nominal/6061/stiff pad, 6,000 (main; added 7.04) |
| vib_fc hi, 0.5 % | 25.26 | not run | 25.11 | same, 6,000 |
| gm_nominal (pit kd/nom/hi, rll ..., yaw ...) | 2.33 2.23 2.13 / 2.48 2.23 2.03 / 2.30 2.09 2.13 | not run | 2.37 2.26 2.16 / 2.37 2.16 2.03 / 2.37 2.16 2.19 | min 2.03 roll hi, D30 zeta 0.14 x0.9 fly, nominal/petg/soft pad, throttle 0.42 |
| gm_shifted (-20 %) | 4.39 3.48 2.56 / 3.65 2.68 2.06 / 2.19 2.30 2.33 | not run | 4.39 3.48 2.60 / 3.22 2.52 2.03 / 2.26 2.37 2.37 | min 2.03 roll hi, D30 zeta 0.07 x0.9 fly, lower/petg/soft pad, throttle 0.42 |
| gm_shifted_up (+20 %) | 2.64 2.64 3.22 / 2.52 2.44 2.41 / 2.09 2.37 2.41 | not run | 2.68 2.68 3.22 / 2.41 2.37 2.41 / 2.16 2.44 2.48 | min 2.16 yaw kd, D30 zeta 0.035 x0.9 fly, lower/al6061/pad nom, throttle 0.42 |
| bench band translations (rows x0.9 / x1.0 / x1.1) | 29.3 / 32.5 / 35.8 Hz (D30), 29.2 / 32.5 / 35.7 (D30b) | not run | identical labels: 29.3 / 32.5 / 35.8 and 29.2 / 32.5 / 35.7 Hz | these are the pad-trim rows (inputs of the model), not solved results |
| mount-type modes 10-60 Hz of the 288 bound cases | 10.09-52.29 Hz | not run | 10.08-52.25 Hz | (-0.1 %) |
| strongly coupled modes in the 95.6-325.2 Hz band (upgraded model) | 96.7-323.6 Hz; D-185 (a) fail in 140 of 288 cases | not run | 96.5-321.2 Hz; fail in 134 of 288 | |
| strong modes below / above the band (kd / nom / hi) | 91.4 / 94.4 / 95.6 below; 336.1 / 342.6 / 328.9 above | not run | 91.1 / 94.0 / 95.3 below; 336.7 / 340.2 / 328.2 above | |

Worst forward-stop value 7.5 (old 10.78). The worst vibration element moved by -0.6 % (25.26 -> 25.11), so the stored margins barely change; the bench band (29.3-32.5 Hz, x1.1 up to 35.8 Hz at zeta <= 0.07) still gives all 32 band rows below 30 m/s2 and gain margin >= 2.0 with the 0.95 m modes: the band holds, no re-trim.

PASS / FAIL (limits 30 m/s2, gain margin >= 2.0, nothing tuned): CL-A-VIB-FC 25.11 PASS (+16 %); CL-A-VIB-GM 2.03 PASS (+1 %, thin); CL-A-VIB-GM-SHIFT 2.03 PASS (+1 %, thin). run_all (T145_data/run_all_t145d.txt, run after the gen_params edit): exit 0, fails 0. Frequency claims: CL-A-VIB-LOW 54 Hz / HIGH 404 Hz and the 96.46 / 327.7 Hz limits were re-run by T-145E (structures_a.py, not by this run) and are unaffected. vib_inband_corners (3) NOT updated: the stored count is the T-085 count and my upgraded-model count with the same definition (strong mode in the band at the credible bound, nominal cell / 6061 hub / nominal pad) is 1 of 3 corners (hi only: 96.5, 99.9, 311.0 Hz; old p3 data give the same 1 of 3 with 96.8, 100.3, 313.4 Hz), so the definitions do not match; flag kept.

Rpm schedule check: the run's tasks carry mass 1.9305 kg (the FE basis; M0 + delta, unchanged by span), so rpm_lo / rpm_lean = 6,885 / 8,130 rpm and the strong-mode band 95.63-325.19 Hz. Current (structures_run.md, 1.9625 kg): 6,945 / 8,193 rpm, band 96.46-327.7 Hz (0.9 % / 0.8 % higher). Coverage: the forced-response sweep runs 6,000-11,415 rpm plus 11,400-11,667 rpm continuously (25 rpm grid), so it covers both current rpm and the maximum rpm (11,433 scheduled, 11,524 fallback, 11,667 limit) in full. Not at the current schedule: (a) the per-case hover 'window' value (used in the max with the sweep) is evaluated in the 6,885-8,130 rpm range, 60-63 rpm below the current edges; for the stored vector the max is set by the sweep (worst at 6,000 rpm), so the vector is unaffected unless a window peak lay in the 60 rpm sliver; (b) the in-band strong-mode classification used the band 95.63-325.19 Hz instead of 96.46-327.7 Hz; recomputing the count with the current band from the same mode lists gives the same result (hi corner only). Thrust-dependent forcing amplitude at 1.9625 vs 1.9305 kg (1.6 % mass) was not re-evaluated.
