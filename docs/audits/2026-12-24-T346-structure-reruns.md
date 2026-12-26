# T-346: hub FE and elevon flutter on the settled CAD

2026-12-24. Paths: `A/` = `redesign/qp/A/`, `OUT/` = `A/mechanism/out/T346_sims/`. EST = estimate. Nothing committed.

## 1. Result

- **Hub FE: done on 2026-12-24 at 17:06 (section 9).** Every value stays under its allowable. The flight loads get 18 to 28 % smaller, one strike value gets larger: 37.0 of 40 MPa in the arm tube, thin.
- **Bridge torsion with the new cant: done, and it improves.** The worst flight roll moment falls from 5.16 to 2.94 N m.
- **Elevon flutter with the new balance strip: passes the 28.8 m/s line with the method used before.** The half-filled damper case is 29.0 m/s, so it stays very thin.
- **Elevon flutter with the CAD hinge inertia: one case fails.** Half-filled damper, cf 0.25, kd corner: 27.5 m/s against 28.8. All full-damper cases pass.

## 2. Hub FE

**Cant sense.** `A/structures/fea_hub.py` already reads it from the CAD (`C.CSENSE`, `A/cad/amodel/common.py`). I did not edit it. Its thrust axes match `motor_R` at all four stations (checked, difference below 1e-15).

**Loads.** The FE loads come from the thrust at the spin cap and at an uncapped fault. They do not depend on aircraft mass. So 1.981 kg does not enter.

**What ran.** `OUT/hub_t346.py` uses one solve for both cant senses, because the cant only changes the load combinations. It used a coarser mesh (MS 1.6, stored run 1.1). The solver finished the factorisation and was stopped during refinement (`OUT/hub_t346.log`).

**Memory.** MATLAB reached 9.4 GB and Python 2.5 GB. That is over the 6 GB limit given for this task.

**Restart** (from `OUT/`, when the laptop is free):

    HUB_MS=2.0 python -I hub_t346.py

- HUB_MS=2.0 should need about 6 GB (EST). With the default 1.6 it needs about 12 GB.
- It should take about 25 to 35 minutes (EST, from the 28 minute full-mesh re-run in `docs/analysis-records.md` AR-009).
- It sets itself to below-normal priority and uses 4 threads.
- Nothing is cached. The mesh file was deleted.
- It writes `hub_result_L0_t346_new.json` and `_old.json`.

**Still standing, not re-checked.** The stored stress table (`redesign/review/QP-5/FEA-HUB.md`, run d209) used the old cant on UR and LL. Do not treat its flight margins as current. The strike cases act on UR alone, so their loads also see the new UR axis.

## 3. Bridge torsion (same load set as the hub FE, statics only)

Source: `OUT/bridge_t346.py`, output `OUT/bridge_t346.txt`. Tube 16 x 14. Allowable 30 MPa (EST). No mesh is involved.

| Case | Roll moment, old cant (N m) | New (N m) | Stress x factor, old (MPa) | New (MPa) |
|---|---|---|---|---|
| F1 spin cap, x 1.725 | 4.80 | 2.73 | 24.86 | 14.13 |
| F2 motor fault, x 1.725 | 5.16 | 2.94 | 26.72 | 15.22 |
| S1 strike, x 1.0 | 2.42 | 2.42 | 7.28 | 7.28 |
| S2 strike, x 1.0 | 7.93 | 7.93 | 23.81 | 23.81 |
| S3 strike, x 1.0 | 2.30 | 2.30 | 6.90 | 6.90 |

The old column reproduces the stored values (5.16 and 7.93). S2 is now the highest bridge case.

## 4. Arm and cup FE: no re-run needed

This covers `A/structures/fea_arm_cup_ilay.py`, `fea_arm_t115cup.py` and `fea_arm.py`.

- They model one arm with the cup at +17 deg.
- The CAD cup is the same part at all four stations. It is symmetric about its mid-plane (`A/cad/amodel/wing.py`, cup features).
- So a cup at -17 deg is the mirror image of the modelled one. The load cases already include both signs of torque, gyro and imbalance. The results are the same.
- One thing does not mirror: the phase-lead hole in the arm tube, 18 mm from the hub. These models do not judge the tube inside 36 mm. The hub FE covers that zone.

## 5. Elevon flutter

Method: `A/mechanism/out/T293_sims/flutter_elevon_t293.py`, copied to `OUT/flutter_elevon_t346.py`. Fluid 40,000 cSt. Line 28.8 m/s. The old folder was not changed.

### Inputs

| Item | Old (T-293) | New | Source |
|---|---|---|---|
| Elevon core mass | 12.4 g | 12.4 g | `A/sitl/cad_mass.json`, 3 I / ce^2 with I = 1.5506e-5 kg m2, ce = 61.25 mm |
| Core CG aft of hinge | 21.44 mm | 21.44 mm | `cad_mass.json` `cg_aft_of_hinge_unbalanced_m` |
| Balance mass | 10.5 g | 10.92 g (lead 9.90, tabs 0.44, flock 0.58) | T-335 report |
| Balance CG ahead of hinge | 20.0 mm | 17.83 mm | (12.4 x 21.44 - 23.32 x 3.048) / 10.92 |
| Balance inertia about hinge | 4.20e-6 kg m2 (point mass) | 4.158e-6 kg m2 | `cad_mass.json` `hinge_inertia_balance_one_kgm2` |
| Total CG aft of hinge | about 2.4 mm in this model (CAD then 2.63) | 3.05 mm | `cad_mass.json` `cg_aft_of_hinge_balanced_m` |
| Wing part masses | 263.4 g | 241.9 g (wing core 105.7 to 84.2 g) | `OUT/cad_part_table_t346.json`, from the current CAD |

"New, CAD hinge inertia" also raises the core's hinge inertia from 9.58e-6 (what `flutter_a.py` builds) to the CAD's 1.5506e-5 kg m2. The old method never used the CAD value. The CAD figure treats the elevon as a flat plate (EST). The true value is likely between the two columns (EST).

### Wing stiffness "as flutter_a" (onset m/s; in brackets, unstable hinge-stiffness points up to 28.8)

| Case | Corner | Old T-293 | New | New, CAD hinge inertia |
|---|---|---|---|---|
| Hot, cf 0.25 | kd / nom / hi | 36.5 / 39.0 / 43.0 | 36.5 / 39.0 / 43.0 | 35.0 / 37.5 / 41.0 |
| Nominal, cf 0.25 | kd / nom / hi | 39.5 / 42.5 / 47.5 | 40.0 / 43.0 / 48.0 | 39.0 / 42.5 / 47.0 |
| Cold, cf 0.25 | kd / nom / hi | 41.0 / 44.5 / 50.5 | 42.0 / 45.5 / 51.0 | 41.5 / 45.0 / 50.5 |
| Half filled, cf 0.25 | kd / nom / hi | 29.0 / 30.5 / 33.0 | 29.0 / 30.5 / 33.5 | **27.5 (76, FAIL)** / 29.5 / 32.0 |
| Hot, cf 0.35 | kd / nom / hi | 41.0 / 45.0 / 50.5 | 42.0 / 45.5 / 51.5 | 42.0 / 45.5 / 51.5 |
| Nominal, cf 0.35 | kd / nom / hi | 42.0 / 45.5 / 52.0 | 42.5 / 46.5 / 53.0 | 43.0 / 47.0 / 53.0 |
| Cold, cf 0.35 | kd / nom / hi | 42.5 / 46.5 / 52.5 | 43.5 / 47.5 / 54.0 | 43.5 / 47.5 / 54.0 |
| Half filled, cf 0.35 | kd / nom / hi | 38.0 / 41.5 / 43.5 | 38.5 / 41.5 / 44.0 | 35.5 / 38.0 / 40.5 |

All entries except the marked one have 0 unstable points.

### Wing stiffness 39.56 N m2 (glass skin lower bound, calculated, not measured)

The lowest rows are the half-filled ones. Old 38.0 to 49.0, new 39.0 to 51.0, CAD hinge inertia 37.5 to 49.5 m/s. All pass. Every case is in `OUT/flutter_elevon_t346.md`.

Extra lines at this stiffness, kd: wing flutter with fin on tip 60.1 (old 59.6), fins off 96.2 (old 97.5) m/s. Reversal bound 79.2 (unchanged).

### Limits of this run

- "As flutter_a" still credits the packing tape under the glass, which T-335 removed. It gives no credit for the glass. It is a stand-in, not the real structure.
- The new column changes the balance strip and the wing core mass together. The two effects are not separated.
- The V4 per-zone wing flutter run behind `wing_flutter_ms` and `wing_flutter_nofin_ms` was not repeated.
- Run exit status 0, 96 of 96 cases (`OUT/flutter_t346.log`, `OUT/flutter_cases.jsonl`).

## 6. Values for `A/proofs/gen_params_a.py` (not edited)

| Key (`struct.`) | Old | New | If the CAD hinge inertia is adopted | Source |
|---|---|---|---|---|
| `bridge_roll_f2_nm` | 5.16 | 2.94 | same | `OUT/bridge_t346.txt` |
| `bridge_roll_s2_nm` | 7.93 | 7.93 (no change) | same | same |
| `flutter_hot_ms` | [36.5, 39.0, 43.0] | [36.5, 39.0, 43.0] | [35.0, 37.5, 41.0] | `OUT/flutter_elevon_t346.md` |
| `flutter_nom_ms` | [39.5, 42.5, 47.5] | [40.0, 43.0, 48.0] | [39.0, 42.5, 47.0] | same |
| `flutter_cold_ms` | [41.0, 44.5, 50.5] | [42.0, 45.5, 51.0] | [41.5, 45.0, 50.5] | same |
| `flutter_half_kd_ms` | 29.0 | 29.0 | **27.5, under the 28.8 line** | same |

- The claim `CL-A-BRIDGE-TORSION-F2` should then read about 15.2 MPa against 30 (was 26.7).
- The notes for these keys should cite T-346 and say wing masses 241.9 g.
- `A/proofs/explain_a.py` (about lines 421 to 423) cites the T293 flutter file by name.

## 7. Open

1. Hub FE: run, section 9. Not run: the aluminium hub in the finite-element model with the new cant.
2. Decide which elevon hinge inertia is right. A swing test on a built elevon would settle it (EST, no new equipment).
3. The half-filled damper case has almost no margin in any version.

## 8. Addendum T-346b: elevon mass from the drawn section (conductor, 2026-12-24)

**Why.** `cad_mass.py` types the elevon CG at 0.35 of its chord and takes the hinge inertia of a flat plate. The two do not agree (a flat plate has its CG at 0.50), and the 0.35 is older than the glass skin (D-271).

**New input.** 8.0 g of glass skin spread over both faces and the nose (`cad/amodel/wing.py`, D-271 note), the other 4.4 g spread over the drawn section area (231 mm2):

| Quantity, one elevon | Typed | From the section |
|---|---|---|
| CG aft of the hinge, no balance | 21.44 mm | 25.13 mm |
| Inertia about the hinge, no balance | 1.551e-5 kg m2 | 1.174e-5 kg m2 |
| CG aft of the hinge, with the balance strip | 3.05 mm | 5.01 mm (CALC) |

**Result** (`OUT/flutter_elevon_t346b.py`, 48 cases, exit 0, `OUT/flutter_t346b.log`; lowest onset of cf 0.25 and 0.35, corners kd / nom / hi, line 28.8 m/s):

| Damper | Spar and old tape stiffness | Glass skin stiffness (39.56 N m2, calculated) |
|---|---|---|
| Hot 50 C | 34.5 / 37.0 / 40.0 | 47.5 / 48.0 / 49.5 |
| Nominal 25 C | 38.5 / 41.5 / 46.5 | 56.5 / 57.0 / 58.5 |
| Cold 0 C | 41.5 / 44.5 / 50.5 | no onset up to 99 |
| Half filled | **27.0** / 29.0 / 31.5 | 37.0 / 37.5 / 38.5 |

- All full-damper cases pass with either stiffness.
- The half-filled case fails the line on the old stiffness at the soft corner, and passes with the glass skin. It stays a fault case without a limit.
- **Use these values** (variant `geo`) in `gen_params_a.py`: hot [34.5, 37.0, 40.0], nominal [38.5, 41.5, 46.5], cold [41.5, 44.5, 50.5], half 27.0.
- The mass split and the even spread of the skin are EST. Check on the built part: balance each elevon on a knife edge with its strip fitted; the balance point must be at most 5 mm behind the hinge line.

## 9. Addendum: the hub FE, run to the end (2026-12-24, 17:06)

`HUB_MS=2.0 python -I hub_t346.py`, 79,333 elements, equilibrium error 4e-11, 42 minutes. Output `OUT/hub_result_L0_t346_new.json` and `_old.json`, log `OUT/hub_t346_ms20.log`. Same model as the stored run d209: printed hub, glue as a perfect tie. Both cant senses come from one solve, so the difference between the columns is the cant alone.

| Value (MPa) | F1 spin cap, old / new | F2 motor fault, old / new | Allowed in flight | S1 strike, old / new | S2 strike, old / new | Allowed in a strike |
|---|---|---|---|---|---|---|
| Arm tube, hoop at the pin holes | 15.1 / 11.3 | 16.3 / 12.2 | 23.2 | 22.6 / 15.2 | 29.2 / **37.0** | 40 |
| Arm tube, shear | 12.6 / 10.0 | 13.6 / 10.8 | 17.4 | 18.4 / 18.4 | 20.7 / 21.6 | 30 |
| Arm tube, along the fibres | 54 / 54 | 59 / 59 | 203 | 126 / 126 | 177 / 182 | 350 |
| Glue, mean shear of the worst arm | 0.78 / 0.68 | 0.84 / 0.75 | 0.93 | 1.12 / 1.17 | 1.45 / 1.56 | 2.0, coupon test TP-4 |
| Hub, highest point | 20.7 / 21.3 | 22.6 / 23.3 | - | 26.3 / 29.3 | 26.4 / 22.4 | - |

- Allowables and factors are those of `redesign/review/QP-5/FEA-HUB.md` section 4 (EST for carbon and glue).
- **Thin: the arm tube at the pin holes when a turning propeller hits the ground, 8 % left.** This is a damage case with factor 1.0. The coarser mesh reads 3 % lower than the stored run for the old cant (29.2 against 30.0), so 38 MPa and 5 % is the safer reading.
- What this does not show: the hub is aluminium now (T-076c). It is stiffer than the printed one in this model. How it shares the strike load with the new cant was not calculated.
- After any propeller strike the arm tubes are looked at around the pins before the next flight.

## 10. Addendum: the hub as drawn, in aluminium (T-405, 2026-12-24, 19:25)

Section 9 is the printed hub of d209. The drawings have a machined 6061-T6 hub with 32 mm sleeves, 10x8 arms and 12x10 doublers (T-076c, T-077p5). That one was calculated now: `T346_sims/hub_drawn_t346.py`, outer body from the CAD's own numbers, the same loads and both cant senses. 213,785 elements, equilibrium error 3.1e-10, output `hub_drawn_al14.json`.

| Value (MPa) | F1 spin cap, old / new | F2 motor fault, old / new | Allowed in flight | S1 strike, old / new | S2 strike, old / new | S3 strike, old / new | Allowed in a strike |
|---|---|---|---|---|---|---|---|
| Arm tube, hoop at the pins, highest point | 5.6 / 5.4 | 6.1 / 5.9 | 23.2 | 13.3 / 11.6 | 11.6 / 12.3 | 4.1 / 4.2 | 40 |
| Arm tube, shear in the wall plane | 2.7 / 2.9 | 2.9 / 3.1 | 17.4 | 4.5 / 4.6 | 15.1 / 15.2 | 2.2 / 2.3 | 30 |
| Arm tube, along the fibres | 68 / 68 | 74 / 74 | 203 | 161 / 164 | 162 / 161 | 56 / 56 | 350 |
| Arm tube, shear between the layers, 0.5 mm from the end of the glue | 7.8 / 7.9 | 8.5 / 8.6 | **none** | 18.7 / 16.5 | 16.8 / 15.2 | 5.8 / 5.2 | **none** |
| the same, highest point | 15.7 / 15.7 | 17.1 / 17.2 | **none** | 37.3 / 34.9 | 37.5 / 38.2 | 12.9 / 13.2 | **none** |
| Glue, mean shear of the worst arm, full length | 0.65 / 0.60 | 0.70 / 0.65 | 0.93 | 1.26 / 1.24 | 1.35 / 1.36 | 0.39 / 0.40 | 2.0, coupon test TP-4 |
| Hub, highest point | 44 / 47 | 48 / 52 | 139 | 68 / 69 | 96 / 97 | 29 / 29 | 240 |

- **The pin holes are not the thin place of the drawn hub: 9.4 of 40 MPa half a millimetre from the edge, 13.3 at the edge itself.** The 37 to 38 of section 9 belong to the printed hub. It is soft, so the pins carried what the aluminium sleeve carries now. That thin entry leaves the list.
- **The new motor lean changes little** in the drawn hub: 0 to 12 %, up in some rows and down in others.
- **Do the stored allowables still apply?** For the arm tubes and the glue yes, they are the same parts. For the hub no: d209 used the printed plastic. 6061-T6 yield is 240 MPa (T-076c section 4, secondary source), with the factor 1.725 that is 139 in flight. The hub has a factor of 2.7 or more in flight and 2.5 in a strike.
- **Not verified: shear between the layers of the arm tube where the glue ends.** There is no allowable for it, neither here nor in T-077p5 (row "-"). The value at the edge itself rises with every finer mesh, so it is no strength number (ruling `2026-11-21-DAF-ruling.md`, TP-5). The coupon test **TP-5** decides it, before the cage is glued. New for that test: a propeller strike gives about 2.2 times the flight value, so the test load has to cover the strike as well (9.8 N m, factor 1.0).
- Not in the model: the sockets and lugs of the leg struts, the access holes for the pins, and the tray pad (hub 38.4 g here, 43.3 g in the CAD). They sit on the outside of the block. The landing loads that come in through the strut sockets are T-077p5's case, not this one. The glue is a perfect tie.

### 10a. Second mesh (99,337 elements against 213,785, `hub_drawn_al20.json`, 19:54)

Worst of both cants and both tubes, coarse / fine:

| Value (MPa) | F2 motor fault | S1 strike | S2 strike | Change with the finer mesh |
|---|---|---|---|---|
| Hoop at the pins, 0.5 mm from the edge | 4.1 / 4.3 | 8.8 / 8.8 | 9.0 / 9.4 | -1 to +4 % |
| Hoop at the pins, highest point | 4.7 / 6.1 | 9.7 / 13.3 | 10.3 / 12.3 | +19 to +36 % |
| Shear in the wall plane | 2.9 / 3.1 | 4.6 / 4.6 | 15.0 / 15.2 | 0 to +5 % |
| Along the fibres | 74 / 74 | 162 / 164 | 160 / 162 | 0 to +1 % |
| Shear between the layers, 0.5 mm from the end of the glue | 9.6 / 8.6 | 18.7 / 18.7 | 19.6 / 16.8 | -14 to 0 % |
| the same, highest point | 15.1 / 17.2 | 32.8 / 37.3 | 32.2 / 38.2 | +14 to +19 % |
| Glue, mean, full length | 0.75 / 0.70 | 1.33 / 1.26 | 1.45 / 1.36 | -5 to -7 % |
| Hub | 51 / 52 | 69 / 69 | 97 / 97 | 0 to +2 % |

The highest values sit on an edge and grow with every finer mesh. **The strength check uses the values half a millimetre away (ruling LR-4, `2026-11-20-landing-demand-rootcause.md`): 9.4 of 40 MPa at the pins in the worst strike.** Even the highest point of the finer mesh, 13.3, is a third of the limit. The shear between the layers is not settled by either mesh; that is one more reason for TP-5.

### 10b. The drawn shape in printed PETG, for comparison only (`hub_drawn_petg20.json`, 20:33)

Same coarse mesh, propeller strike S2, aluminium / PETG: hoop at the pins 9.0 / **30.0** MPa, shear in the wall plane 15.0 / 27.1 (allowed 30), along the fibres 160 / 281 (allowed 350), glue 1.45 / 0.72. So it is the soft material, not the older shape, that loaded the pins in section 9. A printed hub would leave 10 % in the wall shear, so it is not a stopgap for a flight. For fitting parts it is fine.
