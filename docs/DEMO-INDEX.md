# Demo index: concept A (O4b) for the advisors, 2026-12-04

One page. Visual first. Labels: EST = estimate; "not done" = not done. Nothing is built or flown: no physical test has been run, no claim is VERIFIED (0 of 113).
Project status in one line: 0 proof claims FAIL; the thin margins are mass (1.934 kg predicted, the old 1.47 kg gate retired by D-273), BOM $1,997.65 of $2,000 (margin $2.35), and a 1.3 % vibration margin on estimated pad properties (`docs/audits/2026-12-04-engineering-audit.md`).
Reusable clips, GIFs and stills: `redesign/showcase/concept-a/highlights/README.md` (each labelled ILLUSTRATIVE ANIMATION or VALIDATED RESULT).

## 1. Design evolution
- **Achieved.** 43 concepts screened on a morphological chart; four sized to the same depth (QP-1); K09-L (2.6 kg flying wing, dropped on cost) replaced by concept A, a scaled quad tailsitter, then re-sat as O4b.
- **Why it matters.** Shows the choice was made on numbers (margin +$501 for A against +$117 for the quadplane at QP-1), not taste.
- **Evidence.** `redesign/review/QP-1/BOARD.md`; `redesign/site/data/concepts.js` (43 concepts); Explorer Decision page; `redesign/README-K09L.md`.
- **Best visual.** `redesign/showcase/pages/morph-chart.png`; K09-L film `redesign/showcase/animation/k09l-how-it-flies.mp4`.
- **Status.** Documents exist. No single film or sheet shows the evolution from K09-L to O4b; later iterations (D-217, D-219, D-267, D-272) have no visuals. Gap listed in `docs/video/FILM-FINAL-CUT-PLAN.md`.

## 2. Current configuration
- **Achieved.** A 0.90 m wing quad tailsitter: four X2216 880KV motors, 9x4.5 props, 4S 2,800 mAh pack, Kakute H743-Wing FC; 134 CAD parts, 3-D gates pass (collide_a 623 bodies, 77 assembly steps, 0 blocked, as read in the audit; not re-run today).
- **Why it matters.** The CAD is the single source for mass, CG, drawings, STEP and the build film.
- **Evidence.** `redesign/qp/A/cad/out/REPORT.md`, `ASSEMBLY.md`; `redesign/qp/A/params-A.json`; `redesign/qp/A/REQUIREMENTS-A.md`.
- **Best visual.** `redesign/showcase/concept-a/highlights/s01-hero-iso.webp`, `h01-configuration-hover-takeoff.mp4`.
- **Status.** Design only. Mass 1.934 kg EST; flying CG 27.76 mm at the aft stop (EST). Several documents still show older figures (1.920 / 1.918 kg, CG 26.87 mm): audit finding, partly fixed, not re-checked here.

## 3. Native DaVinci design
- **Achieved.** Concept A is in DaVinci project "Concept A" as STEP upload (whole aircraft and per-part), with parts, attributes, requirements and live equations created through the API.
- **Why it matters.** Puts the design into the team's shared tool.
- **Evidence.** `docs/integration/davinci-native-rebuild.md`; `davinci-capability-index.md`; `davinci-mapping.md`.
- **Best visual.** None in the repo for this topic (DaVinci web view not captured here).
- **Status.** **Native geometry does NOT compile yet.** A probe with 40 sketch-plane spellings was refused; no native solid exists, so no volume was measured. What works is STEP import (faceted). Phase 2 (parametric link, part set) not run.

## 4. Automated regeneration
- **Achieved.** `tools/refresh.py` rebuilds every output from the design, now dependency-aware; `tools/cad_fingerprint.py` classifies a change. Colour change: predicted 213 min before, 120 min now (film 108 min of it). 33 unit tests pass (5 consecutive runs).
- **Why it matters.** A design change cannot leave the drawings, proofs, guide or site silently out of date.
- **Evidence.** `docs/audits/2026-12-04-regen-profile.md` section "T-125 benchmark"; `tools/test_refresh.py`. `refresh.py --check` today: 4 stale (ga_sheet, status, bibliography, explorer), step current.
- **Best visual.** None (text tables). Could use the before / after table.
- **Status.** Times are PREDICTED, not run. `--jobs 2` not run on real targets. Not done: incremental film (Part C). A gap: the fingerprint does not see build-guide text corrections, so the film is not flagged stale after them.

## 5. Engineering simulations
- **Achieved.** Stored runs for landing (10 cases), SITL flight (Z5 and a hard case), 3-D linkage poses, hub and arm FEA; a D-272 round exists.
- **Why it matters.** Gives the limits the first flights will be compared against.
- **Evidence.** Explorer Simulations and Structures pages; `redesign/site/assets/sims3d/manifest.json`; `redesign/qp/A/mechanism/out/D272_sims/REPORT.md`; `docs/analysis-records.md`.
- **Best visual.** `redesign/showcase/concept-a/highlights/s10-landing-d267-1918kg.png`, `s11-sitl-Z5-1881kg.png`, `h10-sitl-takeoff-climb-T097Z5-stored-run.mp4`.
- **Status.** Simulation only, plant aero is EST. Several stills are at older masses (1.881 / 1.918 kg). The vibration check was run with the pack at the forward stop, while flight is allowed only at the aft stop: **critical finding C1, open**.

## 6. Requirements validation
- **Achieved.** 23 requirements, 113 claims, 93 calculations, 230 parameters in one traceable graph; `run_all` fails 0 and every stored number recomputes; ledger audit 0 errors.
- **Why it matters.** Each number can be followed back to a source or a formula.
- **Evidence.** `redesign/qp/A/proofs/out/graph.json`, `READABLE.md`; Explorer Proofs page; `docs/audits/2026-12-04-engineering-audit.md`.
- **Best visual.** Explorer Proofs graph (`redesign/site/proofs/`); `redesign/showcase/pages/` has older page captures.
- **Status.** 80 claims UNVERIFIED, 29 CHECKED, 4 PROPOSED, 0 VERIFIED. 0 FAIL. Two critical findings in the audit of 2026-12-04: C2 (build-guide tube stock) is **fixed** (T-123b, check script passes); C1 (vibration at the flying pack position) is **open**. Nine major findings, most on stale text; their status not re-checked here.

## 7. Assembly and manufacturing
- **Achieved.** 77 gated build steps in 10 stages, a 16-minute build film, a written guide, drawings and a manufacturing strategy (full aircraft, a tethered-hover MVP at $1,133.10, a second airframe, crash costs).
- **Why it matters.** Students can build it from the guide; every step is checked against the 3-D model.
- **Evidence.** `redesign/qp/A/BUILD-GUIDE-A.md`; `redesign/qp/A/MANUFACTURING-STRATEGY.md`; `redesign/showcase/concept-a/animation/a-build.mp4`; `redesign/qp/A/cad/out/ASSEMBLY.md`.
- **Best visual.** `redesign/showcase/concept-a/highlights/h03-arm-tube-pins-into-hub.mp4`, `h05-wiring-through-conduit-raceway.mp4`, `s03-exploded.webp`.
- **Status.** Audit verdict: not manufacturing-ready (C1 open; documentation items). Film audit F1-F24: 22 done, F16 and F20 PARTIAL. Film was rendered before today's guide corrections and shows a few stale part strings. No fabrication before the Jacobs shop reopens; go / no-go 2027-01-29.

## 8. BOM and budget
- **Achieved.** 57 priced lines: goods $1,416.24, tax $145.16, shipping EST $82.78, FAA $5, crash reserve $348.47; total $1,997.65, margin $2.35 of $2,000.
- **Why it matters.** The hard $2,000 constraint is met on paper, including a crash reserve.
- **Evidence.** `redesign/qp/A/BOM-A.csv`, `bom_a.py`, `ORDER-1.csv`, `redesign/qp/A/out/mfg_strategy.json`.
- **Best visual.** Explorer BOM page.
- **Status.** Thin: 18 of 57 lines (20 % of goods, $288.62) are unverified prices or EST; at +30 % on those the total is $2,110.14 (margin -$110.14); the audit's G7 rule FAILS. Nothing is bought; Order 1 awaits approval.

## 9. DBF Hangar integration
- **Achieved.** PR #15 (design `concept-a-reborn`: 129 components, 111 claims) merged 2026-12-01 (merge commit 9fa7147, content from DBF-Combined 990bce6e). A migration matrix and 8 questions for the owner exist.
- **Why it matters.** One shared studio for the team instead of a competing interface.
- **Evidence.** `docs/audits/2026-12-04-hangar-migration.md`; `docs/integration/team-handoffs.md`; `docs/integration/davinci-step-parts.csv`.
- **Best visual.** None captured of the Hangar viewer here (not checked).
- **Status.** **Re-import pending**: the Hangar copy is behind by D-272 / D-273. Ledger import, viewer pages for media and replays, and a cost column need the owner. The Hangar validate showed 18 FAIL / 186 WARN at import, including a hub landing factor of 0.37 that disagrees with the team's margin; not resolved.
