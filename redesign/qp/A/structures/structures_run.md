> **Scope (T-066, 2026-11-22): re-baselined to the CURRENT concept A geometry** (CAD at commit ac983050; supersedes the T-065 note that this file held the QP-3 iteration-1 baseline). Tubes: spar 12x10, arms 10x8 continuous (D-202), bridge 16x14 + two 8x6 struts, rib 25x23 (D-226), fin tube 16x14; D-226 bulkheads / centre node / 3-ply skin, D-227 / D-228 X2216 V3 880KV on APC 9x4.5MR, D-229 6061 FIN-003 fitting. Mass 1.9625 kg predicted (T-083b), CAD basic 1.7142 kg (cad_mass.json 1.71424). Demand and DAF of T-083 / T-083b reused (pad 37.5 N / 22 mm, D-279, 21 cases (landing_path_a.cases(False); the T-083 text says 23, the function returns 21) x zeta 0.02 / 0.05 / 0.10 x mu 0.40 / 0.30; DAF 2.23 wing, 1.97 tubes). The ledger row's geometry list (arms 12x10, rib 14x12, bridge 16x14 + struts 6x4.5) is stale: the CAD has rib 25x23 and struts 8x6.

## 1. Structural mass: CAD declared masses (geometry arithmetic; `a_model.PARTS`, 131 parts)
| Group | CAD declared g | note |
|---|---|---|
| Wing (WNG: core, skins, bulkheads, spar, plugs, elevons, balance, caps, dampers) | 319.2 | |
| Fins (FIN: tube, rib, 6061 root fitting, node, fairings) + feet (GER) | 213.2 | |
| Cage (CGE: hub, arm tubes, cups, doublers, pins, bridge, struts, clamps, centre node, tray) | 252.3 | |
| Propulsion (PRP: motors, props, adapters, nuts, X-mounts, ESC) | 391.0 | |
| Power (PWR: pack, straps, pad) | 286.6 | |
| Avionics (AVN, HWC-001/003) | 76.0 | |
| Mechanisms (MEC, HWC-002) | 49.8 | |
| Harness (HRN) | 98.3 | |
| Hardware lump (HRD) | 27.9 | |
| **Total basic (CAD)** | **1714.2** | cad_mass.json mass_basic_kg 1714.2 g: match |

Predicted = basic x 1.1174 + 0.032 x 1.47 (CALC-A-MASS-PRED, T083b_report.md s4.1): drawn 1.9625 kg; tallied (+7.0 g undrawn shoe cups EST, T-083b) 1.9625 kg (used for all loads below). MASS-GATE limit 1.5 kg: the predicted mass exceeds it by 462 g (gate not relaxed; build_a reports it, T-083b s6). The old bottom-up roll-up (iteration-1 tubes, 'MASS-GATE allocation' column) is replaced by the CAD part table above; the structure-only groups (Wing + Fins + Cage + Hardware) are 813 g against the frozen 473 g of iter3_run.md (+ D-187 balance lead 21 g = 494 g).

FE model inputs (all from the CAD part table, g): wing_g 331.91, avionics_g 215.43, centre_extra_g 86.06, pack_g 299.90, hub_extra_g 57.82, motor_g 107.72, foot_pad_m 5.07, root_g 32.24; bridge_yv 0.285 (STRUT_E y), x_hub -78.0 mm, x_fin 294 mm, fin tube foam 3 mm + tape 55 g/m2 carried from the iteration-3 setup (EST).

## 2. C1 loads (hand calculation; limit unless marked; ult = 1.5 x limit; mass 1.9625 kg)
Vs 13.61 m/s (CLmax 0.75 EST), VA = Vs sqrt(3.4) = 25.1, VC 17, VD 24 (D-186). a = 3.88/rad, mu_g 14.9, Kg 0.649.
| Case | n | Note |
|---|---|---|
| Gust U 8 m/s at VC | 3.46 -> stall-limited 1.56 | wing cannot make the gust n at 17 m/s |
| Gust U 4 m/s at VD (half, ASM-C1-UDE-D-FRAC) | 2.74 (stall line 3.11) | |
| Manoeuvre limit | +3.4 / -1.5 | A-P13 floor governs; ult +5.1 / -2.25; VA = 25.1 ~ VD |
| Spar root bending, flight n 3.4 (elliptical lift, inertia relief) | 2.20 N m (6.60 unrelieved) | design uses unrelieved 6.60 limit; relief lumps: wing half 166 g at 0.2375, 2 motor assemblies 215 g at 0.228, arm half 25 g at 0.114, fin / rib / feet half 107 g at 0.38 |
| Hover 8 m/s gust broadside (plate Cd 2.0): wing force 17.7 N, spar root | 2.11 N m | below flight case |
| Cage pitch moment, upper pair at the cap (13.08 N each, T-083 s4) / lower pair 1.0 N | 3.77 N m on the bridge | the cap is the bound (A-P8 limit); hover thrust per motor 4.81 N |
| Prop strike (blade stops, one motor, 30 N along thrust EST; K09-L P1 fuse idea) | arm root 8.3 N m; bridge 4.7 N m | damage case |
| Transport drop 0.3 m (v 2.43 m/s), cradle stroke s, efficiency 0.5 (ASM-C1-CRUSH-EFF) | n = v^2/(2 g eta s): s 25 mm: 24.0 g; s 35 mm: 17.1 g; s 50 mm: 12.0 g; s 60 mm: 10.0 g | `-` box cradle not designed; s needs >= 40 mm for n <= 15 |
| Landing (see s5) | foot plateau 36 N, 24 mm, 4 feet | worst-case values from landing_a.py are tabulated in s5 |

## 3. C2 wing: spar and foam (spar 12x10, tube alone: the D-226 skin, bulkheads and foam stiffen it, none credited here)
| Check | Stress | Allowable | MS | Result |
|---|---|---|---|---|
| Spar root bending, ult x fitting, unrelieved 11.4 N m | 130 MPa | 350 | +1.70 | PASS |
| Spar shear at root (V / (A/2), KF) | 3.3 MPa | 30 | +8.2 | PASS |
| Spar tip deflection at n 3.4, elliptical load (CALC, E 70 GPa, EI 36.9 N m2, tube alone) | 9.2 mm of 475 mm semispan (1.9 %) | 5 % (EST) | | PASS |
| Same, tip-load bound (all lift at the tip, not physical) | 31.7 mm (6.7 %) | 5 % (EST) | | info (bound) |
| Spar wall under the clamp / plug zones (hoop) | PETG plugs WNG-003..005 (1.42 g each, parts table) at y = 0, +-0.285 (strut clamp), +-0.38 (rib clamp): C2 rule (unplugged ring failed by 20x) | - | - | plugs in the mass table |
| Foam shear around the spar from the bridge moment 3.77 N m (zone |y| <= 0.1, r 6 mm, x KP): the iteration-1 row | 180 kPa | 86 | -0.52 | **NOT A LOAD PATH since D-226**: the centre node (CGE-006, sleeve slip-fit on the spar, not bonded) and the bulkheads take the centre torque; judged by the C1-C7 rows of T083b s6 (min 1.09 at zeta 0.05); value shown for the record, not counted |
| Foam bearing at the fin slot (2 x 20 N side load, 65 x 23 mm, x KP): iteration-1 row | 57 kPa | 103 | +0.81 | PASS; the fin node is now the D-226 bulkhead + plates (rows N1-N6, T083b) so this is secondary |
| Foam shear, lift into spar slot (n 3.4, 1.9625 kg, 32 mm of bond, x1.5) | 3.2 kPa | 86 | +26 | PASS |
| Arm / motor attachments | none in foam: the cage hangs from the spar through the 6061 centre node (D-226) and the strut clamps; foam sees only the node pocket (R >= 3 mm corners, C6 rule) | - | - | - |
Fin elevon note: elevon span y 0.04-0.35 (common.py ELEV_Y0 / ELEV_Y1); the fin tube plane is y 0.38 (inner flank of the rib 0.3705).

## 4. C4 modes vs rotor orders (FEA-lite: 3-D Euler-Bernoulli beam frame, free-free, fe_a.py; no shell or solid model)
- hover derate 1.0 (1.9625 kg, prop_a.py hover): 6945 rpm: 1P 116 Hz, 2P 232 Hz
- hover derate 0.93 (1.9625 kg): 7193 rpm: 1P 120 Hz, 2P 240 Hz
- hover lean 1.3 W (8 m/s gust, derate 0.93): 8193 rpm: 1P 137 Hz, 2P 273 Hz
- cruise 17 m/s (QP-3, EST carried, mid): 7450 rpm: 1P 124 Hz, 2P 248 Hz
- all four at the 72 A limit, fresh: 11193 rpm: 1P 187 Hz, 2P 373 Hz
- all four duty 1.0, sag 14.92 V: 10200 rpm: 1P 170 Hz, 2P 340 Hz
Excluded band for strongly coupled modes (iter3 rule: f <= band_low / 1.2 or f >= 1.2 band_high over the hover and cruise rpm above): **96-328 Hz** (iter3_run.md MN2212: 84-304 Hz). The capped / full-duty states (10200-11193 rpm, 1P 170-187 Hz, 2P 340-373 Hz) are transients judged by the forced-response sweep, as iter3 did for 9,349 / 10,142 rpm.
FE model mass 1723 g vs CAD basic 1714 g (the model carries the declared masses; tubes by A x rho, lumps as above). Modes solved: 130 per corner, highest 3991 Hz (nom).

Modes with strong coupling to the motors (|phi| at motors in plane cy or thrust cx >= 0.5, mass-normalised), kd = E_CF 61 GPa, nom 70, hi 90 (fe_a corners; the PETG moduli are unused because the FE has no printed beam any more):
| Corner | f (Hz) | group | cx / cy (2 decimals) | worst separation to 1P / 2P at the five operating rpm | inside excluded band? | single-mode FC accel on resonance if a rotor order reaches it (m/s2, zeta 0.5 %, info) | Result |
|---|---|---|---|---|---|---|---|
| kd | 8 | spar 52% | 0.00 / 1.70 | 93 % | no | - | PASS (strong, outside the band) |
| kd | 11 | spar 62% | 1.87 / 0.14 | 90 % | no | - | PASS (strong, outside the band) |
| kd | 17 | bridge 54% | 0.00 / 1.66 | 85 % | no | - | PASS (strong, outside the band) |
| kd | 22 | spar 64% | 0.86 / 1.27 | 81 % | no | - | PASS (strong, outside the band) |
| kd | 23 | arm 73% | 2.49 / 1.00 | 80 % | no | - | PASS (strong, outside the band) |
| kd | 24 | arm 100% | 0.13 / 3.00 | 79 % | no | - | PASS (strong, outside the band) |
| kd | 24 | arm 100% | 3.00 / 0.13 | 79 % | no | - | PASS (strong, outside the band) |
| kd | 26 | arm 97% | 0.75 / 2.73 | 78 % | no | - | PASS (strong, outside the band) |
| kd | 27 | arm 71% | 2.25 / 0.00 | 77 % | no | - | PASS (strong, outside the band) |
| kd | 28 | arm 76% | 0.61 / 2.24 | 76 % | no | - | PASS (strong, outside the band) |
| kd | 30 | spar 63% | 1.28 / 0.00 | 74 % | no | - | PASS (strong, outside the band) |
| kd | 44 | arm 74% | 1.27 / 1.17 | 62 % | no | - | PASS (strong, outside the band) |
| kd | 197 | spar 64% | 0.01 / 0.55 | 15 % | YES | - | **FAIL** (strong by the 0.5 rule, in band; limit not relaxed) |
| kd | 404 | spar 54% | 0.07 / 0.59 | 48 % | no | - | PASS (strong, outside the band) |
| kd | 541 | bridge 52% | 0.06 / 0.75 | 98 % | no | - | PASS (strong, outside the band) |
| nom | 8 | spar 53% | 0.00 / 1.67 | 93 % | no | - | PASS (strong, outside the band) |
| nom | 12 | spar 63% | 1.84 / 0.16 | 90 % | no | - | PASS (strong, outside the band) |
| nom | 18 | bridge 55% | 0.00 / 1.69 | 84 % | no | - | PASS (strong, outside the band) |
| nom | 24 | spar 64% | 0.89 / 1.25 | 79 % | no | - | PASS (strong, outside the band) |
| nom | 25 | arm 73% | 2.49 / 1.00 | 79 % | no | - | PASS (strong, outside the band) |
| nom | 26 | arm 100% | 1.47 / 2.62 | 78 % | no | - | PASS (strong, outside the band) |
| nom | 26 | arm 100% | 2.62 / 1.47 | 78 % | no | - | PASS (strong, outside the band) |
| nom | 27 | arm 97% | 0.75 / 2.73 | 76 % | no | - | PASS (strong, outside the band) |
| nom | 29 | arm 71% | 2.25 / 0.00 | 75 % | no | - | PASS (strong, outside the band) |
| nom | 30 | arm 77% | 0.62 / 2.25 | 74 % | no | - | PASS (strong, outside the band) |
| nom | 32 | spar 63% | 1.28 / 0.00 | 72 % | no | - | PASS (strong, outside the band) |
| nom | 47 | arm 72% | 1.26 / 1.17 | 59 % | no | - | PASS (strong, outside the band) |
| nom | 211 | spar 64% | 0.01 / 0.55 | 9 % | YES | 0.09 (0.003 of 30) | **FAIL** (strong by the 0.5 rule, in band; limit not relaxed) |
| nom | 432 | spar 54% | 0.07 / 0.59 | 58 % | no | - | PASS (strong, outside the band) |
| nom | 580 | bridge 52% | 0.06 / 0.75 | 112 % | no | - | PASS (strong, outside the band) |
| hi | 10 | spar 52% | 0.00 / 1.70 | 91 % | no | - | PASS (strong, outside the band) |
| hi | 14 | spar 62% | 1.87 / 0.14 | 88 % | no | - | PASS (strong, outside the band) |
| hi | 21 | bridge 54% | 0.00 / 1.66 | 82 % | no | - | PASS (strong, outside the band) |
| hi | 27 | spar 64% | 0.85 / 1.27 | 77 % | no | - | PASS (strong, outside the band) |
| hi | 28 | arm 73% | 2.49 / 1.00 | 76 % | no | - | PASS (strong, outside the band) |
| hi | 29 | arm 100% | 1.19 / 2.76 | 75 % | no | - | PASS (strong, outside the band) |
| hi | 29 | arm 100% | 2.76 / 1.19 | 75 % | no | - | PASS (strong, outside the band) |
| hi | 31 | arm 97% | 0.75 / 2.73 | 73 % | no | - | PASS (strong, outside the band) |
| hi | 33 | arm 71% | 2.25 / 0.00 | 72 % | no | - | PASS (strong, outside the band) |
| hi | 34 | arm 76% | 0.61 / 2.24 | 71 % | no | - | PASS (strong, outside the band) |
| hi | 37 | spar 63% | 1.28 / 0.00 | 68 % | no | - | PASS (strong, outside the band) |
| hi | 54 | arm 74% | 1.27 / 1.17 | 53 % | no | - | PASS (strong, outside the band) |
| hi | 239 | spar 64% | 0.01 / 0.55 | 0 % | YES | 0.12 (0.004 of 30) | **FAIL** (strong by the 0.5 rule, in band; limit not relaxed) |
| hi | 490 | spar 54% | 0.07 / 0.59 | 80 % | no | - | PASS (strong, outside the band) |
| hi | 657 | bridge 52% | 0.06 / 0.75 | 141 % | no | - | PASS (strong, outside the band) |

Strongly coupled modes inside the excluded band: kd 197 Hz, nom 211 Hz, hi 239 Hz.
Reading of the FAIL rows (T-084 root cause, `mechanism/out/T084_report.md` s2, `T084_data/modes_final.txt`): the mode is the wing's antisymmetric IN-PLANE (chordwise) bending with the cage swaying sideways on the bridge and struts. In this model the wing's in-plane stiffness is the 12x10 spar alone (EI 37 N m2); the drawn D-226 wing (foam core + 3-ply glass skin + cove CF strip) has 330-6,800 N m2 nominal and 185-1,650 N m2 at the lower bound (`T084_data/cell_props.txt`), so this mode is an artifact of the beam model: with the cell credited it leaves the band at every corner (s4b). Its coupling grew 0.45 -> 0.52 mainly because the strut end moved inboard 0.300 -> 0.285 m (0.42 -> 0.55) and the fin-root lumps grew 6 -> 32 g (0.48 -> 0.53). The rule is not relaxed here; s4b shows what the cell-credited model fails instead.
- kd: highest strongly coupled mode below the band 44 Hz (limit 96, margin 117 %); lowest above the band 404 Hz (limit 328, margin 23 %)
- nom: highest strongly coupled mode below the band 47 Hz (limit 96, margin 104 %); lowest above the band 432 Hz (limit 328, margin 32 %)
- hi: highest strongly coupled mode below the band 54 Hz (limit 96, margin 78 %); lowest above the band 490 Hz (limit 328, margin 50 %)

Weakly coupled modes (cx, cy < 0.5: fin out-of-plane, rib, spar, centre) 20-800 Hz. Each row carries its coupling and the FORCED-RESPONSE verdict (the 20 % separation screen is not the test for these, D-185 as ruled): single mode on resonance, zeta 0.5 % (EST), 4 rotors in the worst phase, U 1.0 g mm per rotor for 1P, 2P ripple 5 % of the static thrust at that rpm (EST); FC acceleration summed over the three axes (a bound on the per-axis VIBE, limit 30 m/s2, ardupilot.org/copter/docs/common-measuring-vibration.html, 2026-11-15):
| Corner | f (Hz) | group | coupling max(cx, cy) (cx / cy) | rotor order reaches it in 6,000-11,415 rpm? | single-mode FC accel on resonance (m/s2) | fraction of 30 | separation to the five operating rpm | Verdict |
|---|---|---|---|---|---|---|---|---|
| kd | 61 | rib 59%, spar 29% | 0.30 (0.30 / 0.18) | no (unreachable) | - | - | 47 % | PASS (no rotor order reaches it) |
| kd | 127 | spar 59%, rib 30% | 0.08 (0.00 / 0.08) | 1P at 7,640 rpm | 0.00 | 0.000 | 1 % | PASS by forced response |
| kd | 161 | spar 60%, bridge 17% | 0.03 (0.03 / 0.00) | 1P at 9,634 rpm | 0.00 | 0.000 | 18 % | PASS by forced response |
| kd | 173 | spar 73%, rib 20% | 0.02 (0.02 / 0.02) | 1P at 10,407 rpm | 2.80 | 0.093 | 25 % | PASS by forced response |
| kd | 252 | fin 48%, rib 36% | 0.01 (0.00 / 0.01) | 2P at 7,563 rpm | 0.00 | 0.000 | 0 % | PASS by forced response |
| kd | 255 | fin 52%, rib 38% | 0.01 (0.00 / 0.01) | 2P at 7,649 rpm | 0.01 | 0.000 | 1 % | PASS by forced response |
| kd | 319 | fin 87%, spar 10% | 0.05 (0.01 / 0.05) | 2P at 9,577 rpm | 0.06 | 0.002 | 17 % | PASS by forced response |
| kd | 319 | fin 83%, spar 13% | 0.00 (0.00 / 0.00) | 2P at 9,582 rpm | 0.03 | 0.001 | 17 % | PASS by forced response |
| kd | 324 | spar 80%, rib 9% | 0.01 (0.00 / 0.01) | 2P at 9,717 rpm | 0.00 | 0.000 | 19 % | PASS by forced response |
| kd | 342 | arm 99%, bridge 1% | 0.03 (0.02 / 0.03) | 2P at 10,270 rpm | 0.06 | 0.002 | 25 % | PASS by forced response |
| kd | 343 | arm 98%, bridge 1% | 0.05 (0.02 / 0.05) | 2P at 10,294 rpm | 0.05 | 0.002 | 26 % | PASS by forced response |
| kd | 344 | arm 100%, bridge 0% | 0.00 (0.00 / 0.00) | 2P at 10,324 rpm | 0.00 | 0.000 | 26 % | PASS by forced response |
| kd | 344 | arm 100%, fin 0% | 0.00 (0.00 / 0.00) | 2P at 10,324 rpm | 0.00 | 0.000 | 26 % | PASS by forced response |
| kd | 358 | spar 57%, fin 29% | 0.02 (0.02 / 0.00) | 2P at 10,731 rpm | 1.25 | 0.042 | 31 % | PASS by forced response |
| kd | 359 | fin 78%, spar 17% | 0.23 (0.03 / 0.23) | 2P at 10,763 rpm | 0.43 | 0.014 | 31 % | PASS by forced response |
| kd | 370 | fin 66%, spar 21% | 0.02 (0.02 / 0.00) | 2P at 11,115 rpm | 0.87 | 0.029 | 36 % | PASS by forced response |
| kd | 376 | arm 52%, bridge 35% | 0.31 (0.00 / 0.31) | 2P at 11,289 rpm | 0.00 | 0.000 | 38 % | PASS by forced response |
| kd | 402 | spar 90%, fin 5% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 47 % | PASS (no rotor order reaches it) |
| kd | 443 | bridge 78%, spar 21% | 0.11 (0.03 / 0.11) | no (unreachable) | - | - | 62 % | PASS (no rotor order reaches it) |
| kd | 449 | spar 73%, fin 13% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 64 % | PASS (no rotor order reaches it) |
| kd | 466 | spar 43%, bridge 41% | 0.21 (0.12 / 0.21) | no (unreachable) | - | - | 71 % | PASS (no rotor order reaches it) |
| kd | 474 | bridge 77%, arm 17% | 0.17 (0.00 / 0.17) | no (unreachable) | - | - | 74 % | PASS (no rotor order reaches it) |
| kd | 491 | bridge 94%, spar 4% | 0.05 (0.05 / 0.04) | no (unreachable) | - | - | 80 % | PASS (no rotor order reaches it) |
| kd | 506 | bridge 63%, arm 24% | 0.20 (0.00 / 0.20) | no (unreachable) | - | - | 85 % | PASS (no rotor order reaches it) |
| kd | 519 | bridge 86%, spar 14% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 90 % | PASS (no rotor order reaches it) |
| kd | 576 | arm 72%, bridge 25% | 0.30 (0.30 / 0.04) | no (unreachable) | - | - | 111 % | PASS (no rotor order reaches it) |
| kd | 583 | arm 85%, bridge 14% | 0.32 (0.32 / 0.08) | no (unreachable) | - | - | 113 % | PASS (no rotor order reaches it) |
| kd | 624 | arm 100%, bridge 0% | 0.30 (0.30 / 0.11) | no (unreachable) | - | - | 129 % | PASS (no rotor order reaches it) |
| kd | 624 | arm 100%, fin 0% | 0.30 (0.11 / 0.30) | no (unreachable) | - | - | 129 % | PASS (no rotor order reaches it) |
| kd | 626 | arm 99%, spar 1% | 0.37 (0.00 / 0.37) | no (unreachable) | - | - | 129 % | PASS (no rotor order reaches it) |
| kd | 627 | spar 88%, bridge 8% | 0.03 (0.00 / 0.03) | no (unreachable) | - | - | 130 % | PASS (no rotor order reaches it) |
| kd | 629 | arm 100%, bridge 0% | 0.40 (0.01 / 0.40) | no (unreachable) | - | - | 130 % | PASS (no rotor order reaches it) |
| kd | 630 | arm 99%, bridge 0% | 0.32 (0.32 / 0.00) | no (unreachable) | - | - | 131 % | PASS (no rotor order reaches it) |
| kd | 711 | spar 94%, bridge 4% | 0.02 (0.00 / 0.02) | no (unreachable) | - | - | 160 % | PASS (no rotor order reaches it) |
| kd | 750 | spar 73%, bridge 26% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 175 % | PASS (no rotor order reaches it) |
| nom | 63 | rib 59%, spar 26% | 0.36 (0.36 / 0.22) | no (unreachable) | - | - | 46 % | PASS (no rotor order reaches it) |
| nom | 133 | spar 61%, rib 28% | 0.08 (0.00 / 0.08) | 1P at 8,001 rpm | 0.00 | 0.000 | 2 % | PASS by forced response |
| nom | 172 | spar 60%, bridge 17% | 0.03 (0.03 / 0.00) | 1P at 10,320 rpm | 0.00 | 0.000 | 26 % | PASS by forced response |
| nom | 183 | spar 76%, rib 18% | 0.02 (0.02 / 0.01) | 1P at 10,994 rpm | 3.00 | 0.100 | 21 % | PASS by forced response |
| nom | 270 | fin 47%, rib 36% | 0.01 (0.00 / 0.01) | 2P at 8,091 rpm | 0.00 | 0.000 | 1 % | PASS by forced response |
| nom | 273 | fin 52%, rib 38% | 0.01 (0.00 / 0.01) | 2P at 8,190 rpm | 0.01 | 0.000 | 0 % | PASS by forced response |
| nom | 342 | fin 81%, spar 9% | 0.06 (0.01 / 0.06) | 2P at 10,256 rpm | 0.09 | 0.003 | 25 % | PASS by forced response |
| nom | 342 | fin 83%, spar 13% | 0.00 (0.00 / 0.00) | 2P at 10,264 rpm | 0.04 | 0.001 | 25 % | PASS by forced response |
| nom | 343 | arm 99%, bridge 1% | 0.03 (0.01 / 0.03) | 2P at 10,278 rpm | 0.06 | 0.002 | 25 % | PASS by forced response |
| nom | 343 | arm 93%, fin 6% | 0.01 (0.01 / 0.01) | 2P at 10,304 rpm | 0.01 | 0.000 | 26 % | PASS by forced response |
| nom | 344 | arm 100%, fin 0% | 0.00 (0.00 / 0.00) | 2P at 10,324 rpm | 0.00 | 0.000 | 26 % | PASS by forced response |
| nom | 344 | arm 100%, spar 0% | 0.00 (0.00 / 0.00) | 2P at 10,324 rpm | 0.00 | 0.000 | 26 % | PASS by forced response |
| nom | 346 | spar 80%, rib 9% | 0.02 (0.00 / 0.02) | 2P at 10,368 rpm | 0.00 | 0.000 | 27 % | PASS by forced response |
| nom | 383 | spar 57%, fin 29% | 0.02 (0.02 / 0.00) | no (unreachable) | - | - | 40 % | PASS (no rotor order reaches it) |
| nom | 384 | fin 78%, spar 17% | 0.23 (0.03 / 0.23) | no (unreachable) | - | - | 41 % | PASS (no rotor order reaches it) |
| nom | 397 | fin 66%, spar 21% | 0.02 (0.02 / 0.00) | no (unreachable) | - | - | 45 % | PASS (no rotor order reaches it) |
| nom | 398 | arm 48%, bridge 37% | 0.30 (0.00 / 0.30) | no (unreachable) | - | - | 46 % | PASS (no rotor order reaches it) |
| nom | 430 | spar 89%, fin 5% | 0.01 (0.01 / 0.01) | no (unreachable) | - | - | 57 % | PASS (no rotor order reaches it) |
| nom | 457 | bridge 81%, spar 18% | 0.09 (0.02 / 0.09) | no (unreachable) | - | - | 67 % | PASS (no rotor order reaches it) |
| nom | 480 | bridge 85%, arm 12% | 0.15 (0.00 / 0.15) | no (unreachable) | - | - | 76 % | PASS (no rotor order reaches it) |
| nom | 481 | spar 73%, fin 13% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 76 % | PASS (no rotor order reaches it) |
| nom | 499 | spar 43%, bridge 41% | 0.21 (0.12 / 0.21) | no (unreachable) | - | - | 83 % | PASS (no rotor order reaches it) |
| nom | 505 | bridge 90%, spar 8% | 0.07 (0.05 / 0.07) | no (unreachable) | - | - | 85 % | PASS (no rotor order reaches it) |
| nom | 536 | bridge 54%, arm 33% | 0.23 (0.00 / 0.23) | no (unreachable) | - | - | 96 % | PASS (no rotor order reaches it) |
| nom | 556 | bridge 86%, spar 14% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 104 % | PASS (no rotor order reaches it) |
| nom | 617 | arm 72%, bridge 25% | 0.30 (0.30 / 0.04) | no (unreachable) | - | - | 126 % | PASS (no rotor order reaches it) |
| nom | 624 | arm 86%, bridge 14% | 0.32 (0.32 / 0.08) | no (unreachable) | - | - | 128 % | PASS (no rotor order reaches it) |
| nom | 669 | arm 100%, spar 0% | 0.24 (0.24 / 0.21) | no (unreachable) | - | - | 145 % | PASS (no rotor order reaches it) |
| nom | 669 | arm 100%, spar 0% | 0.24 (0.21 / 0.24) | no (unreachable) | - | - | 145 % | PASS (no rotor order reaches it) |
| nom | 669 | spar 90%, bridge 6% | 0.03 (0.00 / 0.03) | no (unreachable) | - | - | 145 % | PASS (no rotor order reaches it) |
| nom | 671 | arm 99%, spar 1% | 0.37 (0.00 / 0.37) | no (unreachable) | - | - | 146 % | PASS (no rotor order reaches it) |
| nom | 674 | arm 100%, bridge 0% | 0.40 (0.01 / 0.40) | no (unreachable) | - | - | 147 % | PASS (no rotor order reaches it) |
| nom | 674 | arm 99%, bridge 0% | 0.32 (0.32 / 0.00) | no (unreachable) | - | - | 147 % | PASS (no rotor order reaches it) |
| nom | 760 | spar 94%, bridge 4% | 0.02 (0.00 / 0.02) | no (unreachable) | - | - | 178 % | PASS (no rotor order reaches it) |
| hi | 62 | rib 54%, spar 37% | 0.15 (0.00 / 0.15) | no (unreachable) | - | - | 46 % | PASS (no rotor order reaches it) |
| hi | 75 | rib 58%, spar 29% | 0.30 (0.30 / 0.17) | no (unreachable) | - | - | 36 % | PASS (no rotor order reaches it) |
| hi | 155 | spar 58%, rib 30% | 0.08 (0.00 / 0.08) | 1P at 9,306 rpm | 0.00 | 0.000 | 14 % | PASS by forced response |
| hi | 195 | spar 60%, bridge 17% | 0.03 (0.03 / 0.00) | no (unreachable) | - | - | 16 % | PASS (no rotor order reaches it) |
| hi | 211 | spar 73%, rib 20% | 0.02 (0.02 / 0.02) | 2P at 6,332 rpm | 0.46 | 0.015 | 9 % | PASS by forced response |
| hi | 306 | fin 48%, rib 36% | 0.01 (0.00 / 0.01) | 2P at 9,188 rpm | 0.00 | 0.000 | 12 % | PASS by forced response |
| hi | 310 | fin 52%, rib 38% | 0.01 (0.00 / 0.01) | 2P at 9,291 rpm | 0.01 | 0.000 | 13 % | PASS by forced response |
| hi | 388 | fin 87%, spar 10% | 0.05 (0.01 / 0.05) | no (unreachable) | - | - | 42 % | PASS (no rotor order reaches it) |
| hi | 388 | fin 83%, spar 13% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 42 % | PASS (no rotor order reaches it) |
| hi | 394 | spar 80%, rib 9% | 0.01 (0.00 / 0.01) | no (unreachable) | - | - | 44 % | PASS (no rotor order reaches it) |
| hi | 419 | arm 99%, bridge 1% | 0.03 (0.02 / 0.03) | no (unreachable) | - | - | 53 % | PASS (no rotor order reaches it) |
| hi | 420 | arm 98%, bridge 1% | 0.05 (0.02 / 0.05) | no (unreachable) | - | - | 54 % | PASS (no rotor order reaches it) |
| hi | 421 | arm 100%, bridge 0% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 54 % | PASS (no rotor order reaches it) |
| hi | 421 | arm 100%, bridge 0% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 54 % | PASS (no rotor order reaches it) |
| hi | 434 | spar 57%, fin 29% | 0.02 (0.02 / 0.00) | no (unreachable) | - | - | 59 % | PASS (no rotor order reaches it) |
| hi | 436 | fin 78%, spar 17% | 0.22 (0.03 / 0.22) | no (unreachable) | - | - | 60 % | PASS (no rotor order reaches it) |
| hi | 450 | fin 66%, spar 21% | 0.02 (0.02 / 0.00) | no (unreachable) | - | - | 65 % | PASS (no rotor order reaches it) |
| hi | 458 | arm 52%, bridge 35% | 0.31 (0.00 / 0.31) | no (unreachable) | - | - | 68 % | PASS (no rotor order reaches it) |
| hi | 489 | spar 90%, fin 5% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 79 % | PASS (no rotor order reaches it) |
| hi | 540 | bridge 78%, spar 21% | 0.11 (0.03 / 0.11) | no (unreachable) | - | - | 98 % | PASS (no rotor order reaches it) |
| hi | 545 | spar 73%, fin 13% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 100 % | PASS (no rotor order reaches it) |
| hi | 566 | spar 43%, bridge 41% | 0.21 (0.12 / 0.21) | no (unreachable) | - | - | 107 % | PASS (no rotor order reaches it) |
| hi | 579 | bridge 75%, arm 18% | 0.18 (0.00 / 0.18) | no (unreachable) | - | - | 112 % | PASS (no rotor order reaches it) |
| hi | 600 | bridge 94%, spar 4% | 0.05 (0.05 / 0.04) | no (unreachable) | - | - | 120 % | PASS (no rotor order reaches it) |
| hi | 617 | bridge 65%, arm 22% | 0.19 (0.00 / 0.19) | no (unreachable) | - | - | 126 % | PASS (no rotor order reaches it) |
| hi | 631 | bridge 86%, spar 14% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 131 % | PASS (no rotor order reaches it) |
| hi | 699 | arm 72%, bridge 25% | 0.30 (0.30 / 0.04) | no (unreachable) | - | - | 156 % | PASS (no rotor order reaches it) |
| hi | 708 | arm 85%, bridge 14% | 0.32 (0.32 / 0.08) | no (unreachable) | - | - | 159 % | PASS (no rotor order reaches it) |
| hi | 758 | arm 100%, spar 0% | 0.29 (0.29 / 0.13) | no (unreachable) | - | - | 178 % | PASS (no rotor order reaches it) |
| hi | 758 | arm 100%, spar 0% | 0.29 (0.13 / 0.29) | no (unreachable) | - | - | 178 % | PASS (no rotor order reaches it) |
| hi | 760 | arm 99%, spar 1% | 0.37 (0.00 / 0.37) | no (unreachable) | - | - | 178 % | PASS (no rotor order reaches it) |
| hi | 762 | spar 88%, bridge 8% | 0.03 (0.00 / 0.03) | no (unreachable) | - | - | 179 % | PASS (no rotor order reaches it) |
| hi | 764 | arm 100%, bridge 0% | 0.40 (0.01 / 0.40) | no (unreachable) | - | - | 180 % | PASS (no rotor order reaches it) |
| hi | 765 | arm 99%, bridge 0% | 0.32 (0.32 / 0.00) | no (unreachable) | - | - | 180 % | PASS (no rotor order reaches it) |

Forced response, full rpm sweep (all four rotors at the same rpm, 1P + 2P of all rotors added, worst-phase modal sum, all modes solved above; static thrust law for the 2P term at every rpm = conservative in cruise). Hard-mounted FC (D-186): foam tape taken rigid (mount frequency not measured, EST):
| Corner | zeta | worst FC accel 6,000-11,415 rpm, sum of axes (m/s2) at rpm | per-axis max / sqrt2 (VIBE-like) | MS vs 30 (sum of axes bound) | worst up to 10,343 rpm (all four duty 1.0, sag) | worst up to 9,349 rpm | cruise 7,300-7,600 (T 0.5 N EST) |
|---|---|---|---|---|---|---|---|
| kd | 1.0 % | 25.0 at 11,400 | 9.6 | +0.20 | 17.9 at 10,325 | 13.2 | 6.2 |
| kd | 0.5 % | 25.2 at 11,400 | 9.8 | +0.19 | 18.3 at 10,325 | 13.2 | 6.2 |
| nom | 1.0 % | 21.9 at 11,400 | 9.9 | +0.37 | 16.4 at 10,325 | 13.0 | 6.2 |
| nom | 0.5 % | 22.2 at 11,400 | 10.9 | +0.35 | 16.5 at 10,325 | 13.0 | 6.2 |
| hi | 1.0 % | 19.7 at 11,400 | 9.6 | +0.52 | 15.9 at 10,325 | 12.9 | 6.3 |
| hi | 0.5 % | 19.7 at 11,400 | 9.6 | +0.52 | 15.9 at 10,325 | 12.9 | 6.3 |
Sweep verdict: worst sum-of-axes 25.2 m/s2 (MS +0.19 vs 30 as a bound), worst per-axis rms-like 10.9 m/s2 (MS +1.74): PASS. Closes the T-083 open item 'extend the A-P10(b) sweep to 11,400 rpm' for the beam-FE model.

### 4b. T-084: same beam FE with the D-226 wing cell credited (FEA-lite sensitivity of the wing model; band and coupling rule unchanged)
Wing beam = spar + XPS core + glass +-45 skin plies (1 ply |y| <= 0.075, 3 plies to 0.40) + cove CF strip, spar + foam outboard of 0.40 (`T084_data/t084_cell_props.py`: the section model of landing_path_a P15 / P16; foam E 30 / G 8 MPa EST, ACP glass x Vf 0.70, strip 120 GPa EST). Lower bound: foam x0.5, skin x0.7, no strip. Corners scale the CF parts only. Pack, hub and lumps as above.
| wing model | corner | strong modes IN the band (f Hz, cx / cy) | highest strong below (margin to 96) | lowest strong above (margin to 328) | D-185 (a) |
|---|---|---|---|---|---|
| cell nominal | kd | none | 74.5 (+30 %) | 680 (+107 %) | PASS |
| cell nominal | nom | none | 77.0 (+25 %) | 723 (+121 %) | PASS |
| cell nominal | hi | none | 84.0 (+15 %) | nan (+nan %) | PASS |
| cell lower bound | kd | none | 69.3 (+39 %) | 582 (+77 %) | PASS |
| cell lower bound | nom | none | 71.4 (+35 %) | 608 (+86 %) | PASS |
| cell lower bound | hi | none | 80.5 (+20 %) | 595 (+82 %) | PASS |
Reading (T-084): with the cell credited the in-plane spar mode leaves the band (largest in-band coupling 0.21-0.27), but the symmetric wing-flap / cage-bounce mode (hub and pack bouncing on the bridge, arms flexing; 79-96 Hz) rises to the band's lower edge 96 Hz: in band at no corner. With the pack placed at its drawn x (rigid on the hub) instead of at the hub node it moves up further (94-107 Hz, `T084_report.md` s2.4). No lever within the BOM moves it robustly below 96 Hz (bridge 12x10 fails D-206 torsion). D-185 (a) is therefore NOT shown to pass by the beam FE in either wing model; the rule is not relaxed: open, T-084 report s2 options (tap test T-A-TAP on the built structure).

Not re-run here (listed in T066_record.md): the control-band gain-margin clause of iter3_run.md (`sitl/fu_cage.py`) with the X2216 masses / inertias, and a tap test of the built cage.

Fin out-of-plane EI 81.2 N m2 (kd, 16x14 tube), mass/length 99 g/m (tube + 3 mm foam fairing + tape); rib EI (25x23) 381 N m2 (was 14x12: 61). D-202 arm crossing: arms modelled as four 12x10 beams meeting at one hub node (see limits in T066_record.md).

### Mount stiffness and strength (limit load at the cap, design = x1.5 x1.15 x1.25 on printed / bonded, x1.5 x1.15 on CF)
| Item | Value | Allowable | MS | Result |
|---|---|---|---|---|
| Arm 10x8 root bending, thrust 13.08 N at 0.246 m = 3.22 N m | 96 MPa | 350 | +2.65 | PASS (T-083 cup checks: 63.38 MPa, MS +4.52 with torque) |
| Arm, prop strike 30 N (EST) at lever 0.246 + 0.080 m = 9.8 N m (lever as t083_cup_checks.md: MS +0.82) | 291 MPa | 350 | +0.20 | PASS |
| Bridge 16x14 in prop strike, 4.7 N m | 49 MPa | 350 | +6.21 | PASS |
| Bridge 16x14, max control pitch moment 3.77 N m | 39 MPa | 350 | +7.96 | PASS |
| Bridge, pack + hub + tray + doublers at 12 g crash (358 g x 12 g x 0.1295 m = 5.5 N m, A-P5), struts ignored | 57 MPa | 350 | +5.19 | PASS |
| Arm tip stiffness 4.1 N/mm: thrust deflection | 3.21 mm (T-083: 2.0 mm) | - | - | info |
| Hub pitch rotation under the max control moment: M L / EI (bridge 16x14, 93.2 N m2, bridge alone, no struts) | 0.3 deg | - | - | info; soft-mount note of the iteration-1 row is superseded: the pitch mode is in the FE table above |
| Bridge buckling under the thrust sum at the cap 4 x 13.08 x cos 17 deg = 50 N (cantilever-pin K=2, L 0.1295 m, x KF) | P_cr 13711 N | | +157.9 | PASS |
| Motor screws / X-mount / cup rows | carried from `mechanism/out/T083_data/t083_cup_checks.md` (X2216 on the X-mount, 4 x M3): min MS +0.46 (plate strip at the nut, -y bolts), all PASS | | +0.46 | PASS (carried, s6) |

## 5. C5 landing on fin-tip feet (rigid-body dynamics + hand calculation)
Static (drawn pads, CG 22.96 mm aft of LE from cad_mass.json, ground plane x 0.3405): tip-over narrow axis **31.0 deg: PASS vs A-P9 30 deg** (T-084: fin tube ends at FIN_H 0.1937 m, option T3 of the T-068 decision s4; was 29.2 deg at FIN_H 0.180. Pad centre, CG z ignored, as T-066; the D-215 A-P9 pivot, the outer pad edge on the CG z side, gives 30.88 deg here and >= 31.00 deg over both trim ends, drawn and tallied CG: `mechanism/out/T084_data/tipover_t084.txt`), wide axis 50.1 deg. Parked broadside to the wind: tips at 7.6 m/s; restoring / overturning at 5 m/s 2.29. I (kg m2, CAD part-table model scaled to 1.9625 kg): [0.107, 0.0412, 0.1202].
Demand basis (T-083, reused): pad plateau 38 N, usable stroke 22 mm, pad x 0.3405 m, z 0.1907 m (the drawn 33 mm pad, D-277, as D-279), mass 1.9625 kg, CG from cad_mass.json (22.96 mm), CAD part-table mass model rebuilt from the current CAD (`T066_data/cad_part_table_T066.json`, 139 parts, basic 1.7142 kg), friction mu 0.40 / 0.30, pad zeta 0.02 / 0.05 / 0.10 (EST, TP-3 measures it), dt 0.2 ms.
Sim = `landing_a.py` (6 dof, 4 elasto-plastic feet, Coulomb friction, rotor lift 2/3 W to 0.3 s then 0 at 0.6 s), 21 cases x 3 zeta x 2 mu = 126 runs. Rib-root check: the 25x23 CF rib (OD 25 / ID 23 mm, root x 70.5 mm) under bending, torsion and axial load, all four feet resolved in the body frame at every step, RF = 1 / sqrt((KF (M/Z + N/A) / 350 MPa)^2 + (KF T r / J / 30 MPa)^2), KF 1.725, both allowables EST (no coupon); the RB value is then divided by the DAF 2.23 (D-223 wing / rib; x1.5 floor stays).

Table at pad zeta 0.05, mu 0.40 (the iteration-1 basis):
| Case | max stroke (mm) of 22 | permanent set (mm) | peak foot load (N) | side load (N) | n at CG | end tilt (deg) | drift (mm) | rib-root RF, rigid-body | rib-root RF x2.23 |
|---|---|---|---|---|---|---|---|---|---|
| hard level | 8.8 | 7.3 | 50 | 15 | 10.4 | 0.0 | 12 | 7.54 | 3.38 |
| hard 10 narrow | 15.2 | 13.7 | 50 | 20 | 5.2 | 1.8 | 119 | 12.44 | 5.58 |
| hard 10 narrow neg | 14.8 | 13.3 | 50 | 20 | 6.1 | 1.7 | 113 | 11.93 | 5.35 |
| hard 10 wide | 9.4 | 7.9 | 53 | 21 | 5.4 | 0.1 | 58 | 3.46 | 1.55 |
| hard 7/7 combo | 12.9 | 11.4 | 56 | 22 | 6.8 | 1.2 | 14 | 3.34 | 1.50 |
| hard 10 narrow + drift .5 | 18.0 | 16.5 | 50 | 20 | 5.2 | 2.5 | 58 | 6.86 | 3.08 |
| hard 10 wide + drift .5 y | 12.0 | 10.5 | 56 | 22 | 5.8 | 0.4 | 130 | 5.02 | 2.25 |
| normal level .5 | 2.3 | 0.8 | 41 | 15 | 8.6 | 0.0 | 7 | 5.68 | 2.55 |
| normal 10 narrow .5 | 3.5 | 2.0 | 42 | 16 | 7.8 | 0.2 | 102 | 7.46 | 3.34 |
| normal 10 wide .5 + drift | 7.0 | 5.5 | 50 | 20 | 5.1 | 0.4 | 112 | 4.40 | 1.97 |
| SITL Tb_h5 wide (y drift) | 6.6 | 5.1 | 50 | 20 | 4.9 | 0.3 | 87 | 2.59 | 1.16 |
| SITL Tb_h5 narrow (z drift) | 4.6 | 3.1 | 44 | 18 | 4.9 | 0.3 | 97 | 4.56 | 2.05 |
| SITL Ta_h5 wide (y drift) | 7.5 | 6.0 | 50 | 20 | 4.9 | 0.3 | 104 | 3.95 | 1.77 |
| SITL Ta_h5 narrow (z drift) | 5.1 | 3.6 | 45 | 17 | 6.4 | 0.5 | 117 | 6.19 | 2.77 |
| SITL Z5_b45 wide (y drift) | 7.0 | 5.5 | 50 | 20 | 5.0 | 0.3 | 112 | 2.80 | 1.25 |
| SITL Z5_b45 narrow (z drift) | 5.9 | 4.4 | 45 | 18 | 6.4 | 0.5 | 125 | 5.70 | 2.56 |
| SITL Lb_5e wide (y drift) | 8.2 | 6.7 | 50 | 18 | 7.2 | 0.5 | 91 | 8.84 | 3.96 |
| SITL Lb_5e narrow (z drift) | 7.2 | 5.7 | 47 | 18 | 5.8 | 0.7 | 92 | 5.47 | 2.45 |
| SITL Z5_gb45 wide (y drift) | 6.3 | 4.8 | 49 | 20 | 5.1 | 0.3 | 101 | 6.38 | 2.86 |
| SITL Z5_gb45 narrow (z drift) | 7.0 | 5.5 | 46 | 18 | 5.7 | 0.7 | 86 | 6.31 | 2.83 |
| hard 16 wide + drift .5 y | 12.1 | 10.6 | 55 | 22 | 5.6 | 0.3 | 177 | 4.19 | 1.88 |

Envelope over all 21 cases, by pad zeta and friction:
| zeta | mu | worst stroke (mm) of 22 | worst end tilt (deg, limit 3.0) | peak n (g, A-P5 limit 12) | peak foot load (N) | worst side load (N) | min rib-root RF (RB) | min rib-root RF x2.23 | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0.02 | 0.4 | 20.9 | 2.74 | 8.8 | 45 | 18 | 2.50 | 1.12 | PASS |
| 0.02 | 0.3 | 17.1 | 2.25 | 8.8 | 46 | 14 | 3.75 | 1.68 | PASS |
| 0.05 | 0.4 | 18.0 | 2.45 | 10.4 | 56 | 22 | 2.59 | 1.16 | PASS |
| 0.05 | 0.3 | 15.0 | 1.97 | 10.4 | 60 | 18 | 3.29 | 1.48 | PASS |
| 0.1 | 0.4 | 15.0 | 2.00 | 12.8 | 73 | 29 | 2.34 | 1.05 | FAIL: n > 12 g (A-P5) |
| 0.1 | 0.3 | 12.6 | 1.63 | 12.8 | 80 | 24 | 2.76 | 1.24 | FAIL: n > 12 g (A-P5) |

Rib-root RF at x2.23 (this file, rib 25x23 hand row) vs T-083 R1 / R2 rows: T-083 min 1.16 at zeta 0.05 and 1.06 over all zeta (rib at the node exit x 176 and at the root-fitting mouth); T-083b sensitivity at 1.873 kg: 1.12-1.13. This row is the rib at x 70.5 mm with feet resolved about the rib root, a different station, so the numbers are compared, not equated. Pad life: normal landings set the permanent set shown above; replace the pad at 10 mm cumulative set (EST carried from iteration 1; the pad is specified by its dynamic force, D-222).
Side load per foot: worst 29.4 N at mu 0.40 / 0.30 (pad friction is an assumption, not measured: drag-test the EVA/PE pad, TP-3). Limits: pad plateau, stroke, zeta and friction are specification values pending the bench drop test; the drawn pad is not the analysis pad (T083_report.md s5.2).

## 6. C6 joints, fasteners, bonds: CARRIED FORWARD from the records that replaced the iteration-1 hand rows (not recomputed here)
The iteration-1 rows of this section judged the PETG hub, PETG saddles, PETG root block, 0.1 mm CFRP fin skins, M3 motor screws and the PETG pack-tray flange. None of those parts exists in the current CAD (CGE-001 is a machined 6061 hub, D-220 / D-221; the D-226 centre node CGE-006 and bulkheads replace the saddles; FIN-003 is a 6061 fitting, D-229; the fin is a 16x14 tube + foam fairing; the motors sit on the SunnySky X-mount, T-083; the tray CGE-008 is a 1.2 mm windowed plate, T-077). Re-running the old formulas on parts that are not drawn would give no information, so each row is replaced by the judging record's value (all at KF 1.725 / KP 2.156, x2.23 on the T-083 demand unless stated; EST allowables except where marked V):
| Joint / part | Judging record | Min RF or MS (pad zeta 0.02 / 0.05 / 0.10 unless one value) | Basis | Verdict |
|---|---|---|---|---|
| FIN-003 6061 root fitting (ring, plug, plate, bonds Q1-Q8) | T083b_report.md s3 | RF 1.21 (zeta <= 0.05), 1.40 (0.02), 0.89 (0.10) | T-083 demand, x2.23, 6061 yield 240 MPa | PASS zeta <= 0.05; **FAIL at 0.10 (0.89)**; integrity-class peel rows 0.15-0.16 (outside the RF minimum, T-069 F-3, TP-4) |
| Whole D-226 cell, rib, bridge, strut, R4 clamp at the new 1.873 kg / CG 22.26 mm | T083b_report.md s4.3 | min 1.09 (R4 junction, zeta 0.05); zeta 0.10 min 0.66 (C3) | sensitivity re-run of the T-083 demand | PASS zeta <= 0.05; **FAIL at 0.10** |
| Centre node CGE-006 + bulkheads WNG-013 (C1-C7) | T083_report.md s5.3 / strength_table_t083.md (1.913 kg) | RF 1.16 (0.02) / 1.18 (0.05) / **0.66 (0.10, C3 flange bond)** | x2.23 | PASS zeta <= 0.05; FAIL at 0.10 |
| Fin node FIN-005 / FIN-009 / straps (N1-N6) | same | RF 1.24 / **1.11** / 0.83 (N3, N4a) | x2.23 | PASS zeta <= 0.05; FAIL at 0.10 |
| Rib FIN-002 25x23 (R1, R2) | same | RF 1.14 / 1.16 / 1.06 | x2.23, tau 30 MPa EST | PASS all zeta |
| Skin WNG-011 + WNG-014 (3 plies) K1-K3 | same | RF 1.32 / 1.16 / 0.76 (K1), 0.87 (K2) | x2.23, S 70 MPa lower bound EST | PASS zeta <= 0.05; FAIL at 0.10 |
| Wing section P15 / P16 | same | RF 1.39 / 1.23 / 0.80 (P15 foam shear) | x2.23 | PASS zeta <= 0.05; FAIL at 0.10 |
| Bridge CGE-004 16x14 (B1 bending at the socket mouth) | same | RF 1.39 / 1.21 / 0.93 | x2.23 | PASS zeta <= 0.05; FAIL at 0.10 |
| Strut CGE-005 8x6 + R4 clamp CGE-007 | same + strut_clamp_t083.md; T083b s4.3 | RF 1.40 / 1.13 (1.09 at 1.873 kg) / 0.87-0.90 | x2.23 | PASS zeta <= 0.05; FAIL at 0.10 |
| Motor mount + cup rows (X-mount, M3, plate strip, cup-to-arm bond) | T083_report.md s4, t083_cup_checks.md | MS +0.46 (plate strip at the nut) | limit x KF / KP, strike 30 N EST, cap 13.08 N | PASS |
| Arm tubes, arm bond, hub sockets and sleeves (landing, DAF 1.97) | T083_report.md s5; hub FEA (fea_hub.py runs d209 / d210) | see those records; G1 arm-tube B axial RF 0.94 passes only if measured pad zeta < about 0.088 (D-223) | DAF 1.97 on the arm tubes | see the record |

Summary of the carried landing rows: every class-RF row passes at pad zeta <= 0.05 (min 1.09); at zeta 0.10 nine row groups fail (min 0.66) and A-P5 12 g is exceeded (12.7 g). The pad zeta is an EST until the TP-3 drop test; this is a test gap, not a design change made here.