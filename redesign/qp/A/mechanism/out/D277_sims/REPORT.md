# D277 sim round (T-142, 2026-12-05; AM-118)
No input, limit, gain, parameter or model edited to make a result pass. Nothing committed.
## Status
- DONE: stages 0-7 (robustness table NOT produced, see section 7).

## 0. Script check
run_d277.sh and land_d277.py diffed against run_d275.sh / land_d275.py: only mass 1.949 (same), CG 26.92 / 22.32, tags D277, log path, stroke 0.022 / limit 22, part table cad_part_table_d277.json and the four added Lua cases differ. Cruise is P:AIRSPEED_CRUISE=18 in mk() (no 18.5 left). Only the stale header comments ("PREPARED, NOT RUN", "withdrawn") were edited. run_d277_roll.sh added (D275 roll run at 1.949 kg, CG 26.92, same arguments, tag D277_TU09_T074).

## 1. Inputs
CL-A-MASS-PRED 1.94927 kg, CL-A-CG-TRIM-AFT 26.916 mm (flying), CL-A-CG-TRIM-FWD 22.317 mm (= sitl/cad_mass.json cg_x_m 0.022317), x_ground_m 0.3405 (cad_mass.json). Scripts use 1.949 / 26.92 / 22.32 (match). Part table rebuilt from the current CAD: LAND_PART_TABLE=D277_sims/cad_part_table_d277.json python -I structures/landing_mass_cad.py --build --mass 1.949 (exit 0; landing_mass_cad.txt: basic mass 1702.37 g (D275 1702.09), CAD CG 22.32 mm, inertia ratio 1.0).

## 2. Landing (land_d277.py, 80 runs, exit 0; land_d277.txt / .json). Limits: stroke <= 22 mm (33 mm pad), n <= 12 g, tilt <= 3 deg, rib RF >= 1. Old = D275 (30 mm pad, limit 20 mm)
| CG mm new (old) | Fp N | zeta | stroke mm new (old) | n g new (old) | tilt deg new (old) | rib RF new (old) | verdict new (old) |
|---|---|---|---|---|---|---|---|
| 26.92 flying (26.87) | 37.5 | 0.02 | 20.23 (20.08) | 8.90 (8.90) | 2.67 (2.76) | 3.27 (3.20) | PASS vs 22 (FAIL vs 20) |
| 26.92 | 37.5 | 0.05 | 18.02 (17.67) | 10.43 (10.43) | 2.36 (2.29) | 3.34 (3.35) | PASS (PASS) |
| 26.92 | 39.0 | 0.02 | 19.46 (19.36) | 9.23 (9.23) | 2.58 (2.58) | 3.21 (3.19) | PASS (PASS) |
| 26.92 | 39.0 | 0.05 | 17.23 (17.03) | 10.79 (10.79) | 2.24 (2.21) | 3.23 (3.24) | PASS (PASS) |
| 22.32 fwd stop (22.26) | 37.5 | 0.02 | 20.77 (20.14) | 8.90 (8.90) | 2.74 (2.78) | 3.30 (2.37) | PASS vs 22 (FAIL vs 20) |
| 22.32 | 37.5 | 0.05 | 17.86 (17.79) | 10.43 (10.43) | 2.43 (2.37) | 3.34 (3.34) | PASS (PASS) |
| 22.32 | 39.0 | 0.02 | 20.16 (19.51) | 9.23 (9.23) | 2.63 (2.54) | 3.23 (3.22) | PASS (PASS) |
| 22.32 | 39.0 | 0.05 | 17.21 (17.48) | 10.79 (10.79) | 2.34 (2.28) | 3.23 (3.23) | PASS (PASS) |
Claimed (flying-CG worst corner): 20.23 mm vs 22 mm usable = PASS (margin 1.77 mm, 8 %). For information against the old 20 mm: 20.23 and 20.77 mm would exceed 20 mm; the 33 mm pad has not been bench measured (TP-3 measures the usable 22 mm; the 22 of 33 mm is the D-243 2/3 convention, EST). The worst corner is zeta 0.02, Fp 37.5 N (soft foam, little damping), as before. Rigid-body model, foam plateau and zeta unmeasured, EST.

## 3. Fin-rib claim CL-A-MS-RIB (ms_rib_torsion; 33 mm pad, x_foot 0.3405)
The stored value 0.06 (RF 1.06) is the T-083 R1 / R2 min over all zeta at x2.23 (structures_run.md s5 / s6 rows 1.14 / 1.16 / 1.06; structures_a.py:346). structures_a.py writes structures_run.md and uses the T-083 analysis pad (x 0.3475, 24 mm), so it was not run; rib_d277.py reproduces its s5 envelope (21 cases x zeta 0.02 / 0.05 / 0.10 x mu 0.40 / 0.30, rib 25x23, rigid-body landing_a rib_rf / 2.23) with the drawn 33 mm pad (landing_a default x_foot = X_GROUND 0.3405), 1.949 kg, plateau 37.5 N, stroke 22 mm, cad_part_table_d277.json (rib_d277.txt / .json, 126 runs). Old: structures_run.md s5 (1.88 kg, 36 N, 24 mm analysis pad) min 1.11; stored claim 1.06.
| zeta | mu | stroke mm | tilt deg | n g | min rib RF (RB) | RF x2.23 | MS |
|---|---|---|---|---|---|---|---|
| 0.02 | 0.4 | 20.8 | 2.74 | 8.9 | 2.44 | 1.09 | +0.09 |
| 0.02 | 0.3 | 17.0 | 2.24 | 8.9 | 3.43 | 1.54 | +0.54 |
| 0.05 | 0.4 | 17.9 | 2.43 | 10.4 | 2.46 | 1.10 | +0.10 |
| 0.05 | 0.3 | 15.0 | 1.96 | 10.4 | 2.89 | 1.30 | +0.30 |
| 0.10 | 0.4 | 14.9 | 1.99 | 12.9 | 2.54 | 1.14 | +0.14 |
| 0.10 | 0.3 | 12.5 | 1.62 | 12.9 | 2.89 | 1.30 | +0.30 |
New MS = +0.09 (RF 1.09; old stored +0.06): PASS, thin. The numbers are not a like-for-like old/new (different plateau, mass and pad basis); no 30 mm-pad run was made. The landing_path_a.py full run (landing_path_d277.txt, x_ground 0.3405, plateau 30 N, 21 cases): rib tube rows P9a / P9b RF 3.75 / 3.74 (>= 1); the rows below 1 are the skin-less wing reference rows P15 / P16 (0.10-0.30; P16 y 0.060 is 0.10 in T076d_landing_path.md too, pre-skin reference, not the design) and the coupon-bond / PSA rows the script labels BOND INTEGRITY or EST with no source; the wing is not changed by D-277. Zeta 0.10 rows fail n > 12 g (A-P5) as in structures_run.md and are outside the accepted foam region.

## 4. SITL (run_d277.sh, 20 runs + 1 roll run; all exit 0; d277_results.json via collect_d277.py; hover_d277_wsum.txt; latdir_d277.txt; roll_d277.txt)
Limits as D275: pitch use <= 0.60 (plain cases); gust cases elevon below the 20 deg stop, saturation <= 1 s; hover lean <= 40 deg, time >= 0.85 <= 0.5 s.
| Case | pitch use new (D275) | elevon max deg | sat s | t 1.3Vs s | u max | verdict |
|---|---|---|---|---|---|---|
| T074 / b / c | 0.57 / 0.59 / 0.57 (0.57 / 0.57 / 0.57) | 8.6 / 8.9 / 8.6 | 0 | 10.3 / 10.4 / 10.2 | 0.808 | PASS (worst 0.59 of 0.60, margin 0.01, one noise band) |
| Z5 / Z5b (static cap 0.94, sagged 14.92 V) | 0.53 / 0.51 (0.51 / 0.53) | 8.1 / 7.8 | 0 | 8.7 | 0.853 | PASS; 0.1 s at or above 0.85 (limit 0.5 s), QLAND sink 0.3 m/s, no tip-over |
| RQ5 / b | 0.67 / 0.67 (0.67 / 0.68) | 15.3 / 15.5 | 0 | 10.4 | 0.808 | PASS |
| RQ4 / b | 0.77 / 0.77 (0.77 / 0.78) | 19.7 / 19.7 | 0.05 / 0.05 | 10.4 | 0.808 | PASS (thin, 0.3 deg under the stop) |
| NP44_T074 | 0.46 (0.46) | 7.0 | 0 | 10.4 | 0.806 | PASS |
| FWDCG_T074 (22.32) | 0.73 (0.72) | 11.0 | 0 | 10.2 | 0.812 | FAIL 0.73 > 0.60, informational (forward stop is not a flight configuration) |
| FWDCG_RQ4 (22.32) | 0.87 (0.87) | 20.0 (stop) | 0.45 | 10.2 | 0.812 | FAIL at the stop, informational |
| TU09_T074 (roll gust run) | 0.78 (0.78) | 18.4 | 0 | 10.4 | 0.808 | not a claimed quantity |
Claimed worst plain pitch use 0.59 (D275 0.57). No touch in flight.
Hover wind (limits lean <= 40, t >= 0.85 <= 0.5 s, cap 0 s): belly5 28.2, h60 11.2, h60s2 17.8, h60s3 18.0, h70 11.0, h70s2 14.6, h80 11.6, h90 11.9 deg; u max 0.761-0.791 (h60s3 0.791); t >= 0.85 0 s and floor 0 s in all eight: 8 / 8 PASS (D275 belly5 28.1, peak 0.792).
Roll (D277_TU09_T074, 1.949 kg, CG 26.92, current A.param): peak 65.3 deg/s, 60 deg change 1.37 s vs limits >= 44.8 and <= 1.7: PASS (D275 65.4 / 1.37). Stored 62.4 / 1.50 s records kept (T-133 policy: the lower / slower record).
latdir_a.py 18 26.92 0.3 1.949: Cn_beta 0.2042 (model 0.2296, prop -0.0254) vs >= 0.03 PASS; spiral doubling 2.70 s; Dutch roll wn 9.19, zeta 0.149 (D275 0.2043).
Runner A.param skips: INS_HNTCH* (prefix in run_fwd.py l.28 / run_case.py l.23): INS_HNTCH_BW 30 and the throttle-tracking notch are NOT loaded, carried by the gain-margin model only. Loaded (D277 PARM records): Q_M_SPIN_MIN 0.23, SCR_ENABLE 1. No other skip checked beyond the D275 review.

### Lua spin cap
The runner CAN load scripts (runs/<tag>/scripts/spin_cap.lua + P:SCR_ENABLE=1; read-back by lua_readback.py, lua_readback.txt, dataflash PARM / BAT / MSG).
| Run | rest voltage (log) | spin_cap messages (cap) | Q_M_SPIN_MAX in PARM | pitch use / elevon / u max / t 1.3Vs |
|---|---|---|---|---|
| D277_T074_lua (sagged 14.92 V) | 14.67-14.80 | 1.000 every 10 s (alive to 102.9 s) | 1.0 | 0.48 / 7.2 / 0.906 / 8.6 s |
| D277_Z5_lua (sagged, chain) | 14.67-14.86 | 1.000 every 10 s to 224.8 s | 1.0 | 0.52 / 7.8 / 0.822 / 8.3 s |
| D277_T074_lua_fresh (16.8 V) | 16.55-16.67 | 0.934 -> 0.944 -> 0.942 | 0.931 | 0.57 / 8.6 / 0.811 / 10.2 s |
| D277_T074_lua_nobatt (BATT_MONITOR 0) | none | no message in the log | 0.94 | 0.57 / 8.6 / 0.808 / 10.2 s |
Read-back: the script ran and wrote the scheduled cap: 1.0 at the sag; 0.931 at the log start on the fresh pack, then 0.934-0.944 as the resting estimate read 16.75 -> 16.57 V (V_LIMIT 15.64 / 16.57 = 0.944, about 11,411 rpm by the T-141 table, under 11,667). PARM is written once at log start, so the in-flight values come from the script's own MSG lines, not from repeated PARM records. NOT demonstrated: the nobatt case: the script messages made before the log started (arming about 30 s) are not in the dataflash, so "script alive and holding" is not shown, only that Q_M_SPIN_MAX stayed 0.94 (static start value). The armed-hold-on-bad-reading branch was not exercised. At the sag the cap 1.0 gives a faster transition (1.3 Vs at 8.6 s vs 10.3 s) and a higher altitude gain (52.9 vs 42.4 m); T074_lua has 0.1 s at u >= 0.895.

## 5. C3 pitch-over at the sagged state with the cap
No dedicated time-domain C3 script exists: T-A-C3-PITCHOVER is a planned test row (claims_a0_base.py:169, state planned). The nearest existing runs are the run_fwd.py transition / chain cases at the default sagged pack (vrest 14.92 V, run_fwd.py:54): Z5 (chain) and T074.
| Run | cap | pitch use | elevon max deg | u max | t >= 0.85 s | t 1.3Vs s | alt gain m | tip-over |
|---|---|---|---|---|---|---|---|---|
| D277_Z5 | static 0.94 | 0.53 | 8.1 | 0.853 | 0.1 | 8.7 | 46.5 | no |
| D277_Z5b | static 0.94 | 0.51 | 7.8 | 0.853 | 0.1 | 8.7 | 45.8 | no |
| D277_Z5_lua | script, 1.0 | 0.52 | 7.8 | 0.822 | 0 | 8.3 | 57.3 | no |
| D277_T074 | static 0.94 | 0.57 | 8.6 | 0.808 | 0 | 10.3 | 42.4 | - |
| D277_T074_lua | script, 1.0 | 0.48 | 7.2 | 0.906 | 0.1 | 8.6 | 52.9 | - |
Both caps pass the pitch-use limit 0.60 (cap 1.0: 0.48 / 0.52; static 0.94: 0.57 / 0.53). This is a SITL transition result, not the re-derivation of the 1.33 W / 20 % reserve window edges (those stay DERIVED team numbers; no C3 time-domain run at the window margin exists).

## 6. Vibration (A-P10 b), added rpm range
Scripts: T133_data/t135_d30b.py, t135_gm.py, mk_t135.py (rows, band filter); T115_data/t115_lib.py forced() (formula); T089_data/t089_fvib.py:20-21 (RR = arange(6000, 11416, 25), top grid point 11,400). New sweep_d277.py (forced response only, imports those) sweeps 11,400-11,650 step 25 plus 11,667 rpm for the same bench-band rows (p3 band rows D30 + D30b, the six D30b rows, mk_t135.inband), both stops, 72 cases each (432 tasks, 8 workers, 93 s, no memory problem).
Result (added range; worst FC acceleration, sum of axes; order kd / nom / hi x zeta 1 % / 0.5 %): [10.78, 17.56, 10.19, 16.73, 10.79, 13.86] m/s2; worst 17.56 (D30b zeta 0.14 x1.0, flying stop, kd, 11,550 rpm); forward stop worst 9.0. Against 30 m/s2: PASS. Overall worst stays 25.26 (old [11.39, 20.06, 12.11, 21.04, 13.21, 25.26]; elementwise max unchanged).
Gain margin: gm_node (t115_lib.py:110-125) takes no rpm input; rpm enters t115_lib.py only at :19 and :79-:87 (forced response). The loop gain is scaled by the thrust scale GM.SCALES / TSCALES = (0.77, 1.0, 1.25) (t089_gm.py:20, D-191 pass rule), which brackets the cap 0.931 / 0.94 / 1.0 differences. gm_nominal / gm_shifted / gm_shifted_up depend on the filter set and structural modes, not on the top rpm: confirmed, NOT stale, not re-run.

## 7. Results into the chain
Edits: gen_params_a.py V(...) entries re-pointed to the new source SRC-A-D277SIMS (added in claims_a0_base.py, before SRC-A-D275SIMS): pitch_use_15_worst 0.57 -> 0.59, lean_belly_5ms_deg 28.1 -> 28.2, wind_ge85_s 0, wind_peak 0.792 -> 0.791, cn_beta 0.204, landing_stroke_mm 20.08 -> 20.23 (STALE prefix removed), ms_rib_torsion 0.06 -> 0.09 (STALE removed), vib_fc_ms2 vector unchanged (STALE removed, added-range note), gm_nominal / gm_shifted / gm_shifted_up values unchanged (STALE removed, "no re-run needed" note, source unchanged); older text kept as "Before:"; est flags untouched (all stay True). how / equation strings updated in claims_a1_flight.py (belly, wind, CNBETA, roll, pitch use) and claims_a2_struct.py (LANDING-STROKE). Roll records 62.4 / 1.50 kept (T-133 policy).
`python -I gen_params_a.py` exit 0; `python -I run_all.py` exit 1 (run_all_d277.txt): status UNVERIFIED 265, PROPOSED 20, CHECKED 318, VERIFIED 0; fails 2. FAILING CLAIM: CL-A-STALL-PRED 18.06 m/s vs <= 18 (-0.4 %, known). Strict errors (full list): A-P6 CL-A-STALL UNVERIFIED (consequence of STALL-PRED); CL-A-STALL-PRED FAILS. Four warnings (HORN-RIB-COUPON, HORN-STALL-STEP, ELEVON-TORSION-COUPON, HORN-STALL-BENCH: non-numeric value). CL-A-LANDING-STROKE passes (20.23 vs 22, +8 %), CL-A-MS-RIB +0.09, CL-A-PITCH-USE 0.59 vs 0.60 (+2 %), CL-A-VIB-FC 25.26 (+16 %), CL-A-VIB-GM 2.03 (+1 %), CL-A-TIPOVER 30.77 (+3 %).
Sensitivity / robustness: `python -I tools/sensitivity_a.py` was started (sensitivity_stdout.txt is empty, docs/audits/2026-12-05-sensitivity.md still timestamped 16:31 = before this round) and had not finished when this section was written; no robustness table (mass +3 %, derate 0.90, both) exists for the D277 values. NOT PRODUCED. The only robustness record is the T-141 one (before these edits): STALL-PRED fails in all four cases, CRUISE-AVAIL fails in the three stressed cases (T141_report.md). Prepared but not run: scratchpad robust.py logic (in-memory sensitivity module, same cases).
CHANGE-LOG.md: row "D-277 sim round (T-142, 2026-12-05; AM-118; engineering team)" appended.

## Not run / open
Robustness table (above); TP-3 bench on the 33 mm pad; INS_HNTCH not loaded by the SITL runner (covered by the gain-margin model only); the nobatt hold case and the armed bad-reading branch of spin_cap.lua not demonstrated; no dedicated C3 pitch-over time-domain script; tools/refresh.py, 3-D gates and ledger_audit not run.

Update: tools/sensitivity_a.py finished after section 7 was written (exit 0, 33 flips in the +-5/10 % sweep; docs/audits/2026-12-05-sensitivity.md/.json rewritten at the D277 state). It prints no mass +3 % / derate 0.90 robustness table; that table is still NOT produced.
