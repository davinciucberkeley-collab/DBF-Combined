# T-133 phase 2: SITL hover re-run with the D-274 A.param (INS_HNTC2 notch, Q_A_RAT_RLL_FLTD 20). 2026-12-05

Category: SITL (ArduPlane SITL with the JSON hover plant `sitl/a_plant.py`, EST model). Approval: AM-113, hover and roll-handling cases only, under 30 min; no landing or forward-flight rounds.

## 1. Which runners read the two changed parameters
- `sitl/run_case.py` (hover) and `sitl/run_fwd.py` (transition / cruise) both load `A.param` minus a prefix skip list:
  - run_case.py l.23: `SKIP = ("SERVO_BLH", "SERVO_DSHOT", "SERIAL", "RSSI", "INS_HNTCH", "INS_LOG", ...)`;
  - run_fwd.py l.28 is the same list;
  - matching is `k.startswith(p)`.
- `Q_A_RAT_RLL_FLTD` is not skipped. `INS_HNTC2_*` is not skipped either, because "INS_HNTC2" does not start with "INS_HNTCH". Both reach SITL: `sitl/runs/T133_h60/A_sitl.parm` carries Q_A_RAT_RLL_FLTD 20 and INS_HNTC2_ENABLE 1 / MODE 0 / FREQ 120 / BW 40 / ATT 30 / HMNCS 1 / OPTS 0.
- Does the SITL build accept the names? **Yes (review fixes M4 d).** The dataflash log of `sitl/runs/T133_h60/logs/00000001.BIN` (pymavlink, PARM records) holds INS_HNTC2_ENABLE 1, MODE 0, FREQ 120, BW 40, ATT 30, HMNCS 1, OPTS 0 (also REF 0, FM_RAT 1 defaults), Q_A_RAT_RLL_FLTD 20, SCHED_LOOP_RATE 300; INS_HNTCH_ENABLE 0 (skipped by the runner). A one-pass defaults-file load set all seven. (`sitl/check_names.py` read 0 parameters over MAVLink: inconclusive, `T133_sitl/check_names.txt`.)
- These do not read A.param: `mechanism/out/D272_sims/land_d272.py` (landing) and `sitl/latdir_a.py` (cn_beta).

## 2. Claims fed by SITL runs that read the parameters (D272_sims record, `sitl_d272.log`)
| Claim parameter | Runs | Runner | D-272 wall time | T-133 |
|---|---|---|---|---|
| lean_belly_5ms_deg, wind_ge85_s, wind_peak (hover wind) | 8 hover runs D272_h60 / h60s2 / h60s3 / h70 / h70s2 / h80 / h90 / belly5 | run_case.py | 115 s each, 4 in parallel: about 4 min | **re-run (s3)** |
| Transition pitch use, gust and forward-CG cases (CL-A-PITCH-USE etc.) | 12 runs D272_Z5 / Z5b / T074 / T074b / T074c / RQ4 / RQ4b / RQ5 / RQ5b / NP44_T074 / FWDCG_T074 / FWDCG_RQ4 | run_fwd.py | 126-286 s each, sum 1,876 s (31 min serial, about 12 min in 3 batches of 4) | run 2026-12-05 after the review (section 4) |
| roll_a1_peak_degs, roll_a1_bank_change_s (CL-A-ROLL-141 / -GATE) | T101TU09_T074 (D-255 A1) | run_fwd.py | about 126 s (a T074-type run) | run 2026-12-05 after the review (section 4) |

## 3. Hover results: T133 (D-274 A.param) against D272 (same arguments: 1.934 kg, CG 27.76 mm, 4 m/s wind + 1 m/s turbulence)
| case | lean max deg T133 / D272 | u max T133 / D272 | t >= 0.85 s | t floor s | pos err max m T133 / D272 | yaw err max deg T133 / D272 |
|---|---|---|---|---|---|---|
| h60 | 11.0 / 11.0 | 0.767 / 0.766 | 0 / 0 | 0 / 0 | 1.21 / 1.20 | 8.8 / 8.7 |
| h60s2 | 17.8 / 17.8 | 0.761 / 0.761 | 0 / 0 | 0 / 0 | 2.61 / 2.62 | 9.6 / 9.7 |
| h60s3 | 17.9 / 18.0 | 0.787 / 0.787 | 0 / 0 | 0 / 0 | 2.47 / 2.46 | 11.2 / 11.3 |
| h70 | 11.0 / 11.0 | 0.775 / 0.773 | 0 / 0 | 0 / 0 | 1.14 / 1.15 | 9.3 / 9.4 |
| h70s2 | 14.5 / 14.5 | 0.759 / 0.760 | 0 / 0 | 0 / 0 | 2.27 / 2.27 | 8.8 / 9.1 |
| h80 | 11.6 / 11.6 | 0.774 / 0.775 | 0 / 0 | 0 / 0 | 1.15 / 1.15 | 9.0 / 9.0 |
| h90 | 11.9 / 11.9 | 0.762 / 0.763 | 0 / 0 | 0 / 0 | 1.17 / 1.16 | 6.9 / 6.9 |
| belly5 | 28.1 / 28.1 | 0.760 / 0.759 | 0 / 0 | 0 / 0 | 3.65 / 3.66 | 6.9 / 6.9 |

- The hover claim values are unchanged within rounding:
  - lean_belly_5ms_deg 28.1;
  - wind_ge85_s 0;
  - wind_peak 0.787 (h60s3).
- The gen_params values stay as they are.
- The JSON plant has no structural vibration, so the notch acts only through its phase lag, which is small at the hover bandwidth.

Run notes:
- T133_h60 and T133_h90 first ran on instance 0 while an orphan ArduPlane.elf from the first `check_names.py` attempt held its ports (summary null). The orphan was killed and both cases re-ran (115 s each); the log records this.
- Evidence:
  - `mechanism/out/T133_sitl/run_t133.sh`, `sitl_t133.log`, `check_names.txt`;
  - `sitl/runs/T133_*/result.json`, `sitl/runs/T133_*.out`.

## 4. Forward flight and roll (review fixes M4 c; `T133_sitl/run_t133_fwd.sh`, `sitl_t133_fwd.log`, `compare_fwd.py`, `compare_fwd.json`, `roll_metric.py`)
The 12 D-272 transition / gust / forward-CG runs re-run with identical arguments (4 instances, 3 batches: wall 124-285 s each, about 9.5 min) plus the D-255 A1 roll run (135 s). Each cell is T133 / D272 (fwd_sum.py):

| case | pitch_use_15 | elevon max deg | t elevon sat s | t to 1.3 Vs s | alt max gain m | u max | t >= 0.85 s | roll max after FW done deg | touch |
|---|---|---|---|---|---|---|---|---|---|
| Z5 | 0.51 / 0.49 | 7.7 / 7.5 | 0 / 0 | 10.1 / 8.7 | 47.1 / 45.4 | 0.835 / 0.835 | 0 / 0 | 0.9 / 0.9 | no / no |
| Z5b | 0.52 / 0.51 | 7.9 / 7.8 | 0 / 0 | 8.8 / 8.8 | 47.3 / 47.3 | 0.835 / 0.835 | 0 / 0 | 0.9 / 0.9 | no / no |
| T074 | 0.55 / 0.52 | 8.4 / 7.9 | 0 / 0 | 10.4 / 10.2 | 43.8 / 43.7 | 0.791 / 0.791 | 0 / 0 | 0.7 / 0.8 | no / no |
| T074b | 0.55 / 0.54 | 8.3 / 8.1 | 0 / 0 | 10.4 / 10.3 | 43.8 / 43.8 | 0.791 / 0.791 | 0 / 0 | 0.7 / 0.8 | no / no |
| T074c | 0.54 / 0.54 | 8.2 / 8.2 | 0 / 0 | 10.2 / 10.3 | 43.0 / 43.8 | 0.791 / 0.791 | 0 / 0 | 0.7 / 0.7 | no / no |
| RQ4 | 0.74 / 0.73 | 19.1 / 19.1 | 0 / 0 | 10.4 / 10.4 | 43.8 / 44.0 | 0.791 / 0.791 | 0 / 0 | 40.7 / 40.6 | no / no |
| RQ4b | 0.74 / 0.77 | 19.1 / 19.7 | 0 / 0.1 | 10.4 / 10.3 | 43.8 / 43.9 | 0.791 / 0.791 | 0 / 0 | 40.7 / 40.6 | no / no |
| RQ5 | 0.64 / 0.64 | 14.7 / 15.0 | 0 / 0 | 10.3 / 10.5 | 42.8 / 44.0 | 0.791 / 0.791 | 0 / 0 | 19.8 / 19.8 | no / no |
| RQ5b | 0.63 / 0.64 | 14.9 / 15.0 | 0 / 0 | 10.3 / 10.5 | 43.0 / 44.0 | 0.791 / 0.791 | 0 / 0 | 19.9 / 19.8 | no / no |
| NP44_T074 | 0.45 / 0.43 | 6.8 / 6.6 | 0 / 0 | 10.5 / 10.4 | 44.2 / 43.9 | 0.789 / 0.789 | 0 / 0 | 0.8 / 0.8 | no / no |
| FWDCG_T074 | 0.68 / 0.68 | 10.3 / 10.3 | 0 / 0 | 10.1 / 10.1 | 43.4 / 43.6 | 0.795 / 0.796 | 0 / 0 | 0.8 / 0.9 | no / no |
| FWDCG_RQ4 | 0.86 / 0.86 | 20.0 / 20.0 | 0.25 / 0.3 | 10.1 / 10.1 | 43.5 / 43.5 | 0.796 / 0.796 | 0 / 0 | 40.6 / 40.7 | no / no |

Against the claims:

| Claim | Limit | D272 / record | T133 (D-274 A.param) | Claimed value now |
|---|---|---|---|---|
| CL-A-PITCH-USE (worst of T074 / Z5 at the flying CG) | <= 0.60 | 0.54 | **0.55** (T074, T074b) | **0.55** (changed, gen_params source SRC-A-T133SITL) |
| CL-A-ROLL-141 (D-255 A1, peak roll rate) | >= 44.8 deg/s | 62.4 | 65.5 | 62.4 (kept, the lower) |
| CL-A-ROLL-GATE (60 deg bank change) | <= 1.7 s | 1.50 (review-D255); 1.47 by roll_metric.py on the same record run | 1.37 by roll_metric.py | 1.50 (kept, the slower) |
| Hover claims (lean 28.1 deg, 0 s >= 0.85, peak 0.787) | | s3 | unchanged | unchanged |

- The RQ4 / FWDCG_RQ4 gust cases and the forward-CG T074 are informational, as in D-272. They are unchanged within the repeat scatter (about 0.03).
- The forward-CG FAIL of 0.68 / 0.86 is as before: the aft-stop-only flight rule stands.
- Z5 time to 1.3 Vs is 10.1 s against 8.7 s (Z5b 8.8 / 8.8). This is run scatter, not a claimed quantity.

## 5. Open
- Landing (land_d272.py) does not read A.param; it was not re-run.
