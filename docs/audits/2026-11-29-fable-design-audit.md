# Independent design-defect audit, concept A O4b (AM-070), 2026-11-29

Role: reviewer (fresh instance, Agent Standard v0.2). Model: Fable 5.2 (`claude-fable-5-2`). Repo at `dd41a9c0`, branch `redesign/v1`.
Scope: the O4b aircraft as recorded in `redesign/qp/A/`. No design, CAD, code, ledger or doc file was changed; this file is the only output.

## Verdict

**Not ready for Order 1 approval as it stands: 1 CRITICAL, 9 MAJOR, 7 MINOR, 7 UNVERIFIED.**
The airframe physics holds on the estimates (T/W 2.74 fresh / 2.18 sag at 1.881 kg, reproduced). The defects are in the power harness, the
FC-specific electrical assumptions, three propulsion-model omissions and stale numbers carried from the 1.50 kg / MN2212 / F405 era.
None needs a new concept. C-1, M-1, M-2 and M-8 touch Order 1 (1 to 4 Dec) or the bench tests that order feeds.

| Severity | Count | IDs |
|---|---|---|
| CRITICAL | 1 | C-1 |
| MAJOR | 9 | M-1 .. M-9 |
| MINOR | 7 | m-1 .. m-7 |
| UNVERIFIED | 7 | U-1 .. U-7 |

## 1. Validators (run first)

| Validator (LOCAL.md mapping) | Result |
|---|---|
| `python -I tools/ledger_audit.py` | `113 requirements, 105 tasks, {'VERIFIED COMPLETE': 93, 'BLOCKED': 5, 'EXPLICITLY DEFERRED': 5, 'NOT STARTED': 1, 'IN PROGRESS': 1}; 0 errors` |
| `python -I redesign/qp/A/bom_a.py` | Goods 1,382.41; tax 141.70; shipping 63.12; FAA 5.00; spend 1,592.23; crash reserve 346.94; **total 1,939.17; margin 60.83**; +30 % on unverified lines: total 2,029.68, margin -29.68; G7 FAIL (as recorded) |
| `python -I redesign/qp/A/proofs/run_all.py` | **Not run.** It rewrites `params-A.json`, the four `claims.*.json` and `proofs/out/`; the brief forbids file changes. Read instead: `proofs/out/graph.json` (committed 2026-11-24 14:41) and the four claims files; key values reproduced in memory from `prop_a.py` (below). |
| `collide_a.py`, `collide_glb_a.py`, `a_assembly.py` | **Not run** (Blender gates, excluded by the brief). Their last results are read as recorded: CL-A-COLL-COUNT 0, CL-A-WIRE-ENDS 0. C-1 and M-1 say the harness these gates passed is not the harness that must be built. |

Stop-rule note: two mapped validators could not be run inside the brief's limits. This is reported here rather than treated as a stop,
because the brief itself sets those limits. Every finding below rests on files read and on arithmetic shown, not on a validator PASS.

Reproduced from `prop_a.py` (read-only import, 1.881 kg): fresh full duty 11,415 rpm, 18.32 A per motor, 73.3 A pack, T/W 2.74;
sag 10,343 rpm, 15.15 A, T/W 2.175; hover (derate 0.93) 507 gf, 7,050 rpm, 7.38 A per motor, 287 W pack. These match the repo.

## 2. Findings

Criterion column: the named requirement or hard constraint the finding is scored against.

### CRITICAL

**C-1. The battery current does not pass through the flight controller's current sensor. As drawn, the mAh failsafes and the 72 A limiter cannot work, and the drawn harness is not the one that has to be built.**
Criterion: CLAUDE.md hard constraint "CAD looks exactly like the physical aircraft"; A-P16; A-P19 (failsafes); TP-2.
- The CAD and the build guide solder the battery tail straight to the ESC: `cad/amodel/electrical.py:887-888` (E-HRN-12, "14 AWG tail from the XT60 female to the ESC battery pads"), `BUILD-GUIDE-A.md:2213-2215` ("Solder the battery tail to the ESC BAT pads").
- The FC is fed only through the signal ribbon: `electrical.py:910-911` (E-HRN-06, "ESC lead to the FC (VBAT, signals, telemetry): 6 conductors", 26 AWG).
- The design relies on the FC's built-in sensor: `A.param:214-216` (`BATT_MONITOR 4`, `BATT_AMP_PERVLT 36.36` = the H743-Wing scale), `A.param:60` (`Q_M_BAT_CURR_MAX 72`), `A.param:223-224` (`BATT_LOW_MAH 790`, `BATT_CRT_MAH 420`); `docs/audits/2026-11-24-fc-scout.md:17` ("Built-in current sensor (no power module row in BOM-A.csv)").
- The Kakute H743-Wing power board has BAT-IN (battery +), BAT-OUT (ESC +) and GND terminals (https://docs.holybro.com/autopilot/kakute-h743-wing/pinout, read 2026-11-29). The sensor sits between them (inference from the terminal names and the 90 A rating; the page does not state it in words).
- Effect as drawn: measured current is about 0 A. Consumed mAh stays near 0, so `BATT_LOW_MAH` / `BATT_CRT_MAH` never fire; the 72 A limiter never acts; TP-2 ("sensor reads to >= 80 A", `TEST-PLAN-O4B.md:246`) cannot pass. The voltage failsafes (14.4 / 14.0 V) remain, but `BATT_FS_VOLTSRC 1`, `Q_M_BAT_*` and `FWD_BAT_*` then work on loaded voltage, not the resting estimate the `THR_MAX 68` ceiling was derived with (`A.param:76-81`).
- The fix moves the 73 A path: pack -> FC at y -75 mm (D-239) -> back to the ESC at the centre. That is about 2 x 75 mm more heavy wire per polarity (EST), new pad ends, a changed exposed-wire table, mass and lateral CG (now 3.32 mm of 5), and a re-run of the 3-D gates. The 26 AWG VBAT strand in E-HRN-06 then carries nothing and should go.
- Not found in the 13 review rounds or the fc-scout (searched `docs/audits/` for the power path; only the sensor scale was fixed, D-259).

### MAJOR

**M-1. CAD and build guide still carry an XT60 and a 14 AWG tail; the BOM, Order 1 and TP-2 require XT90 and 12 AWG.**
Criterion: A-P16 (connector >= 1.25 x 72 A = 90 A); CAD fidelity hard constraint.
- CAD: `electrical.py:579-581` (XT60 15.5 x 8.1 mm), `:796` (HRN-002 "XT60 female + 14 AWG tail"), `:882-885`; generated table `cad/out/EXPOSED-WIRING.md` rows E-HRN-01 / -12 / -13. Build guide `BUILD-GUIDE-A.md:2134-2152` (step E4a, "XT60, 14 AWG wire (BOM W05)").
- Requirement side: BOM W10 and `ORDER-1.csv:12` (XT90 pigtails, 12 AWG, "aircraft battery tail, 2 packs, charge lead"); `TEST-PLAN-O4B.md:246` ("XT60 60 A momentary fails").
- The config study's own action, "Change to XT90 / 12 AWG and update the wire inventory" (`docs/audits/2026-11-21-config-study.md:210`), was not carried into the CAD or the build steps.
- No build step re-terminates the two packs from XT60 to XT90. That is soldering on a live LiPo by students and needs a written step (one lead at a time, insulated).
- Stale in the same block: `electrical.py:885, 889, 893` `current_a = cont 11 / peak 41` (now about 19.4 A hover / 73.3 A peak, `prop_a.py`); `:908` phase leads `cont 10.9 / peak 12.1` (now 7.4 / about 21 A).

**M-2. The servo claims are computed on a 7.2 V rail that the bought FC cannot supply.**
Criterion: A-P11 (servo stall torque >= 1.5 x hinge moment); CL-A-SERVO-FACTOR, CL-A-SERVO-COLD and the stall-load linkage claims.
- H743-Wing Vx: "6V default, 8V selectable with a jumper pad; 6A continuous, 8A peak" (https://docs.holybro.com/autopilot/kakute-h743-wing/overview and the RMRC page 87185, both read 2026-11-29). There is no 7.2 V setting.
- Repo basis: `gen_params_a.py:207` (`stall_72_nm` 0.397 N m), `:266` ("valid with the Kakute rail jumper at 7.2 V ... 8.4 V is not available from the FC"), `A.param:33` build note ("SET THE FC SERVO RAIL JUMPER TO 7.2 V ... Kakute F405 Wing Mini"), `TEST-PLAN-O4B.md:323` and `BUILD-GUIDE-A.md:1852` ("servo at 7.2 V").
- At the 6 V default (stall 3.4 kgf cm = 0.333 N m, BOM M01): CL-A-SERVO-FACTOR 1.556 x 0.333 / 0.397 = **1.31 < 1.5 FAIL**; CL-A-SERVO-COLD 1.585 x 0.839 = **1.33 FAIL**.
- At the 8 V jumper (linear interpolation 3.4 + (2.0 / 2.4) x 1.3 = 4.48 kgf cm = 0.440 N m, EST, x 1.107): the torque factors pass (1.72), but the stall-load claims scale up: CL-A-KEEPER-BRIDGE-STALL 19.48 -> **21.6 MPa > 20 FAIL**; CL-A-HORN-SHEAROUT-STALL 11.11 -> **12.3 > 11.55 FAIL**; CL-A-ROD-LEG-STALL 1,392 -> 1,542 <= 1,680 passes.
- Either jumper setting flips two claims that the graph now shows inside their limits. The fc-scout row N9 (`2026-11-24-fc-scout.md:18, 62`) recorded "OK at 6 V" for the voltage rating only; the torque claims were not re-run.

**M-3. One motor at full output exceeds the APC rpm limit, and the script hides it by clamping at the end of its table.**
Criterion: A-P16; TP-1 pass line "rpm at full throttle on a fresh pack <= 11,667" (`TEST-PLAN-O4B.md:238`); CL-A-MOTOR-I.
- APC limit for MR props: 105,000 / diameter in inches = 11,667 rpm at 9 in (https://www.apcprop.com/technical-information/rpm-limits/, read 2026-11-29; the RMRC prop page 86771 also lists "Max RPM 11,667").
- `prop_a.py:18` clamps rpm to the table (`min(ks[-1], n)`, top row 12,000) and `:24` bounds the solve at 12,000. In the governing one-motor-saturated case (`one_motor(1.0, 1.881, 16.8)`: bus 15.87 V) the solver returns exactly 12,000 rpm and 20.08 A: both are the clamp, not a solution.
- Extending the 12,000 rpm row with constant CT / CP (thrust ~ n^2, power ~ n^3; EST): **12,310 rpm and 21.1 A** in flight (bus 15.87 V); **12,505 rpm and 21.8 A** for a single motor on the TP-1 stand with a fresh pack (bus 16.15 V). Both are 5.5 to 7 % over the APC limit.
- So (a) CL-A-MOTOR-I 20.08 A is understated by about 1 A (still under 24.94 / 26.8 A); (b) TP-1 is a one-motor stand, and its own rpm pass line is predicted to fail; (c) since D-256 nothing caps duty (`Q_M_SPIN_MAX 1.0`, `A.param:58`). Holding 11,667 rpm needs duty <= about 0.94 at 15.87 V bus (14.96 V at the motor, 19.1 A).
- The hover wind runs peak at 0.74-0.76 output (D-258), so normal flight stays clear; the exposure is control saturation on a fresh pack and the bench run itself.

**M-4. Phase-lead resistance is left out of every propulsion number.**
Criterion: A-P2, A-P3, A-D2 (CL-A-TW-*, CL-A-WINDOW-PRED, CL-A-CRUISE-AVAIL).
- Each phase lead is 0.50-0.54 m (`EXPOSED-WIRING.md` E-HRN-02..05), of which about 0.42-0.45 m is 20 AWG extension (BOM W07: 5.40 m over 12 strands). 20 AWG copper is 33.3 mohm/m (standard wire table, not a vendor page: EST). Two phases conduct: 2 x 0.45 x 0.0333 = **30 mohm added to the 89 mohm winding (+34 %)**.
- `prop_a.py:11`, `gen_params_a.py:129` and `sitl/a_aero.py:132` all use Rm 0.089 only; no file under `redesign/qp/A` models lead resistance (searched for AWG / ohm).
- Re-run with Rm 0.119 (in memory, 1.881 kg): T/W fresh 2.741 -> **2.599**, sag 2.175 -> **2.068**; transition window +13.35 -> **+10.9 %**; hover pack power 287.3 -> 294.6 W. All still pass.
- Cruise time to BATT_LOW (CALC-A-ENDURANCE arithmetic): 208.6 -> **202.6 s** from the hover term alone; with the same loss in cruise (about 4 A per motor, +0.8 % EST) **200.9 s against the 201.6 s need**. The margin of CL-A-CRUISE-AVAIL goes from +7.0 s to about zero or negative.
- Options: 18 AWG extensions (21 mohm/m: 19 mohm added; about +14 g EST), or carry the term in the model and accept the result.

**M-5. The neutral point is stale by the repo's own rule: 38.2 mm, not 40.7 mm.**
Criterion: A-P4 (SM >= 5 % chord; hard aft CG limit); ASM-A-NP; CL-A-SM.
- Rule: `redesign/qp/sizing_A/sizing_a.py:223-226`: NP = (a_w x 0.25 c + a_p x x_prop) / (a_w + a_p) - 3.3 mm, a_p = 4 x 0.6 x pi (D/2)^2.
- 40.7 mm was x_prop -85 mm with the 9.5 in prop. `MASS-GATE.md:113` already found 39.6 mm at x_prop -110 mm but kept 40.7 ("unchanged"). The prop plane is now at **-123.4 mm** (`sitl/cad_mass.json` `prop_hub_x_aft_of_LE_m`).
- Recomputed (9 in prop, AR 3.68, a_w 0.822 m2, a_p 0.0985 m2): (0.822 x 61.25 - 0.0985 x 123.4) / 0.9207 = 41.5 mm, minus 3.3 = **38.2 mm**. The same inputs at -110 mm give 39.6 mm, matching MASS-GATE, so the rule is applied as the repo applies it.
- Static margin: CAD CG 22.05 mm: 7.61 -> **6.6 %**; D-255 flight configuration (CG 23.49 mm): 7.0 -> **6.0 %**; aft trim end 23.69 mm: **5.9 %**. Still above 5 %.
- The hard aft limit NP - 0.05 c moves from 28.5 to **25.9 mm** (`gen_params_a.py:74`, `mission_gate_a.py` last lines). The A-P4 design band tops out at 26.0 mm, so the band's upper edge now sits on the 5 % line.
- NP is `EST` throughout; the M5 knife-edge test measures it. Until then the number in use should be the one the current geometry gives. `sitl/a_aero.py:23` (`NP_X = 0.0407`) feeds the D-255 SITL runs; a smaller margin lowers trim elevon (helps the 0.59 pitch use) and lowers stability.

**M-6. Stall-related parameters in A.param are still the 1.50 kg values.**
Criterion: A-P6 (cruise >= 1.3 Vs); A-P21 (parameter file correct); ArduPlane parameter text.
- Vs at 1.881 kg = sqrt(2 x 1.881 x 9.807 / (1.20 x 0.22 x 0.75)) = **13.65 m/s** (CLmax 0.75 EST; the repo's basis, D-246).
- `A.param:169` `AIRSPEED_STALL 12.2`: below Vs. ArduPlane: "used to calculate the minimum airspeed while banking ... Typically set slightly higher then true stall speed" (ArduPlane/Parameters.cpp, master, read 2026-11-29). At the 45 deg roll limit (`A.param:172`) it yields 12.2 x 1.189 = 14.5 m/s where the wing stalls at 13.65 x 1.189 = 16.2 m/s.
- `A.param:154` `Q_ASSIST_SPEED 13`: assist starts 0.65 m/s **below** the stall speed. It was above it when Vs was 12.2.
- `A.param:166` `AIRSPEED_MIN 16` = 1.17 Vs. ArduPlane: "Should be set to 20% higher than level flight stall speed" = 16.4 m/s; A-P6 holds cruise at 1.3 Vs = 17.74 m/s. The comment above it still reads "1.3 x Vs = 14.3, so 15". 16 m/s is also under the 45 deg bank stall of 16.2 m/s.
- The file is marked PROPOSED / not loaded, but it is the set the SITL evidence and the bench steps load.

**M-7. Seven A-P13 structural claims are constants from the 1.50 kg iteration 2, several for parts that no longer exist.**
Criterion: A-P13 (MS >= 0 at 1.5 x limit on spar, cage, fin root).
- `gen_params_a.py:217-230` store values from `structures/iter2_margins.md` (source SRC-A-ITER2M): spar 2.73 (unrelieved 4.78 N m), arm strike 1.41, bond 0.34, bridge crash 2.87, rib torsion 0.60, fin 3.44, arm socket 0.48.
- 4.78 N m is the 1.50 kg load: 4.78 x 1.8796 / 1.50 = 5.99 N m, the figure in the current `structures_run.md:28`.
- The current file gives **spar +1.98** (`structures_run.md:38`) against the published CL-A-MS-SPAR 2.73 (status CHECKED), and **arm +0.82** (`:236`) against CL-A-MS-ARM 1.41.
- `structures_run.md:289` states the PETG hub, PETG saddles and root block "None of those parts exists in the current CAD". CL-A-MS-BOND (rib saddle on the spar), CL-A-MS-ARM-SOCKET (2.0 MPa PETG socket) and CL-A-MS-RIB ("rib 14x12", 15 N foot; the rib is 25x23 since D-226 and the foot plateau is 36 N) still verify A-P13 on that geometry.
- No verdict flips on the numbers available, but five of the seven are not evidence for the aircraft as drawn. Point them at `structures_run.md` / T083b rows or retire them.

**M-8. The BOM has no cells for the transmitter and no microSD card.**
Criterion: A-U1 / CLAUDE.md budget ("$2,000 covers all gear new").
- Radiomaster Pocket: "Battery: 2x18650 (Not included)" (RMRC page 85660, read 2026-11-29). No 18650 line in `BOM-A.csv` or `ORDER-1.csv` (searched). Order 1 buys the TX for TP-2 (`ORDER-1.csv:13`), so TP-2 cannot run without them.
- Kakute H743-Wing package: no card listed (RMRC page 87185, read 2026-11-29). BOM V03 keeps this board for "SD logging" (D-259) and TP-3 needs the 1 kHz log.
- Prices: "—" (not looked up). The margin is $60.83, so both should fit; the +30 % case is already negative (-$29.68).

**M-9. CL-A-MASS-ITEM reports 1.447 kg and sits under the mass target while the predicted mass is 1.881 kg.**
Criterion: A-D3; A-D6 (one mass shared by all reports).
- `claims.a1_flight.json` CL-A-MASS-ITEM value 1.4474 <= `req.mass_target_kg` (resolved 1.47). Its title says "cross-check".
- Its source list (`mission_gate_a.py` `items`) is the 2026-11-19 roll-up: wing 216.1 g, fins + feet 116.6 g, "1 x Tattu 2300". The current CAD groups are wing 296.0 g and fins + feet 213.0 g (`structures_run.md:6-7`).
- A cross-check 433 g under the value it checks is not a check. Rebuild it from the CAD part table or remove it.

### MINOR

| ID | Finding | Where |
|---|---|---|
| m-1 | `Q_TAILSIT_DSKLD 6.7` is the old mass; 1.881 kg / (4 x pi x 0.1143^2 m2) = 11.5 kg/m2. Inert while `Q_TAILSIT_GSCMSK` is 1 | `A.param:150-152` |
| m-2 | `SCALING_SPEED 17` with cruise 18; section 5 header "cruise 17 m/s, Vs 11.76 / 12.19"; "one Tattu 2300" comment; header lines 8-10 name MN2212 and "Kakute or CoreWing ... open" | `A.param:8-10, 161, 171, 217` |
| m-3 | Phase-lead note "3 x 20 AWG ... V T-Motor"; the X2216 stock lead gauge is not on the RMRC page ("—") | `electrical.py:904` |
| m-4 | Motor current line is 26.8 A in the claim and 24.94 A in A-P16 and `prop_a.py` | `gen_params_a.py:77`; `prop_a.py:55`; REQUIREMENTS-A A-P16 |
| m-5 | Loads file uses Vs 13.51 m/s (rho 1.225) and VC 17; project basis is 13.65 m/s (rho 1.20, D-246) and cruise 18 | `structures_run.md:22` |
| m-6 | Claim titles still say "(0.90 cap)" with `Q_M_SPIN_MAX 1.0`; BOM W01 note describes the Tattu 2300 and "XT60 on aircraft and charger: no XT90" | `claims.a1_flight.json`; `BOM-A.csv` W01 |
| m-7 | Notch comments rest on 1.50 kg (hover 6,272 rpm, 105 Hz); at 1.881 kg hover 1P is 113-118 Hz. Inside BW 40 and the throttle reference tracks it | `A.param:199-205` |

## 3. UNVERIFIED (suspicions not settled)

| ID | Suspicion | What settles it |
|---|---|---|
| U-1 | DShot600 on outputs 1-4 with PWM servos on 5-6: the H743-Wing timer groups and the default RC UART (`SERIAL6_PROTOCOL 23`) were not read (ArduPilot board page returned 404) | The board's hwdef or ArduPilot page; FC0 bench step |
| U-2 | RDQ 2800 pack: 270 g, lead gauge, connector and the "14.8 V" title could not be re-read (HTTP 429). A 73 A peak is 26 C on 2.8 Ah; the 30 mohm pack resistance is EST | Vendor page; TP-1 fresh-pack sag at a logged current |
| U-3 | SunnySky stock lead length and gauge, shaft and adapter thread (CAD says M5 x 0.8 from the drawing; sunnyskyusa.com returned 429, RMRC lists none) | SunnySky drawing; measure on arrival before cutting W07 |
| U-4 | ESC heat: a 7.2 g, 35 x 35 mm board carrying about 30 A in hover under a closed bay cover in foam. No ESC temperature pass line found in `TEST-PLAN-O4B.md`; A-P18 has no value | Add an ESC temperature line to the hover hold in TP-1 / TP-2 with the cover fitted |
| U-5 | XT60 60 A and XT90 90 A ratings come from secondary sources (BOM W10 note) | AMASS data sheet |
| U-6 | If the FC stays fed through the ESC signal lead (C-1 not fixed), the 26 AWG VBAT strand and its 1.0 mm-pitch contact would also carry the 6 A servo BEC input | Moot once the pack feeds BAT-IN |
| U-7 | Climb margin at the `THR_MAX 68` ceiling. Level speed tops out at 18.1-18.3 m/s (`A.param:162-163`) with cruise at 18; my rough estimate (thrust slope about -1.3 N per m/s, EST) puts `TECS_CLMB_MAX 2` near 16.7 m/s = 1.22 Vs | One SITL climb at 1.881 kg, sagged pack, logging airspeed against demanded climb |

## 4. Items the validators cannot check, scored

| Item | Criterion | Score | Reason |
|---|---|---|---|
| Hover thrust at predicted mass | A-P2 | PASS | 2.74 / 2.18 reproduced; 2.60 / 2.07 with M-4, still >= 2.0 / 1.6 |
| Motor and ESC current | A-P16 | PASS | 21.1 A EST (M-3) under 24.94 A and the 35 A ESC channel; value in the claim is a clamp artefact |
| Connector rating | A-P16 | FAIL | drawn and build-guide part is XT60 (M-1) |
| Current sensing, limiter, mAh failsafes | A-P19, TP-2 | FAIL | current path bypasses the sensor (C-1) |
| Static margin | A-P4 | PASS | 5.9-6.6 % on the current prop plane; the 28.5 mm hard limit is wrong (M-5) |
| Stall margin and FC stall parameters | A-P6, A-P21 | FAIL | three parameters below or at the stall speed (M-6) |
| Servo torque | A-P11 | FAIL | no 7.2 V rail; each real setting fails two claims (M-2) |
| Structural margins | A-P13 | N/A | sign unchanged where a current number exists; five claims cite removed parts (M-7) |
| Mission energy | A-D2 | FAIL | margin about zero once lead loss is included (M-4), on EST constants |
| Prop speed limit | TP-1 pass line | FAIL | model predicts 12,300-12,500 rpm against 11,667 (M-3) |
| Budget completeness | A-U1 | FAIL | two required items missing, prices "—" (M-8) |
| CAD equals the physical aircraft | CLAUDE.md hard constraint | FAIL | power harness (C-1, M-1) |
| Schedule, transport | A-U2, A-U3 | N/A | not re-derived in this audit |

## 5. What the team must measure

- **M1.** TP-1: rpm of one motor at full throttle on a fresh pack, by audio FFT. Above 11,667 rpm the prop limit is exceeded and a duty cap (about 0.94) is needed.
- **M2.** Resistance of one finished phase run (motor pad to ESC pad) with a milliohm method (1 A bench supply and a voltmeter). Above about 15 mohm per lead the cruise time falls below the 201.6 s need on the present model.
- **M3.** Servo rail voltage at the FC pin with both servos loaded, at the chosen jumper. Below 6.9 V the 1.5 torque factor is not met (0.383 N m needed at the 25 C case).
- **M4.** Logged battery current against the WM150 watt meter (BOM G01) with the pack wired through BAT-IN. A reading near zero means C-1 is still present.
- **M5.** Knife-edge neutral point (M5 / M6 of the test order). Below 35.7 mm the D-255 CG of 23.49 mm has less than 5 % margin.

## 6. Non-blocking suggestions (simpler, or removable)

- Remove the 26 AWG VBAT strand from E-HRN-06 once the pack feeds the FC.
- Retire CL-A-MASS-ITEM and the five iter-2 claims on removed parts instead of maintaining them.
- Replace the fixed NP constant with the two-line rule fed from `cad_mass.json`, so it follows the prop plane.
- Extend the `prop_a.py` table past 12,000 rpm from the APC file, or make the solver raise at the table edge instead of clamping.
- Strip the MN2212 / F405 / Tattu comment history out of `A.param` into the change log; the stale values in M-6 and m-1, m-2 were hidden in it.

## 7. Process

- Agent: one reviewer, model Fable 5.2, no subagents launched. No `plans/agent-log.jsonl` exists in this repo (hooks not adopted, `LOCAL.md` "Not adopted"), so there is no agent table to score; process miss under the standard: none found for this task, N/A for earlier work.
- Read: `CLAUDE.md`; `docs/reference/agent-standard/LOCAL.md`; `docs/reference/REVIEW-STYLE.md`; AM-070 in `docs/spec-amendments.md`; `redesign/qp/A/` `A.param` (all), `BOM-A.csv` (all), `REQUIREMENTS-A.md` (all), `prop_a.py`, `mission_gate_a.py`, `bom_a.py`, `proofs/run_all.py`, parts of `proofs/gen_params_a.py` and `claims_a1_flight.py`, the four `claims.*.json`, `proofs/out/graph.json`, `params-A.json`, `sitl/a_plant.py` (head), `sitl/a_aero.py` (parts), `sitl/cad_mass.json`, `cad/amodel/electrical.py` and `propulsion.py` (by search), `cad/out/EXPOSED-WIRING.md`, `structures/structures_run.md` and `iter2_margins.md` (parts), `TEST-PLAN-O4B.md`, `BUILD-GUIDE-A.md`, `ORDER-1.csv`, `MASS-GATE.md` (by search); `redesign/qp/sizing_A/sizing_a.py` (NP rule); `docs/audits/2026-11-24-fc-scout.md`, `2026-11-21-config-study.md`, `2026-11-24-T101-servo-scout.md` (by search).
- Not read: `SCHEDULE-A.md`, `MISSION.md`, `sitl/latdir_a.py`, the CHANGE-LOG beyond the D-259 row, `docs/requirements.md`, `docs/verification-report.md`, `mechanism/out/T101_data/`. Lateral-directional stability, flutter, landing and schedule were not audited.
- Ran: `tools/ledger_audit.py`; `bom_a.py`; four in-memory Python snippets importing `prop_a.py` with `-I -B` (no files written) for the 1.881 kg operating points, the Rm 0.119 case, the endurance arithmetic and the extrapolation past 12,000 rpm.
- Vendor and reference pages opened 2026-11-29: RMRC 84776 motor, RMRC 86771 props, RMRC 86873 ESC, RMRC 85660 transmitter, RMRC 87185 FC, Holybro H743-Wing overview and pinout, APC rpm limits, ArduPlane `Parameters.cpp` (master). Failed: sunnyskyusa.com and racedayquads.com (429), ArduPilot H743-Wing board page (404).
- Prior findings were not repeated: each candidate was searched in `docs/audits/` first. Known and left alone: the 12 failing claims of D-237, the mass gate, the thin 1.3 Vs and 0.59 pitch-use margins.
