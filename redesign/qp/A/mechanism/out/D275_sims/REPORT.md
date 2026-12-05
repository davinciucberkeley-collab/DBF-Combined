# D275-SITL / landing round (T-136, 2026-12-05; AM-115)

Approved by Dillon (AM-115): one sim round, landing + SITL re-run at D-275. No input, parameter, limit, model, A.param, a_plant.py, a_aero.py, run_fwd.py or run_case.py edited; nothing tuned to pass. Nothing committed. State: all stages DONE.

## 1. Inputs
Mass 1.949 kg (CL-A-MASS-PRED 1.94896, proofs/out/graph.json), flying CG 26.87 mm (CL-A-CG-TRIM-AFT 26.865), forward-stop CG 22.26 mm (CL-A-CG-TRIM-FWD 22.265 = sitl/cad_mass.json cg_x), NP 0.0470 m EST (NP 44 mm variant also run). A.param as it stands. Control set, arguments and tags as D272_sims/run_d272.sh with tags D275_*, only M / CG / CGF changed. Landing: land_d275.py = land_d272.py with mass 1.949, CGs 22.26 / 26.87, part table cad_part_table_d275.json rebuilt from the current CAD (LAND_PART_TABLE=<path> python -I structures/landing_mass_cad.py --build --mass 1.949; landing_mass_cad.txt: basic mass 1702.09 g, CAD CG 22.26 mm, inertia ratio 1.0).

## 2. Was A.param loaded? (dataflash PARM records of D275_h60, sitl/runs/D275_h60/logs/00000001.BIN, pymavlink)
- Q_M_SPIN_MIN 0.23: LOADED (PARM 0.23). Also Q_A_RAT_RLL_FLTD 20, INS_HNTC2_ENABLE 1 / FREQ 120 / BW 40 / ATT 30, SCHED_LOOP_RATE 300. Both runners load A.param minus a skip list (T133_sitl.md s1); sitl/runs/D275_T074/A_sitl.parm carries Q_M_SPIN_MIN 0.23 and INS_HNTC2_*.
- INS_HNTCH_BW 30: NOT LOADED, as in every earlier SITL round including T-133. The runner skip list holds the prefix "INS_HNTCH", so the throttle-tracking notch bank is absent (INS_HNTCH_ENABLE reads 0, no INS_HNTCH_BW record). T-133 did the same (T133_sitl.md s1). Runner not changed (not permitted). The JSON plant has no structural vibration, so the notch matters in SITL only by phase lag; the INS_HNTCH_BW 30 effect is carried by the gain-margin model (sitl/fu_cage.py), not by these runs.
- land_d275.py and latdir_a.py do not read A.param.

## 3. Landing (land_d275.txt, land_d275.json; 80 runs). Limits: stroke <= 20 mm, n <= 12 g, tilt <= 3 deg, rib RF >= 1. Old = D272_sims/land_d272.txt
| CG mm | Fp N | zeta | stroke mm new (old) | n g new (old) | tilt deg new (old) | verdict |
|---|---|---|---|---|---|---|
| 26.87 flying (27.76) | 37.5 | 0.02 | **20.08** (19.96) | 8.90 (8.96) | 2.76 (2.68) | **FAIL, 0.08 mm over** |
| 26.87 | 37.5 | 0.05 | 17.67 (17.52) | 10.43 (10.50) | 2.29 (2.28) | PASS |
| 26.87 | 39.0 | 0.02 | 19.36 (19.19) | 9.23 (9.30) | 2.58 (2.56) | PASS |
| 26.87 | 39.0 | 0.05 | 17.03 (16.89) | 10.79 (10.87) | 2.21 (2.22) | PASS |
| 22.26 fwd stop (23.12) | 37.5 | 0.02 | **20.14** (20.07) | 8.90 (8.96) | 2.78 (2.75) | FAIL (not a flight configuration) |
| 22.26 | 37.5 | 0.05 | 17.79 (17.97) | 10.43 (10.50) | 2.37 (2.36) | PASS |
| 22.26 | 39.0 | 0.02 | 19.51 (19.34) | 9.23 (9.30) | 2.54 (2.54) | PASS |
| 22.26 | 39.0 | 0.05 | 17.48 (17.74) | 10.79 (10.87) | 2.28 (2.28) | PASS |
Claimed (flying-CG worst corner): 20.08 mm vs 20 mm = FAIL (CL-A-LANDING-STROKE). Rib RF 2.37-3.35 (>= 1). Rigid-body model, foam plateau and zeta unmeasured (TP-3), EST.

## 4. Transition / cruise (d275_results.json, table.txt; one sample per run). Limits: pitch use <= 0.60 (plain cases); gust cases: elevon below the 20 deg stop, saturation <= 1 s
| Case | pitch use new (D272 / T133) | elevon max deg | sat s | t 1.3Vs s | u max | verdict |
|---|---|---|---|---|---|---|
| T074 / b / c | 0.57 / 0.57 / 0.57 (0.52 / 0.54 / 0.54; 0.55 / 0.55 / 0.54) | 8.6 / 8.6 / 8.7 | 0 | 10.3 | 0.808 | PASS (margin 0.03, one noise band) |
| Z5 / Z5b | 0.51 / 0.53 (0.49 / 0.51; 0.51 / 0.52) | 7.8 / 8.1 | 0 | 8.8 / 8.7 | 0.853 | PASS; u max 0.853 gives 0.15 / 0.10 s at or above 0.85 (D272 0.835, 0 s): reported, not a claimed quantity, under the 0.5 s limit |
| RQ5 / b | 0.67 / 0.68 (0.64) | 15.3 / 15.5 | 0 | 10.4 / 10.5 | 0.808 | PASS |
| RQ4 / b | 0.77 / 0.78 (0.73 / 0.77) | 19.7 / 19.6 | 0.1 / 0.05 | 10.3 / 10.4 | 0.808 | PASS (thin, 0.3 deg under the stop) |
| NP44_T074 | 0.46 (0.43) | 7.0 | 0 | 10.4 | 0.806 | PASS |
| FWDCG_T074 (22.26) | **0.72** (0.68) | 10.9 | 0 | 10.2 | 0.813 | FAIL 0.72 > 0.60, informational |
| FWDCG_RQ4 (22.26) | **0.87** (0.86) | **20.0 (stop)** | 0.5 | 10.2 | 0.813 | FAIL at the stop, informational |
No touch in flight, no tip-over (Z5), QLAND sink 0.30 / 0.31 m/s (limit 1.2), cap run 0 s. Claimed worst pitch use 0.57 (was 0.55).

## 5. Hover wind (hover_d275_wsum.txt). Limits: lean <= 40 deg, time >= 0.85 <= 0.5 s, cap 0 s
| Case | lean deg new (D272) | u max new (D272) | t >= 0.85 s | t floor s | verdict |
|---|---|---|---|---|---|
| h60 | 11.2 (11.0) | 0.769 (0.766) | 0 | 0 | PASS |
| h60s2 | 17.7 (17.8) | 0.764 (0.761) | 0 | 0 | PASS |
| h60s3 | 18.1 (18.0) | 0.792 (0.787) | 0 | 0 | PASS |
| h70 | 11.0 (11.0) | 0.774 (0.773) | 0 | 0 | PASS |
| h70s2 | 14.5 (14.5) | 0.763 (0.760) | 0 | 0 | PASS |
| h80 | 11.7 (11.6) | 0.778 (0.775) | 0 | 0 | PASS |
| h90 | 11.9 (11.9) | 0.767 (0.763) | 0 | 0 | PASS |
| belly5 | 28.1 (28.1) | 0.761 (0.759) | 0 | 0 | PASS |
Claimed: lean_belly_5ms_deg 28.1, wind_ge85_s 0, wind_peak 0.792 (was 0.787; reported, not a limit).

## 6. Roll (roll_d275.txt via T133_sitl/roll_metric.py). Limits: peak >= 44.8 deg/s, 60 deg change <= 1.7 s
| Run | peak deg/s | 60 deg change s | verdict |
|---|---|---|---|
| D275_TU09_T074 (1.949 kg, CG 26.87, current A.param) | 65.4 | 1.37 | PASS / PASS |
| D275_TU09_T074rec (arguments identical to T133_TU09_T074: 1.881 kg, CG 23.49) | 65.5 | 1.32 | PASS / PASS |
| T133_TU09_T074 (record) | 65.5 | 1.37 | |
| T101TU09_T074 (D-255 record) | 62.4 | 1.47 (review-D255 reading 1.50) | |
Claimed 62.4 deg/s and 1.50 s (the lower / slower records, T-133 policy) kept; gen_params roll entries untouched.

## 7. Directional stability (latdir_d275.txt; latdir_a.py 18 26.87 0.3 1.949, system python)
Cn_beta 0.2043 (model 0.2296, propeller -0.0253) vs 0.2032 at D-272; limit >= 0.03: PASS. Spiral root +0.2568 1/s (doubling 2.70 s; D-272 2.7 s); Dutch roll wn 9.19 rad/s, zeta 0.149 (D-272 9.21, 0.150).

## 8. Edits
gen_params_a.py: landing_stroke_mm 20.08, pitch_use_15_worst 0.57, lean_belly_5ms_deg 28.1, wind_ge85_s 0, cn_beta 0.204, wind_peak 0.792, all cited to SRC-A-D275SIMS (added in claims_a0_base.py), "STALE since T-135" prefixes replaced, older text kept as "Before:". how / equation strings updated in claims_a1_flight.py (WIND-LEAN, WIND-OUTPUT, CNBETA, PITCH-USE, ROLL-141, ROLL-GATE) and claims_a2_struct.py (LANDING-STROKE). CHANGE-LOG.md row appended.

## 9. Proof chain (gen_params_a.py exit 0; run_all.py exit 1, "FAILED")
Claims failing: **CL-A-STALL-PRED 18.06 m/s vs <= 18** (known) and **CL-A-LANDING-STROKE 20.08 mm vs <= 20** (new, from this round). Strict errors, full list: A-P6 CL-A-STALL UNVERIFIED; A-P13 CL-A-FLUTTER-ELEVON-NOM UNVERIFIED; CL-A-STALL-PRED FAILS (-0.4 %); CL-A-LANDING-STROKE FAILS (-0.4 %). Status: UNVERIFIED 265, PROPOSED 20, CHECKED 315, VERIFIED 0. Four warnings (HORN-RIB-COUPON, HORN-STALL-STEP, ELEVON-TORSION-COUPON, HORN-STALL-BENCH: non-numeric value). The two UNVERIFIED strict errors are not caused by this round's edits (not investigated). Nothing fixed, as instructed.

## Commands and not run
landing_mass_cad.py --build (exit 0), land_d275.py (exit 0), run_d275.sh (20 runs exit 0), run_d275_roll.sh (2 runs exit 0), collect_d275.py, latdir, ledger_audit (0 errors). Model version: tree at HEAD e9dc5593 plus uncommitted edits; ArduPlane.elf not re-hashed. Not run: tools/refresh.py, 3-D gates, film, Explorer replays.

## Review corrections (T-136 review, REVIEW.md, 2026-12-05)
- **A-P13 strict error.** Any text above saying the two UNVERIFIED strict errors are not caused by this round is wrong for A-P13: a requirement fails when any claim verifying it fails (`proofs/build_graph.py` l.293-300), and CL-A-LANDING-STROKE verifies A-P13. The line prints the first reason listed (CL-A-FLUTTER-ELEVON-NOM UNVERIFIED), whose value is unchanged. A-P13 failing is a consequence of the landing failure; A-P6 is as before.
- **SITL skip list.** INS_HNTCH is skipped by `sitl/run_fwd.py` l.28 and `sitl/run_case.py` l.23 (those lists hold the full skip set; the reviewer found no other control-law parameter in them). Loading of Q_M_SPIN_MIN, Q_A_RAT_RLL_FLTD and INS_HNTC2_* was checked by the skip logic and the D275_h60 PARM read-back.
- **Roll gust runs.** D275_TU09_T074 / T074rec gave pitch use 0.78 and 0.85 with 0.1 s elevon saturation and a 19.8 deg peak on the control run; not a claimed quantity (the pitch-use claim is over the transition runs), recorded here for completeness.
- **Landing CG.** The 28.44 mm 'CG at 1.949 kg' printed by landing_mass_cad.py is not the CG used in the drop; `landing_a.py` l.89 uses the CAD CG plus the pack shift (26.87 mm flying).
