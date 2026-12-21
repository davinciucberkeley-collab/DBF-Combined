# D286 sims: the stored cases re-run at the D-286 predicted mass 1.978814 kg (T-207, 2026-12-09)

What changed: the mass only, 1.9625 -> 1.9788 kg (+0.83 %; D-286, T205_report.md); the inertia follows it (a_plant.py:87-89, I_cad x M / 1.71424), CG stays 27.53 / 22.96 mm. What did not: CAD, cad_mass.json, A.param, D-282 roll gains x 0.95, INS_HNTCH_* (NOTCH1=1), seeds, winds, cases, limits, NP 45.9 mm EST. Nothing tuned. Nothing committed, no --accept.

## Fails and thin margins (read first)
- No check fails. All 25 SITL runs exit 0 (80 landing runs, 2 demand, 6 path runs, latdir: exit 0).
- UNDER 5 % MARGIN: fin-rib R1 / R2 (CL-A-MS-RIB basis, flying CG, all zeta) RF 1.025 -> 1.028 vs 1.0: +2.8 % (the old +2.5 %; it did NOT fall, see note). Under 7 %: landing stroke 20.52 mm vs 22 (+6.7 %, was 7.5 %); RQ4 elevon peak 18.8 deg vs 20 (+6 %).
- Gain margin: minimum of the 432 tasks 2.127 vs >= 2.0, PASS (gm_d286.json, finished 2026-12-09 19:50, 8,798 s). Same grid value as the stored run; see "Gain margin" below. Thin (+6.3 %) and still on EST pad stiffness and damping (bench test TP-10b 7b).
- Information, no pass line (same as D282): FWDCG_RQ4 pitch use 0.81 -> 0.82 and elevon 20.0 deg at the stop with 0.2 s saturation (forward stop is not a flight configuration; rule stays: pack at the 29 mm aft stop); RQ5 / RQ5b 0.60 -> 0.60.

## Result (D282 SITL values and D279 landing values were at 1.9625 kg; full tables in `side_by_side_d286.md`, data `d286_results.json`)
| Check | D282 / D279 (1.9625 kg) | D286 (1.9788 kg) | Limit | Verdict |
|---|---|---|---|---|
| Gain margin, min of 432 | 2.127 | 2.127 | >= 2.0 | PASS |
| FC vibration, worst | 25.11 m/s2 | not re-run (mass independent, below) | <= 30 | unchanged by construction |
| Roll peak rate | 61.6 deg/s | 61.8 deg/s | >= 44.8 | PASS |
| Roll 60 deg bank change | 1.47 s | 1.47 s | <= 1.7 | PASS |
| Pitch use T074 / b / c, Z5 / Z5b, worst | 0.50 | 0.50 (Z5 0.46, Z5b 0.45, T074 0.50, T074b 0.50, T074c 0.50) | <= 0.60 | PASS |
| Elevon peak RQ4 / RQ4b worst | 18.6 deg | 18.8 deg | < 20 | PASS |
| Hover wind, 8 runs: worst lean | 28.6 deg | 28.5 deg (belly5) | D279 limit <= 40 (D282 table: none) | PASS |
| Hover: worst u max | 0.801 | 0.802 | info | - |
| Hover: time at u >= 0.85 / at cap | 0 s / 0 s | 0 s / 0 s | 0 s | PASS |
| Tip-over (Z5, Z5b, Z5_lua) | none | none | none | PASS |
| Lua cases (Z5_lua / T074_lua / _fresh / _nobatt) pitch use | 0.45 / 0.40 / 0.49 / 0.49 | 0.45 / 0.41 / 0.50 / 0.50 | <= 0.60 | PASS (T074_lua u max 0.905, 0.1 s at cap run, as before) |
| Landing stroke, flying CG, Fp 37.5 N, zeta 0.02 (claimed corner) | 20.35 mm | 20.52 mm | <= 22 | PASS (+6.7 %) |
| Landing, worst of the 8 corners: stroke / n / tilt | 20.86 mm / 10.73 g / 2.74 deg | 20.96 mm / 10.65 g / 2.77 deg | 22 / 12 / 3 | PASS all 8 |
| Landing rib RF (landing_a), worst corner | 2.63 | 2.39 (flying, Fp 37.5, zeta 0.02) | >= 1 | PASS (fell 9 %) |
| Fin-rib R1 / R2 x2.23, flying CG, all zeta (claim basis) | 1.025 | 1.028 | >= 1 | PASS, thin (+2.8 %) |
| same, zeta 0.02 / 0.05, flying | 1.090 / 1.062 | 1.096 / 1.108 | >= 1 | PASS |
| same, forward stop, all zeta / 0.02 / 0.05 | 1.043 / 1.119 / 1.153 | 1.060 / 1.090 / 1.074 | >= 1 | PASS |
| Cn_beta (latdir_a.py 18 27.53 0.3 1.9788) | 0.18764 | 0.18762 | >= 0.03 | PASS |
Note on the rib rows: the stored 1.025 -> 1.028 rose by 0.003 with more mass. The rows are the minimum of governing cases over a changed rigid-body demand (a heavier aircraft changes which case governs and the foot-force split, demand_d286_*.txt); I did not investigate further and did not tune: reported as computed. The R1 and R2 rows are equal in every case, as in D279. landing_path_a full run (the D279 "P9a / P9b" rows) was not run in D286.

## Gain margin (finished 2026-12-09 19:50)
Same script chain as the stored 2.127: `t152_gm_d286.py` = copy of T151D_data/t152_gm.py (roll gains x 0.95, 300-point grid, 432 tasks, 6 workers); `t151d_run_d286.py` = copy of t151d_run.py with only M_RPM = 1.9788 (GM inertia target I_cad x 1.9788 / 1.71424 and the rpm schedule). Modes and forced responses are read from the stored r_full.jsonl, exactly as the stored run did. Log `gm_d286.log`, result `gm_d286.json`; started 2026-12-09 17:24 PST, about 88 min (stored: 5,276 s). Read: `python -I read_gm_d286.py gm_d286.json` (the same helper on the stored r_rll095.json gives 2.12696, so the helper reproduces 2.127). Limit 2.0.
Result (`python -I read_gm_d286.py gm_d286.json`, 432 tasks): minimum 2.12696 at frequency scale 0.8 and 1.0 (roll axis, C1d D30 fly, lower / petg / soft pad, throttle 0.42), 2.15997 at scale 1.2 (yaw). Per axis at scale 1.0: roll 2.12696 (stored 2.12696), pitch 2.15997 (stored 2.12696), yaw 2.15997 (stored 2.15997). Value-by-value against the stored r_rll095.json (82,944 values): 45,233 are one grid step higher (+1.55 %), 37,711 identical, none lower. The scan is a 300-point grid with 1.55 % steps, so the expected +0.83 % shift from the larger inertia (I_cad x 1.9788 / 1.71424) shows as either no change or one step up. The refined figure 2.10 (four worst tasks, T151D_data/t152_rollgain_stdout.txt) was not re-run at 1.9788 kg. The `base` block of each task, including its labels mass_kg_rpm_basis 1.9625 and gm_M_PRED_M_BASIC, is copied unchanged from r_full.jsonl by design (t152_gm docstring) and is not a statement about this run; the mass used here is M_RPM = 1.9788 in t151d_run_d286.py line 21.

## Evidence for the checks that were re-run
- SITL (25 runs): logs `sitl_d286_roll.log`, `sitl_d286_hover.log`, `sitl_d286.log`; scripts `run_d286_roll.sh`, `run_d286_hover.sh`, `run_d286.sh` (D282 scripts with only mass and tags changed). Plant read-back: sitl/runs/D286_TU09_T074/case.plant.json mass 1.9788, Ixx 0.10687 (= 0.092582 x 1.9788 / 1.71424).
- Landing: `land_d286.py` (D279 copy, mass only) -> land_d286.json / land_d286.txt (80 runs). Rib rows: demand_d286.py + path_d286.py (copies, mass only; T-083 rows) -> strength_d286_*.json, path_d286_*.txt. Parts: rigid-body landing_a.simulate and the T-083 hand-calculation rows; there was no FEA in either the D279 or this round.
- Hand check of three table values against raw files: belly5 lean 28.5 (sitl/runs/D286_belly5/result.json summary), landing flying-corner stroke 20.52 (max over the 10 cases in land_d286.json 20.519; land_d286.txt line 5), fin-rib fly all-zeta 1.028 (strength_d286_fly_z002005010.json R1 1.0290 / R2 1.0281), roll 61.8 / 1.47 s (roll_metric_d286.txt).

## Not re-run, and why
- Gain margin: re-run finished, 2.127 vs 2.0 (above). Refined scan re-run 2026-12-09 22:10 to 22:18 PST (AM-240, T-210): `python -I t152_rollgain_d286.py gm_d286.jsonl 4 t152_rollgain_d286.json` (copy of T151D_data/t152_rollgain.py, the only change is the import of t151d_run_d286, M_RPM 1.9788; env A_SPAN=0.95 A_FC_SOFT=0 T135_BW=30, one BLAS thread). Same four worst roll tasks as the 1.9625 kg run (C1d D30 fly, lower / petg, four pad rows, modulus hi). Minimum over the four tasks, roll gain x 0.95 (D-282): roll 2.1188, pitch 2.6674, yaw 2.1783, against >= 2.0 (was roll 2.1025, pitch 2.6449, yaw 2.1600 at 1.9625 kg, T151D_data/t152_rollgain_stdout.txt). Roll is +0.78 %, pitch and yaw +0.85 %; the mass ratio 1.9788 / 1.9625 is +0.83 % (the gain margin is not derived to scale with it; the rpm schedule also moves with mass). At the old roll gains (x 1.00): 2.0138 (was 1.9968). Other gain rows: x 0.97 2.0752, x 0.92 2.1884. The refined scan covers these four tasks only; the other 428 tasks have the grid value only. Pad stiffness and damping stay EST (TP-10b 7b). Output: t152_rollgain_d286_stdout.txt, t152_rollgain_d286.json.
- FC vibration 25.11 m/s2: the forced-response sweep (6,000-11,667 rpm) does not use the aircraft mass (T151D_report.md section 1: unchanged between 1.9305 and 1.9625 kg, same worst case); the mass only moves the rpm band edges and the hover window (T151D: the 1.9625 change left every vib_fc value identical). Not re-run, mass independent by that evidence; the new gm run recomputes only the gain margins.
- Vibration grid / FE modal runs, bond rows (ms_bond_thin), landing_path_a full run: no aircraft-mass input beyond what is re-run; the FE lumps come from CAD part masses.
- Cn_beta of D280: re-run through latdir (it moved 0.00002).
- Lua hold-on-bad-reading test (D281 holdtest3): reads battery voltage only; its sim ran at 1.9625 kg but the branch logic does not use the mass; the four Lua spin-cap cases above were re-run at the new mass. The poll limit stays (cannot tell a hold from a schedule value of 1.0; a wrong reading inside 12-17.2 V is undetected).
- Sensitivity table (mass +3 % / thrust -3 %), stall and cruise chain claims: chain claims, not sims (T205_report.md).
- Not done on purpose: refresh.py --accept, claims / params / proof chain edits (this round feeds nothing into the chain; the chain texts that say "sims at 1.9625 kg" now have this D286 record to point to), film, hangar, commit.
- Labels: NP 45.9 mm EST, pad plateau / zeta, foam, gain-margin model pad stiffness are EST (unchanged). Runner note: the SITL venv has no numpy; the scripts use the scratchpad npdir junction (as D279 / D282), so they only run on this machine with that folder.
