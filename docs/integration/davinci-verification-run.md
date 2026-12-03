# DaVinci verification layer, run record (AM-098, plan steps 1-7)

Status: **DONE WITH EXCEPTIONS**. Written by `tools/davinci_verify_a.py` at 2026-12-02T14:03:47+00:00.
Project: Concept A (`bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9`), branch `concept-a-snapshot-fc08af93` (new scratch branch, created from main; main not written). Repo head `fc08af93`.

## 1. Probe (plan step 1), run on branch verify-a-78ecff17-1

| Item | Result |
|---|---|
| Create branch | HTTP 500 `Failed to create branch`; objects then accepted on the branch (201), as in the 2026-12-01 import |
| Attributes `pA`=2 m, `pB`=3 m | 201 |
| Equation `@pA * @pB` (name reference) | Write accepted (201); resolvedValue error `Syntax error in part "@pA * @pB" (char 1)`. **Not usable.** |
| Equation `[uuid] * [uuid]` | **Works**: resolvedValue 6 (equationString `(2 m) * (3 m)`) |
| Change input (delete pA, re-add with value 5, same id) | pD recomputes to **15** (`(5 m) * (3 m)`). No object PATCH exists in the OpenAPI spec, so the input change is delete and re-add |
| Constraint `[pC] <= 20` on a requirement | 201; reads back with error `Referenced object(s) have errors`, because its referenced value (pC) was in error |
| Test (status pending) | 201; resolvedValue error `Results value TBD.` (expected for a test without results) |
| Reference (documentation URL) | 201; read returns no fields beyond the id |
| Probe session and objects | Probe objects remain on verify-a-78ecff17-1 (scratch, not cleaned up) |

Syntax used for the bulk run: `[<attribute uuid>]` for every reference; numbers as plain strings; units as the attribute `unit` field.

## 2. Counts (intended vs created vs in the DaVinci tree)

| DaVinci object type | Intended | POST 201 | In tree after commit |
|---|---|---|---|
| package | 23 | 23 | 23 |
| parameter | 219 | 219 | 219 |
| assumption value | 2 | 2 | 2 |
| reference (assumption) | 10 | 10 | 10 |
| reference (source) | 42 | 42 | 42 |
| requirement | 23 | 23 | 23 |
| test | 16 | 16 | 16 |
| attribute (live calc) | 20 | 20 | 19 |
| attribute (stored result) | 103 | 103 | 103 |
| attribute (claim value) | 107 | 107 | 102 |
| attribute (limit) | 99 | 99 | 95 |
| constraint | 99 | 99 | 95 |
| attribute (margin) | 99 | 99 | 95 |
| total | 862 | 862 | 844 |

graph.json node counts (source of intent): parameter 219, calculation 90, claim 111, requirement 23, test 16, assumption 10, source 42.

## 3. Failed writes

None.

## 4. Cross-check (DaVinci computed value vs graph.json, relative tolerance 1e-3)

Rows compared: 298. Mismatches: 14.

| Kind | Name | Graph / expected | DaVinci | Status | Stale graph input behind it / DaVinci note |
|---|---|---|---|---|---|
| live calc | CALC-A-MASS-PRED.m_kg | 1.92206 | 1.92206 | OK |  |
| live calc | CALC-A-CRUISE-NEED.radius_m | 57.2228 | 57.2228 | OK |  |
| live calc | CALC-A-CRUISE-NEED.lap_s | 53.3079 | 53.3079 | OK |  |
| live calc | CALC-A-CRUISE-NEED.need_s | 201.578 | 201.578 | OK |  |
| live calc | CALC-A-FENCE.bound_m | 226.223 | 226.223 | OK |  |
| live calc | CALC-A-CUTS.x_g | 446.164 | 446.164 | OK |  |
| live calc | CALC-A-STALL.vs_ms | 12.0673 | 12.0673 | OK |  |
| live calc | CALC-A-STALL.k_vs_ms | 15.6875 | 15.6875 | OK |  |
| live calc | CALC-A-STALL-PRED.vs_ms | 13.7986 | 13.7986 | OK |  |
| live calc | CALC-A-STALL-PRED.k_vs_ms | 17.9381 | 17.9381 | OK |  |
| live calc | CALC-A-SM.sm_pct | 9.80667 | 9.80667 | OK |  |
| live calc | CALC-A-CG-TRIM.shift_mm | 4.66621 | 4.66621 | OK |  |
| live calc | CALC-A-CG-TRIM.fwd_mm | 22.0082 | 22.0082 | OK |  |
| live calc | CALC-A-CG-TRIM.aft_mm | 27.6399 | 27.6399 | OK |  |
| live calc | CALC-A-YAW.n_m | 0.363139 | 0.363139 | OK |  |
| live calc | CALC-A-BRIDGE-TAU-F2.tau_mpa | 22.6501 | 22.6501 | OK |  |
| live calc | CALC-A-BRIDGE-TAU-S2.tau_mpa | 23.8272 | 23.8272 | OK |  |
| live calc | CALC-A-FLUTTER-LINE.v_ms | 28.8 | 28.8 | OK |  |
| live calc | CALC-A-VIB-HIGH-LIMIT.f_hz | 321.12 | 321.12 | OK |  |
| claim value | CL-A-MASS-PRED | 1.92206 | 1.92206 | OK |  |
| claim value | CL-A-MASS-GATE-ROOM | 1.92206 | 1.92206 | OK |  |
| constraint | CL-A-MASS-GATE-ROOM | False | False | OK |  |
| margin (computed) | CL-A-MASS-GATE-ROOM | -30.7524 | -30.7524 | OK | DaVinci: graph margin field -0.30752350204081635 (fraction x100 = -30.7524) |
| claim value | CL-A-MASS-USER | 1.92206 | 1.92206 | OK |  |
| constraint | CL-A-MASS-USER | True | True | OK |  |
| margin (computed) | CL-A-MASS-USER | 92.3118 | 92.3118 | OK | DaVinci: graph margin field 0.92311761808 (fraction x100 = 92.3118) |
| claim value | CL-A-CUTS-REQUIRED | 446.164 | 446.164 | OK |  |
| constraint | CL-A-CUTS-REQUIRED | False | False | OK |  |
| margin (computed) | CL-A-CUTS-REQUIRED | -972.509 | -972.509 | OK | DaVinci: graph margin field -9.725090440032494 (fraction x100 = -972.509) |
| claim value | CL-A-STRUCT-MASS | 483.6 | 483.6 | OK |  |
| constraint | CL-A-STRUCT-MASS | True | True | OK |  |
| margin (computed) | CL-A-STRUCT-MASS | 2.10526 | 2.10526 | OK | DaVinci: graph margin field 0.021052631578947323 (fraction x100 = 2.10526) |
| claim value | CL-A-CG | 22.9737 | 22.9737 | OK |  |
| constraint | CL-A-CG | True | True | OK |  |
| margin (computed) | CL-A-CG | 20.914 | 20.914 | OK | DaVinci: graph margin field 0.2091396878150249 (fraction x100 = 20.914) |
| claim value | CL-A-CG-HI | 22.9737 | 22.9737 | OK |  |
| constraint | CL-A-CG-HI | True | True | OK |  |
| margin (computed) | CL-A-CG-HI | 26.7188 | 26.7188 | OK | DaVinci: graph margin field 0.267188067990894 (fraction x100 = 26.7188) |
| claim value | CL-A-CG-TRIM-AFT | 27.6399 | 27.6399 | OK |  |
| constraint | CL-A-CG-TRIM-AFT | True | True | OK |  |
| margin (computed) | CL-A-CG-TRIM-AFT | 12.9453 | 12.9453 | OK | DaVinci: graph margin field 0.12945298203441316 (fraction x100 = 12.9453) |
| margin (computed) | CL-A-CG-TRIM-FWD | 15.8328 | 15.8328 | OK | DaVinci: graph margin field 0.15832792282131997 (fraction x100 = 15.8328) |
| claim value | CL-A-CG-LATERAL | 3.2782 | 3.2782 | OK |  |
| constraint | CL-A-CG-LATERAL | True | True | OK |  |
| margin (computed) | CL-A-CG-LATERAL | 34.436 | 34.436 | OK | DaVinci: graph margin field 0.34435978117066546 (fraction x100 = 34.436) |
| claim value | CL-A-TW-FRESH-GATE | 3.10523 | 3.10523 | OK |  |
| constraint | CL-A-TW-FRESH-GATE | True | True | OK |  |
| margin (computed) | CL-A-TW-FRESH-GATE | 55.2616 | 55.2616 | OK | DaVinci: graph margin field 0.5526162120105935 (fraction x100 = 55.2616) |
| claim value | CL-A-TW-SAG-GATE | 2.46314 | 2.46314 | OK |  |
| constraint | CL-A-TW-SAG-GATE | True | True | OK |  |
| margin (computed) | CL-A-TW-SAG-GATE | 53.946 | 53.946 | OK | DaVinci: graph margin field 0.5394597400019568 (fraction x100 = 53.946) |
| claim value | CL-A-TW-FRESH-PRED | 2.3749 | 2.3749 | OK |  |
| constraint | CL-A-TW-FRESH-PRED | True | True | OK |  |
| margin (computed) | CL-A-TW-FRESH-PRED | 18.7448 | 18.7448 | OK | DaVinci: graph margin field 0.1874480340791047 (fraction x100 = 18.7448) |
| claim value | CL-A-TW-SAG-PRED | 1.88382 | 1.88382 | OK |  |
| constraint | CL-A-TW-SAG-PRED | True | True | OK |  |
| margin (computed) | CL-A-TW-SAG-PRED | 17.7386 | 17.7386 | OK | DaVinci: graph margin field 0.17738590365613205 (fraction x100 = 17.7386) |
| claim value | CL-A-WINDOW-MASS | 1.97051 | 1.97051 | OK |  |
| constraint | CL-A-WINDOW-MASS | True | True | OK |  |
| margin (computed) | CL-A-WINDOW-MASS | 2.52068 | 2.52068 | OK | DaVinci: graph margin field 0.02520677325159794 (fraction x100 = 2.52068) |
| claim value | CL-A-MOTOR-I | 18.6581 | 18.6581 | OK |  |
| constraint | CL-A-MOTOR-I | True | True | OK |  |
| margin (computed) | CL-A-MOTOR-I | 25.1879 | 25.1879 | OK | DaVinci: graph margin field 0.2518785873278939 (fraction x100 = 25.1879) |
| claim value | CL-A-PROP-RPM | 11523.7 | 11523.7 | OK |  |
| constraint | CL-A-PROP-RPM | True | True | OK |  |
| margin (computed) | CL-A-PROP-RPM | 1.22832 | 1.22832 | OK | DaVinci: graph margin field 0.01228318444886412 (fraction x100 = 1.22832) |
| claim value | CL-A-ESC-I | 25.6364 | 25.6364 | OK |  |
| constraint | CL-A-ESC-I | True | True | OK |  |
| margin (computed) | CL-A-ESC-I | 26.7531 | 26.7531 | OK | DaVinci: graph margin field 0.26753114345239604 (fraction x100 = 26.7531) |
| claim value | CL-A-CRUISE-NEED | 201.578 | 201.578 | OK |  |
| constraint | CL-A-CRUISE-NEED | True | True | OK |  |
| margin (computed) | CL-A-CRUISE-NEED | 4.01068 | 4.01068 | OK | DaVinci: graph margin field 0.040106843177839635 (fraction x100 = 4.01068) |
| claim value | CL-A-CRUISE-RADIUS | 57.2228 | 57.2228 | OK |  |
| claim value | CL-A-CRUISE-AVAIL | 193.101 | 193.101 | OK |  |
| constraint | CL-A-CRUISE-AVAIL | False | False | OK |  |
| margin (computed) | CL-A-CRUISE-AVAIL | -4.20487 | -4.20487 | OK | DaVinci: graph margin field -0.04204867891624022 (fraction x100 = -4.20487) |
| claim value | CL-A-FENCE | 226.223 | 226.223 | OK |  |
| margin (computed) | CL-A-FENCE | 5.74048 | 5.74048 | OK | DaVinci: graph margin field 0.05740480368940718 (fraction x100 = 5.74048) |
| claim value | CL-A-STALL | 15.6875 | 15.6875 | OK |  |
| constraint | CL-A-STALL | True | True | OK |  |
| margin (computed) | CL-A-STALL | 12.8475 | 12.8475 | OK | DaVinci: graph margin field 0.1284746881197104 (fraction x100 = 12.8475) |
| claim value | CL-A-STALL-PRED | 17.9381 | 17.9381 | OK |  |
| constraint | CL-A-STALL-PRED | True | True | OK |  |
| margin (computed) | CL-A-STALL-PRED | 0.3437 | 0.3437 | OK | DaVinci: graph margin field 0.0034370045418103956 (fraction x100 = 0.3437) |
| claim value | CL-A-YAW-MODEL | 0.363139 | 0.363139 | OK |  |
| constraint | CL-A-YAW-MODEL | True | True | OK |  |
| margin (computed) | CL-A-YAW-MODEL | 3.75408 | 3.75408 | OK | DaVinci: graph margin field 0.037540762155268616 (fraction x100 = 3.75408) |
| claim value | CL-A-YAW-R2 | 0.363139 | 0.363139 | OK |  |
| constraint | CL-A-YAW-R2 | True | True | OK |  |
| margin (computed) | CL-A-YAW-R2 | 21.0464 | 21.0464 | OK | DaVinci: graph margin field 0.21046422251448002 (fraction x100 = 21.0464) |
| claim value | CL-A-YAW-Q | 59.7 | 59.7 | OK |  |
| constraint | CL-A-YAW-Q | True | True | OK |  |
| margin (computed) | CL-A-YAW-Q | 8.54545 | 8.54545 | OK | DaVinci: graph margin field 0.0854545454545455 (fraction x100 = 8.54545) |
| claim value | CL-A-WIND-LEAN | 28.2 | 28.2 | OK |  |
| constraint | CL-A-WIND-LEAN | True | True | OK |  |
| margin (computed) | CL-A-WIND-LEAN | 29.5 | 29.5 | OK | DaVinci: graph margin field 0.29500000000000004 (fraction x100 = 29.5) |
| claim value | CL-A-WIND-OUTPUT | 0 | 0 | OK |  |
| claim value | CL-A-WIND-CAP | 0 | 0 | OK |  |
| constraint | CL-A-WIND-CAP | True | True | OK |  |
| claim value | CL-A-TIPOVER | 31 | 31 | OK |  |
| constraint | CL-A-TIPOVER | True | True | OK |  |
| margin (computed) | CL-A-TIPOVER | 3.33333 | 3.33333 | OK | DaVinci: graph margin field 0.03333333333333333 (fraction x100 = 3.33333) |
| claim value | CL-A-ROLL-141 | 106.9 | 106.9 | OK |  |
| constraint | CL-A-ROLL-141 | True | True | OK |  |
| margin (computed) | CL-A-ROLL-141 | 138.616 | 138.616 | OK | DaVinci: graph margin field 1.3861607142857146 (fraction x100 = 138.616) |
| claim value | CL-A-ROLL-GATE | 106.4 | 106.4 | OK |  |
| constraint | CL-A-ROLL-GATE | True | True | OK |  |
| margin (computed) | CL-A-ROLL-GATE | 137.5 | 137.5 | OK | DaVinci: graph margin field 1.3750000000000002 (fraction x100 = 137.5) |
| claim value | CL-A-PITCH-USE | 0.58 | 0.58 | OK |  |
| constraint | CL-A-PITCH-USE | True | True | OK |  |
| margin (computed) | CL-A-PITCH-USE | 3.33333 | 3.33333 | OK | DaVinci: graph margin field 0.03333333333333337 (fraction x100 = 3.33333) |
| claim value | CL-A-FLUTTER-LINE | 28.8 | 28.8 | OK |  |
| claim value | CL-A-FLUTTER-ELEVON-NOM | 39.5 | 39.5 | OK |  |
| constraint | CL-A-FLUTTER-ELEVON-NOM | True | True | OK |  |
| margin (computed) | CL-A-FLUTTER-ELEVON-NOM | 37.1528 | 37.1528 | OK | DaVinci: graph margin field 0.3715277777777779 (fraction x100 = 37.1528) |
| claim value | CL-A-FLUTTER-ELEVON-HOT | 35.5 | 35.5 | OK |  |
| claim value | CL-A-FLUTTER-ELEVON-COLD | 43 | 43 | OK |  |
| constraint | CL-A-FLUTTER-ELEVON-COLD | True | True | OK |  |
| margin (computed) | CL-A-FLUTTER-ELEVON-COLD | 49.3056 | 49.3056 | OK | DaVinci: graph margin field 0.4930555555555557 (fraction x100 = 49.3056) |
| claim value | CL-A-FLUTTER-HALF | 29.5 | 29.5 | OK |  |
| claim value | CL-A-FLUTTER-WING | 34.1 | 34.1 | OK |  |
| constraint | CL-A-FLUTTER-WING | True | True | OK |  |
| margin (computed) | CL-A-FLUTTER-WING | 18.4028 | 18.4028 | OK | DaVinci: graph margin field 0.18402777777777796 (fraction x100 = 18.4028) |
| claim value | CL-A-DIVERGENCE | 128 | 128 | OK |  |
| constraint | CL-A-DIVERGENCE | True | True | OK |  |
| margin (computed) | CL-A-DIVERGENCE | 344.444 | 344.444 | OK | DaVinci: graph margin field 3.444444444444445 (fraction x100 = 344.444) |
| claim value | CL-A-REVERSAL | 37 | 37 | OK |  |
| constraint | CL-A-REVERSAL | True | True | OK |  |
| margin (computed) | CL-A-REVERSAL | 28.4722 | 28.4722 | OK | DaVinci: graph margin field 0.2847222222222224 (fraction x100 = 28.4722) |
| claim value | CL-A-GUST-N | 2.71 | 2.71 | OK |  |
| constraint | CL-A-GUST-N | True | True | OK |  |
| margin (computed) | CL-A-GUST-N | 20.2941 | 20.2941 | OK | DaVinci: graph margin field 0.20294117647058824 (fraction x100 = 20.2941) |
| claim value | CL-A-MS-SPAR | 1.98 | 1.98 | OK |  |
| constraint | CL-A-MS-SPAR | True | True | OK |  |
| claim value | CL-A-MS-BOND | 0.11 | 0.11 | OK |  |
| constraint | CL-A-MS-BOND | True | True | OK |  |
| claim value | CL-A-MS-ARM | 0.82 | 0.82 | OK |  |
| constraint | CL-A-MS-CUP-HEADPULL | True | True | OK |  |
| claim value | CL-A-MS-CUP-STRIKE | 1.55 | 1.55 | OK |  |
| constraint | CL-A-MS-CUP-STRIKE | True | True | OK |  |
| claim value | CL-A-MS-CUP-PLATE | 0.49 | 0.49 | OK |  |
| constraint | CL-A-MS-CUP-PLATE | True | True | OK |  |
| claim value | CL-A-MS-CUP-HOLE | 0.39 | 0.39 | OK |  |
| constraint | CL-A-MS-CUP-HOLE | True | True | OK |  |
| claim value | CL-A-MS-CUP-BOND | 1.88 | 1.88 | OK |  |
| constraint | CL-A-MS-CUP-BOND | True | True | OK |  |
| claim value | CL-A-MS-ARM-BLADE | 0.82 | 0.82 | OK |  |
| constraint | CL-A-MS-ARM-BLADE | True | True | OK |  |
| claim value | CL-A-MS-FATIGUE-HUBWALL | 1.17 | 1.17 | OK |  |
| constraint | CL-A-MS-FATIGUE-HUBWALL | True | True | OK |  |
| claim value | CL-A-MS-FATIGUE-ARM | 15.32 | 15.32 | OK |  |
| constraint | CL-A-MS-FATIGUE-ARM | True | True | OK |  |
| claim value | CL-A-MS-RIB | 0.06 | 0.06 | OK |  |
| constraint | CL-A-MS-RIB | True | True | OK |  |
| claim value | CL-A-MS-FIN | 2.06 | 2.06 | OK |  |
| constraint | CL-A-MS-FIN | True | True | OK |  |
| claim value | CL-A-MS-PACK-CRASH | 5.24 | 5.24 | OK |  |
| constraint | CL-A-MS-PACK-CRASH | True | True | OK |  |
| constraint | CL-A-BRIDGE-TORSION-F2 | True | True | OK |  |
| margin (computed) | CL-A-BRIDGE-TORSION-F2 | 24.4995 | 24.4995 | OK | DaVinci: graph margin field 0.24499524105409307 (fraction x100 = 24.4995) |
| claim value | CL-A-BRIDGE-TORSION-S2 | 23.8272 | 23.8272 | OK |  |
| constraint | CL-A-BRIDGE-TORSION-S2 | True | True | OK |  |
| margin (computed) | CL-A-BRIDGE-TORSION-S2 | 20.5759 | 20.5759 | OK | DaVinci: graph margin field 0.2057589309931295 (fraction x100 = 20.5759) |
| claim value | CL-A-LANDING-STROKE | 17.55 | 17.55 | OK |  |
| constraint | CL-A-LANDING-STROKE | True | True | OK |  |
| margin (computed) | CL-A-LANDING-STROKE | 12.25 | 12.25 | OK | DaVinci: graph margin field 0.12249999999999997 (fraction x100 = 12.25) |
| claim value | CL-A-FOAM-SPAR-BOND | 0.48 | 0.48 | OK |  |
| constraint | CL-A-FOAM-SPAR-BOND | True | True | OK |  |
| claim value | CL-A-FOAM-FIN-SLOT | 0.81 | 0.81 | OK |  |
| constraint | CL-A-FOAM-FIN-SLOT | True | True | OK |  |
| claim value | CL-A-FOAM-TRAY | 0.36 | 0.36 | OK |  |
| constraint | CL-A-FOAM-TRAY | True | True | OK |  |
| claim value | CL-A-FOAM-SERVO | 0.73 | 0.73 | OK |  |
| constraint | CL-A-FOAM-SERVO | True | True | OK |  |
| claim value | CL-A-FOAM-CAP-PEEL | 0.37 | 0.37 | OK |  |
| constraint | CL-A-FOAM-CAP-PEEL | True | True | OK |  |
| claim value | CL-A-VIB-HIGH-LIMIT | 321.12 | 321.12 | OK |  |
| claim value | CL-A-VIB-LOW | 81 | 81 | OK |  |
| margin (computed) | CL-A-VIB-LOW | 14.0963 | 14.0963 | OK | DaVinci: graph margin field 0.1409633230225365 (fraction x100 = 14.0963) |
| claim value | CL-A-VIB-HIGH | 438 | 438 | OK |  |
| constraint | CL-A-VIB-HIGH | True | True | OK |  |
| margin (computed) | CL-A-VIB-HIGH | 36.3976 | 36.3976 | OK | DaVinci: graph margin field 0.3639760837070254 (fraction x100 = 36.3976) |
| claim value | CL-A-VIB-IN-BAND | 3 | 3 | OK |  |
| constraint | CL-A-VIB-IN-BAND | False | False | OK |  |
| claim value | CL-A-VIB-FC | 187.2 | 187.2 | OK |  |
| constraint | CL-A-VIB-FC | False | False | OK |  |
| margin (computed) | CL-A-VIB-FC | -524 | -524 | OK | DaVinci: graph margin field -5.239999999999999 (fraction x100 = -524) |
| claim value | CL-A-VIB-GM | 1.1 | 1.1 | OK |  |
| constraint | CL-A-VIB-GM | False | False | OK |  |
| margin (computed) | CL-A-VIB-GM | -45 | -45 | OK | DaVinci: graph margin field -0.44999999999999996 (fraction x100 = -45) |
| claim value | CL-A-HORN-RIB-FOAM-HOLD | 440.5 | 440.5 | OK |  |
| constraint | CL-A-HORN-RIB-FOAM-HOLD | False | False | OK |  |
| margin (computed) | CL-A-HORN-RIB-FOAM-HOLD | -413.403 | -413.403 | OK | DaVinci: graph margin field -4.134032634032634 (fraction x100 = -413.403) |
| claim value | CL-A-HORN-RIB-FOAM-STALL | 980 | 980 | OK |  |
| constraint | CL-A-HORN-RIB-FOAM-STALL | False | False | OK |  |
| margin (computed) | CL-A-HORN-RIB-FOAM-STALL | -1042.19 | -1042.19 | OK | DaVinci: graph margin field -10.421911421911423 (fraction x100 = -1042.19) |
| claim value | CL-A-ELEVON-TORSION-FOAM | 521.5 | 521.5 | OK |  |
| constraint | CL-A-ELEVON-TORSION-FOAM | False | False | OK |  |
| margin (computed) | CL-A-ELEVON-TORSION-FOAM | -507.809 | -507.809 | OK | DaVinci: graph margin field -5.078088578088578 (fraction x100 = -507.809) |
| constraint | CL-A-HORN-BLADE-HOLD | True | True | OK |  |
| margin (computed) | CL-A-HORN-BLADE-HOLD | 83.15 | 83.15 | OK | DaVinci: graph margin field 0.8314999999999999 (fraction x100 = 83.15) |
| claim value | CL-A-HORN-BLADE-STALL | 7.5 | 7.5 | OK |  |
| constraint | CL-A-HORN-BLADE-STALL | True | True | OK |  |
| margin (computed) | CL-A-HORN-BLADE-STALL | 62.5 | 62.5 | OK | DaVinci: graph margin field 0.625 (fraction x100 = 62.5) |
| claim value | CL-A-HORN-BEARING-HOLD | 18.39 | 18.39 | OK |  |
| constraint | CL-A-HORN-BEARING-HOLD | True | True | OK |  |
| margin (computed) | CL-A-HORN-BEARING-HOLD | 8.05 | 8.05 | OK | DaVinci: graph margin field 0.08049999999999997 (fraction x100 = 8.05) |
| claim value | CL-A-HORN-BEARING-STALL | 40.91 | 40.91 | OK |  |
| constraint | CL-A-HORN-BEARING-STALL | False | False | OK |  |
| margin (computed) | CL-A-HORN-BEARING-STALL | -104.55 | -104.55 | OK | DaVinci: graph margin field -1.0454999999999999 (fraction x100 = -104.55) |
| claim value | CL-A-ROD-LEG-STALL | 512 | 512 | OK |  |
| constraint | CL-A-ROD-LEG-STALL | True | True | OK |  |
| margin (computed) | CL-A-ROD-LEG-STALL | 67.5949 | 67.5949 | OK | DaVinci: graph margin field 0.6759493670886076 (fraction x100 = 67.5949) |
| claim value | CL-A-ROD-COLUMN-STALL | 347 | 347 | OK |  |
| constraint | CL-A-ROD-COLUMN-STALL | True | True | OK |  |
| margin (computed) | CL-A-ROD-COLUMN-STALL | 78.038 | 78.038 | OK | DaVinci: graph margin field 0.7803797468354431 (fraction x100 = 78.038) |
| claim value | CL-A-HORN-SHEAROUT-STALL | 10.49 | 10.49 | OK |  |
| constraint | CL-A-HORN-SHEAROUT-STALL | True | True | OK |  |
| margin (computed) | CL-A-HORN-SHEAROUT-STALL | 9.17749 | 9.17749 | OK | DaVinci: graph margin field 0.09177489177489181 (fraction x100 = 9.17749) |
| claim value | CL-A-KEEPER-BRIDGE-STALL | 16.22 | 16.22 | OK |  |
| margin (computed) | CL-A-KEEPER-BRIDGE-STALL | 18.9 | 18.9 | OK | DaVinci: graph margin field 0.18900000000000006 (fraction x100 = 18.9) |
| claim value | CL-A-SERVO-SPEED | 1.474 | 1.474 | OK |  |
| constraint | CL-A-SERVO-SPEED | True | True | OK |  |
| margin (computed) | CL-A-SERVO-SPEED | 47.4 | 47.4 | OK | DaVinci: graph margin field 0.474 (fraction x100 = 47.4) |
| claim value | CL-A-LINKAGE-FREEPLAY | 1.239 | 1.239 | OK |  |
| constraint | CL-A-LINKAGE-FREEPLAY | False | False | OK |  |
| margin (computed) | CL-A-LINKAGE-FREEPLAY | -23.9 | -23.9 | OK | DaVinci: graph margin field -0.2390000000000001 (fraction x100 = -23.9) |
| claim value | CL-A-VIB-GM-SHIFT | 1.02 | 1.02 | OK |  |
| constraint | CL-A-VIB-GM-SHIFT | False | False | OK |  |
| margin (computed) | CL-A-VIB-GM-SHIFT | -49 | -49 | OK | DaVinci: graph margin field -0.49 (fraction x100 = -49) |
| claim value | CL-A-SERVO-FACTOR | 1.72448 | 1.72448 | OK |  |
| constraint | CL-A-SERVO-FACTOR | True | True | OK |  |
| margin (computed) | CL-A-SERVO-FACTOR | 14.9651 | 14.9651 | OK | DaVinci: graph margin field 0.14965053236658177 (fraction x100 = 14.9651) |
| claim value | CL-A-SERVO-COLD | 1.75618 | 1.75618 | OK |  |
| constraint | CL-A-SERVO-COLD | True | True | OK |  |
| margin (computed) | CL-A-SERVO-COLD | 17.0788 | 17.0788 | OK | DaVinci: graph margin field 0.17078841912900034 (fraction x100 = 17.0788) |
| claim value | CL-A-SERVO-RATIO | 2.91391 | 2.91391 | OK |  |
| constraint | CL-A-SERVO-RATIO | True | True | OK |  |
| margin (computed) | CL-A-SERVO-RATIO | 94.2605 | 94.2605 | OK | DaVinci: graph margin field 0.9426048565121414 (fraction x100 = 94.2605) |
| claim value | CL-A-COST-TOTAL | 1992.19 | 1992.19 | OK |  |
| constraint | CL-A-COST-TOTAL | True | True | OK |  |
| claim value | CL-A-COST-MARGIN30 | -83.0931 | -83.0931 | OK |  |
| claim value | CL-A-COST-BUDGET | 2083.09 | 2083.09 | OK |  |
| claim value | CL-A-SCHED-SLACK | 11 | 11 | OK |  |
| constraint | CL-A-SCHED-SLACK | True | True | OK |  |
| claim value | CL-A-SCHED-F01 | 10 | 10 | OK |  |
| constraint | CL-A-SCHED-F01 | True | True | OK |  |
| claim value | CL-A-SCHED-F01-DATE | 10 | 10 | OK |  |
| constraint | CL-A-SCHED-F01-DATE | True | True | OK |  |
| claim value | CL-A-SCHED-SENS | -5 | -5 | OK |  |
| claim value | CL-A-BOX-FIT | 1 | 1 | OK |  |
| constraint | CL-A-BOX-FIT | True | True | OK |  |
| margin (computed) | CL-A-BOX-FIT | 0 | 0 | OK | DaVinci: graph margin field 0.0 (fraction x100 = 0) |
| claim value | CL-A-COLL-COUNT | 0 | 0 | OK |  |
| constraint | CL-A-COLL-COUNT | True | True | OK |  |
| claim value | CL-A-COLL-DEPTH | 0.034 | 0.034 | OK |  |
| constraint | CL-A-COLL-DEPTH | True | True | OK |  |
| margin (computed) | CL-A-COLL-DEPTH | 32 | 32 | OK | DaVinci: graph margin field 0.32 (fraction x100 = 32) |
| claim value | CL-A-WIRE-ENDS | 0 | 0 | OK |  |
| constraint | CL-A-WIRE-ENDS | True | True | OK |  |
| claim value | CL-A-WIRE-FOLDS | 0 | 0 | OK |  |
| claim value | CL-A-ASSY-STEPS | 60 | 60 | OK |  |
| constraint | CL-A-ASSY-STEPS | True | True | OK |  |
| margin (computed) | CL-A-ASSY-STEPS | 0 | 0 | OK | DaVinci: graph margin field 0.0 (fraction x100 = 0) |
| claim value | CL-A-ASSY-PARTS | 129 | 129 | OK |  |
| constraint | CL-A-ASSY-PARTS | True | True | OK |  |
| margin (computed) | CL-A-ASSY-PARTS | 0 | 0 | OK | DaVinci: graph margin field 0.0 (fraction x100 = 0) |
| constraint | CL-A-MASS-PRED | False | False | OK |  |
| margin (computed) | CL-A-MASS-PRED | -30.7524 | -30.7524 | OK | DaVinci: graph margin field -0.30752350204081635 (fraction x100 = -30.7524) |
| claim value | CL-A-CG-TRIM-FWD | 22.0082 | 22.0082 | OK |  |
| constraint | CL-A-CG-TRIM-FWD | True | True | OK |  |
| constraint | CL-A-FENCE | True | True | OK |  |
| constraint | CL-A-WIND-OUTPUT | True | True | OK |  |
| margin (computed) | CL-A-WIND-OUTPUT | 100 | 100 | OK | DaVinci: graph margin field 1.0 (fraction x100 = 100) |
| constraint | CL-A-MS-ARM | True | True | OK |  |
| claim value | CL-A-MS-CUP-HEADPULL | 14.82 | 14.82 | OK |  |
| claim value | CL-A-BRIDGE-TORSION-F2 | 22.6501 | 22.6501 | OK |  |
| constraint | CL-A-VIB-LOW | True | True | OK |  |
| claim value | CL-A-HORN-BLADE-HOLD | 3.37 | 3.37 | OK |  |
| constraint | CL-A-KEEPER-BRIDGE-STALL | True | True | OK |  |
| margin (computed) | CL-A-COST-TOTAL | 0.390427 | 0.390427 | OK | DaVinci: graph margin field 0.0039042687500000285 (fraction x100 = 0.390427) |
| constraint | CL-A-WIRE-FOLDS | True | True | OK |  |
| constraint | CL-A-FLUTTER-ELEVON-HOT | True | True | OK |  |
| margin (computed) | CL-A-FLUTTER-ELEVON-HOT | 23.2639 | 23.2639 | OK | DaVinci: graph margin field 0.232638888888889 (fraction x100 = 23.2639) |
| live calc | CALC-A-VIB-LOW-LIMIT.f_hz | 94.2917 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| claim value | CL-A-SM | 9.80667 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| constraint | CL-A-SM | True | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| margin (computed) | CL-A-SM | 96.1334 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| claim value | CL-A-WINDOW-PRED | 6.24077 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| constraint | CL-A-WINDOW-PRED | True | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| margin (computed) | CL-A-WINDOW-PRED | 24.8154 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| claim value | CL-A-WINDOW-GATE | 19.4064 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| constraint | CL-A-WINDOW-GATE | True | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| margin (computed) | CL-A-WINDOW-GATE | 288.127 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| claim value | CL-A-CNBETA | 0.204 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| constraint | CL-A-CNBETA | True | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| margin (computed) | CL-A-CNBETA | 580 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |
| claim value | CL-A-VIB-LOW-LIMIT | 94.2917 | None | UNREAD | DaVinci: GET failed on 3 passes (rate limit or server) |

## 5. Calculations: live, stored, skipped (all 90 in graph.json)

| Calc | Function | Treatment | Reason |
|---|---|---|---|
| CALC-A-MASS-PRED | mass_pred | LIVE | Math.js equation over attributes |
| CALC-A-CUTS | cuts_required | LIVE | Math.js equation over attributes |
| CALC-A-STRUCT | structure_mass | SKIPPED | sums CAD group masses over part lists (array logic) |
| CALC-A-CG-TRIM | cg_trim | LIVE | Math.js equation over attributes |
| CALC-A-SM | static_margin | LIVE | Math.js equation over attributes |
| CALC-A-CG-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-CG-HI-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-CG-LATERAL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-TW-GATE | tw_at | SKIPPED | APC prop-table interpolation and hot / sag thrust model (prop_a.py); table lookup, not closed form |
| CALC-A-TW-PRED | tw_at | SKIPPED | APC prop-table interpolation and hot / sag thrust model (prop_a.py); table lookup, not closed form |
| CALC-A-WINDOW-MASS | window_mass | SKIPPED | solves for the window-edge mass numerically (prop_a.py); numeric search |
| CALC-A-MOTOR-I | motor_current_capped | SKIPPED | motor and prop operating point solve at the duty cap; iterative |
| CALC-A-ESC-REQ | esc_required | SKIPPED | depends on the iterated motor-current solve (CALC-A-MOTOR-I); not closed form |
| CALC-A-CRUISE-NEED | cruise_need | LIVE | Math.js equation over attributes |
| CALC-A-ENDURANCE | endurance | SKIPPED | tabulated prop model (APC table interpolation, hover and cruise power solve in prop_a.py); not closed form |
| CALC-A-FENCE | fence_bound | LIVE | Math.js equation over attributes |
| CALC-A-STALL | stall | LIVE | Math.js equation over attributes |
| CALC-A-STALL-PRED | stall_pred | LIVE | Math.js equation over attributes |
| CALC-A-YAW | yaw_authority | LIVE | Math.js equation over attributes |
| CALC-A-YAW-Q-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-WIND-LEAN-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-WIND-OUTPUT-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-WIND-CAP-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-CNBETA-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-TIPOVER-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-ROLL-141-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-ROLL-GATE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-PITCH-USE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-FLUTTER-LINE | flutter_line | LIVE | Math.js equation over attributes |
| CALC-A-FLUTTER-ELEVON-NOM | lowest | SKIPPED | minimum over a set of stored corner results (array logic, not one equation) |
| CALC-A-FLUTTER-ELEVON-HOT | lowest | SKIPPED | minimum over a set of stored corner results (array logic, not one equation) |
| CALC-A-FLUTTER-ELEVON-COLD | lowest | SKIPPED | minimum over a set of stored corner results (array logic, not one equation) |
| CALC-A-FLUTTER-HALF-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-FLUTTER-WING | wing_flutter_lowest | SKIPPED | minimum over corners and sensitivity runs of FE results (array logic over stored results) |
| CALC-A-DIVERGENCE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-REVERSAL | lowest | SKIPPED | minimum over a set of stored corner results (array logic, not one equation) |
| CALC-A-GUST-N-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-SPAR-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-BOND-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-ARM-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-CUP-HEADPULL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-CUP-STRIKE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-CUP-PLATE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-CUP-HOLE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-CUP-BOND-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-ARM-BLADE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-FATIGUE-HUBWALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-FATIGUE-ARM-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-RIB-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-FIN-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-MS-PACK-CRASH-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-BRIDGE-TAU-F2 | bridge_tau | LIVE | Math.js equation over attributes |
| CALC-A-BRIDGE-TAU-S2 | bridge_tau | LIVE | Math.js equation over attributes |
| CALC-A-LANDING-STROKE-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-FOAM-SPAR-BOND-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-FOAM-FIN-SLOT-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-FOAM-TRAY-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-FOAM-SERVO-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-FOAM-CAP-PEEL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-VIB-LOW-LIMIT | vib_low_limit | LIVE | Math.js equation over attributes |
| CALC-A-VIB-HIGH-LIMIT | vib_high_limit | LIVE | Math.js equation over attributes |
| CALC-A-VIB-LOW | highest | SKIPPED | maximum over a set of stored results (array logic, not one equation) |
| CALC-A-VIB-HIGH | lowest | SKIPPED | minimum over a set of stored corner results (array logic, not one equation) |
| CALC-A-VIB-IN-BAND-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-VIB-FC | highest | SKIPPED | maximum over a set of stored results (array logic, not one equation) |
| CALC-A-VIB-GM | lowest | SKIPPED | minimum over a set of stored corner results (array logic, not one equation) |
| CALC-A-VIB-GM-SHIFT | gm_shifted | SKIPPED | gain-margin analysis of the frequency model with shifted modes (external script) |
| CALC-A-HORN-RIB-FOAM-HOLD-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-HORN-RIB-FOAM-STALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-ELEVON-TORSION-FOAM-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-HORN-BLADE-HOLD-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-HORN-BLADE-STALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-HORN-BEARING-HOLD-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-HORN-BEARING-STALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-ROD-LEG-STALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-ROD-COLUMN-STALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-HORN-SHEAROUT-STALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-KEEPER-BRIDGE-STALL-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-SERVO-SPEED-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-LINKAGE-FREEPLAY-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-SERVO | servo_factors | SKIPPED | servo torque factor over hinge and load tables from the mechanism model (table / array logic) |
| CALC-A-COST | bom_cost | SKIPPED | row table with per-row flags and a +30 % bump (bom_a.py totals); table logic |
| CALC-A-SCHED | schedule | SKIPPED | gate-scheduling model (schedule_a.py); calendar logic, not one equation |
| CALC-A-BOX | box_fit | SKIPPED | max over three sorted box dimensions from an array parameter (array indexing and sorting) |
| CALC-A-COLL-COUNT-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-COLL-DEPTH-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-WIRE-ENDS-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-WIRE-FOLDS-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-ASSY-STEPS-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |
| CALC-A-ASSY-PARTS-READ | read_value | STORED | stored analysis result read from its evidence file; no equation in graph.json |

## 6. Claims not given a constraint

- CL-A-CRUISE-RADIUS: no comparison limit
- CL-A-FLUTTER-LINE: no comparison limit
- CL-A-FLUTTER-HALF: no comparison limit
- CL-A-VIB-LOW-LIMIT: no comparison limit
- CL-A-VIB-HIGH-LIMIT: no comparison limit
- CL-A-HORN-RIB-COUPON: no numeric value
- CL-A-HORN-STALL-STEP: no numeric value
- CL-A-ELEVON-TORSION-COUPON: no numeric value
- CL-A-HORN-STALL-BENCH: no numeric value
- CL-A-COST-MARGIN30: no comparison limit
- CL-A-COST-BUDGET: no comparison limit
- CL-A-SCHED-SENS: no comparison limit

## 7. Usage (AI spend)

- before: {'usd': 49.060351, 'events': 1093, 'asOf': '2026-11-09T07:22:13.141Z'}
- after: {'usd': 49.060351, 'events': 1093, 'asOf': '2026-11-09T07:22:13.141Z'}
- The asOf date did not move, so this is no change observed, not proof of $0. The per-object indexing charges seen on earlier imports (findings s Spend correction) are not in this feed. No agent message, no tool invoke, no prompt was sent.

## 8. Token check

The token is read from the environment or the git-ignored `.env` and is never printed or written. Check: the git grep for a token-shaped string (the key prefix, then an underscore, then 12 or more letters and digits) over tools and docs must return nothing.

## 9. Known limits

- Equations are live only for the closed-form set in section 5. The stored results keep their evidence file as a text reference (documentation), not a live link.
- Relationships cannot be created over REST: requirement links are the parent of the constraint (or the Claims package when a claim has no requirement).
- Math.js has no numerical search: window_mass, endurance, tw_at and motor current stay stored results or skipped.
- Assumption and source references are reference objects with documentation; their value attributes exist only for numeric assumptions.


## Lead status, AM-099 combined branch (2026-12-02, written by the lead after the script runs)

Branch `concept-a-snapshot-fc08af93` (GitHub commit fc08af93, PR #13), one branch for data + verification + CAD. Records: `redesign/qp/A/mechanism/out/AM099_data/`.
- Verification layer: 862 of 862 posted, 0 failed writes; tree lists 844. Run 8's six mismatches had three causes: rpm in DaVinci is angle / time, so `to(rpm, Hz)` fails; `% chord` is not a unit; a `%` limit evaluates to 0.05 against a plain claim value.
  - Fix (run 9): the vibration limit is computed from a plain rpm number. Claims in %, % chord and 1/rad store value and limit as plain numbers, with the limit as a documented literal.
  - The 18 changed objects were posted under new ids (key + "#r9", `REV` in davinci_verify_a.py; tools/davinci_verify_patch.py) and committed (201). Deleting and re-posting under the same id in one commit had left the old objects.
  - 5 superseded objects of CL-A-WINDOW-GATE / CL-A-CNBETA could not be deleted (HTTP 500).
- Read-back after run 9: all 14 rows of the changed claims are UNREAD (GET failed on 3 passes); the other 284 rows were read. **The fix is not verified yet.**
- Geometry: 129 part STEPs + the lite whole aircraft; the tree lists 130 geometries. The whole-aircraft package was uploaded before the last 38 parts, by the order of the resume passes. After them the CAD geometry childrenCount reads 10 again (11 right after the whole-aircraft upload). The listing bug recurs whenever children are added after it.
- Data import: all objects re-posted HTTP 201 on the second run, but every import commit returned 500, and the tree does not list the import package.
- DaVinci was unhealthy during the run: "Failed to commit" 500s, 409 commit-lease conflicts, 503 PROJECT_NOT_READY and "OPEN_PROJECT_FAILED ... start-instance failed: 500". AI spend unchanged ($49.060351, usage asOf 2026-11-09).
- To finish when the service is healthy:
  1. re-run the data import and commit;
  2. delete the "Whole aircraft" package geometry and upload it again as the last object, then check childrenCount 11;
  3. run `davinci_verify_a.py --verify-only` (expect 0 mismatches).
