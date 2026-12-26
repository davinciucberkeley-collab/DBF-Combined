# T-365: torque from the leaning motors, checked independently (2026-12-24)

## Result

The gain-margin code does not use the torque the airframe gets.

| Hover axis | Real / code | Effect on the stored margin |
|---|---|---|
| Pitch (about span, y) | 1.12 | overstated. FAILS the 2.0 limit: about 1.86 |
| Roll (about belly, z) | 0.88 | understated. About 2.37 |
| Yaw (about nose, x) | 0.99 | correct. About 2.16 |

The margins are EST. They rest on the same FE, lag and delay estimates as the sweep. Only the torque factor is changed.

I derived the torques before I read the T-365 ledger row and the two T-365 scripts in `T347_sims/`. They agree with that row (1.12 and 0.88, pitch about 1.86).

Paths below are under `redesign/qp/A/` unless they start with `docs/`.

## 1. Torque per newton from the real thrust line

Inputs:
- Hub points PRP-001 (motor) and PRP-002 (propeller): `mechanism/out/T336_sims/cad_part_table_final.json`.
- Flying CG: x = 0.02706 m, z = 0.00703 m (`sitl/cad_mass.json`, "flying").
- Stations y 0.228, z 0.156 m (same file). Lean 17 deg, CSENSE (`cad/amodel/common.py`).

Thrust direction is the line from the motor point to the propeller point. CAD axes: x aft, y right, z to the back.
- UR: (-0.957, +0.166, -0.239). UL: (-0.957, -0.166, -0.239).
- LR: (-0.957, +0.166, +0.239). LL: (-0.957, -0.166, +0.239).
- Each leans 16.9 deg, at right angles to the arm.

Torque = (hub - CG) cross direction. For UR, motor point (-0.1141, 0.2331, 0.1485):
- Arm from CG: (-0.1412, 0.2331, 0.1415).
- About x: 0.2331 x (-0.2392) - 0.1415 x 0.1656 = -0.079.
- About y: 0.1415 x (-0.957) - (-0.1412) x (-0.2392) = -0.169.
- About z: -0.1412 x 0.1656 - 0.2331 x (-0.957) = +0.200.

Mean size over the four motors, in N m per N:

| Axis | Thrust line only | With propeller reaction torque (0.0145 m per N, `T089_report.md` s1.1) | Code arm (`sitl/fu_cage.py` line 25) |
|---|---|---|---|
| Pitch | 0.174 | 0.172 | 0.156 |
| Roll | 0.201 | 0.197 | 0.228 |
| Yaw | 0.080 | 0.094 | 0.0953 |

Why they differ from the station distances:
- The thrust along the nose axis is only cos 17 = 0.956 of the thrust.
- The sideways part (0.29 per N) acts about 0.105 m ahead of the CG.
- In pitch it adds: 0.156 x 0.956 + 0.105 x 0.241 = 0.175.
- In roll it subtracts: 0.228 x 0.956 - 0.105 x 0.165 = 0.201.

## 2. What the code assumes

- `sitl/fu_cage.py` line 123: `kt = 2 x TFULL x scale x r["arm"] x kscale`. The arm is the bare station distance. There is no cos 17 and no sideways lever.
- `mechanism/out/T091_data/t091_lib.py` `axis_case` (`sg`), and `fu_cage.py` lines 169-170: the pitch and roll motor pattern is a fore-aft force of 1/(4 arm) per motor. It is meant to be 1 N m.
- `fu_cage.py` lines 84-87: the FE then adds the sideways forces. So "1 N m" of demand really gives 1.176 N m in pitch and 0.918 N m in roll on the FE airframe (computed here).
- `axis_case` returns `inv_I`, the rigid gain. It already holds that factor k. So `I_fe = 1/inv_I` is the true inertia divided by k (pitch 0.0330 against 0.0388 kg m2).
- `mechanism/out/T115_data/t115_lib.py` `gm_node`, lines 110-142: `I_t` = CAD inertia x mass growth + (I_fe - base_I), and `ks = I_fe / I_t`. `ks` goes in as `kscale`.
- The rigid loop gain is kt x inv_I = 2 TFULL arm / I_t. The factor k cancels. This line is where the lean forces are lost.
- The true value is 2 TFULL cos 17 arm k / I_t. So real / code = cos 17 x k. The same factor applies to every flexible mode.

| Axis | cos 17 x k, from the FE (CG x 0.031 m) | Hand value, CAD CG, thrust line only | Hand value with reaction torque |
|---|---|---|---|
| Pitch | 1.124 | 1.117 | 1.102 |
| Roll | 0.878 | 0.880 | 0.865 |
| Yaw | about 0.99 (hand) | 1.00 | 0.99 |

- The FE factors were run on the two tasks that set the stored pitch and roll minima (stiffness "hi"). Both gave 1.124 and 0.878.
- The FE adds reaction torque only about x (line 87). Its parts about y and z are missing. They would lower both ratios by 1 to 2 %.
- Yaw is right because `sg` for yaw has cos 17 and its arm is rho sin 17 + KQ.

## 3. Does anything else compensate?

No.
- Thrust scale 0.77 / 1.0 / 1.25 (`mechanism/out/T089_data/t089_gm.py`, TSCALES) is applied to all axes alike. It is a spread, not a correction.
- 0.77 matches the sagged, hot pack value 0.767 (`sitl/a_plant.py` line 16).
- For 1.25 I found no stated reason. The reports and `redesign/review/QP-3/STRUCTURES.md` line 281 give it only as part of the pass rule "thrust x0.77-1.25". Reading it as thrust uncertainty is my inference (EST). It must not also be spent on a known geometry error.
- Inertia factors (flying over CAD, mass growth) change the inertia. They do not put k back.
- Gain scale 0.95 on pitch and roll (`mechanism/out/T347_sims/vibgm_t347.py`, GS) is the real gain in `A.param`. It is checked by an assert. It is not a correction.
- `T089_report.md` says nothing about the lean in the pitch or roll arm. It names only the yaw arm (s1.1). `t115_lib.tw` uses cos 17 for thrust to weight only.

## 4. Consequence for the T-347 margins

Source: `mechanism/out/T347_sims/r_t347.jsonl` (field `hntch`, 432 records) and `summary_t347_fine.txt`. The whole loop gain scales by one number, so real margin = stored margin / factor.

Minimum on the 300-point grid, by mode-frequency scale:

| Axis | x0.8 stored / real | x1.0 stored / real | x1.2 stored / real |
|---|---|---|---|
| Pitch (/1.124) | 3.27 / 2.91 | 2.09 / **1.86** | 2.48 / 2.21 |
| Roll (/0.878) | 2.30 / 2.62 | 2.09 / 2.39 | 2.37 / 2.70 |
| Yaw (/0.993) | 2.19 / 2.21 | 2.44 / 2.46 | 2.26 / 2.28 |

Fine-scan minima (30 worst tasks):

| Axis | Stored | Real | Limit 2.0 |
|---|---|---|---|
| Pitch | 2.088 | 1.86 | FAIL |
| Roll | 2.083 | 2.37 | pass |
| Yaw | 2.162 | 2.18 | pass |

- 12 of 432 records fall below 2.0 in pitch.
- With the most favourable pitch factor (1.102) the minimum is 1.89. It still fails.
- To reach 2.0, pitch P, I and D together need to be about 0.92 of today's values or less (2.088 / 1.124 / 2.0 = 0.93). New gains have to be flown before they are taken.
- Older gain-margin values from the same method (2.119 and 2.13 in `CLAUDE.md`) carry the same factors. EST: not re-run here. The D-282 roll gain cut answered a roll fail that this factor does not support.

## 5. The flight simulation (`sitl/a_plant.py`)

- Lines 104-111 put the motors at x = 0.1505 m ahead of the CG (the propeller plane) with y 0.228 and z 0.156. The 0.19 and 0.13 are multiplied by arm = 1.2 (`sitl/run_fwd.py` line 76).
- Lines 172-192 apply the leaning thrust and the full reaction torque vector. The directions and signs match the CAD.

| Axis | a_plant | Real (section 1) | a_plant / real |
|---|---|---|---|
| Pitch | 0.183 | 0.172 | 1.06 |
| Roll | 0.190 | 0.197 | 0.96 |
| Yaw | 0.095 | 0.094 | 1.00 |

- So the flight simulation has the lean. It is close, but not exact.
- Cause: at the propeller plane the real thrust line has moved sideways from the station, to about y 0.236, z 0.145 m (EST, from the 17 deg line). `a_plant.py` keeps the station values there.
- The effect is that the simulated pitch loop gain is about 6 % high (the safe direction for a stability check) and the roll gain about 4 % low.
- This covers the `fwd=1` path only. The older hover path (lines 225-238) was not compared.

## Not checked

- No flight simulation was run. No margin was re-swept. One FE solve was made for each of the two tasks named in section 2, on one processor.
- Motor lag (40 ms), delay (4 ms) and the FE stiffness are still EST.
