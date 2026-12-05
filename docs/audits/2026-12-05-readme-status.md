# README status refresh, T-123e (2026-12-05, D-274)

Files edited: `README.md`, `redesign/README.md`. No gates, sims, renders or refresh run; `run_all.py` and `bom_a.py` read-only runs only.

| Statement | Old | New | Source |
|---|---|---|---|
| Predicted mass | 1.918 / 1.920 kg | 1.934 kg EST, flying limit 1.971 kg, no gate | CLAUDE.md status paragraph; D-273 |
| CAD basic mass | 1,674.7 / 1,676.1 g | 1,688.6 g | `redesign/qp/A/sitl/cad_mass.json` (mass_basic_kg 1.68857) |
| CG as drawn | 22.82 mm | 23.11 mm; flying about 27.8 mm (pack at 29 mm aft stop) | cad_mass.json cg_x_m; CLAUDE.md CL-A-CG-TRIM-AFT |
| BOM | $1,992.19, margin $7.81 (spend 1,645.25, reserve 346.94) | $1,983.42, margin $16.58 (spend 1,634.95, reserve 348.47); +30 % $2,094.33 | `python -I redesign/qp/A/bom_a.py` |
| Strict FAIL claims | 14 / 13 | 0 (UNVERIFIED 255, PROPOSED 20, CHECKED 324, VERIFIED 0) | `run_all.py` 2026-12-05 |
| FC vibration | listed as FAIL | fixed by D-274, 29.79 vs 30 m/s2 worst case, EST pad values, thin | CHANGE-LOG D-274; CLAUDE.md |
| Assembly | 67 steps, 129 of 129 parts | 77 steps, 134 of 134 | `cad/out/ASSEMBLY.md` line 3 |
| CAD gate | 0 pairs, 0 open ends | PASS, 623 bodies in 134 parts, 0 unseated ends | `cad/out/REPORT.md` |
| GLB gate | 15 wires in model | 0 hits above 0.05 mm (19 hits recorded, all at or below tol), 0 open wire ends, 0 bad entries | `cad/out/glb/glb_report.json` |
| Order 1 | $953.76 | $930.71 awaiting approval (T-093) | CLAUDE.md |
| DaVinci | all 129 parts | still the D-267 snapshot (129 parts, branch concept-a-snapshot-990bce6e) | `cad/step/README.md` |
| Film / replays | "as of D-264" | not re-rendered for D-274 | task instruction |

Not re-derived (left, dated): "Requirements 103 of 113 verified; tasks 95 of 107" now marked "as of 2026-12-01; not re-counted".

## Pass-check grep: remaining hits
- README.md line 158: "1.918 kg" in a "History (D-264, 2026-11-30 ...)" sentence about the AM-077 sims run at that mass. Dated history, stays.
- README.md line 159: "67 steps" in the build film sentence (film rendered 2026-12-02 at D-267). That film is the current one on disk; dated, stays.
- redesign/README.md line 5: "13 claims failed" inside "History: at D-267 (2026-12-01)". Dated history, stays.
- No hits for 1,992.19, 7.81, 1.920 kg, 14 FAIL, 13 STRICT, 129 of 129.
- Also left: "129 parts" for the DaVinci D-267 snapshot (true, labelled).

## K09-L rows (README.md lines 99-100)
Requirements 59 total and Proof graph 4,244 nodes sit under the heading "Key numbers: K09-L record (superseded by concept A)" and its intro says "These rows are K09-L (frame revision A1-R5, 2026-11-10), not concept A". Clearly labelled; not changed. (The rows themselves carry no per-row label; the section heading does.)

Note: README line 46 still says the film has 45 steps in 10 stages while the status bullet says 67 steps; pre-existing inconsistency in the film description, not touched beyond adding "D-267 film, not re-rendered".
