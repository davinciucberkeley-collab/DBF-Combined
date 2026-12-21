# Team handoffs: Vaibhav, James, Tristan (T-130, 2026-12-04)

Facts read from the repo on 2026-12-04; counts, sizes and masses in (a), (b) and the cost-feed figures in (c) were re-read on 2026-12-08 (T-153) against the post-D-278 design (0.95 m span, D-279 CAD). EST = estimate; "not checked" = not opened or not run. Nothing was rebuilt.

## (a) Vaibhav: CAD files for simulation

| Item | Path | Size / count |
|---|---|---|
| Whole aircraft STEP, full detail | `redesign/qp/A/cad/step/concept-a-whole.step` | 27.49 MB (27,490,993 bytes; read 2026-12-08) |
| Whole aircraft STEP, lite (parts above 400 polygons decimated to 25 %) | `redesign/qp/A/cad/step/concept-a-whole-lite.step` | 13.9 MB (13,864,269 bytes; read 2026-12-08) |
| Per-part STEP | `redesign/qp/A/cad/step/parts/<PART-ID>.step` | 137 files (read 2026-12-08), with `step_check.csv` (137 rows plus a header) |
| GLB, full / optimised | `redesign/site/assets/concept-a.glb`, `concept-a.opt.glb` | 12.5 MB / 2.6 MB (12,480,128 / 2,629,028 bytes, 2026-12-08); includes wires, which the STEP does not |
| STL (printed parts only) | `redesign/qp/A/drawings/out/stl/` | 38 files, 2.8 MB |
| Mass properties | `redesign/qp/A/sitl/cad_mass.json` (made by `sitl/cad_mass.py`) | 1 file, 883 bytes |
| Per-part check table | `docs/integration/davinci-step-parts.csv` | 129 rows (see "Stale" below) |

**Units and axes.** STEP: mm (`redesign/qp/A/cad/step/README.md`). CAD source: metres, x aft from the wing leading edge, y right, z up in cruise (`redesign/qp/A/cad/amodel/common.py` line 12). Per-part mass / CG in viewer-data: g and m, same frame (`docs/integration/davinci-mapping.md` line 76). `cad_mass.json` is in the CAD frame for cg_x/y/z and Ixx/Iyy/Izz ("I_cad_axes"); the SITL plant uses x forward = -x_cad, y right, z down = -z_cad (`sitl/cad_mass.py` docstring). The STEP README says "aircraft frame, mm", which is the same frame as the CAD (not separately verified in the STEP files).

**Mass-property file contents** (`cad_mass.json`): mass_basic_kg 1.71424, CG x/y/z 22.96 / -3.57 / 6.78 mm (pack at the forward stop), Ixx 0.09258, Iyy 0.03656, Izz 0.10341 kg m2 (file read 2026-12-08), prop hub x, motor station, elevon hinge inertia, pack x range -53.5 to -20.5 mm, trim 29 mm. It is "CAD declared masses, basic, no growth": it is not the 1.979 kg flying prediction (D-286; 1.963 kg before) (CL-A-MASS-PRED = 1.979 kg (D-286) in `proofs/out/CHAIN.md`, run 2026-12-06 after D-278). Inertia products (Ixz) are dropped. Flying CG (pack at the 29 mm aft stop) is 27.53 mm (CL-A-CG-TRIM-AFT, CHAIN.md). The earlier values in this file (1.688848 kg, 1.934 kg, 27.76 mm) were the pre-D-278 state.

**Known limits.**
- Faceted STEP built from meshes (flat triangle faces), not B-rep with true curved surfaces and not parametric features (README, "Know before you use them"). Good for viewing, fit checks, measuring, slicing; not for feature editing or meshing with exact curvature. The parametric source is the Python CAD in `redesign/qp/A/cad/amodel/`.
- 9 parts are not fully closed solids (CGE-006, MEC-003-L/R, WNG-008-LU/RU open sheets; FIN-005-L/R, PRP-004-UL, WNG-012 partly open). Check `parts/step_check.csv` (bodies vs closed_bodies) before using volume.
- The wing core WNG-001 is 6 closed solids.
- Wires are not in the STEP (GLB only). Props have real blades, but no propeller aerodynamics is in any CAD file; aero and plant models are in `redesign/qp/A/sitl/a_aero.py`, `a_plant.py`.
- STEP files use Git LFS.

**Is the STEP set current with D-272?** `python -I tools/refresh.py --check` today listed 4 stale targets (ga_sheet, status, bibliography, explorer) and **not `step`** on 2026-12-04, so by the content fingerprint the STEP set then matched the current geometry. That statement is superseded: the span change D-278 (0.95 m) rewrote the whole-aircraft STEPs (2026-12-06) and the parts folder now has 137 STEPs (read 2026-12-08), matching the 137 parts of `redesign/qp/A/cad/out/REPORT.md` (2026-12-06). The `refresh.py --check` result for `step` was not re-run in T-153. The 137 includes AVN-011, AVN-012, AVN-013, MEC-009-L/R, which the 129-row list lacks. **But the text around it is stale:** `step/README.md` still says "D-267", "129 parts" and 27.3 / 13.6 MB, and `docs/integration/davinci-step-parts.csv` has 129 rows against 137 STEP files. Use `parts/step_check.csv` (137 rows) as the part list. Not checked: a file-by-file volume compare against the GLB.

**What we need from you.**
1. Which tool and which model fidelity your simulation needs (rigid body with mass and inertia from `cad_mass.json`, or geometry for CFD or contact)? A faceted STEP may not be enough for contact or meshing.
2. Which frame and unit you want for the mass file (SITL body frame x forward, z down, or CAD frame).
3. Whether you need extra outputs (per-part inertia tensors, hinge axes, motor positions; the linkage poses are in `redesign/site/assets/sims3d/linkage.json`).
4. What results you will send back, and in what file form, so we can store them as claims.

## (b) James: requirements, claims, tests in machine-readable form

All paths under `redesign/qp/A/`. Counts read 2026-12-04 from `proofs/out/graph.json` (re-read 2026-12-08; meta `generated` 2026-12-09 00:50 UTC, ok = true, 0 errors, 4 warnings).

| File | Content | Count |
|---|---|---|
| `proofs/out/graph.json` | The whole chain: schema `proofs/1`, nodes and edges | 605 nodes: 230 parameter, 114 claim, 94 calculation, 67 part, 51 source (type counts: 31 file, 15 repo, 5 code), 23 requirement, 16 test, 10 assumption. 1,315 edges by type: about 394, uses 369, cites 230, verifies 155, derives-from 110, assumes 57 |
| `proofs/claims.a0_base.json` | Sources, assumptions, requirements, tests | 94 nodes |
| `proofs/claims.a1_flight.json` | Flight claims and calculations | 65 nodes (37 claims) |
| `proofs/claims.a2_struct.json` | Structure claims | 118 nodes (62 claims) |
| `proofs/claims.a3_program.json` | Programme (mass, cost, schedule) claims | 23 nodes (14 claims) |
| `params-A.json` | Parameters, generated by `proofs/gen_params_a.py` | 16 top-level groups |
| `REQUIREMENTS-A.md` | Requirement text A-ids (human readable) | 23 requirement nodes in the graph; the markdown file is 78 lines |
| `TEST-PLAN-O4B.md` | Physical test plan TP-1 and on | 20 distinct TP numbers, 356 lines; 16 test nodes in the graph, all PROPOSED |

Status of the 114 claims in the graph: 81 UNVERIFIED, 29 CHECKED, 4 PROPOSED, **0 FAIL** (graph.json counts, re-read 2026-12-08). 0 VERIFIED: no claim has independent evidence from a physical test, because nothing is built. Requirements: 4 CHECKED, 19 UNVERIFIED. Validators: `python -I redesign/qp/A/proofs/run_all.py` (recomputes every stored number), `python -I tools/ledger_audit.py`.
Note: `docs/requirements.md` (R-ids, 126 requirements per `tools/ledger_audit.py`) and `docs/task-ledger.md` (T-ids) are the programme-level files; they are a separate id space from the A-ids.

**How the regeneration graph could feed shared requirements and test infrastructure.** `tools/refresh.py` has a `TARGETS` dict: each target names its input files, output files, commands, `after` dependencies, estimated seconds and a lock (e.g. Blender). `tools/cad_fingerprint.py` builds the CAD once without Blender (8-15 s) and writes `redesign/.refresh_work/fingerprint.json` with four digests (geometry, appearance, properties, constants) and per-part digests, so a change is classified by kind: a colour change re-runs 3 targets (predicted 120 min, was 213 min), a dimension change re-runs everything, a BOM price change re-runs only the BOM-side targets (`docs/audits/2026-12-04-regen-profile.md`, T-125; 33 tests in `tools/test_refresh.py`). Proposal (not built): (1) export `TARGETS` plus the fingerprint as JSON, so a shared test runner can ask "which claims and tests does this change invalidate?" by joining target inputs to the claim `parts` and `file` fields in graph.json; (2) use the per-part digests to mark which claims' `parts` lists changed; (3) keep claim status in graph.json as the single store of pass / fail. Not checked: whether graph.json `parts` fields cover every claim (many claims list only some parts), so the join would miss claims that do not name their parts.

**What we need from you.** 1. The schema you want for requirements and tests in the shared infrastructure (we can map `proofs/1` nodes to it). 2. Which of the 16 proposed tests (TP list) you will own or run first. 3. A format for returning measured results so a claim can move from UNVERIFIED to VERIFIED with evidence. 4. Whether the machine-readable files are enough, or you need an export in a different format.

## (c) Tristan: dbf-hangar questions, data-only steps, cost feed

Hangar provenance (which import is on hangar main, which is only on an unmerged branch) is stated once, corrected 2026-12-05, in `docs/audits/2026-12-04-hangar-migration.md` (provenance note after item 14). It is not restated here. The re-import is pending the 3-D gates (T-134, `docs/audits/2026-12-05-hangar-reimport.md`).

**The 8 questions.**
1. Provenance as in the migration file: may we open further data-only PRs on `designs/concept-a-reborn` (re-import from the current main, bom / assembly updates) the same way, and will you accept the 18-FAIL baseline refresh in a second commit?
2. Ledger step 8 (D-127, D-128, D-212 to D-265, now to D-273): do you want to import it, or give us a one-time exception to run `plane ledger import-dbf`? T139 is still open.
3. Is there (or will there be) a Studio mode or page for: build guide, build film / media, 3-D replays of flight / landing sims, cost column and order view in the BOM tab? If not, would you take a PR from us under `viewer/` (O12-style branch) or do you prefer to build it?
4. Does the viewer play `plane assembly animate` glb output? How many steps does `assembly.sequence` support versus our 77 gated steps?
5. Is a `media` or `video` role allowed in `files:` / `drawings` file_ref, and how big can LFS assets be on the Pages build (our film is large)?
6. Can the stored-result `.fea.json` accept results from our `qp/A/structures` scripts (cge-001 shows SF 0.37 in your gates versus the team's margins)? Which FEA is authoritative?
7. Will `A.param` (ArduPilot parameters) and STEP export get a PDL field or op?
8. Python 3.12 requirement: PR #15 ran on 3.14; any importer issue we should know (O10)?

**Data-only steps (design folder only, our own PR branch).** The six steps and the 2026-12-05 re-import note are in `docs/audits/2026-12-04-hangar-migration.md` section 5 (not copied here).

**Proposed feed for a cost column: `redesign/qp/A/out/mfg_strategy.json`** (46 KB, built by `redesign/qp/A/mfg_strategy_build.py`, checked by `tools/check_mfg_strategy.py`, source `BOM-A.csv` via `bom_a.py`). Top-level fields: `source`, `tax_rate` 0.1025, `faa` 5.0, `budget` 2000.0, `goods_total` 1418.83, `spend` 1643.09, `reserve` 348.47, `overheads[]` (TAX 145.43, SHIP 73.83, FAA 5.00, RESERVE 348.47), `lines[]` (58), `scenarios{}` (13: full_aircraft, mvp_tethered_hover, shared_ground_gear, second_airframe_increment, order_1_bom_prices, later_lines, and 7 crash-event costs). Each `lines[]` row has: `id` (BOM id such as P01, matching the BOM-A.csv id), `name`, `qty`, `spec`, `unit_cost`, `total_cost`, `supplier_or_method`, `class`, `lead_time`, `reusable_after_crash`, `replacement_cost`, `design_dependencies`, `readiness` (e.g. LONG-LEAD), `order`, `order_note`, `price_status` (e.g. verified), `ship_group`, `subsystem`. Each scenario has `note`, `total`, `members` (id to cost), `tax`, `shipping_est`, `with_tax_ship`. A per-component cost column in the Hangar BOM tab would map `lines[].id` to the Hangar `bom.items` ids (the mapping between the two id sets was not checked). Current (`mfg_strategy.json` fields as read 2026-12-08; `python -I redesign/qp/A/bom_a.py` run 2026-12-08): total $1,991.56 of $2,000 (margin $8.44, includes the $348.47 crash reserve); at +30 % on the 19 unverified lines (of 58) the total is $2,116.39 (margin -$116.39). The earlier figures in this paragraph ($1,983.42, $1,997.65 and others) are superseded. Prices are EST until the order is placed. Note: the `order_1_bom_prices` scenario gives $930.71 with tax and shipping, while `ORDER-1.csv` shows $953.76: that file still lists V07 at the pre-D-272 SparkFun price, a $23.05 difference (`redesign/qp/A/MANUFACTURING-STRATEGY.md` section h, reconciliation line).

**What we need from you.** Answers to the 8 questions (questions 1, 2, 3 and 5 decide the demo plan); a yes or no on the data-only PR; the field in `plane.yaml` where a unit cost or order column can live; and which Hangar ids to join `mfg_strategy.json` on.


### Draft for Tristan and Douglas, 2026-12-09 (AM-164)
Explorer into the hangar viewer in stages (BOM and budget mode first): `docs/integration/explorer-merge-proposal.md`. Draft, not sent. Hangar pull request 16 is open (data only).

### Note for Tristan, 2026-12-09 (AM-147): stall claim and the local re-import

- Local hangar branch `design/concept-a-reborn/reimport-d283` (commit 87f188d, from the T-147 tip d93185f) holds concept A at the D-283 state. Not pushed, no PR. Record: `docs/audits/2026-12-08-hangar-reimport.md` (validate 14 FAIL / 191 WARN / 819 PASS).
- Stall claim: CL-A-STALL-PRED was skipped in the hangar ("calc function 'stall_pred' is not registered", `core/hangar/claims/graph.py:247`; your dry-run log of 2026-11-20 already lists it). Our `stall_pred` was the same formula and the same six inputs as your `stall` (`core/hangar/calcs/concept_a.py:147`). Changed on our side, nothing needed from you: CALC-A-STALL-PRED is now registered on `stall` in `redesign/qp/A/proofs/claims_a1_flight.py`, so the export says `function: stall`. No number changes (1.3 Vs 17.88 against 18 m/s at that date; 17.95 after D-286). The 2026-12-06 record's "passes in the hangar" for this claim was wrong: it was never recomputed there.
- Still needed from you: the calc update for the 10 claim checks that fail with a TypeError (the D-277 voltage-scheduled spin cap inputs, `v_limit`), listed in the re-import record. The hangar calc code was not touched.
- Also open on the hangar side: CL-A-WINDOW-MASS-STATIC reads SKIP; the hangar cost figure $1,408.12 is goods only (our total with tax, shipping and reserve was $1,982.74; since D-284, 2026-12-09: goods $1,408.32, total $1,982.96; since D-285, T-202: goods $1,408.30, total $1,982.94; current since T-270, D-287, 2026-12-21: total $1,983.71, margin $16.29, Order 1 $926.51).
- Douglas asked (via Dillon, 2026-12-08) that the concept A Explorer be merged into the hangar repo eventually (T-160). Question for you: pages inside the hangar viewer, or its own section?
