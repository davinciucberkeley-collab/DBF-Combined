# Demo index: concept A (O4b) for the advisors, 2026-12-04, brought to the D-274 state 2026-12-05

One page. Visual first. Labels: EST = estimate; "not done" = not done. Nothing is built or flown: no physical test has been run, no claim is VERIFIED (0 of 114; `redesign/qp/A/proofs/out/graph.json`, count 2026-12-21).
Project status in one line (D-280, 2026-12-06; the 0.95 m span change D-278 superseded the 2026-12-05 figures): mass 1.979 kg predicted EST (the old 1.47 kg gate retired by D-273; D-275); BOM $1,991.56 of $2,000, margin $8.44 (`python -I redesign/qp/A/bom_a.py`, run 2026-12-05); proof chain: 0 claims fail at the predicted mass (run_all 2026-12-06; stall and cruise figures re-run 2026-12-09 after D-286): CL-A-STALL-PRED 1.3 Vs 17.95 vs 18 m/s (thin), CL-A-LANDING-STROKE 20.35 vs 22 mm (D279_sims; elevon pitch use 0.51 of 0.60, D280_sims); the sims are current at 1.9625 kg / flying CG 27.53 mm and the SITL runner does not load INS_HNTCH_*, so that notch is covered by the gain-margin model only; FC vibration worst case 25.11 vs 30 m/s2 over the narrowed bench band 29.3-32.5 Hz with silicone 30A pads, a fixed gyro notch and a roll D filter, gain margin 2.03 vs 2.0 (thin; both re-run on the 0.95 m wing with the current motor mass, T-145D, `redesign/qp/A/mechanism/out/T145_report.md`; pad values are EST, TP-10b step 7b decides). Pad properties are estimates, so the vibration margin is thin. The earlier lines (0 claims FAIL at the audit of 2026-12-04; vibration 66.3 vs 30 m/s2 at the flying pack stop, T-123a; 29.79 vs 30 m/s2 and gain margin 2.06 at D-274 before T-135) are history; the audit is `docs/audits/2026-12-04-engineering-audit.md`.
Reusable clips, GIFs and stills: `redesign/showcase/concept-a/highlights/README.md` (each labelled ILLUSTRATIVE ANIMATION or VALIDATED RESULT).

## 1. Design evolution
- **Achieved.** 43 concepts screened on a morphological chart; four sized to the same depth (QP-1); K09-L (2.6 kg flying wing, dropped on cost) replaced by concept A, a scaled quad tailsitter, then re-sat as O4b.
- **Why it matters.** Shows the choice was made on numbers (margin +$501 for A against +$117 for the quadplane at QP-1), not taste.
- **Evidence.** `redesign/review/QP-1/BOARD.md`; `redesign/site/data/concepts.js` (43 concepts); Explorer Decision page; `redesign/README-K09L.md`.
- **Best visual.** `redesign/showcase/pages/morph-chart.png`; K09-L film `redesign/showcase/animation/k09l-how-it-flies.mp4`.
- **Status.** Documents exist. No single film or sheet shows the evolution from K09-L to O4b; later iterations (D-217, D-219, D-267, D-272) have no visuals. Gap listed in `docs/video/FILM-FINAL-CUT-PLAN.md`.

## 2. Current configuration
- **Achieved.** A 0.95 m wing quad tailsitter: four X2216 880KV motors, 9x4.5 props, 4S 2,800 mAh pack, Kakute H743-Wing FC; 137 CAD parts, 3-D gates pass (77 assembly steps, 0 blocked, 0 open wire ends, 2026-12-06 on the D-279 CAD).
- **Why it matters.** The CAD is the single source for mass, CG, drawings, STEP and the build film.
- **Evidence.** `redesign/qp/A/cad/out/REPORT.md`, `ASSEMBLY.md`; `redesign/qp/A/params-A.json`; `redesign/qp/A/REQUIREMENTS-A.md`.
- **Best visual.** `redesign/showcase/concept-a/highlights/s01-hero-iso.webp`, `h01-configuration-hover-takeoff.mp4`.
- **Status.** Design only. Mass 1.979 kg EST; flying CG 27.53 mm at the aft stop (EST). Several documents still show older figures (1.934 / 1.920 / 1.918 kg, CG 27.76 mm): audit finding, partly fixed, not re-checked here.

## 3. Native DaVinci design
- **Achieved.** Concept A is in DaVinci project "Concept A" as STEP upload (whole aircraft and per-part), with parts, attributes, requirements and live equations created through the API.
- **Why it matters.** Puts the design into the team's shared tool.
- **Evidence.** `docs/integration/davinci-native-rebuild.md`; `davinci-capability-index.md`; `davinci-mapping.md`.
- **Best visual.** No visual yet (rechecked 2026-12-21, T-267: nothing under redesign/site/assets, redesign/showcase, highlights, the mechanism `*_data` folders or docs/audits shows the DaVinci project). The repo holds only JSON probe outputs (`docs/integration/davinci-probe-2026-11-23.json`, `davinci-native-probe.json`), no image. The one asset to make is a screenshot of the DaVinci project page showing the uploaded STEP and part list; it is not made now because it needs a logged-in browser session and nothing may be captured while the refresh and gates are running.
- **Status.** **Native geometry does NOT compile yet.** A probe with 40 sketch-plane spellings was refused; no native solid exists, so no volume was measured. What works is STEP import (faceted). Phase 2 (parametric link, part set) not run.

## 4. Automated regeneration
- **Achieved.** `tools/refresh.py` rebuilds every output from the design, now dependency-aware; `tools/cad_fingerprint.py` classifies a change. Colour change: predicted 213 min before, 120 min now (film 108 min of it). 33 unit tests pass (5 consecutive runs).
- **Why it matters.** A design change cannot leave the drawings, proofs, guide or site silently out of date.
- **Evidence.** `docs/audits/2026-12-04-regen-profile.md` section "T-125 benchmark"; `tools/test_refresh.py`. `python -I tools/refresh.py --check` on 2026-12-21 after the rebuild of status, bibliography and explorer: 0 stale of 21 targets (before it: 3 stale, status / bibliography / explorer; `redesign/qp/A/mechanism/out/T112_data/refresh_check_before.txt`, `refresh_check_after.txt`; T-267).
- **Best visual.** No visual yet (rechecked 2026-12-21, T-267: no picture of the refresh run or its timings exists). Closest: the text before / after table in `docs/audits/2026-12-04-regen-profile.md`, section "Before / after, four changes" (line 181). The one asset to make is a bar chart of predicted re-run minutes per change kind from that table; it is not made now because the times are PREDICTED, not run, so a chart would present estimates as measurements.
- **Status.** Times are PREDICTED, not run. `--jobs 2` not run on real targets. Not done: incremental film (Part C). A gap: the fingerprint does not see build-guide text corrections, so the film is not flagged stale after them.

## 5. Engineering simulations
- **Achieved.** Stored runs for landing (10 cases), SITL flight (Z5 and a hard case), 3-D linkage poses, hub and arm FEA; a D-272 round exists.
- **Why it matters.** Gives the limits the first flights will be compared against.
- **Evidence.** Explorer Simulations and Structures pages; `redesign/site/assets/sims3d/manifest.json`; `redesign/qp/A/mechanism/out/D272_sims/REPORT.md`; `docs/analysis-records.md`.
- **Best visual.** `redesign/showcase/concept-a/highlights/s10-landing-d267-1918kg.png`, `s11-sitl-Z5-1881kg.png`, `h10-sitl-takeoff-climb-T097Z5-stored-run.mp4`.
- **Status.** Simulation only, plant aero is EST. Several stills are at older masses (1.881 / 1.918 kg). Critical finding C1 (vibration at the flying pack position, 66.3 vs 30 m/s2, T-123a) was addressed by T-133 / D-274 on 2026-12-05 (29.79 vs 30 m/s2, gain margin 2.06 at that date); after T-135 the worst case is 25.26 vs 30 m/s2 over the narrowed bench band 29.3-32.5 Hz, gain margin 2.03 vs 2.0 (`redesign/qp/A/mechanism/out/T135_report.md`); the margin is thin and rests on estimated pad properties. The landing-stroke and SITL records are stale at the new mass / CG and await a sim re-run.

## 6. Requirements validation
- **Achieved.** 23 requirements, 114 claims, 94 calculations, 230 parameters (graph.json node counts, 2026-12-21) in one traceable graph; `run_all` fails 0 and every stored number recomputes; ledger audit 0 errors.
- **Why it matters.** Each number can be followed back to a source or a formula.
- **Evidence.** `redesign/qp/A/proofs/out/graph.json`, `READABLE.md`; Explorer Proofs page; `docs/audits/2026-12-04-engineering-audit.md`.
- **Best visual.** Explorer Proofs graph (`redesign/site/proofs/`); `redesign/showcase/pages/` has older page captures.
- **Status.** 81 claims UNVERIFIED, 29 CHECKED, 4 PROPOSED, 0 VERIFIED (graph.json, built 2026-12-11 05:56 UTC, read 2026-12-21). 0 FAIL. Two critical findings in the audit of 2026-12-04: C2 (build-guide tube stock) is **fixed** (T-123b, check script passes); C1 (vibration at the flying pack position) was **addressed on 2026-12-05** by T-133 (D-274, see section 5), pending the independent re-check and the refresh. Nine major findings, most on stale text; their status not re-checked here.

## 7. Assembly and manufacturing
- **Achieved.** 77 gated build steps in 10 stages, a 16-minute build film, a written guide, drawings and a manufacturing strategy (full aircraft, a tethered-hover MVP at $1,133.10, a second airframe, crash costs).
- **Why it matters.** Students can build it from the guide; every step is checked against the 3-D model.
- **Evidence.** `redesign/qp/A/BUILD-GUIDE-A.md`; `redesign/qp/A/MANUFACTURING-STRATEGY.md`; `redesign/showcase/concept-a/animation/a-build.mp4`; `redesign/qp/A/cad/out/ASSEMBLY.md`.
- **Best visual.** `redesign/showcase/concept-a/highlights/h03-arm-tube-pins-into-hub.mp4`, `h05-wiring-through-conduit-raceway.mp4`, `s03-exploded.webp` (clips are D-272 renders; h06 shows the D-272 Sorbothane mount, not the D-274 silicone pads).
- **Status.** Audit verdict of 2026-12-04: not manufacturing-ready (C1 then open, now addressed by T-133; documentation items). Film audit F1-F24: 22 done, F16 and F20 PARTIAL. **The film and its clips show the pre-D-274 design**: rendered at D-272 (2026-12-03), they still show Sorbothane FC pads and a few stale part strings; the film is not re-rendered until Dillon says go. No fabrication before the Jacobs shop reopens; go / no-go 2027-01-29.

## 8. BOM and budget
- **Achieved.** 58 priced lines: goods $1,418.83, spend $1,643.09 (goods, tax $145.43, shipping EST $73.83, FAA $5), crash reserve $348.47; total $1,991.56, margin $8.44 of $2,000 (values: `redesign/qp/A/out/mfg_strategy.json` and `python -I redesign/qp/A/bom_a.py`, run 2026-12-05; `redesign/qp/A/MANUFACTURING-STRATEGY.md` section (a)). Replaces $1,411.45 / $1,983.42 / $16.58 of the earlier 2026-12-05 version (before line S2, T-135) and $1,416.24 / $1,997.65 / $2.35 of the 2026-12-04 version.
- **Why it matters.** The hard $2,000 constraint is met on paper, including a crash reserve.
- **Evidence.** `redesign/qp/A/BOM-A.csv`, `bom_a.py`, `ORDER-1.csv` (stale: lists V07 at the pre-D-272 price), `redesign/qp/A/out/mfg_strategy.json`.
- **Best visual.** Explorer BOM page.
- **Status.** Thin: 19 of 58 lines (21 % of goods, $291.21) are unverified prices or EST; at +30 % on those the total is $2,104.91 (margin -$104.91); the G7 rule FAILS (`bom_a.py`, 2026-12-05). One aircraft leaves $356.91 of the $2,000 as crash reserve (rule value $348.47 plus the $8.44 margin); two airframes do not fit (`MANUFACTURING-STRATEGY.md` section (i)). Order 1 is $930.71 with tax and shipping at BOM prices (`MANUFACTURING-STRATEGY.md` section (h)), awaiting approval (T-093). Nothing is bought.

## 9. DBF Hangar integration
- **Achieved.** PR #15 (design `concept-a-reborn`: 129 components, 111 claims) is merged on hangar main (merge commit 9fa7147), carrying the DBF-Combined be7a25b5 import; Tristan then re-imported 559a54f8 on main (47064c4, T178). Our 990bce6e re-import (2f30072) is only on an unmerged branch (read-only git in `../dbf-hangar`, 2026-12-05; details in `docs/audits/2026-12-04-hangar-migration.md`). A migration matrix and 8 questions for the owner exist.
- **Why it matters.** One shared studio for the team instead of a competing interface.
- **Evidence.** `docs/audits/2026-12-04-hangar-migration.md`; `docs/integration/team-handoffs.md`; `docs/integration/davinci-step-parts.csv`.
- **Best visual.** No visual yet (rechecked 2026-12-21, T-267). The only Hangar viewer picture in the repo, `redesign/site/reel/img/hangar-site-dark.webp`, shows the Cessna 172 example design, not concept A, so it does not show this topic. The one asset to make is a screenshot of the Hangar viewer (Designs mode) on `concept-a-reborn`; it is not made now because the design in Hangar is stale and the re-import is pending the 3-D gates.
- **Status.** **Re-import pending**: the Hangar copy is behind by D-272 to D-274. A local re-import attempt on 2026-12-05 failed on non-manifold motor cups (`docs/audits/2026-12-05-hangar-reimport.md`); fixed at source as T-134, retry pending the gates. Ledger import, viewer pages for media and replays, and a cost column need the owner. The Hangar validate showed 18 FAIL / 186 WARN at import, including a hub landing factor of 0.37 that disagrees with the team's margin; not resolved.
