# D286 side by side (T-207): mass 1.9788 kg vs D282 (SITL) / D279 (landing) at 1.9625 kg

Verdict column: against the limit stated in D282_sims/REPORT.md / D279_sims/REPORT.md; "info" = no pass line in those reports.

## Checks of the D282 report table

| Check | D282 | D286 | Limit | Verdict |
|---|---|---|---|---|
| Gain margin, min of 432 cases | 2.127 | 2.127 (2.12696, gm_d286.json; same grid value, grid step 1.55 %; 45,233 of 82,944 values one step higher, none lower) | >= 2.0 | PASS |
| Roll peak rate, deg/s | 61.6 | 61.8 | >= 44.8 | PASS |
| Roll 60 deg bank change, s | 1.47 | 1.47 | <= 1.7 | PASS |
| Pitch use, T074 / b / c and Z5 / Z5b, worst | 0.50 | 0.50 | <= 0.60 | PASS |
| Elevon peak, RQ4 / RQ4b, worst, deg | 18.6 | 18.8 | < 20 | PASS |
| Hover wind, 8 runs: worst lean, deg | 28.6 | 28.5 | - (D279 report: <= 40) | PASS |
| Hover wind: worst u max | 0.801 | 0.802 | info | info |
| Hover wind: time at u >= 0.85, worst, s | 0.0 | 0.0 | 0 (D282) / <= 0.5 (D279 limit) | PASS |
| Hover wind: time at cap, worst, s | 0.0 | 0.0 | 0 | PASS |
| Tip-over on landing (Z5, Z5b, Z5_lua) | none | [False, False, False] | none | PASS |

## Other D282 rows (informational / forward-CG rows carry no pass line)

| Run | metric | D282 | D286 |
|---|---|---|---|
| Z5 | pitch_use_15 | 0.450 | 0.460 |
| Z5 | elevon_max_deg | 6.900 | 6.900 |
| Z5 | t_elevon_sat_s | 0.000 | 0.000 |
| Z5 | t_to_1.3Vs_s | 10.000 | 10.100 |
| Z5 | u_max | 0.852 | 0.851 |
| Z5 | t_cap_run_s | 0.000 | 0.000 |
| Z5 | roll_max_abs_after_fwdone | 0.900 | 0.900 |
| Z5 | tipped_over | 0.000 | 0.000 |
| Z5b | pitch_use_15 | 0.470 | 0.450 |
| Z5b | elevon_max_deg | 7.200 | 6.800 |
| Z5b | t_elevon_sat_s | 0.000 | 0.000 |
| Z5b | t_to_1.3Vs_s | 10.200 | 10.000 |
| Z5b | u_max | 0.852 | 0.851 |
| Z5b | t_cap_run_s | 0.000 | 0.000 |
| Z5b | roll_max_abs_after_fwdone | 0.900 | 0.900 |
| Z5b | tipped_over | 0.000 | 0.000 |
| T074 | pitch_use_15 | 0.500 | 0.500 |
| T074 | elevon_max_deg | 7.500 | 7.500 |
| T074 | t_elevon_sat_s | 0.000 | 0.000 |
| T074 | t_to_1.3Vs_s | 10.400 | 10.400 |
| T074 | u_max | 0.807 | 0.807 |
| T074 | t_cap_run_s | 0.000 | 0.000 |
| T074 | roll_max_abs_after_fwdone | 0.800 | 0.800 |
| T074b | pitch_use_15 | 0.490 | 0.500 |
| T074b | elevon_max_deg | 7.500 | 7.500 |
| T074b | t_elevon_sat_s | 0.000 | 0.000 |
| T074b | t_to_1.3Vs_s | 10.500 | 10.500 |
| T074b | u_max | 0.807 | 0.807 |
| T074b | t_cap_run_s | 0.000 | 0.000 |
| T074b | roll_max_abs_after_fwdone | 0.800 | 0.800 |
| T074c | pitch_use_15 | 0.500 | 0.500 |
| T074c | elevon_max_deg | 7.600 | 7.600 |
| T074c | t_elevon_sat_s | 0.000 | 0.000 |
| T074c | t_to_1.3Vs_s | 10.500 | 10.500 |
| T074c | u_max | 0.807 | 0.807 |
| T074c | t_cap_run_s | 0.000 | 0.000 |
| T074c | roll_max_abs_after_fwdone | 0.800 | 0.800 |
| RQ4 | pitch_use_15 | 0.690 | 0.710 |
| RQ4 | elevon_max_deg | 18.600 | 18.800 |
| RQ4 | t_elevon_sat_s | 0.000 | 0.000 |
| RQ4 | t_to_1.3Vs_s | 10.400 | 10.400 |
| RQ4 | u_max | 0.807 | 0.807 |
| RQ4 | t_cap_run_s | 0.000 | 0.000 |
| RQ4 | roll_max_abs_after_fwdone | 39.800 | 39.900 |
| RQ4b | pitch_use_15 | 0.670 | 0.670 |
| RQ4b | elevon_max_deg | 17.900 | 18.100 |
| RQ4b | t_elevon_sat_s | 0.000 | 0.000 |
| RQ4b | t_to_1.3Vs_s | 10.400 | 10.600 |
| RQ4b | u_max | 0.807 | 0.807 |
| RQ4b | t_cap_run_s | 0.000 | 0.000 |
| RQ4b | roll_max_abs_after_fwdone | 39.800 | 39.800 |
| RQ5 | pitch_use_15 | 0.600 | 0.600 |
| RQ5 | elevon_max_deg | 14.200 | 14.200 |
| RQ5 | t_elevon_sat_s | 0.000 | 0.000 |
| RQ5 | t_to_1.3Vs_s | 10.600 | 10.600 |
| RQ5 | u_max | 0.807 | 0.807 |
| RQ5 | t_cap_run_s | 0.000 | 0.000 |
| RQ5 | roll_max_abs_after_fwdone | 19.100 | 19.000 |
| RQ5b | pitch_use_15 | 0.590 | 0.600 |
| RQ5b | elevon_max_deg | 14.200 | 14.100 |
| RQ5b | t_elevon_sat_s | 0.000 | 0.000 |
| RQ5b | t_to_1.3Vs_s | 10.600 | 10.700 |
| RQ5b | u_max | 0.807 | 0.807 |
| RQ5b | t_cap_run_s | 0.000 | 0.000 |
| RQ5b | roll_max_abs_after_fwdone | 19.000 | 19.000 |
| NP43_T074 | pitch_use_15 | 0.390 | 0.400 |
| NP43_T074 | elevon_max_deg | 5.900 | 6.000 |
| NP43_T074 | t_elevon_sat_s | 0.000 | 0.000 |
| NP43_T074 | t_to_1.3Vs_s | 10.600 | 10.600 |
| NP43_T074 | u_max | 0.805 | 0.805 |
| NP43_T074 | t_cap_run_s | 0.000 | 0.000 |
| NP43_T074 | roll_max_abs_after_fwdone | 0.800 | 0.800 |
| FWDCG_T074 | pitch_use_15 | 0.640 | 0.640 |
| FWDCG_T074 | elevon_max_deg | 9.600 | 9.700 |
| FWDCG_T074 | t_elevon_sat_s | 0.000 | 0.000 |
| FWDCG_T074 | t_to_1.3Vs_s | 10.200 | 10.300 |
| FWDCG_T074 | u_max | 0.810 | 0.811 |
| FWDCG_T074 | t_cap_run_s | 0.000 | 0.000 |
| FWDCG_T074 | roll_max_abs_after_fwdone | 0.600 | 0.800 |
| FWDCG_RQ4 | pitch_use_15 | 0.810 | 0.820 |
| FWDCG_RQ4 | elevon_max_deg | 20.000 | 20.000 |
| FWDCG_RQ4 | t_elevon_sat_s | 0.200 | 0.200 |
| FWDCG_RQ4 | t_to_1.3Vs_s | 10.400 | 10.300 |
| FWDCG_RQ4 | u_max | 0.810 | 0.811 |
| FWDCG_RQ4 | t_cap_run_s | 0.000 | 0.000 |
| FWDCG_RQ4 | roll_max_abs_after_fwdone | 39.500 | 39.900 |
| Z5_lua | pitch_use_15 | 0.450 | 0.450 |
| Z5_lua | elevon_max_deg | 6.800 | 6.800 |
| Z5_lua | t_elevon_sat_s | 0.000 | 0.000 |
| Z5_lua | t_to_1.3Vs_s | 8.400 | 8.400 |
| Z5_lua | u_max | 0.822 | 0.824 |
| Z5_lua | t_cap_run_s | 0.000 | 0.000 |
| Z5_lua | roll_max_abs_after_fwdone | 0.800 | 0.800 |
| Z5_lua | tipped_over | 0.000 | 0.000 |
| T074_lua | pitch_use_15 | 0.400 | 0.410 |
| T074_lua | elevon_max_deg | 6.000 | 6.200 |
| T074_lua | t_elevon_sat_s | 0.000 | 0.000 |
| T074_lua | t_to_1.3Vs_s | 8.700 | 8.700 |
| T074_lua | u_max | 0.905 | 0.905 |
| T074_lua | t_cap_run_s | 0.100 | 0.100 |
| T074_lua | roll_max_abs_after_fwdone | 0.800 | 0.800 |
| T074_lua_fresh | pitch_use_15 | 0.490 | 0.500 |
| T074_lua_fresh | elevon_max_deg | 7.300 | 7.500 |
| T074_lua_fresh | t_elevon_sat_s | 0.000 | 0.000 |
| T074_lua_fresh | t_to_1.3Vs_s | 10.400 | 10.400 |
| T074_lua_fresh | u_max | 0.808 | 0.808 |
| T074_lua_fresh | t_cap_run_s | 0.000 | 0.000 |
| T074_lua_fresh | roll_max_abs_after_fwdone | 0.800 | 0.800 |
| T074_lua_nobatt | pitch_use_15 | 0.490 | 0.500 |
| T074_lua_nobatt | elevon_max_deg | 7.500 | 7.600 |
| T074_lua_nobatt | t_elevon_sat_s | 0.000 | 0.000 |
| T074_lua_nobatt | t_to_1.3Vs_s | 10.500 | 10.500 |
| T074_lua_nobatt | u_max | 0.807 | 0.807 |
| T074_lua_nobatt | t_cap_run_s | 0.000 | 0.000 |
| T074_lua_nobatt | roll_max_abs_after_fwdone | 0.800 | 0.800 |

## Hover wind, per run (lean_max deg / u_max / t_ge85 s)

| run | D282 | D286 |
|---|---|---|
| h60 | 11.5 / 0.775 / 0.0 | 11.5 / 0.778 / 0.0 |
| h60s2 | 18.0 / 0.773 / 0.0 | 17.9 / 0.775 / 0.0 |
| h60s3 | 18.6 / 0.801 / 0.0 | 18.6 / 0.802 / 0.0 |
| h70 | 11.1 / 0.783 / 0.0 | 10.9 / 0.787 / 0.0 |
| h90 | 11.9 / 0.769 / 0.0 | 11.8 / 0.773 / 0.0 |
| h70s2 | 14.8 / 0.771 / 0.0 | 14.8 / 0.775 / 0.0 |
| h80 | 11.6 / 0.788 / 0.0 | 11.6 / 0.791 / 0.0 |
| belly5 | 28.6 / 0.767 / 0.0 | 28.5 / 0.77 / 0.0 |

## Landing (D279 table; worst over the 10 cases per corner). Limits: stroke <= 22 mm, n <= 12 g, tilt <= 3 deg, rib RF >= 1

| CG mm | Fp N | zeta | stroke mm D279 / D286 | n g D279 / D286 | tilt deg D279 / D286 | rib RF (landing_a) D279 / D286 | verdict D286 |
|---|---|---|---|---|---|---|---|
| 22.96 | 37.5 | 0.02 | 20.86 / 20.96 | 8.84 / 8.77 | 2.74 / 2.77 | 2.73 / 2.56 | PASS |
| 22.96 | 37.5 | 0.05 | 17.96 / 18.10 | 10.37 / 10.30 | 2.45 / 2.47 | 3.34 / 3.34 | PASS |
| 22.96 | 39.0 | 0.02 | 20.10 / 20.61 | 9.17 / 9.10 | 2.62 / 2.67 | 3.26 / 3.25 | PASS |
| 22.96 | 39.0 | 0.05 | 17.31 / 17.44 | 10.73 / 10.65 | 2.35 / 2.38 | 3.23 / 3.23 | PASS |
| 27.53 | 37.5 | 0.02 | 20.35 / 20.52 | 8.84 / 8.77 | 2.70 / 2.72 | 2.63 / 2.39 | PASS |
| 27.53 | 37.5 | 0.05 | 18.32 / 18.71 | 10.37 / 10.30 | 2.38 / 2.43 | 3.35 / 3.34 | PASS |
| 27.53 | 39.0 | 0.02 | 19.57 / 19.73 | 9.17 / 9.10 | 2.60 / 2.62 | 3.25 / 3.23 | PASS |
| 27.53 | 39.0 | 0.05 | 17.20 / 17.33 | 10.73 / 10.65 | 2.23 / 2.25 | 3.23 / 3.23 | PASS |

Claimed (flying CG 27.53, Fp 37.5, zeta 0.02): stroke D279 20.35 -> D286 20.52 mm vs 22 mm usable.

## Fin-rib rows R1 / R2 (x2.23, T-083 method; limit RF >= 1; stored claim basis = flying CG, all zeta)

| CG | zeta judged | D279 | D286 |
|---|---|---|---|
| fly | 0.02 | 1.090 | 1.096 |
| fly | 0.05 | 1.062 | 1.108 |
| fly | all (0.02/0.05/0.10) | 1.025 | 1.028 |
| fwd | 0.02 | 1.119 | 1.090 |
| fwd | 0.05 | 1.153 | 1.074 |
| fwd | all (0.02/0.05/0.10) | 1.043 | 1.060 |

## Cn_beta (latdir_a.py 18 27.53 0.3 mass; limit >= 0.03)

| | Cn_beta |
|---|---|
| D280/D281 (1.9625) | 0.18764 |
| D286 (1.9788) | 0.18762 |

## Run exit codes (non-zero listed first)

Non-zero: none
Count of exit-0 runs: 25 (expected 25 SITL)

| run | exit | wall s |
|---|---|---|
| D286_FWDCG_RQ4 | 0 | 142 |
| D286_FWDCG_T074 | 0 | 134 |
| D286_NP43_T074 | 0 | 134 |
| D286_RQ4 | 0 | 138 |
| D286_RQ4b | 0 | 138 |
| D286_RQ5 | 0 | 131 |
| D286_RQ5b | 0 | 130 |
| D286_T074 | 0 | 130 |
| D286_T074_lua | 0 | 130 |
| D286_T074_lua_fresh | 0 | 130 |
| D286_T074_lua_nobatt | 0 | 130 |
| D286_T074b | 0 | 130 |
| D286_T074c | 0 | 130 |
| D286_TU09_T074 | 0 | 140 |
| D286_Z5 | 0 | 290 |
| D286_Z5_lua | 0 | 298 |
| D286_Z5b | 0 | 294 |
| D286_belly5 | 0 | 117 |
| D286_h60 | 0 | 117 |
| D286_h60s2 | 0 | 117 |
| D286_h60s3 | 0 | 117 |
| D286_h70 | 0 | 117 |
| D286_h70s2 | 0 | 117 |
| D286_h80 | 0 | 117 |
| D286_h90 | 0 | 117 |
