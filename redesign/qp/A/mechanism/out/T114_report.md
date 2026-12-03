# T-114 / D-271 report: PARTIAL (paused by the coordinator, 2026-12-02). Not committed. No sims run.

## Done (files changed)
Step 3 (mass, flutter) and part of step 4 (CAD data); nothing of steps 1, 2, 5 is done.

| File | Change |
|---|---|
| redesign/qp/A/cad/amodel/electrical.py | HORN_HOLE_D = #58 1.0668 mm; ARM_HOLE_D = 1.90 mm (both D-271 comments); new HORN_CF_T 0.5, HORN_CORE_T 1.0, RHO_CF_SHEET_; new horn_skin_line / horn_cheek_profile / horn_rib_profile / horn_cheeks_mass_g; horn_mass_g now core (1.0 mm head+blade + 2.0 mm rib); old duplicate poly_area removed; part MEC-004 text updated; new part MEC-009-R/L (two 0.5 mm CF cheeks, 0.29 g each horn); edge MEC-009 -> MEC-004 (epoxy); pin-edge text; build_mech draws core 1.0 mm, rib 2.0 mm, two cheek prisms; arm prism name. horn_profile() is kept unchanged (linkage_loads_check and elevon_sweep_collision still use it). |
| redesign/qp/A/cad/amodel/wing.py | ELEV_SKIN_PLY, ELEV_GLASS_DM_G 5.7, ELEV_MASS_G; WNG-006-R/L mass 6.7 -> 12.4 g (EST), material "XPS foam + 1080 glass / epoxy skin". k9.elevon (shared module) not touched, so the CAD elevon is still the foam shape (skin is undrawn, like the wing straps). |
| redesign/qp/A/cad/amodel/printed_mass.json | MEC-004-L/R 0.95 -> 0.73 g (new CAD core volume x the old 0.95/0.9756 print basis). This file is normally written by mechanism/out/T077_data/t077_write_printed_mass.py: re-running that script would overwrite it. |
| redesign/qp/A/cad/parts_links_a.py | MEC-004 text; new MEC-009 -> T2, T4; WNG-006 -> R01, T3, T4. |
| redesign/qp/A/cad/a_assembly_plan.py | step D3 now includes MEC-009-R/L. |
| redesign/qp/A/mechanism/out/T114_data/t114_flutter.py, flutter_t114.md, flutter_stdout.txt | flutter re-run, elevon 12.4 g, lead 10.0 g. |

Only check run: python import of electrical / wing (MEC-004 0.73 g, MEC-009 0.29 g, WNG-006 12.4 g, ARM_HOLE_D 1.90 mm, HORN_HOLE_D 1.0668 mm). The CAD export and the gates have NOT been run on the new geometry; a coincident-face contact between core, cheeks and rib (at the skin line) is unchecked in collide_a.

## Blocking finding (step 3): flutter now FAILS with the glass skin at the 10.0 g lead
flutter_t114.md (me 12.4 g, EST; the model keeps its CG convention 0.35 x elevon chord, so the CG shift of the skin is not modelled). Limit: no instability at 28.8 m/s.
- B hot 50 C: kd FAIL (onset 27.0 m/s), nom FAIL (28.5), hi PASS (31.0). Was PASS 35.5 / 38.0 / 41.5.
- C nominal: PASS 32.0 / 34.0 / 37.0 (was 39.5 / 42.0 / 47.0).
- D cold: PASS 39.5 / 42.5 / 47.0.
- E half-filled damper: FAIL 21.5 / 22.5 / 24.5 (was PASS 29.5 / 31.5 / 34.5).
- A no damper: FAIL, as before.
So CL-A-FLUTTER-ELEVON-HOT and CL-A-FLUTTER-HALF would newly fail at 12.4 g and 10.0 g lead. Not applied: params gen_params_a.py flutter values still hold the old 6.7 g run. Choices for the conductor (mass / design decisions, not mine): more lead, a lighter skin (1 ply), or a re-derived elevon mass. Static balance: no stated rule in the claims or requirements (FLUTTER.md recommended 1.5 x the CG-on-hinge amount; T-077 p8 cut the lead to 10.0 g on a passing flutter re-run). With 12.4 g the CG-on-hinge lead is about 15.6 g by my arithmetic (EST, elevon CG about 0.42 of chord with the glass at mid-chord, not the script's 0.35). Lead strip NOT resized; lead stays 10.0 g. cad_mass.json (sitl/cad_mass.py) not regenerated, so the "CAD 1.370e-05" figures in the flutter header are stale.

## Not done
- Step 1: linkage_loads_check.py (cell, foam share, strap bond, CF bearing / shear-out, superseded record) not edited and not re-run; elevon_linkage.py / linkage kinematics not re-run (free play with the new holes expected about 0.89 deg by hand: 0.419 + 0.446 + 0.028; not run).
- Step 2: claims_a2_struct.py, gen_params_a.py, explain_a.py: untouched. New claims CL-A-ELEVON-SKIN-HOLD / -STALL, CL-A-HORN-STRAP-STALL not added. Every number per claim (value, limit, margin) is "—".
- Step 4: a_build_steps.py (elevon skin layup before the hinge step C2, straps and cheeks at D3, drill sizes #58 and 1.90 mm, still says #48 / reamed 1.1) and make_build_guide_a.py not done; drawings (compose_drawings) not updated for MEC-009.
- Step 5: CAD export, a_assembly.py, collide_a.py, collide_glb_a.py, exposed wire table, run_all.py: not run. STRICT FAIL list "—".
- Mass change so far: +5.7 g per elevon EST (+11.4 g), horn +0.07 g per horn (core 0.73 + cheeks 0.29 vs 0.95 g) = about +11.5 g total, EST; part table / mass gate totals not regenerated.
- Unchanged and still stale elsewhere: gen_params flutter values (SRC-A-D195FL), elevon 6.7 g texts in a_build_steps C2 and flutter docs.


## Continuation (2026-12-02, builder 2): steps 1, 2, 4 rest, 5 done. Not committed. No sims, no CAD export, no gates, no refresh.py.
Outcome: PARTIAL. The elevon load path and flutter claims pass; the x4 damper newly FAILS two servo torque claims (CL-A-SERVO-FACTOR 1.470, CL-A-SERVO-COLD 1.324 vs 1.5). Not resolved (limits unchanged): needs a conductor decision.

### Files changed
- redesign/qp/A/cad/amodel/wing.py: DMP_MU 12.2 -> 48.8 Pa s (DMP_C x4, 50,000 cSt, D-271 comment, flutter_d4_t114.md), damper text.
- redesign/qp/A/BOM-A.csv: R12 "Silicone damping fluid 50,000 cSt" (price stays 15.00 EST, note "grade changed D-271"; small-bottle price of this grade not found).
- redesign/qp/A/mechanism/linkage_loads_check.py (new: glass_cell, horn_foam_share, strap_bond, CF bearing / shear-out under horn_blade[stall|hold].cf, damper read from params-A.json; superseded foam-only / PETG / 12,500 cSt numbers kept in the JSON), out/linkage_loads_check.json, out/linkage_kinematics.json / .png (elevon_linkage.py re-run for free play with the new holes). elevon_dynamics.py re-run (it does not read the damper; no change).
- redesign/qp/A/proofs/gen_params_a.py: servo.damper_slew_nm 0.0098 -> 0.0392, damper_slew_cold_nm 0.0196 -> 0.0784 (2 x the new value, same EST x2 rule; my inference, the brief named only damper_slew_nm), flutter_hot / nom / cold / half re-pointed to T114_data/flutter_d4_t114.md, linkage params re-pointed, new params elevon_skin_hold_mpa, elevon_skin_stall_mpa, skin_shear_allow_mpa, strap_stall_mpa, strap_allow_mpa, cf_bearing_allow_mpa, shearout_allow_mpa (CF 30, EST), servo speed text.
- redesign/qp/A/proofs/claims_a0_base.py (SRC-A-D195FL -> flutter_d4_t114.md), claims_a2_struct.py (re-pointed bearing / foam titles and limits; new CL-A-ELEVON-SKIN-HOLD, CL-A-ELEVON-SKIN-STALL, CL-A-HORN-STRAP-STALL; LINK_PARTS / TEST_PARTS add MEC-009), explain_a.py (3 cards + 3 TEX entries only).
- redesign/qp/A/cad/model/mechanisms/interfaces.json: MEC-009-R/L parts + edges, MEC-004 mass 0.73 (clears the build_graph warnings).
- redesign/qp/A/cad/a_build_steps.py (C2 2-ply glass skin layup before the hinge tape, 12.4 g; D2 arm hole 1.90 mm; D3 #58 drill, CF cheeks MEC-009, rib straps; B4 damper 50,000 cSt, c 4.12e-3; D4 / D5b texts), redesign/qp/A/BUILD-GUIDE-A.md regenerated, redesign/qp/A/drawings/compose_drawings.py (MEC-004 note, new MEC-009 note; drawings not regenerated).

### Claim values (value / limit / margin; allowables EST unless sourced)
| Claim | Value | Limit | Margin |
|---|---|---|---|
| CL-A-HORN-RIB-FOAM-HOLD | 11.57 kPa | 85.8 | +87 % (was 440.5) |
| CL-A-HORN-RIB-FOAM-STALL | 53.82 kPa | 85.8 | +37 % (was 980) |
| CL-A-ELEVON-TORSION-FOAM | 11.57 kPa | 85.8 | +87 % (was 521.5) |
| CL-A-ELEVON-SKIN-HOLD (new) | 3.38 MPa | 25 | +86 % |
| CL-A-ELEVON-SKIN-STALL (new) | 15.74 MPa | 25 | +37 % |
| CL-A-HORN-STRAP-STALL (new) | 0.06 MPa (104.9 N over 1,680 mm2; rib 52.5 mm = HORN_RIB_X1 - HORN_PX0, not 52.7) | 5 | +99 % |
| CL-A-HORN-BEARING-HOLD / -STALL (CF, PETG ignored) | 36.77 / 81.82 MPa | 220 | +83 / +63 % |
| CL-A-HORN-SHEAROUT-STALL (CF 1.0 mm total, ligament 1.97 mm) | 20.8 MPa | 30 | +31 % |
| CL-A-HORN-BLADE-HOLD / -STALL (PETG core 1.0 mm only, was 2.0) | 6.74 / 14.99 MPa | 20 | +66 / +25 % |
| CL-A-LINKAGE-FREEPLAY | 0.863 deg | 1.0 | +14 % (was 1.239) |
| CL-A-FLUTTER-ELEVON-HOT / NOM / COLD (lowest corner) | 41.5 / 44.5 / 47.5 m/s | 28.8 | +44 / +55 / +65 % |
| CL-A-FLUTTER-HALF (kd) | 34.0 m/s | 28.8 | +18 % |
Cell: J_cell 184 mm4 vs J_foam 2,757 mm4 (foam takes 2.2 % of the twist stiffness), perimeter 131.5 mm, A 246.05 mm2, T hold 0.0772 / stall 0.539 N m. Foam-only and PETG-only numbers remain in the JSON as superseded records.

### Servo with the x4 damper
- T-056 section 7 (6.0 V pair, 0.333 N m): loaded torque margin 1.87 (was 2.19), loaded elevon rate 191.6 deg/s (was 224.2), speed margins R1 2.40, R2 1.26 (CL-A-SERVO-SPEED 1.26 vs 1.0), R3 0.69. 8 V EST stall 0.440 N m: loaded margin 2.47 (was 2.90), 245.3 deg/s, R2 1.61. Hold margins unchanged (3.26 / 2.47).
- NEW FAIL: CL-A-SERVO-FACTOR = 0.440 / (1.5 x (0.151 + 0.0093 + 0.0392)) = 1.470 vs 1.5 (was 1.72); CL-A-SERVO-COLD 1.324 vs 1.5 with damper_slew_cold 0.0784. CL-A-SERVO-RATIO 2.914 unchanged. The FIXES2 slew basis (0.0098 N m at 12,500 cSt, about c x 9.5 rad/s) is high against the 4.3 rad/s loaded servo rate of section 7 (c x 4.3 x4 would be 0.0176, factor about 1.55). I did NOT change that basis (a design decision). Options: re-derive the damper slew torque at the real loaded rate, accept the FAIL, or another fluid grade (25,000 cSt failed half-fill, flutter_d2_t114.md).

### Mass
No new mass change this round (damper fluid mass uses density). Net of both builders: elevons +5.7 g x 2 = +11.4 g EST, horns +0.07 g each, about +11.5 g EST; part table / gate totals not regenerated (conductor).

### run_all (exit 1) STRICT FAIL list
CL-A-VIB-IN-BAND (3 vs <= 0), CL-A-VIB-FC (187.2 vs <= 30), CL-A-VIB-GM (1.1 vs >= 2), CL-A-VIB-GM-SHIFT (1.02 vs >= 2) (expected); CL-A-SERVO-FACTOR (1.47) and CL-A-SERVO-COLD (1.324) (new); A-P11 CL-A-PITCH-USE UNVERIFIED (conductor area, not touched). ledger_audit: 0 errors.

### "-" / open
Not run: CAD export, a_assembly, collide_a / collide_glb_a (core / cheek / rib coincident face at the skin line unchecked), drawings regeneration (MEC-009 sheet), tools/refresh.py, printed_mass.json regeneration. Elevon mass 12.4 g EST; strap bond allowable 5 MPa, skin shear 25 MPa, CF bearing 220 / shear-out 30 MPa are EST; strap check is a scalar sum of shear and couple force. R12 50,000 cSt retail price not found.
