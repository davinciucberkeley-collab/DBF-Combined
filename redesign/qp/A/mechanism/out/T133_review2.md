# T-133 / D-274 second review: FC vibration fix after the review fixes (fresh reviewer, 2026-12-05)

**Verdict: NOT VERIFIED, because one validator could not run.** The content checks found no blocking defect:
- M1-M4 are fixed in the files and the fixes are correct;
- every number traces from `p3.json` to the claims, A-P10, TP-10b, D-274 and CLAUDE.md;
- the SITL re-runs are recorded against their earlier values and limits, and the INS_HNTC2 read-back is confirmed in the binary log.

The one gap is `python -I redesign/qp/A/proofs/run_all.py`. Both attempts stopped with `FileNotFoundError: ...\cad\out\report.json`, because the conductor's refresh is regenerating `cad/out`. Under the reviewer stop rule I cannot score the proof chain myself. **T-133 becomes VERIFIED when the conductor's post-refresh run_all exits 0 with fails 0 and shows CL-A-VIB-FC 29.79, CL-A-VIB-GM 2.06, CL-A-VIB-GM-SHIFT 2.13, CL-A-PITCH-USE 0.55 and CL-A-COST-TOTAL 1,983.** No content change is needed for that. The minor findings n1-n7 should be fixed, but none of them blocks.

Scope: the uncommitted T-133 diff against HEAD ac26be5c.
- Not run, by the brief: the 3-D gates, `tools/refresh.py`, FE 72-case runs and SITL.
- Generated pages under `redesign/site` were not judged.
- Criteria (LOCAL.md mapping): the brief's items 1-6, `REQUIREMENTS-A.md` A-P10, the `CLAUDE.md` hard constraints and working rules, `docs/reference/REVIEW-STYLE.md`, and AM-030.

## Validators (run 2026-12-05)
| Validator | Result |
|---|---|
| `python -I redesign/qp/A/proofs/run_all.py` | **Could not run**, twice: `gen_params_a.py:40` reads `cad/out/report.json`, which is absent while the refresh runs (`ls cad/out/report*.json` lists only the pose / linkage reports). This is not a T-133 defect. The builder's report records the same condition on its first attempt (`T133_report.md`, Review fixes, checks run). |
| `python -I redesign/qp/A/bom_a.py` | `Total 1,983.42`, `Margin 16.58`, crash reserve 348.47, unverified lines 18 of 57; G7 FAIL (+30 % margin -94.33), unchanged in kind from before T-133. |
| `python -I tools/check_mfg_strategy.py` | `PASS: 57 BOM lines, goods $1411.45, 13 scenarios` |
| `python -I tools/ledger_audit.py` | `126 requirements, 133 tasks ... 0 errors` |
| Own recomputation from `T133_data/p3.json` | Details under item 2. |
| Own byte scan of `sitl/runs/T133_h60/logs/00000001.BIN` (PARM records) | Details under item 3. |

## Fixed / not fixed (first review findings)
| Finding | Status | Evidence (file:line) |
|---|---|---|
| M1 notch Q | **Fixed** | `sitl/fu_cage.py:32-36` `ap_notch_q` implements the firmware formula. `:39` `NOTCH_D274 = (120, ap_notch_q(120, 40), 10^(-30/20))`. `T133_data/t133_filt.py:18` `nt` uses `FC.ap_notch_q` (the env switch `T133_NOTCH_Q=fbw` only reproduces the old records). The `A.param:229` comment says firmware Q. My derivation agrees: Q = 2.7273 (below). p3 evidence: see n1. |
| M2 bench band | **Fixed** | `TEST-PLAN-O4B.md:311` (7b) now has 0.035 <= zeta <= 0.14 (delta 0.22-0.89) on every fitted mount mode. Rotations come from a corner tap and the gyro ring-down, else are ASSUMED equal to the translational value, with the reason. A set at opposite ends of the ranges is re-run. Stale text remains in one claim: n3. |
| M3 pad modulus | **Fixed** | D-274 (`CHANGE-LOG.md:985`), 7b, `T133_screen.md:537-562` and `gen_params_a.py:211-212` give Gent 1.142 (caveat), BS 903 0.731, Qi 1.161, and +-5 points 0.92-1.40 MPa. The BS 903 variant D30b was added to p3 and the claims take the worst of both variants. The under-2.5 mm action exists. The cut-size rationale is stated wrongly: n2. |
| M4 residual risks | **Fixed** | (a) sweep start / family B and (b) spin-up are in D-274 "Residual risks", the CL-A-VIB-FC how text (`claims_a2_struct.py:168`), the gen_params note (`:211`) and A-P10. (c) The 12 forward-flight runs and the D-255 roll run were re-run (`T133_sitl.md` s4), and D-274 notes were added to five a1 claims (`claims_a1_flight.py:321, 325, 341, 344, 348`). (d) Read-back confirmed (item 3). |
| m1 | **Fixed** | `bom_a.py:15`: the SHIP comment explains why eBay is no longer charged. |
| m2 | **Fixed** | `REQUIREMENTS-A.md:10` A-U1: D-274 BOM $1,983.42 / +$16.58. |
| m3 | **Fixed** | The T-091 / T-089 scripts read `A_PARAM_D191_ORIG` (`t091_lib.py:134, 151, 183, 211`; `t089_gm.py:69`; `t089_gm_am084.py:69`; `t089_sens.py:23, 32, 42`). `t115_lib.py:119` defaults to `_ORIG` unless `FC.A_PARAM_GM` is set. A grep of `redesign/` finds no other script reading the edited `A_PARAM_D191`. |
| m4 | **Fixed** | `T133_screen.md:39`: "about 5x worse [family A] ... about 2.6x worse [family B]". |
| m5 | **Fixed** (comment level) | `A.param:229`: read the values back after loading, load twice and reboot. There is still no pre-flight parameter-check table in TEST-PLAN (stated in `T133_report.md`, Not done). |
| m6 | **Fixed** (by the conductor) | `CLAUDE.md:34-40` now has the silicone 30A pads + notch + FLTD 20 (D-274), "0 claims fail", 29.79 vs 30, typical 20.66, gain margin 2.06 vs 2.0, BOM $1,983.42 / $16.58, reserve $365.05. The old "gain margin 2.16" is gone. |

## Checks by brief item

### 1. M1: notch Q from the source
- Source: https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/Filter/NotchFilter.cpp, read 2026-12-05.
- The relevant lines:
  - `octaves = log2f(center / (center - bandwidth/2)) * 2`;
  - `Q = sqrtf(powf(2, octaves)) / (powf(2, octaves) - 1)`;
  - `A = 10^(-att/40)`;
  - `alpha = sin(omega) / (2Q)`, `b0 = 1 + alpha A²`, `a0 = 1 + alpha`.
- For 120 / 40:
  - oct = 2 log2(120 / 100) = 0.52607;
  - 2^oct = 1.4400, sqrt = 1.2000;
  - **Q = 1.2000 / 0.4400 = 2.7273**.
- Centre depth: A² = 10^(-30/20) = 0.0316, the same as the model.
- Both `fu_cage.ap_notch_q` (python: 2.7272727) and `t133_filt.nt` use this. **Correct.**
- p3 log: `p3.log` reads `XP -0.0370 X_FLY -0.0080 MOUNT_LUMP True 288 tasks / done 1797 s / EXIT 0`.
  - The pack is at -37 / -8 mm.
  - MOUNT_LUMP True occurs only with A_FC_SOFT=0 (`t133_s13.py:60`).
  - **The header does not print the notch Q** (n1).

### 2. Numbers trace (own script over all 288 records of p3.json)
`p3.json` holds 4 x 72 records:
- `D30 | fly`, `D30 | fwd`: nine rows each;
- `D30b | fly`, `D30b | fwd`: three rows each.

| Quantity | Own recomputation (max / min over every case, row, stop, both variants, both structural zeta, sweep and window) | gen_params / claims | A-P10 / TP-10b / D-274 / CLAUDE.md |
|---|---|---|---|
| Worst FC vibration | **29.794 m/s2**: D30b, fly, zeta 0.14 x1.1, nominal / 6061 / pad stiff, hi, structural 0.5 %, sweep, 6,025 rpm. D30 at the same row gives 29.79 (mk_p3). | `gen_params_a.py:211` vib_fc 29.79; CL-A-VIB-FC how text 29.79 | 29.79 in all four |
| Typical (D30 zeta 0.07 x1.0) | 20.657 | 20.66 | 20.66 (D-274, A-P10, CLAUDE.md) |
| Min GM, nominal modes | **2.062** (roll, D30 fly, zeta 0.14 x0.9, hi) | `gm_nominal` min 2.06 (`:212`) | 2.06 everywhere |
| Min GM, -20 % | 2.160 (yaw, D30 fwd, zeta 0.035 x0.9, kd) | `gm_shifted` min 2.16 (`:213`) | 2.16 (D-274) |
| Min GM, +20 % | 2.127 (yaw, D30 fly, zeta 0.035 x0.9, kd) | `gm_shifted_up` min 2.13 (`:214`) | 2.13 (A-P10, D-274) |

- `python -I mk_p3.py p3.json` reproduces the three gen_params vectors exactly as the element-wise minimum or maximum over D30 and D30b.
- BOM total 1,983.42, margin 16.58 (`bom_a.py`).
- One-aircraft reserve 365.05 = 348.47 + 16.58 = 2,000 - 1,634.95 (`MANUFACTURING-STRATEGY.md:110`).
- `out/mfg_strategy.json` has `spend 1634.95` and `reserve 348.47`; the MD labels 348.47 as the rule value. **Consistent.**
- CL-A-PITCH-USE 0.55 vs 0.60 (`gen_params_a.py:189`, `claims_a1_flight.py:348`) matches `T133_sitl.md` s4 (T074 / T074b 0.55).

### 3. SITL
- `T133_sitl.md` s4 lists all 12 D-272 forward-flight runs and the D-255 A1 roll run. s3 lists the 8 hover runs. Each run is given as T133 / D272 and compared with the claim limit.
  - CL-A-ROLL-141 / -GATE keep the record values (62.4 deg/s, 1.50 s), the worse ones. That is conservative and stated.
- SITL-fed parameters in gen_params: lean_belly_5ms_deg, wind_ge85_s, wind_peak, pitch_use_15_worst and roll_a1_* are covered.
  - cn_beta and landing_stroke_mm do not read A.param (s1).
  - wind_cap_s (AM077_h* runs, cap 0.94) is not named in s3. The re-run hover u max is 0.787 < 0.94, so it still holds (n6).
- Read-back, own check: a byte scan of `sitl/runs/T133_h60/logs/00000001.BIN` finds one PARM record each:

  | Parameter | Value |
  |---|---|
  | INS_HNTC2_ENABLE | 1 |
  | INS_HNTC2_MODE | 0 |
  | INS_HNTC2_FREQ | 120 |
  | INS_HNTC2_BW | 40 |
  | INS_HNTC2_ATT | 30 |
  | INS_HNTC2_HMNCS | 1 |
  | INS_HNTC2_OPTS | 0 |
  | Q_A_RAT_RLL_FLTD | 20 |
  | INS_HNTCH_ENABLE | 0 |

  **Confirmed.** The read-back output itself is not saved under `T133_sitl/` (n6).
- `T133_sitl.md:15-17`, the s2 table, still says the forward-flight and roll runs were "not run" (n4).

### 4. TP-10b 7b
| Check | Result |
|---|---|
| Equipment (AM-030) | Only the FC IMU raw batch log, the tap and the laptop fit: planned equipment. **PASS** |
| Damping bounds | Both bounds are present: 0.035 <= zeta <= 0.14, delta 0.22-0.89. Check: delta = 2 pi zeta / sqrt(1 - zeta²) gives 0.220 and 0.888. **PASS** |
| Frequency band | Translations 29.3-35.8 Hz = 32.5 x 0.9 / x 1.1; rotations 68.6-83.8 Hz and 123.5-151.0 Hz. **PASS** |
| Cut and trim | "cut 3.6 mm square ... trim all four equally ... until 29.3-35.8 Hz". Consistent with build step E3e (`cad/a_build_steps.py:714`) and AVN-007 (`cad/amodel/electrical.py:988`: "E 0.73-1.14 MPa ... cut 3.6 mm and trimmed to the TP-10b 7b band (2.87-3.35 mm) ... damping ratio 0.035-0.14"). The SB_E comment (`electrical.py:639`) carries the range and the 0.035-0.14 gate. **PASS** |
| Actions if the band cannot be reached | High side (side under 2.5 mm, E above about 1.40 MPa): stop and re-source. Damping out of range: different material. The low side is missing (n2). |

### 5. Honesty
- **Labels:** the modulus, damping and density are EST (`electrical.py:639`, gen_params `est=True`, 7b). S1 is flag U, and D-274 says "sheet price and stock unverified".
- **Thin margins:** 29.79 vs 30 is stated as the "Thin corner (0.7 % under the limit)" in D-274. The CL-A-VIB-FC card says "the only row above the 15 % margin". GM 2.06 vs 2.0 is in the CL-A-VIB-GM card and D-274.
- **Spin-up:** stated in D-274, the CL-A-VIB-FC card and gen_params as "88.9-208 m/s2 at 1,025 rpm". `spinup_d30.txt` gives a slightly higher zeta 0.14 maximum: n5.
- **Rigid phase margin at the corrected Q:** D-274 states that it was not re-screened. The claim cards do not mention it. **Not blocking**, for the reasons below.

Size of the phase-margin gap. For the analog notch H(s) = (s² + (w0/Q) A² s + w0²) / (s² + (w0/Q) s + w0²), with w0 = 2 pi 120 and A² = 0.0316, the phase is:

| f (Hz) | Phase at Q 3.0 (deg) | Phase at Q 2.727 (deg) | Extra lag (deg) |
|---|---|---|---|
| 1.83 (roll crossover, `filt_screen3.txt:7`) | -0.282 | -0.310 | **-0.028** |
| 2.61 (pitch crossover, `d1*` tables) | — | — | about -0.04 |
| 10 (bound) | -1.552 | -1.707 | -0.155 |
| 20 (bound) | -3.167 | -3.483 | -0.316 |

Small-angle check: the extra lag is about (1 - A²) (f / f0) (1/Q2 - 1/Q1) rad. At 1.83 Hz that is 0.968 x 0.01525 x (0.3667 - 0.3333) = 4.9e-4 rad = 0.028 deg.

The yaw crossover is not printed in the files read. It would have to lie above 20 Hz to lose 0.3 deg, and the rigid loops cross at about 2 Hz. A-P10 has no phase-margin criterion (`REQUIREMENTS-A.md:43`; gen_params has no `pm_min`). The rigid PM (51.1 / 63.4 / 34.7 deg) therefore moves by under 0.1 deg. That is a statement to add, not a re-run.

### 6. Anything the fixes broke
- **Old scripts:** after m3 they read `A_PARAM_D191_ORIG`; there are no stray readers.
- **Aliasing:** `A_PARAM_D274` is the same object as `A_PARAM_D191` (`fu_cage.py:42`). `t133_filt.py:45, 73` clear and refill that dict in place, so inside a T-133 process `A_PARAM_D274` no longer means the flight set (n7). There is no effect on stored results.
- **mfg strategy:** `MANUFACTURING-STRATEGY.md` agrees with `out/mfg_strategy.json` and `check_mfg_strategy` PASS. ledger_audit: 0 errors.

## Findings

### Critical
None.

### Major
None in content. The NOT VERIFIED verdict comes only from the validator that could not run: run_all, blocked by the concurrent refresh (see Verdict).

### Minor (non-blocking)
- **n1 Q is not shown in the p3 run log.** `T133_data/p3.log:1` prints XP / X_FLY / MOUNT_LUMP only. The evidence that p3 used Q 2.727 is indirect but consistent:
  - `fu_cage.py` was modified at 03:56 and `t133_filt.py` at 03:57;
  - p3 ended at 04:27 after 1,797 s, so it started at about 03:57;
  - GM moved 2.09 -> 2.06 while every sweep value stayed the same (R.1).

  Fix: print `NOTCH_D274` in the runner header for future runs.
- **n2 The 3.6 mm cut rationale is inverted, and the low-side action is missing.**
  - `TEST-PLAN-O4B.md:311` ("the section that puts 0.73 MPa at the 29.3 Hz floor") and `T133_screen.md:558` say 3.6 mm is the floor. The same file's table (`T133_screen.md:552`, 0.731 MPa: 3.107-3.598 mm for 29.3-35.8 Hz) shows 3.6 mm puts 0.73 MPa at the **35.8 Hz ceiling**.
  - The procedure still works for E >= about 0.49 MPa: a 3.6 mm pad reads >= 35.8 Hz at 0.731 and about 29.6 Hz at 0.50 (f ∝ sqrt(E) at fixed shape).
  - BS 903 at 25A is 0.50 MPa (own computation from S = 100 erf(3.186e-4 sqrt(E))). That is right at that edge.
  - 7b has no action for a 3.6 mm pad that already reads below 29.3 Hz. Trimming only lowers f. The "re-cut larger" action is in `T133_screen.md` s2.3 but not in 7b.

  Fix: change "floor" to "ceiling" and add "below 29.3 Hz at 3.6 mm: re-cut larger (or a harder sheet), re-tap".
- **n3 Stale text in the claim cards.**
  - `claims_a2_struct.py:168` (CL-A-VIB-FC) still says "TP-10b step 7b (mount modes 29.3-35.8 Hz, zeta <= 0.14)", without the 0.035 lower bound.
  - `:168, 171, 245` cite `T133_data/p2.json` in the first sentence, while the values are from p3.
  - `t133_filt.py:3` docstring still says "q = FREQ / BW".
- **n4** `T133_sitl.md:15-17`: the s2 table still marks the 12 forward-flight runs and the roll run "not run (forward flight, excluded by the brief)". s4 shows they were run.
- **n5** The spin-up range is quoted as "88.9-208 m/s2 (1,025 rpm)" in D-274, gen_params `:211`, CL-A-VIB-FC and REQUIREMENTS. `spinup_d30.txt` rows "zeta 0.140 fly" give 91.97 (D30) / 92.02 (D30b) m/s2 for nominal / 6061 / pad nom / nom at **1,100 rpm**, so the zeta 0.14 maximum is about 92, not 88.9. Information only; the conclusion is unchanged.
- **n6** The read-back evidence is cited only as the `.BIN`. No read-back output or script is saved in `T133_sitl/`. wind_cap_s (CL-A-WIND-CAP) is not named in `T133_sitl.md` s3, although the re-run data (u max 0.787 < 0.94) covers it.
- **n7** `fu_cage.py:42` `A_PARAM_D274 = A_PARAM_D191` is an alias. `t133_filt.py:45, 73` mutate it in place. A copy (`copy.deepcopy`) would keep the D-274 name meaning the flight set.
- **Note:** the phase margin at Q 2.727 was not re-screened. The size is under 0.1 deg at the rigid crossovers (arithmetic above), and A-P10 has no PM criterion. One sentence in the CL-A-VIB-GM card would close it for card readers.

## Non-blocking suggestions (could it be simpler, could anything go)
- **D30b** runs only three rows. Because the vectors take the worst of both variants, the claim already covers it. Its rows move only the rotations by +2 % / -3 %, so a simpler record would keep D30b as a sensitivity note and leave the claims on D30 plus a stated delta. The D30b worst equals the D30 worst (29.79), so nothing would change.
- **gen_params `:211-212`** repeat about 1,500 characters of identical provenance. One shared SRC-A-T133 note would remove the duplication that let n3 go stale.
- **TP-10b 7b** carries the modulus-relation argument. It could keep the band, the decrement formula, the cut / trim rule and the actions, and point to `T133_screen.md` R.2 for the rest.
- **`A_PARAM_D191`** could go back to being the immutable D-191 record, with the D-274 set living only under `A_PARAM_D274`. Then `_ORIG` and the alias (n7) both go.

## Process (no `plans/agent-log.jsonl`; LOCAL.md maps the agent table to ledger rows)
- Ledger `docs/task-ledger.md:143` T-133: owner "O advisor + O builder". `ledger_audit` shows 0 errors.
- Agents seen from the files:
  - builder: phase 2 and the review fixes, `T133_report.md`;
  - first reviewer: `T133_review.md`, NOT VERIFIED;
  - conductor: the CLAUDE.md status and the `electrical.py` text, `T133_report.md` "for the conductor";
  - this second reviewer.
- Models and skills per step are not recorded in the T-133 files read. This is the same process miss under agents-v0.2 / AM-052 (R-GEN-01 skill log) as noted in the first review. I did not open `docs/execution-plan.md` to check whether it is logged there.
- The fix loop followed the standard: a fresh reviewer per batch, and fixes answered finding by finding.

## Sources opened
- https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/Filter/NotchFilter.cpp (read 2026-12-05)
- Repo files cited above at their line numbers.
