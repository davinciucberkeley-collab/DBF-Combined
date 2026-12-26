# T-347: flight-controller vibration and rate-loop gain margin on the settled aircraft

2026-12-24. Paths: `A/` = `redesign/qp/A/`. `S/` = `A/mechanism/out/T347_sims/`. EST = estimate.

## Status: the gain margins of this report are NOT VALID; the vibration result stands (T-365, 2026-12-24)

- The gain-margin code (`sitl/fu_cage.py`, used the same way since T-089) rescales the FE model so that 1 N m of demand gives exactly 1 N m on the airframe. The leaning motors give more in pitch: 1.12 N m, and less in roll: 0.88 N m (`S/check_arm_t365.py`, one FE case: 1.1756 and 0.9178, times cos 17 deg for the thrust direction).
- **Corrected by that factor: pitch about 1.86, a fail against 2.0; roll about 2.38; yaw unchanged at 2.19.** Every pitch gain margin quoted before (2.667 at D-286, 2.094 here) is too high by the same 12 %. The smallest margins of the older rounds, 2.13 and 2.119, were roll margins; for roll the old factor was 12 % too low (review T-385, M4).
- **Computed again with the torque of each FE model:** `S/gm_t365.py` (worst cases, three axes) and `S/pit_full_t369.py` (pitch, all 432 tasks, 9,216 records).

| Axis | Lowest gain margin, limit 2.0 | Setting |
|---|---|---|
| Pitch, before | **1.856, fail** at 88 Hz | `Q_A_RAT_PIT_FLTD` 60 Hz |
| Pitch, now | **3.009** at 70.6 Hz; 0 records under 2.1 | `Q_A_RAT_PIT_FLTD` 20 Hz (D-296), gains unchanged |
| Roll | 2.373 | unchanged |
| Yaw | 2.162 | unchanged |

- The limiting mode is a bending mode of the frame at 88 Hz, above the rocking of the controller on its pads (70 to 78 Hz). The D-term carries it, so its filter is the cure. Slow phase margin 54.4 -> 54.2 deg, 5.3 ms more delay on the D-term only.
- Lower gains also raise the margin (2.183 at x 0.85) but the aircraft then swings further past vertical at the hand-over back to hover (T-368). Not taken.
- **These margins are for the hover only. No margin exists for the hand-over with airflow** (review T-385, minor 2). In the first seconds after the switch to forward flight and after the return command the aircraft does 15 to 17 m/s, and the elevons work in the same loop as the motors. The loop model has no airflow and no elevons. What stands for that part of the flight are the simulated flights, which have both but no bending frame. The first transition flights are therefore logged at the full rate and read for oscillation before the next one.
- Lowest slow phase margin over the thrust and damping spread: 51.2 deg (before 51.7); the 54.2 deg above is the nominal case.
- The table below is the first run with the wrong torque, kept for the record. Its vibration row is valid.

| Quantity | Worst of 432 cases | Limit | Margin | Case | Before (parameter file: 1.9625 kg run, D-280 / D-282) |
|---|---|---|---|---|---|
| Vibration at the flight controller | 25.36 m/s2 | 30 | 15.5 % | pack at the flying stop, 6061 hub, nominal pad, 6,025 rpm, 0.5 % damping, masses not grown | 25.11 |
| Gain margin, pitch, WRONG torque (see status) | 2.094 | 2.0 | **4.7 %, thin** | flying stop, lower cell, 6061 hub, rigid mount row, throttle 0.50 | 2.13 |
| Gain margin, roll, WRONG torque (see status) | 2.094 | 2.0 | **4.7 %, thin** | flying stop, lower cell, PETG hub, nominal pad, throttle 0.42 | 2.13 |
| Gain margin, yaw, WRONG torque (see status) | 2.194 | 2.0 | 9.7 % | modes shifted -20 %, forward stop, soft pad, throttle 0.42 | 2.16 |

- All 432 cases pass both limits. The smallest margin with every mode shifted by 20 % either way is 2.194 (yaw).
- **The grid step of the gain search is 1.55 %.** Pitch and roll show the same 2.0945 because both land on the same grid point. The fine pass gives the real figure; earlier it moved the worst roll value from 2.13 to 2.119.
- Everything rests on estimated pad stiffness and damping. Bench test TP-10b step 7b decides.

**Inputs changed while it ran.** The sweep ran from 02:33 to 05:32. `A/sitl/cad_mass.json` and `A/A.param` were written again at 04:43. The governing vibration case and the governing pitch case were run again on the files after that change (`S/recheck_t347.jsonl`): 348 values each, largest difference 5.3e-6. The sweep stands for the final files.

## 1. How it was run

From the repo root, in Git Bash:

```
cd redesign/qp/A/mechanism/out/T347_sims
python -B -I vibgm_t347.py r_t347.jsonl 6 > run_t347.log 2>&1
```

- It skips finished tasks and drops a half-written last line. Both were tried with one task (`1 tasks 0 to run`).
- The script sets the BLAS threads to 1 and the other environment values itself.
- Time: 3.0 hours at 6 workers (02:33 to 05:32). The one trial task took 398 s on a busy machine (`S/r_t347.jsonl`, key `s`). The control task, with one FE solve instead of two, took 150 s (`S/control.jsonl`).
- If `A/sitl/cad_mass.json`, `A/A.param` or the CAD model changes first, delete `S/r_t347.jsonl` and start again.

Then run the summary and the refinement:

```
python -B -I summary_t347.py r_t347.jsonl t347.json
T347_FINE=1 python -B -I vibgm_t347.py fine_t347.jsonl 6 worst10.json
python -B -I summary_t347.py r_t347.jsonl t347.json fine_t347.jsonl
```

The first command writes `worst10.json`: the ten worst tasks of each axis. The second refines them as `t152_rollgain_d286.py` did.

## 2. Control with the old settings

The runner in old mode was run on a copy of the tree at commit a77e7de4 (2026-12-08).
It reproduces `A/mechanism/out/T151D_data/r_full.jsonl` with **largest difference 0** (`S/control_t347.txt`):

- task: D30b+ fly, nominal cell, 6061 hub, stiff pad, hi corner
- 36 forced-response values and 216 gain margins compared
- worst vibration of the task 25.111 m/s2, the stored 25.11

The control proves the FE and gain-margin chain. It does not test the new overrides, which old mode skips.

## 3. What the FE model typed in, and what the runner overrides

| Item | In the chain | Used now | Source |
|---|---|---|---|
| Pack, "fly" rows | forward stop + `TRIM` (now 37 mm, the end stop) | forward stop + `TRIM_FLY` 35 mm | `A/cad/amodel/common.py` |
| Pack, "fwd" rows | forward stop, read from the CAD | unchanged | same |
| Tray mass in `add_pack` | typed 13.3 g | 14.51 g (CGE-008) | `A/structures/fe_a.py` |
| Predicted mass | 1.9788 kg | 1.9810 kg | task brief |
| Inertia file and basic mass | read from `cad_mass.json` | current file, 1.71615 kg | `A/sitl/cad_mass.json` |

Not overridden:

- **Harness lump.** The FE does not place it at x 42.8 or x 6.8 mm. `HRN-001` is part of one lump on the spar centre node (`T084_data/t084_modes_probe.py`). The harness move is therefore not in this model.
- **Tray length.** The FE tray is a beam from the hub aft face to the pack centre, so it follows the pack. The "tray 24" in the case names is a 24 mm width, not a length.
- **Pad patch on the hub collar.** It stays at its drawn place (EST), as in earlier rounds.

Gains are unchanged from `A/A.param`: the runner checks roll, pitch and yaw P, I, D, the roll and pitch D filters and both notch settings, and stops if they differ.

## 4. Two choices inherited from `gm_t336.py`

- **Mass growth.** All FE masses are scaled by 1.15433 to reach 1.9810 kg. Vibration is computed both with and without this, because the old 25.11 was without it.
- **Inertia factor.** `gm_t336.py` scales the inertia to the flying pack position (pitch 0.979, roll 0.993). The FE already moves the pack in the "fly" rows, so this counts the move twice there. The result is a lower, safer margin: pitch is about 2.3 % low and roll about 0.7 % low (`S/r_t347.jsonl`, key `I`).
- Each record stores both inertia values. The summary prints `gm_flying` (with the factor) and `gm_alt` (without).

## 5. For `A/proofs/gen_params_a.py` (file not edited)

Values from the full sweep (`S/t347.json`):

| Key (about line) | Old value | New value from `S/t347.json` |
|---|---|---|
| `vib_fc_ms2` (297) | 9.48, 15.72, 8.61, 13.84, 13.12, 25.11 | 9.83, 16.72, 10.04, 17.15, 13.28, 25.36 (masses not grown, the larger) |
| `gm_nominal` (298) | 2.33, 2.23, 2.13, 2.48, 2.26, 2.13, 2.37, 2.16, 2.16 | 2.481, 2.297, 2.095, 2.599, 2.333, 2.095, 2.481, 2.481, 2.443 |
| `gm_shifted` (299) | 4.39, 3.48, 2.6, 3.38, 2.64, 2.13, 2.26, 2.37, 2.37 | 6.349, 5.613, 3.274, 4.524, 3.078, 2.297, 2.193, 2.406, 2.481 |
| `gm_shifted_up` (300) | 2.68, 2.68, 3.22, 2.52, 2.48, 2.52, 2.16, 2.44, 2.48 | 2.481, 2.481, 2.52, 2.443, 2.369, 2.369, 2.481, 2.262, 2.262 |

- Vibration order: kd, nom, hi, each at 1 % then 0.5 % damping. Gain order: pitch, roll, yaw, each kd, nom, hi.
- The notes of these four keys name the 1.9625 kg runs and need to name this run.

One correction to the brief: 2.119 and 2.014 are both **roll** margins, with the x 0.95 and the old roll gains (`D286_sims/t152_rollgain_d286_stdout.txt`). The refined pitch value there is 2.667.
