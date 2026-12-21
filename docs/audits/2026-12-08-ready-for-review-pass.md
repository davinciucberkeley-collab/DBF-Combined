# Review: the seven READY FOR REVIEW rows (T-151C), 2026-12-08

Reviewer: fresh instance (Sonnet 5.5), role per `docs/reference/agent-standard/agents-v0.2.md` and `LOCAL.md`. Nothing was edited except this file.
Not run (a film render is using the machine): simulations, Blender, `collide_a`, `a_assembly`, `collide_glb_a`, `run_all`, `sensitivity_a.py` (it overwrites its own output).

## Validators run
- `python -I tools/ledger_audit.py`: 126 requirements, 149 tasks, READY FOR REVIEW 7, 0 errors.
- `python -I tools/refresh.py --check`: **11 targets STALE** (gate_build, proofs, viewer_data, build_guide, film, sims, replays, status, bom, bibliography, explorer). This matters for T-112, T-129 and T-130, whose evidence was generated before these changes.
- `python -I redesign/qp/A/bom_a.py`: ran; summary table read (the total line was cut off in my output, so I do not restate the total).
- Current design state used for comparison:
  - Span 0.95 m (D-278), 137 parts, 77 steps (`redesign/qp/A/cad/out/ASSEMBLY.md` line 3).
  - Collision report `redesign/qp/A/cad/out/REPORT.md` line 5: PASS, 626 bodies in 137 parts, 2026-12-06.
  - `redesign/qp/A/proofs/out/graph.json` meta: 114 claims (81 UNVERIFIED, 29 CHECKED, 4 PROPOSED), 0 fails, generated 2026-12-06 14:15 UTC.
  - `redesign/qp/A/sitl/cad_mass.json`: mass_basic 1.71424 kg.

## Summary

| Task | Verdict | Blocking finding |
|---|---|---|
| T-110 | PARTIAL | ledger evidence text stale; two cited logs do not exist; the AM-098 review is still open |
| T-112 | PARTIAL | evidence is 2026-12-01/02 and stale against the 11 stale targets; row X9 check count conflicts with the ledger |
| T-129 | PARTIAL | criterion "each topic has a visual" is not met for topics 3, 4 and 9; counts stale |
| T-130 | PARTIAL | "134 STEP parts current by fingerprint" is false today (137); mass, claim and BOM numbers stale |
| T-138 | PARTIAL | not every critical BOM line is covered; the BOM-A.csv charger line still reads "verified"; no second-agent review until now |
| T-139 | NOT VERIFIED | the ledger and D-277 quote numbers that are not in the file on disk; the file is pre-D-278 |
| T-140 | VERIFIED (with a ledger-text fix) | none on disk; the ledger row hides that two chosen levers were withdrawn |

## T-110: D-269 pushrod beam-column fix. Verdict: PARTIAL

Requirements: R-PHY-10 (IN PROGRESS), R-GEN-01 (VERIFIED). Stated criterion: stall x1.5 column stress <= allowable; gates collide_a / a_assembly / collide_glb_a PASS.

Opened:
- `redesign/qp/A/mechanism/out/linkage_loads_check.json` lines 53-82, 462: rod 1.8288 mm, L 43.25 mm, Pcr 579.4 N, allowable 1580.04 MPa. stall_x1.5_hi sigma 347.33 MPa; `rod_column_stall: true`; F_stall 56.915 N. The JSON is dated 2026-12-02 11:43, newer than `linkage_loads_check.py` (12-01 23:51), so the stale-JSON finding M-4 of the AM-098 review is closed.
- `redesign/qp/A/proofs/out/CHAIN.md` lines 929, 939: CL-A-ROD-COLUMN-STALL = 347 MPa vs 1580, UNVERIFIED (ASM-A-ROD-GRADE).
- `redesign/qp/A/BOM-A.csv` line 22: M02 DuBro Kwik-Link on 12 in 2-56 rod, 2 packs, $1.89.
- `redesign/qp/A/cad/out/ASSEMBLY.md` line 3 and `REPORT.md` line 5: current gates PASS on the D-279 CAD.
- `docs/audits/2026-12-02-review-AM098.md` (my independent hand check there matches 347 MPa and Pcr 579 N).

Criterion check: the column stress is below the allowable, so the numeric part is met. The allowable is recalled A228 music-wire data, not a vendor figure, and the claim stays UNVERIFIED until the receipt test (77 N on a formed rod).

Findings:
- **Major.** The ledger evidence cites `.refresh_work/log_gate_cad.txt` and `.refresh_work/log_gate_glb.txt`. The directory `.refresh_work` does not exist at the repo root. The cited "77 / 129 / 0" is the old assembly result; the current one is 77 steps / 137 parts / 0 blocked (ASSEMBLY.md line 3). Fix: replace the evidence with `redesign/qp/A/cad/out/REPORT.md`, `ASSEMBLY.md` and `glb/glb_report.json` (2026-12-06, 137 parts), or state the 129-part result as dated 2026-12-02.
- **Major.** The row says "review pending docs/audits/2026-12-02-review-AM098.md". That review reported 1 blocking and 9 major findings and says "Not accepted yet". The current sources no longer contain the blocking fallback text (no "A228 1.2 mm" and no "56.5 N" left outside dated backups), so B-1, M-2 and M-4 look fixed. Findings M-1 (drill size) and M-5 (nylon arm hole bearing) were not traced to closure. Per my read, `redesign/qp/A/cad/a_build_steps.py` line 610 now specifies a "1.90 mm metric drill (the CAD ARM_HOLE_D, D-271)", which changes M-1's premise, but no closure note exists. Fix: add a closure table (finding to file and line) to the ledger row or a follow-up audit file; do not mark VERIFIED until each open finding has a disposition.
- **Minor.** `linkage_loads_check.json` `git_head` is 71d05f14, a pre-D-272 commit. The stall force does not depend on span, so the number holds, but the file should be re-run at the next run_all so the head is current. Also the 1.5 x stall allowable is UNVERIFIED (R-PHY-10 stays open until the receipt test).
- **Minor.** The ledger "Verification" column should say "UNVERIFIED allowable (recalled A228)" so the check is not read as a measured margin.

## T-112: Explorer fixes X1-X9. Verdict: PARTIAL

Requirements: R-INT-05 (VERIFIED, no new interface), R-GEN-01. Criterion: each row's check (claim counts, layout check 67/67, title check 326, links exist).

Opened:
- `docs/audits/2026-12-02-explorer-fixes.md`: X1-X9 all marked DONE 2026-12-02 with report paths.
- `docs/audits/explorer-text-2026-12-02/X1.md`, `X2X3.md`, `X4X5.md`, `X6.md`, `X7X8X9.md` (all exist, dated 12-01).
- `redesign/qp/A/mechanism/out/T109_data/refresh_am098b.log` (exists; ends "rebuilt ... explorer; still stale: film, sims"; its gate line says 67 steps).
- `docs/BIBLIOGRAPHY.md` (1072 lines; titles marked "unreviewed: title from the URL path, page not opened"; zero `&amp` hits, so the escaped-URL finding M-9 is fixed there).
- `tools/refresh.py --check` today.

Findings:
- **Major.** The evidence is a snapshot from 2026-12-01/02. `refresh.py --check` now shows explorer, bibliography, viewer_data, proofs, build_guide, status and bom stale. The row cannot claim the Explorer is correct today. Fix: run `python -I tools/refresh.py` (not the film or sims) when the machine is free, re-run `tools/explorer_text_check.py <mode> <path>` (it needs two arguments; I could not run it bare), then re-record the counts.
- **Major.** Numbers disagree. The ledger says "title check 326"; X9 in the fixes file says "title check PASS 320"; `X7X8X9.md` says 326 sources and 108 untitled. X2 says "All 110" claims; the graph has 114 now. Fix: one number per check, regenerated on the current build.
- **Major.** The ledger lists "layout check 67/67" and the log shows "67 steps"; the build is 77 steps and 77/137 now. The 67/67 refers to drawing sheets (X5), not steps, but the ledger line does not say so. Fix: label it "67 of 67 drawing sheets".
- **Minor.** X8 subsystem tags are keyword heuristics (the row says "review"); no review is recorded. X9: 180 titles reviewed, the rest are fallbacks, now correctly marked "unreviewed" (that closes AM-098 M-9).
- **Minor.** The row says nothing about the light/dark screenshot check that the fixes file prescribes ("check each page by screenshot in light and dark"). No screenshots were found under `docs/audits/explorer-text-2026-12-02/`. Fix: record where the screenshots are, or state they were not taken.

## T-129: Demonstration material for the nine topics. Verdict: PARTIAL

Requirement: R-DEC-10 (BLOCKED). Criterion: each topic: what / why / evidence + a visual.

Opened: `docs/DEMO-INDEX.md` in full (dated 2026-12-06 05:44). All backticked paths I checked exist, including `redesign/showcase/concept-a/highlights/*` (13 files listed in the folder), `redesign/showcase/pages/morph-chart.png`, `redesign/showcase/animation/k09l-how-it-flies.mp4`, `docs/video/FILM-FINAL-CUT-PLAN.md`, `docs/integration/davinci-*`, `redesign/qp/A/MANUFACTURING-STRATEGY.md`, `ORDER-1.csv`, `bom_a.py`. (My path loop reported some as missing only because they were written without their folder prefix.)

Findings:
- **Major.** Topics 3 (native DaVinci), 4 (automated regeneration) and 9 (Hangar) say "No visual yet". The criterion needs a visual for every topic. Fix: make one asset per topic (a DaVinci project screenshot, a bar chart of measured re-run minutes, a Hangar viewer screenshot), or change the criterion on the row to "visual or named gap" with the owner's agreement. As written the index honestly states the gaps, so it is not misleading, but the criterion is not met.
- **Minor.** Stale figures: "0 of 113" claims and "80 UNVERIFIED" (now 114 and 81); "refresh.py --check today: 4 stale" (now 11); section 6 "113 claims, 93 calculations" (graph now 114 and 94). Fix: regenerate these after the next proofs run.
- **Minor.** Several stills and clips show older masses or the D-272 design (stated in the index; acceptable as dated, not claimed current). The index is largely consistent with the current design (137 parts, 77 steps, 1.963 kg, $1,991.56, margin $8.44 in line with CLAUDE.md).
- **Minor.** "Demo index reviewed" (the R-DEC-10 acceptance) is this review; no advisor-facing review is recorded.

## T-130: Hand-offs for Vaibhav, James, Tristan. Verdict: PARTIAL

Requirement: R-DEC-11 (BLOCKED). Criterion: files exist and open; questions listed.

Opened: `docs/integration/team-handoffs.md` (76 lines; dated 2026-12-04; all three sections present with question lists: 4 for Vaibhav, 4 for James, 8 for Tristan). Then compared against disk:
- `redesign/qp/A/cad/step/parts/*.step`: **137** files (the file says 134). `step_check.csv` has 138 lines (137 rows plus the header); the file says 134 rows.
- `concept-a-whole.step` is 27,490,993 bytes and `concept-a-whole-lite.step` 13,864,269 (file says 27,652,026 and 13,907,175). Both were rewritten 2026-12-06 06:38.
- `redesign/qp/A/sitl/cad_mass.json`: mass_basic 1.71424 kg, Ixx 0.09258 (file says 1.688848 and 0.08929).
- `graph.json`: 114 claims (file says 113).
- Hand-off mass figures (1.934 kg, flying CG 27.76 mm) are the pre-D-278 values; current are 1.9625 kg and 27.53 mm.

The criterion is met literally (files exist, questions listed), but the ledger text says "STEP set 134 parts current by fingerprint". That is false for today's tree.

Findings:
- **Major.** The STEP set, mass file and claim counts in the hand-off describe the pre-D-278 design. The span change (D-278, commit 367c38c6) changed 3 more parts and every size. A teammate who uses `cad_mass.json` per this file would be told to expect values that no longer match. Fix: update sections (a) and (b) with the current counts and sizes, or add a visible "dated 2026-12-04, pre-D-278" banner at the top and remove "current by fingerprint" from the ledger row.
- **Minor.** The file says `step/README.md` is stale (D-267, 129 parts, 27.3 / 13.6 MB). That README is still dated 2026-12-05 and still stale. Fix at source.
- **Minor.** Section (c) cost-feed fields (goods 1411.45, spend 1634.95, 57 lines) are the pre-T-135 values; the BOM now has $1,991.56 total and 58 lines (per `docs/DEMO-INDEX.md` section 8).
- **Minor.** The ledger says "Not sent to teammates". Correct; the row cannot reach VERIFIED on "hand-off file per teammate" until sent, or until the owner accepts the file as a deliverable.

## T-138: Order-risk desk check. Verdict: PARTIAL

Requirements: R-DEC-03 (BLOCKED), R-DEC-08 (VERIFIED), R-PHY-10. Criterion: each line confirmed / mismatch / not findable, with URL and date; no purchase.

Opened: `knowledge/order-risk-2026-12-05.md` in full (103 lines). It has the motor weight table (6 sources), 14 line verdict rows, a ranked top-10 risk list, a blocked list and a sources-opened list.

Independent checks:
- I fetched https://www.readymaderc.com/products/details/86179-toolkitrc-m6ac-charger today: "Backorder", "Availability Date: December 2026", price **$63.34**. The file's backorder finding holds. The BOM price is 63.71 (`redesign/qp/A/BOM-A.csv` line 6), so the price differs by $0.37. Minor, and the BOM line is flagged `verified 2026-11-14`.
- `redesign/qp/A/cad/amodel/propulsion.py` lines 142-144: motor 67.5 g, "EST that the page mass includes them". Matches the file's description.
- `redesign/qp/A/ORDER-1.csv` line 6 (O1-05) now carries the STOCK RISK text. `redesign/qp/A/BOM-A.csv` line 6 (W02) was not updated and still reads "verified, 2026-11-14".

Findings:
- **Major.** The criterion says "every critical BOM line". The file's own "Not checked this run" list omits: RP3 V2 / Pocket binding, XT90 pigtail page, W11 wire, repo carrier hole pattern, carbon density, X-mount and adapter masses. Several are Order 1 lines. The ledger summary does not say that coverage is partial. Fix: add a coverage table (every Order 1 line id, verdict or "not done") or narrow the row to the lines actually checked.
- **Major.** Findings were not carried into the BOM source of truth: `BOM-A.csv` W02 is still `verified`. Fix: set W02 to unverified or add the backorder note, as was done in `ORDER-1.csv`, so `bom_a.py` G7 sees it. This also affects the 19/20 unverified-lines count.
- **Major.** Key findings rest on snippets: the 3DXR and BuddyRC weights, the RDQ pack page (HTTP 429) and the GetFPV page (403) were not opened. The file labels them as snippets, which is correct, but the pack (the most expensive single line) has no opened evidence. Fix: re-open the RDQ page, or order from a source that opens, then record title, price, dimensions and mass.
- **Minor.** "Not reviewed by a second agent": this review is the second read. I confirmed one finding (charger backorder) and the motor-mass wording against the repo; I did not re-open the other vendor pages (RMRC motor, ESC, FC, servo, tubes, Holybro, ArduPilot).
- **Minor.** The 6 V / 7.2 V / 8 V servo-rail conflict is marked unresolved on a physical board; keep it as an open question for Order 1, not as "confirmed".
- No purchase was made (checked against the file text and the ledger; Order 1 is "awaiting approval", T-093).

## T-139: Sensitivity sweep. Verdict: NOT VERIFIED

Requirements: R-DEC-03, R-DEC-08, R-PHY-10. Criterion: table reproducible by one command; design files unchanged.

Opened: `docs/audits/2026-12-05-sensitivity.md` (315 lines, generated 2026-12-06 01:29), `docs/audits/2026-12-05-sensitivity.json`, `tools/sensitivity_a.py` (717 lines; hard-codes its output paths, writes only the JSON and the MD, lines 473-474), `redesign/params/CHANGE-LOG.md` line 992 (D-277).

Numbers in the ledger row against the file:

| Ledger / D-277 says | File on disk says |
|---|---|
| unperturbed run reproduces all 51 calculated claims | 52 calculated claims re-evaluated (Verdict, first bullet) |
| 17 claims at or under 5 % margin or failing | 14 claims (Verdict, second bullet) |
| predicted mass +2 % flips 4 more claims | section 2a: +2 % flips CL-A-CRUISE-AVAIL only |
| prop.spin_cap -0.8 %, prop.derate -1.1 %, growth +1.2 % flip several | section 2c break-even: growth_factor +1.8 %, prop.derate -2.7 %; spin_cap +1.6 % flips CL-A-PROP-RPM |
| 56 stored claims not recomputable | 56 stored (matches) |

The ledger text and the D-277 "Why" paragraph (CHANGE-LOG line 992) quote an earlier version of this file; the file was regenerated afterwards ("the single-parameter sensitivity sweep finished after the T-142 row was written", CHANGE-LOG line 995). So the cited decision rests on numbers that the evidence file does not contain.

Findings:
- **Critical (traceability).** Ledger and D-277 numbers (17, +2 % flips four, derate -1.1 %) are not in the file on disk. Fix: either restore the earlier version as a dated file (the header names `git show 9014b330:docs/audits/2026-12-05-sensitivity.md`), or correct the ledger row and D-277 to the file's numbers (14 claims; +2 % flips one; break-evens +1.8 % growth, -2.7 % derate, +1.6 % spin cap).
- **Major.** The file is pre-D-278: baseline predicted mass 1.9493 kg (now 1.9625), S 0.22 m2 era, 134 assembly parts (`CL-A-ASSY-PARTS` 134; now 137), CL-A-STALL-PRED 18.06 (current run_all value is a different state after D-278; CLAUDE.md quotes 17.88). It is a dated study, not the current chain. Fix: re-run `python -I tools/sensitivity_a.py` on the current `graph.json` when the machine is free, or label the file "pre-D-278" in the ledger row.
- **Major.** "Reproducible by one command" could not be checked: the script overwrites its dated output files and I may not edit existing files. Not run. The in-file claim "difference 0" is the script's own check, not independent evidence. Fix: have the script take an `--out` argument (or a scratch output folder) so a reviewer can reproduce without overwriting the evidence, then diff.
- **Minor.** "Design files unchanged": the file header says "design state 9014b330-dirty", i.e. a dirty tree, so the design baseline is not a clean commit. Fix: record the commit hash and the dirty file list in the file.
- **Minor.** Every input uses one +-5 / +-10 % band (stated in the method section); a measured error band per input would be more useful. Leave as a recorded limit.

## T-140: Margin-recovery options. Verdict: VERIFIED (ledger text must be corrected first)

Requirements: R-DEC-03, R-DEC-08, R-PHY-10. Criterion: options with evidence; decision logged; changed claims re-run.

Opened:
- `knowledge/margin-recovery-2026-12-05.md` (275 lines; lines 1-60 read in full, the rest skimmed): bottom line, four robustness cases table, levers per limit (stall, landing stroke, window, cruise) with computed values and sources, three packages.
- `redesign/params/CHANGE-LOG.md` lines 992-996: D-277 decision, correction (levers 1 and 2 withdrawn), implementation, sim round, review fix.
- `docs/audits/2026-12-05-T141-review.md` and `docs/audits/2026-12-06-T142-review.md` exist.
- `redesign/qp/A/mechanism/out/D277_sims/REPORT.md` exists; CHANGE-LOG line 995 records the re-run (landing 20.23 vs 22 mm; hover wind 8 of 8; roll and Cn_beta pass).

Criterion check: options with evidence (yes, with computed and EST values separated); decision logged (D-277 with reasoning); changed claims re-run (run_all and the T-142 sim round, plus the T-141 fresh review). The goal in the task title (every claim passes at mass +3 % and thrust -3 %) was not reached, and the study says so in its bottom line (not reachable by any one lever; CLAUDE.md also records stall and cruise as not robust). That is an honest result and not a failure of the criterion.

Findings:
- **Major (ledger text).** The row says "decision D-277". Two of the four chosen levers (cruise need on the 150 m leg; cruise speed 18.5 m/s) were withdrawn after review (CHANGE-LOG line 994, T-141 review C-1). Only the foot pad and the Lua spin cap remain. Fix: change the evidence cell to "D-277 as corrected (levers 3 and 4 kept; 1 and 2 withdrawn); re-run T-142 / D277_sims; review T-141, T-142".
- **Minor.** The study's baseline (1.949 kg, S 0.22 m2, 134 parts) predates D-278. D-278 adopted one of the options the study lists (the 0.95 m span, the study's "+50 mm" row) that D-277 had put under "not taken". The decision trail is in the CHANGE-LOG but the study carries no note. Fix: add a one-line "superseded by D-278 / D-281" header to the study.
- **Minor.** "Scout, not second-reviewed": the study's numbers feed D-277, which the T-141 review did check; this pass read the bottom line and the stall lever against CHANGE-LOG but did not recompute the tables.
- Dependency: the study cites the sensitivity file (T-139) for its baseline, so the T-139 traceability fix applies here too (the numbers 17 and -1.1 % appear in the D-277 text).

## Process
- No `plans/agent-log.jsonl` exists in this repo (LOCAL.md: hooks not adopted), so agent roles and models for these seven tasks could not be read from a log. Roles named in the ledger: scout (T-110, T-138, T-140), S builders (T-112, T-139), C (conductor) and "C + S builder" (T-129). Process miss under `agents-v0.2.md`: four rows (T-138, T-139, T-140) say "not reviewed by a second agent" and sat at READY FOR REVIEW for three days; this pass is the first independent read of T-138 to T-140 on disk (the T-141 and T-142 reviews covered D-277 only).
- T-110 and T-112 were meant to be reviewed in the AM-098 review, which was stopped early; the findings it left open are not closed in a dated record.

## Non-blocking suggestions (simpler / removable)
- T-138 and T-140: one knowledge file per scout is fine, but the vendor-verdict table duplicates `knowledge/bom-unverified-check-2026-12-08.md` (T-149b) for the same lines. Merge or cross-link, then delete the duplicate prices from one of them.
- T-139: the sweep over 47 inputs that feed no calculated claim (listed in the JSON only) could be dropped from the script run time.
- T-129: instead of making three new visuals, reuse `redesign/showcase/pages/` captures where they exist and state the date.
- T-130: generate sections (a) and (b) counts from `step_check.csv` and `graph.json` with a small script so they cannot go stale.
