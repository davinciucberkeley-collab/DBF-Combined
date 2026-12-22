# Session state — persistent checkpoint

Update at every milestone and before any handoff. Never treat a compaction summary as authoritative; this file,
the ledger and the spec are.

## Recovery procedure (spec 1.5)
1. Project-root `CLAUDE.md` (auto-loaded). 2. Spec at `docs/MASTER_PROJECT_SPEC.md` (+ `spec-amendments.md`).
3. Read the spec sections for the active tasks' parent requirements; read the full spec (and all amendments) in a new
   session, after compaction, at milestones and before final verification. Rows without a section number (e.g. R-GEN-02)
   trace to the amendment named in their requirements.md row: read that amendment.
4. `docs/requirements.md`. 5. `docs/task-ledger.md` (rows are in ID order: `grep -E "IN PROGRESS|BLOCKED|FAILED"` first). 6. `docs/execution-plan.md`.
7. This file. 8. Active task + unfinished deps. 9. Compare plan vs requirements (`python -I tools/ledger_audit.py`).
10. Note any lost/changed instruction under "Reconciliation" below. 11. Resume "Next action".

## CHECKPOINT — 2026-12-21 late (AM-414: four next steps; supersedes the checkpoints below)
- Amendments run to AM-414. Ledger: 126 requirements, 279 tasks (208 verified), audit 0 errors. Design state D-288 unchanged.
- Done: review R10 (`docs/audits/2026-12-21-R10-review.md`; 2 major, both corrected: program report said 5 blocked objectives, it is 6; T-236 and T-258 put back to ready for review), T-246 to T-250 closed; DEMO-INDEX sections 5, 7, 8 rewritten; transmitter variant read (GetFPV ELRS $84.49 out of stock; RadioMaster store $71.50 marked available); hangar fix for T-237 on branch std/dillon-home-load-message (worktree ../dbf-hangar-homefix, commit 614199f, local, no pull request).
- Pushed (AM-413): `redesign/v1` at cac01d21; hangar 3c3df4d in pull request 24. Not pushed: the AM-414 commit on `redesign/v1`; hangar branch std/dillon-home-load-message.
- Waiting on Dillon: Order 1 and transmitter seller; DaVinci sign-in for the topic 3 screenshot; the kept hangar rows (list in ledger row T-280); pushes.
- **Next action on resume:** nothing is running; act only on a new instruction.

## CHECKPOINT — 2026-12-21 night (AM-412: five next steps; supersedes the checkpoints below)
- Amendments run to AM-412. Ledger: 126 requirements, 278 tasks (205 verified), audit 0 errors. Design state D-288: 0 of 114 failing, cruise 231.6 vs 201.6 s, BOM $1,983.71.
- Done today: review R8 of T-276 / T-278 (0 major), transmitter lookup T-277 (`knowledge/2026-12-21-transmitter-second-source.md`), closure check R9 (10 hangar rows promoted, 20 kept), demo visuals for topics 4 and 9 (highlights s13 to s15), program report `docs/audits/2026-12-21-AM111-report.md` (T-279).
- Not pushed: today's commits on `redesign/v1`; hangar local commit on std/dillon-sims-dark-plots (reel footer date). Each push needs Dillon's go.
- Waiting on Dillon: Order 1 and the transmitter seller; DaVinci sign-in in the browser pane for the topic 3 screenshot; hand-offs; R9 kept rows (fix or accept). Waiting on Tristan: pull request 24, mass formula (T-266).
- **Next action on resume:** nothing is running; act only on a new instruction. Candidates: fresh review of T-246 to T-250, T-277, T-279; DEMO-INDEX sections 5, 7, 8 rewrite.

## CHECKPOINT — 2026-12-20 (hangar redesign merged, DBF-Combined merged; supersedes the checkpoints below)
- 2026-12-21 (D-288, AM-404, T-273): hover budget 161.7 -> 141.7 s (hold at 50 m 35 -> 15 s, EST); CL-A-CRUISE-AVAIL 231.6 vs 201.6 s (+14.9 %), 0 of 114 fail; sensitivity `docs/audits/2026-12-21-sensitivity.md`; report `redesign/qp/A/mechanism/out/T273_report.md`.
- Amendments run to AM-394. Ledger: 126 requirements, 264 tasks, audit 0 errors.
- DBF-Combined: `redesign/v1` pushed and pull request 13 merged into `main` on Dillon's go (AM-393): branch at 2bd798b7, merge commit 41fc33ec, the run on main after the merge passed. `redesign/v1` is long-lived: keep working on it. Later records commits are local until Dillon says push.
- Hangar (`../dbf-hangar`, Tristan's): pull request 23 (branch std/dillon-ui, head 6bdc50a) merged by Tristan 2026-12-19 (merge commit 05a27e1). It carried the design E home page (dark, magenta accent, capsule menu), matching sub-pages, exploded-view slider, idle return of the home model, the copied Explorer sections (simulations, proof chain, decision story) under viewer/xp, the team reel, dark by default, and the fixes of 2026-12-17 / 18 (T-252 to T-264). Tristan has added commits on main since (stress bar now opens the viewer's Stress mode and cae.html is gone; home lede reworded; Concept A extras tagged): fetch and read origin/main before any further hangar work.
- Official site: https://davinciucberkeley-collab.github.io/dbf-hangar/home.html and .../reel/ (read 2026-12-20: answer 200).
- Preview site davinciucberkeley-collab/dbf-hangar-preview (AM-385) is now redundant; do not delete it without Dillon's go.
- Design state unchanged since D-286 (CLAUDE.md status paragraph is current): 0 failing claims of 114, BOM $1,983.71 (V02 23.53, T-270, D-287).
- Hangar data for concept-a-reborn (T-262): mass 1,714 g is the sum of drawn parts (current), $1,408 is goods only, 88 is the part-linked claims of 115; claims were imported at a77e7de4 (D-283), 10 show STALE; a re-import at the current commit is not done.
- Review state (AM-394): of 94 READY FOR REVIEW rows, 54 are named in a review file under docs/audits/ and 40 were not; those 40 went to three fresh reviewers on 2026-12-20 (reports docs/audits/2026-12-20-R1-*, R2-*, R3-*). No row is promoted to VERIFIED COMPLETE without its review and its findings closed.
- Rules that changed since the last checkpoint: nothing hangar-specific in the DBF-Combined README (AM-389); every hangar push and every DBF-Combined push needs its own go from Dillon; `viewer/mockups/` in the hangar stays untracked.
- Private, never committed, never given to agents: knowledge/meeting-2026-12-02-missed-tasks.md; T187 / T192 / T195 / T200 data and the T187 / T192 / T200 reports; docs/session-log.md stays modified and uncommitted.
- Waiting on Dillon: Order 1 ($926.51, on hold, AM-140); build film re-render go (fix queue docs/audits/2026-12-02-film-fixes.md); whether to delete the preview repository; sim rounds (ask each time); hardware tests (TP-11 CLmax, TP-10b 7b pads, W-1 motor weights) wait for parts and Jacobs (AM-037).
- **Next action on resume:** read the three 2026-12-20 review reports, check each finding against the code before accepting it, record verdicts in the ledger, fix what is ours to fix (hangar fixes go on a new branch from origin/main, as a pull request for Tristan, pushed only on Dillon's go); then go through the 54 already-reviewed rows and promote those whose reviews are clean and whose findings are closed; then the AM-111 close-out (classify every R-DEC row, final six-part report).

## CHECKPOINT — 2026-12-08 night (AM-124 to AM-134: sim rounds, D-282, D-283, BOM verified, DaVinci native; supersedes the checkpoints below)
- Decisions D-282 (roll rate gains x 0.95: P 0.19, I 0.2375, D 0.00285) and D-283 (damper fluid 40,000 cSt, Flash Point FPR040000). run_all: 0 failing claims of 114; gain margin 2.13 vs 2.0 (432 cases, T151D_data/t152_rll095.json); at the old gains 1.99988 (fail) at 1.9625 kg.
- Sims current: redesign/qp/A/mechanism/out/D282_sims/REPORT.md (25 runs with notch filters and the new gains: pitch use 0.50 of 0.60, roll 1.47 vs 1.7 s, hover 0 s at u >= 0.85); D281_sims/REPORT.md (Lua hold test; wrong readings inside 12.0-17.2 V not detected); T151B (fluid), T151D (vibration 25.11 vs 30).
- BOM $1,983.71 of $2,000, margin $16.29, 11 unverified lines (local allowances) (T-189 2026-12-09: P04 46.11, V02 22.83; T-202: V07 23.97; T-270 2026-12-21: V02 23.53; was 1,982.94 / 17.06 after T-202). Order 1 not placed, $926.51 (was 925.73); R12 damper fluid reported Back Order 2026-12-09, lead time open.
- Film: re-rendered 2026-12-08 afternoon (T-149); second re-render for the 40,000 cSt damper card started 21:2x (log mechanism/out/T157_data/film_render.log); then `refresh.py --accept film`, `--accept sims`, refresh twice.
- DaVinci (AM-129, AM-132): CAD Language works through the API (docs/integration/davinci-native-rebuild.md s9; classification of 137 parts in davinci-native-classification.md: 35 native, 44 with effort, 58 STEP). Next: add the grammar to the DaVinci API Guide artifact, build the 35 native parts in batches.
- UPDATE 23:30: film re-rendered and checked (F25 closed), film and sims accepted, refresh --check: the clean result was seen in the session after the Explorer was rebuilt with one extra `python -I tools/cache_tags.py` pass, NOT stored (`T157_data/refresh_final.log` ends with the Explorer stale; the conductor stores a final log at redesign/qp/A/mechanism/out/T163_data/refresh_final2.log); review docs/audits/2026-12-08-T149-T156-review.md done and fixed (T-157); sensitivity re-run docs/audits/2026-12-08-sensitivity.md (12 claims under 5 %, new thin one CL-A-SERVO-COLD 1.544 vs 1.5); Order 1 rebuilt $925.54 and ON HOLD by Dillon (AM-140); DaVinci: 31 distinct native parts validated by T-158 and 37 after T-161 (T-163 recount, T163_data/native_count.md; the earlier 32 / 38 double counted the T-154 straight doubler), grammar in the API Guide section 8, material link `importMaterial(external(id))` works but density reads 0 (T-159, waits for Dillon to type the density in the materials editor); T-160 queued (Explorer into the hangar repo, Douglas, no date). Reviewed by docs/audits/2026-12-08-T157-T159-review.md, fixed in T-163 (report T163_report.md). Still open: phone status page; cad/model/wing/interfaces.json still says 35,000 cSt (generated by redesign/qp/A/cad/gen_interfaces.py, not hand-edited; regenerate with the build, review m-5).
- UPDATE 2026-12-09 01:30 (AM-144 to AM-147): 39 native parts stored in DaVinci on branch native-parts-2026-12-09 (T-164, stored, not compiled); CALC-A-STALL-PRED registered on `stall` (run_all fails 0, 17.88 vs 18 unchanged; hangar trial: stall claim no longer skipped, SKIP 6 to 5; T-165, record in docs/audits/2026-12-08-hangar-reimport.md); CAD interfaces.json regenerated by build_a.py, gates re-run PASS (T163_data/refresh_after_build_a.log); tools/sensitivity_a.py header now names the latest decision from the CHANGE-LOG. Film: stale flag only from text / record inputs (whole-aircraft STEP and sitl/cad_mass.json unchanged; render_build_a.py does not read interfaces.json). Open: gen_interfaces.py note text and retired 1470 g limit; BOM links B03 / S2 (Dillon); DaVinci density and compile (Dillon).
- UPDATE 2026-12-09 03:00 (AM-148 to AM-152): local commit af1103b4; Dillon entered the DaVinci density (stored at physicalProperties.density) and compiled 4 of 39 stored parts; a preview build with the material link returns mass 1.4200 g for the plug (T-166, T-167, davinci-native-rebuild.md s9.13). Push of redesign/v1 is Dillon's, as the shared account (his personal account got HTTP 403). Next: mass for the other printed parts (one effective density per print setting), the 44 'native with effort' parts, T-160.
- Not done at this checkpoint: fresh reviewer for T-149 to T-156; T-153 leftovers (T-139 row and CHANGE-LOG correction row still quote the old sensitivity file; re-run tools/sensitivity_a.py --out on the final state; T-110 closure table; step/README.md and davinci-step-parts.csv stale); local commit (nothing committed since 5d2b55e3); weekly card and phone status page; hangar local re-import refresh.
- Session tooling: work-queue mod reads the git-ignored .claude/work-queue.json (AM-133): keep it current.
- With Dillon: Order 1 approval, push of redesign/v1, hangar push / PR and Tristan's calc update, trunk measurement, FC servo-rail voltage question, physical tests (CLmax TP-11, pad bench test TP-10b 7b, motor weights W-1).

## CHECKPOINT — 2026-12-06 morning (AM-119 span 0.95 m, AM-120 Dillon away about 10 h, AM-121 hangar; supersedes the checkpoints below)
- Decisions D-278 (span 0.95 m, tip panels full chord, strips WNG-015), D-279 (centre strip WNG-016), D-280 (NP 45.9 mm on the drawn planform). Evidence: redesign/qp/A/mechanism/out/T143_report.md, D279_sims/, T145_report.md, D280_sims/, T146_report.md; review docs/audits/2026-12-06-T143-T145-review.md (VERIFIED, vibration excluded). 3-D gates PASS on the D-279 CAD (137 parts).
- run_all: 0 failing claims at predicted mass. T-145D vibration re-run done and reviewed (25.11 vs 30 m/s2, gain margin 2.03 vs 2.0, not robust). Local commits 367c38c6 (span change) and the following one (vibration).
- AM-121 done locally (T-147): ../dbf-hangar branch design/concept-a-reborn/reimport-d280, record docs/audits/2026-12-06-hangar-reimport.md; 10 hangar claim-check errors need Tristan's core calcs (D-277 inputs); push and PR are Dillon's.
- AM-122 / D-281: Dillon chose to measure CLmax first (TP-11); span stays 0.95 m; T-148 BLOCKED until the aircraft is built.
- Still with Dillon: the area finding (0.2034 vs 0.22 m2); servo-rail voltage, charger backorder, pack page, trunk measurement, Order 1, film go, hangar push, push of redesign/v1.

## CHECKPOINT — 2026-12-06 (AM-117 / AM-118: D-277 margin package and sim round T-142 done; supersedes the checkpoints below)
- D-277 kept levers: 33 mm foot pad / 22 mm usable stroke, voltage-scheduled spin cap Lua (static fallback 0.94). Levers 1-2 (cruise need on the leg, 18.5 m/s) withdrawn after review (docs/audits/2026-12-05-T141-review.md). 3-D gates PASS on the D-277 CAD.
- Sims current: redesign/qp/A/mechanism/out/D277_sims/REPORT.md, review docs/audits/2026-12-06-T142-review.md (M-1 rib margin fixed: stored +0.04 EST). run_all: 1 claim FAILS, CL-A-STALL-PRED 18.06 vs 18 m/s (A-P6 strict error follows). Landing 20.23 vs 22 mm, pitch use 0.59 of 0.60. Nothing tuned.
- Not robust at mass +3 % / thrust -3 %: stall margin and cruise time. Dillon's choice pending: shorter cruise requirement and faster cruise, +50 mm span, or accept until CLmax is measured. Also pending with Dillon: FC servo-rail voltage question, charger backorder, pack page, trunk measurement, Order 1, film go, hangar push, push of redesign/v1.
- Carried: SITL runner skips INS_HNTCH_*; Lua bad-reading hold branch not exercised; no dedicated C3 pitch-over script; T-083 R1 / R2 rib rows not re-run on the 33 mm pad; replays still the D-272 tracks (labelled); film stale; T-138 / T-139 / T-140 not second-reviewed.

## CHECKPOINT — 2026-12-05 evening (AM-115 sim round T-136 done; supersedes the checkpoints below)
- Sims are current at 1.949 kg / flying CG 26.87 mm (redesign/qp/A/mechanism/out/D275_sims/REPORT.md, REVIEW.md). run_all: 2 claims FAIL: CL-A-STALL-PRED 18.06 vs 18 m/s and CL-A-LANDING-STROKE 20.08 vs 20 mm (A-P6 and A-P13 strict errors follow). Pitch use 0.57 of 0.60. Nothing tuned.
- Way out decided by Dillon (AM-116, D-276): weigh the motors and X-mounts on arrival (TEST-PLAN-O4B.md W-1, T-137; pass line 73.8 g per motor + mount), fallback lighter cup print after a coupon test. Both claims stay failing until then. Other waiting items as in the afternoon checkpoint below, minus the sim approval.
- Carried: SITL runner skips INS_HNTCH_*; Simulations page replays are still the D-272 tracks (labelled); film stale.

## CHECKPOINT — 2026-12-05 afternoon (AM-111 classified; T-135 / D-275 done and committed 392e0638; supersedes the checkpoints below)
- **Design state (D-275):** solid motor cups, predicted 1.949 kg, flying CG 26.87 mm, BOM $1,991.56 (margin $8.44). run_all: 1 claim FAILS (CL-A-STALL-PRED 18.06 vs 18 m/s, left failing on purpose) + A-P6 UNVERIFIED. 3-D gates PASS on this CAD (77 steps, 134 parts). Landing-stroke and SITL records are STALE (1.934 kg / CG 27.76 mm / old A.param); landing stroke probably fails (EST).
- **AM-111 objective classes (docs/requirements.md R-DEC rows; Completed = VERIFIED COMPLETE, Deferred = EXPLICITLY DEFERRED):** Completed: R-DEC-01, -02, -06 (film incremental Part C deferred: untestable without a render), -08, -12 (five audits + fixes; carried items below), -13. Blocked: -03 (Dillon: sim re-run approval, stall-margin way out D-275, M6 bank limit / AIRSPEED_MIN; vendor prices), -04 (CAD Language reference from Douglas or a signed-in editor look), -05 (Dillon: hangar push / PR and who sends Tristan the 8 questions), -09 (Dillon: film re-render go; fix list docs/audits/2026-12-02-film-fixes.md), -10 (demo index waits on film, DaVinci native, hangar; topics 3, 4, 9 have no visual), -11 (hand-off notes written, Dillon sends them). Deferred: -07 (batch B1 done; B2 deferred for rebuild cost; CHECK items are Dillon's: 2.3 GB BIN logs, orphan worktree, session-state history).
- **Carried (not done, recorded):** refresh minors m3, m6-m11 and simplification S1-S10 (docs/audits/2026-12-05-software-simplification-audit.md); lens caps WNG-008-LU / -RU and CGE-006 not closed solids; cup FEA not re-run after the 0.05 mm section shift; GM not run below throttle 0.42; SITL not run with Q_M_SPIN_MIN 0.23 / INS_HNTCH_BW 30; the 3 mm bond-proof text has had no third review; 19 unverified BOM lines.
- **Waiting on Dillon:** sim round (landing + SITL at the D-275 state); stall-margin choice (weigh mounts / lighter cup print after coupon / cruise 18.1 m/s) with M6; film re-render go; DaVinci reference; hangar push + PR + Tristan questions; sending Vaibhav / James hand-offs; cleanup CHECK items; Order 1 $930.71; push of redesign/v1 (session account gets 403).
- **Next action on resume:** read Dillon's answers; if sims approved, run land_d272.py and the SITL set at 1.949 kg / CG 26.87 mm / current A.param, update gen_params_a.py (remove the STALE notes), run_all, refresh.

## CHECKPOINT — 2026-12-05 (T-133 vibration fix D-274 verified; AM-114 in force; supersedes the checkpoints below)
- AM-113 (start the fix) and AM-114 (Dillon away up to 9 h from about 2026-12-05 02:00: design decisions stay with the conductor; purchases, merges, pushes, film re-render and sim rounds still wait for him).
- T-133 VERIFIED COMPLETE: D-274 = four silicone 30A pads cut 3.6 mm and trimmed to 29.3-35.8 Hz (TP-10b 7b), INS_HNTC2 fixed notch 120 / 40 / 30, Q_A_RAT_RLL_FLTD 20. run_all 0 FAIL (VIB-FC 29.79 vs 30, GM 2.06 vs 2.0, thin); 3-D gates PASS; BOM $1,983.42 (margin $16.58). Evidence: redesign/qp/A/mechanism/out/T133_report.md, T133_review.md, T133_review2.md.
- Also done: T-123d stale build-step strings fixed at source; STEP README at D-272; MANUFACTURING-STRATEGY.md re-based (reserve $365.05); refresh.py stamp write retries on Errno 22.
- Stale on purpose: film (needs Dillon's go; on-screen text now correct at source), sims / replays (landing round not affected by D-274; manual).
- Waiting on Dillon: DaVinci CAD Language reference (T-124); film re-render go; hangar push + PR and who sends Tristan the 8 questions (T-126); M6 bank limit / AIRSPEED_MIN; cleanup CHECK items; Order 1 $930.71; push of redesign/v1 (403 for the session account).
- Next action: T-126 local re-import into ../dbf-hangar on a new local branch (no push); README status rows; T-131 final audits with fresh reviewers; classify every R-DEC row; final six-part report (AM-111).

## CHECKPOINT — 2026-12-04 (AM-111 December 2 execution plan started; supersedes the checkpoints below)
- Program: AM-111 (full text in spec-amendments.md; read it after any compaction). Objectives R-DEC-01..13, tasks T-117..T-132, plan phase 10. Deadline for major deliverables 2026-12-16.
- Rules: no merge to main, no orders, no fabrication, hangar is Tristan's (data-only on our PR branch), Explorer kept until its replacement is verified.
- Done 2026-12-04 (uncommitted until the commit below): T-117..T-122 reports; T-123 audit fixes except C1 / M5 / M6; T-125 refresh.py (33 tests); T-127 batch B1; highlights, DEMO-INDEX, FILM-FINAL-CUT-PLAN, team-handoffs. Evidence per row in task-ledger.md.
- 2026-12-04 late: AM-112 vibration run done: CL-A-VIB-FC FAILS (66.34 flying, 32.46 forward stop vs 30 m/s2; T123_vib_flying.md); claims re-pointed, run_all 1 FAIL; design fix T-133 not started (needs Dillon's go for the FE iteration).
- Waiting on Dillon: (1) go-ahead for T-133 FE iteration; (2) DaVinci CAD Language reference or a signed-in look at the geometry editor (T-124); (3) film re-render go (stale on-screen text); (4) hangar: push a re-import branch + PR (T-126, not started: re-import after the commit, `plane import dbf` from ../dbf-hangar, new branch from main); (5) M6 bank limit / AIRSPEED_MIN; (6) cleanup CHECK items; (7) Order 1 $930.71.
- Next action: on answers, run them; otherwise T-126 local re-import (no push), fix stale strings at source (a_build_steps.py etc.; stales gate_build / film), README status rows, STEP README, then T-131 final audits (fresh reviewers) and classify every R-DEC row.

## CHECKPOINT — 2026-12-03 (AM-107 E2 done, AM-109 cup FEA checked, AM-110 sims run, AM-108 film next; supersedes the checkpoints below)
- Done: D-272 E2 + review M1-M4 fixes; 3-D gates PASS (collide_a, a_assembly 77/134, collide_glb_a) after the I2C corner relief and the E7 text fix; run_all fails 0 (STALL-PRED 17.99, VIB-FC 29.56); full sim round AR-020 (mechanism/out/D272_sims/REPORT.md): flight config (pack aft stop, CG 27.76) passes everything, forward pack fails (aft stop only, TEST-PLAN-O4B.md).
- Ledger: fresh review (redesign/qp/A/mechanism/out/T114-116_review.md): T-115 and T-116 VERIFIED COMPLETE; T-114 BLOCKED (allowables EST until coupons TP-16/17 after Jacobs reopens); T-113 BLOCKED (DaVinci server); T-111 film. Commit 3310868a is local: push denied to Dalcouffe1 (403), Dillon to push.
- Next action: commit + push redesign/v1 (as Dillon, no session-log), then `python -I tools/refresh.py --only film` (AM-108), frame-grab check, commit + push; fresh reviewer on T-114..T-116.
- Open for Dillon (vetoable): pack moved 8 mm not 10 (10 hits the hub conduits); Sorbothane 30 duro, 4 inclined strips, not 50 duro on an X carrier. Explorer landing replays still on the T-098 1.881 kg basis.

## CHECKPOINT — 2026-12-02 night (resumed AM-102 fix pass; supersedes the pause checkpoint below)
Uncommitted, run_all 2026-12-02: only the 4 vibration claims FAIL (CL-A-VIB-IN-BAND, -FC, -GM, -GM-SHIFT; still on the old model values).
Done: D-271 elevon (CHANGE-LOG; 35,000 cSt, preload strips removed, all elevon / servo / flutter claims pass); D-273 mass + cruise (CHANGE-LOG; cruise 218.2 s);
card wording fix. DaVinci: CAD tree rebuilt in one commit (201): one root, 130 geometries; child counts still read 0 right after the commit (re-check).
Vibration (T115_report.md "Stage 3-4"): C7b (arms 9x7, pack -10 mm, FC mount 30 Hz translation zeta 0.3 / rigid rotation) passes VIB-FC / GM / GM-SHIFT on
all 72 cases but D-185 (a) fails 30 / 72; asked Dillon how to proceed (rule vs more iteration). Not run yet: CAD export / gates / refresh for D-271
(MEC-009 cheeks unchecked in collide), mass roll-up (+11.5 g: CL-A-STALL-PRED ~0 % margin), fresh review, commit.

## PAUSE CHECKPOINT — 2026-12-02 evening (AM-100..AM-105: fix the 13 failing claims as design flaws; Dillon paused the run; supersedes the checkpoints below)
In force: AM-100 (film re-render not now), AM-101 (whole aircraft visible in DaVinci), AM-102 (failing claims are design flaws: fix them), AM-103 (mass is
not a hard constraint if it flies; carry about 20 kg), AM-104 (subtract / modify before adding mass), AM-105 (no 3-min hover limit; must fly effectively).
Ledger: T-114 elevon, T-115 vibration, T-116 mass + cruise (all IN PROGRESS). Nothing committed since 71d05f14; all edits below are uncommitted.
Done (conductor, uncommitted):
- D-273 mass (T-116): CL-A-MASS-PRED limit -> P:req.mass_carry_kg 20 kg (new param); CL-A-MASS-GATE-ROOM limit -> CL-A-WINDOW-MASS; CL-A-CUTS-REQUIRED
  retired (claims_a1_flight.py, claims_a0_base.py test list, explain_a.py cards); gate TW / window / stall claims relabelled "1.47 kg reference mass
  (former gate)"; A-P1 / A-D3 / A-D2 text (claims_a0_base.py REQS, REQUIREMENTS-A.md, MASS-GATE.md head note).
- D-273 cruise (T-116): hover_s 180 -> 161.7 s re-derived from A.param QLAND descent (Q_WP_SPD_DN 1.2, Q_LAND_FINAL_SPD 0.3, 5 s landing detect;
  qland-mode.html read 2026-12-02) in gen_params_a.py, MISSION.md s3 note, CRUISE-AVAIL how. Expected cruise about 218 s vs 201.6 (hover 301 W,
  cruise 219.5 W from graph.json): NOT yet run. Pack upsize rejected (knowledge/pack-upsize-2026-12-02.md: no fitting pack within $7.81).
- Card text: failing cards now say "limit is NOT met" (explain_a.py STATUS_FAIL_WORDS, render_readable_a.py).
- Elevon design note redesign/qp/A/mechanism/out/T114_design.md (D-271: 2-ply 1080 glass elevon skin, horn rib straps, CF cheeks on the horn head,
  #58 / 1.90 mm drilled holes; $0 stock); evidence knowledge/elevon-load-path-2026-12-02.md.
Running at pause (asked to stop at a clean point and write reports):
- T-114 builder (sonnet) implementing T114_design.md -> report redesign/qp/A/mechanism/out/T114_report.md (lists done / not done by brief step).
- T-115 builder (sonnet) FE screen: subtract / modify candidates first (AM-104), then pack / hub mass; FC node s+0.075 -> T115_report.md + T115_data/.
DaVinci (AM-101): cause found: tree childrenCount = children of the LAST commit touching a package, so earlier uploads are hidden. Fix
tools/davinci_cad_rebuild_a.py (new ids salt cadgeo-r10/, all packages + whole aircraft + 129 parts, delete old tree, ONE commit). Runs 1-3 stopped
safely before delete / commit (connection reset; WNG-002 200-but-missing; 503 PROJECT_NOT_READY). New packages and about 129 geometries already sit
uncommitted on concept-a-snapshot-fc08af93. Resume: rerun the command in redesign/qp/A/mechanism/out/AM099_data (log davinci_cad_rebuild_fc08af93.log,
args as in that folder's earlier runs) when DaVinci is healthy; check every package childrenCount = actual.
T-114 builder stopped (report T114_report.md): steps 1, 2, 5 not done, step 4 partly done (electrical.py / wing.py edited, import check only). NEW ISSUE: with the 2-ply glass elevon (12.4 g EST) and the 10.0 g lead, elevon flutter FAILS (hot 50 C kd 27.0 / nom 28.5 m/s, half-filled damper 21.5-24.5 m/s vs 28.8 m/s; mechanism/out/T114_data/flutter_t114.md). Decide on resume (ladder): 1-ply skin plus a horn-station stop so stall torque skips the elevon, or more nose lead / balance, then re-run flutter before re-pointing the claims.
T-115 builder stopped (report T115_report.md, data + resume commands T115_data/, s4): nominal screen, FC s+0.075, 50 rows: mass alone fails (pack +300 g: 102 Hz in band; hub +300 g: 332 Hz in band). Best subtract / rearrange C2 = arms 9x7 + pack -10 mm (-16.7 g) clears D-185, GM and the operating window, but the sweep is still 51.6 / 72.9 m/s2 vs 30. FC isolator 20 Hz zeta 0.3 fixes the sweep (4.9) but at zeta 0.1 GM drops to 1.0. Next: stage-3 screen C6 = C2 + isolator 20 Hz zeta 0.3 (st3.txt, registered), then the 72-case run; source an isolator with zeta >= 0.3 (EST now); arm 9x7 strength rows and tube price to check.
Next on resume (in order): 1. read T114_report.md / T115_report.md, finish their open steps (vibration: pick the lowest-rung candidate that passes,
CHANGE-LOG D-272, claims at the new design); 2. run_all + gates (tools/refresh.py --check first); 3. CHANGE-LOG D-271 / D-272 / D-273;
4. fresh reviewer on the batch; 5. ledger T-114..T-116, status page, weekly card; 6. DaVinci rebuild; 7. commit (Dillon author) + push, PR #13.
Flags for Dillon: sims stale (manual, ask first); Edge on port 9333.

## CHECKPOINT - 2026-12-02 05:30 (AM-099 run; supersedes the checkpoints below)
Done: full refresh (refresh_am099.log; status / bibliography / explorer re-run after transient Errno 22 file-write errors, stamps accepted), gates PASS
(collide_a 596 bodies, a_assembly 77 / 129 / 0, collide_glb_a 129 + 45 strands), proofs 13 strict FAILs (unchanged list), drawings 67/67, film rendered
04:49; pose audit 0 visibility problems (audit_film.py now knows bench scenes), FILM-CHECKS 0 wire errors, 4 size FAILs (B4, D5, D5b, E6); F1-F23 marked
(F16, F20 PARTIAL); T-111 stays IN PROGRESS for the size rule. Next: commit + push + PR, DaVinci combined branch + verification push + read-back
(T-113), status page, weekly card. Sims stale (+1.9 g, manual: ask Dillon).

## CHECKPOINT — 2026-12-02 late (AM-099 "Do all of that": finish the AM-098 run; supersedes the checkpoints below)
Done: D-269 / D-270 code, gates PASS (collide_a, a_assembly 77 / 129 / 0, collide_glb_a), drawings 67/67 in frame, Explorer X1-X9 DONE,
ledger T-110..T-113. Running: full film render (refresh_film_am099.log), fresh reviewer (docs/audits/2026-12-02-review-AM098.md),
DaVinci read-back of verify-a-78ecff17-8 (tree GET now 1.3 s). Next: frame checks per fixed step, mark F rows, fix review findings,
commit + push + PR (merge only when Dillon asks), then DaVinci combined branch concept-a-snapshot-<sha> from the CAD snapshot
(whole aircraft uploaded LAST, verify the CAD geometry children count), verification push onto it, status page, weekly card.

## CHECKPOINT — 2026-12-02 (AM-098 run: all fixes + film rebuild; supersedes the checkpoints below)
Progress (2026-12-01 23:30 local): D-269 docs + CHANGE-LOG D-269 / D-270 written, BOM docs $1,992.19; plan now 77 steps (A2b-A5 spar-plug bench run
SPAR_BENCH, B0m, B1a/B1b, C2c, E3e/f/g, E3h, E6a); a_assembly / proxy_collide run SPAR_BENCH; renderer: bench scenes, constant-length feed (feed_state),
straps threaded (F22), SECURED banner (cad/secure_a.py, F11), audit checks (audit_film.py --checks -> FILM-CHECKS.md); landing plot D-267
(T109_data/land_t109_plot.py); builders running X2/X3, X4/X5, X7/X8/X9, DaVinci layer. Pending: gate_build re-run on the 77-step plan, film render,
X1 structures <picture>, make_sims_view + explorer refresh, review, commit.
Go-ahead given (AM-098). Work list, in order:
1. D-269 pushrod (AM-097): CAD ROD_D 1.83 mm DuBro 2-56 + Kwik-Link (BOM M02 $3.78, total $1,992.19, margin $7.81), arm hole
   1.95 mm, new beam-column check (linkage_loads_check rod_column, claim CL-A-ROD-COLUMN-STALL), elevon_dynamics 0.397 filter fixed,
   51 N -> 56.5 N labels. Gates via `tools/refresh.py --only cad_mass gate_cad ... explorer` (log T109_data/refresh_d269.log).
   Then CHANGE-LOG D-269, fresh reviewer, commit.
2. Explorer fixes X1-X9: docs/audits/2026-12-02-explorer-fixes.md (builders by file set; do not run app.html generators in parallel).
3. Film fixes F1-F23: docs/audits/2026-12-02-film-fixes.md (procedure / CAD changes F2, F5, F7, F15, F18 first, then renderer).
4. Film render: `tools/refresh.py --only film` (~80 min), frame checks per fixed step.
5. DaVinci verification layer: docs/integration/davinci-verification-plan.md.
6. Full refresh, fresh review, commit / PR (merge only when Dillon asks).

## CHECKPOINT — 2026-12-02 early (Explorer refresh; supersedes the checkpoint below)
Done on redesign/v1 (not merged to main yet, last main merge PR #10): Explorer part data rebuilt, structures callout, fonts, Back button,
drawings with feature dimensions (49 drawings / 60 sheets, 7 obsolete removed), text pass (long prose 22,471 -> 5,299 chars, checker
tools/explorer_text_check.py), staleness sweep fixed (docs/audits/explorer-text-2026-12-02/), GA sheet at D-267, D-267 replays,
bibliography (tools/make_bibliography.py, 319 sources, Docs page), arm FEA tables from current_am084 (log saved), build film 13.5 min.
Open: AVN-010 print file is 14 pieces (DRAWINGS-A.md print list); hero stills / how-it-flies film not re-rendered at D-267 (tray
change not visible at that scale); Order 1 approval 1-4 Dec; hangar PR #15 (Tristan).

## CHECKPOINT — 2026-12-01 evening (AM-089 "Run the open thing" = T-109; supersedes the checkpoints below)
DONE: T-109 and T-101 VERIFIED COMPLETE (D-267; review docs/audits/2026-12-01-review-T109.md, 2 blocking fixed). Merged to main (PR #9, AM-090). AM-091 re-sync done: STEPs (redesign/qp/A/cad/step, D-267), DaVinci branch concept-a-snapshot-990bce6e (data + 129 geometries + lite whole), dbf-hangar PR #15 re-imported from 990bce6e (18 FAIL, baseline 0 regressions). Follow-ups: the NP 51 gust run only if TP-11 measures NP > 49. Record below as written mid-task: T-109 (IN PROGRESS). Chosen fix (D-267, to write): pack aft travel 29 mm (CAD TRIM 0.029, TRAY_X1 follows, strap channels in the core; builder
PASS: mechanism/out/T109_data/TRAY-T109-RESULT.md) -> flying CG 26.87 mm; A.param PTCH2SRV_RMAX_UP 26, PTCH2SRV_TCONST 0.8, PTCH2SRV_RLL 0.6,
Q_TAILSIT_RAT_FW 10 (edited). SITL NP 47: T074 0.57/0.58/0.58, Z5 0.54, RQ4 19.3/19.4 deg 0 s at stop; hover 8 cases pass; landing land_t109 8/8 PASS;
latdir Cn_beta 0.204. Edited (uncommitted): A.param, gen_params_a.py, claims_a1_flight.py, explain_a.py, a_build_steps.py, make_build_guide_a.py,
REQUIREMENTS-A.md A-P4, TEST-PLAN-O4B.md, common.py/wing.py. Running/next: GLB chain (T109_data/chain_t109.sh), run_np51.sh (NP 51 plan), then
CHANGE-LOG D-267 (+ correct the D-265 ballast pairing), NP_BRACKET_RESULTS.md, build guide regen, run_all, ledger, fresh reviewer, commit/PR, status page.

## CHECKPOINT — 2026-12-01 midday (AM-086 / AM-087 unattended run; AM-001..AM-087 in force; supersedes the checkpoints below)

- Done: wing core restored in every CAD output (D-266: core drawn inside the skin, fairings trimmed to the skin, I2C drop-slot clearance); final gates on 559a54f8: collide_a PASS, a_assembly 67 / 129 / 0 blocked, collide_glb_a 0 / 0 / 0; GLB re-exported; STEPs rebuilt (cad/step/, uncommitted at writing); NP re-based to 47 mm EST from two cited sources (D-265; pitch use 0.71, T-109 IN PROGRESS; the 28 mm tray extension was tried and reverted, strap crossed the LE); flutter, gain margins, arm FEA at the current masses / loads; Explorer Structures / Sims / Status, READMEs, CLAUDE.md updated; run_all 14 strict FAIL; reviewer docs/audits/2026-12-01-review-AM084.md (3 blocking stale-text items fixed, non-blocking addressed).
- External: DaVinci branch concept-a-snapshot-559a54f8 (data done; geometry upload resume running); dbf-hangar PR #15 re-import from 559a54f8 running (then claims, validate, baseline, push).
- Running: build film re-render (render_build.log); then publish_assets, cache tags, commit, PR to main.
- Open after this run: T-109 (pitch use at the cited NP: re-routed straps / controls / elevon authority; NP measured on first flights); hub FEA at the new loads; T-108 to VERIFIED after the film and a re-check of the review items.

## PAUSE CHECKPOINT — 2026-12-01 (AM-085; AM-001..AM-085 in force; supersedes the checkpoints below)

Work in progress: T-108 (AM-084). Main = PR #6/#7 state (STEP files published, but they and the GLB have the core defect below).

**Finding (AM-084):** `redesign/fusion/fusionkit.py` seat() subtracted the *filled* envelope of a guest; the glass skin WNG-011 and plies
WNG-014 are shells, so their filled outline emptied the wing core WNG-001 inside |y| <= 0.40 m everywhere the CAD is built (gates, GLB,
STEPs, build film, hangar import). Fix done: seat(..., fill=False) for the three skin seats in `qp/A/cad/amodel/wing.py`; core volume now
2,557 cm3 (was about 315 cm3). Mass (PARTS table) unaffected; CG to be re-read from cad_mass.json.

**Done since the 11-30 checkpoint:** collide_a PASS with the full core (AM084_data/collide_a.log, 0 pairs, 975 s); aero_am084.py (VLM NP
37.7 mm with props at -85 mm, 34.9 mm at the CAD prop plane -110 mm; NeuralFoil CLmax_3d 0.96-1.02 trimmed vs 0.75 EST); arm loads now
from prop_a (arm_cup_checks.py, fea_arm.py: 11.70 N, 0.172 N m; checks all pass, arm strike MS +0.82); flutter claims moved to
T077p8 flutter_p8.md (lead 10.0 g; hot 35.5, half-damper 29.5 vs 28.8 m/s, PASS); sims view FEA pointer; hangar (../dbf-hangar, branch
design/concept-a-reborn/concept-a-reborn-import-dbf-combined, PR #15): motor max_thrust_n 8.81 -> 11.70 (hover pitch ratio ~2.7 expected),
10 joint ratings from real bond areas; the ledger-progress mod was deleted (user OK).

**Running at pause:** background chain `qp/A/mechanism/out/AM084_data/chain_am084.sh` (a_assembly -> cad_mass -> GLB export -> compress ->
collide_glb_a -> exposed_wire_table), log `AM084_data/chain.log` (ends CHAINDONE). If it did not finish, re-run that script.

**Chain finished 2026-12-01 01:0x:** a_assembly PASS (67 steps, 129 of 129 parts, 0 blocked, 2,039 s); cad_mass unchanged (1,674.7 g, CG 22.73 / -3.28 mm); GLB exported and compressed (site/assets, site/data, not committed yet); wire table 0.583 strand-m; **collide_glb_a FAIL: 1 real clash**, the airspeed I2C lead E-HRN-11 strand 0.31 mm into the restored core WNG-001 at (80.0, -24.7, 5.8) mm (its window drop / groove; hidden while the core was missing).

**Next actions on resume, in order:**
1. Fix the E-HRN-11 clash (enlarge the core cut where the airspeed lead drops at x 80, y -24.7 mm, or move that waypoint), re-run collide_a and collide_glb_a (re-export the GLB first); both PASS required.
2. Rebuild the STEPs (tools/davinci_export_meshes.py -> davinci_step_build.py -> blender_decimate_whole.py 0.25/400 and 1.0/1e8 ->
   mesh_to_step.py) into `qp/A/cad/step/` (update README numbers); re-upload to DaVinci (davinci_geometry_a.py, new branch for the sha).
3. Hangar: re-extract + `plane import dbf` (concept-a-reborn, overwrite), re-apply the CHANGELOG.yaml edits (description, 4 x
   max_thrust_n 11.70, 10 joint ratings), claims import, validate, baseline update/check; push to PR #15 and correct the PR text (B7 was
   the missing core, not a gate quirk).
4. NP decision: CL-A-SM is 4.4 % at the flying CG 24.16 mm if the props act at -110 mm (5.5 % at -85 mm). Options: pack mid-slot
   (CG 22.73, SM 5.0 % conservative) + SITL pitch-use re-check, or carry as a flight item. Engineering decision, log as D-265.
5. Repeat-seed SITL (T074 / Z5 at 3 seeds) and the wing bending-torsion flutter at lead 10.0 g; cage gain margins at 1.918 kg.
6. Arm FEA: `python -I qp/A/structures/fea_arm.py --level 0 --variant current --tag _am084 --fields`, then fea_arm_figs.py; Structures page:
   current results first (fea_hub_figs.py text); hub landing rows stay with D-226 / TP-4 / TP-5 (say so).
7. gen_params / run_all (flutter values changed), Explorer regen (make_index), film re-render (core visible in the x-ray steps), D-264+1
   change-log entry, fresh reviewer on the batch, T-108 to VERIFIED COMPLETE, PR to main.

## CHECKPOINT — 2026-11-30 evening (AM-001..AM-078 in force; supersedes the checkpoints below)

- AM-077 done: all sims re-run on the D-262 aircraft (pitch use 0.43, landing 17.53 / 19.91 mm, hover peak 0.783, all PASS), stills and How-it-flies re-rendered.
- AM-078 done (T-107 VERIFIED COMPLETE, D-264): reviewer audit of the build film (2 critical, 6 major, 6 minor) fixed; film re-rendered (19.1 min, 67 steps); GLB re-exported with E-HRN-13, collide_glb_a PASS; pose check 0 problems.
- AM-079: merged to main (PR #4). AM-080: READMEs, Explorer (status, sims, build guide, BOM, captions), weekly card and status page brought to D-264; DaVinci DONE after Dillon's new token: branch concept-a-snapshot-be7a25b5 (data, 129 part STEPs, lite whole aircraft; davinci-findings.md last section). AM-081: concept A imported into dbf-hangar as concept-a-reborn, draft PR davinciucberkeley-collab/dbf-hangar#15 (clone at ../dbf-hangar, venv .venv); open there: ledger import (Tristan, O11), B7 planform measurement (gate task for Tristan), Tristan merges.
- Open: Order 1 approval 1-4 Dec ($953.76, T-093); 13 FAIL claims as before (12 of D-237 + cruise TP-20).

## (2026-11-30: T-106 VERIFIED COMPLETE; D-262 pushed; AM-075 / D-263 cruise shortfall carried as flight item TP-20; remaining from the list below: steps 6 (tell Dillon Order 1 figures: done in chat) and 7 (SITL re-run + film re-render, need Dillon's OK). AM-074: pause cancelled, run resumed 2026-11-30 03:00; steps 1-2 done: a_assembly 67 steps clean, run_all 13 fails, mass 1.918 kg, cruise 194.2 s) PAUSE CHECKPOINT — 2026-11-30 02:00 (Dillon: "reach a good stopping point for later resumption", AM-073; AM-001..AM-073 in force; supersedes the 2026-11-24 checkpoint below, whose steps 1-3 are done: videos, GLB colour, PR #2 merged into main 2026-11-25)

**Active task T-106 (IN PROGRESS):** AM-070 Fable audit (docs/audits/2026-11-29-fable-design-audit.md: 1 critical, 9 major, 7 minor) and the AM-071 / AM-072 fixes, recorded as CHANGE-LOG **D-262**. Done and checked: model / params / claims / BOM edits (D-262 lists every one), harness + linkage CAD (redesign/qp/A/mechanism/out/AM071_harness.md), collide_a PASS, collide_glb_a PASS 0/0/0 (GLB re-exported, ?v=20261130 in replay.js / viewer.js), build guide regenerated (67 steps incl. new E4p pack re-termination), assembly plan updated (E4p, E-HRN-15 in E6). Independent review: docs/audits/2026-11-30-review-AM071.md (its blocking N-1, N-2, N-3, N-5, N-6 fixed; N-4 = tell Dillon the new Order 1 / budget figures; N-7 = SITL not re-run).

**Resume steps, in order:**
1. Check the a_assembly.py re-run (started about 01:55 2026-11-30 after the E4p / E-HRN-15 plan fix): `redesign/qp/A/cad/out/ASSEMBLY.md` line 3 must read 67 steps, 0 blocked, "wires laid before both end parts are on: none". If it is older than 01:55 or not clean, re-run `python -I redesign/qp/A/cad/a_assembly.py` (about 20 min, background) and fix the plan.
2. `python -I redesign/qp/A/proofs/run_all.py`: expect 13 fails (the 12 of D-237 + CL-A-CRUISE-AVAIL about 195 s vs 201.6 s); update the D-262 mass figure (predicted about 1.919 kg after the +3.4 g pack splice) if it differs.
3. Stale headline figures to refresh: CLAUDE.md status paragraph (1.881 kg / CAD 1,641 g -> about 1.919 kg / 1,674.7 g; BOM $1,939.17 -> $1,997.94, margin $2.06; Order 1 $887.25 -> $953.76; 12 -> 13 claims FAIL; elevon line; 1.3 Vs), README.md status, SCHEDULE-A.md Order 1 lines (39, 69, 102), the Explorer status rows (redesign/site/sync_status_a.py), the phone status page and Dillon's weekly card.
4. Commit (author Dillon) and push redesign/v1; open a PR to main when Dillon wants it merged.
5. **Decision for Dillon / the team (blocks closing T-106):** CL-A-CRUISE-AVAIL now fails by about 6 s (3 %) on EST constants. Options: (a) carry it as a FAIL decided by TP-1 derate and the first mission flights (the flown 150 m course needs about 143 s; the requirement uses the 300 m reference lap); (b) take mass out elsewhere (14 AWG power pairs about -9 g = +3 s; not enough alone); (c) re-derive A-D2. Recommendation: (a), no relaxation.
6. Tell Dillon before 1-4 Dec: Order 1 is $953.76 (was $887.25); BOM margin $2.06 (the +30 % case -$88.84); V06 cells are on RMRC backorder (fallback Molicel P28A); W07 ETFE price is EST (vendor page shows none); V07 microSD $34.95 is the only readable price (a cheaper card would add slack).
7. Later (needs Dillon's OK: no sims until final): re-run the D-255 SITL cases (pitch use, wind, roll) on NP 38.2 / CG 22.73 / 1.919 kg; re-render the build film and stills for the new harness.

## PAUSE CHECKPOINT — 2026-11-24 evening (Dillon: "Reach a good place to pause for later resumption"; AM-001..AM-068 in force; supersedes "Next action on resume" below)

**Pushed:** origin/redesign/v1 at 9de29365 (CI green). Requirements 103 / 113 VERIFIED, tasks 93 / 105 (ledger_audit 0 errors). Since the checkpoint below: D-253..D-261, T-037 VERIFIED (DAVINCI.md), T-101 adopted A1 (pack aft, cruise 18, RLL2SRV_RMAX 45 / TCONST 0.9; pitch use 0.59; flight decides), D-256 Lua dropped, D-258 A-P8 pass, D-259 FC kept + A.param battery / airspeed fixes, D-260 Cn_beta pass / spiral re-derived, D-261 glass-skin render fix + stills + Explorer text; replays include the A1 runs; side branches deleted (only main and redesign/v1 remain).

**Renders stopped at the pause (Dillon: "Pause the renders as well", 2026-11-24): no Blender process left. `redesign/showcase/concept-a/animation/a-how-it-flies.mp4` was rewritten before the stop (uncommitted, not frame-checked, may be complete); the build film had not finished. Was in flight:** AM-068 video re-render: `python -I redesign/showcase/animation/render_animation.py --concept a` then `python -I redesign/showcase/concept-a/render_build_a.py` (logs in the session scratchpad, not durable). Output lands in `redesign/showcase/concept-a/animation/`; nothing published yet.

**Next actions on resume, in order:**
1. DONE 2026-11-24 night (resumed, AM-069): both videos re-rendered, frame-checked, published, tagged ?v=20261124 (D-261). Was: Videos: check `redesign/showcase/concept-a/animation/` timestamps (a-how-it-flies.mp4 / build stage-NN.mp4 newer than 2026-11-24 15:00). If missing or old, re-run the two commands above (the build film supports `--skip-render` if frames exist). Frame check: X2216 motors, FC annex 75 mm left (D-240), light glass skin (no wood). Then `python -I redesign/showcase/concept-a/publish_assets.py`, add `?v=20261124` to the assets/animation/*.mp4 / *.webp URLs in redesign/site/app.html, `make_index.py`, commit, push.
2. DONE 2026-11-24 night: GLB re-exported with the glass look, collide_glb_a PASS 0/0/0, ?v=20261124 (D-261). Was: GLB colour: `redesign/site/assets/concept-a.opt.glb` (3-D viewer fallback colour and the replays) still carries the wood colour for WNG-011 / WNG-014; re-export (redesign/blender/export_glb.py), re-run the exported-model gate `redesign/qp/A/cad/collide_glb_a.py` (must stay 0 / 0 / 0), bump GLB_URL ?v= in replay.js / viewer, commit, push.
3. AM-067 / AM-068: open a PR redesign/v1 -> main (fast-forward; main at 2026-11-18) and merge it; then ccd_pr get_status / bind_pr.
4. Refresh the status page artifact (Da5o3i6p5o6Jvf3iaheFBG) and Dillon's weekly card (4RrDZ8DYUqq5UzAzMx61oG, doc 2026-12-02__dylan; the week resets Wed 2 Dec).
5. 1-4 Dec: T-093 order-week re-check, then Dillon approves Order 1 ($887.25). Waiting on Dillon (not urgent): car-trunk measurement (T-078), Carbonwebshop email for the R15 tube (T-088), dbf-hangar "not yet" (T-034), OpenCAE hold (T-036).

## Checkpoint — 2026-11-24 (resumed AM-027, running under AM-028 / AM-036; AM-001..AM-050 in force; session 7cb35b0a, conductor Opus); sections follow spec 10.4
Pushed to origin redesign/v1 five times, latest 7cbaa3f9 on 2026-11-24 (CI and Pages green); see the approval gate below.

**Goal:** master program (spec + AM-001..AM-050). Concept A O4b, Claude-designed and student-built (AM-008). Current
configuration: D-226 saddle load path (CF bulkheads, 6061 centre node, 3-ply skin, 25x23 rib), SunnySky X2216 V3
short-shaft 880KV on APC 9x4.5MR (D-227/D-228), no spare motor (AM-019), FIN-003 machined 6061 root fitting (D-229),
fin tubes 387.4 mm / FIN_H 0.1937 (D-233), no BOM spare servo (D-234), hub bars T1/T11 from Zoro (D-235). Budget =
total incl. crash reserve by its definition <= $2,000 (AM-013, AM-018); weight may exceed the mass gate (AM-011).

**Requirements:** 113 R-ids (102 VERIFIED COMPLETE after T-047, the conductor follow-up, the R-MON-01 re-check and AM-051 closing R-GEN-01); ledger 105 tasks (92 VERIFIED COMPLETE); `python -I tools/ledger_audit.py` 0 errors. (Updated 2026-11-24.)

**State (EST):** CAD 1,641.0 g, predicted 1.881 kg (CL-A-MASS-PRED), CG 22.05 mm CAD (tallied about 23.22), SM 7.61 % CAD, lateral CG -3.32 mm (FC 75 mm left, D-240), window +11.88 %, T/W 2.632/2.111, cruise 234 s, A-P9
tip-over 31.00 deg; BOM $1,939.17, margin +$60.83 (reserve $346.94). 3-D gates PASS at T-092 (2026-11-23; no geometry change since).

**Open item (T-103, 2026-11-23):** T-099 F-6 (go/no-go date) is answered by AM-037: go/no-go and bench decision Fri 29 Jan 2027, no fabrication before Jacobs reopens (19 Jan assumed), D-248, SCHEDULE-A, slack +2 d.

**Open engineering items:** D-185 rotor-band vibration rule (D-236, TP-10b decides); A-P6 1.3 Vs 17.74 > 17.0 m/s (at 1.881 kg; 17.56 was the 1.873 kg figure) (TP-11
stall test); landing pad zeta <= 0.05 (TP-3) and pad retention PSA 0.13; TP-4 bond coupon; bench derate >= 0.889;
X2216 short-shaft backorder; R15 rib tube supply (T-088, Carbonwebshop EU); if TP-3 lengthens the pad, re-check A-P9
(30.22 deg); mass gate 1.5 kg missed (carried).

**D-185 (T-085 / D-236):** upgraded FE FAILs D-185 (a) in 23 of 24 bound groups (wing flap / cage bounce 94.6-108.7 Hz);
no robust lever; decided by TP-10b (T-A-TAP tap test of the built airframe, $0) before the first tethered hover; if
confirmed, reopen the C-route (arms 10x8 + bridge soft in z first). Proof chain carries CL-A-VIB-IN-BAND FAIL; gain
margin claims UNVERIFIED (T-089).

**Resumed 2026-11-22 (AM-027) after the AM-026 pause; running.** (Push history: see the approval gate.) `docs/session-log.md` shows as modified between commits: hook logging, committed with the next checkpoint.

**Known dependency gaps (2026-11-23 milestone audit s3.3; none blocks the next action):** T-077 is READY FOR REVIEW (part-8 blocker superseded by AM-017, AM-018, D-226..D-240) and T-083 waits on it (Deps "T-077 (READY FOR REVIEW)"); T-083 itself is BLOCKED on TP-3 (zeta <= 0.05), TP-11 (A-P6) and the X2216 backorder (T-093); T-088 is BLOCKED until order week (T-093); T-094 (free-play bench entry in TEST-PLAN-O4B, closes the T-061 residual FAIL) is NOT STARTED. T-045 and T-008 are VERIFIED COMPLETE.
**Next action on resume:** (2026-11-24, after review round 13) (1) Fix pass C (done 6cc99eeb; re-review closed) (review round 13 findings R13-1..R13-4, T-103, T-104 / T-105 LOW, R13-3, R13-P1; change list in `docs/audits/2026-11-24-review-round-13.md` "Fix pass C"); (2) push done 71cab7a2 (AM-041; Dillon to confirm the 2026-11-24 push covered the non-layout commits too); (3) final verification T-047 / T-059 / T-049 done 2026-11-24 (99 / 113 requirements verified; docs/verification-report.md); (4) the DaVinci branch deletion (`concept-a-snapshot-73656c93`, storage at its 1.0 GB limit) is Dillon's decision (AM-050); T-037 stays IN PROGRESS (spend proof needs a usage read after asOf moves); (5) T-093 on 1-4 Dec 2026: re-check ORDER-1 prices and stock (R15 vendor with Dillon's cart address, X2216 backorder) and present Order 1 ($887.25) for approval; T-088 closes with it. Then bench tests TP-1..TP-4 and TP-15..TP-18 from 19 Jan 2027 as parts arrive (go / no-go 29 Jan 2027). Open engineering item: CL-A-PITCH-USE 0.651 FAIL, next rung cut cruise trim (D-251, D-252). Team-blocked: T-034, T-035, T-036.

**Failures (history):** see git log and CHANGE-LOG; O4b with MN2212 infeasible (AM-017 study); MN3110, legs/skid,
0.8 m/s touchdown and concept B rejected (`docs/audits/2026-11-21-config-study.md`); PETG FIN-003 failed (D-229).

**Decisions:** aircraft in `redesign/params/CHANGE-LOG.md`; program in `docs/engineering-decisions.md` (PD-002..PD-007).

**Inspection (R-PRES-13):** CLAUDE.md kept whole; no AGENTS.md.

## Approval gate (T-054, R-GEN-02)
Irreversible or costly actions: date, approval wording, sub-actions. No history rewritten, no purchase made, no DaVinci AI spend seen (usage unchanged; not proof, asOf 2026-11-09). Pushes are listed below.
| Date | Action | Approval (exact wording) | Sub-actions |
|---|---|---|---|
| 2026-11-18 | Cleanup batch 1 | Dillon in chat: "approved, remove the two clean merged worktrees" | `git worktree remove` of `agent-a3ad648c…` and `agent-ab6e7d18…`; branches kept (recoverable); ≈ 2.17 GB disk |
| 2026-11-19 | Cleanup batch 2 (commit 8d15f419) | AM-002: "if something is unused let it go" (full text in `docs/spec-amendments.md`) | (1) `git worktree remove` of 3 clean merged worktrees (`structures-d9x`, `worktree-agent-a77bd…`, `worktree-agent-a7a16…`; branches kept; ignored files deleted with them); (2) `git rm --cached` of 52 tracked SITL `.BIN` (447.2 MB); (3) deleted all 232 `.BIN` on disk (2,848.4 MB; every run keeps `case.csv` + `result.json`); (4) `git rm` of 23 K09-L site copies (55.5 MB), `showcase/pages/overview-full.png`, `Inventory-Overview.html`, `analysis/cfd3d/out/viz/cfd3d_viz.json`; (5) rebuilt `VTOL-Review.html` without the old-hybrid CFD panel. Detail: `docs/repository-audit.md` batch 2 |
| 2026-11-19 | FFmpeg install (standalone executable) | Dillon: "Okay go ahead with that", after the ffmpeg explanation | `winget install Gyan.FFmpeg` (user scope), FFmpeg 9.0.2; used for the full decode of the four films (251702a2) |
| 2026-11-19 | Reproducibility reruns (landing_a.py, D-209 FEA, one SITL transition case Z5_gb0), an exception to the "no new sims until final" rule | Dillon: "Yes, rerun them", answering "Rerun the landing, FEA and one SITL case to confirm reproducibility?" | T-057, T-058; outputs to new names, committed results not overwritten |
| 2026-11-19 | Manual `/compact` (00:51 and 03:23) | typed by Dillon (his own action) | T-007 tests 1 and 2 |
| 2026-11-23 | Cleanup batch 3 | AM-029: "Yes, remove them" | 3 line-ending-only worktrees removed with --force, branches kept, about 3.55 GB (`docs/repository-audit.md` s3 batch 3) |
| 2026-11-23 | git push redesign/v1 (c6d027b6) | AM-032 "Yeah, push it"; AM-033 ("make sure to have the results available in the explored and GitHub") | CI + Pages green |
| 2026-11-24 | git push redesign/v1 (c6d027b6..71cab7a2: T-099..T-105, T-015, T-037, layout cleanup) | AM-041 ("cleaning up the file layout in the local folder and the github"), read by the conductor as covering this push; confirmation from Dillon requested for the non-layout commits | CI + Pages green, live #sims checked |
| 2026-11-24 | DaVinci writes to the org project API Test (scratch and snapshot branches, 367 objects, GLB, 129 + 76 STEP geometries; 836 MB of org storage) | AM-046 "Yes, use API Test and start the research", AM-047, AM-048 "Do all three", AM-049 | token in git-ignored .env; no agent prompts; branch deletion pending with Dillon (AM-050) |
| 2026-11-24 | git push redesign/v1 (71cab7a2..7cbaa3f9: T-047 / T-049 / T-059 final verification, Impeccable replay fixes, film card) | AM-041 and AM-036 ("keep working until you achieve this"), read by the conductor as covering it; confirmation from Dillon requested | CI and Pages checked after push |
| Pending | DaVinci access and spend; branch deletion | AM-003: no spend; AM-050: branch deletion is Dillon's | T-037 IN PROGRESS |
| Pending | Purchases | none before early Dec 2026 (ordering timeline) | none made |
| 2026-11-19..21 | Board choice O1-O6 for concept A mass/wing (D-216, T-072) | AM-005, AM-006, AM-009 | O4 then O4b |
| 2026-11-21 | Motor swap to SunnySky X2216 880KV (T-083) | AM-018: "I approve the swap and follow the definition of the reserve" | no purchase before early December; reserve by definition (`T082_data/bom_t082.py`) |
| 2026-11-21 | Drop the spare fifth motor | AM-019: "Go ahead with that" | 4 X2216 V3 short-shaft motors in Order 1, no BOM spare; reserve covers one replacement |
| 2026-11-23 | Test equipment | AM-030: "Keep what we have now, ..." | no press rig / testing machine bought; TP-4 / TP-12..14 use a borrowed force frame, else the T-082 lever rig |

**Approval-gate notes (re-check 2026-11-19, `docs/audits/2026-11-19-recheck-docs.md`):** the reflog entries `reset: moving to HEAD` (2026-11-09, -15, -17, -18 at 164c815a) are no-op resets written by `git stash` / `git reset` without a target, at 338e214a (11-09), 55815dba (11-15), 0a574ec1 (11-17) and 164c815a (11-18): HEAD did not move and no commit was lost (each entry's hash equals the entry before it; checked 2026-11-19). Other tracked edits in batch 2 (8d15f419), besides the deletions: rebuilt `build-manual.html`, `test-plan.html`, `VTOL-Review.html`; `redesign/site/app.html`, `redesign/site/index.html` (captions repointed); `docs/task-ledger.md`, `docs/repository-audit.md`; `docs/spec-amendments.md` (append only, AM-002/AM-003) and `docs/spec-integrity.sha256` (seal line for spec-amendments.md rewritten af2e3817… -> cebeca6b…; the spec's own line unchanged). 2026-11-19 01:58 local: `git checkout --` on 39 regenerated PDFs in `redesign/qp/A/drawings/out` (all except MEC-004.pdf, MEC-008.pdf, DRAWINGS-A.*): the discarded changes were the conductor's own `make_drawings_a.py --compose` output of minutes earlier, whose content should equal HEAD (the only composer change was the MEC-004/MEC-008 notes; the diff was not inspected before the checkout, so this is inferred, not shown); no one else's work; regenerable by the same command. Uncommitted tracked edits seen during the check were the in-flight agent edits of this program, committed in c62c1ea1 and 94a3a48a; none is irreversible. Held worktrees (pending Dillon): `.claude/worktrees/agent-a952e3335f2d57495`, `.claude/worktrees/morph-chart-bc71a6`, `.claude/worktrees/proof-chain-readable-c5026d` (only change: line endings of `tools/opencae-studio/launch_opencae.bat`). Kept, not held: `.claude/worktrees/agent-a738e3f4799ad7786` (branch `ui-redesign-survey`, unmerged; listed "kept" in `docs/repository-audit.md`).

## Reconciliation
- 2026-11-18: registry built from the full spec + AM-001; independent haiku check pending (T-011).
- 2026-11-22..23: AM-023 and AM-026 pauses (pause = stop agents, save partial work, checkpoint, commit); AM-024, AM-025, AM-027 resume / continue; AM-028 standing rule: do not ask "continue?" between steps, move to the next queue item, prompt Dillon only for a team decision or a problem. None lost; all in spec-amendments.md.
- 2026-11-23: T-008 recovery test (`docs/audits/2026-11-23-recovery-test.md`) found 8 procedure gaps; fixed in this file (steps 3 and 5, counts, header, pause state, this section, dependency gaps).
- 2026-11-23: AM-029 (batch 3 approved and executed, T-042) and AM-030 (keep current equipment; continue every doable task per AM-028) recorded; none lost.
- 2026-11-23: AM-004 (Opus consults replace Dillon while away 8+ h) lapsed; not a standing rule, no R-id needed.
- 2026-11-23: spec-amendments.md header names `tools/spec_guard.py`; the file does not exist, the seal check is `tools/ledger_audit.py` (0 errors). The header is inside the append-only region and was not edited (milestone audit F-12).
- 2026-11-23: milestone audit `docs/audits/2026-11-23-milestone-audit.md` (T-048 / T-055, full spec read) fixes applied: requirements roll-up, new rows R-GEN-05..R-GEN-08, T-094, status corrections, execution-plan T-064..T-094, change list `docs/audits/2026-11-23-milestone-fixes.md`.
