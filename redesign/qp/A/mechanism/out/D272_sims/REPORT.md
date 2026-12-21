# D272-SITL: SITL flight / hover / landing round on the D-272 geometry (2026-12-03)

Approved by Dillon (docs/spec-amendments.md AM-110 "Also the flight sims"). No CAD, claims, A.param, a_plant.py, a_aero.py, run_fwd.py or limit edited. Nothing committed.

## Inputs
Mass 1.934 kg (CL-A-MASS-PRED), flying CG 27.76 mm aft of LE (pack at the 29 mm aft stop), forward CG 23.12 mm (cad_mass.json cg_x), NP 0.0470 m (A_NP_X; NP 44 mm variant also run). Controls: PTCH2SRV_RMAX_UP 26, PTCH2SRV_TCONST 0.8, PTCH2SRV_RLL 0.6, RLL2SRV_TCONST 0.9, RLL2SRV_RMAX 45, Q_TAILSIT_RAT_FW 10, AIRSPEED_CRUISE 18, fw_hold 1.0, TECS_SPDWEIGHT 0.5. Scripts: run_d272.sh, collect_d272.py, land_d272.py. NP 51 variants not run (optional).
Model version: git HEAD 71d05f14 plus the uncommitted tree (about 400 modified files; sitl/cad_mass.json regenerated). ArduPlane.elf not re-hashed.

## Commands, exit codes, wall times (all exit 0)
| Command | Exit | Wall |
|---|---|---|
| run_d272.sh batch 1 (Z5, T074, RQ4, RQ5; 4 instances) | 0 each | 284 / 126 / 134 / 126 s |
| batch 2 (T074b, T074c, RQ4b, RQ5b) | 0 each | 126 / 126 / 134 / 126 s |
| batch 3 (Z5b, NP44_T074, FWDCG_T074, FWDCG_RQ4) | 0 each | 286 / 126 / 126 / 134 s |
| hover batches (h60, h60s2, h60s3, h70, h90, h70s2, h80, belly5; run_case.py) | 0 each | 115 s each |
| latdir_a.py 18 27.76 0.3 1.934, system python (the in-script latdir line failed: venv python has no numpy and the log path broke after cd; same cause as T109 exit 1) | 0 | under 1 s |
| landing_mass_cad.py --build --mass 1.934 | 0 | 23 s |
| land_d272.py land_d272.json 12 (80 landing runs) | 0 | 105 s |
| collect_d272.py D272_ (venv python) | 0 | 4 s |
| export_flight.py D272_T074 D272_Z5 D272_RQ4 | 0 | 1 s |
| export_linkage.py (linkage.json was stale: 4 mismatches before, 0 after) | 0 | 28 s |
| verify_exports.py | 0 | 41 files, 207 comparisons, 0 mismatches |
| refresh.py --accept sims | 0 | 1 s |
| refresh.py --only replays | 0 | 18 s |
refresh --check afterwards no longer lists sims or replays.

## Transition / cruise cases
Limits: pitch use <= 0.60 of 15 deg for plain cases (T074, Z5); gust cases (RQ4, RQ5): elevon below the 20 deg stop, saturation <= 1 s; 1.3 Vs within 15 s; no tip-over.
| Case | pitch use | elevon max deg | sat s | t 1.3Vs s | peak alt m | T115 | T109F |
|---|---|---|---|---|---|---|---|
| T074 / b / c | 0.52 / 0.54 / 0.54 | 7.9 / 8.1 / 8.2 | 0 | 10.2-10.3 | 94.8-95.0 | 0.54 / 0.54 / 0.53 | 0.58 / 0.58 / 0.61 |
| Z5 / Z5b | 0.49 / 0.51 | 7.5 / 7.8 | 0 | 8.7 / 8.8 | 96.6 / 98.4 | 0.52 / 0.51 | 0.55 / 0.54 |
| RQ5 / b | 0.64 / 0.64 | 15.0 | 0 | 10.5 | 95.0 | 0.63 | 0.66 / 0.67 |
| RQ4 / b | 0.73 / 0.77 | 19.1 / 19.7 | 0 / 0.1 | 10.3-10.4 | 94.9-95.1 | 0.72 / 0.72 | 0.76 / 0.76 |
| NP44_T074 | 0.43 | 6.6 | 0 | 10.4 | 95.2 | - | 0.48 |
| FWDCG_T074 (CG 23.12) | **0.68** | 10.3 | 0 | 10.1 | 94.5 | - | - |
| FWDCG_RQ4 (CG 23.12) | **0.86** | **20.0 (stop)** | 0.3 | 10.1 | 94.4 | - | - |

All: u_max 0.79-0.84 (line 0.85, 0 s at or above), cap run 0 s, no touch in flight, no tip-over, QLAND sink 0.30 / 0.31 m/s (limit 1.2), peak altitude < 110 m, climb 45-47 m.
- Flying CG 27.76: T074 and Z5 PASS 0.60, slightly better than T115 and T109.
- RQ4 / RQ5 exceed 0.60 but are held to the stop line (AR-019): RQ4 peaks 19.1-19.7 deg vs the 20 deg stop, 0-0.1 s saturation (thin, same as T115 / T109).
- FAIL (forward CG, informational): CG 23.12 gives T074 pitch use 0.68 and RQ4 at the 20 deg stop (0.3 s). Not fixed.
- One sample per case; scatter 0.01-0.03.

## Hover wind (4 m/s + 1 m/s turbulence, arm 1.2, cant 17; hover_d272_wsum.txt)
| Case | lean max deg | u max | t >= 0.85 s | T109F lean / u max |
|---|---|---|---|---|
| h60 | 11.0 | 0.766 | 0 | 10.9 / 0.764 |
| h60s2 | 17.8 | 0.761 | 0 | 17.8 / 0.758 |
| h60s3 | 18.0 | 0.787 | 0 | 17.8 / 0.782 |
| h70 | 11.0 | 0.773 | 0 | 11.1 / 0.772 |
| h70s2 | 14.5 | 0.760 | 0 | 14.5 / 0.756 |
| h80 | 11.6 | 0.775 | 0 | 11.7 / 0.771 |
| h90 | 11.9 | 0.763 | 0 | 12.0 / 0.760 |
| belly5 (5 m/s) | 28.1 | 0.759 | 0 | 28.2 / 0.756 |

All PASS; essentially unchanged from T-109.

## Directional stability (latdir_d272.txt, V 18, CG 27.76)
Spiral root +0.254 1/s (doubling 2.7 s), Dutch roll wn 9.21 rad/s, zeta 0.150; Cn_beta line at the file head. The T109 run had exited 1, so no comparison.

## Landing dynamics (land_d272.txt; 10 AR-014 cases per corner, 1.934 kg, rib 25x23)
Limits: stroke <= 20 mm, n <= 12 g, tilt <= 3 deg, rib RF >= 1.
| CG mm | Fp N | zeta | stroke mm | n g | tilt deg | rib RF | verdict | T109 stroke (22.73 / 26.87) |
|---|---|---|---|---|---|---|---|---|
| 23.12 | 37.5 | 0.02 | **20.07** | 8.96 | 2.75 | 3.28 | **FAIL (0.07 mm)** | 19.90 / 19.77 |
| 23.12 | 37.5 | 0.05 | 17.97 | 10.50 | 2.36 | 3.35 | PASS | 17.55 / 17.36 |
| 23.12 | 39.0 | 0.02 | 19.34 | 9.30 | 2.54 | 3.22 | PASS | 19.14 / 19.01 |
| 23.12 | 39.0 | 0.05 | 17.74 | 10.87 | 2.28 | 3.24 | PASS | 17.25 / 16.74 |
| 27.76 | 37.5 | 0.02 | 19.96 | 8.96 | 2.68 | 3.26 | PASS (0.04 mm margin) | 19.77 |
| 27.76 | 37.5 | 0.05 | 17.52 | 10.50 | 2.28 | 3.35 | PASS | 17.36 |
| 27.76 | 39.0 | 0.02 | 19.19 | 9.30 | 2.56 | 3.20 | PASS | 19.01 |
| 27.76 | 39.0 | 0.05 | 16.89 | 10.87 | 2.22 | 3.24 | PASS | 16.74 |

At the flying CG all corners pass, with 0.04 mm margin at Fp 37.5 / zeta 0.02; the forward-CG corner fails. The landing mass model places its own CG at 29.51 mm; the dynamics CG is cad_mass.json cg_x plus the shift (method as land_t109.py).

## Explorer replays
- flight_D272_T074 / Z5 / RQ4 exported; make_replays_view.py lists D272 first and as default; T109W10 relabelled record. linkage.json regenerated.
- NOT done: landing replays. run_landing_traces.py hard-codes 1.881 kg and the T097 table, and verify_exports.py checks every landing_*.json against T098 rows, so overwriting would break it. Replay landing files stay on the T-098 basis. Decision needed whether to parametrise both scripts.

## Limits
One sample per case; plant aero, elevon effectiveness, motor lag, foam plateau and pad mu EST; landing rigid-body only.
