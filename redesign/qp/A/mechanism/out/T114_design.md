# T-114 / D-271: elevon load path redesign (AM-102, AM-104). 2026-12-02. Conductor design note; implementation by builder.

Problem (run_all 2026-12-01): the horn rib loads the elevon foam directly (tape skin not credited): CL-A-HORN-RIB-FOAM-HOLD 440.5 kPa, -STALL 980 kPa,
CL-A-ELEVON-TORSION-FOAM 521.5 kPa against the foam shear 85.8 kPa (EST); CL-A-HORN-BEARING-STALL 40.9 MPa against PETG 20 MPa; CL-A-LINKAGE-FREEPLAY
1.239 deg against 1 deg. These are design flaws: no test can find a factor of 5-11 in the foam.

Ladder (CLAUDE.md, AM-104): subtract nothing helps (the loads are the servo's and the hinge moment's); **modify** is enough for all five, at $0 (stock already
in the BOM: T2 0.5 mm CF sheet, T3 1080 glass, T4 epoxy, T12 flock). No purchase, no new part type.

## Changes
1. **Elevon skin: 2 plies 1080 glass + 635 epoxy (wet layup) replace the tape skin** on both faces and the nose face, so each elevon is a closed torsion cell
   (the tape hinge on the upper surface stays). Same stock and method as the wing skin (WNG-011). Mass: 1080 cloth 1.45 oz/yd2 = 49.2 g/m2 (BOM T3, Wicks
   page) x 2 plies, resin about 1:1 by weight (EST) -> about 197 g/m2; elevon wetted area 2 x 61.25 x 310 + 8.6 x 310 mm2 = 0.0407 m2 -> about 8.0 g per
   elevon, minus the tape (mass "-", EST 2.3 g) -> about +5.7 g per elevon (EST). Elevon mass balance and flutter rows to be re-run with the new mass.
2. **Horn rib strapped to both skins**: 2-ply 1080 straps over the rib top and bottom edges, 8 mm lap each side, over the rib length (2.4-55.1 mm aft of
   the hinge), flox fillet in the slot, as the wing rib straps (wing.py STRAP_PLY / D-226). The rib moves with the skin cell.
3. **Horn head: CF cheeks**: the head round the clevis hole becomes 0.5 mm CF (T2) / 1.0 mm PETG / 0.5 mm CF, same 2.0 mm total (same clevis), cheeks
   bonded with epoxy over the head and the upper blade (cheek outline = horn head + blade down to the skin line). Bearing and shear-out are checked on
   the CF only (PETG ignored, conservative).
4. **Hole fits**: horn hole drilled #58 (1.067 mm, 0.067 mm on the 1.0 mm pin; K5 needs >= 0.06 mm); servo arm hole drilled 1.90 mm metric
   (0.07 mm on the 1.83 mm rod; K5 needs >= 0.07 mm). Free play = sum of slops / HORN_R 9.155 mm: 0.067 -> 0.419 deg, 0.07 -> 0.438 deg,
   Z-bend 0.028 deg: about 0.885 deg <= 1.0 (was 1.239). Drilled clearance = drill minus pin is the same basis as before (D-212 rev 3 rule); measured at E1.

## Checks (replace the foam-only path; same claim ids, new basis; limits unchanged)
- **Foam share in the glass-skinned elevon** (CL-A-HORN-RIB-FOAM-HOLD / -STALL, CL-A-ELEVON-TORSION-FOAM): the rib is tied to the skin cell, so the foam
  next to it strains only with the cell twist. Cell (Bredt-Batho): J_cell = 4 A^2 t / s, A = elevon section area (linkage_loads_check: 246.05 mm2),
  s = section perimeter (compute from the section), t = 2 x cured ply thickness (1080 cured ply "-": use 0.05 mm, the low end of the sourced dry
  thickness 0.05-0.064 mm, knowledge/elevon-load-path-2026-12-02.md, conservative for the skin stress and for GJ). G_skin EST 3.0 GPa (0/90 wet-layup
  E-glass, EST, low value: conservative for the foam share). theta' = T / (G_skin J_cell + G_foam J_foam). Foam shear tau_f = G_foam t_max theta'
  (Saint-Venant, same t_max and J_foam as the existing section-4 model), at hold (factor 2.156) and at stall (factor 1.4375, whole stall torque).
  Allowable 85.8 kPa EST (unchanged). Keep the foam-only numbers in the JSON as "superseded tape-skin path" for the record.
- **New: skin shear in the elevon cell** (hold and stall): q = T / (2 A), tau = q / t; allowable EST 25 MPa (0/90 wet-layup E-glass in-plane shear, EST:
  the scout found no sourced value; label it EST, "-" source). New claims CL-A-ELEVON-SKIN-HOLD, CL-A-ELEVON-SKIN-STALL.
- **New: horn strap bond** (stall): F_stall x 1.4375 plus the couple F x (hole height above rib mid-depth) / rib length, over the strap lap area
  2 laps x 8 mm x 52.7 mm x 2 edges; allowable EST 5 MPa (epoxy / glass lap, EST). Claim CL-A-HORN-STRAP-STALL.
- **Bearing** (CL-A-HORN-BEARING-STALL): F_stall x 1.4375 / (d_pin x 2 x 0.5 mm CF); allowable EST 220 MPa (NCAMP 3K plain-weave pin bearing B-basis
  551 MPa, autoclave prepreg (knowledge file), x 0.4 knock-down for a thin press sheet, e/D about 2.3 and drilled hole, EST). Shear-out on the CF:
  F / (2 t_cf e), allowable EST 30 MPa (low end of the 30-41 MPa CF short-beam shear in the knowledge file). Keep the PETG numbers as record.
- **Free play** (CL-A-LINKAGE-FREEPLAY): new hole diameters as above.

## Addendum 2026-12-02 (resume): flutter
The 2-ply skin (elevon 12.4 g EST) failed flutter with the 12,500 cSt damper (T114_data/flutter_t114.md: hot 27.0 / 28.5 m/s, half-fill 21.5-24.5 vs 28.8).
Sweep (T114_data/flutter_sweep_t114.md, kd): 1-ply + same damper fails the half-fill case (25.5); more lead alone fails (2-ply + 15.6 g: 27.5); damper x2
fails half-fill at the cf 0.25 convention (flutter_d2_t114.md: 27.0 / 28.5). **Chosen (modify, no geometry): damper fluid 50,000 cSt in place of 12,500 cSt
(DMP_C x4, c proportional to viscosity, EST), lead unchanged 10.0 g, 2-ply skin kept** (the stall torsion needs the 2-ply cell). Confirmation
T114_data/flutter_d4_t114.md: cases B hot / C / D cold / E half-fill x kd / nom / hi x cf 0.25 / 0.35: all PASS, lowest onset 34.0 m/s (1.42 VD, limit 28.8).
Knock-on: damper slew torque x4 (params servo.damper_slew_nm 0.0098 -> 0.0392 N m at the hinge, EST) in the servo torque / speed check (T-056 section 7)
and the elevon_dynamics step; BOM R12 fluid grade 50,000 cSt (price EST until sourced, knowledge/vibration-flutter-parts-2026-12-02.md).

## Addendum 2 2026-12-02 (final, supersedes the 50,000 cSt choice above)
50,000 cSt (DMP_C x4) failed the servo torque factor, so the fluid is **35,000 cSt** (a stock RC diff-oil grade; DMP_MU 34.09 Pa s, DMP_C x2.8 = 2.88e-3 N m s/rad at 25 C, EST; wing.py), damper slew 0.02744 N m at the hinge (params servo.damper_slew_nm), hinge preload strips removed. Flutter confirmation: T114_data/flutter_d28full_t114.md (lowest onset 30.0 m/s vs 28.8 limit). Decision record: CHANGE-LOG D-271. The 50,000 cSt / x4 / 0.0392 N m figures above are superseded.
