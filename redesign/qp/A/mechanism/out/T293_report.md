# T-293 (audit lane S1): simulation and analysis results against the D-288 state (2026-12-22)

Current state used: 1.9788 kg (CL-A-MASS-PRED 1.978814, `proofs/out/graph.json`), span 0.95 m, S 0.2262 m2, flying CG 27.53 mm, NP 45.9 mm EST, D-282 roll gains, notch filters, 40,000 cSt damper fluid, hover budget 141.7 s (hold at 50 m 15 s). Paths are relative to `redesign/qp/A/` unless they start with `docs/` or `redesign/`. Labels: EST = estimate; "not run" = no result.

## 1. Inventory (written before any re-run)

`python -I tools/refresh.py --check` (2026-12-22): 3 targets stale (status, bibliography, explorer), all from ledger / amendment edits; the `sims` target is reported current. That check watches only A.param, sitl/a_plant.py, a_aero.py, run_fwd.py, cad_mass.json and landing_a.py (`tools/refresh.py:183`); it does not see a change of predicted mass, damper fluid, motor model or mission time, so it cannot find the stale rows below.

| Analysis | Script | Last run and output | Inputs changed since | Depends on them? | State | Reason |
|---|---|---|---|---|---|---|
| SITL transition, pitch, gust, Lua (16 runs) | sitl/run_fwd.py | 2026-12-09, D286_sims/sitl_d286.log | hover hold (D-288) | driver holds 25-30 s, not 35 s; plant does not use the budget | CURRENT | mass, gains, notch, CG, NP at D-286; a 15 s hold was never simulated, so one check run is added |
| SITL hover wind (8 runs) | sitl/run_case.py | 2026-12-09, D286_sims/sitl_d286_hover.log | none | - | CURRENT | |
| SITL roll, bank change | sitl/run_fwd.py | 2026-12-09, D286_sims/roll_metric_d286.txt | none | - | CURRENT | |
| Landing, 80 runs | structures/landing_a.py | 2026-12-09, D286_sims/land_d286.json | none | - | CURRENT | stored param landing_stroke_mm still holds the 1.9625 kg value |
| Fin-rib, node, centre-node rows (T-083 method) | D286_sims/demand_d286.py, path_d286.py | 2026-12-09, D286_sims/strength_d286_*.json | none | - | CURRENT | stored params ms_rib_torsion, ms_bond_thin quote 1.9625 kg runs |
| Lateral-directional | sitl/latdir_a.py | 2026-12-09, D286_sims/latdir_d286.txt | none | - | CURRENT | |
| Gain margin, 432 tasks, and refined 4 tasks | D286_sims/t152_gm_d286.py, t152_rollgain_d286.py | 2026-12-09, gm_d286.json, t152_rollgain_d286.json | none | - | CURRENT for mass | FE modes use basic mass, see the FE row |
| Flight-controller vibration, 432 tasks | T145_data/t145d_run.py, T151D_data/t151d_run.py | 2026-12-08, T151D_data/r_full.json (1.9625 kg) | mass 1.9625 -> 1.9788 | rpm window only; sweep covers 6,000-11,667 rpm | STALE | named by the brief; the "mass independent" statement is by code reading and holds only because the FE uses basic mass |
| All FE / modal models: mass basis | structures/fe_a.py via t084_modes_probe.fekw | as above | predicted mass | yes, frequencies and response | STALE (basis) | FE mass is the CAD basic mass (about 1.71-1.74 kg), never the predicted 1.9788 kg |
| In-band corner count (T-085) | T151D_data/t151d_corners.py | 2026-12-08, t151d_corners.txt | mass | band edge | STALE, information only | limit retired as a pass line by AM-106 |
| Beam FE, loads, landing envelope, fin tube | structures/structures_a.py | 2026-12-06, structures/structures_run.md (1.9625 kg) | mass formula D-286 | yes | STALE | line 15 still types the old formula basic x 1.1174 + 0.032 x 1.47 |
| Arm and motor-cup checks | structures/arm_cup_checks.py | 2026-12-03, structures/arm_cup_checks.md | hover mass 1.918 -> 1.9788 | hover-thrust rows only | STALE | line 84 types 1.918 kg |
| Bridge torsion | structures/bridge_torsion_d206.py | 2026-11-17, bridge_torsion_d206.md | motor MN2212 -> X2216 (D-227), cap 0.94, struts 8x6 | yes, thrust and torque | STALE | run before the motor change; feeds CL-A-BRIDGE-TORSION-F2 / -S2 |
| Foam checks | structures/foam_103.py | 2026-11-18, foam_103.md | bridge moment 2.44 -> 3.77 N m (X2216), servo stall 0.397 -> 0.440 N m (8 V), mass 1.50, span 0.90 | yes | STALE | feeds five CL-A-FOAM claims |
| Arm FEA (gmsh) | structures/fea_arm.py | 2026-12-03, out_fea/result_L0_current_d272*.json | none (thrust model, not mass) | no | CURRENT | |
| Motor-cup FEA | structures/fea_arm_t115cup.py | 2026-12-03, out_fea | cups made solid (D-275) | see T115_cup_fea.md | not re-run | geometry variant already judged for the solid cup in T-115 / T-134 |
| Hub FEA | structures/fea_hub.py; T077p5_data/fea_hub_e.py | 2026-11-18 printed hub; 6061 hub T-077 | hub material and motor | yes | see section 4 | no claim reads it except through the bridge moment |
| Elevon flutter | T151B_data/t151b_mid.py | 2026-12-08, t151b_mid_raw.json | none | - | CURRENT | 40,000 cSt, elevon 12.4 g; no aircraft mass input |
| Wing flutter, divergence, reversal | structures/flutter_a.py (T-143c set) | 2026-12-06, T143_data/flutter_wing_t143.md | S 0.22136 -> 0.2262 (centre strip D-279), strips' mass | lift slope, wing mass | STALE | CLa 3.916 at AR 4.077; drawn AR is now 3.990 |
| Tip-over angle | T141_data/tipover_t141.py | 2026-12-06, T145_data/tipover_t145.txt | CG x is typed 20.96 mm | geometry | CURRENT | static formula, no mass input |
| Neutral point, wing lift | T145_data/aero_t145.py | 2026-12-06, aero_t145.json | mass, only in stall lines | no | CURRENT | |
| Failure cases: battery low and radio loss, hover and cruise | sitl/run_fwd.py battH, battC, rcH, rcC | QP-3 / QP-4 (Nov 2026), 1.381-1.50 kg, MN2212, 17 m/s, 0.90 m | everything | yes | STALE | 94 m run-out feeds CL-A-FENCE (P:mission.runout_m); never re-run on this aircraft |
| Take-off and landing in wind | sitl/run_fwd.py takeoff, land | QP-3 / QP-5, 1.381-1.50 kg | everything | yes | STALE | touchdown speeds feed the landing demand cases (structures_a.py section 5) |
| Entry-thrust window in the time domain | sitl/run_fwd.py r = 1.25-1.60 | T074_check3.md, 1.64 kg, 0.90 m | mass, wing, gains | yes | STALE | only r 1.33 has been run at 1.9788 kg |
| Roll-rate and elevon-peak records | sitl/run_fwd.py case=roll | D-195, 1.455 / 1.47 kg | everything | yes | STALE record | params roll_141, roll_150, elevon_peak are flagged STALE and no claim reads them |
| Elevon linkage kinematics | mechanism/elevon_linkage.py | 2026-12-03, linkage_kinematics.json | none found (hinge 183.75, ROD_Z 9.7644) | - | CURRENT | |
| Elevon linkage dynamics | mechanism/elevon_dynamics.py | 2026-12-03, linkage_dynamics.json | damper 40,000 cSt (D-283); damper is not in the model | yes if modelled | CURRENT for its own scope | the file says preload and damper "not included" |
| Linkage loads, servo speed | mechanism/linkage_loads_check.py | 2026-12-08, linkage_loads_check.json | none | - | CURRENT | |
| Linkage swept collision | mechanism/elevon_sweep_collision.py | 2026-11-19, linkage_sweep_collision.json (arm joint z 9.45 mm) | ROD_Z 9.45 -> 9.7644 mm, 1.83 mm rod (D-269), horn (D-271) | yes | STALE | |
| 3-D flight traces | sims3d/export_flight.py | 2026-12-03, sims3d/out/flight_D272_*.json (newest) | mass 1.934 -> 1.9788, wing 0.95 m, gains | yes | STALE | Simulations page shows them |
| 3-D landing traces | sims3d/run_landing_traces.py | 2026-11-24, sims3d/out/landing_*.json (1.881 kg, 30 mm pad) | mass, 33 mm pad, CG | yes | STALE | |
| 3-D linkage trace | sims3d/export_linkage.py | 2026-12-03, sims3d/out/linkage.json | none | - | CURRENT | |

Answers to the three named checks:
- (a) D-288: no simulated case uses the hover budget. Drivers hold 25 or 30 s before the transition; `run_fwd.py` defaults of 45 s and 35 s apply only when `hold` is not given. A 15 s hold itself had not been simulated.
- (b) Every FE and modal result uses the CAD basic mass (1.714 kg), not 1.9788 kg. The 1.64 kg modal run (T076_data/t076_modal.py) is superseded by the T-085 / T-115 / T-151D chain and no claim reads it. The T-083 demand script had a 1.64 kg default defect, already fixed in demand_d286.py (lines 5-6).
- (c) The plant scales the CAD inertia uniformly by 1.9788 / 1.71424 and leaves it at the pack-forward CAD position while the CG is set to the pack-aft 27.53 mm. The size of that error is computed in section 2.

Correction to the inventory after the runs: linkage_dynamics.json is STALE too. It used elevon inertia 1.2613e-5 kg m2; the 12.4 g glass elevon gives 1.9741e-5 (`T293_sims/linkage/linkage_dynamics.json` inputs). Elevon flutter is also STALE in one input: its wing masses are typed (185 g over the span) while the CAD wing is 263 g. Both were re-run.

## 2. Re-runs

Count: 17 analyses stale; 15 re-run; not re-run: the in-band corner count and the 3-D flight traces (section 4). Four re-runs fail: altitude fence (S1-1), run-out in wind (S1-9), foam at the spar (S1-2), fins-off wing flutter without skin stiffness (S1-3).

All paths in this table are under `T293_sims/`. "Copy" = the repo script read by `patched_run.py`, which lists every changed line; the repo script and its tracked output were not touched. MS = margin of safety (0 = at the allowable).

| Analysis | Command | Output | Limit | Earlier | New | Margin | Result |
|---|---|---|---|---|---|---|---|
| Bridge torsion F2 (uncapped motor fault, x 1.725) | patched_run.py bridge | bridge_torsion_t293.md | 30 MPa EST | 22.65 MPa (4.37 N m) | 26.7 MPa (5.16 N m) | 11 % | PASS |
| Bridge torsion S2 (30 N prop strike) | same | same | 30 MPa EST | 23.8 | 23.8 | 21 % | PASS |
| Foam at the spar bond, 0.40 m bond | patched_run.py foam (3.77 N m) | foam_t293.md | 86 kPa EST | 58 kPa, MS +0.48 | 90 kPa, MS -0.04 | -4 % | **FAIL as stored**, see S1-2 |
| Foam, servo stall | same (0.440 N m, 9.469 mm) | same | 86 kPa EST | 50 kPa, MS +0.73 | 57 kPa, MS +0.51 | 51 % | PASS |
| Foam, lens-cap peel | same | same | 129 kPa EST | 94 kPa, MS +0.37 | 108 kPa, MS +0.19 | 19 % | PASS |
| Foam, fin slot / tray quarter floor | same | same | 103 kPa | MS +0.81 / +0.36 | same | 81 % / 36 % | PASS (pack typed 0.270 kg; pack + straps + pad are 0.2866 kg in the CAD table, not re-run) |
| Arm and motor cup, hover 1.9788 kg | patched_run.py armcup | arm_cup_checks_t293.md | per row | hover 5.07 N, arm fatigue MS +8.87 | 5.23 N, +8.76 | lowest static MS +0.18, unchanged | PASS |
| Beam FE and hand loads at 1.9788 kg | patched_run.py structures | structures_run_t293.md | per row | spar root MS +1.70; band 96-328 Hz | +1.68; 97-329 Hz | same FAIL rows as before | no change of verdict; old in-band rows (T-084, judged by the forced sweep) and zeta 0.10 rows stay |
| Wing flutter, fin on tip, kd / nom / hi | flutter_wing_t293.py | flutter_wing_t293.md | 28.8 m/s | 41.5 / 44.8 / 51.0 | 39.3 / 42.2 / 48.0 with the CAD wing mass | 36 % | PASS |
| Wing flutter, fins off (sensitivity) | same | same | 28.8 m/s | 32.5 / 39.1 / 45.7 | 25.9 / 31.6 / 37.1 | -10 % | **FAIL** at kd without skin stiffness; 97.5 m/s with it, see S1-3 |
| Divergence kd, e/c 0.10 | same | same | 28.8 m/s | 118 | 118 | 310 % | PASS |
| Control reversal kd, 3-D / 2-D bound | same | same | 28.8 m/s | 33.8 / 26.7 | 33.9 / 26.7 | 18 % / -7 % | PASS / bound under the line, as stored; 79.2 with skin stiffness |
| Elevon flutter, 24 cases, 40,000 cSt, CAD wing mass | flutter_elevon_t293.py | flutter_elevon_t293.md | 28.8 m/s | hot 36.5, nominal 40.0, cold 42.0, half-filled 30.0 | 36.5, 39.5, 41.0, **29.0** | half-filled +0.7 % | PASS, thin; 38.0 with skin stiffness (`flutter_elevon_t293_gj.md`), see S1-3 |
| Elevon linkage swept collision (mid / lo / hi) | linkage_t293.py elevon_sweep_collision.py | linkage/ | overlap <= 0.05 mm | 0 / 0.028 / 0.003 mm at the old geometry | 0 / 0.031 / 0.004 mm; least clearance 0.059 mm | 0.019 mm | PASS |
| Elevon linkage dynamics (mid / lo / hi) | linkage_t293.py elevon_dynamics.py | linkage/ | D1-D6 | all true, peak rod 47.36 N | all true, 47.40 N of 600 N Euler | hold margin 2.47 at 6 V | PASS (preload and damper not in the model) |
| Inertia and CG, plant against a pack-aft mass model | inertia_t293.py | inertia_t293.txt | - | - | pitch 2.1 to 3.6 % below the plant, roll +1.0 %, yaw +0.9 % | - | information, see S1-4 and S1-5 |
| SITL battery low in cruise, still air (T293_battC; T293_battC_fence with the 240 m circle on) | run_t293.sh | sitl/runs/, runout_t293.py | run-out 107.8 m (240 - 75 - 57.2) | 94.1 m any direction, 49.2 m along track (Fu_f4, 1.50 kg) | 85.5 and 86.3 m; along track 59.9 and 61.2 m; upright, +104 s, 6.98 Wh | 20 % | PASS |
| Same, 4 m/s wind from 0 (two seeds), 90, 180, 270 deg | run_t293.sh, run_t293c.sh | sitl/runs/T293_battC2, T293_battC_w* | 107.8 m | not run | 101.6, 82.3, 66.2, 89.2, **110.2** m; all land, 6.4-7.0 Wh | -2 % | **FAIL**, see S1-9 |
| SITL battery low in hover | T293_battH | sitl/runs/T293_battH | lands upright | 1.38-1.50 kg record | QLAND, down at 61.6 s, 0.2 m drift, 5.12 Wh | - | PASS |
| SITL radio loss in hover / cruise | T293_rcH, T293_rcC | sitl/runs/ | lands upright | same | QLAND 62.5 s / RTL then QRTL 131.0 s, 8.89 Wh, sink <= 0.2 m/s | - | PASS |
| SITL full chain, 15 s hold (D-288) | T293_Z5_h15 | sitl/runs/ | pitch use <= 0.60 | 0.46 with 30 s hold | 0.50; touchdown 0.26 m/s, lean 0 deg | 17 % | PASS |
| SITL landing, 4 m/s wind (two seeds) / 3 m/s | T293_land4e, land4e2, land3b | sitl/runs/ | design sink 1.2 m/s; no tip-over | - | sink peak 0.31 m/s, lean 4.8 / 3.2 / 2.1 deg, lateral 0.28 / 0.63 / 0.38 m/s | lateral 0.63 vs 0.5 assumed | no tip-over; **demand assumption exceeded**, see S1-6 |
| SITL take-off, 4 / 3 m/s wind | T293_to4e, to3b | sitl/runs/ | no tip before lift-off | - | lean 7.5 / 8.6 deg, 12 m in 9.9 / 9.8 s, u max 0.728 | - | PASS |
| SITL entry thrust r 1.25 / 1.51 / 1.60, Lua | T293_r125_lua, r151, r160 | sitl/runs/ | pitch use 0.60; fence 110 m | 1.64 kg: pass | pitch 0.42 / 0.44 / 0.58; peak altitude 97.7 / **118.9** / **126.5** m | 3 % at 1.60; altitude over at 1.51 and 1.60 | pitch PASS; **altitude FAIL**, see S1-1 |
| FC vibration, all 432 tasks at 1.9788 kg | vibforced_t293.py vibforced_t293.json 5 (305 s) | vibforced_t293.json, .txt | 30 m/s2 | 25.11 (1.9625 kg) | 25.11 at zeta 0.005, 13.12 at 0.01, both at 6,000 rpm | 16 % | PASS |
| FC vibration, every FE mass x 1.1543 (predicted mass, uniform growth) | T293_GROW=1.1543 vibforced_t293.py | vibforced_grow_t293.txt | 30 m/s2 | not run | 12.82 at 10,625 rpm (432 tasks) | 57 % | PASS |
| FC vibration below the old sweep, 4,000-6,000 rpm | viblow_t293.py | viblow_t293.txt | 30 m/s2 | not run (the 25.11 peak sits at the 6,000 rpm sweep edge) | 25.56 at 5,000 rpm (432 tasks) | 15 % | PASS |
| Gain margin, 8 worst tasks, refined scan, inertia at the pack-aft position | gm_inertia_t293.py | gm_inertia_t293.txt | 2.0 | roll 2.119, pitch 2.160 (grid) | pitch 2.140 as modelled, **2.062** with pack-aft inertia; roll 2.124 -> 2.145; yaw 2.152 -> 2.172 | 3.1 % | PASS, thin, see S1-5 |
| Gain margin, every FE mass x 1.1543, 42 tasks, old roll gains, 300-point grid | growth_fe_t293.py | growth_t293.json | 2.0 | pitch 2.127, roll 2.000, yaw 2.160 on the same tasks | 2.094 / 1.969 / 2.127 | roll -1.5 % | information: the old roll gains are not flown |
| Same, 8 worst tasks, D-282 roll gains, refined scan, pack-aft inertia | gm_inertia_grow_t293.py | gm_inertia_grow_t293.txt | 2.0 | not run | pitch **2.014**, roll 2.080, yaw 2.137 | 0.7 % | PASS, thin, see S1-5 |
| Roll doublet in cruise (T293_roll) | run_t293.sh | sitl/runs/T293_roll | elevon 20 deg | 1.455-1.47 kg records | elevon peak 15.8 deg, bank peak 44.0 deg, lowest speed 18.8 m/s | 21 % | PASS; its peak-rate output (3,489 deg/s) is an angle-wrap error in fwd_sum.py, so the roll rate stays with the D286 run (61.8 deg/s) |
| Entry thrust with the altitude fence on, r 1.36 / 1.42 / 1.45 / 1.51 | run_t293b.sh | sitl/runs/T293_f136, f142, f145, f151 | 110 m | not run | 106.1 / **111.0** / **114.0** / **118.9** m | 3.5 % / over | PASS at nominal, thin; **FAIL** from +4.4 %, see S1-1 |
| Landing in 3 m/s (2 seeds), 4 m/s (third seed), 5 m/s wind | run_t293b.sh | sitl/runs/T293_land* | no tip-over | - | lean 3.1 / 3.1 / 0.4 / 9.8 deg, sink peak <= 0.33 m/s | - | PASS |
| Landing model, side speed 0.5 / 0.65 / 0.8 m/s | land_t293.py | land_t293.txt | 22 mm, 3 deg | 20.52 mm at 0.5 | 20.52 / 20.95 / 21.50 mm | 6.7 / 4.8 / 2.3 % | PASS, thin, see S1-6 |
| 3-D landing traces at 1.9788 kg, 33 mm pad | land_t293.py | landing_traces/ (10 files) | 22 mm, 12 g, 3 deg | 1.881 kg | worst 18.71 mm, 10.30 g, 2.43 deg | 15 % / 14 % / 19 % | PASS (foam corner 37.5 N, zeta 0.05); not copied to sims3d/out |

## 3. Findings

Most serious first; S1-9 is second in order, its number was given late.

### S1-1 Five percent more entry thrust than nominal climbs through the 110 m altitude fence
- Severity: MAJOR
- Evidence: SITL with the altitude fence on (`run_t293b.sh`, Lua on, 14.92 V resting, still air, start 50.5 m): entry thrust r 1.36 peaks at 106.1 m; r 1.42 (+4.4 %) at 111.0 m, r 1.45 at 114.0 m and r 1.51 at 118.9 m, each with "Max Alt fence breached", a switch to RTL and the change to CRUISE refused. A-P3 asks for a window of +-5 %. Without the fence, r 1.60 peaks at 126.5 m. The nominal chain (T293_Z5_h15) also rises to 104.4 m in the back-transition. The older runs peaked lower (r 1.51: 98.0 m at 1.64 kg, T074_check3.md).
- Cause: extra thrust becomes climb in the pitch-over; the entry-window check looks at pitch, thrust and speed, not at altitude, and the runs had the fence off.
- Fix (modify): start the forward transition at 35-40 m instead of 50 m and add "peak altitude <= 100 m at r +5 %" to the A-P3 check. Re-run r 1.36, 1.43 and 1.51 and the back-transition with the fence on from the new height; pass = peak <= 100 m, no fence event, no height loss below 30 m. A lower start also shortens the climb and the BATT_LOW descent; the loss-of-control recovery height must be judged first.
- Owner: Dillon decision (transition height), then DBF-Combined source.
- Confidence: four fence-on runs, one seed each, no wind; a lower start was not run.

### S1-9 In 4 m/s wind the low-battery run-out exceeds what the fence claim allows
- Severity: MAJOR
- Evidence: run-out from the trigger point, any direction (runout_t293.py; the stored value is 94 m): still air 85.5 and 86.3 m; 4 m/s wind (turbulence 0.5) from 0 deg 101.6 and 82.3 m, from 90 deg 66.2 m, from 180 deg 89.2 m, from 270 deg **110.2 m**. The claim formula L/2 + R + run-out gives 75 + 57.2 + 110.2 = 242.4 m against 240 m: fails by 2.4 m (stored 226.2 m, +5.7 %). A.param l.328-329 sets FENCE_RADIUS 240 with FENCE_MARGIN 10, while the claim assumes a 250 m fence less 10 (`proofs/gen_params_a.py:126, 191`); against 230 m it fails by 12.4 m.
- Cause: the stored run-out is one still-air run at 1.50 kg and 17 m/s, and the claim did not follow the 250 -> 240 m parameter change.
- Fix (modify): set runout_m to 110.2, set fence_m to 240 (limit 230 m after the margin), and shorten the racetrack leg from 150 to 120 m: 60 + 57.2 + 110.2 = 227.4 m. Pass check: bound <= 230 m; re-check the cruise energy, because a shorter leg means more time in turns.
- Owner: Dillon decision (leg length), then DBF-Combined source.
- Confidence: five windy runs. The sum takes the worst direction of each term, so it is an upper bound; no windy run was flown from the racetrack itself.

### S1-2 The stored foam-at-the-spar margin uses the old motor load; at today's load it fails, and the check may no longer apply
- Severity: MAJOR
- Evidence: CL-A-FOAM-SPAR-BOND reads MS +0.48 (`proofs/gen_params_a.py:270`); with the 3.77 N m of structures_a.py the same formula gives 90 kPa against 86, MS -0.04 (foam_t293.md). `structures/structures_a.py:150` says this path is "NOT A LOAD PATH since D-226".
- Cause: foam_103.py types 2.44 N m from before the X2216 motors; D-226 moved the torque to the centre node and bulkheads but the claim stayed. The 3.77 N m itself uses a typed 13.08 N per motor, while the current cap thrust is 11.70 N (arm_cup_checks_t293.md).
- Fix (remove): retire CL-A-FOAM-SPAR-BOND and its param, pointing to the C1-C7 centre-node rows that carry the load. Also update foam_103.py to servo stall 0.440 N m, 1.9788 kg, 0.95 m and the 0.2866 kg pack, then foam_ms_servo_stall 0.73 -> 0.51 and foam_ms_cap_peel 0.37 -> 0.19. Pass check: proofs run_all, 0 failing.
- Owner: DBF-Combined source.
- Confidence: numbers re-run; that no bridge torque reaches the foam is the D-226 statement, not re-derived here.

### S1-3 The flutter checks use a wing 78 g lighter than the CAD wing, and give no credit for its glass skin
- Severity: MAJOR
- Evidence: flutter_a.wing_mass() gives 185.1 g, the CAD parts 263.4 g. With the CAD mass the half-filled-damper case falls 30.0 -> 29.0 m/s against 28.8 (+0.7 %) and the fins-off sensitivity 32.5 -> 25.9 (below). With the lowest skinned-section stiffness in the repo (GJ 39.56 N m2, T084_data/cell_props.txt, against 4.48 used) they are 38.0 and 97.5 m/s, and the 2-D reversal bound 26.7 -> 79.2 m/s.
- Cause: the typed masses predate the 3-ply glass skin (D-226), the strips and the glass elevons.
- Fix (modify): in flutter_a.py take the wing masses from the CAD table and the wing GJ from cell_props lower bound together; regenerate flutter_*, wing_flutter_*, reversal_* params. Pass check: every case >= 28.8 m/s, half-filled damper included. Bench: twist test of the finished wing to confirm GJ.
- Owner: DBF-Combined source, then bench test.
- Confidence: both variants run; GJ 39.56 is calculated, not measured, and was applied over the whole span although the outer tips beyond y 0.40 m have no skin.

### S1-4 If the mass growth lands in the estimated parts, the aft pack position puts the CG behind the hard limit
- Severity: MAJOR
- Evidence: inertia_t293.txt: growing the parts by class to 1.9788 kg gives CG 29.48 mm with the pack forward and 33.74 mm at the 29 mm aft stop, against the hard aft limit 30.75 mm. TEST-PLAN-O4B.md l.362 says every flight is at the aft stop; l.366 limits the measured CG to 30.35 mm but only gives an action for a CG that is too far forward.
- Cause: the 27.53 mm flying CG assumes growth spread evenly over all parts.
- Fix (modify): in l.366 add the missing action: measured CG aft of 30.35 mm -> slide the pack forward until it reads 26-30.35 mm; and change "every flight at the aft stop" to "at the position that gives 26-30.35 mm". Then re-measure.
- Owner: DBF-Combined source (test plan); bench weighing decides.
- Confidence: one growth placement (landing_mass_cad.py maturity rates, EST). The balance check would catch the case.

### S1-5 Pitch gain margin is 2.01 to 2.06, not 2.14, once the pack position and the predicted mass are in the model
- Severity: MAJOR (passes under 5 % margin)
- Evidence: inertia_t293.txt: the simulator plant and the gain-margin model use the pack-forward CAD inertia while the aircraft flies pack-aft; pitch inertia is 2.1 % lower (even growth) to 3.6 % lower (growth by class). With -3.6 % the lowest refined pitch gain margin is 2.062 against 2.0 (gm_inertia_t293.txt); pitch becomes the governing axis instead of roll (2.119). With the FE masses also raised to the predicted mass it is 2.014, +0.7 % (gm_inertia_grow_t293.txt).
- Cause: cad_mass.py is evaluated at the CAD pack position; only the CG is moved to 27.53 mm. The FE model also carries the CAD basic mass (1.714 kg), not 1.9788 kg.
- Fix (modify): evaluate cad_mass.py inertia at the flying pack position, re-run t152_gm_d286.py for all tasks and D286_T074 / Z5 in SITL. Then lower the pitch rate gains by 5 % as D-282 did for roll (expected about 2.12, not run) and set the FE masses to the predicted mass. Pass check: gain margin >= 2.0 on all axes, pitch use <= 0.60.
- Owner: DBF-Combined source.
- Confidence: 8 of 432 tasks per run; uniform mass growth is an assumption. Pad stiffness and damping stay EST until TP-10b.

### S1-6 Touchdown side speed in 4 m/s wind can exceed the 0.5 m/s used in the landing cases; the feet still pass
- Severity: MINOR
- Evidence: lateral speed at touchdown 0.28 / 0.63 / 0.10 m/s (4 m/s wind, seeds 1-3), 0.32 / 0.44 (3 m/s), 0.27 (5 m/s, lean 9.8 deg); sink peak 0.31-0.33 m/s. Landing model with more side speed (land_t293.txt, worst of four foam corners, 1.2 m/s sink): stroke 20.52 mm at 0.5 m/s, 20.95 at 0.65 (4.8 % under 22 mm), 21.50 at 0.8 (2.3 %); tilt 2.72 / 2.73 / 2.45 deg against 3; rib factor >= 3.6 in this model.
- Cause: the 0.5 m/s drift value is lower than the gust result.
- Fix (modify): use 0.65 m/s drift in the landing case list and keep the landing wind limit at 4 m/s on the card. Pass check: stroke <= 22 mm, tilt <= 3 deg.
- Owner: DBF-Combined source; TP-3 drop test confirms the foam.
- Confidence: six windy landings; the 1.2 m/s sink is about four times the simulated sink, so the pair is conservative. The full rib strength chain (path_d286.py) was not re-run at the new drift.

### S1-7 Bridge torsion margin is 11 %, not the stored 24 %
- Severity: MINOR
- Evidence: bridge_torsion_t293.md 5.16 N m against bridge_roll_f2_nm (claim 22.65 MPa, CHAIN.md l.716).
- Fix (modify): regenerate bridge_torsion_d206.md and set bridge_roll_f2_nm 5.16. Pass check: 26.7 <= 30 MPa. The 30 MPa allowable is EST; the coupon on the 16x14 offcut decides.
- Owner: DBF-Combined source, then bench coupon.
- Confidence: re-run with the unchanged script.

### S1-8 The staleness check does not watch the inputs that caused these
- Severity: MINOR
- Evidence: `tools/refresh.py --check` reports the sims target current (tools/refresh.py:183).
- Fix (modify): add structures_a.py, foam_103.py, arm_cup_checks.py, bridge_torsion_d206.py, flutter_a.py and the mechanism scripts as manual targets watching prop_a.py, cad_mass.json, params-A.json and linkage_core.py; make structures_a.py line 15 use the D-286 mass formula. Pass check: a change to prop_a.py marks them stale.
- Owner: DBF-Combined source.
- Confidence: read, not tested.

## 4. Not run, and why
- Gain-margin half of the FC sweep at 1.9788 kg: already current (D286_sims/gm_d286.json). My first attempt at the combined runner (`t151d_run_d286.py`, 153 tasks) gave 5 tasks in 11 minutes, an estimate of about 5.5 h, so I stopped it; the vibration half was then run alone for all 432 tasks. `vib_t293.jsonl` is the leftover.
- Gain margin with every FE mass x 1.1543: run on 42 tasks at the old roll gains and on the 8 worst of those at the D-282 gains (section 2); the other 390 tasks were not run.
- In-band corner count (t151d_corners.py): information only, its limit was retired (AM-106).
- Hub FEA (fea_hub.py): no claim reads it except through the bridge moment, which was re-run; the 6061 hub result of T-077 was not re-checked against the X2216 loads.
- Motor-cup FEA (fea_arm_t115cup.py): not re-run on the solid cups; judged before in T-115 / T-134.
- 3-D flight traces (sims3d/export_flight.py): presentation only. The newest are the 1.934 kg D272 runs; to refresh, run it on the D286 runs, which writes into sims3d/out, outside this task's folder.
- Strength chain (demand_d286.py, path_d286.py) at 0.65 m/s side speed: not run, see S1-6.
- Transition from a 35-40 m start, and battery-low runs from a 120 m racetrack leg: these test proposed fixes, so they belong to the implementation.
- Elevon dynamics with preload and damper: the model has no such terms.

## 5. Files restored with git checkout
None. No tracked file was written: `git status --short` at 19:18 on 2026-12-22 shows only T293_report.md and T293_sims/ as mine (SITL run folders are git-ignored). The starting status is in T293_sims/git_status_before.txt.
