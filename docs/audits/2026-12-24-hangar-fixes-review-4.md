# Review 4, 2026-12-24: the last small edits after review 3 (T-311)

**Verdict: APPROVED, with three small text fixes (G1, G2, G3). No code or design fix is needed.**

Fresh reviewer, wrote none of it. Only this file was written. No commit, push, simulation, full test run, `plane validate`, `baseline check`, import or build-index. The criteria are the `CLAUDE.md` working rules (numbers cite a source; unknowns are not invented), the `CLAUDE.md` hard constraint that no row or gate is cleared by exemption, and `docs/reference/REVIEW-STYLE.md`.

## 1. The five checks

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | `dfc51cf` does what its message says; no step text lost; test passes | PASS | All 13 steps (B0a, B0m, B0k, B1a, B1b, B2c, D0, E3b, E3h, E4p, E4b, E6a, E6) have title, line and check in full in the `593a1c0` notes, compared with `a_build_steps.py` at 1f5dd3ea. Each stands in the third piece (the check text). No note has more than 3 pieces. `test_import_dbf_reimport.py`: 28 passed, 3 skipped; with `DBF_COMBINED` set, 31 passed |
| 2 | `85a59c0..593a1c0` is three files; baseline unchanged | PASS | `dbf_blocks.py`, `plane.yaml` (7 notes), the test file. `baseline.json` is not in the diff. The `plane.yaml` of the re-import left in the scratch folder (`out3`) is equal to the committed one |
| 3 | F1 to F8 closed correctly | PASS | Table below |
| 4 | Final report as a whole | PASS with G1, G3 | No placeholder, laptop path or mail address. Section pointers 3, 4.1, 4.2, 4.3, 5 are right. Counts add up: 39 = 1+1+15+1+1+17+3; 298 = 142+36+96+10+1+4+4+1+4; 298 - 250 = 28 + 22 - 2 |
| 5 | Pull request texts | PASS with G2 | Baseline counts checked by script |

### F1 to F8

| Id | Result | Numbers checked |
|---|---|---|
| F1 | Closed | P3 table: 0 today, 12 with cover, 1 with end points, 13 with both. I recounted 12 and 13 from the cells. Report: "P3 (13 rows). Us: E-HRN-14". `electrical.py:1181-1183` names HRN-002 and its note says "pack top" |
| F2 | Closed (but see G1) | In `viewer/xp/index.html`: 231.6 s, 1.979 kg, 0.608 strand-m, CG 27.53 mm and a 2026-12-21 date are still there, as the H2b-4 row and pull request 4 now say |
| F3 | Closed | `AM084_data/SCOUT-PROP-NORMAL-FORCE.md:9, 28-34`: 0.0027 to 0.0042, up to 0.0084 m2 |
| F4 | Closed | No exemption is asked. Proposal c is a limit only |
| F5 | Closed | New test passes. With `CT-A-M3-BOLT-MOUNT` taken out of `PLACEHOLDER_VIA` in memory, the rating is (9054.0, derived), so the test would fail |
| F6 | Closed | 31 new safety factor entries = 28 named + E-PRP-02, -08, -11. New "not checked": 31 + 11 + 11 + 1 + 4 = 58 |
| F7 | Closed | "CL-A-STALL-PRED can now be computed (it passes)" |
| F8 | Closed | $2.01 + $1.36 = $3.37 = 1,421.16 - 1,417.79. Stall 0.3 %. P2 summary gives 12 to 14 % aft and 14 to 16 % forward |

## 2. Findings

Paths are in `docs/audits/`.

### G1 MINOR: the report says two different things about the copied sections
- **Where:** `2026-12-24-hangar-fixes.md:76` (H2b-7) against `:73` (H2b-4) and pull request 4.
- **What:** H2b-7 says the three copied sections "open with the right figures". H2b-4 says the decision page shows older figures.
- **Smallest fix:** in H2b-7 write "open; the decision page still shows the figures listed at H2b-4".

### G2 MINOR: pull request 3 does not name three FAIL entries that changed
- **Where:** `2026-12-24-hangar-fixes.md:256`.
- **What:** the list of "FAIL entries with new numbers" has 15 wiring rows and 8 BOM lines. Three more FAIL entries in `baseline.json` changed text under the same key (`8dfc801` against `593a1c0`).

| Entry | Old | New |
|---|---|---|
| `T3.static_margin` | 16.4 % MAC | **16.9 % MAC, further from the limit** |
| `T7.transport.packed-airframe` | 438 mm | 411 mm |
| `T7.assembly.touch` | step 14 | step 10 |

- **Smallest fix:** add "and `T3.static_margin` (16.4 to 16.9 % MAC), `T7.transport` (438 to 411 mm), `T7.assembly.touch` (step 14 to 10)".

### G3 MINOR: section 9 is out of date after this review
- **Where:** `2026-12-24-hangar-fixes.md:304-306` and the next lines.
- **What:** it lists three reviews and says "These last edits had no fourth review".
- **Smallest fix:** add `-review-4.md` (these last edits) to the list and delete that sentence.

### Notes (no change required)
- `2026-12-24-hangar-core-proposals.md:92`: review 3 measured that HRN-BAT also ends 103 mm from HRN-002. P3 marks this only for E-HRN-14. HRN-BAT is red under every variant, so no count changes. One clause would tell Tristan that rule b would also reject its end.
- Pull request 3, "Everything else passes": the full run was on an earlier commit; only touched tests ran on `593a1c0`. Section 5 says this. Adding "(full suite before the last small commit)" would make the pull request text say it too.
- Pull request 4, "The script that makes the copy now ...": the script is in DBF-Combined and is not part of that pull request, and it is not committed yet (section 7). "Our script (in our repo)" is clearer.
- `build_json` leaves out the last "mass proxies" stage. A step without parts after the last real part would still be hidden. None of the 13 is there.

## 3. Validators run

```
pytest tests/test_import_dbf_reimport.py -q          28 passed, 3 skipped in 2.83s
  with DBF_COMBINED = ../dbf-combined-d289            31 passed in 16.19s
harness/ci/check_separation.py --base 8dfc801         exit 0 in h2, h4, h5
python -I tools/ledger_audit.py                       126 requirements, 336 tasks; 0 errors
```

`git status` also shows `redesign/site/sync_bom_a.py` as changed (ORDER-TP1 work). It is not named in the report and seems to belong to other work. I did not judge it.

## 4. Not covered

- The full test run, `plane validate`, `claim check`, `baseline check`: not run again. I read the raw outputs in `after3` and `after2`.
- The counts "2027 passed" (main), "185 passed" (claims branch) and "166 passed" (viewer): no raw output in the two folders named in the brief.
- The P3, P2 and P6 measurements were not repeated.
- Pages were not opened in a browser.

## 5. Process

| Item | State |
|---|---|
| Agent log | No `plans/agent-log.jsonl`; the hooks are not used here (`docs/reference/agent-standard/LOCAL.md`) |
| This agent | Reviewer, fresh, launched no other agent |
| Process miss under `standards/agents.md` | Not judged: no log to judge from |

## Non-blocking suggestions

Nothing to remove and nothing to make simpler in `dfc51cf`: it is one helper line and two tests. In the report, G3 is shorter as a deletion than as new text.
