# T-147 hangar re-import at 48c039a0 (D-280), LOCAL ONLY (2026-12-06)

Result: DONE locally with 10 new hangar-side claim FAILs left visible on purpose. Two commits on `design/concept-a-reborn/reimport-d280` (from origin/main a2299d3). Nothing pushed, no PR, no network write (only `git fetch origin`). Importer and core/ untouched; `plane baseline update` NOT run, baseline.json NOT committed (conductor decision). Branch `reimport-d274` untouched.
First attempt (at acdfe8a1) failed at `claim import-dbf` (CALC-A-MOTOR-I string outputs); fixed in DBF-Combined 48c039a0 (numeric outputs).

## Commands (dbf-hangar, `plane` = `.venv/Scripts/plane.exe`)
| Command | Exit |
|---|---|
| `git switch -c design/concept-a-reborn/reimport-d280 origin/main` | 0 |
| `plane import dbf --dbf-root <DBF-Combined> --concept A --id concept-a-reborn` (5 m 13 s; no mesh error on WNG-015-R / -L / WNG-016) | 0 |
| `plane design set ... "bom.items[r09]" --kind remove --why ...` (zero-qty line, same deviation as 2026-12-05) | 0 |
| `plane claim import-dbf <DBF-Combined> A designs/concept-a-reborn` (115 claims, 209 parameters, 519 nodes) | 0 |
| `plane design set` max_thrust_n 11.7 on prp-001-ll/lr/ul/ur; `plane design set description` (D-280 text) | 0, 0 |
| `plane design validate designs/concept-a-reborn` | 1: 14 FAIL, 199 WARN, 811 PASS |
| `plane claim check designs/concept-a-reborn` | 1: 10 FAIL (all TypeError), 3 SKIP |
| `plane baseline check designs/concept-a-reborn` (baseline.json is main's, not refreshed) | 1 (below) |

## The 10 new claim FAILs (hangar recompute, not design failures)
Each reads `calculation <node> raised TypeError: <fn>() got an unexpected keyword argument 'v_limit'`:
| Claim | Node | Function |
|---|---|---|
| CL-A-TW-FRESH-GATE, CL-A-TW-SAG-GATE, CL-A-WINDOW-GATE | CALC-A-TW-GATE | tw_at() |
| CL-A-TW-FRESH-PRED, CL-A-TW-SAG-PRED, CL-A-WINDOW-PRED | CALC-A-TW-PRED | tw_at() |
| CL-A-WINDOW-MASS | CALC-A-WINDOW-MASS | window_mass() |
| CL-A-MOTOR-I, CL-A-PROP-RPM | CALC-A-MOTOR-I | motor_current_capped() |
| CL-A-ESC-I | CALC-A-ESC-REQ | esc_required() |

Where core needs the new inputs: `core/hangar/calcs/concept_a.py` lines 107 (`tw_at`), 111 (`window_mass`), 118 (`motor_current_capped`), 122 (`esc_required`), plus the helpers `_tw` and `_one_motor` (line 66). The D-277 voltage-scheduled cap is in DBF-Combined `redesign/qp/A/proofs/claims_a1_flight.py`:
- PROP pin set now adds `v_limit` (15.64 V) and `v_sag_rest` (14.92 V) next to `spin_cap`, `v_fresh`.
- `tw_at(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, m)` (source line 168); `window_mass(..., spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, w)` (196); `window_mass_static` (204, new, `static=True` uses the fixed spin_cap).
- `motor_current_capped(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_limit, v_fresh, v_sag_rest, g, m)` (233; no `duty` argument now; loops resting voltage 12.0 V to v_fresh, duty = `sched_cap(v_limit, v)` = max(CAP_FLOOR 0.90, min(1, v_limit / v)); returns i_a, rpm, v_at_max_i, v_at_max_rpm and the numeric flags static_cap_governs_i / _rpm, 48c039a0).
- `esc_required(..., spin_cap, v_limit, v_fresh, v_sag_rest, g, m, factor)` (248).
- `_one_motor` keeps its signature (spin_cap unused; v_fresh = resting voltage of the state); `_tw` takes `v_limit, v_fresh, v_sag_rest` and a `static` flag (153; `sched_cap` at 148).
The hangar versions still use `(... spin_cap, v_fresh, [v_sag_rest,] g, ...)` and `motor_current_capped(..., g, m, duty)`.

## Validate FAILs (14)
Known categories (same as 2026-12-05): T1.point_mass_location x2 (hrn-001 87.1 g = 5.1%, limit 3%; total 115.0 g = 6.7%, limit 5%), T3.mass (1714 g vs MTOW 1470 g), T3.static_margin (16.4% vs 5-15%; NP x 59 mm, CG x 22 mm). Plus the 10 above. CL-A-STALL-PRED passes in the hangar now (team value 17.88 vs 18).

## `plane baseline check` as it stands
`**Result:** FAIL (concept-a-reborn)`; Known 105 (FAIL 14, SKIP 91). Unchanged 72, Regressions 33, Improvements 29. 29 rows read "no longer present" (stale entries in origin/main's baseline.json from a mixed-era state, for example CL-A-MASS-PRED 1.918, CL-A-VIB-FC 187.2, CL-A-PITCH-USE 0.71, which the current claims no longer produce; these are improvements, not new failures). The remaining regressions are the 10 TypeError claims and SKIP rows whose text changed. Baseline intentionally not refreshed.

## Before / after
| Item | Previous import (392e0638, D-275, local branch reimport-d274) | This import (48c039a0, D-280) |
|---|---|---|
| Meshes | 134 | 137 |
| Hangar mass | 1702.09 g | 1714.24 g (team EST 1.963 kg; hangar roll-up differs by its own method) |
| CG x (mm) | 21.43 | about 22 |
| Claims | 114 | 115 |
| Validate | 5 FAIL, 198 WARN, 807 PASS | 14 FAIL, 199 WARN, 811 PASS |
| Claim-check FAIL | 1 (CL-A-STALL-PRED 18.063) | 10 (TypeError, hangar calc gap) |
| BOM (`plane bom cost`) | $1418.83, 57 lines, 19 unverified | $1418.83, 57 lines, 19 unverified |
| Baseline | 94 known | not refreshed (main's file) |

## Deviations
1. r09 zero-qty BOM line removed with `plane design set --kind remove` (importer still emits qty 0).
2. Trailer: `Co-Authored-By: Claude Sonnet 5.5` instead of Claude Fable 5.2 (current model); Tristan co-author line unchanged.
3. Two commits, not three (no baseline commit by decision).

## Commits on `design/concept-a-reborn/reimport-d280` (author Dillon Alcouffe)
1. ffd4296 design re-import (CHANGELOG, claims, import-report, plane.yaml, meshes)
2. d93185f PROVENANCE.md row (source sha 48c039a0)
`git status` clean. `git diff --stat origin/main..HEAD`: 69 files, +2420 -1473; only `designs/concept-a-reborn/` and `PROVENANCE.md` (64 mesh files changed or added).

## Not carried by the importer
STEP files, A.param, drawings, build film and Explorer links, simulation replays and sim reports (D275_sims etc.), knowledge files, audits, proof sources (only claims via `claim import-dbf`), ledger / requirements / decisions docs. Only design data (plane.yaml, meshes, CHANGELOG, claims, import-report) and the PROVENANCE row go in. PR #15 hand edits are lost on each import and were re-applied by hand.

## For Dillon to run (not run by me)
```
cd C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/dbf-hangar
git switch design/concept-a-reborn/reimport-d280
git push -u origin design/concept-a-reborn/reimport-d280
gh pr create --repo davinciucberkeley-collab/dbf-hangar --base main --head design/concept-a-reborn/reimport-d280 \
  --title "design(concept-a-reborn): re-import from DBF-Combined 48c039a0 (D-280)" \
  --body "Data-only re-import via plane import dbf (137 parts). Touches designs/concept-a-reborn/ and the PROVENANCE row only. baseline.json is intentionally NOT refreshed: 10 claims fail in plane claim check (TypeError, unexpected keyword argument v_limit) because core/hangar/calcs/concept_a.py lacks the D-277 v_limit / v_sag_rest inputs; they stay visible until core is updated. Zero-qty BOM line r09 removed for the schema; PR #15 hand edits re-applied."
```
Mention to Tristan: the importer emits qty 0 for retired BOM lines and max_thrust_n 8.81; core calcs need the D-277 inputs listed above.
