# T-151B: damper fluid grade, 30,000 vs 35,000 vs 50,000 cSt at the current design

Analysis only (no simulation round). Current design: span 0.95 m, D-279 strips, 1.9625 kg. Script and raw output: `T151B_data/t151b_grades.py`, `t151b_raw.json`, `t151b_stdout.txt`; this table is built by `t151b_report.py`. All values EST (damping c proportional to viscosity, mu = cSt x 0.974, 12,500 cSt = c 1.0297e-3 N m s/rad; elevon 12.4 g, lead 10 g).

## Method (unchanged)
- Flutter: `structures/fixes2_run.run_case` imported unchanged (it imports `flutter_a.py`; semispan from `planform_a`, 0.95 m); same 24-case task list as `T143_data/flutter_d28full_t143.md` (cases B hot x0.6, C nominal x1.0, D cold x1.71, E half-fill x0.3 of c; cf 0.25 / 0.35; corners kd / nom / hi). Only the damper c changes: c = f x (cSt / 12,500) x 1.0297e-3.
- Servo: the formulas of `CALC-A-SERVO` (`proofs/claims_a2_struct.py`) and `servo_speed()` (`mechanism/linkage_loads_check.py`), inputs from `params-A.json` and `linkage_loads_check.json`; damper slew = 0.0098 N m x cSt / 12,500 (cold x1.71). No stored parameter, limit, BOM or claims file was edited.

## Reproduction check at 35,000 cSt
- Flutter: all 24 onset speeds equal the stored `T143_data/flutter_d28full_t143.md` values (max error 0.0 m/s over 24 of 24 rows; same 0.5 m/s grid). Stored `flutter_half_kd_ms` 28.5 reproduced.
- Servo: factor_25c 1.6439, factor_0c_real_arms 1.5963, speed margin R2 (6.0 V pair) 1.41355 vs stored 1.41355 (`linkage_loads_check.json`, `params-A.json`); damper slew 0.02744 = stored 0.02744. Error < 1e-5.

## Blend option (30,000 / 50,000 cSt mix that gives 35,000) (EST)
- Refutas: VBN = 14.534 ln(ln(v + 0.8)) + 10.975, blend VBN = sum(x_i VBN_i), x = mass fraction (Refutas / Maples, as used in ASTM D7152; formula recalled, not re-read today, EST). Result: **30.7 % by mass of the 50,000 cSt grade, 69.3 % of the 30,000 cSt grade**.
- Log-mixing (Arrhenius form, ln v = sum x_i ln v_i): 30.2 % of the 50,000 cSt grade. The two rules differ by 0.5 point; cross-applied, the blend viscosity is 35092 or 34909 cSt (within 0.3 % of 35,000).
- Because the target viscosity is 35,000 cSt, every flutter and servo number for the blend equals the 35,000 reference column (damper c depends on viscosity only). The blend is not a separate result: it carries the same half-fill failure as 35,000. Real PDMS mixing error (mass vs volume, temperature) is not measured ("—").

## Results (check x grade x value x limit x pass/fail)

Flutter value = lowest onset speed over kd / nom / hi and cf 0.25 / 0.35 (m/s); limit 28.8 m/s (1.2 VD; no instability at or below it for any hinge stiffness K 0.01-20 N m/rad). "unstable K pts" = K points (of 600) unstable at or below 28.8.

| check | 30,000 cSt | 35,000 cSt (ref = blend) | 50,000 cSt | limit |
|---|---|---|---|---|
| Flutter B hot 50 C (CL-A-FLUTTER-ELEVON-HOT) | 34.0 m/s PASS | 35.5 m/s PASS | 38.0 m/s PASS | >= 28.8 m/s |
| Flutter C nominal 25 C (CL-A-FLUTTER-ELEVON-NOM) | 38.0 m/s PASS | 39.0 m/s PASS | 41.0 m/s PASS | >= 28.8 m/s |
| Flutter D cold 0 C (CL-A-FLUTTER-ELEVON-COLD) | 41.0 m/s PASS | 41.5 m/s PASS | 43.0 m/s PASS | >= 28.8 m/s |
| Flutter E half-filled damper, worst of 12 rows | 27.0 m/s, 115 unstable K pts FAIL | 28.5 m/s, 35 unstable K pts FAIL | 32.0 m/s, 0 unstable K pts PASS | >= 28.8, 0 unstable pts |
| Flutter E half-fill, kd, cf 0.25 (`flutter_half_kd_ms`, the 28.5 vs 28.8 line) | 27.0 m/s (K 0.31) FAIL | 28.5 m/s (K 0.26) FAIL | 32.0 m/s (K 0.22) PASS | >= 28.8 m/s (stored 28.5 FAIL at 35,000) |
| Servo torque factor 8 V, 25 C (CL-A-SERVO-FACTOR) | 1.6808 PASS | 1.6439 PASS | 1.5422 PASS | >= 1.5 |
| Servo torque factor 8 V, damper at 0 C, real arms (CL-A-SERVO-COLD) | 1.6522 PASS | 1.5963 PASS | 1.4490 FAIL | >= 1.5 |
| Servo speed margin R2, 6.0 V pair (AR-005, `servo_speed_margin_r2`) | 1.4421 PASS | 1.4135 PASS | 1.3280 PASS | >= 1.0 |
| Servo speed margin R1, 6.0 V pair | 2.7409 PASS | 2.6867 PASS | 2.5241 PASS | >= 1.0 |

Slew torque at the hinge (N m, 25 C / 0 C): 30000 cSt 0.02352 / 0.04022; 35000 cSt 0.02744 / 0.04692; 50000 cSt 0.03920 / 0.06703.

Lowest onset per case over the 6 corner x cf rows each (m/s):

| grade | B hot | C nominal | D cold | E half |
|---|---|---|---|---|
| 30000 | 34.0 | 38.0 | 41.0 | 27.0 |
| 35000 | 35.5 | 39.0 | 41.5 | 28.5 |
| 50000 | 38.0 | 41.0 | 43.0 | 32.0 |

Only E half cf 0.25 kd is unstable, at 30,000 (K band 0.13-0.57, 115 of 600 points) and at 35,000 (K 0.26-0.41, 35 points); 50,000 has no unstable point in any of the 24 rows. Full row list: `t151b_stdout.txt`.

## Statement
- **No purchasable grade keeps every check passing.**
  - 30,000 cSt: passes the three servo checks (more margin than 35,000) and hot / nominal / cold flutter, but the half-filled-damper case is worse than today: 27.0 vs 28.8 m/s (FAIL, 115 unstable K points).
  - 35,000 cSt (reference; the 30/50 blend gives the same): fails the half-fill case at the current 0.95 m span, 28.5 vs 28.8 (FAIL; this is the existing stored result, `flutter_half_kd_ms`, T-143c). Everything else passes.
  - 50,000 cSt: passes all flutter cases (half-fill 32.0 m/s), the 25 C servo factor (1.542) and the speed margins, but fails the cold servo factor, 1.449 vs 1.5 (CL-A-SERVO-COLD). The BOM R12 note says 50,000 failed the servo torque factor: at today's 8 V stall (0.440 N m) only the 0 C case fails (at the T-114 stall basis the 25 C case also failed).
- Direction: more damping helps the half-fill case (30,000 is the wrong way); the cold servo factor caps viscosity at about 44475 cSt (analytic from the same formula, EST; not a flutter run). A grade between 35,000 and that cap might satisfy both; no flutter run was done there and the half-fill onset in between is "—" (not computed). It is not a retail grade found in the 2026-12-08 vendor check.
- Not run, for the conductor: keep 35,000 and rely on the existing half-fill exclusion (ASM-A-RELIABLE O-rings and preflight fill check), or measure the real viscosity of the purchased product.


T-157 (review m-12): this report covers 30,000 / 35,000 / 50,000 cSt only. The 37,500-44,000 cSt results (including 40,000 cSt, D-283) are in T151B_data/t151b_mid_stdout.txt and T151B_data/t151b_mid_raw.json, not in this file; cite those for 40,000 cSt.
