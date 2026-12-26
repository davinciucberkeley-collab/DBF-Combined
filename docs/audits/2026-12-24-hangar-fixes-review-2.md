# Review 2, 2026-12-24: hangar branch H-2 (T-314, `std/concept-a-importer`) and the H-1 follow-up

**Verdict: APPROVED, with 4 minor fixes.** No major finding.

- The values the importer writes match the source (checked on DBF-Combined 1f5dd3ea).
- All findings of review 1 that had to close are closed.
- Criteria 1 to 6 pass. Criterion 7 fails on one small item (no `PROVENANCE.md` row).
- Before the H-4 import is trusted, check the three points in section 3.

Reviewed: commits a3e1c59, 064f26f, ad52aef (`git diff 6cb3366..ad52aef`) in `../dbf-hangar-h2`. Source: `../dbf-combined-d289` (read only). Fresh reviewer, wrote none of it. Nothing was edited, committed or pushed in any checkout. Scratch copies and probes were kept outside the repos. No full import and no simulation was run.

## 1. Criteria

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | a3e1c59 closes F1, F3, F4, F5, F6 (limits only), F7, F8; F2 decided on purpose; two new calculations | PASS | 1.1 |
| 2 | `mtow_g` is 1000 x CL-A-WINDOW-MASS, never the predicted mass | PASS | `importers/dbf.py:145-151`. Own run: 2162.67 g, written as 2163. The mass check adds up part masses (1713.72 g, `checks.py:659`), so it does not compare a number with itself |
| 3 | Written values equal their source; no invented motor current | PASS | 1.2 |
| 4 | 28 ratings removed, E-WNG-01 kept; removal never makes a new PASS | PASS | 1.3, finding M1 |
| 5 | Harness mass, places, 3 % rule, waypoint curve, no exemption | PASS | 1.4 |
| 6 | Tests pass; new tests fail without their change; none weakened | PASS | 1.5, finding M3 |
| 7 | Separation, trailers, thresholds, no leak, PROVENANCE, protected folders | **FAIL** (small) | Separation exit 0. Trailers as the hangar `CLAUDE.md` asks. Diff has no personal path, university address or secret; no change in `plans/`, `ledger/`, `reviews/`, `PROGRESS.md`, `standards/`, `designs/`, baseline. No `PROVENANCE.md` row for the new importer reads (finding M2) |
| 8 | Simplicity | Done | Section 4 |

### 1.1 Claims core (criterion 1)

| Item | Result | Own check |
|---|---|---|
| F1 limit of a limit | Closed | Chain of 4: old rules give 2 PASS, new give 4 PROPOSED |
| F3 author-proposed claim as input or limit | Closed | Consumer is PROPOSED |
| F4 limit that is not a number | Closed for `ref` limits | 4 test cases. A typed text `value` is refused by the schema (`claims.schema.json`, `limit.value` is a number) |
| F5 open limit hides STALE | Closed | STALE is tested first (`graph.py:289-296`) |
| F6 rings of limits | Closed | Ring of 3, all 6 file orders: one result (all PROPOSED). Old rules: 3 results |
| F7 coupon text | Closed | New test |
| F8 text and PROVENANCE | Closed | Docstring, message and the `concept_a.py` row are right |
| F2 FAIL or STALE limit stays usable | Accepted | Sound: the value was recomputed in this run, inputs follow the same rule, and the limit claim still shows FAIL or STALE in its own row. A claim that raised has no value, so it is not usable. The commit message says this plainly |
| `cg_added_mass`, `battery_wire` | Equal to the source | Read line by line against `claims_a1_flight.py`. Only difference: 14000 rpm is passed to `_full` in the port |
| Golden values | Extracted | Inputs and outputs in `golden-d289.json` are identical to `claims.a1_flight.json` at 1f5dd3ea |
| "No claim changes status" | Holds | concept-a, -param, -reborn: identical row by row. concept-a-test-refactor: 96 PASS on the new rules (old side not compared, my scratch copy could not build it) |

### 1.2 Accuracy (criterion 3)

| Value | Written | Source | Match |
|---|---|---|---|
| `max_thrust_n` | 11.54 | CL-A-TW-FRESH-PRED 2.2744 x 1.97821 kg x 9.807 / 4 / cos 17 deg = 11.535 | Yes |
| Spin UR, LL / UL, LR | cw / ccw | `amodel/propulsion.py:57` `MRP = {'UR','LL'}`; `sitl/a_plant.py` motor list (CCW = LR, UL) | Yes, all four |
| Torque per thrust | 0.0145 m | `sitl/a_plant.py:16` | Yes |
| Pack | 2800 mAh, 4S, 100C | `mission.pack_ah` 2.8; BOM row W01 | Yes |
| Span, chord | 950, 245 mm | CAD constants `B`, `C` | Yes |
| Prop diameter | 228.6 mm | 9 in from "APC 9x4.5MR" | Yes |
| BOM links | P01, P02, W01, S1, T11 (also M01, R16) | `cad/out/parts-a.csv`. S1 gives AVN-007 and AVN-012 | Yes |
| Speeds | 18 and 13.85 m/s | `cruise_ms` 18 / `cruise_ratio` 1.3 | Yes |
| Wire gauge, diameter | from `EDGES` and the CAD wire | `dbf_harness.py`; "-" gauge is left out | Yes |
| Motor current | not written | Source has a model value only | Right |
| Stages and tools | 44 stages + 1 proxy stage | `a_build_steps.BY_ID` | Yes (finding M4) |

### 1.3 Joint ratings (criterion 4)

Checked 14 of the 29 against the present source parts.

| Edge | Old rating was for | Present joint | Removal |
|---|---|---|---|
| E-FIN-01 | printed root block on the fin tube, 40 mm | machined 6061 fitting, 38 mm | Right |
| E-FIN-02 | rib 14x12 in the block | rib 25x23 | Right |
| E-FIN-04 | rib saddle wrap, 783 N | spar through two CF bulkheads | Right |
| E-CGE-01 / 03 | 12x10 arm in socket | 10x8 tube in hub / cup | Right |
| E-CGE-05 / 09 | arm in socket / bridge in hub | doubler joints | Right |
| E-CGE-18 | pack tray to hub | arm tube in motor cup | Right |
| E-PRP-01 | M2.5 head pull-through in PETG | motor on the aluminium X-mount, M3 | Right |
| E-PRP-05 | M2.5 head pull-through | X-mount on the cup, M3x14 | Right (see M1) |
| E-MEC-03 | 1.2 mm rod, 52.5 mm | 2-56 rod, 1.83 mm | Right |
| E-MEC-08 | pushrod buckling | servo in its pocket | Right |
| E-GER-01 | foot shoe on the tube end | shoe on the tube end (new material) | Cautious: 2513 N becomes 1304 N derived |
| E-WNG-01 (kept) | spar in bore, 86 kPa x pi x 12 x 400 = 1296.8 N | same spar and bond rule | Right |

The source says itself that the rows for the printed root block, saddles and M3 motor screws describe parts that no longer exist (`structures/structures_run.md:305`).

What a removed row becomes (computed on the present meshes): 27 derived, 1 placeholder (E-MEC-03), 1 doc (E-WNG-01).

| Check | Derived | Placeholder |
|---|---|---|
| `T2.joint_rf` | not judged (`gates/discipline.py:176`) | not checked |
| `T2.joint_load` | still PASS or FAIL, on the derived number (it was PASS before) | not checked |

So no row turns into a PASS that was not one before.

### 1.4 Harness (criterion 5)

| Item | Result |
|---|---|
| Total mass | 1713.72 g before and after; HRN-001 87.0 g = 51.08 g rest + 35.92 g located |
| Places | 4 arm masses and 2 raceway masses follow the source lead routes. Moves to the host surface: 0 to 2.7 mm (limit 5) |
| 3 % rule | Rest is 2.98 % of 1713.72 g (limit 3 %). Headroom only 0.33 g |
| Is the split arbitrary? | No. Search reach of 5, 10, 20 and 40 mm all give 51.077 g |
| Waypoint curve | Largest distance to the CAD line over 15 wires: 0.99 mm (limit 1.0). See N2 |
| Exemptions | No `exposed_ok`, no raised tolerance, no baseline edit |

The 51 g rest still holds 23.8 g of battery path and about 9 g of motor lead. It has one position. If it ever passes 3 %, the battery path is the next honest item to locate.

### 1.5 Tests (criterion 6)

```
pytest -q -n 4  test_claims, test_calcs_concept_a, test_import_dbf_harness,
                test_import_dbf_reimport, test_placement_planform_ratings
185 passed, 5 skipped                       (DBF_COMBINED not set)
187 passed, 1 failed, 2 skipped             (DBF_COMBINED = the 1f5dd3ea source)
harness/ci/check_separation.py --base 8dfc801   exit 0
```

- The 1 failure is `test_golden_matches_the_source_files`: `golden.json` comes from the older source. Not caused by this branch.
- Each changed core file was set back to 6cb3366 in a scratch copy. New tests then fail for `graph.py`, `concept_a.py`, `dbf.py`, `dbf_blocks.py`, `dbf_ratings.py` and `cli.py`. The harness tests cover a new module.
- No test was weakened. One assembly test now expects the new behaviour of M4.

## 2. Findings

| Id | Severity | Finding | Evidence | Fix |
|---|---|---|---|---|
| M1 | MINOR | E-PRP-05 (X-mount on the printed motor cup) gets a derived rating from steel tension only, 9054 N. On the printed cup the source says the plate governs (MS +0.46), so the real capacity is far lower. `T2.joint_load` shows PASS on it; `T2.joint_rf` says not judged | `structures/structures_run.md:317`; `dbf_ratings.py` fastener branch | For `CT-A-M3-BOLT-MOUNT` use `placeholder`, or derive from the printed-part bearing |
| M2 | MINOR | No `PROVENANCE.md` row for what the importer now reads: `HRN_ITEMS` and its split formula, `a_build_steps`, `a_plant.py` KQ, `params-A.json` for thrust and mass limit, `BOM-A.csv` | No row for `dbf_harness.py` in `PROVENANCE.md` | Add one row with @ 1f5dd3ea |
| M3 | MINOR | Two tests on the real source are now wrong: they expect 50 steps / 43 with parts and a $1,262.50 BOM. Against 1f5dd3ea they fail (57 steps; $1,417.79). The step list also no longer equals `assembly.json`, because the spar bench steps are dropped. They are skipped here: the path is fixed to Tristan's laptop | `tests/test_import_dbf_reimport.py:44`, `test_dump_exposes_assembly_steps`, `test_concept_a_bom_total_matches_source`; run on a scratch copy | Read `DBF_COMBINED`, leave out `SPAR_BENCH` from the expected ids, update the counts |
| M4 | MINOR | The captions of 13 steps with no new part are now dropped: cut tubes, thread leads, solder the battery path and phase leads, re-terminate the packs. The hangar build view loses them with their checks. The old code folded them into the next step. The commit message does not say this | `dbf_blocks.py` `assembly_block`; own list: B0a, B0m, B0k, B1a, B1b, B2c, D0, E3b, E3h, E4p, E4b, E6a, E6. The audit (H2a-8) noted the choice | Keep the folded text ("before this step, ..."), or say in the pull request that soldering steps live only in the build guide |
| N1 | NOTE | All hangar weight checks still use 1714 g (CAD), not 1978 g predicted. Stall, hover thrust and endurance rows look better than they are | Audit H1-2; `checks.py:659` | Core proposal (T-315). Do not read a T3 PASS as confirmed until then |
| N2 | NOTE | The 1.0 mm holds for the curve through the waypoints. The gate draws part centre + waypoints + part centre. Then the same section is up to 1.6 mm off for the phase leads and 8 mm for E-HRN-01, -13 and -14, and the end pieces are not CAD line (builder: up to 39 mm) | `geom/wires.py:93-106`; own probe | Core proposal: start the drawn wire at the first waypoint |
| N3 | NOTE | The located harness moves the hangar CG forward by about 1.8 mm against our claims (EST). The hangar is nearer the truth: our source lumps the motor wire too far aft | `docs/audits/2026-12-24-harness-cg-check.md` (T-318) | Do not tune the hangar to 27.51 mm; fix the source |

## 3. Before the H-4 import is trusted

Not checked: `../dbf-hangar-h4` was not opened.

| Check | Why |
|---|---|
| The import runs code that contains ad52aef | Older code writes the old thrust, span and mass limit |
| `claims.yaml` is imported again in the same data commit | `plane import dbf` does not write claims. An old claims file reads `mtow_g` as the mass gate (review 1, F9) |
| Every new red row is explained, not absorbed in `baseline.json` | New wire gauges and routes can add FAIL rows (`T7.wiring`, `T7.electrical_rating`; builder report and audit V3 section 3.5, not rerun here) |

## 4. Non-blocking suggestions

- **Remove:** the `routes=None` branch of `wiring_block`. Only old tests use it.
- **Simpler:** in `assembly_block`, write `proxies = {c for c in component_ids if is_proxy(c)} | set(PROXIES)` once, next to `is_proxy`.
- **Simpler:** `dbf_ratings.DOC` has one entry. A single constant with its part pair would do the same.
- The typed words in the description ("two carbon arm tubes", "machined 6061 hub", "glass skin") will not follow a design change. Keep them short.

## 5. Not covered

- Full `pytest`, full `plane import dbf`, `plane validate` on a fresh import, the viewer.
- The other 15 removed ratings were not compared one by one. Their new values are all derived.
- Whether a derived value would fail `T2.joint_rf` if it were judged.
- The physics of the claims.

## 6. Process

- Two builders on T-314 (a and b), one ledger row. Their reports were read after the checks. They agree on thrust, spin, pack data, harness masses and wire distances.
- Builder b ran on its own branch; the result is one linear branch with ad52aef on top.
- The trailers name Claude Opus 5.6. The task ledger lists the builders as tier S. Correct the trailer if it should name the model that wrote the code.
- There is no agent log to check: the hooks are not used in this repo (`docs/reference/agent-standard/LOCAL.md`).
