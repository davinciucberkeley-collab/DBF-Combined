# T-151D: vibration / gain margin at 1.9625 kg, in-band corners, bond margin (2026-12-08)

All files in `T151D_data/`. Nothing in T145_data, gen_params_a.py, claims, t115_lib.py or any limit was edited.

## 1. FC vibration and gain margin at 1.9625 kg
Method: `t151d_run.py` (copy of T145_data/t145d_run.py), 153 of the 432 tasks (`t151d_subset.py` -> `t151d_subset.json`), 6 workers, A_SPAN 0.95, A_FC_SOFT 0, T135_BW 30, 3,141 s, 153 results (`run_sub.log`, `r_sub.json`). Aggregation = T-145D's `t145d_table.py` (copy `t151d_table.py`) -> `t151d_sub.json`; side by side with the stored T-145D vectors in `t151d_compare.txt`.
Subset rule (`t151d_subset.py`): for each of the 33 stored worst cases (27 GM minima from t145d_095.json plus the 6 vib_fc worst cases), (a) that candidate name x that FE group x all 3 kinds, (b) all 6 candidate names x that group x that kind. It contains every case that set a stored worst value. NOT run: the other 279 tasks. The per-task T-145D results (r095.json) are not in the repo, so I cannot show that a non-subset task stays above the new minima.

How mass enters (read from T115_data/t115_lib.py, t089_gm.py, t091_lib.py):
- FE lumps: from the CAD parts at the current model; mass does not enter via M0. T-145D `mass` field = M0 1.922 + (m_fe - base_I mass) = 1.9305; this is only used by `rpms()`.
- (1) rpm schedule / band: `rpms(mass)` gives rpm_lo, rpm_lean, band_lo/hi, the hover window of forced(), and the D-185 band count. Override in my runner: `X.rpms = lambda m: orig(1.9625)`. Result 6,945.2 / 8,193.5 rpm, band 96.46-327.74 Hz (was 6,885.1 / 8,129.7, 95.63-325.19). The `mass` field in the output still prints 1.9305 (it is not used further); `base['mass_kg_rpm_basis']`=1.9625 is recorded.
- (2) Gain-margin inertia target: `gm_node` uses I_t = I_cad (cad_mass.json, current) x GM.M_PRED / GM.M_BASIC, and the library constant in t089_gm.py is 1.8796 / 1.63298 (stale, T-084 mass; ratio 1.151). Override in my runner: GM.M_PRED, GM.M_BASIC = 1.9625, 1.71424 (cad_mass.json mass_basic_kg; ratio 1.145). This is what changed the gain margins. The forced-response sweep (6,000-11,415 plus 11,400-11,667 rpm, 25 rpm grid) does not depend on mass (thrust_static(rpm), UUN), and the window range is a subset of the sweep, so vib_fc cannot change with mass: confirmed.
- No control run with the old constants on the same subset (T151D_OLD=1 switch exists in the runner, not run); the attribution of the GM change to (2) is from reading the code, since rpm does not enter gm_node.

Old (T-145D, 1.9305 kg, full 432) vs new (1.9625 kg, subset), limits vib 30 m/s2, GM >= 2.0:

| quantity | old | new | limit | verdict |
|---|---|---|---|---|
| vib_fc kd 1 % / 0.5 % | 9.48 / 15.72 | 9.48 / 15.72 | 30 | PASS |
| vib_fc nom 1 % / 0.5 % | 8.61 / 13.84 | 8.61 / 13.84 | 30 | PASS |
| vib_fc hi 1 % / 0.5 % | 13.12 / 25.11 | 13.12 / 25.11 | 30 | PASS (25.11, same case: D30b zeta 0.07 x1.1 fly, nominal/6061/stiff pad, 6,000 rpm) |
| gm_nominal min | 2.03 | **1.9999** (1.99988) | 2.0 | **FAIL by 0.0001 (0.006 %)**; printed 2.00 at 2 decimals |
| gm_shifted min | 2.03 | **1.9999** (1.99988) | 2.0 | **FAIL by 0.0001** |
| gm_shifted_up min | 2.16 | 2.16 | 2.0 | PASS |

Governing new case for gm_nominal and gm_shifted: roll, hi corner, 'C1d D30 | fly', geo zeta0.14 D30 s0.9, lower cell / PETG hub / pad soft (30A) tray 24, throttle 0.42 (the old minimum was nominal cell / PETG / soft pad, 2.0309). Other changed entries: gm_nominal pit 2.37/2.26/2.16 -> 2.33/2.23/2.13; roll kd 2.37 -> 2.33; roll hi 2.03 -> 2.00 (1.9999). Full 27 values: `t151d_compare.txt`. Strict reading: the roll hi margin is 1.99988, below 2.0, so the claim CL-A-VIB-GM / -SHIFT would be a fail by 0.0001, a value inside the gain-scan grid resolution (the scan returns discrete values; 2.03 / 2.00 are grid points). I did not round it up. D-185 fail count in the subset 74 of 102 cases; strong in-band modes 96.5-321.2 Hz (same range as before).

## 2. vib_inband_corners (T-085 count)
T-085 method (T085_data/t085_bounds.py: `t085_modes.solve`, strong mode = cx or cy >= 0.5, 60-400 Hz, "credible bound" = nominal cell, 6061 hub, nominal pad 50 A, tray 24 mm; stored value 3 = in band at kd, nom and hi, modes 100.1 / 102.9 / 108.7 Hz at 0.90 m). Re-run by `t151d_corners.py` (imports the T-085 scripts unchanged, current fe_a at default span 0.95 m) -> `t151d_corners.txt`:
- Credible bound, modes 96.1 / 98.7 / 104.2 Hz (cx 0.72-0.73, cy 1.28-1.30).
- Band A (T-085 band 94-321 Hz): **3 of 3** corners in band (unchanged count).
- Band B (current band at 1.9625 kg, 96.46-327.74 Hz): **2 of 3** (kd 96.1 Hz falls 0.36 Hz below the edge; nom, hi in band).
- Limit: D-185 (a) wants no strong mode in band, i.e. 0; **FAIL** under both bands. The count in params-A.json (3) is reproduced with the T-085 band; with the current band it is 2.
- Earlier T-145 figure "1 of 3" used the T-145D mount-candidate model (different group list), not the T-085 method; not comparable.

## 3. ms_bond_thin and ms_fin_inplane
- ms_bond_thin (stored 0.11): not from the structures scripts. structures_run.md s6 is "carried forward, not recomputed"; the row is the T-083 strength rows (fin node N4a, rib strap laps on the skin, RF 1.11 at pad zeta 0.05, x2.23), script T083_data/t083_path.py -> D279_sims/path_d279.py (already re-run for 0.95 m at 1.9625 kg, CG 27.53 / 22.96 mm, D279 part table, D279 landing demand). Re-run here by `t151d_path.py` (copy; reads D279 inputs, writes here; rows unchanged), zeta 0.05, fly and fwd: N4a RF x2.23 = **1.11 (fly) and 1.11 (fwd)** (`path_t151d_fly_z005.txt`, `path_t151d_fwd_z005.txt`; same as `D279_sims/path_d279_*_z005.txt`). Old 1.11 -> new 1.11, MS +0.11 unchanged, limit RF >= 1: PASS (thin). N3 fillet 1.33 / 1.32. I did not re-run the landing demand itself (D279 `demand_d279_*`, 21 cases at 0.95 m, is the input). The row at zeta 0.10 stays 0.94 (D279 file), outside the claim.
- ms_fin_inplane (stored +1.90): different source: structures_a.py s5 (worst peak foot load 60 N x 0.1937 m scaled from 78.8 MPa), already re-run by T-145E at 0.95 m / 1.9625 kg. Not re-run here; no change.

## Not run
279 of 432 FE tasks; control run with the old constants; landing demand re-run; structures_a.py. Blender CPU contention made tasks slow but limits (6 workers) were respected; I did not touch other processes.

## Raw files
`t151d_run.py`, `t151d_subset.py`, `t151d_subset.json`, `t151d_table.py`, `t151d_compare.py`, `r_sub.jsonl`, `r_sub.json`, `run_sub.log`, `t151d_sub.json`, `table_stdout.txt`, `t151d_compare.txt`, `t151d_corners.py/.txt/.err`, `t151d_path.py`, `path_t151d_{fly,fwd}_z005.txt/.err`, `strength_t151d_*.json`, `README.md`.
Rebuild table: `python -I t151d_table.py r_sub.json t151d_sub.json; python -I t151d_compare.py t151d_sub.json`.

## Why the 153-task subset (and its limit)
Vibration: mass cannot change vib_fc (sweep independent of mass; window subset of sweep), so the 25.11 holds for all 432 tasks by construction, and the subset reproduced all six stored values exactly. Gain margin: the subset contains every task that set a stored minimum plus the same group across kinds and the same group/kind across all six names. Evidence of adequacy: 31 of 33 GM vectors outside the roll-hi/pitch/kd shifts reproduced exactly or moved by <= 0.04 and the new minimum came from a case in the subset's neighbour set (lower cell, same name/group family as the old minimum), which shows neighbours do move. Not proven: a task outside the subset with an old margin just above 2.03 could also drop below 2.0; the full 432 set was not run. Because the new minimum is 1.99988 (a hair under 2.0), a full run is recommended before the claim is finalised.
