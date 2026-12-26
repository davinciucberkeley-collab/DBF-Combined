# Hangar fixes for concept A (T-311, audit steps H-1 to H-5)

Date 2026-12-24. Hangar main at the start: 8dfc801. Design source: DBF-Combined 1f5dd3ea (D-289: 113 claims, BOM $1,991.90).
Nothing is pushed, no pull request is open, nothing is merged or deleted. All branches are local.

**Result: the target of decision D10 is reached. Concept A in the hangar has no unexplained failure.** FAIL rows go from 50 to 39, and section 3 gives the reason for each. No row was cleared by the baseline, an exemption or a wider tolerance, and no design value was changed.

Read these three first:
1. **Two rows newly fail, and we left them visible.** Hover yaw authority is 1.44 against 1.5 (1.19 on the predicted mass). The anemometer has no confirmed price page. Until Tristan accepts or changes them, the hangar's own checks stay red on both.
2. **We found an error in our own source.** The wiring harness is drawn too far aft. The flying CG is about 25.6 mm and not 27.51 mm (EST). That is ahead of the 26.0 mm forward limit (EST). The audit-fixes session has it (section 4.1).
3. **This import is not the last one.** The mission, mass and parts list change with T-330. A final import follows.

## 1. Counts before and after, same hangar main

Both columns use hangar main 8dfc801 as the base and have aerosandbox installed. "After" is the design branch (H-1 + H-2 + fresh import).

| Check | Before | After |
|---|---|---|
| `plane validate`: PASS | 804 | 804 (the same number by chance) |
| FAIL | 50 | **39** |
| WARN | 15 | **3** |
| Not checked (SKIP) | 250 | 298 |
| Rows in total | 1,119 | 1,144 |
| `plane claim check`: FAIL / WARN / not checked | 0 / 12 / 5 | 0 / 0 / 4 |
| Claims recomputed / read from a stored result | 40 / 58 | 42 / 67 |
| `plane baseline check` | pass, 296 known rows | **fails on exactly 2 rows, on purpose**; 331 known rows |

- **The two rows are new failures, so we left them out of the baseline:** hover yaw (`T3.control_authority`) and the anemometer line (`T8.bom.verified.g05`). The hangar's own rule is "Never update a baseline to hide a regression" (`docs/team-guide.md:218`). Tristan decides whether to accept them.
- **Not checked goes up by 48. That is on purpose.** 28 safety factors lost a strength number that belonged to an older design. 22 load rows have no real strength to compare with: six harness masses on the arms and raceways, four motor mounts and one pushrod joint, each at rest and at landing. Two rows left: hover yaw is now judged, and CL-A-STALL-PRED can now be computed (it passes).
- **The design is still "rejected" by the hangar.** That needs zero "not checked" rows. The target was "no unexplained failure" (D10), and section 3 explains each one.

## 2. Every finding of the audit

States: **Fixed** (branch named), **Proposed** (Tristan decides, number P in `2026-12-24-hangar-core-proposals.md`), **Fixed in source** (DBF-Combined 1f5dd3ea, arrives with the import), **Gone on new main**, **Open** (reason given).
Branches: H-1 `std/concept-a-claims-core`, H-2 `std/concept-a-importer`, H-4 `design/concept-a-reborn/reimport-d289`, H-5 `std/concept-a-viewer-sections`.
`core/`, `schema/` and `standards/` are the same on 8dfc801 as on the audited 378d740, so every core finding was still present at the start.

| Id | On main 8dfc801 | State now |
|---|---|---|
| H1-1 | Present | Fixed in source (cant of UR and LL); arrives with H-4 |
| H1-2 | Present | Mass limit 2163 g: fixed, H-2. Growth and overrun with the full wing outline: proposed, P1 |
| H1-3 | Present | Proposed, P2 |
| H1-4 | Present; 12 more expired lines were added to the baseline by Tristan (T218) | Open: lines need a fresh page read in the order week. The import carries the newer reads of 2026-12-22 |
| H1-5 | Present | Fixed, H-1 |
| H1-6 | Present | Fixed in source (four claims retired) and H-1 (the mass swap is gone) |
| H1-7 | Present | Routes: fixed, H-2. Closed cover and end points: proposed, P3. One wire names the wrong end part in our source: section 4.2 |
| H1-8 | Present | Fixed, H-2 (span, thrust, texts from the source). Wing outline: proposed, P1 |
| H1-9 | Present | Fixed, H-2 (phase leads placed on the arms and raceways) |
| H1-10 | Present | Fixed, H-2 |
| H1-11 | Present | Spar listed twice: fixed, H-2. Damper rotor: proposed, P5 |
| H1-12 | Present | Proposed, P4 |
| H1-13 | Present | Open, P11: importer work, kept out of H-2 because it may bring new rows |
| H1-14 | Present; aerosandbox is now installed in the test environment | Fixed, H-4 |
| H1-15 | Present | Spin, torque, propeller size and pack data: H-2. Rest: P9, P10, and data sheets or pull tests |
| H2a-1 | Present | Fixed, H-1 |
| H2a-2 | Present | Fixed in source and H-1 |
| H2a-3 | Present | Fixed in source (pack 273.4 g) |
| H2a-4 | Present | Fixed, H-1 |
| H2a-5 | Present | Fixed, H-1 |
| H2a-6 | Present | Stored values fixed in source. Porting more claims: open, not needed before ordering |
| H2a-7 | Present, and wider than stated | Fixed, H-2: 28 of the 29 hand-written joint ratings removed, not 18. See section 4 |
| H2a-8 | Present | Fixed, H-2 |
| H2a-9 | Present | Replaced by H-4. The old re-import stays in `../dbf-hangar-reimport` until Dillon says to discard it |
| H2a-10 | Present | Fixed in source (prices of 2026-12-22) |
| H2a-11 | Present | Fixed, H-2 |
| H2a-12 | Present | Fixed, H-2 |
| H2a-13 | Present | Fixed, H-1, with the four baseline entries renamed |
| H2a-14 | Present | Open: a later pull request. Three frozen-count tests fail when they are pointed at the current source (section 5) |
| H2a-15 | Present | File encoding: fixed, H-2. Two unused calculations: left, older designs use them |
| H2b-1 | Changed: Tristan put the expired lines in the baseline | Proposed, P8 |
| H2b-2 | Present | Fixed, H-4 |
| H2b-3 | Present | Fixed, H-1 then H-4 |
| H2b-4 | Present | Fixed in part, H-5: 113 claims, 0 failing, BOM $1,991.90 and the proof chain are right. The decision page still shows older figures: cruise 231.6 s (now 231.8), mass 1.979 kg (1.978), exposed wire 0.608 m (0.612), flying CG 27.53 mm (27.51) and two dates. They stand in `redesign/site/app.html` and change with T-330 |
| H2b-5 | Present in our script | Fixed in `redesign/site/make_hangar_sections.py`: the path is left out, and the script stops if any copied file names a personal folder |
| H2b-6 | Gone on new main: pull request 24 merged | New: the reel says $1,983.71, the BOM is $1,991.90 now. Open until T-330 settles the figures |
| H2b-7 | Present | Viewer data built from the new import in `../dbf-hangar-h5/viewer/data` (not in git). Home, limits, aircraft, build guide and BOM open with the right figures. The three copied sections open too; the decision page still shows the older figures listed at H2b-4. The copy in `../dbf-hangar` was not touched and stays old |
| H2b-8 | Present | Labels: fixed, H-5. Real total: proposed, P7 |
| H2b-9 | Present | Stays: "rejected" is right until the coupon tests |
| H2b-10 | Summary, no own fix | See section 3 |
| H2b-11 | Not a defect | None |
| H2b-12 | Present | Fixed in `redesign/site/app.html` (not committed) |
| H2b-13 | Changed: pull requests 24 and 25 merged | Six old local branches and one worktree wait for Dillon's word |
| H2b-14 | Present: the old hand import has the same name | Ours is now called "Concept A O4b", so the two names differ. Hiding the old one is Tristan's call |
| V3-1 | Present | Proposed, P6. The row is red on purpose |
| V3-2 | Source finding | Fixed in source (two battery wire claims) |
| V3-3 | Present | Proposed, P10 |
| V3-4 | Present | Fixed, H-1 |
| V3-5 | Present | Fixed, H-2 |
| V3-6 | Present | Fixed, H-1 |
| V3-7 | Source finding | Fixed in source (comment, limiter checked) |
| V3-8 | Present | Done: aerosandbox installed in a virtual environment |

## 3. Rows that stay red, and why each is honest

### The 39 FAIL rows

| Rows | What it says | Why it is honest | Who can close it |
|---|---|---|---|
| 1, `T3.control_authority` yaw | 1.44 against 1.5; 1.19 on the predicted mass | New. It was "not checked" because the propeller data was missing. The low yaw authority is real. The wind load in the check is a pitch and roll load, so the number is too severe | Tristan: P6. Us: bench test TP-21 |
| 1, `T3.static_margin` | 16.9 % against 5 to 15 % | The check leaves the propellers out, and the pack is drawn at its forward stop. We did not move the pack to clear it | Tristan: P2 |
| 15, `T7.wiring` | Each wire leaves the parts by 6 to 39 mm | The wires now follow their CAD routes. The check does not know that our bay cover is closed, and it draws a straight line from the middle of a part to the wire | Tristan: P3 (13 rows). Us: E-HRN-14, section 4.2. HRN-BAT stays red: it is the pack's own lead, taped to the skin outside the cover |
| 1, `T7.transport` | 411 mm against 400 mm | The propellers are drawn at one angle. Turned by hand they fit, with 3 mm left | Tristan: P4 |
| 1, `T7.assembly.touch` | Damper rotors placed with nothing to hold them | They sit in the stator and are bonded later. The hangar has no word for that | Tristan: P5 |
| 17, `T8.bom.verified` "not verified" | W06, W09, R01, R03, R05, R11, R13, G02 to G05, B04, T6 to T10 | Our BOM marks the same 17 lines as unverified. They are allowances or need a page read by hand | Dillon and us, in the order week |
| 3, `T8.bom.verified` too old | T1, T2, T11, read 32 to 34 days ago | Zoro pages, which only a person can read | Dillon |

### The 3 WARN rows

- `T3.planform_matches_geometry`: declared outline 950 x 245 mm, measured wing 9.4 % smaller. The skin and the fixed strips are not counted (P1). 2.9 % stays after that: a rectangle cannot describe the gaps beside the elevons.
- `T6.undriven` twice: the elevons have no drive in the import yet (P11).

### The 298 rows that are not checked

| Rows | Reason | Closed by |
|---|---|---|
| 142 joint safety factors | The strength is calculated from contact area and an estimated bond strength, not from a data sheet or a test | Data sheets, pull tests |
| 36 joint safety factors | No strength is stated at all (foam tape, gel pads, straps, some epoxy joints, the four motor mounts) | The same |
| 96 joint loads (48 joints, static and landing) | Placeholder strength, marked as such | The same |
| 10 elevon linkage | The linkage is not in the import | P11 |
| 1 printed-part stress | No OpenCAE run for the 17 printed parts | Later, our side |
| 4 not applicable | Tail volume, trim, wing loading and cruise ratio are for aircraft with a tail | Nothing to do |
| 4 missing input | Endurance and transition margin (cruise drag was open, decision D1), spar and dynamic modes (P9) | Final import; P9 |
| 1 wire current | No maximum motor current from a data sheet or a bench test | Bench test TP-1; P10 |
| 4 claims | They wait for the coupon test of the horn and rib | Tests TP-16 to TP-18 |

## 4. Found on the way

### 4.1 Source error: the wiring harness is drawn in the wrong place

This is an error in DBF-Combined, not in the hangar. We changed nothing in the source. The audit-fixes session has it (T-330) and will fix it before its simulation round.

- The harness (HRN-001, 87.0 g) is one lump at x 42.8 mm. More than half of it, 45.2 g, is motor wire that runs ahead of the wing at about x -40 mm.
- With every wire on its own drawn route, the harness sits at x 5.8 mm (range 1.0 to 8.9).
- **Flying CG: 27.51 mm becomes 25.6 mm** (25.4 to 25.8, EST). That is ahead of the 26.0 mm forward flying limit (EST), with the pack already at its aft stop.
- CG as drawn: 22.88 becomes 21.0 mm. Side offset: 3.62 becomes 4.2 mm (limit 5.0). Pitch inertia: 1.7 % higher.
- No claim changes status, because no claim tests the flying CG against 26.0 mm.

How to repeat it (all in `redesign/qp/A/`, commit 1f5dd3ea):
1. Take the rows of `HRN_ITEMS` in `cad/amodel/electrical.py`.
2. Put each row at the mean point of its own route: `phase_path`, `bat_in_strands`, `bat_out_strands`, `esc_strands`, `uart_strands`, `gps_strands`, `i2c_strands`, `servo_strands`.
3. Start the phase wires 80 mm along the route: 100 mm stock lead less 20 mm splice.
4. Replace the lump by the mass-weighted mean and run `sitl/cad_mass.py`.

Our first figure was 8.8 mm for the harness and 25.8 mm for the flying CG. An independent check corrected it: `2026-12-24-harness-cg-check.md`. Its scripts are in the shared notes folder, `harness-cg/`.

### 4.2 Source error: the balance lead names the wrong end part

Also an error in DBF-Combined. We changed nothing in the source.

- The balance lead E-HRN-14 starts on the pack and ends at its own plug on the pack top. Both ends lie within 1 mm of PWR-001.
- `redesign/qp/A/cad/amodel/electrical.py:1181` names HRN-002 as the end part. HRN-002 is 101 mm away.
- With PWR-001 as the end part, the wire passes the hangar's check as it is today. The fix belongs in the source, and the final import carries it over. Sent to the audit-fixes session (T-330).

### 4.3 Joint ratings of the November design

The importer carried 29 hand-written joint strengths. They belong to the design of November: a printed hub, 12x10 arms, printed foot shoes. Edge ids were reused, so the old strength landed on a different joint. 28 are removed. Those joints go from PASS to "not checked", which is the true state. The table with all 29 is in the shared notes folder, `T314a-report.md`.

### 4.4 Small things, not changed

- `redesign/site/app.html` still shows the older figures listed at H2b-4. T-330 changes them again.
- The hangar's film page says BOM $1,983.71. It is $1,991.90 at 1f5dd3ea.
- The introduction of our proof page still uses "the predicted mass is 1.466 kg and must be at most 1.467 kg" as its example. Both numbers are retired.
- The viewer asks for `data/branches.json` and gets "not found" on a laptop. Only the build on GitHub makes that file. No page is broken by it.
- Hangar core: a claim that has a limit but computes to no number shows PASS ("computed, no limit"). No claim in our designs does this. Told to Tristan in the proposals (P12).

## 5. Tests

| Run | Result |
|---|---|
| Full suite, unchanged main 8dfc801 | 2027 passed, 15 skipped, 0 failed (33 min) |
| Full suite, design branch before the last small commit | 2063 passed, 16 skipped, **1 failed** (23 min) |
| Touched tests and the three checks again, final design branch 593a1c0 | 297 passed, 8 skipped. Validate 804 / 39 / 3 / 298, row for row the same as in section 1. Claims 0 / 0 / 4. Baseline check: red on the same two rows, 331 unchanged |
| Claims core branch: touched tests | 185 passed, 7 skipped |
| Importer branch: touched tests | 28 passed, 3 skipped in the re-import file after the last commit; the others are in the full run |
| Viewer branch: viewer tests | 166 passed |
| `harness/ci/check_separation.py` | exit 0 on every branch |

- **The one failure is the hover yaw row.** `test_gates::test_tiers_0_5_unchanged_for_committed_designs[concept-a-reborn]` compares the design with its baseline, and we left that row out on purpose. It passes when Tristan accepts the row or changes the check.
- **Already failing on main, only when `DBF_COMBINED` points at our current source** (the normal run skips them): `test_calcs_concept_a::test_golden_matches_the_source_files`, `test_import_dbf_v2::test_real_changelog_import_counts`, `test_import_dbf_v2::test_concept_a_claims_import_evaluates_all_93_claims...`. They compare with frozen counts of an older source (H2a-14).
- Slow tests are left out of both full runs, as in the normal run.

## 6. Pull request drafts

Merge order: 1, 2, 3. Number 4 stands alone. Each has its own title and text below. The ledger ids named are the hangar's own (`ledger/items.yaml`).

### Pull request 1: `std/concept-a-claims-core` to `main`

**Title:** claims: a claim whose limit has no confirmed value is PROPOSED, not PASS

> **What changes**
> - A claim can take its limit from another node. If that limit has no value, is not a number, or comes from a claim that is itself PROPOSED, the claim now shows PROPOSED with "limit ... has no confirmed value". Before, it could show PASS. A real FAIL still shows FAIL.
> - A limit claim that is FAIL or STALE still counts as a limit: its value was computed in the same run, and its own row shows the problem. Inputs follow the same rule. If you want it stricter, it is one word in `graph.py`; then CL-A-WINDOW-MASS turns to "not checked" until pull request 3.
> - `mass_pred` gets the formula DBF-Combined uses since D-286: basic x growth / (1 - overrun). The older designs keep the old form through the optional `gate` argument.
> - Ten claims that only read a stored simulation result are now counted as "read" and not as "recomputed" (30 recomputed, 68 read; was 40 and 58).
> - A claim that waits for a coupon test names the test.
> - Two calculations are added (`cg_added_mass`, `battery_wire`), so four new claims from DBF-Combined can be recomputed here.
> - The importer no longer replaces the retired 1.47 kg reference mass by `requirements.mtow_g`.
>
> **Rows**
> - No claim changes its status in `concept-a`, `concept-a-param`, `concept-a-test-refactor` or `concept-a-reborn`.
> - Four entries in `concept-a-reborn/baseline.json` are renamed, because the text of the four coupon rows changed. This is a rename and no new failure. It is a separate commit, so core and designs stay apart.
>
> **Tests:** `test_claims`, `test_calcs_concept_a`, the two import test files and `test_baseline` pass (185 passed, 7 skipped).

### Pull request 2: `std/concept-a-importer` to `main` (after 1)

**Title:** import dbf: design data, wire routes and harness masses come from the source, wrong joint ratings removed

> **What changes**
> - `mtow_g` is the largest mass with a safe transition window (claim CL-A-WINDOW-MASS, 2163 g). It was the predicted mass, which would have made the mass check compare a number with itself. Please confirm this one: your note P388 (T210) keeps 1979 g as our final value. We now ask for 2163 g, because 1979 g is a prediction and not a limit.
> - Thrust, span, name, description, propeller size, spin, reaction torque and pack data are read from the source files. No maximum motor current is written: the source has only a calculated value.
> - BOM ids with one digit link to their parts. Lines with quantity 0 are skipped. A hangar price read stays only if it is newer than ours, is not our own older import, and is a read of the page we buy from.
> - Every wire carries its CAD route, the parts it runs through, its gauge and its diameter.
> - The 45 g of motor phase leads sit on the arms and raceways as located masses. The rest of the harness stays one mass. The total does not change.
> - Build steps that add no part (soldering, threading leads) stay in the note of the next step, and the viewer's build guide now shows them in full.
> - 28 of the 29 hand-written joint ratings are removed. They described the November joints: a printed hub, 12x10 arms, printed foot shoes. Those rows go from PASS to "not checked", which is the true state. The four motor mounts get a placeholder: the printed plate limits them, and our source gives no force for it. The one that stays is tied to its part pair, and the import stops if the pair does not match.
> - The spar and its plugs are placed once in the assembly.
>
> **Rows:** none in this pull request, it changes no design file. The effect is in pull request 3.
>
> **Left for you to decide:** the core checks in our proposal list (mass with growth, propeller term, closed cover, propeller park angle, seated joints, hover yaw model, BOM age, and others).

### Pull request 3: `design/concept-a-reborn/reimport-d289` to `main` (after 1 and 2)

**Title:** design(concept-a-reborn): re-import from DBF-Combined 1f5dd3ea (D-289)

> **What this is:** a fresh `plane import dbf` and `plane claim import-dbf` from a clean checkout of DBF-Combined 1f5dd3ea. Nothing was typed by hand afterwards. The import was run twice and gave identical files.
>
> | Check | Main 8dfc801 | This branch |
> |---|---|---|
> | validate PASS / FAIL / WARN / not checked | 804 / 50 / 15 / 250 | 804 / 39 / 3 / 298 |
> | claims FAIL / WARN / not checked | 0 / 12 / 5 | 0 / 0 / 4 |
> | claims recomputed / read | 40 / 58 | 42 / 67 |
>
> **What changes in the design**
> - The motor tilt of UR and LL is corrected at the source. Equal thrust now gives no yaw moment (it gave 1.42 N m).
> - `mtow_g` 1979 becomes 2163: the largest mass with a safe transition window, not our mass prediction.
> - Span 950 mm, thrust 11.54 N per motor, propeller, spin, torque and pack data come from the source.
> - BOM goods $1,421.16 becomes $1,417.79. Two prices change: the silicone tube $7.38 to $5.37 (the hangar had read another shop's page; we buy from Amazon), and the fin rib tube R15 $50.09 to $48.73.
> - 113 claims. The four retired ones are gone and the new ones are in.
>
> **Two rows fail the baseline check on purpose.** We did not add them to `baseline.json`:
> 1. `T3.control_authority` yaw, 1.44 against 1.5 (1.19 on the predicted mass). It was "not checked" before. The low yaw authority is real, and the wind load in the check is a pitch and roll load, so the number is too severe. See proposal P6.
> 2. `T8.bom.verified.g05`, the anemometer. The line has only a search page as source, so our BOM marks it unverified.
>
> They also keep one test red: `test_tiers_0_5_unchanged_for_committed_designs[concept-a-reborn]`. Everything else passes (full suite before the last small commit, touched tests after it).
>
> Please decide **before you merge**: accept them in the baseline, or keep the pull request open until P6 is settled and the page is read. Merged as it is, it would turn main red.
>
> **New rows that are "not checked"** (in the baseline, by name)
> - Safety factor, 28 joints that had a November strength: E-CGE-01, -03, -05, -07, -09, -13, -14, -16, -17, -18; E-FIN-01 to -04, -09 to -12; E-GER-01, -03, -05, -07; E-MEC-03, -08; E-PRP-01, -03, -05, -07.
> - Safety factor, three joints with a new text that were not checked before either: E-PRP-02, -08, -11.
> - Load at rest and at landing, 11 joints: E-HRN-02 to -05, the two raceway masses E-HRN-RW, E-MEC-03, E-PRP-02, -05, -08, -11.
> - `T3.endurance` and four coupon claims have a new text and were not checked before either.
>
> **FAIL entries with new numbers, same check id as before:** 15 wiring rows and BOM lines R03, T1, T2, T6 to T9, T11. Three more under the same baseline entry: `T3.static_margin` 16.4 to 16.9 % (a little worse, because the motor wires now sit on the arms and the CG moves forward), `T7.transport` 438 to 411 mm, `T7.assembly.touch` step 14 to step 10.
>
> **Coming next:** we are changing the mission and the mass data on our side (T-330). When that is committed we import once more. Expect new values for cruise, transition, BOM total, mass, CG and wires.

### Pull request 4: `std/concept-a-viewer-sections` to `main`

**Title:** viewer: concept A sections made again from the current Explorer; BOM page says goods only

> **What changes**
> - Simulations, proof chain and decision story are copied again after our pre-order audit (113 claims, 0 failing, BOM $1,991.90).
> - The decision page still shows a few figures from just before the audit: cruise 231.6 s, mass 1.979 kg, exposed wire 0.608 m, CG 27.53 mm and two dates. They change with our next update (T-330).
> - Our script that makes the copy (in DBF-Combined, not in this pull request) now leaves out the author's run-folder path in the 30 flight files, and stops if any copied file names a personal folder. This does T219 and the path part of T215.
> - The BOM page labels say that the total, the amount left and the build attempts count goods only, before tax, shipping and fees.
>
> **Note:** the figures come from DBF-Combined 1f5dd3ea plus four corrected dates.

## 7. Not done, not verified

| Item | State |
|---|---|
| Final import | This import is DBF-Combined 1f5dd3ea. When the decision fixes (T-330) are committed, a final import follows. Expect new values for cruise time, transition start 35 m, racetrack leg 120 m, BOM total, mass, CG and wires |
| Checks on GitHub | Not run, because nothing is pushed. The baseline check and one test will be red because of the two rows in section 1 |
| Two files in this repo | `redesign/site/make_hangar_sections.py` and `redesign/site/app.html` are changed but not committed. The viewer branch was made with them, so commit them before pull request 4 opens |
| Core checks | P1 to P12 wait for Tristan. The measured results in the proposals come from changes in memory, not from a branch |
| Simulations | None run. 67 claims are read from stored results, not computed again in the hangar |
| Harness position | The hangar puts the motor wires on the arms. Its CG is therefore about 1.8 mm ahead of our claims until T-330 corrects the source (section 4.1) |
| BOM lines | 20 lines still need a page read, most of them by hand |
| Joint strengths | 142 are calculated from an estimated bond strength. None is measured. For 15 of the 28 removed ratings the reviewer did not compare the old and new joint one by one |
| H1-13, H2a-6, H2a-14 | Open: elevon linkage, more recomputed claims, tests frozen at an old source |
| Film page | The reel in the hangar shows an old BOM total. It changes after T-330 |
| Your laptop's hangar copy | `../dbf-hangar` is untouched and still shows the data of 2026-12-16. The new data is in `../dbf-hangar-h5` |

## 8. Questions for Dillon

Nothing goes out until you answer the first one.

| # | Question | Our recommendation |
|---|---|---|
| 1 | May we push the four hangar branches to GitHub and open their pull requests for Tristan? | Yes for 1 and 2 now. Open 3 as a draft, because two rows are red on purpose and Tristan decides on them. Open 4 after question 2 |
| 2 | May we commit `make_hangar_sections.py` and `app.html` in this repo? Pull request 4 was made with them | Yes, together with the T-330 commit |
| 3 | May we delete the old import in `../dbf-hangar-reimport`? It holds uncommitted D-286 data, and the new import replaces it | Yes |
| 4 | May we remove the helper worktree `../dbf-hangar-h2b` and its branch? Its work is in the importer branch | Yes |

The final import needs no answer here. It starts when the T-330 work is committed.

## 9. Process

- **Roles** (team Agent Standard v0.2): one builder for H-1, two builders for H-2 (sonnet). H-3, H-4 and H-5 were done in the main thread. A fresh reviewer for each batch.
- **Reviews:** `2026-12-24-hangar-fixes-review-1.md` (H-1), `-review-2.md` (H-2 and the fixes from review 1), `-review-3.md` (H-4, H-5, proposals and this report), `-review-4.md` (the last small edits: approved, three text fixes, done). The harness error was checked by another reviewer: `2026-12-24-harness-cg-check.md`.
- **After review 2** we fixed all four minor findings and added one rule of our own: a price from another shop's page never replaces the price of the page we buy from (7c9cd4f).
- **After review 3** we corrected the proposals (P1 to P3), this report and the pull request texts, added the missing test for the motor mount, and made the steps without parts readable in the viewer (dfc51cf). The design branch was put on top of that commit again. Only seven step notes changed.
- **Skills:** built-in-browser for the viewer check. No separate plan document, as `LOCAL.md` allows for small steps.
- **Not touched:** the worktrees `../dbf-hangar`, `../dbf-hangar-homefix` and `../dbf-hangar-reimport`, and every old branch.
- **New worktrees, all local:** `../dbf-hangar-audit` (main, for the "before" counts), `-h1`, `-h2`, `-h2b`, `-h4`, `-h5`, and `../dbf-combined-d289` (clean copy of our source at 1f5dd3ea).
