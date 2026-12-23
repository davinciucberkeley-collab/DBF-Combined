# Audit H1: hangar validate and baseline checks for concept-a-reborn (T-287, 2026-12-22)

M = hangar main, clean checkout `dbf-hangar-audit` (378d740; design imported from DBF-Combined a77e7de4).
R = uncommitted D-286 re-import `dbf-hangar-reimport` (imported from 1b61b327).
Raw outputs: `redesign/qp/A/mechanism/out/T286_data/H1/` (`M_*.txt`, `R_*.txt`, `skips.txt`, `cant_check.txt`).
Hangar paths below are relative to the hangar checkout. DBF paths are relative to `redesign/qp/A/`.

## 1. Checks run

`plane <command> designs/concept-a-reborn`, with `hangar.__file__` confirmed inside the matching checkout.

| Command | M | R | Output |
|---|---|---|---|
| design validate | exit 1 | exit 1 | `*_design_validate.txt` |
| claim check | exit 1 | exit 1 | `*_claim_check.txt` |
| bom cost | $1421.16, 57 lines, 11 unverified | same | `*_bom_cost.txt` |
| baseline check | Known 293 (FAIL 48, SKIP 245), Unchanged 282, Regressions 12, Improvements 1 | appended at the end of this file | `*_baseline_check.txt` |
| mesh cant check (own script) | all four motors same sense | (run on M meshes) | `cant_check.txt` |

Before table (validate):

| | FAIL | WARN | PASS | not checked | n/a |
|---|---|---|---|---|---|
| M | 48 | 15 | 806 | 246 | 4 |
| R | 51 | 8 | 806 | 250 | 4 |

The saved probe says 806 PASS; T-266 quoted 809 for 2026-12-21. FAIL moved 45 to 48 only because three BOM lines turned 31 days old: `T8.bom.verified.r10`, `.r15`, `.t12` (diff of FAIL ids, `T266_data/main_validate.txt` against `H1/M_design_validate.txt`).

## 2. Findings, most serious first

### H1-1 All four motor cups are canted the same way: the aircraft cannot hold heading in hover
- Rows: no FAIL. It hides in a "not checked" row: `T3.control_authority` yaw (M and R): "yaw moment at equal hover thrust -1.420 N*m (not judged)", control moment 0.020 N*m.
- Severity: BLOCKER.
- Evidence:
  - `cad/amodel/common.py:79-80`: `motor_R(st) = Rx(PHI[st]) * Ry(CANT)`, with the same +17 deg for all four stations.
  - `M plane.yaml:1003,1018,1033,1048`: all four thrust axes lean in the same rotational direction.
  - Independent check from the prop meshes (`cant_check.txt`): yaw moment about up is -0.0808 N*m per newton of thrust for UR, UL, LR and LL alike. They add; they do not cancel.
  - At the hangar's 1714 g this is 1.42 N*m. Scaled to 1.979 kg it is about 1.64 N*m (my arithmetic: 4 x 0.0808 x 1.9788 x 9.807 / (4 cos17)).
  - With equal cant sense, differential thrust between the diagonal pairs gets no yaw from cant, only prop reaction torque (about 0.07 N*m by `proofs/claims_a1_flight.py:332-334`, 1.2 x 59.7 N mm).
  - The simulator assumes the other geometry: `sitl/a_plant.py:173` uses `s = sin(CANT) * mspin[i]`, so cant alternates with spin. The SITL passes therefore do not describe the CAD.
  - `CL-A-YAW-MODEL` (0.363 N*m) is a magnitude formula and cannot see the sense.
  - The build guide says "motor axis canted 17 deg" and "check against the CAD drawing" for all four cups (`cad/a_build_steps.py:254-264`). A student would build it as drawn.
  - The K09-L design had the same error and fixed it (`redesign/params/CHANGE-LOG.md` D-52).
- Cause: (a) real design error in our source.
- Fix:
  1. In `cad/amodel/common.py`, add `CSENSE = {'UR': -1, 'LL': -1, 'UL': 1, 'LR': 1}` and use `fk.rot_matrix('Y', CANT * CSENSE[st])` in `motor_R`.
     - Why these signs: UR and LL carry MRP props, clockwise seen from the thrust side (`cad/a_build_steps.py:314`). Their airframe reaction is counter-clockwise from above, but their present cant pushes clockwise, so they flip. UL and LR (MR, counter-clockwise) already agree.
     - This matches the alternating sense in `a_plant.py`. The implementer must confirm that the sum of cant yaw moments at equal thrust is 0 and that each motor's cant moment has the sign of its reaction torque.
  2. Add a build-guide line per cup giving the lean direction in words (which way the prop end tips), plus a pre-hover check: inclinometer on each cup and the hanging yaw test.
  3. Add a proof claim that computes the sum of yaw moment per newton from the CAD motor matrices (limit about 0) and the per-motor sign against spin, so a magnitude formula cannot hide this again.
  4. Re-run: `cad/collide_a.py`, `cad/collide_glb_a.py`, `cad/a_assembly.py`, `sitl/cad_mass.py`, cup STLs and drawings, exposed-wire table, `proofs/run_all.py`, then hangar re-import. Check prop-to-structure clearance on UR and LL (the disc now tilts the other way) and the cup lead hole and arm/cup FEA load direction.
- Owner: DBF-Combined source. Also a hangar core pull request: `T3.control_authority` yaw should FAIL when the equal-thrust yaw moment exceeds the available yaw moment, instead of "not judged".
- Confidence: high on the geometry (matrix, stored axes and meshes agree). Spin directions are taken from the build guide. Not checked: the drawings, and whether anything outside `motor_R` mirrors the cups (I found nothing).

### H1-2 Hangar mass is 1714 g, ours is 1.979 kg; fixing it exposes a stall FAIL
- Rows: `T3.mass` PASS (M, R) but on the wrong mass. Affects `T3.stall`, `T3.hover_tw`, `T3.control_authority`, `T2.joint_*`.
- Severity: MAJOR.
- Evidence:
  - 1714.24 g is the sum of component `mass_g`, equal to `mass_basic_kg` in `sitl/cad_mass.json`.
  - Ours = basic x 1.1174 / (1 - 0.032) = 1978.8 g. The 264.6 g gap is growth 201.3 g plus build overrun 63.3 g. No part is missing. The hangar has no growth or overrun field.
  - `requirements.mtow_g 1979` was set by hand; the importer emits 1470 (`core/hangar/importers/dbf.py`, `mass_gate_kg`).
  - `T3.stall` passes at 13.3 m/s against 13.85. At 1978.8 g with the hangar's measured area (0.2108 m2) it is 14.30 m/s: FAIL.
  - Adding the fixed strips WNG-015/016 gives 0.2236 m2 and 13.89 m/s: still FAIL by 0.3 %. The strip sampler drops the centre strip as "detached material" (strip 21, 60.44 mm). Our 0.2262 m2 gives 13.81 m/s: pass by 0.3 %.
- Cause: (c) core has no predicted-mass concept, plus (b) planform data (H1-8).
- Fix:
  - Hangar core PR: add `requirements.mass_growth_factor` (1.1174) and `requirements.mass_overrun_frac` (0.032) and apply m = basic x g / (1 - f) to every weight-dependent check (tiers 2 and 3, endurance). CG is unchanged by a uniform scale. The importer emits both from params-A.
  - Set `mtow_g` to the physical limit, `CL-A-WINDOW-MASS` (2163 g, D-273), not to the predicted mass, which would pass by construction.
  - Do it together with H1-8 including the centre strip, otherwise `T3.stall` turns FAIL.
  - Rejected: a 265 g lumped point mass (breaks the point-mass rule and moves CG) and scaling CAD masses in the data.
  - The stall margin (+0.28 %) is real and thin; D-281 (measure CLmax) stays the answer.
- Owner: hangar core + designs data.
- Confidence: high on the numbers (computed with the hangar's own `strip_planform`). No code change tried.

### H1-3 `T3.static_margin` 16.4 % MAC (NP 59 mm, CG 22 mm) against our NP 45.9 mm, CG 27.53 mm
- Rows: `T3.static_margin` FAIL (M, R).
- Severity: MAJOR.
- Evidence:
  - Same datum on both sides (wing leading edge, x aft).
  - NP: hangar `core/hangar/checks.py:1190-1210` weights lifting-surface aerodynamic centres only (strip planform, 25 % chord, no strips, MAC 226.9 mm). Ours is a VLM wing NP of 55.3 mm minus the propeller normal force at x = -121 mm, giving 45.9 mm (`params-A.json` `cg.np_mm`). The hangar omits the props, so it is about 13 mm too far aft. That is unsafe for the lower bound even though here it trips the upper one.
  - CG: CAD basic 22.96 mm (`sitl/cad_mass.json`). Flying CG 27.53 mm = 22.96 + 270 x 29 / 1714 (pack slid 29 mm aft, `proofs/claims_a1_flight.py:117-121`). The import draws the pack at its forward stop.
  - Hangar CG is 22.13 mm, not 22.96. 0.64 mm of the 0.83 is `hrn-001`: the importer uses the declared cg x 30 mm, `cad_mass.py` uses the CAD centroid 42.6 mm.
  - With strips, MAC 237.3, NP 62.3: flying CG alone gives 14.96 %, a pass by 0.04 that would be a wrong-method pass. With NP 45.9 and the flying CG, about 7.7 % (band 5-15 %).
- Cause: (c) method (no propeller term) and (b) pack position.
- Fix:
  - Hangar core PR: add each prop's in-plane force derivative at the prop plane to the NP sum for tractor designs, from a declared value with its source (ours: Ribner a_p, `T145_data/np_d280.txt`). Cite it in `standards/design-standards.yaml`. Keep the 5-15 % band.
  - Importer: emit the flying pack position (cg_offset +29 mm in x on `pwr-001`, noted as the flight setting), or a declared flight trim offset.
  - Do not only move the pack: that passes without the missing physics.
- Owner: hangar core (pull request) + designs data.
- Confidence: high on the cause. The exact post-change margin depends on the implementation.

### H1-4 BOM price checks are stale or missing
- Rows (M, R), 25 `T8.bom.verified`:
  - Too old (14): w04 (38 days), w05 (37), r14 (35), r03, t2, t3, t4, t6, t7, t8, t9 (32), r10, r15, t12 (31).
  - Never verified (11): w06, w09, r01, r05, g02, g03, g04, b04, r11, r13, t10.
- Severity: MAJOR (settle before ordering).
- Evidence: `core/hangar/gates/sourcing.py:99-116` passes when `today - verified.date <= 30` (`standards/gate-thresholds.yaml` `bom_verified_max_age_days`). It reads only `date`, `by`, `method`; no evidence field is required. The importer writes `verified` only if BOM-A.csv has `status == verified`, an http `source_url` and `date_checked` (`core/hangar/importers/dbf_blocks.py`, `bom_block`).
- Cause: (d) needs a fresh page read (or a purchase quote for local lines); (b) then re-import.
- Fix:
  - A fresh page read alone clears an aged line. Update `date_checked` (and price, stock) in `BOM-A.csv`, then re-import.
  - The 11 EST "Local" or allowance lines need a real product URL each, status `verified`, unit price. Without a page they stay FAIL.
  - Each clearance lasts 30 days. Lines dated 11-22 expire 12-23, 11-29 on 12-30, 12-08 on 01-08, 12-18 on 01-18. So re-read every line in one pass, in the week the order is placed (early January), then re-import.
  - The importer must carry `by / date / method / evidence` from BOM-A.csv; today the W36-S1 records on main were hand-set and are lost at each re-import (`T266_report.md` step 3). It also hard-codes `method: browser`.
- Owner: DBF-Combined source, then hangar designs data. The page reads are a separate lane.
- Confidence: high.

### H1-5 Hangar `mass_pred` still has the old formula (the three extra FAILs on the re-import)
- Rows: `T9.claim.CL-A-MASS-PRED`, `.CL-A-MASS-GATE-ROOM`, `.CL-A-MASS-USER` FAIL (R), WARN (M). Cascade SKIP on R: `CL-A-TW-FRESH-PRED`, `-TW-SAG-PRED`, `-WINDOW-PRED`, `-CRUISE-AVAIL`, `-STALL-PRED` (WARN on M for the first four).
- Severity: MAJOR.
- Evidence: R message "mass_pred() missing 1 required positional argument: 'gate'". `core/hangar/calcs/concept_a.py:93-94` returns `basic*gf + over*gate`; `proofs/claims_a1_flight.py:78-80` is `basic*gf/(1-over)` (D-286). On M the stored 1.96253 is the D-283 snapshot.
- Cause: (c) core lags the source.
- Fix: core PR: `def mass_pred(basic, gf, over): return basic * gf / (1 - over)`. Check `mass_itemised` (same file, l.97) against the source, and update its tests. Then commit the re-import. CL-A-STALL-PRED should then run (`function: stall`); not verified.
- Owner: hangar core (pull request) + designs data.
- Confidence: high on the cause; fix not run.

### H1-6 Claims at the retired 1.47 kg reference mass recompute at 1979 g
- Rows (WARN, M and R): `CL-A-TW-FRESH-GATE` (3.06 stored, 2.27), `CL-A-TW-SAG-GATE` (2.70, 2.01), `CL-A-WINDOW-GATE` (23.8, 9.41), `CL-A-STALL` (15.47, 17.95), `CL-A-CG-TRIM-AFT` (27.53, 27.59).
- Severity: MAJOR (stored and recomputed records disagree).
- Evidence:
  - `core/hangar/importers/dbf_claims.py:25` maps `P:req.mass_gate_kg` to `requirements.mtow_g`. The hand-set 1979 replaces 1.47 kg.
  - CG-TRIM: the hangar binds pack mass to `components[pwr-001].mass_g` 273.4; the source uses `mass.pack_g` 270. 22.962 + 273.4 x 29 / 1714.24 = 27.587.
- Cause: (b).
- Fix (remove first): retire the four reference-mass claims in `proofs/claims_a1_flight.py:178-193,313-315` (D-273 retired that mass; the `-PRED` claims check the same things at a heavier, stricter mass). Drop the `mass_gate_kg` to `mtow_g` mapping. Note that `CL-A-STALL` is the only reference stall row that runs on main until H1-5 lands, so land H1-5 first. For CG trim set `pack_g` to 273.4 in `proofs/gen_params_a.py` (it is the drawn pack with its XT90) and re-run `run_all`.
- Owner: DBF-Combined source + hangar core (mapping).
- Confidence: high.

### H1-7 15 wiring rows: "wire leaves the envelopes"
- Rows FAIL (M, R): `T7.wiring.` e-hrn-01, e-hrn-02, e-hrn-03, e-hrn-04, e-hrn-05, e-hrn-06, e-hrn-07, e-hrn-08, e-hrn-09, e-hrn-10, e-hrn-11, e-hrn-12, e-hrn-14, e-hrn-15, hrn-bat (9 to 152 mm).
- Severity: MAJOR.
- Evidence: the importer emits only `from` and `to` (`dbf_blocks.py` `wiring_block`), so `core/hangar/gates/integration.py:44-74` tests a straight line between part centroids. Our CAD routes them inside arms, grooves and cover; exposed lengths are in `cad/out/EXPOSED-WIRING.md` (0.608 strand-m).
- Cause: (b) routes missing in the import. A core limit also applies.
- Fix:
  - Importer: emit `waypoints` from the CAD wire polylines and `route` listing the enclosing parts (arm tubes, conduits, raceway, wing, bay cover, tray).
  - Set `exposed_ok` only on wires the table lists as exposed (E-HRN-01, 12, 13/hrn-bat, 14, 02-05, 07, 08, 10), quoting length and reason.
  - Do not put `exposed_ok` on all 15: it passes any distance (`integration.py:68-70`).
  - Core PR: give `exposed_ok` a `max_length_mm` and fail above it; treat the inside of a closed cover shell as enclosed (only `fuselage_loft` gets that today).
- Owner: hangar core + designs data.
- Confidence: medium. I did not build a routed harness and run the gate; whether cover-enclosed runs pass without the second core change is not established.

### H1-8 Importer hard-codes stale values; planform span 900 mm
- Rows: `T3.planform_matches_geometry` WARN (M, R): declared 220500 mm2 / 900 mm against measured 210811 / 950.
- Severity: MAJOR (every re-import brings the values back).
- Evidence: `core/hangar/importers/dbf.py` `_write_yaml` types in `span: 900`, `max_thrust_n: 8.81`, a MN2212 description and MN2212-era comments; `mtow_g` from the 1.47 kg gate. T-266 re-applied about 200 hand edits. `checks.py:997-1018` collects only the wing and articulated children, so WNG-015/016 are not in the measured wing.
- Cause: (b).
- Fix: importer reads span and chord from `common.B` / `common.C`, thrust from the current prop_a output, description from the source. Declare span 950, chord 245. Core PR: let the planform include declared fixed trailing pieces (WNG-015-L/R, WNG-016) and do not drop the centre strip as detached (cove gap against `strip_gap_tolerance_mm`). Expected measured area near 0.2262 m2; declared full rectangle 0.2328 m2 will still differ by about 3 % because of the drawn elevon-to-strip gaps, so declare the drawn outline or confirm the remaining gap.
- Owner: hangar core + designs data.
- Confidence: high on cause; the PASS after the change is not verified.

### H1-9 Lumped masses exceed the point-mass caps
- Rows FAIL (M, R): `T1.point_mass_location` x2: `hrn-001` 87.1 g = 5.1 % (limit 3 %); `hrn-001` + `hrd-001` 115.0 g = 6.7 % (limit 5 %).
- Severity: MINOR.
- Evidence: `checks.py:648-724`; `design-standards.yaml:36-43`; `plane.yaml:695-713` (hrd-001 27.87 g, hrn-001 87.1 g).
- Cause: (a) in the sense that our source keeps a real 87 g of wiring as one lump. The rule is reasonable.
- Fix: split `HRN-001` in `cad/amodel` into located masses (phase-lead extensions per arm as strict point masses on each `CGE-002` tube; ESC ribbon, sensor leads, servo ties on their hosts), from measured or cited mass per metre times `wire_inventory.json` lengths. Move at least 35.7 g out of `hrn-001` (115.0 - 0.05 x 1714 = 29.3 g for the total; 87.1 - 0.03 x 1714 = 35.7 g for the single item). Importer emits them; `dbf_blocks.PROXIES` updated. Also better CG and inertia. Do not raise the cap.
- Owner: DBF-Combined source + importer.
- Confidence: high on the numbers; the per-wire masses are not established.

### H1-10 Two bought parts have no BOM line
- Rows FAIL (M, R): `T8.bom.line.avn-007`, `T8.bom.line.avn-012`.
- Severity: MINOR.
- Evidence: `cad/out/parts-a.csv:95,98` say "BOM S1"; `BOM-A.csv` S1 exists ($10.19). The importer regex `BOM ([A-Z]\d{2})` (`dbf_blocks.py` `bom_block`, `dbf.py:78`) needs two digits, so S1 and T1-T9 never link.
- Cause: (b) importer bug.
- Fix: both regexes to `BOM ([A-Z]\d{1,2})\b`; re-import. Pass: coverage row PASS. The S1 line also gains `component_ids`.
- Owner: hangar core.
- Confidence: high.

### H1-11 Assembly order rows
- Rows FAIL (M, R): `T7.assembly.once` (duplicated wng-002, wng-003-c, wng-004-l/r, wng-005-l/r); `T7.assembly.touch` (wng-010-r, wng-010-l at step 14).
- Severity: MINOR.
- Evidence:
  - once: `a_assembly_plan.py:53-57` places spar and plugs in bench steps A2b-A5, then again in A2. `core/hangar/importers/_dbf_dump.py:59` drops `ap.BENCH` but not `ap.SPAR_BENCH`.
  - touch: B4 fits stator and rotor together. The rotor's only emitted joint is to the elevon (added later). The stator-rotor contact `E-WNG-6R/L` exists (`cad/model/wing/interfaces.json:657-663`, "not bonded") but the importer drops it as bridging a moving joint. `integration.py:153-163` looks only at `attachments`.
- Cause: (b) for once; (c) for touch.
- Fix: once: `if s[0] not in ap.BENCH and s[0] not in ap.SPAR_BENCH`. touch: core PR: a non-structural "seated_in" relation (schema field, emitted by the importer from the bridging edges) that the touch check accepts. Do not move the rotor to the elevon step to please the gate; that is not how it is built.
- Owner: hangar core.
- Confidence: high for once; medium for touch (field design is a proposal).

### H1-12 Packed aircraft "does not fit" the box
- Rows FAIL (M, R): `T7.transport.packed-airframe` [438, 492, 950] against [1200, 500, 400] mm.
- Severity: MINOR.
- Evidence: the props set the 438 mm; they are drawn at one spin angle (mesh z +-232.6 mm). Turning each prop on its own axis (my script on the M meshes) gives a box of 393.4 x 498.0 x 950.0 mm, which fits. That matches our 0.394 m claim. Without props: 393.4 x 474 x 950.
- Cause: (c): the gate cannot turn a free prop.
- Fix: core PR: transport groups accept a park angle per prop (or evaluate free-spinning props at their best angle). Add a build-guide / flight-card line: turn the props to the parked position before packing (I did not check whether one exists beyond a text search that found none). The 498 of 500 mm margin is 2 mm and no car trunk has been measured; measure it.
- Owner: hangar core; DBF-Combined docs.
- Confidence: high on geometry.

### H1-13 Elevon joints undriven; linkage not checked
- Rows: `T6.undriven.E-WNG-10`, `.E-WNG-11` WARN (M, R); 10 `T1.kinematic_link` not checked.
- Severity: MINOR.
- Evidence: `gates/mechanisms.py:507-510`; `plane.yaml` has no `mechanisms`; the importer flags linkage children `kinematic_link: true` (`dbf.py:614-615`).
- Cause: (b).
- Fix: importer emits two `mechanisms` four-bar entries (servo arm, pushrod, horn from the D-269 CAD) and drops `kinematic_link` on posed parts. This lets T6 and the pose interference check run on the linkage. It may expose new rows; treat those as findings.
- Owner: hangar core.
- Confidence: medium (not built).

### H1-14 Baseline "regressions" on main
- Rows: 12 today (9 on 2026-12-21): `T3.dynamic_modes` SKIP (aerosandbox not installed) and `T8.bom.verified.` r03, r10, r15, t12, t2, t3, t4, t6, t7, t8, t9. The one "improvement" is the old dynamic_modes message disappearing.
- Severity: MINOR.
- Evidence: `M_baseline_check.txt`.
- Cause: (d) ageing plus a missing local package. No design change.
- Fix: clear H1-4; install aerosandbox in the runner; refresh `baseline.json` only after the fixes, never to absorb them.
- Owner: hangar designs data / local setup.
- Confidence: high.

### H1-15 What is not checked, and what data would check it
- Rows: M 246 not checked + 4 n/a; R 250 + 4.
- Severity: NOTE (verification gap).

| Group | M / R | What is missing | How to close |
|---|---|---|---|
| `T2.joint_rf`, rating derived | 119 / 119 | sourced or tested rating. All would pass (lowest RF 3.02, E-WNG-20/21) | coupon tests or cited allowables; mostly (d) |
| `T2.joint_rf`, no rating | 31 / 31: TAPE-FOAM 15, GEL-PAD 6, EPOXY 4, STRAP-VELCRO 3, TAPE-HINGE 2, CLEVIS 1 | capacity | datasheet or pull test |
| `T2.joint_load` | 37 / 37 | placeholder ratings (tape, pad, strap, tie, lens-cap peel; `dbf_ratings.py` `PLACEHOLDER_VIA`, `PEEL_NOT_SOURCED`) | pull coupons; (d) |
| `T2.sim_drop_loads` | 37 / 37 | same ratings | same |
| `T1.kinematic_link` | 10 / 10 | linkage not modelled | H1-13 |
| `T2.fea_strength` | 1 / 1 | 17 printed parts with no OpenCAE run | `plane fea concept-a-reborn --all` (a sim: ask first) |
| `T3.control_authority` yaw | 1 / 1 | `propulsion.spin`, `torque_per_thrust_m` and source | importer (MR/MRP map, KQ 0.0145 m); fix H1-1 first |
| `T3.endurance` | 1 / 1 | `prop_diameter_mm` 228.6, `components[].battery` (2800 mAh, 4S), `flight.cruise_ld` + source | importer |
| `T7.electrical_rating` | 1 / 1 | `max_current_a`, `battery.max_discharge_c` | importer, from prop_a and the pack page |
| `T3.transition_margin` speed | 1 / 1 | `flight.transition_speed_mps` + source | importer, from the SITL parameters |
| `T3.spar_bending` | 1 / 1 | check wants `geometry.lifting_surface` or `wing_panel` and a `tube` generator spar; ours are meshes with a `planform` | core PR: accept `component.planform`, and a declared spar section |
| `T3.dynamic_modes` | 1 / 1 | aerosandbox not installed | install, re-run |
| `T9.claim` | 5 / 9 | M: STALL-PRED (`stall_pred` not registered, fixed on R). Both: HORN-RIB-COUPON, HORN-STALL-STEP, ELEVON-TORSION-COUPON, HORN-STALL-BENCH (no calculation). R adds the H1-5 cascade | coupons and bench stall (TP-18): (d); H1-5 |
| n/a | 4 / 4 | wing loading, cruise/stall ratio, tail volume, elevator trim: fixed-wing-with-tail rules | correct as not applicable |

Adding the missing data may turn rows into FAILs. That is the point of adding it.

## 3. Checked and found sound
- The main-branch design folder matches what T-266 described; the FAIL movement is fully explained by ageing.
- Hangar basic mass equals our CAD basic mass (1714.24 g); 150 of the joint ratings that exist give no failing value (lowest would-be RF 3.02 among the 119 derived).
- `T3.lateral_cg`, `T3.hover_tw` (2.66 at 1714 g; about 2.3 at 1979 g by scaling), pitch and roll control authority (2.33, 3.45) pass. Hover pitch and roll are not invalidated by H1-1 as far as these rows go.
- Prop spin assignment in the build guide matches the ArduPilot X motor order used in `a_plant.py` (my reading of the station map).
- Box claim 0.394 m is right once props are parked.

## 4. Not covered
- No fix was implemented or tried in the hangar; no expected post-fix count is claimed.
- The 806 PASS rows were not reviewed one by one, so there may be more passes on wrong inputs like H1-2.
- `T8.budget` against our $1,983.71 (hangar costs $1421.16 goods only) was not reconciled.
- Seller pages were not re-read (other lane).
- Whether routed harnesses pass the wiring gate (H1-7); the per-wire mass split (H1-9).
- Effects of the cant fix on collisions, assembly, FEA, prop clearances and SITL (H1-1).
- Hangar pytest not run. No simulation or FEA run.
- The R description text and other R-only data differences beyond the validate rows.

## Appendix: baseline check on R

```
# Baseline check

**Result:** FAIL (concept-a-reborn)

## concept-a-reborn  (`designs/concept-a-reborn`)

Known results: 300 (FAIL 51, SKIP 249). Unchanged: 278. Regressions: 23. Improvements: 5.

### Regressions

| check_id | status | message | reason |
|---|---|---|---|
| T3.dynamic_modes | SKIP | did not run: T3.dynamic_modes aerosandbox not installed; run: python -m pip install aerosandbox (dynamic modes not computed) | did not run |
| T8.bom.verified.r03 | FAIL | r03: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.r10 | FAIL | r10: verified 31 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.r14 | FAIL | r14: verified 35 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.r15 | FAIL | r15: verified 31 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t12 | FAIL | t12: verified 31 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t2 | FAIL | t2: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t3 | FAIL | t3: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t4 | FAIL | t4: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t6 | FAIL | t6: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t7 | FAIL | t7: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t8 | FAIL | t8: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.t9 | FAIL | t9: verified 32 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.w04 | FAIL | w04: verified 38 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T8.bom.verified.w05 | FAIL | w05: verified 37 days ago by DBF-Combined BOM-A.csv @ 1b61b327 (limit 30 days) | not in baseline |
| T9.claim.CL-A-CRUISE-AVAIL | SKIP | input CL-A-MASS-PRED has no confirmed value | not in baseline |
| T9.claim.CL-A-MASS-GATE-ROOM | FAIL | calculation CALC-A-MASS-PRED raised TypeError: mass_pred() missing 1 required positional argument: 'gate' | not in baseline |
| T9.claim.CL-A-MASS-PRED | FAIL | calculation CALC-A-MASS-PRED raised TypeError: mass_pred() missing 1 required positional argument: 'gate' | not in baseline |
| T9.claim.CL-A-MASS-USER | FAIL | calculation CALC-A-MASS-PRED raised TypeError: mass_pred() missing 1 required positional argument: 'gate' | not in baseline |
| T9.claim.CL-A-STALL-PRED | SKIP | input CL-A-MASS-PRED has no confirmed value | not in baseline |
| T9.claim.CL-A-TW-FRESH-PRED | SKIP | input CL-A-MASS-PRED has no confirmed value | not in baseline |
| T9.claim.CL-A-TW-SAG-PRED | SKIP | input CL-A-MASS-PRED has no confirmed value | not in baseline |
| T9.claim.CL-A-WINDOW-PRED | SKIP | input CL-A-MASS-PRED has no confirmed value | not in baseline |

### Other changes (not improvements: this design also has regressions; do not lock these in yet)

| check_id | status | message | reason |
|---|---|---|---|
| T3.dynamic_modes | SKIP | no main wing found among declared lifting_surface components | no longer present |
| T8.bom.verified.r14 | FAIL | r14: verified 31 days ago by DBF-Combined BOM-A.csv @ a77e7de4 (limit 30 days) | no longer present |
| T8.bom.verified.w04 | FAIL | w04: verified 34 days ago by DBF-Combined BOM-A.csv @ a77e7de4 (limit 30 days) | no longer present |
| T8.bom.verified.w05 | FAIL | w05: verified 33 days ago by DBF-Combined BOM-A.csv @ a77e7de4 (limit 30 days) | no longer present |
| T9.claim.CL-A-STALL-PRED | SKIP | calc function 'stall_pred' is not registered | no longer present |

```
