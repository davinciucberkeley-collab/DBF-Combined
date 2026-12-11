# T-115 / D-272 mass options to restore CL-A-STALL-PRED (scout, 2026-12-02)

Status: scout record. Nothing was applied. No option is picked. Every number is EST unless a file is cited. Local files only; no URL was opened.
Template note: knowledge/TEMPLATE-*.md does not exist in this checkout (knowledge/ holds only four dated notes), so this file follows the output format in the brief.

## 0. How many grams are needed (replicated)
- Claim: 1.3 sqrt(2 m g / (rho S CLmax)), rho 1.20, g 9.807, S 0.22, CLmax 0.75, limit 18.00 (claims_a1_flight.py L288-300). m = basic x 1.1174 + 0.048 kg (CALC-A-MASS-PRED).
- Basic 1.693578 kg (sitl/cad_mass.json) gives 18.0235 m/s.
- Bisecting that formula, 18.000 m/s is reached at basic **1.68905 kg, i.e. a cut of 4.53 g**, not 4.0 g. (18.0235 -> 18.000 is -0.131 % in speed, -0.261 % in mass, -5.07 g predicted, /1.1174 = 4.53 g basic.) The brief's 4.0 g may use another rounding; plan on **>= 4.6 g to pass, 6-8 g for a margin**. Please confirm which figure the claim run uses.
- Sum of PARTS masses (a_model.PARTS) = 1693.48 g vs cad_mass.json 1693.58 g (0.1 g difference, not traced).

## 1. Options, ranked by grams saved per re-verification cost
Cost scale used for ranking: 0 = arithmetic regeneration only; 1 = minutes (gates, run_all); 3 = one FEA mesh level (about 1 h) plus gates; 5 = FEA ladder or modes/vibration re-run plus gates. All options are print, hand or paper changes: $0 and no new purchases unless stated.

| Rank | Option | g saved (aircraft) | Cost | Fabrication / cost neutral |
|---|---|---|---|---|
| 1 | O1 splice allowance 30 -> 20 mm | 1.0 (1.5 at 15 mm) | 0 | yes / yes |
| 2 | O2 bay cover AVN-008 sheet 0.5 -> 0.4 mm | 3.65 (3.0 roof only) | 1 | yes if the sheet is stocked (not found) / not found |
| 3 | O3 cup lead-collar OD 14 -> 12.4 mm | 2.4 (EST, 0.6 g per cup) | 3 | yes / yes |
| 4 | O4 cup sleeve and web mouth shortened 25 -> 20 mm (embed 25 -> 20) | 5.7 (4.8 cups + 0.9 arm tubes) | 5 | yes / yes |
| 5 | O5 narrow the added web extension to a keel about 20 mm wide | 1.8 (EST) | 5 | yes / yes |
| 6 | O6 sleeve OD 15.8 -> 14.4 mm | about 0.8 net (3.6 gross) | 5 | yes / yes |
| 7 | O7 cantilever corner radius 6 -> 9 mm | 0.8 (EST) | 3 | yes / yes |

Combinations (arithmetic only): O1+O2 = 4.65 g (0.1 g over the need, no margin); O1+O2+O3 = 7.05 g; O2+O4 = 9.4 g; O1+O2+O3 vs O4 alone (5.7 g) trade cost 4 against cost 5.

### O1 Splice allowance 30 -> 20 mm (HRN-001 phase-lead extensions)
- Grams: hrn_items() (electrical.py L1739-1745) adds 30 mm per strand to the CAD route beyond the 0.10 m stock lead. 12 strands x 0.010 m x 8.6 g/m (WIRE_G_PER_M[18], EST) = **1.03 g**; to 15 mm 1.55 g. Total phase-extension line is 46.2 g (5.37 m).
- Re-run: regenerate HRN_ITEMS / cad_mass.json, run_all (prop rm_ohm moves about 0.3 mohm). No FEA, no 3-D gate (strands are drawn on the CAD route; the overlap is not drawn), no flutter, no vibration.
- Risk: the 12 splices use 15 mm heat-shrink (HRN_ITEMS line 2), so 30 mm is probably overlap plus strip lengths; 20 mm is about the minimum for a solder lap on 18 AWG (my judgement, no source opened). This lowers the prediction, not necessarily the real wire used.
- Neutral: fabrication yes; cost yes.

### O2 Bay cover AVN-008 0.5 -> 0.4 mm
- Grams: AVN-008 is 18.27 g (printed_mass.json). From the cover_mass_g() terms I computed: annex roof 10.0 g, main arch 5.17 g, end walls 3.25 g (sum 18.4 g, 0.1 g above the listed value; volume x 1.27 g/cm3, COV_T 0.0005 m). Thickness-proportional: x0.8 = **-3.65 g**; roof and arch only: -3.04 g. The E2 annex recut added about 3.66 g (14.61 -> 18.27), so 0.4 mm cancels the growth.
- Re-run: collide_a, collide_glb_a and a_assembly (clearance only improves by 0.1 mm; gate must be run once), run_all. Not touched: FC, AVN-011, pads, wedges (the cover is bonded to the skin with foam tape and ties, a_edges E-AVN). FEA no; flutter not expected (cover is on the wing at x 22-114 mm, y -100..27; whether flutter_d205 carries its mass was not checked); vibration: cover is not on the soft-mount node but it encloses it; its own panel modes were not analysed anywhere I read. Cheap to test on the first print.
- Risk: COV_T 0.5 mm is already labelled "vacuum-formed sheet, EST design value; thinning at the draw not modelled" (electrical.py L270). At 0.4 mm the draw thins corners further; cracking and stiffness unknown. Availability of 0.4 mm PETG sheet: not found, BOM-A.csv has no cover sheet line (grep "vacuum|PETG sheet|cover": only the P01 motor row matched).
- Neutral: process same; cost not found.

### O3 Cup lead-collar OD 14 -> 12.4 mm
- Why: when the arm went 12 -> 10 mm the collar bore went to 10.2 but its outer radius stayed 7.0 mm (wing.py L1371), so the wall is 1.9 mm (D-198 / T-083 had 1.0 mm). Same pattern as the sleeve.
- Grams: collar y 3.5..20.5 (17 mm) plus 0.8 mm end cap (wing.py L1371-1372). Annulus area drops pi(7.0^2 - 6.2^2) = 33.3 mm2 x 17 = 566 mm3, cap 27 mm3; 593 mm3 x about 1.0 g/cm3 effective (cup 11.57 g over about 11.7 cm3 solid, my estimate of the cup volume) = about 0.6 g per cup, **2.4 g for four**. Effective density is an estimate; recompute with t115_printed_mass.py CGE-003.
- Re-run: cup FEA, one level (fea_arm.py with CUP radii parameter; the collar-to-plate web loop uses rc = 0.0070 hard-coded in cup_web_loop, wing.py L71, must change with it), T115 hot-spot ladder only at the sleeve-end step (that spot, (-4.4, 3.5, 7.7), was still rising at 0.08 mm, so one level may not close it); arm_cup_checks (no row depends on the collar); collide_a / glb / a_assembly (heat-shrink sleeve at the collar, HRN_ITEMS 5.0 g line); no flutter; vibration only through the cup mass (-0.6 g at the arm tip, tap test).
- Risk: the collar carries part of the plate cantilever stiffness in the CAD FEA; 1.1 mm wall near the 2 mm fillet prisms is untested. The converged cup utilisation has room (S2 0.56-0.70, F1 0.30-0.37, T115_cup_fea.md FINAL).
- Neutral: yes, yes.

### O4 Shorten the cup sleeve and web mouth, embed 25 -> 20 mm
- Grams: the sleeve and the web now run to y = -25 (CUP_WEB_Y0 = -0.025, sleeve tube from y -25, wing.py L1353-1355). Moving the mouth to y -20 removes per cup 5 mm x (sleeve annulus 114.4 mm2 + web 33 x 4.2 = 138.6 mm2) = 1265 mm3, about **1.2 g per cup, 4.8 g for four**, plus fillet prisms (not counted). The arm tubes shorten by 5 mm per end: 45.2 g/m (25.0 g / 0.5525 m) x 0.010 m x 2 tubes = **0.9 g**. Total **5.7 g** (EST).
- Re-run: arm_cup_checks.py with EMBED 0.025 -> 0.020 (it writes its own .md; run on a copy). By hand from its formulas: strike S2/S3 bond shear 0.94 -> 1.27 MPa against the EST 2.0 MPa allowable, MS +1.14 -> +0.57 (tau_tors ~ 1/L, tau_pair ~ 1/L^2; no coupon exists, E-FIN-13 is EST). Cup FEA one level minimum (geometry change at the sleeve mouth, previously the singular corner location, so a ladder is prudent); fea_arm whole-arm run; 3-D gates (TUBE_HL, arm part lengths, cup, exposed-wire table, collision GLB, drawings and build guide text "25 mm embed"); modes: iter3 arm modes 35.5-46 Hz and tap-test band 32-50 Hz (arm_cup_checks s4); vibration: the FC soft-mount translation is 40 Hz EST with 1.3 % margin, and arm modes sit at 34-46 Hz, so any arm-mode shift needs the sweep re-run. Flutter no.
- Risk: highest of the list. Bond margin halves on an EST allowable; the FC vibration margin is touched indirectly; many generated files change.
- Neutral: yes, yes (a shorter tube is a shorter cut).

### O5 Narrow the web extension (y -25..-16.5) to a keel
- Grams: that strip is 8.5 x 33 x 4.2 = 1178 mm3 (about 1.1 g per cup; the cup grew +1.09 g, T115_cup_fea.md FINAL). The 2 mm fillet footprint needs about 15.8 + 2 x 2 = 19.8 mm of keel, so width 33 -> 20 saves 39 %: 460 mm3, about 0.45 g per cup, **1.8 g** (EST).
- Re-run: cup FEA ladder (0.3 / 0.2 / 0.12 mm, about 3-4 h); T115_cup_fea.md lists "narrower keel, a taper" as not tested. 3-D gates; no flutter; vibration negligible.
- Risk: the full-width web was added to remove the singular corner at the web end; a keel creates new side-edge corners at the sleeve. High chance of a repeat of the singular ladder.
- Neutral: yes, yes.

### O6 Sleeve OD 15.8 -> 14.4 mm (CUP_RO 7.9 -> 7.2)
- Grams: gross pi(7.9^2 - 7.2^2) = 33.2 mm2 x 28.5 mm = 946 mm3, 0.9 g per cup (3.6 g). But with RO 7.2 the sleeve crest is at x -7.2 and the web face is at -7.8 (gap 0.6 mm); the T115 trial at 7.2 raised cup stress 3.9 -> 25 MPa (wing.py L36 comment). To keep the crest in the web the face must move to x -7.0 (+0.8 mm over 33 x 28.5 mm = +752 mm3, +0.75 g per cup), so **net about 0.2 g per cup, 0.8 g total**. Not worth its cost.
- Re-run: cup FEA ladder, arm_cup_checks (sleeve hoop row, 2.8 mm wall -> 2.1 mm), gates.
- Neutral: yes, yes.

### O7 Cantilever plate corner radius 6 -> 9 mm (CUP_R)
- Grams: 4 corners x (9^2 - 6^2)(1 - pi/4) = 9.7 mm2 each x 5 mm = 48 mm3 per corner, **0.2 g per cup, 0.8 g total** (EST, the +y corners; the -y corners sit on the 4.2 mm web).
- Re-run: cup FEA one level (edge distance to the M3 bolts at r 17 on the diagonals, bolt centres 12 mm from axes; corner at (22.5, 16.5)), gates.
- Neutral: yes, yes.

## 2. Candidates checked and not carried as options
- Phase leads 18 -> 20 AWG: about 14.5 g by my arithmetic (copper 0.519 vs 0.823 mm2; 20 AWG ETFE g/m not sourced), but phase resistance rises about 1.58x (+10 mohm of Rm 0.106), the already failing cruise-time claim (193.7 vs 201.6 s) worsens, motor current in the model is up to 24.9 A (I_MOTOR_MAX, T083 report), and it reverses the AM-071 M-4 fix (20 AWG -> M22759/32-18, AM071_harness.md L12). No ampacity source was opened. Not recommended as a candidate.
- Battery path 12 -> 14 AWG (HRN_ITEMS line 3, 24.5 g, 0.645 m of conductor at 38 g/m): about 8 g by arithmetic, but it lands on the FC BAT-IN / BAT-OUT pads (the soft-mount node, excluded by the brief) and carries pack-level current. Excluded.
- Hardware lump HRD-001 27.87 g ("screws, nuts, epoxy fillets, paint", base 40 g EST frozen D-185, MASS-GATE.md L46): not itemised in anything I read, so no grams can be claimed. A bottom-up fastener count would change the accounting, not the aircraft. Modelled fasteners are only 2.13 g (HWC-001/002/003). Fastener sizes: nothing large to downsize; cup X-mount screws (16 x M3x14 + nyloc) are inside the lump (BOM R05).
- X-mounts PRP-006 (9.2 g each, 36.8 g for four): mass is "CALC, aluminium EST" (propulsion part table; T083_report L192). The SunnySky page weight 67.5 g is used for the motor; whether it already includes the mount is not found. Worth weighing on the first order (Order 1 approval 1-4 Dec); no grams claimed here. Drilling or removing the mount is a vendor-part change and a thrust load path (FEA models it as two 7 x 41 mm bars): not scouted.
- Over-strength printed parts: no row above MS +1 found for GER-001, CGE-007, CGE-008 or AVN-008 in structures/*.md, proofs/out/CHAIN.md (only the cup head pull-through, MS +14.8 / +1.53, and cup bond +1.14). The MS list in CHAIN.md has most arm, rib and bond rows at +0.06 to +0.64. No strength-margin trim found outside the cup.
- Cup web thickness / cantilever thickness: cantilever plate bending is the weakest cup row (CL-A-MS-CUP-PLATE MS +0.36), so 5 -> 4 mm fails (about x1.56 stress, 10.9 vs 9.5 MPa interlayer). Not an option.
- Excluded by the brief: elevon mass / lead, FC, AVN-011, pads, wedges (AVN-013 0.35 g), CLmax, 18 m/s, 1.3, growth factor.

## 3. Files read
- redesign/qp/A/cad/amodel/printed_mass.json
- redesign/qp/A/mechanism/out/T115_cup_fea.md
- redesign/qp/A/sitl/cad_mass.json
- redesign/qp/A/proofs/claims_a1_flight.py (lines 270-320)
- redesign/qp/A/cad/amodel/wing.py (grep: CUP_* constants, cup prisms L1353-1372, ARM_OD)
- redesign/qp/A/cad/amodel/electrical.py (hrn_items L1739-1763, cover_mass_g L410, COV_/AN_ constants, WIRE_G_PER_M L1629, HRD-001 L1027-1029)
- redesign/qp/A/structures/arm_cup_checks.md and arm_cup_checks.py (EMBED, bond formulas)
- redesign/qp/A/MASS-GATE.md (fallbacks L104, L46, L57)
- redesign/qp/A/BOM-A.csv (grep P01, R05, cover)
- redesign/qp/A/mechanism/out/T115_impl.md, T115_report.md, T022b_impl.md, T067_mass_audit.md, T083_report.md, AM071_harness.md (grep lines only)
- redesign/qp/A/mechanism/out/T115_impl_data/t115_printed_mass.py
- redesign/qp/A/mechanism/out/T077_data/t077_mass_audit.py (BASIS table)
- redesign/qp/A/cad/out/parts-a.csv, redesign/qp/A/proofs/out/CHAIN.md (grep MS rows), sitl/cad_mass.py
- Python (import-only, no file written): a_model.PARTS masses, electrical.HRN_ITEMS and cover_mass_g terms, stall bisection
