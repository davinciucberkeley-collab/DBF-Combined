# D286_sims (T-207): the stored simulation cases re-run at the D-286 predicted mass 1.978814 kg
Written 2026-12-09. Status: see "Status log" at the bottom (updated after every step).

## What changes, what does not
Only the mass: 1.9625 kg (D279 / D282 scripts) -> 1.9788 kg (CL-A-MASS-PRED 1.978814, rounded to 4 decimals the same way the earlier rounds rounded 1.962532 to 1.9625). Same CAD, same CG rule (flying 27.53 mm, forward stop 22.96 mm; the overrun allowance has no location and does not move the CG, T205_report.md "CG does not use the allowance"), same D-282 gains, same seeds / wind / limits / cases, INS_HNTCH_* loaded (NOTCH1=1) as in D282. sitl/cad_mass.json, A.param, a_plant.py, run_fwd.py, landing_a.py: not edited.

## How mass reaches each sim (file:line, read 2026-12-09)
- SITL transition / pitch: `mass=` argument of `sitl/run_fwd.py:19` (MASS = float(kv["mass"])), put in cfg at run_fwd.py:58, read in `sitl/a_plant.py:11` (M). Inertia: `a_plant.py:87-89`: I = I_cad (sitl/cad_mass.json, CAD roll-up about the CAD CG, basic mass 1.71424 kg) x k with k = M / 1.71424, i.e. all three inertias scaled uniformly with mass (no lump at the CG, no extra location for the overrun). CG: NOT scaled: `cg=` argument (run_fwd.py:66 cfg["cg_aft"], a_plant.py:46-50), 27.53 / 22.96 mm explicit in the scripts. Same convention as the 1.9625 rounds (that was also basic x 1.1174 + overrun, entering the sim only as `mass=`; the parts sum 1.71424 kg is below it and is scaled up uniformly).
- SITL hover wind: same through `sitl/run_case.py:42` (mass=) and a_plant.py.
- Landing: env `LAND_MASS_KG` (landing_a.py:9 M_GATE) with `LAND_MASS_MODEL=cad`: `mass_props(scale_to)` (landing_a.py:52-55) -> landing_mass_cad.mass_props: CAD part table scaled to the case mass with growth classes (vendor items unscaled, wing / fins distributed; the 1.962 kg case used factors 1.2936 on class E and 1.1468 on class C, landing_mass_cad.txt). The part table `cad_part_table_d286.json` is a copy of `../D279_sims/cad_part_table_d279.json` (CAD unchanged; the scaling to the case mass happens at run time). CG per case via `simulate(cgdx=...)` from cad_mass.json CG 22.96 mm (land_d279.py:25-30).
- latdir (Cn_beta): 4th argv (`sitl/latdir_a.py:19`), inertia from cad_mass.json: mass dependent, cheap, re-run.
- Gain margin / FC vibration (T151D / T156): mass enters at `T151D_data/t151d_run.py:21,26,27` (M_RPM 1.9625 -> rpm schedule / band; GM.M_PRED / M_BASIC -> inertia target I_t = I_cad x M_PRED / M_BASIC). Forced-response vib_fc is mass independent (sweep over rpm, T151D_report section 1: 25.11 unchanged). Gain margin does depend on mass (the 1.9305 -> 1.9625 change moved the minimum by 0.03). Full re-run = t152_gm.py on 432 tasks: the stored run took 5,276 s (88 min, 6 workers; T151D_data/run_rll095.log), over the 30 min bound, so NOT re-run in this task (see REPORT.md when written).
- Not dependent on the mass: Lua spin-cap schedule logic (battery voltage), D281 hold-test: it was run at mass=1.9625 (run_d281_holdtest3.sh:11) but the branch reads the battery voltage only; not re-run (the 4 Lua cases below do re-run the schedule at the new mass). Cn_beta of D280 (NP re-base) is a model result, re-run through latdir above. FE modal / vibration grid, bond rows: no mass input beyond the above, not re-run.

## Plan (all sequential through go.sh, because SITL instances use fixed ports 0-3 as in D282; max 4 parallel SITL, same as D282)
| step | script | runs | D282 / D279 wall | log |
|---|---|---|---|---|
| 1 roll | run_d286_roll.sh | 1 (D286_TU09_T074) | 140 s | sitl_d286_roll.log |
| 2 hover wind | run_d286_hover.sh | 8 (2 batches of 4) | 2 x 130 s | sitl_d286_hover.log |
| 3 transition / pitch + Lua | run_d286.sh | 12 + 4 (4 batches of 4) | 132 + 140 + 292 + 300 s | sitl_d286.log |
| 4 landing | land_d286.py 8 procs | 80 (rigid-body landing_a) | a few minutes (D279) | land_d286.txt / .json |
| 5 latdir | latdir_a.py 18 27.53 0.3 1.9788 | 1 | seconds | latdir_d286.txt |
| 6 rib rows | demand_d286.py + path_d286.py, tags fly (27.53) and fwd (22.96), zeta 0.02 / 0.05 / all | 2 demand (~3 min each) + 6 path (~1 min each) | D279 logs | demand_d286_*.txt, path_d286_*.txt, strength_d286_*.json |
Expected total about 45-60 min wall. FEA: none in this round (the D279 landing round had no FEA either: landing_a rigid-body + the T-083 hand-calculation rows; the FE vibration stage was not run in D279 and was done in T-151D).

## Launch
`cd redesign/qp/A/mechanism/out/D286_sims; nohup bash go.sh > nohup_go.out 2>&1 &` (go.sh runs the six steps; stage files `stage_sitl.done` after step 3, `stage_all.done` at the very end).
Finished when: sitl_d286_roll.log, sitl_d286_hover.log, sitl_d286.log each end with ALLDONE / SITLDONE, then `stage_all.done` exists. Exit codes are in the logs ("exit N wall S s"). Do not wait on "no python running" (two preview servers run permanently).

## Collect (when finished)
1. `python -I collect_d286.py` (to be written: D282 vs D286 for every check; D279 vs D286 landing table; run exit codes) -> d286_results.json, side_by_side_d286.md.
2. Roll metric: `python -I ../T133_sitl/roll_metric.py ../../../sitl/runs/D286_TU09_T074 > roll_metric_d286.txt`.
3. REPORT.md in the D282 style.

## Status log
- 2026-12-09: Phase 0 done, scripts written. collect_d286.py written (not yet run).
- 2026-12-09 16:51 PST: LAUNCHED `bash go.sh` in the background (nohup, msys bash PID 1110 at launch; console nohup_go.out). Step 1 (roll) started; steps follow sequentially. Same environment as D282: native Windows, SITL venv python C:/Users/dillo/tools/ardupilot-sitl/venv (not WSL), PYTHONPATH = scratchpad npdir (system numpy) as in the D282 scripts.
- 2026-12-09 16:55: step 1 roll done, exit 0 (140 s); case.plant.json confirms mass 1.9788, I = I_cad x 1.9788/1.71424 (Ixx 0.10687). Step 2 hover running. Remaining: steps 2-6 (about 40-55 min), then collect (see Collect).
- 2026-12-09 17:25-17:35: driver finished (stage_all.done). 25 SITL runs exit 0, landing 80 runs, latdir, 2 demand + 6 path: exit 0. collect_d286.py run (fixed: Cn_beta printed to 5 decimals, gain-margin row text) -> d286_results.json, side_by_side_d286.md; REPORT.md written (gain margin marked running).
- GAIN MARGIN at 1.9788 kg LAUNCHED 17:24 PST (nohup python -I t152_gm_d286.py gm_d286.json 6, env A_SPAN=0.95 A_FC_SOFT=0 T135_BW=30 T152_S=0.95 OMP/OPENBLAS threads 1). Log gm_d286.log (prints "N done S s" every 20 tasks); partial results gm_d286.jsonl (append; a restart skips finished tasks). FINISHED when gm_d286.log ends with "done NNNN s" and gm_d286.json exists (about 88 min, stored run 5,276 s, so about 18:55). Read: `python -I read_gm_d286.py gm_d286.json` (min GM per scale; scale 1.0 = nominal; limit >= 2.0; helper checked on the stored r_rll095.json = 2.12696). Then replace the two "running" lines in REPORT.md and side_by_side_d286.md (collect_d286.py row) with the result. The copies t151d_run_d286.py / t152_gm_d286.py differ from the tracked originals only in M_RPM 1.9788 and the imported module / r_full.jsonl path.
- 2026-12-09 19:50: gain-margin run finished (8,798 s, 432 tasks). Minimum 2.12696 vs 2.0, PASS; REPORT.md and side_by_side_d286.md updated. Round complete.
