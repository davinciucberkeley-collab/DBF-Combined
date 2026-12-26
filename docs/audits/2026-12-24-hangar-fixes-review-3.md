# Review 3, 2026-12-24: hangar import, viewer copy, proposals and final report (T-311)

**Verdict: CHANGES REQUIRED, text only. One item (F1) must be fixed before the proposals go to Tristan.**

| Part | Verdict |
|---|---|
| A. Design branch (dfe8f2e, 85a59c0) and importer follow-up (7c9cd4f) | APPROVED. No failure is hidden. F5 is a missing test |
| B. Viewer branch (b5f531e, 82ba0a0) and the section script | APPROVED with minor fixes (F2) |
| C. Proposals P1 to P12 | CHANGES REQUIRED: P3 counts one wire too many (F1). Three small text fixes (F3, F4, F8) |
| D. Final report | APPROVED with minor fixes (F2, F6, F7) |

Fresh reviewer, wrote none of it. Read only: nothing was edited, committed or pushed in any checkout. Scratch copies were kept outside the repos. No simulation, no full test run, no full import.

## 1. Criteria

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | Counts and row tables match the raw outputs | PASS | 1.1 |
| 2 | No failure is absorbed | PASS, one gap in the text (F6) | 1.2 |
| 3 | Values equal the source | PASS | 1.3 |
| 4 | No design value, threshold, tolerance or exemption moved to clear a row | PASS | `standards/`, `schema/`, `core/hangar/gates/` and `checks.py` have no change in 8dfc801..85a59c0. No `exposed_ok` in the new design. In DBF-Combined I checked the two named files only |
| 5 | 7c9cd4f does what it says; tests are real | PASS, one change has no test (F5) | 1.4 |
| 6 | No personal path, mail or secret; separation; trailers | PASS | Search of both diffs, the commit messages and the report: 0 hits. `check_separation.py --base 8dfc801` exits 0 in both checkouts. All 10 commits carry the trailer the hangar `CLAUDE.md` asks for |
| 7 | Viewer figures, path check, four dates | PASS for path check and dates. **Stale figures remain (F2)** | 1.5 |
| 8 | Proposals: lines exist, numbers repeat, no clearing by exemption | **FAIL** on P3 (F1) and on two small points (F3, F4) | 1.6 |
| 9 | Finding table complete and true | PASS with two corrections (F1, F2) | 1.7 |
| 10 | Honest wording | PASS with F2, F6, F7 | Short sentences, limits are stated, "Nothing is pushed" is true for all branches |

### 1.1 Counts (own script on `validate.json` and `rows.json`)

| | PASS | FAIL | WARN | Not checked | Rows |
|---|---|---|---|---|---|
| Main 8dfc801 | 804 | 50 | 15 | 250 | 1,119 |
| Final import | 804 | 39 | 3 | 298 | 1,144 |

- The 39 FAIL rows split as the report says: 1 + 1 + 15 + 1 + 1 + 17 + 3.
- The 298 rows split as the report says: 142 + 36 + 96 + 10 + 1 + 4 + 4 + 1 + 4.
- Claims: 0 / 12 / 5 before, 0 / 0 / 4 after. Recomputed / read: 40 / 58 before, 42 / 67 after.
- 50 to 39: 13 rows cleared, 2 new.

### 1.2 Baseline (own comparison of both `baseline.json` files)

| Question | Answer |
|---|---|
| FAIL entries in the new file | 37. Each one failed before under the same check id |
| New failing check ids | 2: `T3.control_authority` yaw and `T8.bom.verified.g05`. Both are left out, and the check reports exactly these 2 |
| New "not checked" entries | 58. None was a FAIL before |
| Was a FAIL turned into "not checked"? | No |
| The 13 cleared FAIL rows | 8 BOM lines with a page read of 2026-12-22. 2 missing BOM links (now found). 1 spar placed twice (now once). 2 harness mass rows (45 g moved to the arms, total mass unchanged). All for a right reason |

### 1.3 Values checked against 1f5dd3ea

| Value in `plane.yaml` | Source | Match |
|---|---|---|
| Mass limit 2163 g | CL-A-WINDOW-MASS 2.16267 kg | Yes |
| Thrust 11.54 N | 2.27443 x 1.97821 x 9.807 / 4 / cos 17 deg = 11.535 | Yes |
| Span 950, chord 245 mm | CAD constants | Yes |
| Speeds 18 and 13.85 m/s, CLmax 0.75, density 1.2, box, budget | `params-A.json` | Yes |
| Spin UR, LL cw; UL, LR ccw | `cad/amodel/propulsion.py:57-58` | Yes |
| Torque arm 0.0145 m | `sitl/a_plant.py:16` | Yes |
| Pack 2800 mAh, 4S, 100C, 273.4 g | `params-A.json`, BOM W01 | Yes |
| All 57 BOM lines: quantity, price, page, verified or not | `BOM-A.csv` | Yes, no difference |
| S2 $5.37 Amazon, T1 $43.29, W01 $54.99, R03 and G05 not verified | the same | Yes. For S2 our source is right: we buy from Amazon, the old hangar price was SkyGeek |
| Wire E-HRN-12 (27 points) and E-HRN-11 | CAD wire lines | Yes, within 0.05 mm |
| Step B3 note with "Before this step: B2c" | `cad/a_build_steps.py` | Yes |
| E-PRP-05 | placeholder, not judged | Right: the printed plate limits it (`structures/structures_run.md:317`) |
| E-WNG-01, 1296.8 N | 0.086 x pi x 12 x 400 | Yes |

Claims: all 113 ids, stored values and limits are equal to the source files. The one difference is CL-A-STALL-PRED: its limit points at the hangar's own 18 m/s field, which holds the same value.

### 1.4 Importer follow-up 7c9cd4f

| Question | Answer |
|---|---|
| Price rule | Does what its text says. A page of another shop never replaces a verified price. For a line that is not verified in our BOM, a newer read of any page is still kept; that is also what the text says |
| Steps without parts | All 13 are kept: B0a, B0m, B0k, B1a, B1b (in B1), B2c (B3), D0 (E2), E3b, E3h (E3c), E4p (E4), E4b (E5), E6a, E6 (E7) |
| Tests with the real source | 37 passed (`test_import_dbf_reimport`, `test_import_dbf_harness`, `DBF_COMBINED` set to the 1f5dd3ea checkout) |
| `dbf_blocks.py` set back to ad52aef | 2 tests fail, as they should |
| `dbf_ratings.py` set back to ad52aef | **All tests pass** (F5) |

### 1.5 Viewer

- I ran the script again in a scratch folder. The result is identical to `viewer/xp` on the branch.
- Path check: I planted a personal folder path in a copied file. The script stopped with exit 1 and named the file. 30 run-folder paths are left out.
- Proof chain data: 113 claims, cruise 231.77 s, BOM $1,991.90, flying CG 27.51 mm. Identical to the source.
- The four date edits are right. The audit asked for 2026-12-21 (D-288). 2026-12-22 (D-289) is correct now, because the total and the claims were run again that day.

### 1.6 Proposals

| Id | Line exists and says so | Numbers | Result |
|---|---|---|---|
| P1 | Yes | 13.31, 14.30 and 13.81 m/s repeated; 1,978.2 g; T/W 2.28; -2.9 % | Right. The margin is 0.27 %, written as 0.2 % |
| P2 | `checks.py:1196-1210` yes | Repeated: 14.7 %; 15.7 to 13.8 %; 13.8 to 11.9 % | Right numbers, wrong source file (F3) |
| P3 | Yes | End points not tested by its own rule | **Wrong, unsafe side (F1)** |
| P4 | Yes | Repeated with the meshes: 411 x 492 x 950 drawn, 393.4 x 497.2 x 950.0 turned | Right |
| P5 | Yes, "not bonded" in `interfaces.json:663` | | Right |
| P6 | Yes | 1.493 / 1.036 = 1.44; thrust 5.07 N of 8.34 N per motor gives 1.237 and 1.19; all four table rows repeated | Right. It keeps the row red |
| P7 | Yes | | Right |
| P8 | Yes | | Right. `validate` stays FAIL, so the row is not cleared |
| P9 | Yes, `dynamics.py:49`, `spar.py:63` | | Right |
| P10 | Yes, `discipline.py:443-445` | 55 x 0.8 = 44 A; 22.06 A; 64.9 A | Right |
| P11 | Yes, `four_bar` is in the schema | | Right |
| P12 | Yes, `graph.py:290` | | Right |

### 1.7 Finding table

All 52 ids are there once. I checked these 20 states: H1-2, H1-5, H1-8, H1-9, H1-10, H1-11, H1-12, H1-15, H2a-2, H2a-3, H2a-7, H2a-8, H2a-11, H2a-12, H2b-4, H2b-5, H2b-12, V3-2, V3-5, V3-7. True, except:
- H2b-4 "Fixed": only in part (F2).
- H1-7 "Closed cover and end points: proposed, P3": for E-HRN-14 the fix is ours, not Tristan's (F1).
- H1-15 leaves out two inputs that are still missing: cruise lift-to-drag and transition speed. Section 3 of the report has them.

## 2. Findings

### F1 MAJOR: P3 promises 14 of 15 wires, but only 13 pass its own rule
- **Where:** `2026-12-24-hangar-core-proposals.md:14, 66, 77, 89`. Also the wiring row in section 3 of the report.
- **What:** proposal b says the first and last waypoint must lie on the named parts. The measured table did not apply that rule.
- **Evidence** (distance from the last waypoint to the named end part, own run on the imported meshes):

| Wire | Named end part | Distance |
|---|---|---|
| E-HRN-14 (balance lead) | HRN-002 | **101 mm** |
| HRN-BAT | HRN-002 | **103 mm** |
| The other 13 | as named | 0.0 to 0.3 mm |

- So the counts are: 0 today, 12 with the cover, **1** with the end points, **13** with both. If the rule is dropped to reach 14, a wire that ends 101 mm away from its part passes. That is the unsafe direction.
- **Cause:** our own source names the wrong end. Its note says the balance lead goes "to the JST-XH plug on the pack top" (`cad/amodel/electrical.py:1181`), but `part_b` is HRN-002.
- **Checked:** with PWR-001 as the end part, E-HRN-14 passes the hangar's gate **as it is today**, with no core change. HRN-BAT stays red (22 mm), as it should.
- **Smallest fix:** correct the counts to 1 and 13 and say why. Add: "E-HRN-14: our source names the wrong end part. When that is corrected the row passes today's check, and the total is 14." Send the source fix to T-330. In the report, change the wiring row from "Tristan: P3" to "Tristan: P3 (14 rows). Us: E-HRN-14".

### F2 MINOR: the decision page still shows old figures; the text says it is current
- **Where:** report section 2 (H2b-4 "Fixed"), pull request 4 text ("show the figures after our pre-order audit"), commit message of 82ba0a0 ("and cruise time").
- **Evidence** (`viewer/xp/index.html` on the branch; same text in `redesign/site/app.html`):

| Line | Shown | At 1f5dd3ea |
|---|---|---|
| 216 | Cruise 231.6 s, +14.9 %, run 2026-12-21 | 231.8 s, +15.0 %, 2026-12-22 |
| 212 | BOM date 2026-12-21 | 2026-12-22 |
| 175, 209, 229 | Predicted 1.979 kg (1.9788, D-286) | 1.978 kg (1.9782, D-289) |
| 219 | Exposed wire 0.608 strand-m; gates run 2026-12-05 / 06 | 0.612; run again 2026-12-22 / 23 |
| 941 | Flying CG 27.53 mm, cites CL-A-CG-TRIM-AFT | 27.51 mm |

- The simulation lines that say "1.9788 kg, CG 27.53 mm" (213, 852) are right: those are the inputs of the runs.
- The 113 claims, $1,991.90 and $8.10 are right in all places.
- **Smallest fix:** one sentence in pull request 4 and in the H2b-4 row: "The decision page still shows five figures of D-286 to D-288 (cruise 231.6 s, mass 1.979 kg, exposed wire 0.608 m, CG 27.53 mm, two dates). They change with the T-330 update." No new copy is needed now.

### F3 MINOR: P2 cites a file that does not hold the value
- **Where:** proposals line 48.
- **Evidence:** `T145_data/np_d280.txt` has no propeller slope. The values are in `redesign/qp/A/mechanism/out/AM084_data/SCOUT-PROP-NORMAL-FORCE.md:9, 28-34`. There, Ribner's method alone gives 0.0027 to 0.0042 m2. The range up to 0.0084 adds two estimates of ours (wing upwash, thrust tilt), marked low confidence.
- **Smallest fix:** change the path, and write "0.0027 to 0.0042 m2 from Ribner's method, up to 0.0084 with our estimate for upwash and thrust tilt (EST), per propeller".

### F4 MINOR: P3 ends with an exemption
- **Where:** proposals line 91, "Proposal c would let us state that with a length".
- **Why:** `exposed_ok` turns a FAIL into a PASS. Line 6 of the same document says no row is cleared by an exemption. The length limit itself is a good, stricter rule.
- **Smallest fix:** "HRN-BAT stays red until you decide how a wire that is exposed on purpose should be shown." Keep proposal c as a limit only.

### F5 MINOR: the motor mount placeholder has no test
- **Where:** `core/hangar/importers/dbf_ratings.py` (`PLACEHOLDER_VIA`, `CT-A-M3-BOLT-MOUNT`).
- **Evidence:** with the file set back to ad52aef, 36 of 36 tests pass. The wrong 9,054 N rating could come back without notice.
- **Smallest fix:** one assert in `tests/test_import_dbf_reimport.py`: `rating({"via": "CT-A-M3-BOLT-MOUNT", ...})` gives `(None, "placeholder", ...)`.

### F6 MINOR: pull request 3 leaves three new entries out of its list
- **Where:** report line 224.
- **Evidence:** the new baseline has 31 new safety factor entries, the text names 28. Missing: E-PRP-02, E-PRP-08, E-PRP-11. They were "not checked" before too, with another reason.
- **Smallest fix:** add "E-PRP-02, -08, -11 have a new text and were not checked before either".

### F7 MINOR: "one old claim is retired" is not what happened
- **Where:** report line 24.
- **Evidence:** the row that left "not checked" is CL-A-STALL-PRED. It is not retired. The hangar can now compute it (17.95 against 18 m/s) and it passes.
- **Smallest fix:** "and CL-A-STALL-PRED can now be computed; it passes".

### F8 NOTE: small text points
- Report line 214: the BOM change is $3.37. The silicone tube is $2.01 of it. The rest is R15, $50.09 to $48.73. Name both.
- Proposals line 12: 0.2 % is 0.27 %. Write 0.3 %, as our proof chain does.
- Proposals line 13: 12 to 14 % needs the pack 29 mm aft. The import draws it at the forward stop, where P2 gives 13.8 to 15.7 % and can still fail. Say this in the summary row.

## 3. Non-blocking suggestions

- **Remove:** nothing in the import or the viewer branch is left over.
- **Simpler:** fix the end part of E-HRN-14 in our source. One red row then goes without any core change. Check the other wires the same way: the importer could stop when a wire's last point is more than 5 mm from its named part.
- **Simpler:** the path check runs after the copy is written. Checking first would leave no bad copy on disk. The exit code is right, so this can wait.
- The path check does not read `.svg` or `.md` files. None is copied today.
- `make_hangar_sections.py` and `app.html` are not committed. The viewer branch depends on both. Commit them before pull request 4 is opened.

## 4. Not covered

- The full test run, the viewer data build and the three marked blocks of the report (still running or being filled in).
- The claim that the import was run twice with identical files. I compared values, not a second import.
- The pages were not opened in a browser.
- The harness position (report section 4.1): read against the T-318 check, not repeated.
- P3 with the closed cover: I did not repeat the 12 rows. The audit (V3, section 3.3) found the same 12.
- Whether the page reads of 2026-12-22 are right.
- 32 of the 52 finding states.

## 5. Process

| Item | State |
|---|---|
| Agent log | None. The hooks are not used in this repo (`docs/reference/agent-standard/LOCAL.md`) |
| Roles named in the report | One builder (H-1), two builders (H-2, sonnet), main thread for H-3 to H-5, a fresh reviewer for each batch. This follows the standard |
| Reviews before this one | Review 1 (H-1) and review 2 (H-2). The findings of review 2 are closed in 7c9cd4f, M1 without a test (F5) |
| Validators | `plane validate`, `claim check` and `baseline check` were not run again. I read their raw outputs from the final import |
| Trailers | All commits name Claude Opus 5.6. The report says two builders ran on sonnet. Review 2 noted this already; it is still open |
