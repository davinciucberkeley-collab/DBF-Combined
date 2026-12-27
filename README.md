# DBF-Combined: quad-tailsitter VTOL, concept A (UC Berkeley MEng capstone)

<h2 align="center">
  <a href="https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/">&#9654; Open the Concept A Explorer in your browser</a>
</h2>
<p align="center">
  3-D aircraft, build guide and films, hub stress map, BOM and status. Nothing to download or install.<br>
  <a href="https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/">davinciucberkeley-collab.github.io/DBF-Combined/redesign/site</a>
  &middot; <a href="https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/#structures">Hub stress map (earlier printed hub, record)</a>
  &middot; <a href="https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/#build">Build guide</a>
</p>

> **Current design (2026-12-25, D-310): concept A, a scaled quad tailsitter (O4b).** K09-L, described below, could not be built new within $2,000 and is kept as the record.
> 0.95 m wing, 4 x SunnySky X2216 V3 880KV motors on APC 9x4.5MR props, 4S 2,800 mAh pack, Kakute H743-Wing flight controller on silicone pads, glass wing skin.
> **1.981 kg predicted (`EST`, CAD basic 1,716.2 g)** against a flying limit of 2.02 kg flown in the simulator, on a fresh pack (D-297); over 1.99 kg no level flight before the airspeed sensor is calibrated, then still air only until TP-11 has measured the lift (D-308). Mass is not a gate (D-273).
> **Parts list $1,999.54 of $2,000** (margin $0.46, every price in it, nothing borrowed, D-291, `python -I redesign/qp/A/bom_a.py`). Two orders: the motor bench test first, the rest after it passes. Nothing is ordered.
> **Mission (D-290):** transition at 35 m, laps at 45 m with 75 m legs and 25 deg of bank at 18.5 m/s (D-300), 132.3 s of cruise needed, 170.8 s available at the audited drag, 139.1 s at the high drag estimate with 3 % more mass.
> **Status:** designed and checked on paper, in simulation and in the 3-D checks. Nothing is bought, built or flown. The proof build (`python -I redesign/qp/A/proofs/run_all.py`, 2026-12-25) shows 4 of 134 claims failing: farthest point 225.7 of 215 m, speed in the turns 1.195 of 1.21 x stall, a motor over 0.85 for 0.65 of 0.5 s, a motor at full for 0.2 s; the flights behind them are named in the report.
> **Thin margins, all on estimates:** stall margin in the turns 1.132 against 1.13 (TP-11 measures the lift); elevon use 0.573 of 0.60 at the forward CG limit of 24.0 mm (it flies at 27.06 mm); entry throttle window +-5.1 against 5 %; landing stroke 21.45 of 22 mm (TP-3); FC vibration 25.36 of 30 m/s2 and gain margin 2.16 against 2.0 (TP-10b).
> **Automatic landing in wind rests on a script** (`redesign/qp/A/sitl/lua/landing.lua`, D-294): without it 13 of 40 simulated landings in 4 m/s ended on the back. Three scripts are on the card (`spin_cap.lua`, `landing.lua`, `entry.lua`); without the first two no flight, without the third hover only.
> **Wind limit (D-300):** 2.0 m/s read by hand at 2 m for every flight with a transition, 2.5 m/s for hover only. About three mornings in five are calm enough (airport records).
> **Not measured yet:** the drag and the motor watts. With the hover power that the University of Alabama measured on a similar aircraft the cruise time would be short in three of four cases (112 to 140 s against 132.3 s). TP-1 has a pass line in watts and decides first.
> Decisions of the 2026-12-22 audit: [docs/audits/2026-12-24-decision-fixes.md](docs/audits/2026-12-24-decision-fixes.md). All decisions: [CHANGE-LOG.md](redesign/params/CHANGE-LOG.md). Workspace: [redesign/qp/README.md](redesign/qp/README.md).
> The build film is the D-267 one and has not been rendered again; the K09-L replays are kept as the record.

**Whole-aircraft STEP of the current design (D-266):** [`redesign/qp/A/cad/step/concept-a-whole.step`](redesign/qp/A/cad/step/concept-a-whole.step) (lite version and one STEP per part in the same [folder](redesign/qp/A/cad/step/)).

**Start here:** concept A lives in [`redesign/qp/`](redesign/qp/README.md) (entry page [`redesign/README.md`](redesign/README.md)); open the Explorer with `START-EXPLORER.bat`; the root map is [below](#the-repository-root-17-entries-at-the-root). Earlier designs (C0, K09-L) are records.

**Hard constraints (team lead; full text in [CLAUDE.md](CLAUDE.md)):**
1. $2,000 total, all bought new (tax, shipping, packs, charger, radio, test gear, spares); the Jacobs Hall Makers Pass is outside it.
2. Built and flight-tested by 2027-04-30.
3. The packed aircraft fits one car trunk (two at most); a team of 4 moves it; under 25 kg.
4. Passes the 3-D gates: an interference check (static, at neutral and at the elevon stops) of every build step and the assembled aircraft, no part interpenetration, no open wire ends, no exemptions, plus a swept insertion check (straight-line build-step paths); flight cases in the 3-D sims pass. Gate tools for concept A: `redesign/qp/A/cad/collide_a.py` (CAD) and `redesign/qp/A/cad/collide_glb_a.py` (exported `concept-a.glb`), with the D-247 wire-entry rule (a lead end must seat in a pad or termination body: pad / termination proximity), which replaces the K09-L square-entry test of `collide.py --glb`; this is an engineering-team gate definition (CHANGE-LOG D-247) that the user may veto. These are interference checks, not physics simulations; mechanism physics is in docs/analysis-records.md (kinematics AR-001, rigid-body dynamics AR-002, swept interference AR-003).
5. **The CAD looks exactly like the physical aircraft** (2026-11-15): every part at its real shape and size from the vendor drawing or data sheet, real prop blades, no stand-in disks or boxes; unknown dimensions flagged, never invented.
6. **Limit exposed wiring** (2026-11-15): wires inside the arm tubes, wing-core channels, fairings or covers; any wire left outside the skin is listed with its length and reason, and kept to the minimum.

![Concept A in cruise attitude, isometric render](redesign/showcase/concept-a/renders/hero-iso.webp)

*Concept A in cruise attitude (current design), rendered in Blender from the CAD model in `redesign/qp/A/cad`
(real APC 9x4.5MR props, motors, cage, wing, fins, linkage). Films: [how it flies](redesign/showcase/concept-a/animation/a-how-it-flies.mp4),
[whole build](redesign/showcase/concept-a/animation/a-build.mp4) (the D-267 film, not re-rendered for D-274; 45 steps in 10 stages with step cards, callouts and checkpoints, one clip each in the same folder; written guide: [redesign/qp/A/BUILD-GUIDE-A.md](redesign/qp/A/BUILD-GUIDE-A.md)).
More renders: [redesign/SHOWCASE.md](redesign/SHOWCASE.md). Status: design on paper, nothing bought, built or flown yet.*

**K09-L (previous design, kept as the record).** K09-L is the VTOL demonstrator a four-person UC Berkeley MEng capstone team will build and fly. It is a quad
tailsitter: a 1.15 m flat flying wing with two fins, each fin carrying two fixed motors (four in all, one above and
one below the wing on each side), and two elevons for roll and pitch in cruise. It stands on its four fin tips, takes
off as a quadcopter, pitches 90° to cruise on the wing at 16 m/s, and pitches back to land. Power is one 4S 6500 mAh
LiPo; the flight controller runs ArduPilot Plane in tailsitter mode. A configuration study of 43 concepts picked it
([CONFIGURATION.md](redesign/CONFIGURATION.md)). The constraints are hard: **$2,000 total budget**, student-built at
Jacobs Hall, transportable in one piece in a car, parts ordered mid-December 2026, build January to early
February 2027, everything done by **2027-04-30**. The CAD is scripted for Autodesk Fusion only.

![K09-L (previous design) in cruise attitude, isometric render](redesign/showcase/renders/hero-iso.png)

*K09-L in cruise attitude, rendered in Blender from the same scripts that build the Fusion model. Status: design
complete on paper, nothing bought, built or flown yet.*

## Open it

- **In any browser, nothing to download:** the link at the top of this page (GitHub Pages, published from the
  `redesign/v1` branch; it updates a minute or two after each push).
- **Windows, with Python installed:** double-click `START-EXPLORER.bat` in the repo
  folder. It serves `redesign/site/` on `http://localhost:8765/` and opens the Explorer in your browser, now showing concept A: a
  rotatable 3-D model with a vendor link or build clip for every part, the configuration decision and morph chart, the
  concept A BOM and status, proof chains and every document and the Simulations view (SITL and landing reruns on the current design, T-097 / T-098). Close the console window to stop it.
- **On GitHub, no install:** read [redesign/SHOWCASE.md](redesign/SHOWCASE.md) for the renders, the flight animation,
  STL models that rotate in the browser, the morphological chart, the decision and the simulation figures.
- **Building it:** [redesign/BUILD-GUIDE.md](redesign/BUILD-GUIDE.md) is the short, ordered build guide, with an animated clip per
  stage (K09-L, previous design: [whole build](redesign/showcase/animation/build/k09l-build.mp4); concept A: [whole build](redesign/showcase/concept-a/animation/a-build.mp4), written guide [redesign/qp/A/BUILD-GUIDE-A.md](redesign/qp/A/BUILD-GUIDE-A.md)). Read
  [redesign/review/BUILDABILITY-REVIEW.md](redesign/review/BUILDABILITY-REVIEW.md) first: 6 blockers and 30 major
  build problems found by a buildability review, to fix before more CFD/FEA or any cutting.

## Key numbers: K09-L record (superseded by concept A, see redesign/qp/)

These rows are K09-L (frame revision A1-R5, 2026-11-10), not concept A; concept A numbers are in the current-design paragraph above and in [redesign/qp/A/proofs/out/CHAIN.md](redesign/qp/A/proofs/out/CHAIN.md).  "Modelled" means computed by analysis or simulation; no number is verified by test.

| Item | Value | State | Source |
|---|---|---|---|
| Span × chord | 1.15 × 0.32 m, one piece | proposed | [`redesign/params/params.json`](redesign/params/params.json) `wing` |
| Take-off mass, basic / predicted | 2,341 g / 2,457 g against a 2,600 g gate (margin 143 g; 103 g with a 590 g pack, gate 100 g); landing 59.1 g vs 60 g allocated; predicted CG 50.1 mm in the 46.6–51.4 mm range | modelled | [`redesign/MASS-CG.md`](redesign/MASS-CG.md) (D-75…D-78), `CL-A3-*` in the proof graph |
| Propulsion | 4 × SunnySky X3108S, APC 11×5.5MR props, 4 × 45 A ESCs, 4S 6500 mAh pack | proposed | [`redesign/README-K09L.md`](redesign/README-K09L.md) |
| Hover T/W, fresh pack / worst pack | 2.49 / 2.12 | unverified (thrust stand owed) | [`redesign/README-K09L.md`](redesign/README-K09L.md) key numbers |
| Cruise speed / power | 16 m/s / 240 W (E1 disputes: 246 W) | unverified | [`redesign/STATUS.md`](redesign/STATUS.md) issue 5 |
| Cruise after 2 min hover, base / pessimistic | 12.0 / 6.4 min | unverified | [`redesign/README-K09L.md`](redesign/README-K09L.md) key numbers |
| Stall at forward CG | 11.99 m/s against a 12.0 m/s limit | unverified | [`redesign/team/B2/SIMULATION-REPORT.md`](redesign/team/B2/SIMULATION-REPORT.md) |
| Budget | $2,000 hard | requirement | [`redesign/BRIEF.md`](redesign/BRIEF.md) |
| BOM spend / reserve, baseline | $1,588.38 / $411.62 | prices unverified | [`redesign/team/I1/bom_summary.json`](redesign/team/I1/bom_summary.json) |
| BOM spend / reserve, pessimistic | $1,673.59 / $326.41 (gate: reserve ≥ $309, one crash) | holds only with two Jacobs Hall tool loans | [`redesign/team/I1/ORDER-PLAN.md`](redesign/team/I1/ORDER-PLAN.md) |
| Orders | early order ~2026-11-20 ($1,064.39); main order 2026-12-15 ($430.83) | planned | [`redesign/team/I1/ORDER-PLAN.md`](redesign/team/I1/ORDER-PLAN.md) |
| Build and finish | build start 2027-01-19 (proposed), first hover by build week 4, complete by 2027-04-30 | planned | [`redesign/params/params.json`](redesign/params/params.json) `schedule` |
| Transport | one-piece box 1.25 × 0.55 × 0.54 m; field set-up about 5 min, one person | proposed | [`redesign/README-K09L.md`](redesign/README-K09L.md) |
| Requirements | 59 total: 0 verified, 1 checked, 1 proposed, 57 unverified; 11 show a fail (most are stale claims) | | [`redesign/STATUS.md`](redesign/STATUS.md) |
| Proof graph | 4,244 nodes, 13,815 links; clean build (0 drift, 0 errors); 87 claims fail on margin (2026-11-11) | | [`redesign/PROOFS.md`](redesign/PROOFS.md) |
| Collision (no parts phasing) | 1,007 bodies in 193 parts plus every routed wire, tape skin included: 0 penetrations > 0.05 mm, static and at both elevon limits; every wire end seated in a part; no wire crosses or folds through itself (D-86, D-87) | modelled | [`redesign/collision/README.md`](redesign/collision/README.md) |

## The repository root (17 entries at the root)

Concept A comes first. `ls` of the root shows 17 entries (23 counting hidden ones other than `.git`).

| Entry | What it is |
|---|---|
| `redesign/` | The current program. `qp/` (concept A, O4b: design, CAD, proofs, BOM) comes first; `site/` is the Explorer web app. Entry page: [redesign/README.md](redesign/README.md) |
| `START-EXPLORER.bat` | Windows launcher: serves `redesign/site/` and opens the Explorer |
| `index.html` | GitHub Pages root page (redirects to the Explorer) |
| `docs/` | Program state, audits, requirements, task ledger, reference |
| `tools/` | `ledger_audit.py` and other program tools |
| `archive/` | Earlier designs: `archive/c0/` holds the C0 and v0.3.1 material ([archive/README.md](archive/README.md); old path to new path in [docs/archive-path-map.md](docs/archive-path-map.md)) |
| `VTOL-Review.html`, `build-manual.html`, `test-plan.html`, `flight-software.html`, `templates.html`, `Concept-Models.html` | Redirect stubs: old page addresses forward to the pages now in `archive/c0/` |
| `CLAUDE.md` | Standing project instructions for Claude sessions |
| `PROVENANCE.md` | Which source repo and commit each area came from |
| `PRODUCT.md`, `DESIGN.md` | Design-tool context files for the review page |

## Keeping every output current after a design change

One command rebuilds whatever a design change made out of date: the 3-D gates, GLB, STEP files, drawings and print files, the build guide, the build film, the general-arrangement sheet, the proof chain, the Explorer pages and the bibliography. It runs in dependency order and stops at the first failing 3-D gate.

```
python -I tools/refresh.py --check     # seconds: what is out of date and why
python -I tools/refresh.py             # rebuild only that (the film takes about 80 min)
python -I tools/refresh.py --list      # every target, its inputs' owner and time
```

- Targets and inputs are in `tools/refresh.py`; the last good build of each is in `tools/refresh_stamps.json`.
- The simulation rounds (`sims`) are flagged, never started automatically: ask first, run them, then `--accept sims`.
- A git pre-push hook (`.githooks/pre-push`, enable once with `git config core.hooksPath .githooks`) warns before a push with stale outputs.

## Where things are

| Path | What it is |
|---|---|
| [`redesign/`](redesign/README.md) | Everything for the redesign. Concept A (current) is in [`redesign/qp/`](redesign/qp/README.md); the entry page is [redesign/README.md](redesign/README.md); the K09-L record page is [redesign/README-K09L.md](redesign/README-K09L.md) |
| [`redesign/config-study/`](redesign/config-study/README.md) | How K09-L was chosen: requirements, morphological chart, 43 concepts, shortlist, judging, tie-break. Decision: [`CONFIGURATION.md`](redesign/CONFIGURATION.md) |
| [`redesign/team/<role>/`](redesign/TEAM.md) | One folder per engineering role (A systems, B aero, C structures, D CAD, E propulsion, F electrical, H test, I programme, J support), each with `SUMMARY.md`, scripts, `claims.json` and change requests |
| [`redesign/params/`](redesign/params/params.json) | `params.json` (every top-level number), [`CHANGE-LOG.md`](redesign/params/CHANGE-LOG.md) (decisions D-01 to D-200), `mass_budget.json` |
| [`redesign/subsystems/`](redesign/subsystems/wing/SPEC.md) | Per-subsystem spec, parts list, interfaces and Fusion module (wing, fins, pod, landing, propulsion, power, avionics, harness, mechanisms, transport, flight software, ground) |
| [`redesign/interfaces/`](redesign/interfaces/REPORT.md) | Interface graph (parts and joints) and its checker `merge_check.py` |
| [`redesign/fusion/`](redesign/fusion/DATUMS.md) | Fusion framework: `BuildAll` script, backends, `check.py`, skeleton, datums |
| [`redesign/proofs/`](redesign/PROOFS.md) | Proof chains from requirement to claim to calculation to source; `build_graph.py` rebuilds and flags drift |
| `redesign/site/` | The Explorer web app opened by the `.bat` file (concept A) |
| [`redesign/showcase/`](redesign/SHOWCASE.md) | Renders, flight and build animations, STL models, page snapshots |
| [`redesign/design-system/`](redesign/design-system/README.md) | Visual standard for every output (tokens, components, Blender style) |
| BOM | Concept A: [`redesign/qp/A/BOM-A.csv`](redesign/qp/A/BOM-A.csv), totals [`bom_a.py`](redesign/qp/A/bom_a.py), [`ORDER-1.csv`](redesign/qp/A/ORDER-1.csv). K09-L record: [`redesign/team/I1/K09L-BOM.xlsx`](redesign/team/I1/K09L-BOM.xlsx) (Excel with live formulas), [`BOM.csv`](redesign/team/I1/BOM.csv), [`ORDER-PLAN.md`](redesign/team/I1/ORDER-PLAN.md) |
| Legacy (C0 era) | Everything C0 and v0.3.1 now lives under [`archive/c0/`](archive/README.md) (moved in T-104; old path to new path: [`docs/archive-path-map.md`](docs/archive-path-map.md)): `analysis/`, `cad/` (SOLIDWORKS), `firmware/`, `review/`, the C0 `*.html` pages, `inventory/`, `fusion/` (C0 v0.3.1 scripts), `concepts/`, `sim/`, `explorations/tiltwing/`, the C0 doc sets `docs/{build,test,validation,research,figures,purchasing}` and `docs/DESIGN-BASIS.md`, the menu launcher `archive/c0/VTOL.bat` with `archive/c0/tools/vtol.py`, and [`DECISIONS.md`](archive/c0/DECISIONS.md). Imported on 2026-11-08 from DBF-VTOL, DillonVTOL, TiltWing and OpenCAEModel; superseded by K09-L. Source commits and what was left out: [`PROVENANCE.md`](PROVENANCE.md) |

## Status and next steps

As of 2026-12-25 (concept A, O4b, D-290 to D-310; sources: `redesign/qp/A/proofs/out/CHAIN.md`, `redesign/qp/A/bom_a.py`, `redesign/qp/A/sitl/cad_mass.json`):

- **Design:** 0.95 m span, wing area 0.2262 m2; 1.981 kg `EST`; pack flown 35 mm aft of its forward stop, CG 27.06 mm (limits 24.0 to 30.75 mm); cruise 18.5 m/s; one piece, 0.95 x 0.50 x 0.394 m.
- **Checks:** 4 of 134 claims failing (farthest point 225.7 of 215 m, speed in the turns 1.195 of 1.21 x stall, a motor over 0.85 for 0.65 of 0.5 s, a motor at full for 0.2 s; the flights behind them are named in the report). 3-D checks: all three pass on the final CAD (25 December 2026): 0 overlaps over 0.05 mm, 78 build steps, 0 blocked, 0 loose wire ends. Flight, hover, landing, vibration and gain-margin simulations: 786 flights judged in the final round, 734 keep every line, 52 miss one or more (26 of them with a broken airspeed sensor); every miss is named in `docs/audits/2026-12-24-decision-fixes.md`. Everything is modelled; nothing is verified by hardware.
- **Open:** the thin margins above; the bare airframe's spiral mode diverges, so it is flown only in roll-stabilized modes (D-260); drag, motor watts, foam pads and hold times are not measured; the X2216 motors and other lines may be back-ordered; DaVinci still holds the D-267 snapshot (129 parts).
- **Next:** the first order (TP-1 bench set, $699.76) by about Fri 8 Jan 2027, on Dillon's go; no fabrication before Jacobs opens on 19 Jan 2027; TP-1 by 22 Jan, then the main order; go / no-go Fri 29 Jan 2027; flight test done by 2027-04-30 (`redesign/qp/A/SCHEDULE-A.md`). **The flight plan needs 5 booked mornings a week, 51 to 61 team hours (EST; the 40 of D16 are a minimum, AM-467); with 4 mornings it ends 11 days late with one crash and 9 days early without. Open question for Dillon (T-439).**

The K09-L status of 2026-11-10 (`redesign/STATUS.md`, `redesign/HANDOFF.md`) is kept as the record.

### Resume the work

[`redesign/RESUME.md`](redesign/RESUME.md) explains how to restart the design programme (remaining phases: build and
programme planning, media, design review) and lists the checks to run before any meeting.

## Legacy: C0 lift + cruise

Before K09-L the team's baseline was C0, a 2.4 m twin-boom quadplane with four lift rotors and a pusher, designed in
SOLIDWORKS. The configuration study superseded it on 2026-11-09. Its files remain in `archive/c0/` for reference (moved from the repo root in T-104);
[`PROVENANCE.md`](PROVENANCE.md) records where each came from, and the design review is
[`VTOL-Review.html`](archive/c0/VTOL-Review.html) (download and open locally).

## CI

The GitHub Actions workflow `.github/workflows/regenerate-check.yml` (green) covers the K09-L / legacy generators only (`archive/c0/analysis/verify.py`,
`archive/c0/review/build.mjs`, `archive/c0/firmware/tools/check_params.py`); it runs none of the concept A generators and is not evidence that concept A is consistent.
Concept A's check is `python -I redesign/qp/A/proofs/run_all.py` plus `python -I tools/ledger_audit.py`.
