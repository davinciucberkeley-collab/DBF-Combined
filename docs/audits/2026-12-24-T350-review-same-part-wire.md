# T-350: review of the same-part wire rule (balance lead E-HRN-14)

Fresh reviewer, 2026-12-24. EST = estimate. All trials ran in memory or in a temp folder; nothing in the repo was changed except this file.

## Verdict: PASS

0 blocking, 2 major, 7 minor.

- **The rule works on the real model.** The drawn lead passes. The four wrong versions you named (folded back, plug to plug, reversed, 5 mm short) all fail.
- **The relaxation is narrow.** Mechanical, bonded, thermal, kinematic and radio edges from a part to itself are still refused.
- **The two major items are gaps in the check and its tests, not errors in today's CAD.** The check reads the wire's centre line and not the strand that is drawn, and two of its rejection lines can be deleted without any test failing.

## Findings

| Id | Severity | Where | What | Evidence | Fix |
|---|---|---|---|---|---|
| F1 | **Major** | `redesign/fusion/check.py:79` | Only `wire.points` is tested. The strands are what is drawn, exported and collision-checked, and they are not tested. SCHEMA.md:79 says "the drawn wire" | On the real model with good points, a strand folded back to the cells gives no E-HRN-14 error. A strand that stops short of the plug gives none either. Today the one strand and the points are the same list, so the model is right. By reading, the Blender end check would not help: the harness builder puts a solder block at every strand end, and that block counts as a termination | Test the first and last point of every strand: `[l for l, _ in wire.strands] or [wire.points]` |
| F2 | **Major** | `redesign/interfaces/test_same_part_wire.py:70-92` | The two lines that reject a bad end are not pinned by any test | I removed them one at a time in a copy. Without `if d > lim` all 16 tests pass. Without `if o <= d` all 16 pass. With the tolerance at 5 mm instead of 0.5 mm all 16 pass. Each line hides the loss of the other. The second line matters: a reversed lead misses the first limit by only 0.1 mm (1.2 mm against 1.1 mm) | Add two tests: last end 5 mm above the plug (only the distance limit rejects it), and last end 0.2 mm above the cells and 0.5 mm from the plug (only the nearer-body rule rejects it). Check the message text, not just "last end" |
| F3 | Minor | `redesign/fusion/check.py:62-64` | A name matches from the start and may match several bodies, so a wrong body can count | I added a second body "JST-XH 5-pin plug cap label" on the cells' end face. A wire folded back to it passed. Even the names "p" and "j" pass. Today each name matches exactly one body in the whole model | Report an error if a name matches more than one body |
| F4 | Minor | `redesign/interfaces/merge_check.py:335` | A part's lead to itself now counts as a connection, so the "unconnected" warning is lost | Real graph without E-HRN-01 and E-HRN-13: the pack is not reported. With E-HRN-14 also removed it is reported. The loads are still reported as "unpowered", so the fault is not hidden on this aircraft. A second source with only its own lead would be silent | Skip edges with `a == b` when filling `adj` |
| F5 | Minor | `redesign/fusion/check.py:152` | `"stowed": true` on the edge skips the end check | Real model, folded wire plus that flag: no error. The flag is meant for transport edges and E-HRN-14 does not have it | Refuse `stowed` on a same-part wire in `merge_check.py` |
| F6 | Minor | `redesign/interfaces/merge_check.py:205` and `redesign/fusion/check.py:63` | A name that is not text passes the graph and crashes the CAD check | `term_a` 7 and `term_b` 8: the graph accepts them, then AttributeError. It is loud, not a false pass | Require text in `two_terminations` |
| F7 | Minor | `redesign/site/model.js:34`, `redesign/blender/blender_backend.py:799` | Both readers add the edge once per end, so the pack gets it twice | `interfacesOf('PWR-001')` run on the current model files lists E-HRN-14 twice, both with "other = PWR-001". By reading, the GLB `interfaces` property gets the same duplicate | Loop over the set of the two ends in both places |
| F8 | Minor | `redesign/fusion/check.py:78` | The end tolerance is the wire radius plus 0.5 mm, also along the wire | A lead that stops 1.05 mm short of the plug passes, 1.15 mm fails. This is the same limit as the Blender end check (`END_SEAT_MM` 0.5) | Accept, or state 1.1 mm in SCHEMA.md |
| F9 | Minor | `redesign/fusion/check.py:14-17` | The file header lists what "touch" proves but not the new rule. No tool runs the new test file | Read the header; searched `tools/` and the workflow files | One line in the header; name the test in SCHEMA.md or run it from `build_a.py` |

## 1. The real pack and wire

Stub build of `redesign/qp/A/cad/model`, part PWR-001, names "pack cells" and "JST-XH 5-pin plug". The limit is 1.1 mm.

| Case | Result |
|---|---|
| (a) real drawn wire | passes |
| (b) folded back to the end face of the cells | fails, last end 40.6 mm off the plug |
| (b2) out and back along itself | fails, last end 43.1 mm off the plug |
| (c) plug to plug | fails, first end 1.2 mm off the cells |
| (d) reversed | fails, first end 1.2 mm off the cells |
| (e) stopped 5 mm short | fails, last end 5.0 mm off the plug |
| Stopped 1.05 mm short | passes (F8) |
| Last end 5 mm above the plug | fails |
| Last end on the pack skin, 1 mm beside the plug | fails, nearer to the cells |
| First end in the middle of the pack, or on its bottom face | passes (section 3) |

The folded, out-and-back and reversed cases also fail through the full `run_checks`, not only through the helper.

## 2. What the relaxed graph rule lets through

- I tried all 4 kinds with all 12 methods, with good names. Only electrical kinds with a wire are accepted. Every mechanical, thermal, kinematic and radio case is refused.
- Missing, empty, blank or equal names are refused. So are names that differ only in capitals or in spaces at the ends.
- "pack cells" against "pack", or with a double space inside, passes the graph. The CAD check then stops both, with "same body" and "no body named".
- `merge_check.py` alone never looks at the drawing. `build_a.py` runs both, so the concept A route is covered.

## 3. Bounding boxes

- The pack is square to the axes, so its box is its true shape except for the 3 mm corner radius (EST). The box adds at most 0.9 mm at a corner. That is not a realistic false pass here.
- The check cannot tell where on the pack the lead leaves. A start in the middle of the cells passes. By reading, the collision gate stops a wire more than 6 mm inside its part (`WIRE_END_MM`).
- For a tilted part the box would be much larger than the body. No same-part wire sits on one today.

## 4. Other readers of the edges

| Reader | Effect of `part_a` = `part_b` |
|---|---|
| Power path "unpowered" | None. Better than before: the old false end also counted as a supply to HRN-002 |
| "Unconnected" | Changed, F4 |
| Floating, one-sided, ownership | None. The edge is not structural, and power acknowledges it |
| `collide_blender.py` and `collide_glb_a_blender.py` (`wire.terms`) | By reading: one host part instead of two, so slightly stricter |
| `a_assembly.py`, `secure_a.py`, `gen_interfaces.py` | By reading: none |
| `electrical.py` `_terms` | None. Both solder blocks are on the pack |
| `blender_backend.py`, Explorer `model.js` | Edge listed twice, F7 |
| `redesign/manual-kit/steps_lib.py` (K09) | By reading: a missing part would be reported twice |

Old and new `merge_check.py` on the concept A model differ by one line: the old "connects a part to itself" error on E-HRN-14 is gone. The skeleton, the examples and `redesign/subsystems` give the same findings as before.

## 5. Tests and validators

| Command | Result |
|---|---|
| `test_merge_check_d46.py` | PASS, 11 cases; output identical to the committed version |
| `test_framework.py` | 34 run, 4 failures |
| Same, on a clean copy of the last commit | the same 4 failures with the same messages |
| Same, clean copy plus the changed files | the same 4 failures |
| `test_same_part_wire.py` | 16 of 16 pass |
| `check.py --root redesign/qp/A/cad/model` | PASS, 10 modules, 0 errors, 0 warnings |
| `tools/ledger_audit.py` | 0 errors (126 requirements, 339 tasks) |

- **The 4 old failures are unrelated.** They are K09 items: a stale DATUMS.md, a 2,426 g against 2,468 g roll-up, and 3 mm box wall overlaps (two tests).
- **The new tests do test behaviour**, on small models and through `run_checks`. Of 12 deliberate faults, 9 were caught. The other 3 are F2.

## Scorecard

| Criterion | Score | Reason |
|---|---|---|
| Ledger T-350: 16 tests pass | PASS | Run here |
| Ledger T-350: a folded lead fails | PASS | Real model, points folded. See F1 for strands |
| Ledger T-350: `build_a` PASS | PASS | I ran its check step only; `build_a.py` writes files |
| SCHEMA.md `term_a` / `term_b` row | FAIL | "The drawn wire" is not what is tested (F1) |
| CLAUDE.md: CAD matches the real aircraft | PASS | The lead now ends on the pack's own plug, as on the real pack |
| CLAUDE.md: no open wire ends | N/A here | Needs the 3-D gates |

**Process.** There is no `plans/agent-log.jsonl` in this repo (`LOCAL.md`: hooks not adopted), so I could not check which agents or models ran. The ledger names the conductor as builder and asks for a fresh reviewer, which this is.

**Could it be simpler?** Slightly. The `tol` argument of `same_part_ends` is never passed and could be a constant. Nothing else should go: the solder block exclusion is needed, and its test proves it.

## Not checked

- `run_all.py`, `gen_params_a.py`, `collide_a.py`, `a_assembly.py` and all Blender jobs, as instructed. Rows marked "by reading" were not run.
- Whether the 3-D results on disk are newer than this change. The end parts of an edge feed the collision job and the geometry fingerprint (`tools/cad_fingerprint.py:88-90`), so the 3-D gates need a run that started after the edit.
- The Fusion backend, the dbf-hangar repo, and a rebuilt Explorer page or GLB.
- The real plug and lead sizes. They are marked EST in the CAD.
- The other changes in `electrical.py`, which belong to other tasks.

## Conductor's note, 2026-12-24 (after the review)

| Id | Done |
|---|---|
| F1 | `same_part_ends` tests the centre line and every drawn strand; new test with a folded strand beside a good centre line |
| F2 | Two tests added. Deleting either rejection line, the strand loop, or raising the tolerance to 5 mm now fails the tests (tried one at a time) |
| F3 | A name that fits more than one body is an error |
| F4 | A part's lead to itself no longer counts as a connection |
| F5 | `stowed` on such a wire is an error |
| F6 | A name that is not text is refused in the graph |
| F7 | Both readers list the edge once per part |
| F8 | The limit (wire radius + 0.5 mm) is stated in `SCHEMA.md` |
| F9 | Header line and test name added |

23 tests pass, `test_merge_check_d46.py` 11 of 11, `check.py` on the concept A model 0 errors, 0 warnings. These fixes still need a fresh reviewer.
