# D282 sims: flight cases with the D-282 roll gains (T-152; AM-127, AM-130, AM-134)

Date: 2026-12-08. State: D-281 design, 1.9625 kg, flying CG 27.53 mm, NP 45.9 mm EST, span 0.95 m; INS_HNTCH_* loaded (NOTCH1=1); roll rate gains x 0.95 (Q_A_RAT_RLL_P 0.19, _I 0.2375, _D 0.00285). Nothing else changed from `../D281_sims/`. No limit changed, nothing tuned.

## Result

All 25 runs exit 0. Every limit is met; the values match D281 within run-to-run scatter.

| Check | D281 (old roll gains) | D282 | Limit | Source |
|---|---|---|---|---|
| Gain margin, minimum of 432 cases | 1.99988 | 2.127 | >= 2.0 | `../T151D_data/t151d_compare_full.txt`, `t152_rll095.json` |
| Roll: peak rate | 61.6 deg/s | 61.6 deg/s | >= 44.8 | `roll_metric_d282.txt` (output of `../T133_sitl/roll_metric.py` on `sitl/runs/D282_TU09_T074`, saved T-157; `sitl_d282_roll.log` holds only the exit line) |
| Roll: 60 deg bank change | 1.37 s | 1.47 s | <= 1.7 | same |
| Pitch use, T074 / b / c and Z5 / Z5b, worst | 0.51 | 0.50 | <= 0.60 | `side_by_side_d282.md` |
| Elevon peak, RQ4 / RQ4b, worst | 18.5 deg | 18.6 deg | < 20 | same |
| Hover wind, 8 runs: worst lean | 28.7 deg | 28.6 deg | - | `sitl/runs/D282_h*/result.json` (numbers; `sitl_d282_hover.log` is the run log) |
| Hover wind: time at u >= 0.85 | 0 s | 0 s | 0 s | same |
| Tip-over on landing (Z5, Z5b, Z5_lua) | none | none | none | `side_by_side_d282.md` |

## Runs

- `run_d282_roll.sh`: 1 run (roll case), gains passed as P: overrides (A.param still held the old gains then).
- `run_d282_hover.sh`: 8 hover wind runs, gains as P: overrides.
- `run_d282.sh`: 12 transition / pitch runs and 4 Lua spin-cap cases, gains from A.param (D-282 written).
- `collect_d282.py` -> `d282_results.json`, `side_by_side_d282.md`.

## Limits of this round

- Forward-CG rows carry no pass line and did not move: FWDCG_RQ4 pitch use 0.81, elevon 20.0 deg (0.82 / 20.0 in D281). The flying rule stays: pack at the 29 mm aft stop.
- The Lua hold-on-bad-reading test of D281 (`../D281_sims/REPORT.md`) was not repeated; its script and the battery path do not depend on the roll gains.
- The gain-margin model, pad stiffness and pad damping are EST until bench test TP-10b 7b.
- Cn_beta and landing (D280_sims, D279_sims) were not re-run: they do not use the roll rate gains.
