# T-174 report: Build tab (stage 2 of the Explorer merge)

## What was built
- DBF-Combined `redesign/qp/A/cad/export_build_sequence.py` (run `python -I redesign/qp/A/cad/export_build_sequence.py`, exit 0) writes `redesign/qp/A/cad/out/build-sequence-a.json`, schema `dbf-build-sequence/1`: `{schema, design, source{files, git_describe}, notes, counts, steps[]}`. Each step has n, id, title (from a_build_steps), text (plan caption, unchanged), kind (main|bench|marker), bench (bool), bench_run, run (main|d202-bench|spar-bench), parts (as in the plan), component_ids (lower case), direction (CAD-frame unit vector or null), travel_mm, electrical_edges (marker LAY steps, else null), thread_before, worst_mm and path_clear (from assembly.json, assembly_bench.json, assembly_spar.json; null where none).
- Counts: 77 steps = 48 main + 16 bench + 13 marker; 137 unique parts, 162 part entries; 64 steps have a gate result (44 main run + 16 D-202 bench + 4 spar-plug bench). These agree with knowledge/build-steps-67-vs-77-2026-12-09.md. The 4 spar-plug bench steps (A2b, A3, A4, A5) are in the 48 main by kind, flagged bench true and run spar-bench. All 137 component ids exist in the hangar plane.yaml (0 missing; plane.yaml has 139 components, the 2 extra are mass proxies, which have no geometry in the model).
- HANGAR branch `design/concept-a-reborn/build-sequence-mode` (from bom-budget-mode tip a64c583), not pushed:
  - 14bb0bf designs: `designs/concept-a-reborn/build-sequence.json` (copy of the export).
  - 984d315 core: `core/hangar/index.py` `build_sequence_json` plus 5 lines in `design_entry` (writes `<id>.build.json`, sets `entry["build"]`, else None); `tests/test_index_build.py`.
  - e1c8195 viewer: `viewer/ui/build_steps.js` (helpers `runsOf`, `stateAt`, `tagOf`, `hiddenAt` and `renderBuild`), `viewer/app.js` (tab handler generalised to three panels, fires a `sidetab` event), `viewer/index.html` (Build tab, hidden by default, and `#build-panel`), `viewer/modes/designs.js` (loads `d.build`), `viewer/style.css`; tests `tests/viewer_build_steps.mjs`, `tests/test_viewer_build_steps.py`.
- Placement: a third tab beside Scorecard and BOM, reusing the existing tab control and `.btn`, `.rtag`, `.mono` and CSS variables; no new region under the 3-D view. Reason: the right column has room for a 77-row list and the step text, and the timeline strip is for mechanism sweeps.
- Behaviour: step list with number, id, title and tag ("bench" on 20 steps, "no parts" on 13); Previous, Next, Play with 0.5x/1x/2x and a scrubber; the step text and extra facts (travel, wires laid, swept-path result) beside it. At step k the view shows the parts of steps 1..k of the same run, selects the step's parts, hides the rest (including parts in no step). A part placed twice (bench, then docking) is one id, shown from its first appearance. Marker steps take the run of the nearest earlier step with parts (so B0m, B0k, B1a, B1b stay in the bench run). Bench steps show only that bench run's parts, in their place on the aircraft; no bench layout and no motion are invented (the viewer has no per-step transform data, so the insertion-direction animation is NOT done). Leaving the tab restores what was hidden before. Designs without `build` show no tab and no panel. Step count comes from the file.

## Verification
- `node --check` on build_steps.js, app.js, designs.js, viewer_build_steps.mjs: ok.
- `.venv/Scripts/python.exe -m pytest tests/test_index_build.py tests/test_index_bom.py tests/test_viewer_bom_lines.py tests/test_viewer_build_steps.py tests/test_build_index_design.py -q`: 16 passed, 1 deselected (project config).
- `plane build-index --out viewer/data --design concept-a-reborn`: `concept-a-reborn.build.json` has 77 steps; then the full `plane build-index --out viewer/data` was run (3 designs: c172-rc, concept-a, concept-a-reborn; only concept-a-reborn has `build`).
- Headless Edge (playwright, nothing installed), `T174_data/browser_check.py`, output `T174_data/browser_check.out`: steps 1, 20, 77, 3, 25, 30, 40 all matched an independent expectation (step 1: 14 visible/14 selected; step 77: 137 visible, 1 selected; step 3 bench: 1 visible; step 25 spar bench: 2 visible; step 20 marker: 19 visible, 0 selected); play, next, previous work; leaving the tab leaves 0 hidden; c172-rc loads with no Build tab and the scorecard visible; 0 page errors. Screens were not looked at by eye (counts only).

## Not done or not checked
- No insertion-direction animation (no per-step transform hook; not invented).
- Bench steps are shown in place on the aircraft, not on a bench.
- The 2 mass proxies are in no step and have no geometry; nothing to hide.
- Not run: the hangar gates (`plane validate`), the full pytest suite, any visual review. The tab's look (CSS) was not eyeballed.
- DBF-Combined: `tools/refresh.py` not edited (conductor wires the target); no ledger rows touched. The exporter's self-check hard-codes the expected counts from the 12-09 knowledge file (EXPECT dict).
- A local `python -m http.server 8765` was started in the background for the browser check and may still be running (stop it if so). `viewer/data/` is git-ignored build output and was rebuilt, not committed.

## Reviewer: look first at
1. `viewer/ui/build_steps.js` `runsOf` / `stateAt` (the run rule and marker inheritance) and `renderBuild` enter/leave (restoring hidden parts).
2. `viewer/app.js` tab handler change (one line, three panels plus the `sidetab` event).
3. The core `design_entry` lines in `core/hangar/index.py` and the one-file-per-design convention (`designs/<id>/build-sequence.json`).
4. Whether the 4 spar-plug steps should be kind bench (currently kind main, run spar-bench, bench true).
