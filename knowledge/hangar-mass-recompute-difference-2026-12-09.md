# Hangar claim recompute vs our stored values at requirements.mtow_g = 1963 (T-204, scout)

Scout, 2026-12-09, read-only. No TEMPLATE-*.md exists in knowledge/ (ls), so this follows the structure in the task brief (items 1 to 5, "not checked" list). Options and facts only; nothing picked. HANGAR = dbf-hangar @ 15e2ac5 (design/concept-a-reborn/reimport-d284). OURS = DBF-Combined redesign/v1.

## Bottom line
- Cause: the 15.8 g is not a part mass. The 139 component masses are identical on both sides (1714.24 g). The importer maps our params-A.json `req.mass_gate_kg` (1.47 kg, the retired weigh-in gate) to the hangar's `requirements.mtow_g` x 0.001 (dbf_claims.py:25). The overrun term of the mass formula, `overrun_frac x gate`, therefore changed from 0.032 x 1.47 = 47.04 g to 0.032 x 1.963 = 62.82 g: +15.78 g = 1.97831 - 1.96253 kg. Cruise and stall differences follow from that mass alone.
- Which side is right: the hangar arithmetic is correct for its input, but the input is not what the formula means. In our chain the 3.2 % build-overrun allowance is a fixed 47 g (MASS-GATE s4, params-A.json overrun_frac note) tied to the old 1.47 kg gate, not to the predicted mass; setting the gate to 1.963 double-counts about 15.8 g of the aircraft. Our 1.9625 kg is the documented formula. Caveat (a decision, not mine): the overrun allowance itself is "UNVERIFIED" (params-A.json status), so whether it should scale with mass is open.

## 1. Hangar side: how each value is recomputed
| Claim | Calc id and function | Inputs | file:line |
|---|---|---|---|
| CL-A-MASS-PRED / MASS-GATE-ROOM / MASS-USER | CALC-A-MASS-PRED, `mass_pred(basic, gf, over, gate) = basic*gf + over*gate` | basic P:mass.basic_cad_kg 1.71424; gf 1.1174; over 0.032; gate = CL-PDL-REQ-MASS-GATE-KG | calcs/concept_a.py:77-78; designs/concept-a-reborn/claims.yaml:3083-3105 (inputs 3089-3092, stored input gate 1.47 at 3102), params at claims.yaml:6-30 |
| gate | CALC-PDL-REQ-MASS-GATE-KG, `scale_value(v, k)` = mtow_g x 0.001 | v = P:requirements.mtow_g; k 0.001 | claims.yaml:2287-2307; calcs/concept_a.py:266-267; importer map core/hangar/importers/dbf_claims.py:25; plane.yaml:21 (`mtow_g: 1963`, inline comment still says 1.47 kg gate) |
| CL-A-CRUISE-AVAIL | CALC-A-ENDURANCE, `endurance(...)`: usable = Ah x V x 0.9 x 0.8; cruise_s = (usable - E_hover - E_trans - E_climb)/P_cruise; E_trans = 1.56 Wh x (m/1.37)^1.5, E_climb = 0.29 x (m/1.37), P_cruise = 179.9 W x (m/1.37)^0.58, hover power from prop model at m | m = CL-A-MASS-PRED, all else constants | calcs/concept_a.py:133-141; claims.yaml:4115-4200 (m at 4131), claim 4250-4269 |
| CL-A-STALL-PRED | CALC-A-STALL-PRED, `stall(m,g,rho,s,cl,k)` = k sqrt(2 m g/(rho s cl)) | m = CL-A-MASS-PRED; g 9.807; rho 1.2; S 0.2262; CLmax 0.75; k 1.3 | calcs/concept_a.py:147-149; claims.yaml:4330-4380 (m at 4336) |
| CL-A-STALL | CALC-A-STALL, same function | m = CL-PDL-REQ-MASS-GATE-KG (the gate, not the prediction); same other inputs | claims.yaml:4281-4325 (m at 4287); stored 15.471 at gate 1.47 |
| T3.mass | plain sum of plane.yaml component mass_g vs mtow_g | components only | core/hangar/checks.py:1117-1120 |

- plane.yaml has no quantity field (keys seen: description, geometry, id, manufacturing, mass_g, material, planform, position, propulsion, type). Each physical item (4 motors, 4 props, hardware lines, harness lines) is its own component with its own mass_g; nothing is multiplied. Sum of all 139 components = 1714.24 g (T204_data/t204_sum.py, output in T204_data/masses.json; T203 validate prints "1714 g vs 1963 g"). Wires, harnesses, fasteners and adhesive are counted only if they are components in PARTS; there is no separate allowance line in the hangar sum. The growth factor 1.1174 and the overrun are applied only in claim CALC-A-MASS-PRED, never in plane.yaml.
- Recompute: 1.71424 x 1.1174 = 1.915485; + 0.032 x 1.963 = 0.062816; = 1.978301 (validator says 1.9783078: the stored growth_factor has more digits). T204_data/t204_recompute_out.txt reproduces the hangar's validate numbers exactly with the hangar function file (copied to scratch, not imported from the tree): gate 1.47 -> 1.9625318 kg, cruise 207.7399 s, stall-pred 17.87587 (our stored values); gate 1.963 -> 1.9783078 kg, 203.4958 s, 17.94758 (the validate_1963 values); gate 2.163 -> 1.9847078 kg, 201.7856 s, 17.97658 (the earlier 2163 run: 1.98471 / 201.79 / 17.9766). CL-A-STALL at gate 1.963 -> 17.87800 (validate: 17.878).

## 2. Our side: where 1.9625 kg comes from
- basic 1.71424 kg = `mass_basic_kg` in redesign/qp/A/sitl/cad_mass.json (sum of `a_model.PARTS[*].mass_g` over 139 parts, script redesign/qp/A/sitl/cad_mass.py:14-22; the file name cad_mass.json is in sitl/, not cad/out/) -> params-A.json "mass.basic_cad_kg" (line 313-318 region).
- growth 1.1174 (params-A.json mass.growth_factor) and overrun 0.032 (mass.overrun_frac), gate = params-A.json `req.mass_gate_kg` 1.47 (params-A.json:18-19; note: A-P1 / MASS-GATE s8 (D-190) weigh-in gate, 0.01-kg step under the 1.478 kg window limit).
- Formula: redesign/qp/A/proofs/claims_a1_flight.py:75-79 (`inputs ... "gate": "P:req.mass_gate_kg"`); value 1.9625318 kg in proofs/out/CHAIN.md:102 and :138 (shown as 1.963 kg). 1.71424 x 1.1174 + 0.032 x 1.47 = 1.915485 + 0.04704 = 1.962525 (stored 1.96253178).
- Components by part: identical to the hangar list below.

## 3. Part-by-part reconciliation
Script T204_data/t204_sum.py compared plane.yaml `components[].mass_g` (uppercased id) against `a_model.PARTS[].mass_g` (imported from OURS redesign/qp/A/cad, read-only, no bytecode written):
- Hangar components 139, sum 1714.24 g. Ours PARTS 139, sum 1714.24 g. Differences: 0 (no part with a different mass, none on one side only). Per-part values: T204_data/masses.json.
- Suspects checked: avn-007 silicone pads 0.25 g and avn-012 spacers 0.08 g are on both sides at those values; no solder / adhesive / paint allowance line exists on either side beyond what PARTS holds; quantity is not an importer issue (no quantity field, one component per physical item); no part is double counted (same ids and masses both sides); rounding per part: none (values equal to 1e-9).
- Therefore the component-mass explained difference is 0 g; the whole 15.78 g (1978.31 - 1962.53 g) is the gate term: 0.032 x (1.963 - 1.470) kg = 15.78 g. Unexplained remainder: 0.00 g (rounded; 0.0002 g left from 1963 vs the exact 1.963).

## 4. Which side is right, and consequences if the hangar figure were right
- Evidence for ours: MASS-GATE formula says overrun = 3.2 % of the gate (K09-L ratio 84/2600, params-A.json overrun_frac note: "48 g"), i.e. a fixed allowance that came with the 1.47 kg gate. The gate was retired as a design limit by D-273 (claims_a1_flight.py:102, 106), so the term is now a constant 47 g in our chain. The importer's mapping of the gate to mtow_g (dbf_claims.py:25) predates D-273 and links a requirement (take-off limit) to an allowance (build overrun). Evidence for the hangar: it is internally consistent (design.set on mtow_g flows into claims, claims.yaml:2306 "so design.set flows into the claims"). Neither mass is a weighed value; both are EST.
- If 1.9783 kg were the right mass (my recompute, our formulas, nothing else changed):
  - CL-A-STALL-PRED 17.948 vs 18: margin 0.29 % (0.052 m/s); ours 0.69 % (0.124 m/s). Passes.
  - CL-A-CRUISE-AVAIL 203.50 s vs need 201.58 s (CL-A-CRUISE-NEED stored 201.5776): margin +1.92 s = +0.95 %; ours +6.16 s = +3.06 %. Passes.
  - Largest mass that still passes (same formulas, bisection, T204_data/t204_recompute_out.txt): stall 1.9899 kg, cruise 1.9855 kg. Room above 1.9783: 11.6 g stall, 7.2 g cruise (above 1.9625: 27.4 g and 23.0 g).
  - Other calculated claims on CL-A-MASS-PRED: TW-PRED / WINDOW-PRED (claims.yaml:3517), CALC-A-CUTS (3114): mass_gate_room 1.978 vs 2.163 -> margin 8.6 % (ours 9.3 %). Not re-evaluated in detail.
  - Thin claims depending on mass in docs/audits/2026-12-08-sensitivity.md: CL-A-STALL-PRED (+0.7 %, line 31 and 211; break-even mass +1.4 %), CL-A-CRUISE-AVAIL (+3.1 %, line 36 and 210; break-even mass +1.2 %), CL-A-MASS-GATE-ROOM / WINDOW-MASS (+9.3 / +10.2 %, lines 43-44), CL-A-TW-*-PRED. Other 5 %-band items (SERVO-COLD, PROP-RPM, YAW-MODEL, TIPOVER) are not calculated from mass in the chain; the SITL / FE / landing results stored at 1.9625 kg (landing 20.35 vs 22 mm, pitch use 0.50, vibration 25.11, gain margin 2.13, CL-A-MASS-PRED-based runs) would be 0.8 % light if the hangar mass were right: not re-run, not estimated.
  - Hangar-side side effect: other claims that take the gate as mass (CL-A-STALL 15.47 -> 17.88, CALC at claims.yaml:3433 window / TW at the gate mass, 4287) now evaluate at 1.963 instead of the 1.47 reference; this is why T203 saw CL-A-STALL change from PASS 15.47 to WARN 17.878.

## 5. Cruise and stall: other inputs
- Fully explained by the mass difference. The recompute above uses our exact stored inputs (taken from the hangar claims.yaml input_values) and reproduces our stored cruise (207.7399 s) and stall (17.87587) at gate 1.47 and the hangar's 203.4958 / 17.94758 at gate 1.963. Both sides use identical: S 0.2262 m2 (claims.yaml:4349 region, input_values.s), CLmax 0.75, rho 1.2, g 9.807, k 1.3; battery pack_ah 2.8, pack_v 14.8, floor 0.9, reserve 0.8 (usable 29.8368 Wh); hover_s 161.7; trans_wh_ref 1.56, climb_wh_ref 0.29, cruise_w_ref 179.9, ref_mass 1.37, exponents 1.5 / 0.58; prop kv 880, rm 0.106, i0 0.5, derate 0.93, cant 17, download 0.97, esc_eff 0.98, ctrl_margin 1.1. The only differing input is m (1.96253 vs 1.97831 kg). Cruise differences by mass: hover power 310.78 -> 314.51 W, cruise power 221.60 -> 222.63 W.
- Caveat: the hangar's `flight.cl_max` (0.75) and `air_density` (1.2) in plane.yaml:25-27 are mapped to claims inputs by PDL_MAP (dbf_claims.py:21-23) and equal ours; S and battery energy are in claims.yaml constants, not in plane.yaml.

## Not checked
- Whether `design.set requirements.mtow_g` flows into other gate-mass claims (TW-FRESH/SAG-GATE, WINDOW) beyond the five listed rows; only the five rows plus CL-A-STALL were recomputed.
- Our proof chain (run_all) was not re-run; stored sim / FE / landing claims were not re-evaluated at 1.9783 kg.
- Whether the 3.2 % overrun should scale with mass (MASS-GATE s4 original) in the source document: MASS-GATE doc not opened.
- Vendor masses and the 41.6 g EST cuts; BOM, CG at the hangar mass.
- hangar `plane validate` was not re-run by me (used T203_data/validate_1963.txt); recompute used a scratch copy of calcs/concept_a.py.
