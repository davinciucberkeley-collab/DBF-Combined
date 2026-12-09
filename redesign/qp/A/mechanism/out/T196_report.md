# T-196: concept A re-import on top of hangar main (local only, 2026-12-10 session)

## Result in plain words
A local branch `design/concept-a-reborn/reimport-d284` in dbf-hangar is built on origin/main `ff6af0f` with one commit, `434c9c1`, touching only `designs/concept-a-reborn/` (68 files: plane.yaml, claims.yaml, import-report.json, CHANGELOG.yaml, 64 mesh files). Nothing pushed, no PR touched, main and other branches untouched, tree clean. Data is the current design (0.95 m span, 139 components, 185 attachments, BOM goods $1,408.32 over 57 lines, predicted mass line in the description 1.963 kg). Two things could not be done the way the brief hoped: (1) the 77-step sequence cannot be carried and the importer's own 49-step sequence also fails gate T7.assembly.once (it places the spar and five plugs twice); no plane command removes a step, so I left it failing instead of hand-editing; (2) the fast test suite result is in the last section (see "Tests").

## How the import was run
- `plane import dbf --dbf-root ../DBF-Combined --concept A --id concept-a-reborn` (main's importer; `git diff a2299d3 origin/main -- core/hangar/importers schema` is empty, so importer and schema are unchanged since PR 16's base). Exit 0, 12 m 48 s, DBF-Combined HEAD 62b7f29a. Then `plane claim import-dbf ../DBF-Combined A designs/concept-a-reborn` (115 claims).
- Reconcile with `plane design apply --edits T196_data/edits.yaml` (137 edits, one batch CHANGELOG entry; generator: T196_data/make_edits.py). Not run: `plane baseline update` (baseline.json stays main's).
- The importer still emits the zero-quantity line r09, so r09 was removed with the same edit (as T-162 did); it is not "dropped by the importer" as the knowledge file said.

## Reconciled disagreements
| Field | Main | PR 16 | New (this branch) | Verdict, source |
|---|---|---|---|---|
| Span, mass in description | 0.90 m, 1.918 kg, D-264 | 0.95 m, 1.963 kg, D-283 | PR 16 text (D-283) | ours, CLAUDE.md, params-A.json |
| Components / attachments | 131 / 176 | 139 / 185 | 139 / 185 | ours (importer) |
| BOM P04 | 46.11 | 45.66 | 46.11 (verified 2026-12-09, DBF-Combined record) | agree with main; our 12-09 read is newer than main's 12-08 webfetch |
| BOM V02 | 22.83 | 23.08 | 22.83 (2026-12-09) | same |
| BOM M02 | 1 x 8.99 RMRC set | 2 x 1.89 DuBro | ours | D-269; main's webfetch record dropped because it priced a different part |
| BOM R08 | qty 3, 0.90 m | qty 2, 0.95 m | qty 2; main's 2026-12-08 webfetch record kept (price 12.26 agrees) | ours + main evidence |
| BOM R09 | qty 1 | absent | removed | ours (T-115 / D-272) |
| BOM R12 | 12,500 cSt 15.00 | 40,000 cSt AMain 10.99 | ours | D-283; now Back Order |
| BOM R16, S1, S2 | absent | present | present | ours |
| BOM B03, V07, S1, S2 | 17.00 / 34.95 / absent / absent | 9.99 / 23.99 / 10.19 / 5.37 | ours | ours (later dated human read); NOT machine-readable: needs a human vendor read |
| BOM B03, S2 URLs | search / skygeek | search URLs | Amazon dp links (CSV c53fca0a) | ours |
| BOM verified records | main webfetch 2026-12-08 with evidence URL on G01 M01 P02 R02 R07 R08 V01 W02 W03 W08 | browser, 11-14 to 11-15 | main's record kept on those 10 lines (price agrees, date same or newer) | keeps evidence |
| Goods total | 1418.57 | 1408.12 | 1408.32 | T189 corrected value; accurate set |
| Assembly | 44 steps hand text (D164) | 49 importer steps | 49 importer steps, each note rewritten as "ID: title | line | Check: check" plus `tool`, from a_build_steps.py at 62b7f29a | see below |
| max_thrust_n (4 motors) | 11.7 | 11.7 | 8.81 (importer value, left as the brief said) | NOT chosen; Dillon decides |
| requirements.mtow_g | 1470 | 1470 | 1470 | stale, left; Dillon |

Main-added items kept: the ten verified records above. Nothing else of main's was design data from us: authors, status, requirements, morphology, flight, wiring are identical in main, PR 16 and the fresh import. Main's hand text for the 11 build steps that contradict the current design (950 mm spar, 40,000 cSt, 33 mm pads, 1.90 mm hole, silicone soft mount, plug order, RX hood) is replaced by current text. Main's hand text for the other steps is replaced by current a_build_steps.py text of the same step ids (D164 was derived from the same file at e7170de, so wording differences are in the current file).

Assembly detail: the 77-step sequence (162 placements) cannot be carried because T7.assembly.once forbids a part placed twice; the owner of the gate has to relax it. Marker, bench and split steps (the 28 steps with no new parts) appear only as "before this step" notes inside the importer's captions, which my rewritten notes no longer include. The importer's own sequence duplicates wng-002, wng-003-c, wng-004-l/r, wng-005-l/r (bench steps A2b, A3, A4, A5, then A2); the cleanest fix is an importer dedupe (core, Tristan) or removing those four steps (needs a hand edit; `plane design apply` refuses removal by index and refuses `set` on a list of steps).

## Gate results (`plane design validate designs/concept-a-reborn`, exit 1; T196_data/validate.txt)
Branch: 46 FAIL, 4 WARN, 246 not checked, 819 PASS. origin/main same command: 51 FAIL, 7 WARN, 777 PASS (validate_origin_main.txt). With max_thrust_n 11.7 the branch gives 45 FAIL (validate_thrust_11p7_alt.txt).
New FAILs on the branch against main, one line each:
- T7.assembly.once: duplicated spar and five plugs (importer sequence), see above.
- T3.control_authority: pitch ratio 1.24 against 1.5, because max_thrust_n is the importer's 8.81 (gone with 11.7).
- T8.bom.line.avn-007 and avn-012: new purchased parts (silicone pads, spacers) without a BOM line in the imported mapping (S1 etc. not linked to them): data link for Dillon.
- 10 TypeError claims (TW-FRESH/SAG gate and pred, WINDOW-PRED/GATE/MASS, MOTOR-I, PROP-RPM, ESC-I): hangar core lacks the D-277 `v_limit` inputs; same 10 as T-162 (Tristan's calc update, plan unit U20.13 brief a).
- T1.point_mass_location, T3.mass, T7.transport packed-airframe: same checks fail on main with other numbers (1714 g against 1675 g; box 438 x 492 x 900 against 438 x 489 x 900), listed as "new" only because the text differs.
Gone against main: T1.attachment_contact E-PWR-04; T8.bom.verified b03, g05, r12, w07; 13 claim FAILs that are stale on main (CRUISE-AVAIL, MASS-PRED, MASS-GATE-ROOM, VIB-*, PITCH-USE, HORN-*, CUTS-REQUIRED, ELEVON-TORSION-FOAM, LINKAGE-FREEPLAY) because the new data passes them. Both: T7.assembly.touch (wng-010-r/l), T6 undriven WARNs.
Other commands: `plane claim check`: the same 10 TypeError FAILs, 5 SKIP, 41 PASS recomputed, plus a new WARN (CG-TRIM-AFT stored 27.53 recomputes 27.59). `plane bom cost`: $1408.32, 57 lines, 11 unverified. `plane baseline check`: baseline.json is main's, not refreshed; the long SKIP/FAIL list in claim_baseline_bom.txt is "no longer present" rows. build-index (`--design concept-a-reborn`, temp folder outside both repos): exit 0.

## Tests
- tests/test_build_index_design.py: 9 passed, 1 failed (test_bom_json_concept_a_reborn_numbers stops at the first assert; test_build_json_stages would also fail). Pinned values that the data breaks (core test, not edited), old to new:
  - BOM rows 55 to 57; total_usd and mvp_usd 1418.57 to 1408.32; reusable 900.53 to 877.35; consumable 518.04 to 530.97; remaining 581.43 to 591.68; subsystems p 147.47 (same), w 246.78 (same), v 358.52 to 347.56, m 36.97 to 31.76, r 253.46 to 250.83, t 224.92 (same), g 118.45 (same), b 32.0 to 24.99, and a new key "other" 15.56 (S1 + S2).
  - Build stages 43 to 48; stages[2] id "A2" with parts ["wng-002"] to id "A2b" with parts ["wng-002"] (importer order). Stage 0 title, line, check and tool prefixes still match.
- Fast suite `-m "not slow"`: see the final section.

## For Tristan (agree)
Core calc inputs v_limit / v_sag_rest (10 claims); re-pin the values above; decide an importer dedupe for repeated placements; avn-007 / avn-012 BOM mapping; step 43 vs 48 stage pin.

## For Dillon (decide)
max_thrust_n 8.81 (importer, left) vs 11.7 (main and PR 16, D-262, CHANGELOG reason: hover pitch row); mtow_g 1470 stale against 1.9625 kg; R12 damper fluid is Back Order against the 2027-01-29 go/no-go; C2 lead strip 10.0 g (guide) vs 10.5 g (R11); whether to relax T7.assembly.once for the 77 steps; whether to run `plane baseline update`.

## Needs a human vendor read
B03 (Amazon B09K7G51KJ, 9.99), V07 (Amazon B08GY9NYRM, 23.99; fallback 34.95), S1 (Zoro, 10.19), S2 (Amazon B0002UEPVI, 5.37), W07 (EST, no page).

## Not checked
Build-step Check fields against cad_mass.json; every vendor page (none opened this session, no web); other 40 BOM lines' text; the CHANGELOG date is the tool's own timestamp (2026-12-09T20:21Z, not 2026-12-10; I did not hand-edit it); baseline update; slow tests; sims not run. The CHANGELOG has one batch entry (`kind: batch`, 137 keys), not one per field.

## Commit rules
One commit, author Dillon Alcouffe, message ends with the two required trailer lines. Note PR 16's commit also touched PROVENANCE.md; this one does not (its source sha row is not updated).

## Commands for Dillon (not run)
Update PR 16 (needs a merge or a force, because PR 16 was based on old main):
```
cd C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/dbf-hangar
git switch design/concept-a-reborn/reimport-d283
git merge origin/main   # conflicts in plane.yaml and CHANGELOG.yaml; resolve by taking branch reimport-d284's files
git checkout design/concept-a-reborn/reimport-d284 -- designs/concept-a-reborn
git commit   # trailers as above
git push origin design/concept-a-reborn/reimport-d283
```
New PR (cleaner):
```
cd C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/dbf-hangar
git push -u origin design/concept-a-reborn/reimport-d284
gh pr create --base main --head design/concept-a-reborn/reimport-d284 --title "concept-a-reborn re-import D-284 on current main"
```
The new PR is cleaner under the repo's rules (one design id per branch, no rewriting of a pushed branch, designs-only commit, no merge conflict). But main's plan unit U20.13 says "integration with PR #16's commits so GitHub shows it merged": Tristan may want PR 16's commits in history; then use the PR 16 route and close the new one.

## Fast suite result (not complete)
First run `pytest -q -m "not slow" -n auto`: reached 97% with 4 failures (progress dots in `T196_data/fast_suite_xdist_hung.txt`; the failing ids were not printed because the run hung on its last test and I killed it). The 13 known failing ids (T190 list) include 7 test_baseline, test_design_propose, 2 test_overlay_baselines and 3 test_gates ids; 4 failures is fewer than 13, so the new data is not shown to add failures, but this is NOT verified by id. The only new failure I can name is test_bom_json_concept_a_reborn_numbers (and test_build_json_stages, same pins) from the file run above. A serial re-run (no xdist) was started in the background and writes `T196_data/fast_suite.txt`; it was at 3% when I stopped and may still be running; its last line is `exit N` when done. Read that file before relying on the suite. Not done: comparing the final failing ids with the 13 known ones.

## Update after the conductor's thrust decision (supersedes the thrust rows above)
- max_thrust_n is now 11.7 N on all four motors (second commit `38bd5b4`, designs only, applied with `plane design apply`, why cites D-262: 11.70 N cap from prop_a.py at the 0.94 spin cap with the 0.93 derate, about 1,193 gf; the importer's 8.81 N is the old 0.90-cap figure). The branch is now `434c9c1` plus `38bd5b4` on origin/main ff6af0f; tree clean.
- Final validate (`T196_data/validate_final.txt`): 45 FAIL, 4 WARN, 246 not checked, 819 to 820 PASS; the T3.control_authority FAIL listed as new above is gone. origin/main: 51 FAIL.
- Importer hard-codes 8.81 (core/hangar/importers/dbf.py:573-575): needs the owner's core fix; until then every re-import needs this edit again. The "for Dillon (decide)" thrust item is closed by the conductor's decision.

## Corrections after review T-198 (2026-12-10)
- Fast suite: the serial run (T196_data/fast_suite_serial.txt) finished: 15 failed, 1968 passed. The 15 are the 13 ids that fail on origin/main (T190_data/failing_ids_on_origin_main.txt) plus the two tests pinned to the old data (test_bom_json_concept_a_reborn_numbers, test_build_json_stages). Timing caveat: the run went from about 13:05 to 13:30 and the thrust commit 38bd5b4 landed at 13:21, so tests after that point read the newer plane.yaml; the suite was not re-run on the final commit.
- '45 FAIL against 51' compares the branch with origin/main at ff6af0f. origin/main has moved since (7531798 and later) and now includes 936cd8a, the owner's calc inputs for v_limit / v_sag_rest; the statement that the hangar core lacks v_limit is out of date, and the counts on both sides should be re-measured before a PR.
- The sections above that say the fast suite was not finished describe the state before these runs.
