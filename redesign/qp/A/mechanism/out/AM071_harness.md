# AM-071 harness and linkage CAD rework (audit C-1, M-1, M-2, M-4)

Date: 2026-11-30. Brief: AM-071-H (builder, sonnet, two runs stopped at the turn limit; finished and checked by the main session). Source audit: docs/audits/2026-11-29-fable-design-audit.md. Vendor numbers: docs/audits/2026-11-29-AM071-vendor-scout.md.

## What changed (redesign/qp/A/cad/amodel/electrical.py, cad/a_build_steps.py)

| Item | Before | After |
|---|---|---|
| Battery path (C-1) | pack -> XT60 -> 14 AWG tail -> ESC BAT pads; FC fed by a 26 AWG VBAT strand in the ESC ribbon | pack -> XT90 -> 12 AWG pair E-HRN-12 (194 mm) -> FC BAT-IN / GND; FC BAT-OUT / GND -> 12 AWG pair E-HRN-15 (116 mm) -> ESC BAT pads. Ribbon E-HRN-06 now 5 x 26 AWG (VBAT removed). FC power pads added to FC_PADS (EST layout: Holybro names the pads only) |
| Connector (M-1) | XT60 15.5 x 8.1 x 12 mm per half (Pololu listing) | XT90 20.8 x 9.9 x 15 mm per half, pin pitch 10 mm: all EST, measure on arrival (no readable Amass drawing). Pair starts 6 mm further forward so the female back face stays at x 94 mm |
| Edge currents | 11 A cont / 41 A peak (MN2212 era) | power edges 19.9 A cont / 72 A peak; phase leads 7.4 / 19.1 A |
| Phase-lead extensions (M-4) | 20 AWG silicone, OD 1.8 mm, 7.1 g/m | M22759/32-18 ETFE, OD 1.52 mm, 20.4 mohm/m, 8.6 g/m (EST mass) |
| Keeper bridge MEC-008 (M-2) | 0.8 mm | 1.0 mm |
| Horn head radius (M-2) | 2.2 mm (ligament 1.65 mm) | 2.5 mm (ligament 1.95 mm) |
| Build steps | E4a XT60, E6 tail to ESC pads, servo rail 7.2 V | new E4p (re-terminate both packs to XT90, one lead at a time), E4a XT90 + 12 AWG, E6 tail to FC BAT-IN and FC BAT-OUT to ESC, D-step safety: Vx jumper to 8 V before the servos are plugged in, W07 = ETFE |

Not drawn (unchanged fidelity gap, now named): the H743-Wing is a stack (the BAT-IN / BAT-OUT / GND terminals are on its power board, docs.holybro.com pinout read 2026-11-29); the CAD draws one PCB plus the 13.5 mm keep-out envelope.

## Checks (run from the repo root, Python -I)

| Check | Result |
|---|---|
| `redesign/qp/A/cad/collide_a.py` (CAD gate, 3 poses) | PASS: 592 bodies in 129 parts, 0 pairs > 0.05 mm (deepest 0.034 mm, an M2 nut on its screw), 0 wire ends not seated; 928 s; cad/out/REPORT.md 2026-11-30 00:32 |
| `redesign/qp/A/cad/a_assembly.py` (build sequence) | first run 01:22 read 66 steps but E-HRN-15 "laid 0 times" (the assembly plan still had the old E6; review N-1). Plan fixed (E4p added, E-HRN-15 in E6); re-run 2026-11-30 03:0x: exit 0, 67 steps, 129 of 129 parts, 0 blocked, no wire laid before both end parts |
| `redesign/qp/A/cad/exposed_wire_table.py` | total exposed 0.583 strand-m (was 0.597) |
| `redesign/qp/A/sitl/cad_mass.json` | mass_basic 1,640.98 -> 1,674.68 g (+33.7 g incl. the +3.4 g pack splice, review N-6); cg_x 22.05 -> 22.73 mm; cg_y -3.32 -> -3.28 mm (limit 5); collide_glb_a PASS 0 / 0 / 0 (129 parts, 45 strands, 552 s) |
| `redesign/qp/A/cad/collide_glb_a.py` (exported model) | PASS 0 / 0 / 0 |
| `redesign/qp/A/mechanism/linkage_loads_check.py` at 0.440 N m (8 V) | F_stall 56.5 N; keeper bridge 13.8 MPa (<= 20); horn shear-out 10.4 MPa (<= 11.55); Z-bend leg 1,543 MPa (<= 1,680); ok |

## Mass growth (HRN-001 items, EST)

Phase-lead ETFE 46.2 g (5.37 m at 8.6 g/m; was about 35.6 g of 20 AWG silicone), 12 AWG power pairs 23.6 g (0.62 m of conductor at 38 g/m; was a 5 g 14 AWG tail), XT90 female 4.5 g (was 3.0 g), power joints 2.4 g. Net +33.7 g basic with the pack splice, +37 g predicted (1.881 -> 1.918 kg).
