# T-185: independent review of the DaVinci native-rebuild work, T-171, T-175, T-176, T-179, T-180, T-181 (2026-12-09)

Reviewer: fresh instance, wrote none of the work. Style: docs/reference/REVIEW-STYLE.md. No DaVinci call, no web request, the token was not read. Offline scripts were run from a scratch copy so no evidence file was overwritten. Paths are under `redesign/qp/A/mechanism/out/` unless stated. `standards/` does not exist in this repo; criteria are the 7 in the brief plus the AM-181 text in `docs/spec-amendments.md:2163`.

Validators: the offline comparison scripts were re-run (see criterion 1). `tools/ledger_audit.py` was not run (not asked).

## Verdicts

| Task | Verdict | Why |
|---|---|---|
| T-171 | NOT VERIFIED | numbers reproduce exactly, but 2 of its 3 PASS builds (FIN-005-R, WNG-008-RL) carry a `CAD_MESH_NON_MANIFOLD` warning that is not disclosed (M2) |
| T-175 | NOT VERIFIED | numbers reproduce; the "stale solid CAUSE FOUND" claim is contradicted by its own probe values (M4); the 48-gon passes are disclosed honestly |
| T-176 | NOT VERIFIED as worded | trial numbers and workaround errors recompute; "cannot be made" is stronger than the evidence (M5) |
| T-179 | NOT VERIFIED | FIN-004-R "1 solid vs 2, not explained" is explained in the response and the constructor (M1); HRN-004 "not reproducible" claim was disproved the same day and the ledger row was not annotated (m1) |
| T-180 | VERIFIED for section 9.14 copies, check and content comparison; ready-to-delete labels partly unsupported (m6) | 4 files support the stated results |
| T-181 | NOT VERIFIED | M1, M3; "No dimension or pass line was adjusted" is not accurate |

## Findings

Critical: 0. Major: 5. Minor: 12.

### Major

M1. FIN-004-R "1 native solid against 2 STEP bodies, cause not found" is a non-finding. T181_report.md:30 and the ledger T-181 row; T179_report.md table row FIN-004-R "not explained".
- Evidence: T179_data/build_out_r3.json and r5.json carry diagnostic `CAD_BODY_IN_PIECES`: "this is one body in 2 separate lumps of material that do not touch". The constructor says the same: wing.py:1364 name text "it splits the 3 mm fairing into an upper and a lower piece". The STEP has 2 closed bodies, 54524.853 and 54524.845 mm3 (re-run of a4_step.py), no common volume.
- Fix: replace "cause not found / something thin joins the halves" with "native is one part in 2 lumps, as the STEP". The stated gap disappears and the PASS is cleaner.

M2. Undisclosed `CAD_MESH_NON_MANIFOLD` on PASS builds. T171_report.md result table (FIN-005-R, WNG-008-RL); ledger T-171 row.
- Evidence: T171_data/build_out_r1.json diagnostics: FIN-005-R "2 edge(s) carry more than two triangles", WNG-008-RL 3 edges, WNG-008-RU 1 edge. knowledge/davinci-loft-2026-12-09.md section 7 itself says this warning means the shape "would not export" (trial 21). STEP export was never run for any native part.
- Fix: add the warning to the PASS rows and the ledger row; state "not export-tested".

M3. T181_report.md "Not done": "No dimension or pass line was adjusted" is not accurate.
- CGE-006: T-179 compared against the repo voxel volume 13460.7 (+1.37 %, "cause not found", not a pass or miss). T-181 changed the reference to a self-sewn STEP-sheet volume (13646.923, which I reproduced; 4 repeated directed edges remain) and called the voxel "the outlier". The voxel cause was never tested (the constructor's own OCC solid was "not run", T181_report.md A.1). The STEP stores no volume (step_check.csv blank), so this PASS is against a reference the task built.
- HRN-004: after the +2.94 % miss the octagon trim was added from the repo kernel (legitimate, constructor-backed), and the 45 degree staircase NSUB=8 was chosen after numeric volume comparison against the STEP (T181_data/README.md "within 0.005 % of STEP at NSUB=8"; trim2 and trim16 sources exist in native/). The report says "8 sub-slabs" without saying it was selected against the STEP value.
- FIN-004-R: shoe notches added after the +0.147 % miss (disclosed as two rows; constructor-backed at electrical.py:1561 / wing.py:1378).
- Fix: replace the sentence with the list above; label CGE-006 "PASS against a sewn-sheet reference built in T-181".

M4. T-175 "FIN-009-R stale pre-cut solid: CAUSE FOUND" is not supported as written. T175_report.md section 3; ledger T-175 row.
- Evidence (T175_data/build_out_r3.json, r4.json, build_in4.json): probe E1 (plain rectangle plate 2200 mm3, cut by circle R 12.5, target `up`) returns `cu` = 2882.480, the same number as the real FIN-009-R `cu`; E2 (different plate) returns the same 2882.480. The renamed twin of E1 (E5, `pu`) returns 1786.282, which is the geometrically correct cut (E3, E4 values scale consistently: E4 250.0 = 12.5 x 0.5 x 40). So in the `up` runs `cu` is not computed from its own sketches. It matches the earlier FIN-009 `cu` from T-171 r3. That points to a stale or cached feature output, not just "the identifier". The report calls E1-E4 "reproductions" and says "the problem was the identifier, not the geometry"; the E1 versus E5 volume gap is not mentioned. The E5 source file is missing from T175_data/native/ (only inside build_in4.json).
- Why it matters: if the build cache can return another build's feature output, every PASS value deserves that caveat. The PASS values here are protected by agreement with the independent STEP volume to 0.001 to 0.03 %, so I do not call them wrong.
- Fix: report the E1 / E5 discrepancy; downgrade to "binding failure reproduced; stale output suspected"; save the E5 source file.

M5. T-176 conclusion wording. knowledge/davinci-loft-2026-12-09.md "Bottom line" 1 and section 3; ledger T-176 row ("cannot be made today").
- Evidence supports "not found in 27 trials": second sketch argument ignored (4 trials), plane spellings refused (T-154), face refused as plane and as section (3 trials). The same file section 7 lists untested routes: editor-side (browser) construct tools, `importPart` of a rotated sketch geometry, non-degenerate 3-section lofts, loft option names, 4.x and about 20 release notes, API reference. Trial 20 (`front_plane.origin`) compiles and was not followed up.
- Single-trial claims: perpendicular loft 12000 mm3 (trial 15; my hand check of the quadrilateral 600 mm2 x 20 mm = 12000 agrees, but it is one section pair); intersect frustum exact (trial 22); revolve (23); airfoil stack (26, 27); "2nd argument ignored" rests on 4 trials of one source form.
- Recomputed and correct: frustum 7000; stack10 6997.5 (-0.0357 %); stack30 6999.72 (-0.0040 %); revolve 5497.787; airfoil reference 162856.44 x 1.75/3 = 94999.59, stack -0.0962 %. 13 of 27 POSTs returned HTTP 500 (matches).
- Fix: change "cannot be made" to "no way found; not documented; questions to DaVinci open".

### Minor

m1. Stale ledger: T-179 row says HRN-004 MISS and that the trims "come from the hub mesh, a tilted arm tube and a doubler, not reproduced". T-181 (T181_data/a2_trims.json) shows the hub outer body alone removes 24.285 mm3 and tube, doubler and pad remove 0. The T-179 row and T179_report.md were not annotated. Docs have no section for T-171 to T-181 results: `docs/integration/davinci-native-rebuild.md` stops at 9.14 and the classification doc (docs/integration/davinci-native-classification.md, dated 2026-12-08, 35 / 44 / 12 / 46) still lists WNG-012 as NATIVE-EFFORT and HRN-004 "loop shapes not inspected".
m2. Line cites off by one: T175_report.md section 2 and the CGE-002-A source header cite wing.py:1482-1483 for the crossing-pin tube seat; the lines are 1483-1484 (1482 is the CGE-008 seat). The 1476 cite and the other cites I checked (1363-1368, 1482 for CGE-008, 1364) are right.
m3. Cap wording: T175 and T181 reports say "limit 30"; every run.py enforces 40 (`used >= 40`). Counts (13, 11, 27, 7, 6) all match posts.txt and the response files and are below both.
m4. T175_report.md grammar finding 6 and the table call the FIN-009 native "a connected body of two lumps" / "one solid"; the response message says lumps that "do not touch" (and the STEP has 2 bodies). T181_report.md B.3 says "22 disjoint touching solids"; the slabs touch by face, so "disjoint" is wrong.
m5. cmp.py compares bounding-box sizes only (max minus min), not positions. A translated or mirrored build passes. AVN-008 deliberately shifts x by 114.3 mm; CGE-002-A is compared by hand in the tube frame (my PCA of the STEP gives 552.53 along the axis, consistent with 552.521 within 0.01 mm). Not stated in the reports.
m6. Section 9.14 ready table: the labels "D-264 / D-266 / D-267 data" are not in ready.json (names only say "Concept A (snapshot ...)"); only 8 example names per branch are stored, so the verify-a list (CL-A-CNBETA limit) cannot be confirmed. `concept-a-snapshot-be7a25b5` reports 517 uncommitted objects and shares committedHash b3ef3735 with `verify-a-78ecff17-8` (ready.json); the table calls it "regenerable" without that link. "regenerable from the repo" was not tested. "One burst of 429" is not on disk (content_stdout.txt shows 186 x HTTP 200). Dillon had already deleted these branches (AM-184).
m7. Section 9.13 omits that T-166's table marks all 4 compiled stored parts FAIL against the 0.1 % line (tessellated field) and that FIN-010-L stored is +0.59 % against its reference with cause not investigated (T166_data/table.md:37). 9.13 numbers that I recomputed are right (1.2572654e-6 x 1129.4 = 1.41996e-3 kg).
m8. shapely was pip-installed in T-179 (T179_report.md language finding 5). No repo rule forbids it (searched CLAUDE.md, agent standard, amendments). It is in no requirements file. The HRN-004 sources are generated with it (mk179.py, mk181.py), but the saved .cadl.txt and responses are the evidence, so the PASS values do not depend on it; reproducing the sources does. T181 README "nothing installed" refers only to gmsh.
m9. HRN-004-UR +0.0014 % in T181_report.md; my recompute from the table values gives +0.0013 %; immaterial, rounding of unrounded volumes.
m10. T-175 CGE-002-A PASS uses a 48-gon tube with true-circle exit and pin holes. The STEP's faceting of the small holes was not checked. Disclosed as a mixed build in the table.
m11. T-176 "each closed (DELETE 200)" cannot be confirmed: run.py does not store the DELETE result.
m12. Mirrors: no report claims an L side, but the PASS lists name only the R side; see the tally.

## Criteria

1. Numbers traced: PASS. cmp.py re-run offline on all T171, T175, T179, T181 response files reproduced every reported volume, STEP volume, percentage and extent (examples: FIN-005-R -0.0104 %, CGE-008 +1.0645 %, WNG-006-R -0.8742 %, AVN-008 +0.0003 %, FIN-004-R +0.1467 / -0.0191 %, HRN-004 four stations, CGE-006). Pass counts: T171 3 PASS of 7 shapes. POST counts 13 / 11 / 27 / 7 / 6 = posts.txt. `/usage` before and after identical in every response file (usd 49.060351, 1093 events, stale asOf, so no charge shown, not proven). a4_step.py re-run: CGE-006 13646.923, FIN-004-R two bodies, WNG-012 five closed bodies summing 84.718. Constructor `tray_volume_m3` 10542.688 and `cn_volume_m3` 13460.672 re-run: match. T171 CGE-002-A arithmetic (15577.60 - 37.26 - 43.04 = 15497.30 against 15498.273) recomputes. a2_trims.json and a3_standin.json match the T181 tables (square sleeve -1.5 to -2.4 %).
2. Honesty of PASS claims: PARTLY. Disclosed where claimed: 48-gon circles (T175 table, ledger T-175 row: "match the STEP's facets, not the true shape"); 22 solids (T181 and ledger); sewn-sheet reference for CGE-006 (T181 table and ledger). Not disclosed: M2 (non-manifold warnings), M3 (reference and parameter choices after misses stated as "nothing adjusted"). Extents are size-only (m5).
3. Dimensions: PASS for 7 parts checked against the repo (all numbers reproduced): CGE-008 (all 7 add boxes, 24 cuts, hub seat circle R 9.25 about z -2.0 from POCKET_R / BR_Z / COL_X1 = 45 mm, wing.py:710-713, 926-963), FIN-003-R (R 12.3 plate, ring 8.1 / 9.1, 38 mm, rib R 12.5; wing.py:140, 1311-1319, 1365-1366), CGE-002-A (10x8, exit holes s +-18 R 2.4, pins s +8 / -8 / 0 R 1.5; wing.py:719-724, 1476, 1484), FIN-004-R (R 14 groove, x 183.75 to 294, shoe disc R 10.5; wing.py:1364, 1378), AVN-008, HRN-004 and FIN-005-R (generated from repo constants by mk scripts, not hand typed; 4-decimal mm formatting). Nothing invented or rounded beyond 0.0001 mm. The CGE-008 native frame, AVN-008 x shift and CGE-002-A tube frame are stated.
4. Rules: PASS with notes. Token pattern grep (Bearer, JWT, key assignments, long tokens) over T171, T175, T176, T179, T180, T181 data, the four reports and the knowledge file: 0 occurrences in data and reports (the word `Bearer ` appears only in run.py code and as the placeholder text `Bearer <token>` in the knowledge file); T180 long strings are commit hashes. The actual key value could not be grepped because .env was not read; this test is pattern-based only. No agent / message / invokeTool route in any script. Builds used preview: true with a session on a scratch or native branch (never main); T-180 writes were 2 commits (HTTP 201) and 3 branch creations (HTTP 201), exactly AM-181's text, with `assert d != 'main'` in rename.py. POST caps kept (m3). shapely: m8. Not proven: that main and the copies were unchanged after T-181's sessions (no re-read).
5. Loft study: M5.
6. T-180: PASS for the 9.14 core sentences. before.json: native-parts 13 changes (9 added, 4 modified), native-probe 33; commit.json both 201 with those totals; copy.json three 201; check.json trees identical by id, type, name (992 / 51 / 42) and no open changes on the copies; content.json 51 and 42 objects read on both sides, 0 differences, density 1129.4 on the materials branch only (native-parts has none, as stated); usage identical. The stale-status observation is real (native-parts after commit still shows 13 changes and the old hash). Beyond evidence: m6.
7. Final word per part (T181 D): classification is consistent between T181 report and ledger T-181 row. Inconsistent with the T-179 ledger row (HRN-004 MISS) and with the T-155 classification doc (m1). The reports give no overall tally.

## Corrected tally (the reports contain none; derived from the response files and T-163's one-count-per-id rule, `T163_data/native_count.md`)

- Counted by id with its own native build in T-171 to T-181: 16 ids built (FIN-005-R, AVN-010, WNG-008-RL, WNG-008-RU, FIN-003-R, FIN-009-R, WNG-006-R, CGE-008, CGE-002-A, AVN-008, FIN-004-R, CGE-006, HRN-004-UR / UL / LR / LL), plus WNG-012 (not built, keep STEP).
- PASS on the pass rule without a facet match: 11 (FIN-005-R, AVN-010, WNG-008-RL, CGE-008, AVN-008, FIN-004-R, CGE-006, HRN-004 x 4). Of these, HRN-004 passes as 22 solids per station, CGE-006 against a sewn-sheet reference, and FIN-005-R and WNG-008-RL carry non-manifold warnings (M2).
- PASS only when circles are built as the STEP's 48-gons: 3 (FIN-003-R, FIN-009-R, CGE-002-A; true-circle builds miss at +0.183 / -0.169 / +0.279 %). CGE-002-A is already inside T-163's 37 (T-154 tube shape), so new ids: 2.
- MISS: WNG-006-R (-0.874 %, STEP loft smoothing; repo source says `smooth=True`, k09kit.elevon, not opened by me). Extents only: WNG-008-RU. Keep as STEP: WNG-012.
- New ids on top of T-163's 37: 11 + 2 = 13, giving 50 ids with a native build that meets the rule (T-169 and T-164 results not recounted here). Un-built siblings not counted: FIN-005-L (differs by the I2C hole; STEP 3023.274 vs 3030.375), FIN-003-L, FIN-009-L, FIN-004-L, WNG-006-L, WNG-008-LL, WNG-008-LU. None is claimed in the reports.
- The 137-part classification (35 NATIVE / 44 NATIVE-EFFORT / 12 STEP-made / 46 bought) is a prediction and was not updated; WNG-012 moves to STEP-keep, HRN-004 and CGE-006 to built.

## Smallest fixes, in order

1. Annotate T-171 and T-181 PASS rows with the non-manifold warnings; correct the FIN-004-R explanation (M1, M2).
2. Replace "No dimension or pass line was adjusted" with the list in M3; relabel CGE-006.
3. Reword T-175 stale-solid and T-176 loft conclusions (M4, M5); save the E5 source.
4. Annotate the T-179 ledger row; add a section 9.15 to the rebuild doc with the tally and update the classification doc (m1).

## Not checked

- Anything needing the network: docs.davinci-app.com page content quoted in the knowledge file, release-note reads, "no hits in site JS".
- That the 48-gon holes (pin and exit) match the STEP's faceting of those holes (m10).
- The constructor's own OCC solid for CGE-006 and the cause of the voxel figure; k09kit.elevon `smooth=True` (cited in the WNG-006-R source header, not opened).
- Line-by-line source check of AVN-010, WNG-008-RL, FIN-009-R, WNG-006-R, AVN-011 beyond header and numeric agreement; hand check of the AVN-008 y placement against the repo (only sizes compared).
- T-161 FIN-010-L tessellated volume equal to the stored 2191.84 (9.13 claim).
- STEP export of any native build; whether session creation on the kept branches changed them after T-180.
- DELETE results of sessions; the "429 burst" in T-180; the full 13-object list for verify-a-78ecff17-8.
- `tools/ledger_audit.py`, and the T-169 and T-164 parts in the tally.
- Sibling (L-side) geometry for every R-side PASS.
