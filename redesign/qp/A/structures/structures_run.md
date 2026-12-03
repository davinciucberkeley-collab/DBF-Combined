> **Scope (T-066, 2026-11-22): re-baselined to the CURRENT concept A geometry** (CAD at commit ac983050; supersedes the T-065 note that this file held the QP-3 iteration-1 baseline). Tubes: spar 12x10, arms 10x8 continuous (D-202), bridge 16x14 + two 8x6 struts, rib 25x23 (D-226), fin tube 16x14; D-226 bulkheads / centre node / 3-ply skin, D-227 / D-228 X2216 V3 880KV on APC 9x4.5MR, D-229 6061 FIN-003 fitting. Mass 1.8796 kg predicted (T-083b), CAD basic 1.6831 kg (cad_mass.json 1.68956). Demand and DAF of T-083 / T-083b reused (pad 36 N / 24 mm, 21 cases (landing_path_a.cases(False); the T-083 text says 23, the function returns 21) x zeta 0.02 / 0.05 / 0.10 x mu 0.40 / 0.30; DAF 2.23 wing, 1.97 tubes). The ledger row's geometry list (arms 12x10, rib 14x12, bridge 16x14 + struts 6x4.5) is stale: the CAD has rib 25x23 and struts 8x6.

## 1. Structural mass: CAD declared masses (geometry arithmetic; `a_model.PARTS`, 131 parts)
| Group | CAD declared g | note |
|---|---|---|
| Wing (WNG: core, skins, bulkheads, spar, plugs, elevons, balance, caps, dampers) | 307.4 | |
| Fins (FIN: tube, rib, 6061 root fitting, node, fairings) + feet (GER) | 213.0 | |
| Cage (CGE: hub, arm tubes, cups, doublers, pins, bridge, struts, clamps, centre node, tray) | 234.3 | |
| Propulsion (PRP: motors, props, adapters, nuts, X-mounts, ESC) | 391.0 | |
| Power (PWR: pack, straps, pad) | 287.2 | |
| Avionics (AVN, HWC-001/003) | 73.7 | |
| Mechanisms (MEC, HWC-002) | 49.8 | |
| Harness (HRN) | 99.0 | |
| Hardware lump (HRD) | 27.8 | |
| **Total basic (CAD)** | **1683.1** | cad_mass.json mass_basic_kg 1689.6 g: MISMATCH |

Predicted = basic x 1.1174 + 0.032 x 1.47 (CALC-A-MASS-PRED, T083b_report.md s4.1): drawn 1.9278 kg; tallied (+7.0 g undrawn shoe cups EST, T-083b) 1.8796 kg (used for all loads below). MASS-GATE limit 1.5 kg: the predicted mass exceeds it by 380 g (gate not relaxed; build_a reports it, T-083b s6). The old bottom-up roll-up (iteration-1 tubes, 'MASS-GATE allocation' column) is replaced by the CAD part table above; the structure-only groups (Wing + Fins + Cage + Hardware) are 782 g against the frozen 473 g of iter3_run.md (+ D-187 balance lead 21 g = 494 g).

FE model inputs (all from the CAD part table, g): wing_g 320.04, avionics_g 213.80, centre_extra_g 86.06, pack_g 300.50, hub_extra_g 57.82, motor_g 103.24, foot_pad_m 5.00, root_g 32.24; bridge_yv 0.285 (STRUT_E y), x_hub -78.0 mm, x_fin 294 mm, fin tube foam 3 mm + tape 55 g/m2 carried from the iteration-3 setup (EST).

## 2. C1 loads (hand calculation; limit unless marked; ult = 1.5 x limit; mass 1.8796 kg)
Vs 13.51 m/s (CLmax 0.75 EST), VA = Vs sqrt(3.4) = 24.9, VC 17, VD 24 (D-186). a = 3.74/rad, mu_g 15.2, Kg 0.653.
| Case | n | Note |
|---|---|---|
| Gust U 8 m/s at VC | 3.42 -> stall-limited 1.58 | wing cannot make the gust n at 17 m/s |
| Gust U 4 m/s at VD (half, ASM-C1-UDE-D-FRAC) | 2.71 (stall line 3.16) | |
| Manoeuvre limit | +3.4 / -1.5 | A-P13 floor governs; ult +5.1 / -2.25; VA = 24.9 ~ VD |
| Spar root bending, flight n 3.4 (elliptical lift, inertia relief) | 1.77 N m (5.99 unrelieved) | design uses unrelieved 5.99 limit; relief lumps: wing half 160 g at 0.225, 2 motor assemblies 206 g at 0.228, arm half 25 g at 0.114, fin / rib / feet half 106 g at 0.38 |
| Hover 8 m/s gust broadside (plate Cd 2.0): wing force 17.2 N, spar root | 1.94 N m | below flight case |
| Cage pitch moment, upper pair at the cap (13.08 N each, T-083 s4) / lower pair 1.0 N | 3.77 N m on the bridge | the cap is the bound (A-P8 limit); hover thrust per motor 4.61 N |
| Prop strike (blade stops, one motor, 30 N along thrust EST; K09-L P1 fuse idea) | arm root 8.3 N m; bridge 4.7 N m | damage case |
| Transport drop 0.3 m (v 2.43 m/s), cradle stroke s, efficiency 0.5 (ASM-C1-CRUSH-EFF) | n = v^2/(2 g eta s): s 25 mm: 24.0 g; s 35 mm: 17.1 g; s 50 mm: 12.0 g; s 60 mm: 10.0 g | `-` box cradle not designed; s needs >= 40 mm for n <= 15 |
| Landing (see s5) | foot plateau 36 N, 24 mm, 4 feet | worst-case values from landing_a.py are tabulated in s5 |

## 3. C2 wing: spar and foam (spar 12x10, tube alone: the D-226 skin, bulkheads and foam stiffen it, none credited here)
| Check | Stress | Allowable | MS | Result |
|---|---|---|---|---|
| Spar root bending, ult x fitting, unrelieved 10.3 N m | 118 MPa | 350 | +1.98 | PASS |
| Spar shear at root (V / (A/2), KF) | 3.1 MPa | 30 | +8.6 | PASS |
| Spar tip deflection at n 3.4, elliptical load (CALC, E 70 GPa, EI 36.9 N m2, tube alone) | 7.5 mm of 450 mm semispan (1.7 %) | 5 % (EST) | | PASS |
| Same, tip-load bound (all lift at the tip, not physical) | 25.8 mm (5.7 %) | 5 % (EST) | | info (bound) |
| Spar wall under the clamp / plug zones (hoop) | PETG plugs WNG-003..005 (1.42 g each, parts table) at y = 0, +-0.285 (strut clamp), +-0.38 (rib clamp): C2 rule (unplugged ring failed by 20x) | - | - | plugs in the mass table |
| Foam shear around the spar from the bridge moment 3.77 N m (zone |y| <= 0.1, r 6 mm, x KP): the iteration-1 row | 180 kPa | 86 | -0.52 | **NOT A LOAD PATH since D-226**: the centre node (CGE-006, sleeve slip-fit on the spar, not bonded) and the bulkheads take the centre torque; judged by the C1-C7 rows of T083b s6 (min 1.09 at zeta 0.05); value shown for the record, not counted |
| Foam bearing at the fin slot (2 x 20 N side load, 65 x 23 mm, x KP): iteration-1 row | 57 kPa | 103 | +0.81 | PASS; the fin node is now the D-226 bulkhead + plates (rows N1-N6, T083b) so this is secondary |
| Foam shear, lift into spar slot (n 3.4, 1.8796 kg, 32 mm of bond, x1.5) | 3.3 kPa | 86 | +25 | PASS |
| Arm / motor attachments | none in foam: the cage hangs from the spar through the 6061 centre node (D-226) and the strut clamps; foam sees only the node pocket (R >= 3 mm corners, C6 rule) | - | - | - |
Fin elevon note: elevon span y 0.04-0.35 (common.py ELEV_Y0 / ELEV_Y1); the fin tube plane is y 0.38 (inner flank of the rib 0.3705).

## 4. C4 modes vs rotor orders (FEA-lite: 3-D Euler-Bernoulli beam frame, free-free, fe_a.py; no shell or solid model)
- hover derate 1.0 (1.8796 kg, prop_a.py hover): 6789 rpm: 1P 113 Hz, 2P 226 Hz
- hover derate 0.93 (1.8796 kg): 7048 rpm: 1P 117 Hz, 2P 235 Hz
- hover lean 1.3 W (8 m/s gust, derate 0.93): 8028 rpm: 1P 134 Hz, 2P 268 Hz
- cruise 17 m/s (QP-3, EST carried, mid): 7450 rpm: 1P 124 Hz, 2P 248 Hz
- all four at the 72 A limit, fresh: 11193 rpm: 1P 187 Hz, 2P 373 Hz
- all four duty 1.0, sag 14.92 V: 10200 rpm: 1P 170 Hz, 2P 340 Hz
Excluded band for strongly coupled modes (iter3 rule: f <= band_low / 1.2 or f >= 1.2 band_high over the hover and cruise rpm above): **94-321 Hz** (iter3_run.md MN2212: 84-304 Hz). The capped / full-duty states (10200-11193 rpm, 1P 170-187 Hz, 2P 340-373 Hz) are transients judged by the forced-response sweep, as iter3 did for 9,349 / 10,142 rpm.
FE model mass 1692 g vs CAD basic 1683 g (the model carries the declared masses; tubes by A x rho, lumps as above). Modes solved: 130 per corner, highest 3957 Hz (nom).

Modes with strong coupling to the motors (|phi| at motors in plane cy or thrust cx >= 0.5, mass-normalised), kd = E_CF 61 GPa, nom 70, hi 90 (fe_a corners; the PETG moduli are unused because the FE has no printed beam any more):
| Corner | f (Hz) | group | cx / cy (2 decimals) | worst separation to 1P / 2P at the five operating rpm | inside excluded band? | single-mode FC accel on resonance if a rotor order reaches it (m/s2, zeta 0.5 %, info) | Result |
|---|---|---|---|---|---|---|---|
| kd | 8 | spar 52% | 0.00 / 1.75 | 93 % | no | - | PASS (strong, outside the band) |
| kd | 12 | spar 62% | 1.91 / 0.16 | 90 % | no | - | PASS (strong, outside the band) |
| kd | 18 | bridge 54% | 0.00 / 1.67 | 84 % | no | - | PASS (strong, outside the band) |
| kd | 24 | arm 74% | 2.53 / 1.06 | 79 % | no | - | PASS (strong, outside the band) |
| kd | 24 | spar 57% | 0.93 / 1.46 | 79 % | no | - | PASS (strong, outside the band) |
| kd | 24 | arm 100% | 0.40 / 3.04 | 78 % | no | - | PASS (strong, outside the band) |
| kd | 24 | arm 100% | 3.04 / 0.40 | 78 % | no | - | PASS (strong, outside the band) |
| kd | 26 | arm 97% | 0.79 / 2.77 | 77 % | no | - | PASS (strong, outside the band) |
| kd | 28 | arm 73% | 2.32 / 0.00 | 75 % | no | - | PASS (strong, outside the band) |
| kd | 29 | arm 69% | 0.56 / 2.19 | 75 % | no | - | PASS (strong, outside the band) |
| kd | 31 | spar 64% | 1.28 / 0.00 | 73 % | no | - | PASS (strong, outside the band) |
| kd | 45 | spar 74% | 0.51 / 0.00 | 60 % | no | - | PASS (strong, outside the band) |
| kd | 45 | arm 74% | 1.31 / 1.18 | 60 % | no | - | PASS (strong, outside the band) |
| kd | 199 | spar 64% | 0.01 / 0.53 | 12 % | YES | - | **FAIL** (strong by the 0.5 rule, in band; limit not relaxed) |
| kd | 429 | spar 49% | 0.12 / 0.71 | 60 % | no | - | PASS (strong, outside the band) |
| kd | 517 | bridge 71% | 0.11 / 0.63 | 93 % | no | - | PASS (strong, outside the band) |
| nom | 8 | spar 53% | 0.00 / 1.72 | 93 % | no | - | PASS (strong, outside the band) |
| nom | 12 | spar 63% | 1.88 / 0.17 | 90 % | no | - | PASS (strong, outside the band) |
| nom | 19 | bridge 56% | 0.00 / 1.70 | 83 % | no | - | PASS (strong, outside the band) |
| nom | 25 | spar 58% | 0.95 / 1.43 | 78 % | no | - | PASS (strong, outside the band) |
| nom | 25 | arm 74% | 2.53 / 1.06 | 78 % | no | - | PASS (strong, outside the band) |
| nom | 26 | arm 100% | 3.06 / 0.09 | 77 % | no | - | PASS (strong, outside the band) |
| nom | 26 | arm 100% | 0.09 / 3.06 | 77 % | no | - | PASS (strong, outside the band) |
| nom | 28 | arm 97% | 0.79 / 2.77 | 75 % | no | - | PASS (strong, outside the band) |
| nom | 30 | arm 73% | 2.32 / 0.00 | 74 % | no | - | PASS (strong, outside the band) |
| nom | 31 | arm 70% | 0.57 / 2.20 | 73 % | no | - | PASS (strong, outside the band) |
| nom | 33 | spar 64% | 1.28 / 0.00 | 71 % | no | - | PASS (strong, outside the band) |
| nom | 48 | arm 72% | 1.30 / 1.18 | 58 % | no | - | PASS (strong, outside the band) |
| nom | 48 | spar 74% | 0.51 / 0.00 | 58 % | no | - | PASS (strong, outside the band) |
| nom | 213 | spar 64% | 0.01 / 0.53 | 6 % | YES | 0.08 (0.003 of 30) | **FAIL** (strong by the 0.5 rule, in band; limit not relaxed) |
| nom | 459 | spar 49% | 0.12 / 0.71 | 72 % | no | - | PASS (strong, outside the band) |
| nom | 554 | bridge 71% | 0.11 / 0.63 | 107 % | no | - | PASS (strong, outside the band) |
| hi | 10 | spar 52% | 0.00 / 1.75 | 91 % | no | - | PASS (strong, outside the band) |
| hi | 14 | spar 62% | 1.91 / 0.16 | 88 % | no | - | PASS (strong, outside the band) |
| hi | 22 | bridge 54% | 0.00 / 1.67 | 81 % | no | - | PASS (strong, outside the band) |
| hi | 29 | arm 74% | 2.53 / 1.06 | 75 % | no | - | PASS (strong, outside the band) |
| hi | 29 | spar 57% | 0.93 / 1.46 | 75 % | no | - | PASS (strong, outside the band) |
| hi | 30 | arm 100% | 1.53 / 2.66 | 74 % | no | - | PASS (strong, outside the band) |
| hi | 30 | arm 100% | 2.66 / 1.53 | 74 % | no | - | PASS (strong, outside the band) |
| hi | 32 | arm 97% | 0.79 / 2.77 | 72 % | no | - | PASS (strong, outside the band) |
| hi | 34 | arm 73% | 2.32 / 0.00 | 70 % | no | - | PASS (strong, outside the band) |
| hi | 35 | arm 69% | 0.55 / 2.19 | 69 % | no | - | PASS (strong, outside the band) |
| hi | 37 | spar 64% | 1.28 / 0.00 | 67 % | no | - | PASS (strong, outside the band) |
| hi | 54 | spar 74% | 0.51 / 0.00 | 52 % | no | - | PASS (strong, outside the band) |
| hi | 54 | arm 74% | 1.31 / 1.18 | 52 % | no | - | PASS (strong, outside the band) |
| hi | 241 | spar 64% | 0.01 / 0.53 | 1 % | YES | 0.10 (0.003 of 30) | **FAIL** (strong by the 0.5 rule, in band; limit not relaxed) |
| hi | 521 | spar 49% | 0.12 / 0.71 | 95 % | no | - | PASS (strong, outside the band) |
| hi | 628 | bridge 71% | 0.11 / 0.63 | 135 % | no | - | PASS (strong, outside the band) |

Strongly coupled modes inside the excluded band: kd 199 Hz, nom 213 Hz, hi 241 Hz.
Reading of the FAIL rows (T-084 root cause, `mechanism/out/T084_report.md` s2, `T084_data/modes_final.txt`): the mode is the wing's antisymmetric IN-PLANE (chordwise) bending with the cage swaying sideways on the bridge and struts. In this model the wing's in-plane stiffness is the 12x10 spar alone (EI 37 N m2); the drawn D-226 wing (foam core + 3-ply glass skin + cove CF strip) has 330-6,800 N m2 nominal and 185-1,650 N m2 at the lower bound (`T084_data/cell_props.txt`), so this mode is an artifact of the beam model: with the cell credited it leaves the band at every corner (s4b). Its coupling grew 0.45 -> 0.52 mainly because the strut end moved inboard 0.300 -> 0.285 m (0.42 -> 0.55) and the fin-root lumps grew 6 -> 32 g (0.48 -> 0.53). The rule is not relaxed here; s4b shows what the cell-credited model fails instead.
- kd: highest strongly coupled mode below the band 45 Hz (limit 94, margin 110 %); lowest above the band 429 Hz (limit 321, margin 33 %)
- nom: highest strongly coupled mode below the band 48 Hz (limit 94, margin 97 %); lowest above the band 459 Hz (limit 321, margin 43 %)
- hi: highest strongly coupled mode below the band 54 Hz (limit 94, margin 73 %); lowest above the band 521 Hz (limit 321, margin 62 %)

Weakly coupled modes (cx, cy < 0.5: fin out-of-plane, rib, spar, centre) 20-800 Hz. Each row carries its coupling and the FORCED-RESPONSE verdict (the 20 % separation screen is not the test for these, D-185 as ruled): single mode on resonance, zeta 0.5 % (EST), 4 rotors in the worst phase, U 1.0 g mm per rotor for 1P, 2P ripple 5 % of the static thrust at that rpm (EST); FC acceleration summed over the three axes (a bound on the per-axis VIBE, limit 30 m/s2, ardupilot.org/copter/docs/common-measuring-vibration.html, 2026-11-15):
| Corner | f (Hz) | group | coupling max(cx, cy) (cx / cy) | rotor order reaches it in 6,000-11,415 rpm? | single-mode FC accel on resonance (m/s2) | fraction of 30 | separation to the five operating rpm | Verdict |
|---|---|---|---|---|---|---|---|---|
| kd | 62 | rib 56%, spar 31% | 0.32 (0.32 / 0.18) | no (unreachable) | - | - | 45 % | PASS (no rotor order reaches it) |
| kd | 137 | spar 61%, rib 27% | 0.08 (0.00 / 0.08) | 1P at 8,216 rpm | 0.00 | 0.000 | 2 % | PASS by forced response |
| kd | 164 | spar 60%, bridge 17% | 0.03 (0.03 / 0.00) | 1P at 9,816 rpm | 0.00 | 0.000 | 22 % | PASS by forced response |
| kd | 192 | spar 72%, rib 19% | 0.02 (0.02 / 0.02) | no (unreachable) | - | - | 15 % | PASS (no rotor order reaches it) |
| kd | 268 | fin 56%, rib 41% | 0.01 (0.00 / 0.01) | 2P at 8,054 rpm | 0.00 | 0.000 | 0 % | PASS by forced response |
| kd | 269 | fin 55%, rib 41% | 0.00 (0.00 / 0.00) | 2P at 8,071 rpm | 0.01 | 0.000 | 1 % | PASS by forced response |
| kd | 329 | fin 90%, spar 7% | 0.15 (0.02 / 0.15) | 2P at 9,871 rpm | 0.21 | 0.007 | 23 % | PASS by forced response |
| kd | 332 | fin 83%, spar 14% | 0.01 (0.01 / 0.00) | 2P at 9,945 rpm | 0.15 | 0.005 | 24 % | PASS by forced response |
| kd | 348 | arm 99%, bridge 1% | 0.03 (0.02 / 0.03) | 2P at 10,443 rpm | 0.07 | 0.002 | 30 % | PASS by forced response |
| kd | 349 | arm 99%, bridge 1% | 0.03 (0.02 / 0.03) | 2P at 10,470 rpm | 0.03 | 0.001 | 30 % | PASS by forced response |
| kd | 350 | arm 100%, fin 0% | 0.00 (0.00 / 0.00) | 2P at 10,499 rpm | 0.00 | 0.000 | 31 % | PASS by forced response |
| kd | 350 | arm 100%, spar 0% | 0.00 (0.00 / 0.00) | 2P at 10,499 rpm | 0.00 | 0.000 | 31 % | PASS by forced response |
| kd | 358 | spar 72%, bridge 14% | 0.13 (0.00 / 0.13) | 2P at 10,753 rpm | 0.00 | 0.000 | 34 % | PASS by forced response |
| kd | 360 | spar 49%, fin 35% | 0.03 (0.03 / 0.00) | 2P at 10,808 rpm | 1.40 | 0.047 | 35 % | PASS by forced response |
| kd | 364 | fin 93%, spar 6% | 0.12 (0.02 / 0.12) | 2P at 10,929 rpm | 0.21 | 0.007 | 36 % | PASS by forced response |
| kd | 371 | fin 71%, spar 18% | 0.02 (0.02 / 0.00) | 2P at 11,132 rpm | 0.79 | 0.026 | 39 % | PASS by forced response |
| kd | 383 | arm 44%, spar 29% | 0.30 (0.00 / 0.30) | no (unreachable) | - | - | 43 % | PASS (no rotor order reaches it) |
| kd | 439 | bridge 63%, spar 36% | 0.10 (0.03 / 0.10) | no (unreachable) | - | - | 64 % | PASS (no rotor order reaches it) |
| kd | 466 | spar 77%, bridge 18% | 0.04 (0.00 / 0.04) | no (unreachable) | - | - | 74 % | PASS (no rotor order reaches it) |
| kd | 474 | bridge 78%, arm 16% | 0.18 (0.00 / 0.18) | no (unreachable) | - | - | 77 % | PASS (no rotor order reaches it) |
| kd | 493 | bridge 94%, spar 4% | 0.05 (0.05 / 0.05) | no (unreachable) | - | - | 84 % | PASS (no rotor order reaches it) |
| kd | 513 | bridge 67%, arm 24% | 0.20 (0.00 / 0.20) | no (unreachable) | - | - | 92 % | PASS (no rotor order reaches it) |
| kd | 519 | bridge 86%, spar 14% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 94 % | PASS (no rotor order reaches it) |
| kd | 576 | arm 72%, bridge 26% | 0.31 (0.31 / 0.02) | no (unreachable) | - | - | 115 % | PASS (no rotor order reaches it) |
| kd | 584 | arm 85%, bridge 14% | 0.34 (0.34 / 0.08) | no (unreachable) | - | - | 118 % | PASS (no rotor order reaches it) |
| kd | 625 | arm 100%, spar 0% | 0.33 (0.33 / 0.04) | no (unreachable) | - | - | 134 % | PASS (no rotor order reaches it) |
| kd | 625 | arm 100%, spar 0% | 0.33 (0.04 / 0.33) | no (unreachable) | - | - | 134 % | PASS (no rotor order reaches it) |
| kd | 626 | arm 99%, spar 0% | 0.37 (0.00 / 0.37) | no (unreachable) | - | - | 134 % | PASS (no rotor order reaches it) |
| kd | 630 | arm 100%, bridge 0% | 0.42 (0.01 / 0.42) | no (unreachable) | - | - | 135 % | PASS (no rotor order reaches it) |
| kd | 630 | arm 99%, bridge 0% | 0.33 (0.33 / 0.00) | no (unreachable) | - | - | 136 % | PASS (no rotor order reaches it) |
| kd | 688 | spar 65%, bridge 17% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 157 % | PASS (no rotor order reaches it) |
| kd | 735 | spar 93%, bridge 3% | 0.01 (0.00 / 0.01) | no (unreachable) | - | - | 175 % | PASS (no rotor order reaches it) |
| kd | 751 | spar 74%, rib 17% | 0.45 (0.01 / 0.45) | no (unreachable) | - | - | 180 % | PASS (no rotor order reaches it) |
| kd | 792 | spar 82%, bridge 12% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 196 % | PASS (no rotor order reaches it) |
| nom | 64 | rib 57%, spar 28% | 0.38 (0.38 / 0.22) | no (unreachable) | - | - | 44 % | PASS (no rotor order reaches it) |
| nom | 144 | spar 64%, rib 25% | 0.07 (0.00 / 0.07) | 1P at 8,625 rpm | 0.00 | 0.000 | 7 % | PASS by forced response |
| nom | 175 | spar 60%, bridge 17% | 0.03 (0.03 / 0.00) | 1P at 10,516 rpm | 0.00 | 0.000 | 23 % | PASS by forced response |
| nom | 203 | spar 74%, rib 17% | 0.02 (0.02 / 0.02) | 2P at 6,080 rpm | 0.41 | 0.014 | 10 % | PASS by forced response |
| nom | 287 | fin 56%, rib 41% | 0.01 (0.00 / 0.01) | 2P at 8,620 rpm | 0.00 | 0.000 | 7 % | PASS by forced response |
| nom | 288 | fin 55%, rib 41% | 0.00 (0.00 / 0.00) | 2P at 8,634 rpm | 0.01 | 0.000 | 8 % | PASS by forced response |
| nom | 348 | arm 99%, bridge 1% | 0.03 (0.02 / 0.03) | 2P at 10,452 rpm | 0.06 | 0.002 | 30 % | PASS by forced response |
| nom | 349 | arm 94%, fin 5% | 0.06 (0.02 / 0.06) | 2P at 10,470 rpm | 0.08 | 0.003 | 30 % | PASS by forced response |
| nom | 350 | arm 100%, spar 0% | 0.00 (0.00 / 0.00) | 2P at 10,499 rpm | 0.00 | 0.000 | 31 % | PASS by forced response |
| nom | 350 | arm 100%, fin 0% | 0.00 (0.00 / 0.00) | 2P at 10,499 rpm | 0.00 | 0.000 | 31 % | PASS by forced response |
| nom | 353 | fin 86%, spar 6% | 0.14 (0.01 / 0.14) | 2P at 10,582 rpm | 0.17 | 0.006 | 32 % | PASS by forced response |
| nom | 355 | fin 83%, spar 14% | 0.01 (0.01 / 0.00) | 2P at 10,654 rpm | 0.17 | 0.006 | 33 % | PASS by forced response |
| nom | 381 | spar 69%, bridge 16% | 0.15 (0.00 / 0.15) | no (unreachable) | - | - | 42 % | PASS (no rotor order reaches it) |
| nom | 386 | spar 49%, fin 35% | 0.03 (0.03 / 0.00) | no (unreachable) | - | - | 44 % | PASS (no rotor order reaches it) |
| nom | 390 | fin 93%, spar 6% | 0.12 (0.02 / 0.12) | no (unreachable) | - | - | 46 % | PASS (no rotor order reaches it) |
| nom | 397 | fin 71%, spar 18% | 0.02 (0.02 / 0.00) | no (unreachable) | - | - | 49 % | PASS (no rotor order reaches it) |
| nom | 406 | arm 39%, spar 34% | 0.28 (0.00 / 0.28) | no (unreachable) | - | - | 52 % | PASS (no rotor order reaches it) |
| nom | 454 | bridge 76%, spar 23% | 0.09 (0.02 / 0.09) | no (unreachable) | - | - | 70 % | PASS (no rotor order reaches it) |
| nom | 480 | bridge 85%, arm 13% | 0.16 (0.00 / 0.16) | no (unreachable) | - | - | 79 % | PASS (no rotor order reaches it) |
| nom | 492 | spar 74%, bridge 22% | 0.02 (0.02 / 0.01) | no (unreachable) | - | - | 84 % | PASS (no rotor order reaches it) |
| nom | 509 | bridge 76%, spar 21% | 0.08 (0.04 / 0.08) | no (unreachable) | - | - | 90 % | PASS (no rotor order reaches it) |
| nom | 542 | bridge 58%, arm 32% | 0.24 (0.00 / 0.24) | no (unreachable) | - | - | 102 % | PASS (no rotor order reaches it) |
| nom | 556 | bridge 86%, spar 14% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 108 % | PASS (no rotor order reaches it) |
| nom | 617 | arm 72%, bridge 26% | 0.31 (0.31 / 0.02) | no (unreachable) | - | - | 131 % | PASS (no rotor order reaches it) |
| nom | 625 | arm 86%, bridge 14% | 0.34 (0.34 / 0.08) | no (unreachable) | - | - | 133 % | PASS (no rotor order reaches it) |
| nom | 670 | arm 100%, spar 0% | 0.24 (0.23 / 0.24) | no (unreachable) | - | - | 150 % | PASS (no rotor order reaches it) |
| nom | 670 | arm 100%, bridge 0% | 0.24 (0.24 / 0.23) | no (unreachable) | - | - | 150 % | PASS (no rotor order reaches it) |
| nom | 671 | arm 99%, spar 0% | 0.37 (0.00 / 0.37) | no (unreachable) | - | - | 151 % | PASS (no rotor order reaches it) |
| nom | 675 | arm 100%, bridge 0% | 0.42 (0.01 / 0.42) | no (unreachable) | - | - | 152 % | PASS (no rotor order reaches it) |
| nom | 675 | arm 99%, bridge 0% | 0.33 (0.33 / 0.00) | no (unreachable) | - | - | 152 % | PASS (no rotor order reaches it) |
| nom | 737 | spar 65%, bridge 17% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 175 % | PASS (no rotor order reaches it) |
| nom | 785 | spar 92%, bridge 5% | 0.01 (0.00 / 0.01) | no (unreachable) | - | - | 193 % | PASS (no rotor order reaches it) |
| hi | 62 | rib 54%, spar 37% | 0.16 (0.00 / 0.16) | no (unreachable) | - | - | 45 % | PASS (no rotor order reaches it) |
| hi | 75 | rib 56%, spar 31% | 0.31 (0.31 / 0.18) | no (unreachable) | - | - | 33 % | PASS (no rotor order reaches it) |
| hi | 167 | spar 61%, rib 27% | 0.08 (0.00 / 0.08) | 1P at 10,005 rpm | 0.00 | 0.000 | 25 % | PASS by forced response |
| hi | 199 | spar 60%, bridge 17% | 0.03 (0.03 / 0.00) | no (unreachable) | - | - | 12 % | PASS (no rotor order reaches it) |
| hi | 233 | spar 72%, rib 19% | 0.02 (0.02 / 0.02) | 2P at 6,990 rpm | 0.51 | 0.017 | 1 % | PASS by forced response |
| hi | 326 | fin 56%, rib 41% | 0.01 (0.00 / 0.01) | 2P at 9,784 rpm | 0.00 | 0.000 | 22 % | PASS by forced response |
| hi | 327 | fin 55%, rib 41% | 0.00 (0.00 / 0.00) | 2P at 9,805 rpm | 0.01 | 0.000 | 22 % | PASS by forced response |
| hi | 400 | fin 90%, spar 7% | 0.15 (0.02 / 0.15) | no (unreachable) | - | - | 49 % | PASS (no rotor order reaches it) |
| hi | 403 | fin 83%, spar 14% | 0.01 (0.01 / 0.00) | no (unreachable) | - | - | 50 % | PASS (no rotor order reaches it) |
| hi | 426 | arm 99%, bridge 1% | 0.03 (0.02 / 0.03) | no (unreachable) | - | - | 59 % | PASS (no rotor order reaches it) |
| hi | 427 | arm 99%, bridge 1% | 0.03 (0.02 / 0.03) | no (unreachable) | - | - | 60 % | PASS (no rotor order reaches it) |
| hi | 429 | arm 100%, spar 0% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 60 % | PASS (no rotor order reaches it) |
| hi | 429 | arm 100%, spar 0% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 60 % | PASS (no rotor order reaches it) |
| hi | 436 | spar 72%, bridge 14% | 0.13 (0.00 / 0.13) | no (unreachable) | - | - | 63 % | PASS (no rotor order reaches it) |
| hi | 438 | spar 49%, fin 35% | 0.03 (0.03 / 0.00) | no (unreachable) | - | - | 64 % | PASS (no rotor order reaches it) |
| hi | 443 | fin 92%, spar 6% | 0.12 (0.02 / 0.12) | no (unreachable) | - | - | 65 % | PASS (no rotor order reaches it) |
| hi | 451 | fin 71%, spar 18% | 0.02 (0.02 / 0.00) | no (unreachable) | - | - | 68 % | PASS (no rotor order reaches it) |
| hi | 465 | arm 45%, spar 29% | 0.30 (0.00 / 0.30) | no (unreachable) | - | - | 74 % | PASS (no rotor order reaches it) |
| hi | 534 | bridge 61%, spar 38% | 0.10 (0.03 / 0.10) | no (unreachable) | - | - | 100 % | PASS (no rotor order reaches it) |
| hi | 567 | spar 76%, bridge 18% | 0.04 (0.00 / 0.04) | no (unreachable) | - | - | 112 % | PASS (no rotor order reaches it) |
| hi | 580 | bridge 76%, arm 17% | 0.18 (0.00 / 0.18) | no (unreachable) | - | - | 117 % | PASS (no rotor order reaches it) |
| hi | 602 | bridge 94%, spar 4% | 0.05 (0.05 / 0.05) | no (unreachable) | - | - | 125 % | PASS (no rotor order reaches it) |
| hi | 625 | bridge 69%, arm 23% | 0.20 (0.00 / 0.20) | no (unreachable) | - | - | 134 % | PASS (no rotor order reaches it) |
| hi | 630 | bridge 86%, spar 14% | 0.00 (0.00 / 0.00) | no (unreachable) | - | - | 135 % | PASS (no rotor order reaches it) |
| hi | 700 | arm 72%, bridge 26% | 0.31 (0.31 / 0.02) | no (unreachable) | - | - | 162 % | PASS (no rotor order reaches it) |
| hi | 709 | arm 85%, bridge 14% | 0.34 (0.34 / 0.08) | no (unreachable) | - | - | 165 % | PASS (no rotor order reaches it) |
| hi | 759 | arm 100%, fin 0% | 0.27 (0.19 / 0.27) | no (unreachable) | - | - | 184 % | PASS (no rotor order reaches it) |
| hi | 759 | arm 100%, spar 0% | 0.27 (0.27 / 0.19) | no (unreachable) | - | - | 184 % | PASS (no rotor order reaches it) |
| hi | 761 | arm 99%, spar 0% | 0.37 (0.00 / 0.37) | no (unreachable) | - | - | 184 % | PASS (no rotor order reaches it) |
| hi | 765 | arm 100%, bridge 0% | 0.42 (0.01 / 0.42) | no (unreachable) | - | - | 186 % | PASS (no rotor order reaches it) |
| hi | 766 | arm 99%, bridge 0% | 0.33 (0.33 / 0.00) | no (unreachable) | - | - | 186 % | PASS (no rotor order reaches it) |

Forced response, full rpm sweep (all four rotors at the same rpm, 1P + 2P of all rotors added, worst-phase modal sum, all modes solved above; static thrust law for the 2P term at every rpm = conservative in cruise). Hard-mounted FC (D-186): foam tape taken rigid (mount frequency not measured, EST):
| Corner | zeta | worst FC accel 6,000-11,415 rpm, sum of axes (m/s2) at rpm | per-axis max / sqrt2 (VIBE-like) | MS vs 30 (sum of axes bound) | worst up to 10,343 rpm (all four duty 1.0, sag) | worst up to 9,349 rpm | cruise 7,300-7,600 (T 0.5 N EST) |
|---|---|---|---|---|---|---|---|
| kd | 1.0 % | 24.7 at 11,400 | 10.3 | +0.21 | 16.5 at 10,325 | 12.9 | 6.0 |
| kd | 0.5 % | 25.4 at 11,400 | 10.7 | +0.18 | 16.6 at 10,325 | 12.9 | 6.0 |
| nom | 1.0 % | 21.0 at 11,400 | 9.4 | +0.43 | 16.1 at 10,325 | 12.8 | 6.0 |
| nom | 0.5 % | 21.1 at 11,400 | 9.4 | +0.42 | 16.1 at 10,325 | 12.8 | 6.0 |
| hi | 1.0 % | 19.3 at 11,400 | 9.3 | +0.55 | 15.6 at 10,325 | 12.7 | 6.1 |
| hi | 0.5 % | 19.3 at 11,400 | 9.3 | +0.55 | 15.6 at 10,325 | 12.7 | 6.1 |
Sweep verdict: worst sum-of-axes 25.4 m/s2 (MS +0.18 vs 30 as a bound), worst per-axis rms-like 10.7 m/s2 (MS +1.81): PASS. Closes the T-083 open item 'extend the A-P10(b) sweep to 11,400 rpm' for the beam-FE model.

### 4b. T-084: same beam FE with the D-226 wing cell credited (FEA-lite sensitivity of the wing model; band and coupling rule unchanged)
Wing beam = spar + XPS core + glass +-45 skin plies (1 ply |y| <= 0.075, 3 plies to 0.40) + cove CF strip, spar + foam outboard of 0.40 (`T084_data/t084_cell_props.py`: the section model of landing_path_a P15 / P16; foam E 30 / G 8 MPa EST, ACP glass x Vf 0.70, strip 120 GPa EST). Lower bound: foam x0.5, skin x0.7, no strip. Corners scale the CF parts only. Pack, hub and lumps as above.
| wing model | corner | strong modes IN the band (f Hz, cx / cy) | highest strong below (margin to 94) | lowest strong above (margin to 321) | D-185 (a) |
|---|---|---|---|---|---|
| cell nominal | kd | none | 74.6 (+26 %) | 694 (+116 %) | PASS |
| cell nominal | nom | none | 77.2 (+22 %) | 740 (+130 %) | PASS |
| cell nominal | hi | none | 84.4 (+12 %) | nan (+nan %) | PASS |
| cell lower bound | kd | none | 69.5 (+36 %) | 612 (+91 %) | PASS |
| cell lower bound | nom | none | 71.7 (+31 %) | 647 (+101 %) | PASS |
| cell lower bound | hi | none | 73.4 (+29 %) | 709 (+121 %) | PASS |
Reading (T-084): with the cell credited the in-plane spar mode leaves the band (largest in-band coupling 0.21-0.27), but the symmetric wing-flap / cage-bounce mode (hub and pack bouncing on the bridge, arms flexing; 79-96 Hz) rises to the band's lower edge 94 Hz: in band at no corner. With the pack placed at its drawn x (rigid on the hub) instead of at the hub node it moves up further (94-107 Hz, `T084_report.md` s2.4). No lever within the BOM moves it robustly below 94 Hz (bridge 12x10 fails D-206 torsion). D-185 (a) is therefore NOT shown to pass by the beam FE in either wing model; the rule is not relaxed: open, T-084 report s2 options (tap test T-A-TAP on the built structure).

Not re-run here (listed in T066_record.md): the control-band gain-margin clause of iter3_run.md (`sitl/fu_cage.py`) with the X2216 masses / inertias, and a tap test of the built cage.

Fin out-of-plane EI 81.2 N m2 (kd, 16x14 tube), mass/length 99 g/m (tube + 3 mm foam fairing + tape); rib EI (25x23) 381 N m2 (was 14x12: 61). D-202 arm crossing: arms modelled as four 12x10 beams meeting at one hub node (see limits in T066_record.md).

### Mount stiffness and strength (limit load at the cap, design = x1.5 x1.15 x1.25 on printed / bonded, x1.5 x1.15 on CF)
| Item | Value | Allowable | MS | Result |
|---|---|---|---|---|
| Arm 10x8 root bending, thrust 13.08 N at 0.246 m = 3.22 N m | 96 MPa | 350 | +2.65 | PASS (T-083 cup checks: 63.38 MPa, MS +4.52 with torque) |
| Arm, prop strike 30 N (EST) at lever 0.246 + 0.080 m = 9.8 N m (lever as t083_cup_checks.md: MS +0.82) | 291 MPa | 350 | +0.20 | PASS |
| Bridge 16x14 in prop strike, 4.7 N m | 49 MPa | 350 | +6.21 | PASS |
| Bridge 16x14, max control pitch moment 3.77 N m | 39 MPa | 350 | +7.96 | PASS |
| Bridge, pack + hub + tray + doublers at 12 g crash (358 g x 12 g x 0.1295 m = 5.5 N m, A-P5), struts ignored | 57 MPa | 350 | +5.18 | PASS |
| Arm tip stiffness 4.1 N/mm: thrust deflection | 3.21 mm (T-083: 2.0 mm) | - | - | info |
| Hub pitch rotation under the max control moment: M L / EI (bridge 16x14, 93.2 N m2, bridge alone, no struts) | 0.3 deg | - | - | info; soft-mount note of the iteration-1 row is superseded: the pitch mode is in the FE table above |
| Bridge buckling under the thrust sum at the cap 4 x 13.08 x cos 17 deg = 50 N (cantilever-pin K=2, L 0.1295 m, x KF) | P_cr 13711 N | | +157.9 | PASS |
| Motor screws / X-mount / cup rows | carried from `mechanism/out/T083_data/t083_cup_checks.md` (X2216 on the X-mount, 4 x M3): min MS +0.46 (plate strip at the nut, -y bolts), all PASS | | +0.46 | PASS (carried, s6) |

## 5. C5 landing on fin-tip feet (rigid-body dynamics + hand calculation)
Static (drawn pads, CG 24.21 mm aft of LE from cad_mass.json, ground plane x 0.3375): tip-over narrow axis **31.3 deg: PASS vs A-P9 30 deg** (T-084: fin tube ends at FIN_H 0.1937 m, option T3 of the T-068 decision s4; was 29.2 deg at FIN_H 0.180. Pad centre, CG z ignored, as T-066; the D-215 A-P9 pivot, the outer pad edge on the CG z side, gives 31.24 deg here and >= 31.00 deg over both trim ends, drawn and tallied CG: `mechanism/out/T084_data/tipover_t084.txt`), wide axis 50.5 deg. Parked broadside to the wind: tips at 7.6 m/s; restoring / overturning at 5 m/s 2.29. I (kg m2, CAD part-table model scaled to 1.8796 kg): [0.103, 0.0398, 0.1159].
Demand basis (T-083, reused): pad plateau 36 N, usable stroke 24 mm, pad x 0.3475 m, z 0.1911 m (analysis pad of D-222 s4.1, not the drawn pad), mass 1.8796 kg, CG from cad_mass.json (24.21 mm), CAD part-table mass model rebuilt from the current CAD (`T066_data/cad_part_table_T066.json`, 131 parts, basic 1.6330 kg), friction mu 0.40 / 0.30, pad zeta 0.02 / 0.05 / 0.10 (EST, TP-3 measures it), dt 0.2 ms.
Sim = `landing_a.py` (6 dof, 4 elasto-plastic feet, Coulomb friction, rotor lift 2/3 W to 0.3 s then 0 at 0.6 s), 21 cases x 3 zeta x 2 mu = 126 runs. Rib-root check: the 25x23 CF rib (OD 25 / ID 23 mm, root x 70.5 mm) under bending, torsion and axial load, all four feet resolved in the body frame at every step, RF = 1 / sqrt((KF (M/Z + N/A) / 350 MPa)^2 + (KF T r / J / 30 MPa)^2), KF 1.725, both allowables EST (no coupon); the RB value is then divided by the DAF 2.23 (D-223 wing / rib; x1.5 floor stays).

Table at pad zeta 0.05, mu 0.40 (the iteration-1 basis):
| Case | max stroke (mm) of 24 | permanent set (mm) | peak foot load (N) | side load (N) | n at CG | end tilt (deg) | drift (mm) | rib-root RF, rigid-body | rib-root RF x2.23 |
|---|---|---|---|---|---|---|---|---|---|
| hard level | 8.8 | 7.3 | 48 | 15 | 10.4 | 0.0 | 12 | 5.93 | 2.66 |
| hard 10 narrow | 15.2 | 13.7 | 48 | 19 | 5.2 | 1.8 | 116 | 13.19 | 5.91 |
| hard 10 narrow neg | 14.9 | 13.4 | 48 | 19 | 6.1 | 1.7 | 112 | 18.50 | 8.30 |
| hard 10 wide | 9.4 | 7.9 | 51 | 20 | 5.4 | 0.1 | 60 | 3.64 | 1.63 |
| hard 7/7 combo | 13.1 | 11.6 | 53 | 21 | 6.7 | 1.2 | 14 | 3.47 | 1.55 |
| hard 10 narrow + drift .5 | 18.0 | 16.5 | 48 | 19 | 5.3 | 2.5 | 61 | 7.89 | 3.54 |
| hard 10 wide + drift .5 y | 11.9 | 10.4 | 53 | 21 | 5.7 | 0.4 | 132 | 4.89 | 2.19 |
| normal level .5 | 2.3 | 0.8 | 40 | 14 | 8.6 | 0.0 | 8 | 5.94 | 2.66 |
| normal 10 narrow .5 | 3.5 | 2.0 | 40 | 16 | 7.2 | 0.1 | 94 | 5.38 | 2.41 |
| normal 10 wide .5 + drift | 7.0 | 5.5 | 48 | 19 | 5.1 | 0.4 | 114 | 4.73 | 2.12 |
| SITL Tb_h5 wide (y drift) | 6.5 | 5.0 | 48 | 19 | 4.9 | 0.3 | 89 | 2.63 | 1.18 |
| SITL Tb_h5 narrow (z drift) | 5.0 | 3.5 | 43 | 17 | 5.0 | 0.3 | 102 | 5.25 | 2.36 |
| SITL Ta_h5 wide (y drift) | 7.6 | 6.1 | 48 | 19 | 4.9 | 0.3 | 105 | 3.71 | 1.67 |
| SITL Ta_h5 narrow (z drift) | 5.8 | 4.3 | 44 | 17 | 4.8 | 0.6 | 122 | 4.81 | 2.16 |
| SITL Z5_b45 wide (y drift) | 7.0 | 5.5 | 48 | 19 | 5.0 | 0.4 | 112 | 3.28 | 1.47 |
| SITL Z5_b45 narrow (z drift) | 6.1 | 4.6 | 43 | 17 | 6.1 | 0.6 | 120 | 6.09 | 2.73 |
| SITL Lb_5e wide (y drift) | 7.9 | 6.4 | 48 | 17 | 7.3 | 0.5 | 97 | 8.88 | 3.98 |
| SITL Lb_5e narrow (z drift) | 7.8 | 6.3 | 45 | 18 | 6.3 | 0.8 | 96 | 5.58 | 2.50 |
| SITL Z5_gb45 wide (y drift) | 6.3 | 4.8 | 47 | 19 | 5.1 | 0.3 | 106 | 6.85 | 3.07 |
| SITL Z5_gb45 narrow (z drift) | 7.1 | 5.6 | 45 | 18 | 5.6 | 0.7 | 89 | 6.10 | 2.74 |
| hard 16 wide + drift .5 y | 12.0 | 10.5 | 53 | 21 | 5.6 | 0.3 | 183 | 4.59 | 2.06 |

Envelope over all 21 cases, by pad zeta and friction:
| zeta | mu | worst stroke (mm) of 24 | worst end tilt (deg, limit 3.0) | peak n (g, A-P5 limit 12) | peak foot load (N) | worst side load (N) | min rib-root RF (RB) | min rib-root RF x2.23 | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0.02 | 0.4 | 20.6 | 2.84 | 8.9 | 43 | 17 | 2.60 | 1.17 | PASS |
| 0.02 | 0.3 | 17.3 | 2.30 | 8.9 | 44 | 13 | 3.49 | 1.57 | PASS |
| 0.05 | 0.4 | 18.0 | 2.45 | 10.4 | 53 | 21 | 2.63 | 1.18 | PASS |
| 0.05 | 0.3 | 15.2 | 2.00 | 10.4 | 57 | 17 | 3.30 | 1.48 | PASS |
| 0.1 | 0.4 | 15.0 | 2.00 | 12.9 | 69 | 28 | 2.71 | 1.21 | FAIL: n > 12 g (A-P5) |
| 0.1 | 0.3 | 12.7 | 1.65 | 12.9 | 77 | 23 | 2.49 | 1.11 | FAIL: n > 12 g (A-P5) |

Rib-root RF at x2.23 (this file, rib 25x23 hand row) vs T-083 R1 / R2 rows: T-083 min 1.16 at zeta 0.05 and 1.06 over all zeta (rib at the node exit x 176 and at the root-fitting mouth); T-083b sensitivity at 1.873 kg: 1.12-1.13. This row is the rib at x 70.5 mm with feet resolved about the rib root, a different station, so the numbers are compared, not equated. Pad life: normal landings set the permanent set shown above; replace the pad at 10 mm cumulative set (EST carried from iteration 1; the pad is specified by its dynamic force, D-222).
Side load per foot: worst 27.7 N at mu 0.40 / 0.30 (pad friction is an assumption, not measured: drag-test the EVA/PE pad, TP-3). Limits: pad plateau, stroke, zeta and friction are specification values pending the bench drop test; the drawn pad is not the analysis pad (T083_report.md s5.2).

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