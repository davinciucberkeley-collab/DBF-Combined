# Team handoffs: Vaibhav, James, Tristan (T-130, 2026-12-04)

Facts read from the repo on 2026-12-04. EST = estimate; "not checked" = not opened or not run. Nothing was rebuilt.

## (a) Vaibhav: CAD files for simulation

| Item | Path | Size / count |
|---|---|---|
| Whole aircraft STEP, full detail | `redesign/qp/A/cad/step/concept-a-whole.step` | 27.65 MB (27,652,026 bytes) |
| Whole aircraft STEP, lite (parts above 400 polygons decimated to 25 %) | `redesign/qp/A/cad/step/concept-a-whole-lite.step` | 13.9 MB (13,907,175 bytes) |
| Per-part STEP | `redesign/qp/A/cad/step/parts/<PART-ID>.step` | 134 files, 31 MB with `step_check.csv` (134 rows) |
| GLB, full / optimised | `redesign/site/assets/concept-a.glb`, `concept-a.opt.glb` | 12.5 MB / 2.6 MB; includes wires, which the STEP does not |
| STL (printed parts only) | `redesign/qp/A/drawings/out/stl/` | 38 files, 2.8 MB |
| Mass properties | `redesign/qp/A/sitl/cad_mass.json` (made by `sitl/cad_mass.py`) | 1 file, 883 bytes |
| Per-part check table | `docs/integration/davinci-step-parts.csv` | 129 rows (see "Stale" below) |

**Units and axes.** STEP: mm (`redesign/qp/A/cad/step/README.md`). CAD source: metres, x aft from the wing leading edge, y right, z up in cruise (`redesign/qp/A/cad/amodel/common.py` line 12). Per-part mass / CG in viewer-data: g and m, same frame (`docs/integration/davinci-mapping.md` line 76). `cad_mass.json` is in the CAD frame for cg_x/y/z and Ixx/Iyy/Izz ("I_cad_axes"); the SITL plant uses x forward = -x_cad, y right, z down = -z_cad (`sitl/cad_mass.py` docstring). The STEP README says "aircraft frame, mm", which is the same frame as the CAD (not separately verified in the STEP files).

**Mass-property file contents** (`cad_mass.json`): mass_basic_kg 1.688848, CG x/y/z 23.12 / -3.64 / 6.90 mm (pack at the forward stop), Ixx 0.08929, Iyy 0.03587, Izz 0.10010 kg m2, prop hub x, motor station, elevon hinge inertia, pack x range -53.5 to -20.5 mm, trim 29 mm. It is "CAD declared masses, basic, no growth": it is not the 1.934 kg flying prediction (CL-A-MASS-PRED = 1.688848 x 1.1174 + 0.032 x 1.47, per the engineering audit). Inertia products (Ixz) are dropped. Flying CG (pack at the 29 mm aft stop) is 27.76 mm (CL-A-CG-TRIM-AFT).

**Known limits.**
- Faceted STEP built from meshes (flat triangle faces), not B-rep with true curved surfaces and not parametric features (README, "Know before you use them"). Good for viewing, fit checks, measuring, slicing; not for feature editing or meshing with exact curvature. The parametric source is the Python CAD in `redesign/qp/A/cad/amodel/`.
- 9 parts are not fully closed solids (CGE-006, MEC-003-L/R, WNG-008-LU/RU open sheets; FIN-005-L/R, PRP-004-UL, WNG-012 partly open). Check `parts/step_check.csv` (bodies vs closed_bodies) before using volume.
- The wing core WNG-001 is 6 closed solids.
- Wires are not in the STEP (GLB only). Props have real blades, but no propeller aerodynamics is in any CAD file; aero and plant models are in `redesign/qp/A/sitl/a_aero.py`, `a_plant.py`.
- STEP files use Git LFS.

**Is the STEP set current with D-272?** `python -I tools/refresh.py --check` today lists 4 stale targets (ga_sheet, status, bibliography, explorer) and **not `step`**, so by the content fingerprint the STEP set matches the current geometry. Supporting evidence: the last commit touching `cad/step/parts` is 3310868a (the D-272 commit), the parts folder has 134 STEPs including AVN-011, AVN-012, AVN-013, MEC-009-L/R, which the 129-row list lacks, and the 134 matches the "134 plan parts" of the gates. **But the text around it is stale:** `step/README.md` still says "D-267", "129 parts" and 27.3 / 13.6 MB, and `docs/integration/davinci-step-parts.csv` has 129 rows against 134 STEP files. Use `parts/step_check.csv` (134 rows) as the part list. Not checked: a file-by-file volume compare against the GLB.

**What we need from you.**
1. Which tool and which model fidelity your simulation needs (rigid body with mass and inertia from `cad_mass.json`, or geometry for CFD or contact)? A faceted STEP may not be enough for contact or meshing.
2. Which frame and unit you want for the mass file (SITL body frame x forward, z down, or CAD frame).
3. Whether you need extra outputs (per-part inertia tensors, hinge axes, motor positions; the linkage poses are in `redesign/site/assets/sims3d/linkage.json`).
4. What results you will send back, and in what file form, so we can store them as claims.

## (b) James: requirements, claims, tests in machine-readable form

All paths under `redesign/qp/A/`. Counts read 2026-12-04 from `proofs/out/graph.json` (generated 2026-12-05 07:04 UTC per its meta field, ok = true, 0 errors, 4 warnings).

| File | Content | Count |
|---|---|---|
| `proofs/out/graph.json` | The whole chain: schema `proofs/1`, nodes and edges | 597 nodes: 230 parameter, 113 claim, 93 calculation, 67 part, 45 source (file / repo / code types counted separately: 25 file, 15 repo, 5 code), 23 requirement, 16 test, 10 assumption. 1,291 edges by type: about 394, uses 346, cites 230, verifies 155, derives-from 109, assumes 57 |
| `proofs/claims.a0_base.json` | Sources, assumptions, requirements, tests | 94 nodes |
| `proofs/claims.a1_flight.json` | Flight claims and calculations | 65 nodes (37 claims) |
| `proofs/claims.a2_struct.json` | Structure claims | 118 nodes (62 claims) |
| `proofs/claims.a3_program.json` | Programme (mass, cost, schedule) claims | 23 nodes (14 claims) |
| `params-A.json` | Parameters, generated by `proofs/gen_params_a.py` | 16 top-level groups |
| `REQUIREMENTS-A.md` | Requirement text A-ids (human readable) | 23 requirement nodes in the graph; the markdown file is 78 lines |
| `TEST-PLAN-O4B.md` | Physical test plan TP-1 and on | 20 distinct TP numbers, 356 lines; 16 test nodes in the graph, all PROPOSED |

Status of the 113 claims in the graph: 80 UNVERIFIED, 29 CHECKED, 4 PROPOSED, **0 FAIL** (the engineering audit of 2026-12-04 reports `run_all` fails 0). 0 VERIFIED: no claim has independent evidence from a physical test, because nothing is built. Requirements: 4 CHECKED, 19 UNVERIFIED. Validators: `python -I redesign/qp/A/proofs/run_all.py` (recomputes every stored number), `python -I tools/ledger_audit.py`.
Note: `docs/requirements.md` (R-ids, 113 requirements) and `docs/task-ledger.md` (T-ids) are the programme-level files; they are a separate id space from the A-ids.

**How the regeneration graph could feed shared requirements and test infrastructure.** `tools/refresh.py` has a `TARGETS` dict: each target names its input files, output files, commands, `after` dependencies, estimated seconds and a lock (e.g. Blender). `tools/cad_fingerprint.py` builds the CAD once without Blender (8-15 s) and writes `redesign/.refresh_work/fingerprint.json` with four digests (geometry, appearance, properties, constants) and per-part digests, so a change is classified by kind: a colour change re-runs 3 targets (predicted 120 min, was 213 min), a dimension change re-runs everything, a BOM price change re-runs only the BOM-side targets (`docs/audits/2026-12-04-regen-profile.md`, T-125; 33 tests in `tools/test_refresh.py`). Proposal (not built): (1) export `TARGETS` plus the fingerprint as JSON, so a shared test runner can ask "which claims and tests does this change invalidate?" by joining target inputs to the claim `parts` and `file` fields in graph.json; (2) use the per-part digests to mark which claims' `parts` lists changed; (3) keep claim status in graph.json as the single store of pass / fail. Not checked: whether graph.json `parts` fields cover every claim (many claims list only some parts), so the join would miss claims that do not name their parts.

**What we need from you.** 1. The schema you want for requirements and tests in the shared infrastructure (we can map `proofs/1` nodes to it). 2. Which of the 16 proposed tests (TP list) you will own or run first. 3. A format for returning measured results so a claim can move from UNVERIFIED to VERIFIED with evidence. 4. Whether the machine-readable files are enough, or you need an export in a different format.

## (c) Tristan: dbf-hangar questions, data-only steps, cost feed

Copied from `docs/audits/2026-12-04-hangar-migration.md` sections 4 and 5. PR #15 (design `concept-a-reborn`) was merged 2026-12-01, merge commit 9fa7147, content imported from DBF-Combined 990bce6e. The import is stale against 3fdc4c1b (D-272 / D-273); the re-import is pending.

**The 8 questions.**
1. PR #15 merged 2026-12-01 at 990bce6e; may we open further data-only PRs on `designs/concept-a-reborn` (re-import at 3fdc4c1b, bom / assembly updates) the same way, and will you accept the 18-FAIL baseline refresh in a second commit?
2. Ledger step 8 (D-127, D-128, D-212 to D-265, now to D-273): do you want to import it, or give us a one-time exception to run `plane ledger import-dbf`? T139 is still open.
3. Is there (or will there be) a Studio mode or page for: build guide, build film / media, 3-D replays of flight / landing sims, cost column and order view in the BOM tab? If not, would you take a PR from us under `viewer/` (O12-style branch) or do you prefer to build it?
4. Does the viewer play `plane assembly animate` glb output? How many steps does `assembly.sequence` support versus our 77 gated steps?
5. Is a `media` or `video` role allowed in `files:` / `drawings` file_ref, and how big can LFS assets be on the Pages build (our film is large)?
6. Can the stored-result `.fea.json` accept results from our `qp/A/structures` scripts (cge-001 shows SF 0.37 in your gates versus the team's margins)? Which FEA is authoritative?
7. Will `A.param` (ArduPilot parameters) and STEP export get a PDL field or op?
8. Python 3.12 requirement: PR #15 ran on 3.14; any importer issue we should know (O10)?

**Data-only steps (design folder only, our own PR branch).**
1. Branch `design/concept-a-reborn/<slug>` from main; re-run `plane import dbf` from DBF-Combined 3fdc4c1b into `designs/concept-a-reborn/`; `plane design validate`; refresh `baseline.json` in a second commit that touches `designs/` only (O12).
2. Re-apply the two PR #15 edits (description, motor `max_thrust_n` 11.70 N) with `plane design set` and CHANGELOG `why`, if the importer does not carry them (importer behaviour not known).
3. Update the PROVENANCE.md row with the new source sha (outside `designs/` and `core/`; PR #15 changed it alone with designs).
4. Put links to the Explorer pages (build film, simulations, structures, BOM, build guide) in `plane.yaml` `notes`, and drawings in `drawings` file_ref if the schema allows (`docs/pdl/reference.md` line 207).
5. Add one `knowledge/procedures/` record per CONNECT capability (as done for DaVinci).
6. Hold for Tristan: ledger import, viewer pages, replay player, STEP / A.param fields, Pages hosting of media.

**Proposed feed for a cost column: `redesign/qp/A/out/mfg_strategy.json`** (45 KB, built by `redesign/qp/A/mfg_strategy_build.py`, checked by `tools/check_mfg_strategy.py`, source `BOM-A.csv` via `bom_a.py`). Top-level fields: `source`, `tax_rate` 0.1025, `faa` 5.0, `budget` 2000.0, `goods_total` 1416.24, `spend` 1649.18, `reserve` 348.47, `overheads[]` (TAX 145.16, SHIP 82.78, FAA 5.00, RESERVE 348.47), `lines[]` (57), `scenarios{}` (13: full_aircraft, mvp_tethered_hover, shared_ground_gear, second_airframe_increment, order_1_bom_prices, later_lines, and 7 crash-event costs). Each `lines[]` row has: `id` (BOM id such as P01, matching the BOM-A.csv id), `name`, `qty`, `spec`, `unit_cost`, `total_cost`, `supplier_or_method`, `class`, `lead_time`, `reusable_after_crash`, `replacement_cost`, `design_dependencies`, `readiness` (e.g. LONG-LEAD), `order`, `order_note`, `price_status` (e.g. verified), `ship_group`, `subsystem`. Each scenario has `note`, `total`, `members` (id to cost), `tax`, `shipping_est`, `with_tax_ship`. A per-component cost column in the Hangar BOM tab would map `lines[].id` to the Hangar `bom.items` ids (the mapping between the two id sets was not checked). Total $1,997.65 of $2,000 (margin $2.35, includes the $348.47 crash reserve); at +30 % on the 18 unverified lines the margin is -$110.14 (`bom_a.py`, audit 2026-12-04). Prices are EST until the order is placed. Note: the `order_1_bom_prices` scenario gives $930.71 with tax and shipping, while CLAUDE.md quotes Order 1 as $953.76 (D-262); the two differ and are not reconciled here.

**What we need from you.** Answers to the 8 questions (questions 1, 2, 3 and 5 decide the demo plan); a yes or no on the data-only PR; the field in `plane.yaml` where a unit cost or order column can live; and which Hangar ids to join `mfg_strategy.json` on.
