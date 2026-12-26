# Redesign: concept A, the scaled quad tailsitter (O4b)

**Concept A (O4b) is the current design** (D-182, re-sit D-219; status in the root `CLAUDE.md`). It is a scaled quad
tailsitter VTOL: 0.95 m wing (D-278), four motors and APC 9x4.5MR props, one 4S 2,800 mAh pack, Kakute H743-Wing flight
controller, glass wing skin. Predicted mass 1.981 kg `EST` (CAD basic 1,716.2 g, `qp/A/sitl/cad_mass.json`) against a flying limit of 2.02 kg flown in the simulator, on a fresh pack (D-297); over 1.99 kg no level flight before the airspeed sensor is calibrated, then still air only until TP-11 has measured the lift (D-308). Mass is not a gate (D-273).
Parts list $1,999.54 of $2,000 (`qp/A/bom_a.py`, D-291). The proof build (`qp/A/proofs/run_all.py`, 2026-12-25) shows 4 of 134 claims failing (farthest point 225.7 of 215 m, speed in the turns 1.195 of 1.21 x stall, a motor over 0.85 for 0.65 of 0.5 s, a motor at full for 0.2 s; the flights behind them are named in the report) at the audited drag (D-290). Thin margins: stall margin in the turns 1.132 against 1.13, elevon use 0.573 of 0.60 at the forward CG limit,
landing stroke 21.45 of 22 mm, vibration 25.36 of 30 m/s2, gain margin 2.16 against 2.0. Simulations: 786 flights judged in the final round, 734 keep every line, 52 miss one or more (26 of them with a broken airspeed sensor); every miss is named in `docs/audits/2026-12-24-decision-fixes.md`. 3-D checks: all three pass on the final CAD (25 December 2026): 0 overlaps over 0.05 mm, 78 build steps, 0 blocked, 0 loose wire ends. The build film is the D-267 one. Nothing is bought, built or flown yet.

STEP files of the whole aircraft and every part: [qp/A/cad/step/](qp/A/cad/step/README.md).

Design workspace and status: [qp/README.md](qp/README.md). Decisions: [params/CHANGE-LOG.md](params/CHANGE-LOG.md).

## Open the Explorer

Windows with Python: double-click `START-EXPLORER.bat` at the repository root. It serves `site/` on
`http://localhost:8765/` and opens the Explorer. Or use the GitHub Pages link at the top of the root [README](../README.md).

## Where things live (concept A)

| Path | What |
|---|---|
| [qp/A/](qp/A/BUILD-GUIDE-A.md) | Concept A: CAD (`cad/`), BOM (`BOM-A.csv`, `bom_a.py`), proofs (`proofs/`), SITL, build guide, test plan |
| [site/](site/) | The Explorer web app (generated pages; see its `make_*.py` scripts) |
| [showcase/concept-a/](showcase/concept-a/) | Concept A renders, films and drawings ([SHOWCASE.md](SHOWCASE.md)) |
| [proofs/](proofs/README.md) | Proof-graph tooling |
| [params/](params/params.json) | Parameters and the decision log (`CHANGE-LOG.md`) |
| [collision/](collision/README.md) | The 3-D interference gate tools |
| [review/](review/README.md) | Review rounds; the concept studies are `review/QP-1` to `review/QP-5` |

## K09-L record (not current)

K09-L was the earlier design (1.15 m flying wing, 2.6 kg gate). It could not be built new within $2,000 and is kept
as the record. Its old entry page, with the key-numbers table, is [README-K09L.md](README-K09L.md).

| K09-L item | Path |
|---|---|
| Decision and status | [CONFIGURATION.md](CONFIGURATION.md), [STATUS.md](STATUS.md), [HANDOFF.md](HANDOFF.md), [RESUME.md](RESUME.md), [BRIEF.md](BRIEF.md), [MASS-CG.md](MASS-CG.md), [PROOFS.md](PROOFS.md) |
| Team roles | [TEAM.md](TEAM.md), [team/](team/) |
| Configuration study | [config-study/](config-study/README.md) |
| Subsystems and interfaces | [subsystems/](subsystems/), [interfaces/](interfaces/REPORT.md) |
| Fusion scripts | [fusion/](fusion/README.md) |
| Inputs and viewer | [inputs/](inputs/), [viewer/](viewer/index.html) |
| Manufacturing, manual kit, Blender | [manufacturing/](manufacturing/), [manual-kit/](manual-kit/), [blender/](blender/) |
| Build guide and old pages | [BUILD-GUIDE.md](BUILD-GUIDE.md), [index.html](index.html), [DESIGN-PROGRAM.workflow.js](DESIGN-PROGRAM.workflow.js) |
| K09-L renders and films | [showcase/animation/](showcase/animation/), [showcase/renders/](showcase/renders/), [showcase/stl/](showcase/stl/), [showcase/pages/](showcase/pages/) |

These were not moved in T-104 (see `docs/repository-audit.md`).
