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

> **Current design (2026-12-22, D-289): concept A, a scaled quad tailsitter, re-sit as O4b (D-182, D-219, D-227, D-240, D-272, D-274).** K09-L, described
> below, could not be built new within $2,000 (cheapest workable build about $2,577) and is kept as the record. Concept A O4b:
> 0.95 m wing (D-278, +50 mm span), 4 x SunnySky X2216 V3 880KV motors on 4 x APC 9x4.5MR props, 4S 2,800 mAh pack, Kakute H743-Wing flight controller
> on four inclined silicone Shore 30A pads (D-274), glass wing skin; **1.978 kg predicted (`EST`, CAD basic 1,713.7 g, `redesign/qp/A/sitl/cad_mass.json`)** against
> a flying limit of 2.163 kg with the spin-cap script (CL-A-WINDOW-MASS; 1.971 kg with the static cap, CL-A-WINDOW-MASS-STATIC; the static cap sits at 1.971 kg, about 7 g below the predicted 1.978 kg, so fly only with the script confirmed loaded). Mass is not a gate any more (AM-103 / D-273; the 1.47 kg gate is retired), so the flying checks govern.
> **BOM $1,991.90 of $2,000** (spend $1,644.93 + crash reserve $346.97, margin $8.10, 2026-12-22 after the audit price fixes, T-306, D-274 / T-135, `python -I redesign/qp/A/bom_a.py`;
> $2,104.91 if unverified prices run 30 % over, information only). Design, reports and status:
> [redesign/qp/README.md](redesign/qp/README.md). Decisions D-182 to D-289: [CHANGE-LOG.md](redesign/params/CHANGE-LOG.md).
> **Status:** designed and checked on paper, in SITL and in the 3-D gates; nothing bought, built or flown. The strict proof build
> (`python -I redesign/qp/A/proofs/run_all.py`, 2026-12-23, after D-289) shows 0 of 113 claims failing at the predicted mass (after the 0.95 m span change, D-278 / D-279 / D-280): stall 1.3 Vs 17.95 vs 18 m/s is thin (it fails from mass +1 %, `redesign/qp/A/mechanism/out/T206_data/sensitivity_after.md`), cruise time passes with +15.0 % margin (231.8 vs 201.6 s after D-289; about 180 s, a fail, with the drag figure of the 2026-12-22 audit, decision D1 open; hover budget 141.7 s, hold at 50 m 15 s EST; was 203.4 s) and in the mass +3 % and thrust -3 % stress case together it is 207.5 s (+2.9 %, thin: that case fails if the hold at 50 m runs about 4 s over the 15 s limit, 5.9 s margin at 1.41 s per hover second; the 15 s hold is an EST flight-procedure limit, not flown), and the FC vibration and gain-margin values are re-run on the 0.95 m wing with the current motor mass (T-145D / T-151D: 25.11 vs 30 m/s2 and, after the D-282 roll gain change (x 0.95), gain margin 2.13 vs 2.0 (1.99988 at the old gains at 1.9625 kg), both thin and on EST pad values); no vibration value is flagged stale any more, the in-band mode count (vib_inband_corners, T-151D: 3 of 3 corners in the T-085 band, 2 of 3 in the current band; limit 0, a known condition) and the bond margin were re-run, and TP-10b step 7b on the built airframe decides them. CL-A-LANDING-STROKE passes, 20.52 vs 22 mm (33 mm pad; `redesign/qp/A/mechanism/out/D286_sims/REPORT.md`; was 20.35 in D279_sims at 1.9625 kg). The flight, hover, roll, landing, lateral and gain-margin runs were re-run at the D-286 predicted mass 1.9788 kg on 2026-12-09 and all pass (T-207; fin-rib factor 1.028 vs 1.0 thin; the vibration sweep was not re-run; the refined gain-margin scan was re-run on the four worst roll cases, 2.119 vs 2.0 (`redesign/qp/A/mechanism/out/D286_sims/t152_rollgain_d286_stdout.txt`)) / flying CG 27.53 mm (flight sims `redesign/qp/A/mechanism/out/D280_sims`, NP 45.9 mm EST; landing and rib D279_sims); the SITL runner now loads INS_HNTCH_* (D281_sims; the SITL plant has no structural vibration, so vibration rejection is covered by the gain-margin model and TP-10b), roll rate gains x 0.95 (D-282, `D282_sims`: roll 61.6 deg/s, 1.47 s, 8 hover runs; the 12 transition / pitch runs and 4 Lua cases were re-run with them on 2026-12-08, AM-134: pitch use worst 0.50 of 0.60, elevon peak RQ4 18.6 deg of < 20, 0 s elevon saturation, no tip-over) and hinge damper fluid 40,000 cSt (D-283).
> The earlier failing claim, FC vibration (CL-A-VIB-FC 66.3 vs 30 m/s2 with the pack at its real aft stop, T-123a), is fixed by D-274 (T-133): silicone Shore 30A pads, fixed gyro notch
> INS_HNTC2 120 Hz and roll D filter 20 Hz; worst case 25.11 m/s2 over the narrowed bench band 29.3-32.5 Hz (T-145D, re-run on the 0.95 m wing with the current motor mass, `redesign/qp/A/mechanism/out/T145_report.md` section D2; T-151D re-ran it at 1.9625 kg with the same 25.11, `T151D_report.md`), on estimated pad modulus and damping, so the margin is thin and TP-10b step 7b on the built airframe must confirm it before flight. Other margins are also thin and rest on EST values:
> flying CG about 27.51 mm with the pack at the 29 mm aft stop (forward stop 22.88 mm; fly only with the pack at the aft stop, the forward-stop transitions still exceed the pitch limit), landing stroke 20.52 of 22 mm (passes, D286_sims at 1.9788 kg), 1.3 Vs 17.95 vs 18 m/s (thin), gain margin 2.13 vs 2.0 (thin, +6 % margin; T-145D / T-151D, D-282), cruise available 231.6 s vs 201.6 s needed (+14.9 %, was 203.4 s before D-288; CL-A-CRUISE-AVAIL, `redesign/qp/A/proofs/out/CHAIN.md`). Earlier audit history: an independent audit (AM-070, 2026-11-29) found 1 critical and 9 major
> defects, all fixed in D-262; the neutral point was re-based to 47 mm EST in D-265 (45.9 mm EST on the drawn planform since D-280) and the elevon pitch use closed by D-267 / T-109; D-273 (2026-12-02) retired the mass gate. DaVinci: the team project "Concept A" still holds the D-267 snapshot (129 parts, branch `concept-a-snapshot-990bce6e`; see
> [redesign/qp/A/cad/step/README.md](redesign/qp/A/cad/step/README.md)), not the current 137 parts ([docs/integration/DAVINCI.md](docs/integration/DAVINCI.md)). Tasks: 119 of 162 verified complete, 126 requirements tracked (`python -I tools/ledger_audit.py`, 2026-12-08). Order 1 ($937.70 EST, `ORDER-1.csv`) is ON HOLD by Dillon (AM-140, T-093); no fabrication before Jacobs reopens (AM-037); go/no-go 2027-01-29 (D-248).
> The Explorer's build film and simulation replays have **not** been re-rendered for D-274 (the film is the D-267 one, AM-078; the landing replays are on the T-098 basis); the K09-L ones are kept as the record.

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

As of 2026-12-23 (concept A, O4b, 0.95 m span, D-278 to D-289; not ready to order, open decisions in [`docs/audits/2026-12-22-preorder-audit.md`](docs/audits/2026-12-22-preorder-audit.md); sources: `CLAUDE.md` status paragraph, [`redesign/qp/A/bom_a.py`](redesign/qp/A/bom_a.py), `run_all.py`, [`redesign/qp/A/sitl/cad_mass.json`](redesign/qp/A/sitl/cad_mass.json), [`docs/audits/2026-12-05-readme-status.md`](docs/audits/2026-12-05-readme-status.md)):

- **Design:** 0.95 m span (D-278, +50 mm; wing area 0.2262 m2 as drawn), 1.978 kg EST (CAD basic 1,713.7 g times the growth factor 1.1174 and the 3.2 % build overrun, D-286), flying limit 2.163 kg with the spin-cap script (1.971 kg static cap); X2216 motors, 4S 2,800 mAh, CG 22.88 mm at the forward stop (flown with the pack at the 29 mm aft stop: about 27.51 mm, CL-A-CG-TRIM-AFT), neutral point 45.9 mm EST (D-280); one piece in a 0.95 x 0.50 x 0.394 m box; FC on four inclined silicone Shore 30A pads with a fixed gyro notch and roll D filter 20 Hz (D-274); cruise 18 m/s; BOM $1,991.90 of $2,000 (margin $8.10, 2026-12-22); Kakute H743-Wing kept (D-259); voltage-scheduled Lua spin cap restored (D-277, `sitl/lua/spin_cap.lua`; static fallback `Q_M_SPIN_MAX` 0.94).
  The mass gate is retired (AM-103 / D-273); the flying checks govern.
- **Checks:** run_all: 0 of 113 claims failing at the predicted mass (2026-12-23, D-289); CL-A-STALL-PRED 1.3 Vs 17.95 vs 18 m/s (thin, fails from mass +1 %, `redesign/qp/A/mechanism/out/T206_data/sensitivity_after.md`); CL-A-LANDING-STROKE passes, 20.52 vs 22 mm (D286_sims, 1.9788 kg, CG 27.53 mm; was 20.35 in D279_sims at 1.9625 kg; sims current: D286_sims at 1.9788 kg gives pitch use 0.50 of 0.60, elevon peak 18.8 vs 20 deg, hover wind lean 28.5 deg, roll 61.8 deg/s and 1.47 s; the earlier rounds gave pitch use 0.51 in D280_sims and roll 61.6 deg/s in D282_sims; the SITL runner loads INS_HNTCH_* since D281_sims); FC vibration 25.11 vs 30 m/s2 worst case over the narrowed bench band 29.3-32.5 Hz on EST pad values (T-145D on the 0.95 m wing, thin; gain margin 2.13 vs 2.0 after D-282, thin; TP-10b step 7b decides);
  3-D gates on the CAD: PASS (`redesign/qp/A/cad/out/REPORT.md`, 137 parts, 0 wire ends unseated; 2026-12-22 on the D-289 CAD), a_assembly 77 steps with 137 of 137 parts placed (`redesign/qp/A/cad/out/ASSEMBLY.md`), exported GLB: worst contact 0.034 mm vs 0.05 mm, 0 open wire ends (`redesign/qp/A/cad/out/glb/glb_report.json`).
  History (D-264, 2026-11-30, at 1.918 kg, not re-run for D-274): AM-077 sims passed at the old NP 38.2 (elevon pitch use 0.43 / 0.60; at the cited NP 47: 0.71 at D-265, 0.58 after D-267), gust elevon peak 16.3 / 20 deg, hover-wind peak output 0.783 / 0.85, landing stroke 17.53 mm (19.91 mm at zeta 0.02) / 20 mm. The D-272 / D-274 sim rounds (AR-020, T133_sitl.md) are in the CHANGE-LOG.
  Build film audited (AM-078) and rendered 2026-12-02 at D-267 (67 steps, 13.5 min, 0 visibility problems on 6,864 poses); it and the simulation replays are NOT re-rendered for D-274.
  Everything is modelled; nothing is VERIFIED by hardware.
- **Open:** FC vibration margin is thin (25.11 vs 30 m/s2, gain margin 2.13 vs 2.0 after D-282, EST pad modulus and damping, 0.95 m wing, T-145D / T-151D; TP-10b step 7b on the built airframe); stall margin is thin (1.3 Vs 17.95 m/s against the 18 m/s cruise, CL-A-STALL-PRED, fails from mass +1 %, `redesign/qp/A/mechanism/out/T206_data/sensitivity_after.md`; TP-11 / TP-19 decide); the bare-airframe spiral mode diverges (D-260; flown only in roll-stabilized modes);
  landing stroke 20.52 of 22 mm at the flying CG passes (CL-A-LANDING-STROKE, D286_sims), but the forward-stop transition cases still exceed the pitch limit (fly only with the pack at the aft stop); the X2216 is on RMRC backorder (T-088); DaVinci still holds the D-267 snapshot (129 parts);
  the exported-model gate for `concept-a.glb` passes (D-247; the published GLB is the gated export).
- **Next:** Order 1 ($937.70 EST, ON HOLD by Dillon, AM-140) approval (T-093); no fabrication before Jacobs reopens (AM-037); bench stand, TP-1 / TP-2 19-28 Jan 2027, go/no-go Fri 29 Jan 2027 (D-248; schedule slack +2 d without the coupon tests, -11 d with them, decision open, SCHEDULE-A; Explorer Status), build January to February 2027,
  flight test, done by 2027-04-30. Human decisions and dates: Explorer Status tab.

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
