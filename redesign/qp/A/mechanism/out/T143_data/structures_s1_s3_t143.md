> **Scope (T-066, 2026-11-22): re-baselined to the CURRENT concept A geometry** (CAD at commit ac983050; supersedes the T-065 note that this file held the QP-3 iteration-1 baseline). Tubes: spar 12x10, arms 10x8 continuous (D-202), bridge 16x14 + two 8x6 struts, rib 25x23 (D-226), fin tube 16x14; D-226 bulkheads / centre node / 3-ply skin, D-227 / D-228 X2216 V3 880KV on APC 9x4.5MR, D-229 6061 FIN-003 fitting. Mass 1.9611 kg predicted (T-083b), CAD basic 1.7130 kg (cad_mass.json 1.7129699999999999). Demand and DAF of T-083 / T-083b reused (pad 36 N / 24 mm, 21 cases (landing_path_a.cases(False); the T-083 text says 23, the function returns 21) x zeta 0.02 / 0.05 / 0.10 x mu 0.40 / 0.30; DAF 2.23 wing, 1.97 tubes). The ledger row's geometry list (arms 12x10, rib 14x12, bridge 16x14 + struts 6x4.5) is stale: the CAD has rib 25x23 and struts 8x6.

## 1. Structural mass: CAD declared masses (geometry arithmetic; `a_model.PARTS`, 131 parts)
| Group | CAD declared g | note |
|---|---|---|
| Wing (WNG: core, skins, bulkheads, spar, plugs, elevons, balance, caps, dampers) | 318.0 | |
| Fins (FIN: tube, rib, 6061 root fitting, node, fairings) + feet (GER) | 213.2 | |
| Cage (CGE: hub, arm tubes, cups, doublers, pins, bridge, struts, clamps, centre node, tray) | 252.3 | |
| Propulsion (PRP: motors, props, adapters, nuts, X-mounts, ESC) | 391.0 | |
| Power (PWR: pack, straps, pad) | 286.6 | |
| Avionics (AVN, HWC-001/003) | 76.0 | |
| Mechanisms (MEC, HWC-002) | 49.8 | |
| Harness (HRN) | 98.3 | |
| Hardware lump (HRD) | 27.9 | |
| **Total basic (CAD)** | **1713.0** | cad_mass.json mass_basic_kg 1713.0 g: match |

Predicted = basic x 1.1174 + 0.032 x 1.47 (CALC-A-MASS-PRED, T083b_report.md s4.1): drawn 1.9611 kg; tallied (+7.0 g undrawn shoe cups EST, T-083b) 1.9611 kg (used for all loads below). MASS-GATE limit 1.5 kg: the predicted mass exceeds it by 461 g (gate not relaxed; build_a reports it, T-083b s6). The old bottom-up roll-up (iteration-1 tubes, 'MASS-GATE allocation' column) is replaced by the CAD part table above; the structure-only groups (Wing + Fins + Cage + Hardware) are 811 g against the frozen 473 g of iter3_run.md (+ D-187 balance lead 21 g = 494 g).

FE model inputs (all from the CAD part table, g): wing_g 330.64, avionics_g 215.43, centre_extra_g 86.06, pack_g 299.90, hub_extra_g 57.82, motor_g 107.72, foot_pad_m 5.07, root_g 32.24; bridge_yv 0.285 (STRUT_E y), x_hub -78.0 mm, x_fin 294 mm, fin tube foam 3 mm + tape 55 g/m2 carried from the iteration-3 setup (EST).

## 2. C1 loads (hand calculation; limit unless marked; ult = 1.5 x limit; mass 1.9611 kg)
Vs 13.75 m/s (CLmax 0.75 EST), VA = Vs sqrt(3.4) = 25.4, VC 17, VD 24 (D-186). a = 3.92/rad, mu_g 15.1, Kg 0.651.
| Case | n | Note |
|---|---|---|
| Gust U 8 m/s at VC | 3.44 -> stall-limited 1.53 | wing cannot make the gust n at 17 m/s |
| Gust U 4 m/s at VD (half, ASM-C1-UDE-D-FRAC) | 2.73 (stall line 3.04) | |
| Manoeuvre limit | +3.4 / -1.5 | A-P13 floor governs; ult +5.1 / -2.25; VA = 25.4 ~ VD |
| Spar root bending, flight n 3.4 (elliptical lift, inertia relief) | 2.20 N m (6.59 unrelieved) | design uses unrelieved 6.59 limit; relief lumps: wing half 165 g at 0.2375, 2 motor assemblies 215 g at 0.228, arm half 25 g at 0.114, fin / rib / feet half 107 g at 0.38 |
| Hover 8 m/s gust broadside (plate Cd 2.0): wing force 17.4 N, spar root | 2.06 N m | below flight case |
| Cage pitch moment, upper pair at the cap (13.08 N each, T-083 s4) / lower pair 1.0 N | 3.77 N m on the bridge | the cap is the bound (A-P8 limit); hover thrust per motor 4.81 N |
| Prop strike (blade stops, one motor, 30 N along thrust EST; K09-L P1 fuse idea) | arm root 8.3 N m; bridge 4.7 N m | damage case |
| Transport drop 0.3 m (v 2.43 m/s), cradle stroke s, efficiency 0.5 (ASM-C1-CRUSH-EFF) | n = v^2/(2 g eta s): s 25 mm: 24.0 g; s 35 mm: 17.1 g; s 50 mm: 12.0 g; s 60 mm: 10.0 g | `-` box cradle not designed; s needs >= 40 mm for n <= 15 |
| Landing (see s5) | foot plateau 36 N, 24 mm, 4 feet | worst-case values from landing_a.py are tabulated in s5 |

## 3. C2 wing: spar and foam (spar 12x10, tube alone: the D-226 skin, bulkheads and foam stiffen it, none credited here)
| Check | Stress | Allowable | MS | Result |
|---|---|---|---|---|
| Spar root bending, ult x fitting, unrelieved 11.4 N m | 129 MPa | 350 | +1.70 | PASS |
| Spar shear at root (V / (A/2), KF) | 3.3 MPa | 30 | +8.2 | PASS |
| Spar tip deflection at n 3.4, elliptical load (CALC, E 70 GPa, EI 36.9 N m2, tube alone) | 9.2 mm of 475 mm semispan (1.9 %) | 5 % (EST) | | PASS |
| Same, tip-load bound (all lift at the tip, not physical) | 31.7 mm (6.7 %) | 5 % (EST) | | info (bound) |
| Spar wall under the clamp / plug zones (hoop) | PETG plugs WNG-003..005 (1.42 g each, parts table) at y = 0, +-0.285 (strut clamp), +-0.38 (rib clamp): C2 rule (unplugged ring failed by 20x) | - | - | plugs in the mass table |
| Foam shear around the spar from the bridge moment 3.77 N m (zone |y| <= 0.1, r 6 mm, x KP): the iteration-1 row | 180 kPa | 86 | -0.52 | **NOT A LOAD PATH since D-226**: the centre node (CGE-006, sleeve slip-fit on the spar, not bonded) and the bulkheads take the centre torque; judged by the C1-C7 rows of T083b s6 (min 1.09 at zeta 0.05); value shown for the record, not counted |
| Foam bearing at the fin slot (2 x 20 N side load, 65 x 23 mm, x KP): iteration-1 row | 57 kPa | 103 | +0.81 | PASS; the fin node is now the D-226 bulkhead + plates (rows N1-N6, T083b) so this is secondary |
| Foam shear, lift into spar slot (n 3.4, 1.9611 kg, 32 mm of bond, x1.5) | 3.2 kPa | 86 | +26 | PASS |
| Arm / motor attachments | none in foam: the cage hangs from the spar through the 6061 centre node (D-226) and the strut clamps; foam sees only the node pocket (R >= 3 mm corners, C6 rule) | - | - | - |
Fin elevon note: elevon span y 0.04-0.35 (common.py ELEV_Y0 / ELEV_Y1); the fin tube plane is y 0.38 (inner flank of the rib 0.3705).