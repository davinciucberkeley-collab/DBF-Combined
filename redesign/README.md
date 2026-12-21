# Redesign: concept A, the scaled quad tailsitter (O4b)

**Concept A (O4b) is the current design** (D-182, re-sit D-219; status in the root `CLAUDE.md`). It is a scaled quad
tailsitter VTOL: 0.95 m wing (D-278), four motors and APC 9x4.5MR props, one 4S 2,800 mAh pack, Kakute H743-Wing flight
controller, glass wing skin. Predicted mass 1.979 kg `EST` (D-286; was 1.963 kg) (CAD basic 1,714.2 g, `qp/A/sitl/cad_mass.json`) against a flying limit of 2.163 kg with the spin-cap script (CL-A-WINDOW-MASS; 1.971 kg with the static cap, CL-A-WINDOW-MASS-STATIC); mass is not a gate (AM-103 / D-273, the 1.47 kg gate is retired), so the flying checks govern. BOM $1,982.94 of $2,000, margin $17.06 (BOM now $1,983.71, margin $16.29, 2026-12-21) (`qp/A/bom_a.py`, D-274 / T-135). As of 2026-12-09 (0.95 m span, D-278 to D-286) the strict proof build (`qp/A/proofs/run_all.py`) shows 0 claims failing at the predicted mass: CL-A-STALL-PRED 1.3 Vs 17.95 vs 18 m/s is thin (fails from mass +1 %), cruise time fails in the mass +3 % and thrust -3 % stress cases, and CL-A-LANDING-STROKE passes, 20.52 vs 22 mm (33 mm pad; D286_sims at 1.9788 kg, path qp/A/mechanism/out/D286_sims/REPORT.md; was 20.35 in D279_sims; `qp/A/mechanism/out/D279_sims/REPORT.md`; elevon pitch use 0.51 of 0.60 in D280_sims, NP 45.9 mm EST); the sims are current at 1.9788 kg / flying CG 27.53 mm (D286_sims) and the SITL runner loads INS_HNTCH_* (D281_sims; the SITL plant has no structural vibration, so vibration rejection is covered by the gain-margin model and TP-10b); the FC vibration fix (silicone Shore 30A pads, fixed gyro notch, roll D filter 20 Hz) passes at 25.11 vs 30 m/s2 worst case over the narrowed bench band 29.3-32.5 Hz (gain margin 2.13 vs 2.0, thin; refined 2.119 at 1.9788 kg) on estimated pad values; both were re-run on the 0.95 m wing with the current motor mass (T-145D, `redesign/qp/A/mechanism/out/T145_report.md` section D2; review `docs/audits/2026-12-06-T145D-review.md`), the gain-margin pass is thin (+6.3 %, D286_sims), so TP-10b step 7b decides. 3-D gates PASS (2026-12-06, D-279 CAD) at 77 steps and 137 of 137 parts. History: at D-267 (2026-12-01) 13 claims failed and the DaVinci project "Concept A" still holds that D-267 snapshot (129 parts). The build film and simulation replays are not re-rendered for D-274. Nothing is bought, built or flown yet.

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
