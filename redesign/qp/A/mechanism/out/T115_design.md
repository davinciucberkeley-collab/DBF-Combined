# T-115 / D-272: vibration design E2 (AM-106 forced-response rule, AM-107 go-ahead). 2026-12-02. Conductor design note; implementation by builder.

Basis: T115_report.md Stage 5 (fin7_table.txt row "F2 E2 mount sweep [mnt d80 ft40 z0.3@s+0.075]"): all 72 FE bound cases pass the forced-response rule
(GM min pitch 2.06 / roll 2.52 / yaw 2.16 >= 2.0; FC window 3.7 / 4.0, sweep 15.4 / 25.9 m/s2 <= 30 at zeta 1 / 0.5 %). D-185 (a) flags 36 / 72: information
only (AM-106). Without the pack move (E5, fin8 / fin9) the 0.5 % sweep is 30.3 (FAIL by 1 %), so the pack move is part of the design.

## Changes
1. **Arms 10x8 mm CF (RMRC stock)** in place of 12x10 (BOM R08 for the arms; the spar stays 12x10). Every arm interface follows: hub CGE-001 arm bores /
   sockets, the 14x12 doublers (now 12x10 over the 10 mm tube, cut from the R08 12x10 offcut, or the nearest stocked size: state it), pins (R14 3 mm),
   motor cups / mounts at the arm ends, wire routing inside the arms (inner diameter 8 mm: check the motor lead bundle fits; it was 10 mm), arm mass.
   Strength rows to re-run with the real 10x8 section (not the section-modulus scaling of Stage 5, which gave prop-strike MS about +0.20):
   structures/fea_arm.py, structures/arm_cup_checks.py, structures/structures_a.py (CL-A-MS-ARM, -ARM-BLADE, -FATIGUE-ARM, arm buckling, hub socket,
   cup bores), prop / wing clearance.
2. **Pack moved 10 mm** in the direction the FE model calls x - 10 mm (T115_data: X.T.XP - 10e-3). Determine the sign against the CAD frame (common.py
   PACK_X comments say "+3 mm forward" for T083_DX, i.e. CAD +x may be FORWARD) and state it. Apply to common.py PACK_X (and the tray / strap / lead
   geometry that follows it), then the CG (cad_mass) and the CG / SM / trim claims. The CG change needs the SITL pitch-use re-run (AM-107 approved).
3. **FC soft mount**: the Kakute H743-Wing on a carrier plate (0.8 mm CF, BOM T2 offcut, X-shaped as Stage 5 s5.3 modelled) on 4 Sorbothane 50-durometer
   pads at the corners of an 80 mm square centred on the FC (s+0.075, FC_YC -0.075), translation 40 Hz, zeta 0.3 (tan delta 0.64 at 30 Hz, Sorbothane
   data sheet 101, knowledge/vibration-flutter-parts-2026-12-02.md). Pad size from Stage 5 (about 1.1 mm2 per pad at 3 mm thickness: state the pad
   footprint you draw and the stiffness formula). Replaces AVN-007 foam-tape pads (hard mount). The centre bay (clear 65 x 44 mm today) and its cover
   are recut to take the 80 mm square: new geometry in wing.py / electrical.py, with the FC wiring re-routed and lengths re-checked (exposed wire table).
   New BOM line for the Sorbothane (price "—" until sourced; EST if a page is found), carrier from T2 stock.

## Checks
- CAD fidelity: every new part drawn to its real shape; Sorbothane pads and the carrier plate as real parts; unknown dimensions marked.
- 3-D gates: collide_a, a_assembly (build steps updated), collide_glb_a, exposed wiring table.
- Claims: CL-A-VIB-FC, -GM, -GM-SHIFT from the 72-case E2 run (params sim.* values re-pointed to T115_data fin7 E2 d80 ft40 row; state the values);
  CL-A-VIB-IN-BAND information only (already done). Arm strength rows from the re-run. CG / SM claims at the new pack position. Pitch use from SITL.
