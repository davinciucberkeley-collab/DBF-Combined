# T-203: concept-a-reborn mtow_g 1470 -> 2163 (hangar local branch design/concept-a-reborn/reimport-d284)

Commit dba200a (author Dillon Alcouffe, designs/concept-a-reborn/ only: plane.yaml, CHANGELOG.yaml). Not pushed. Tree clean at start and end.

## Source of the value (read, quoted)
- DBF-Combined redesign/qp/A/proofs/out/CHAIN.md:246: "claim **CL-A-WINDOW-MASS** Largest mass with a +-5 % window (spin cap) = **2.163 kg** (limit >= 1.963 kg, margin +10%) -- UNVERIFIED". Matches 2.163.
- docs/spec-amendments.md:2569 (Dillon's own record of this decision): "The hangar record's mass limit becomes the flying limit 2,163 g (CL-A-WINDOW-MASS) on the local branch design/concept-a-reborn/reimp...".
- redesign/params/CHANGE-LOG.md:983 (D-273, AM-103): retires the 1.47 kg gate (D-190); the row's own figure is the older "1.971 kg" window mass (pre-D-277 spin cap schedule), not 2.163. docs/spec-amendments.md:968 (AM-103 "Mass is not a hard constraint") carries no number. params-A.json has no 2.163 (it holds inputs; the window mass is a computed claim, CHAIN.md). So 2.163 kg is confirmed in CHAIN.md only; CHANGE-LOG D-273 gives the retirement, and 1.971 kg there is superseded.
- Claim is marked UNVERIFIED in CHAIN.md.

## How it was set
- `plane design set designs/concept-a-reborn requirements.mtow_g --value 2163 --why "..."` (the top-level key `mtow_g` does not exist; it lives under `requirements`). CLI output: `requirements.mtow_g: 1470 -> 2163`. CHANGELOG entry 2026-12-09T22:33:38Z, why text as specified, kind modify. T203_data/set.txt.
- The CLI changes the value only; the inline comment in plane.yaml line 21 is unchanged and now stale: `# params-A.json req.mass_gate_kg 1.47 kg (A-P1 weigh-in gate)`. The reason is in CHANGELOG, not in the comment. I did not hand-edit it. Fix would be an importer comment change or a one-line hand edit: Dillon decides.

## Importer write-back (report only, core not edited)
core/hangar/importers/dbf.py:502 `gate = P["req"]["mass_gate_kg"]["value"]` and :506 `mtow_g: {gate*1000}` with the 1.47 kg comment. So the next import writes 1470 again (params-A.json req.mass_gate_kg is still 1.47). Needs an importer change (use the window mass, owner Tristan) or the same `plane design set` after each import, like thrust (T-196).

## Validate (T203_data/validate_before.txt, validate_after.txt; both exit 1)
- Before: 45 FAIL, 4 WARN, 246 not checked, 4 n/a, 820 PASS.
- After: 45 FAIL, 9 WARN, 246 not checked, 4 n/a, 815 PASS.
- Changed rows:
  - T3.mass: FAIL -> PASS (1714 g vs MTOW 2163 g; was vs 1470). Expected, good.
  - T9.claim.CL-A-STALL: PASS (+14.1%) -> FAIL (recomputes 18.77 against <= 18, -4.3%). Worse; the claim recomputes from requirements.mtow_g (via the importer PDL map), so a higher mtow_g changes it. Not expected by the brief.
  - T9.claim.CL-A-MASS-PRED, CL-A-MASS-GATE-ROOM, CL-A-MASS-USER, CL-A-CRUISE-AVAIL, CL-A-STALL-PRED: PASS -> WARN (stored value no longer matches recompute: mass 1.9625 vs 1.9847; cruise 207.74 vs 201.79 s; stall-pred 17.876 vs 17.977 m/s). Worse (stored result no longer reproduces).
  - Net FAIL count unchanged (one FAIL out, one FAIL in); WARN +5; PASS -5.
- Meaning: the hangar claims that use mtow_g as the mass input now recompute at 2.163 kg, not the predicted 1.963 kg, and flag stall as failing. Dillon/Tristan need to decide whether those claims should read the predicted mass instead of mtow_g (mapping issue, not a design failure: CHAIN.md at the predicted mass passes stall 17.88 vs 18).

## Tests (hangar .venv)
- tests/test_build_index_design.py: 2 failed, 13 passed (T203_data/test_build_index.txt): test_bom_json_concept_a_reborn_numbers and test_build_json_stages, the two known.
- Tests naming mtow / 1470 (test_calcs_concept_a, test_claims, test_describe_markdown, test_fidelity_criteria, test_gates, test_import_dbf_v2, test_ux_errors; -m "not slow"; T203_data/test_mtow_files.txt): 3 failed, 154 passed, 5 skipped: the 3 are test_gates::test_tiers_0_5_unchanged_for_committed_designs[c172-rc / concept-a / concept-a-reborn], all in the known 13 failing on origin/main (T190_data/failing_ids_on_origin_main.txt). No new failures. Full suite not run.

## Not checked
Full fast suite; plane claim check; why the CL-A-STALL recompute is 18.77 (not traced into the calc inputs).

## Follow-up: mtow_g 1963 (second commit, same branch, not pushed)
- Source: proofs/out/CHAIN.md:102 and :138 "CL-A-MASS-PRED ... = 1.963 kg" (hangar stored value 1.9625317760 kg; CLAUDE.md "predicted 1.963 kg"). 1963 g used.
- `plane design set designs/concept-a-reborn requirements.mtow_g --value 1963 --why "predicted mass 1.9625 kg (CL-A-MASS-PRED); ... Dillon 2026-12-09"`: `requirements.mtow_g: 2163 -> 1963`; new commit after dba200a (hash in the one-line report). Inline comment on plane.yaml line 21 still says the 1.47 kg gate (stale).
- Validate (T203_data/validate_1963.txt, exit 1): 44 FAIL, 10 WARN, 246 not checked, 815 PASS. (1470: 45 / 4 / 820; 2163: 45 / 9 / 815.)
- Rows differing from BOTH earlier runs (1470 and 2163):
  - T9.claim.CL-A-MASS-PRED, -MASS-GATE-ROOM, -MASS-USER: WARN, recompute 1.97831 kg (stored 1.96253; 2163 run recomputed 1.98471). Still WARN, not back to PASS: the recompute is not exactly the stored value (+0.8 %).
  - T9.claim.CL-A-CRUISE-AVAIL: WARN, recompute 203.50 s (2163: 201.79; 1470: PASS at stored 207.74).
  - T9.claim.CL-A-STALL-PRED: WARN, recompute 17.9476 (2163: 17.9766).
  - T9.claim.CL-A-STALL: WARN (stored 15.47, recompute 17.878; limit <= 18 so it passes the limit); the 2163 run was FAIL 18.77, the 1470 run PASS.
  - T3.mass: PASS (1714 g vs 1963 g); same status as 2163, differs from 1470 FAIL.
- Net: the CL-A-STALL FAIL from the 2163 run is gone and T3.mass FAIL stays fixed: 44 FAIL (one fewer than 1470). Five PASS rows (MASS-PRED, GATE-ROOM, USER, CRUISE-AVAIL, STALL-PRED) plus STALL are WARN, because the hangar recompute from the CAD component sum (1714 g + allowances) does not equal the stored predicted mass; this is independent of the mtow_g value apart from the size of the gap.
- tests/test_build_index_design.py: 2 failed (the two known), 13 passed (T203_data/test_build_index_1963.txt).
