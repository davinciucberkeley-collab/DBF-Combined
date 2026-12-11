# Margin recovery options for the D-277 robustness target (T-140)

Task T-140 scout, 2026-12-05. Options study only: no lever is picked (the conductor decides). Layout follows knowledge/fc-mount-pad-material-2026-12-05.md, because knowledge/TEMPLATE-approaches.md does not exist in this repo (checked 2026-12-05). "—" = not found. EST = estimate or assumption. "Opened" = fetched in this run. Calculated claims were re-evaluated with the in-memory proof-chain functions through `tools/sensitivity_a.py` (imported as a module from a temp script in the session scratchpad; no repo file written, no gate, sim or refresh run). Stored sim / FE claims are estimated from the slopes of the stored runs and labelled EST; each names the sim to re-run.

## Question
Target (D-277 draft): every claim passes with (a) predicted mass +3 % (2.0074 kg), (b) derate 0.93 -> 0.90, (a)+(b) together, and (c) every stored sim / FE claim has >= 2 % margin at nominal. Budget margin $8.44, so levers must be free or cost-neutral. Hard: $2,000, trunk box, 3-D gates, April 2027.

## Bottom line (plain)
1. **The robustness target is not reachable by any one lever.** Four separate limits bind: stall (needs about -2.3 % in 1.3 Vs, more at +3 % mass), landing stroke, the thrust window (hover thrust at the spin cap), and cruise time. Each has a different lever family. Baseline reproduction: only CL-A-STALL-PRED fails among calculated claims (18.063 vs 18.0, -0.35 %), the rest of the sensitivity table reproduced.
2. **Case (a)+(b) together (mass 2.0074 kg, derate 0.90) needs window mass >= 2.0074 kg; it is 1.907 kg (-5.0 %).** A static spin cap cannot close that: the APC rpm limit pins the cap at 0.9543 (rpm 11,667), which gives window mass 1.951 kg at derate 0.90. Only (i) a voltage-scheduled cap (the retired Lua script, D-256: sag cap 1.0 gives 2.093 kg, +4.3 %), or (ii) re-deriving a window parameter (entry_high_frac 0.80 -> 0.85 gives about +7 % at nominal, see section 4), or (iii) removing the 0.97 hot-sag factor, closes it. All other levers are 1-3 %.
3. **Cruise time under (a)+(b) is 183.9 s against 201.6 s (-8.8 %).** Hardware-free levers cannot close a 9.6 % energy gap except by re-deriving the need. The 201.6 s need is set on a 300 m reference lap; the flight card flies a 150 m leg that needs 143.2 s (computed). That is the largest single slack in the study (section 5).
4. **Stall:** the cheapest passes are a re-derived 1.3 factor (1.25 gives +3.5 % at nominal and +2.1 % at +3 % mass) or +50 mm span (S 0.2328, +2.4 % nominal, +1.0 % at +3 % mass). Raising cruise speed just moves the failure to CL-A-CRUISE-AVAIL (section 1.1). CLmax has no better-sourced measured value; the repo's NeuralFoil section value implies a 3-D CLmax of 0.96-1.12 (EST, a model, not a measurement).
5. **Landing stroke:** mass cuts give only 0.008 mm per gram predicted (EST). The foam spec corner (Fp 37.5 N, zeta 0.02) is the worst case; a 36 mm pad (usable 24 mm, repo fallback D-243) gives +20 % room at a cost of about -0.08 deg tip-over per mm (EST).
6. **CL-A-BOX-FIT +0.0 % is set by the assumed trunk, not a measured one** (middle axis 0.50 vs 0.50 limit; the CAD x extent is 490.9 mm). Span has room to 1.2 m on the long axis.

## Robustness cases at the current design (calculated claims; value and margin)

Mass +3 % is applied through P:mass.basic_cad_kg so predicted mass = 1.9490 x 1.03 = 2.0074 kg (same method as sensitivity section 2a). Derate 0.90 changes P:prop.derate only. "Fail" lists calculated claims below limit.

| Case | STALL-PRED m/s (lim 18.0) | MASS-GATE-ROOM kg / WINDOW-MASS kg | WINDOW-PRED % (lim 5) | CRUISE-AVAIL s (lim 201.6) | PROP-RPM | Fail list |
|---|---|---|---|---|---|---|
| nominal | 18.063 (-0.4 %) | 1.949 / 1.971 (+1.1 %) | 5.548 (+11.0 %) | 210.8 (+4.6 %) | 11,524 (+1.2 %) | STALL-PRED |
| (a) mass +3 % | 18.33 (-1.8 %) | 2.007 / 1.971 (-1.9 %) | 4.074 (-18.5 %) | 195.2 (-3.2 %) | unchanged | STALL-PRED, MASS-GATE-ROOM, WINDOW-MASS, WINDOW-PRED, CRUISE-AVAIL |
| (b) derate 0.90 | 18.063 (-0.4 %) | 1.949 / 1.907 (-2.2 %) | 3.913 (-21.7 %) | 199.6 (-1.0 %) | unchanged | same five |
| (a)+(b) | 18.33 (-1.8 %) | 2.007 / 1.907 (-5.0 %) | 2.436 (-51.3 %) | 183.9 (-8.8 %) | unchanged | same five |

Stored claims that move with mass but cannot be recomputed here: CL-A-LANDING-STROKE (20.08 mm, section 2), CL-A-PITCH-USE (0.57 of 0.60, +5.0 %).

Other calculated claims under 2 % at nominal (target (c) as written covers stored claims; these are listed so the conductor can decide): CL-A-BOX-FIT +0.0 % (section 6), CL-A-COST-TOTAL +0.4 % ($8.44 of $2,000; budget is hard), CL-A-MASS-GATE-ROOM / WINDOW-MASS +1.1 %, CL-A-PROP-RPM +1.2 %, CL-A-VIB-GM +1.5 % (2.03 vs 2.0, gm_min is derived). Stored claims under 2 %: CL-A-LANDING-STROKE -0.4 %; CL-A-ASSY-STEPS and CL-A-ASSY-PARTS are 77 / 134 against `>=` the same counts (equal by construction, margin 0.0 % is not a physical margin; not a lever target).

## 1. Stall margin (CL-A-STALL-PRED)

Formula (`redesign/qp/A/proofs/claims_a1_flight.py:291-293`): 1.3 sqrt(2 m g / (rho S CLmax)), rho 1.20, S 0.22, CLmax 0.75, limit = cruise speed 18 (limit ref P:mission.cruise_ms). Need for 2 % margin at nominal: 17.64 m/s (sensitivity s5: -2.3 % in the value). At +3 % mass: mass would have to fall to 1.859 kg (-80.8 g basic) with nothing else changed (computed), so a mass-only route is not credible for the +3 % case.

### 1.1 Lever: cruise speed 18 -> 18.5 or 19 m/s (modify)
- **What changes:** AIRSPEED_CRUISE 18 (A.param:179), limit rises with it. No hardware.
- **Mass:** 0 g. **Cost:** $0.
- **Claims (computed; power from the repo drag polar, which reproduces the repo's P(18)/P(17) = 1.1207: CD0 0.0356, e 0.8, AR 3.68, rho 1.20, S 0.22 m2, 1.37 kg, D-255 note in sensitivity s4 row 13):**

| V | cruise W (polar) | STALL-PRED nom | CRUISE-AVAIL nom | CRUISE-NEED | FENCE m | (a)+(b): STALL / CRUISE-AVAIL |
|---|---|---|---|---|---|---|
| 18.0 | 180.4 | 18.06 (-0.4 %) | 210.8 (+4.6 %) | 201.6 | 226.2 | 18.33 (-1.8 %) / 183.9 (-8.8 %) |
| 18.5 | 191.2 (+6.0 %) | limit 18.5: +2.4 % | 199.0 (-0.7 % vs 200.4) FAIL | 200.4 | 229.4 | +0.9 % / 173.5 (-13.4 %) |
| 19.0 | 202.7 (+12.4 %) | limit 19.0: +4.9 % | 187.7 (-5.8 % vs 199.3) FAIL | 199.3 | 232.8 | +3.5 % / 163.7 (-17.9 %) |

  If cruise power rose only linearly with V (lower bound, EST) CRUISE-AVAIL at 18.5 is 205.1 (+2.4 %) and at 19.0 199.7 (+0.2 %); cubic (upper bound) 194.2 and 179.3 (T135_report s7 gives the same bracket idea). The polar is the better basis (it is the repo's own).
- **Net:** the speed lever converts a stall failure into a cruise-time failure; with mass +3 % it fails on endurance at every speed tried. Not a stand-alone fix.
- **Risk:** (i) throttle ceiling: A.param:178 says level speed at the THR_MAX 68 ceiling is 18.5-18.8 m/s (SITL settled at 18.1-18.3), so 19 m/s is above the ceiling and needs THR_MAX 70 + VD 25 and elevon stop checks (A.param:85 text); (ii) VD 24 m/s (CL-A-GUST-N 2.71 g, stored); flutter margins are against 28.8 m/s = 1.2 VD (REQUIREMENTS-A A-P13), not speed-dependent in the model; (iii) turn radius 57.2 -> 60.4 / 63.7 m (R = V^2 / (g tan 30)), fence bound 226.2 -> 229.4 / 232.8 m against 240 (computed: still passes); (iv) D-255 SITL records, pitch use 0.57 (stored), roll and gust runs, cruise 2P vibration band 7,300-7,600 rpm (A-P10) are all at 18 m/s and would need re-running.
- **Verifiable without parts:** yes for the calculated claims (done); SITL re-run needed for pitch use (CL-A-PITCH-USE), CL-A-ROLL-*, CL-A-GUST-N (sims: run_d275.sh set, T074 / RQ4 / RQ5 cases). Throttle margin is bench only (TP-11 / M8).

### 1.2 Lever: wing area within the box (modify, geometry)
- **What sets 0.90 m:** span 0.90, chord 0.245, S 0.22 are the RESTUDY A planform in `redesign/qp/sizing_A/sizing_a.py:29`; the packed long axis is the span: 0.90 vs 1.2 m limit = ratio 0.75 (`claims_a3_program.py:103-104`, `gen_params_a.py:111,320`). So **span is not box-limited**; the practical limits found are the 1 m carbon tube stock (all RMRC tubes are 1 m long, knowledge/order-risk-2026-12-05.md part 2 R02/R08/R10/R16 row; spar tube would need to stay under 1.0 m), build and CG / flutter / mass. The drawn S is 0.2205, not 0.22 (aero_am084.py:5 comment, "S drawn 0.2205"): using the drawn area alone gives 18.04 m/s (-0.2 %, still fails).
- **What sets the box:** CL-A-BOX-FIT = max over sorted dimensions of packed/limit. Packed [0.90, 0.50, 0.394] vs limit [1.2, 0.5, 0.4]: ratios 0.75, **1.00**, 0.985. The binding pair is 0.50 / 0.50 (CAD x extent 490.9 mm, gen_params_a.py:320) and 0.394 vs 0.4 (fin pad height 393.4 mm, T-084). The limit [1.2, 0.5, 0.4] is **an assumption** (ASM-A-TRUNK, claims_a0_base.py: mid-size sedan trunk; "the team's car trunk is not measured", REQUIREMENTS-A A-U3). Chord growth is limited to about +9 mm by the depth (500 - 490.9) if the wing defines the x extent (not verified; t083_bbox.py not run).
- **Computed effect (stall only; S is the only input):**

| Span change | S m2 | STALL-PRED nom | at +3 % mass |
|---|---|---|---|
| +25 mm (0.925 m) | 0.2266 | 17.80 (+1.1 %) | — (about +0.3 %, EST) |
| +50 mm (0.95 m) | 0.2328 | 17.56 (+2.4 %) | 17.82 (+1.0 %) with +10.5 g basic wing mass EST (see PKG2) |
| +100 mm (1.00 m) | 0.2450 | 17.12 (+4.9 %) | needs the 1 m tube; no margin to stock |
  S needed for 2 % margin: 0.2307 m2 nominal (span 0.942 m), 0.2376 m2 at +3 % mass (span 0.970 m) (computed, chord 0.245).
- **Mass:** about +10.5 g basic for +50 mm (EST: wing group 191 g from the frozen D-185 structure split in REQUIREMENTS-A A-D3, scaled by area 5.5 %); predicted +11.7 g, which costs about +0.09 mm landing stroke (section 2). **Cost:** foam block, glass skin and spar slightly longer: about $1-3 (EST, not found in BOM-A.csv by this study).
- **Puts at risk:** CG and NP (wing NP moves with the tip area; pack travel plan, A-P4 band 19-31.35 mm), elevon span and servo hinge claims (CL-A-SERVO-*, thin at +6.4 %), flutter and bridge torsion (CL-A-FLUTTER-WING +18.4 %, BRIDGE-TORSION +20.6 %, all computed with the 0.90 m geometry), tip fins move outward (tip-over improves), arms / motors unchanged, 3-D gates, all CAD, drawings, and the SITL plant a_aero.py (S_W, B_W). The hot-wire / CNC cut path of the foam core and the part-table rebuild are the build-time cost; not found how it is cut.
- **Verifiable without parts:** the stall number yes (done); structure, flutter and the plant need re-runs: structures_run, flutter_d205, a_assembly / collide_a / collide_glb_a, SITL set.

### 1.3 Lever: CLmax 0.75 EST basis (re-source, do not raise)
- **What the 0.75 is:** ASM-A-CLMAX, `claims_a0_base.py:79-81`: "EST in MISSION s1 (SIZING-A s2); D-195: S5010 2-D CFD stall 11 deg (Mat Yazik et al., abstract) with CLa 3.74 /rad and alpha0 -0.52 deg gives 0.75, consistent; no measured S5010 CLmax found (airfoiltools unreachable 2026-11-15)". Status UNVERIFIED.
- **Better-sourced values in the repo (models, not measurements):** `mechanism/out/AM084_data/aero_am084.json` (NeuralFoil, S5010, large model): section clmax 1.241 at Re 228,667 (V 14 m/s, elevon neutral), 1.133 at -5 deg elevon, 1.064 at -10 deg; 3-D CLmax = 0.9 x section (Raymer rule, aero_am084.py:39-44): 1.117 / 1.020 / 0.958. D-266 (CHANGE-LOG) states "CLmax_3d 0.96-1.02 vs 0.75 EST, so the stall margin is conservative". These are an independent model and still unmeasured; trim elevon up (-5 to -10 deg) lowers the trimmed value (noted by the model rows).
- **Opened this run:** https://m-selig.ae.illinois.edu/uiuc_lsat_airfoilsTested.html lists S5010 in "Vol 2" of the UIUC low-speed airfoil data, with no Reynolds numbers on the page. The Vol 2 PDF https://m-selig.web.engr.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V2.pdf was fetched but is a scanned image PDF (JBIG2); no S5010 value could be read. So **a published wind-tunnel S5010 CLmax is not located**; the page for it is the right place to look (needs OCR or a person to read the S5010 plots). airfoiltools.com refused the connection (same as the repo's 2015 note).
- **What a threshold means:** CLmax needed for 1.3 Vs <= 18.0: 0.7553 at 1.949 kg; 0.7779 at 2.0074 kg; for 2 % margin (17.64 m/s) 0.7864 and 0.810 (computed). The repo's pass line is already 0.81 (A-P6, TP-11). The model values clear 0.81 with 18-38 % to spare, but only a measured stall (TP-11) can retire the item.
- **Lever type:** basis change = re-derive. It lifts the claim without any hardware, but it removes the only conservative element in the stall chain, so it should be taken only with TP-11 as a gate before the first fast flight. **Mass 0, cost $0.** Claims moved: STALL-PRED only (CLmax 0.80 gives 17.49, +2.8 %; 0.85 gives 16.97, +5.7 %, computed). Verifiable without parts: no (needs the airframe; the model value can be re-run in NeuralFoil only).

### 1.4 Other stall levers found
- **Density basis:** rho 1.20 (MISSION s1) vs ISA sea level 1.225 (used by T-084, REQUIREMENTS-A A-P6 text): rho 1.225 gives 17.88 (+0.7 %). The site is a low-elevation field; the 1.20 basis represents a warm day (EST); it is a basis choice, not a margin. Hot days are the real case, so this is not recommended as a robustness lever.
- **1.3 factor (A-P6):** DERIVED. In the repo it is "A-P6: 1.3 Vs < cruise" (`gen_params_a.py:87`, `REQUIREMENTS-A.md` A-P6); MISSION s1 set cruise by margin to 1.3 Vs; no cited source for 1.3 was found in the repo. Physical content: a 30 deg bank (the mission bank, P:mission.bank_deg) raises stall speed by 1/sqrt(cos 30) = 1.075, so the real cruise-to-bank-stall ratio at 1.3 is 1.21; the A.param ROLL_LIMIT_DEG is 45 (A.param:189), at which the factor is 1.19 and the airspeed floor AIRSPEED_MIN 17 sits only about 3 % above the 45 deg banked stall at 1.949 kg (16.5 m/s, computed from 1.414^0.5 x 13.9). So re-deriving 1.3 downward removes a margin the flight card already uses. Computed: ratio 1.25 gives 17.37 (+3.5 %) nominal and 17.63 (+2.1 %) at +3 % mass; ratio 1.2 gives 16.67 (+7.4 %). Ratio needed for 2 % margin: 1.269 nominal, 1.251 at +3 % mass. **Mass 0, cost $0; risk:** gust stall (a 3 m/s design gust at 18 m/s adds about 9.5 deg of angle of attack at CLa 3.57 /rad from the VLM, aero_am084.json "vlm"; EST arithmetic, no alleviation factor applied), so the real hazard is CLmax and trim, not the ratio itself. Verifiable without parts: arithmetic yes; no stall test without the airframe.
- Law-based source for 1.3 Vs not opened this run: "—".

## 2. Landing stroke (CL-A-LANDING-STROKE, stored, 20.08 vs 20 mm)

**What sets 20 mm:** `structures/landing_a.py:168` limits `stroke_mm=20.0`; the drawn foot pad is 30 mm and the usable crush is 20 mm (D-243: "usable stroke >= 20 mm on the drawn 30 mm pad (GER-002 envelope unchanged)"); the TP-3 fallback in the same row is "usable stroke 24 mm on the 36 mm pad of T-083" (CHANGE-LOG D-243). The model is rigid-body, foam plateau and damping unmeasured (TP-3), EST (REPORT.md s3).

**Run slopes (T-136 `mechanism/out/D275_sims/REPORT.md` s3, same case set, rigid-body; the worst case is the hard 10 deg narrow plus 0.5 m/s drift case at 1.2 m/s sink, D-243):**
- Plateau: at zeta 0.02, 37.5 N gives 20.08 mm, 39.0 N gives 19.36 mm: -0.48 mm per N.
- Damping: at 37.5 N, zeta 0.02 gives 20.08 mm, 0.05 gives 17.67 mm: -80 mm per unit zeta (linear interpolation, EST; 0.03 gives about 19.3).
- Mass: D-272 (1.934 kg, CG 27.76) 19.96 mm vs D-275 (1.949 kg, CG 26.87) 20.08 mm: +0.008 mm per predicted gram (EST; includes a small CG change and the rebuilt part table).
- Mass +3 % (+58 g): about +0.47 mm: **20.55 mm (-2.7 %), EST**. Derate does not enter (rotor lift lam = 0.667 W is in the model, landing_a.py:83; derate is not an input there).
- 2 % margin needs 19.6 mm: -0.48 mm from now; at +3 % mass -0.95 mm.

| Lever | What changes | Mass g (basic / predicted) | Cost | Stroke effect (EST) | At risk | Re-run / verify |
|---|---|---|---|---|---|---|
| 2.1 36 mm foot pad (repo fallback) | GER-002 pad 30 -> 36 mm, usable stroke 24 mm | about 0 (foam under 0.1 g, EST) | $0 | limit 20 -> 24 mm: margin +16 % at 20.08, +14 % at 20.55 | tip-over: REQUIREMENTS-A A-P9: X_GROUND +10 mm (0.3475 m) gave 30.22-30.52 deg vs 30 limit (T084 s1.3); linear in the pad growth, +6 mm is about 30.4-30.5 deg (EST interpolation from 31.00 at +0), margin +3.3 % -> about +1.5 %; foot lever on the fin rib (CL-A-MS-RIB is only +0.06, stored, FE `struct.ms_rib_torsion`, structures_run s6); depth: if the foot end is the aft-most point the x extent 490.9 -> 496.9 mm vs 500 (box +0.6 %, EST, not verified); 3-D gates (X_GROUND is shared CAD constant) | landing_a.py (D-243 fallback table exists at 1.881 kg), tipover (landing_a.py:181), structures rib / saddle FE, a_assembly, collide_a, collide_glb_a, drawings; verified without parts: stroke and tip-over yes (sim), foam by TP-3 |
| 2.2 foot 23-25 mm usable (task item) | pad 34.5-37.5 mm at 2/3 crush ratio (the repo 30 -> 20 and 36 -> 24 ratios) | about 0 | $0 | limit 23 / 25 mm: +12 % / +24 % at nominal | same as 2.1, with X_GROUND +4.5 to +7.5 mm; tip-over about 30.6-30.4 deg (EST); the 36 mm pad is the repo-recorded size | as 2.1 |
| 2.3 narrow the foam acceptance region | spec region Fp 37.5-39.0 N, zeta 0.02-0.05 (D-243) -> zeta >= 0.03 or Fp >= 38.5 N | 0 | $0 | worst corner 20.08 -> about 19.3 (zeta >= 0.03) or 19.6 (Fp >= 38.5): -3.9 % / -2.4 % (EST); at +3 % mass about 19.8 / 20.1 | acceptance by test (TP-3) gets harder: region is already about +-2 % of Fp wide (D-243), the 39.0 N cap is a hand-scaled cell limit (T-083 demand not rerun, D-243); a zeta floor of 0.03 needs pad damping measured (unmeasured now); strength rows up to 39 N | land_d275.py (80 runs) plus the T-083 demand rerun above 39 N |
| 2.4 mass cut | -13.5 g basic (cups, section 3) | -13.5 / -15.1 | $0 | -0.12 mm: 19.96 (+0.2 %) EST | see section 3 | land_d275.py |
| 2.5 hard-landing sink 1.2 -> 1.0 m/s | requirement re-derived | 0 | $0 | stroke scales roughly with v^2 for the hard cases: 0.69 x, so about 14 mm (EST rough, not run) | the 1.2 m/s is the K09-L `landing_sink_ms` carried into concept A (`landing_a.py:15` "K09-L landing_sink_ms 1.2"); the flown QLAND touchdown is 0.30-0.31 m/s in SITL (REPORT.md s4, limit 1.2) and Q_LAND_FINAL_SPD 0.3 (MISSION s3, qland-mode read 2026-12-02 per D-273); so the real flights are 4x under the design case, but the case is the crash-landing definition (motor loss, wind); re-deriving it removes the only protection against a hard drop; no source for 1.2 beyond K09-L found | land_d275.py; the safety basis needs the team |
| 2.6 foam plateau (stiffer) | higher Fp | 0 | $0 | -0.48 mm / N | n rises: at Fp 39 zeta 0.05 n = 10.79 g vs 12 g limit (REPORT.md s3); rib RF (hand scaling caps the cell at 39.2 N, D-243) | land_d275.py, T-083 demand |

Tip-over under +3 % mass: CL-A-TIPOVER 31.0 deg (stored, T-084) depends on CG position and pad geometry, not mass (EST; the T-084 min is at the forward trim-end CG 20.96 mm and was not re-run at the flying CG, REQUIREMENTS-A A-P9).

Verifiable without parts: the sim half yes; the foam plateau and zeta are TP-3 bench items.

## 3. Mass (subtract candidates)

Predicted mass = basic x 1.1174 + 0.032 x 1.47 kg (P:mass.growth_factor, overrun_frac 0.032, mass_gate 1.47 kg; sensitivity s2a) so each basic gram is 1.1174 predicted grams. Computed effect of cutting basic mass (nominal case):

| Basic cut | STALL-PRED | MASS-GATE-ROOM margin | WINDOW-PRED | CRUISE-AVAIL |
|---|---|---|---|---|
| -5 g | 18.04 (-0.2 %) | +1.4 % | 5.69 % (+13.8 %) | 212.4 (+5.3 %) |
| -10 g | 18.01 (-0.1 %) | +1.7 % | 5.84 % | 213.9 (+6.1 %) |
| -13.5 g (cup back to class S) | 17.99 (+0.0 %) | +1.9 % | 5.94 % | 215.0 (+6.6 %) |
| -20 g | 17.96 (+0.2 %) | +2.3 % | 6.12 % | 217.0 (+7.6 %) |
| -40 g | 17.85 (+0.8 %) | +3.4 % | 6.70 % | 223.2 (+10.7 %) |
Mass to reach 2 % stall margin at nominal: 1.859 kg = -90 g predicted (-80.8 g basic). Mass alone never buys the whole target.

| # | Candidate | Basic g (EST) | Predicted g | Cost | Source | At risk | Re-run | Verifiable without parts |
|---|---|---|---|---|---|---|---|---|
| 3.1 | Lighter cup print: back to class-S (4 perimeters / 5 top-bottom / 40 % infill), 11.58 g vs 14.96 g | -13.5 (each cup -3.38) | -15.1 | $0 | T135_report.md s5, s7 row 1 | the cup FEA is valid for a solid print only (T135_report s5: "nothing lighter is analysed"); the 20 MPa allowable (ASM-A-PETG-ALLOW) has no print or layer knockdown and no coupon; CL-A-MS-CUP-* (MS-CUP-PLATE +0.36, MS-CUP-HOLE +0.39, MS-CUP-BOND +1.14, MS-CUP-STRIKE +1.53, stored) | fea_arm.py with an infill model + a coupon pair (tensile and interlayer) | FE yes; coupon by hand with the G02 rig, per T135 s7 |
| 3.2 | Cup trims O4 + O5 + O6 (sleeve and web mouth 25 -> 20 mm, web keel, sleeve OD 15.8 -> 14.4) | -10.4 (7.1 + 2.3 + 1.0 at solid density) | -11.6 | $0 | T135_report s7 row 2; T115_mass_options.md s1 | O4 halves bond margin (CL-A-MS-CUP-BOND +1.14 -> about +0.57, T115 O4); cup FEA ladder; arm modes 35.5-46 Hz vs FC soft-mount band (T115 O4 risk) | arm_cup_checks, fea_arm, 3-D gates, tap test | yes (FE), O4 modes by tap test |
| 3.3 | Cup O5 narrow keel alone | -2.3 solid | -2.6 | $0 | same | new edge singularities (T115 O5) | FEA ladder | yes |
| 3.4 | X-mount PRP-006 double count (36.8 g, "CALC, aluminium EST") | 0 to -36.8 | 0 to -41 | $0 | T135 s7 row 4; order-risk Part 1 (vendor weight 67.5 g unspecified; mount and adapter are listed separately) | **cuts the other way too:** flight-ready motor assembly 76.7-82 g EST each (order-risk Part 1), up to +21 g on four (+23.5 g predicted) | weigh on arrival (W-1, D-276) | no (needs parts) |
| 3.5 | Elevon flutter lead WNG-007 2 x 10.0 g | up to -20 (not previously offered as a cut) | up to -22 | $0 | T135 s5 ("elevon flutter balance, not CG ballast", so rejected as CG ballast); D-266 flutter runs "10.0 g lead" | flutter onset: elevon NOM 42.5, HOT 38.0, COLD 45.5 m/s vs 28.8 (+47.6 / +31.9 / +58.0 %, sensitivity s1a) leaves room, but the onset slope per gram of lead is "—" (not found); D-266 shows 35.5 hot with the lead; **CG: lead is aft and removing it moves CG forward** (the forward flying-CG limit is about 26 mm, flying CG 26.87 mm: transition pitch use 0.68 at 23.12 mm vs 0.54 at 27.76 mm, REQUIREMENTS-A A-P4) | flutter_d205 re-run, SITL pitch use | flutter yes (model); CG needs the balance |
| 3.6 | Phase leads 18 -> 20 AWG | -14.5 | -16.2 | $0 | T115_mass_options.md s2 | rm_ohm +10 mohm: computed WINDOW-MASS 1.939 (-0.5 % at nominal against pred 1.949 without the cut; with the cut +0.3 %), and at derate 0.90 -3.0 %: **net negative for (b)**; reverses AM-071 M-4 | rm_ohm, run_all | yes |
| 3.7 | Battery path 12 -> 14 AWG | -8 | -9 | $0 | T115 s2 | lands on the FC soft-mount pads; carries pack current | — | — |
| 3.8 | Hardware lump HRD-001 27.87 g | not claimable | — | $0 | T115 s2; T135 s7 row 5 | not itemised; modelled fasteners are only 2.13 g | bottom-up count (accounting, not hardware) | yes (paper) |
| 3.9 | Offsets already taken | 0 | 0 | — | D-272: splice 30 -> 20 mm (-1.0 g), bay cover 0.5 -> 0.4 mm (-3.65 g) are taken; O3 (collar OD) and O7 (corner radius) rejected (S2 utilisation 1.29, T135 s5) | — | — | — |

Findings: the repo lists 3.1 as the single lever that covers the stall failure on mass alone (13.0 g predicted needed, T135 s7); it carries the largest verification cost. 3.2 reaches 11.6 g predicted and is below the 13.0 g needed. None of 3.1-3.3 helps the (a)+(b) cases: +3 % mass is +58 g.

## 4. Hover / thrust window claims (CL-A-WINDOW-MASS, -PRED, MASS-GATE-ROOM, PROP-RPM, TW-*)

**What the window physically protects.** Window = (0.80 x TWsag - 1.33) / (0.80 x TWsag + 1.33): the transition entry thrust must sit between 1.33 W (entry thrust floor to hold the pitch-over) and 0.80 x the sagged-pack T/W (20 % thrust held back for control), and the margin between those edges must be at least +-5 % of the weight ratio (`gen_params_a.py:82-83`: "A-P3: window >= +-5 % (R2 floor)", "entry thrust >= 1.33 W", "entry <= 0.80 x T/W sag"; MASS-GATE.md s1 line 26: "K09-L flew its design on +-2.5 % and was a crisis; C3's time-domain run replaces both edges"). CL-A-WINDOW-MASS = largest mass keeping 5 % = sag thrust at the spin cap x 0.80 / (1.33 x (1+w)/(1-w)) (`claims_a1_flight.py:185-190`). Re-derivation is possible only by running the C3 time-domain pitch-over (T-A-C3-PITCHOVER) at the margin; the 1.33 and 0.80 edges and the 5 % are DERIVED team numbers with a K09-L basis. The 5 % has no re-derivation record in the repo found.

**Why prop.spin_cap = 0.94 (Q_M_SPIN_MAX).** `gen_params_a.py:148`: "holds one saturated motor on a fresh pack at or below the APC MR limit 105,000 / 9 in = 11,667 rpm (apcprop.com rpm limits, read 2026-11-29 by the AM-070 audit; CL-A-PROP-RPM); was 0.993 (the duty at which four motors reach Q_M_BAT_CURR_MAX 72 A, T-083)". **Opened this run:** https://www.apcprop.com/technical-information/rpm-limits/ states "Maximum RPM=105,000/prop diameter (inches)" for MR and MRF props, calls them "suggested RPM limits for APC propellers", and says nothing about safety margin or static vs flight. So 11,667 rpm is a vendor suggestion, not a measured burst limit; the repo treats it as a hard line. Model rpm at cap 0.94 is 11,524 (+1.2 %); the cap that reaches 11,667 exactly is 0.9543; a 2 % rpm margin needs 0.931 (computed).

**Computed window mass vs spin cap and derate (kg, `CALC-A-WINDOW-MASS`; need 2.0074 for (a), margin applies to MASS-PRED):**

| cap | derate 0.93 | derate 0.90 | PROP-RPM | note |
|---|---|---|---|---|
| 0.931 | 1.942 | — | 11,434 (+2.0 %) | rpm 2 % margin |
| 0.94 (now) | 1.9705 | 1.9069 | 11,524 (+1.2 %) | |
| 0.9543 | 2.016 | 1.951 | 11,667 (+0.0 %) | static maximum under the APC suggestion |
| 0.97 | 2.066 | 1.9996 | 11,825 (-1.4 %) | over the suggested limit |
| 1.00 | 2.163 | 2.093 | 12,118 (-3.9 %) | `Q_M_SPIN_MAX` 1.0 was the T-083 value |
Even at the rpm limit (0.9543) the static cap leaves window mass 1.951 at derate 0.90, 2.8 % under the 2.0074 target. The window mass rises about 2.4 % per +0.015 of cap (computed).

**Levers (computed at nominal and at (a)+(b); window mass margin vs predicted mass):**

| # | Lever | What changes | Mass | Cost | Nominal window mass (margin) | (a)+(b) window mass vs 2.0074 | At risk | Verify without parts |
|---|---|---|---|---|---|---|---|---|
| 4.1 | Voltage-scheduled spin cap (reinstate `sitl/lua/spin_cap.lua`, retired by D-256) | Q_M_SPIN_MAX written by script: fresh cap about 0.945-0.954 (rpm), sag cap 1.0. At 14.92 V rest x 1.0 duty the motor terminal voltage is below the fresh-cap voltage 16.8 x 0.9543 = 16.03 V, so the rpm limit still holds (arithmetic, EST) | 0 | $0 (Kakute H743-Wing is Lua-capable, D-256 text) | 2.163 (+11.0 %) | 2.093 (+4.3 %) | D-256 dropped it because with X2216 the table was 1.0 everywhere and the failsafe 1.0; new table needs rpm at every voltage; a Lua script is an extra failure mode on the FC (script crash falls back to the A.param Q_M_SPIN_MAX, which must stay safe); TP-2 / TP-1 plan changes; motor current 20.5 A vs 24.94 A line at cap 1.0 (computed CL-A-MOTOR-I +17.8 %) | model yes; script in SITL; bench rpm FFT TP-1 |
| 4.2 | Static cap at the APC suggestion | Q_M_SPIN_MAX 0.94 -> 0.9543 | 0 | $0 | 2.016 (+3.4 %) | 1.951 (-2.8 %) | rpm margin 0 %, which is 0.0 % of a suggested vendor number | model yes; bench rpm TP-1 |
| 4.3 | Hot-sag factor 0.97 -> 1.0 | remove a margin multiplier (`mission_gate_a.py`: "hot x0.97 on the sag case", EST, no source) | 0 | $0 | 2.031 (+4.2 %) | 1.966 (-2.1 %) at cap 0.94 | no data to prefer 1.0 over 0.97; hot pack sag is real | needs a hot pack bench |
| 4.4 | entry_high_frac 0.80 -> 0.85 (control reserve 20 % -> 15 %) | requirement re-derivation | 0 | $0 | 2.094 (+7.4 %) | 2.026 (+0.9 %) at cap 0.94 | transition control authority at the sagged state; only the C3 time-domain run can justify it | C3 run in SITL (sims) |
| 4.5 | window_min 5 -> 4 % | requirement re-derivation | 0 | $0 | 2.010 (+3.2 %) | 1.946 (-3.1 %) | thin vs K09-L "+-2.5 % was a crisis" | C3 run |
| 4.6 | rm_ohm 0.106 -> 0.100 / 0.089 | firm up: 0.106 = 89 mohm winding + 17.1 mohm lead extensions (gen_params_a.py:142: two 0.419 m phase leads at 20.4 mohm/m) | 0 | $0 | 1.990 (+2.1 %) / 2.027 (+4.0 %) | 1.926 / 1.962 (rm 0.100 / 0.089) | 0.089 is the lead-less winding (not available: the leads are in the harness); shortening the leads (E-HRN-02..05 are 0.502-0.537 m for a 0.10 m stock lead) changes CAD and the exposed-wire table | CAD wire lengths yes; winding 89 mohm is a vendor number (page read 2026-11-21 per the repo); whether it is per phase or line-to-line is not stated on any page read: "—" |
| 4.7 | rp_ohm 0.030 -> 0.025 | pack IR | 0 | $0 | 2.033 (+4.3 %) | 1.968 | EST 30 mohm (SIZING-A); vendor IR "—" (RDQ page not opened, order-risk Part 2 W01) | no (pack on hand needed) |
| 4.8 | cant 17 -> 14 deg | thrust cos gain | 0 | $0 | 1.999 (+2.6 %) | 1.935 | yaw authority: CL-A-YAW-MODEL uses sin(cant); cant is a CAD / print change of the X-mounts (D-189) | CAD, no |
| 4.9 | prop choice already in the BOM | none found | — | — | — | — | the BOM has one prop line (APC 9x4.5MR / MRP, ORDER-1 P02); SunnySky recommends 9045, 9047, 1047, 11x4.7 (order-risk Part 1); no sourced thrust table for another prop in the chain | — |

Other claims touched by the thrust levers (computed): CL-A-TW-SAG-PRED 1.858 (+16.1 %), CL-A-TW-FRESH-PRED 2.342 (+17.1 %) at nominal; at (a)+(b) with cap 0.94 these are 1.746 (+9.1 %) and 2.201 (+10.0 %): not binding.

Can vendor data plus CAD firm up rm_ohm / rp_ohm now? **rm_ohm: partly yes.** The winding 89 mohm is a vendor number already used; the lead part is a CAD length times 20.4 mohm/m, and CAD lengths are 0.502-0.537 m; it is already firm to about +-1 mohm (EST), so a 6 % change (6.4 mohm) is not expected from it; the open risk is the vendor winding definition (per phase or line-line, not stated). **rp_ohm: no** (RDQ page was not readable, order-risk Part 2 row W01; the pack IR needs a measurement).

## 5. Cruise time (CL-A-CRUISE-AVAIL 210.8 vs 201.6 s)

**What the 201.6 s is** (`claims_a1_flight.py:235-241`, `MISSION.md` s2): settle 15 s + (2 laps + 1 go-around + 0.5 run-in) x one 300 m reference lap of (2 x 300 + 2 pi R) / V, R = V^2 / (g tan 30) = 57.2 m at 18 m/s: 15 + 3.5 x 53.3 = 201.6 s. Limit 210 s = A-D2 requirement 3.5 min (MISSION s2: "set on the 300 m reference lap, 54.2 s", at 17 m/s). The requirement's origin is "A2 / H2 gate 1i precedent" (MISSION s2 table); no further source found.
**Slack in the mission definition (computed):**

| Mission change | CRUISE-NEED | CRUISE-AVAIL (nominal, unchanged) | Note |
|---|---|---|---|
| as is | 201.6 | 210.8 | |
| flown leg 150 m instead of the 300 m reference | 143.2 (+31.8 % to the 210 limit) | 210.8 | the flight card flies a 150 m leg (MISSION s2; CL-A-CRUISE-AVAIL how text: "the flown 150 m course needs about 143 s") |
| no go-around lap | 148.3 | 210.8 | go-around is in the energy budget, not the reserve (MISSION s3) |
| no run-in | 174.9 | 210.8 | |
| laps 2 -> 1.5 | 174.9 | 210.8 | |
| bank 30 -> 45 deg | 172.0 | 210.8 | fence 202 m; turn load factor 1.41 (not checked: stall at 45 deg bank, section 1.4) |
The flown course is the largest slack: the 3.5 min requirement is carried from a 300 m reference lap while the field card uses 150 m. Re-deriving the need to the flown leg is free but removes the only reason CL-A-CRUISE-AVAIL remains in the target at all; the energy figure (210.8 s available) at +3 % mass and derate 0.90 stays 183.9 s, which against 143.2 s is +28 %.

**Energy-side levers (computed; CRUISE-AVAIL nominal / (a)+(b)):**

| Lever | Nominal | (a)+(b) | Note |
|---|---|---|---|
| hover_s 161.7 -> 150 s | 227.1 (+12.7 %) | 201.4 (-0.1 %) | hover phases are the A.param flight settings (D-273); shortening needs a procedure change |
| hover_s -> 140 s | 241.0 | 216.4 (+7.3 %) | |
| ctrl_margin 1.10 -> 1.05 | 221.1 | 194.9 | design choice (control headroom), not measurable |
| reserve_frac 0.80 -> 0.85 | 241.2 | 213.7 (+6.0 %) | 20 % reserve is physical-linked (MISSION s2: "PHYSICAL-linked (reserve: T/W 1.6 at 20 % rest voltage)") |
| floor_frac 0.90 -> 0.95 | 237.8 | 210.4 (+4.4 %) | pack discharge floor; BATT_LOW at 790 mAh left of 2,800 (CRUISE-AVAIL how text) |
| cruise_w_ref 180.4 -> 170 W | 223.7 | 195.1 | flight-test only; eta_p 0.26 x 0.76 is EST |
| rm_ohm 0.100 | 212.0 | 185.2 | small |
| esc_eff 0.98 -> 0.99 | 213.1 | 186.3 | small |
Energy basis: usable 29.84 Wh from a 2,800 mAh 14.8 V pack x 0.90 x 0.80. Pack upsize rejected (no 4S 3,000+ mAh pack fits the 107 mm tray, D-273 / knowledge/pack-upsize-2026-12-02.md, cited by CHANGE-LOG D-273; file not opened here). Cruise power constants are EST (D-255); the 18.0 vs 17.0 m/s polar ratio 1.1207 is the repo's.

**Verifiable without parts:** the model numbers yes; the real number is the logged full-mission flight (CL-A-CRUISE-AVAIL how text).

## 6. Hard limits: what sets them
- **$2,000 / CL-A-COST-TOTAL $1,991.56 (+0.4 %):** only non-estimated inputs flip it (budget -0.4 %, tax +4.9 %, sensitivity s3). Target (c) does not apply (calculated claim); a 2 % cost margin would need $40 of cuts, which is not "free".
- **CL-A-BOX-FIT +0.0 %:** see 1.2: binding axes 0.50 / 0.50 (CAD x extent 490.9 mm rounded up to 0.50) and 0.394 / 0.4; the limit is an **assumed** trunk (ASM-A-TRUNK, trunk not measured). A measurement of the real car trunk (subsystems/transport/CAR-FIT.md procedure, per `claims_a3_program.py` how text; file not opened) could change the sign of this constraint for free.
- **3-D gates, April 2027:** every geometry lever above (1.2, 2.1-2.2, 3.2) reruns collide_a, collide_glb_a, a_assembly; none is blocked in principle. Schedule slack +2 d (CL-A-SCHED-SLACK; flips at p_fly -2.8 %): a geometry change that adds build hours is not free (build time: "—" per lever, not found).

## Packages (coherent sets; not a pick)

Each row is computed for calculated claims. "A / B / C" = (a) mass +3 %, (b) derate 0.90, (a)+(b). The mass delta of the package is included before the +3 % is applied.

### PKG1: no hardware change (software, spec and basis only)
- **Contents:** 4.1 voltage-scheduled spin cap (Lua, fresh cap about 0.945, sag cap 1.0); 1.4 cruise ratio 1.3 -> 1.25 (A-P6 re-derived); 5 cruise need on the flown 150 m leg (143.2 s); 2.3 foam region zeta >= 0.03 (or Fp >= 38.5 N); drawn S 0.2205 is not used.
- **Mass / cost:** 0 g, $0.

| Case | STALL-PRED | MASS-GATE-ROOM / WINDOW-MASS | WINDOW-PRED | CRUISE-AVAIL vs need 143.2 | PROP-RPM (real fresh cap 0.945) | Landing stroke (EST) |
|---|---|---|---|---|---|---|
| nominal | 17.37 (+3.5 %) | 1.949 / 2.163 (+11.0 %) | 10.17 % (+103 %) | 210.8 (+47 %) | about +1.8 % (cap 0.945; +0.0 % at 0.9543) | about 19.3 (+3.5 %) |
| A | 17.63 (+2.1 %) | 2.007 / 2.163 (+7.7 %) | 8.71 % | 195.2 (+36 %) | same | about 19.8 (+1.0 %) |
| B | 17.37 (+3.5 %) | 1.949 / 2.093 (+7.4 %) | 8.55 % | 199.6 (+39 %) | same | 19.3 |
| C | 17.63 (+2.1 %) | 2.007 / 2.093 (+4.3 %) | 7.08 % | 183.9 (+28 %) | same | about 19.8 (+1.0 %) |
- **Sims / gates to re-run:** C3 / SITL set (run_d275.sh: T074, Z5, RQ4, RQ5 transition and gust; the cap script needs its own SITL cases), land_d275.py (zeta spec), TP-1 rpm FFT and TP-3 foam bench, run_all. No 3-D gate (no geometry).
- **Fails target:** stall margin at C is +2.1 %, landing is about +1.0 % at C (EST, below the 2 % rule in (c) at +3 % mass; at nominal +3.5 % passes (c)); CL-A-PROP-RPM margin is the Lua cap choice (0 to 2 %).
- **Open risks:** the 1.25 ratio and the 150 m need are requirement re-derivations (section 1.4, 5); Lua adds a FC failure mode; zeta >= 0.03 unmeasured; every stall and landing number still rests on EST CLmax, foam and rigid-body models.

### PKG2: small geometry changes (keep the derived requirements)
- **Contents:** span +50 mm to 0.95 m (S 0.2328, +10.5 g basic EST); 36 mm foot pad (24 mm usable); cup trims 3.2 (-10.4 g basic); spin cap at the APC suggestion 0.9543 or 2 % rpm margin 0.931; 3.4 weigh motors on arrival; cruise need unchanged (201.6 s) or flown leg.
- **Mass (basic / predicted):** +10.5 - 10.4 = +0.1 g / +0.1 g; **cost** about +$1-3 EST (wing material), $0 otherwise.

| Case (cap 0.931, 2 % rpm margin) | STALL-PRED | MASS-GATE-ROOM | WINDOW-PRED | CRUISE-AVAIL (vs 143.2 flown leg) | PROP-RPM |
|---|---|---|---|---|---|
| nominal | 17.56 (+2.4 %) | 1.949 vs window 1.942 (**-0.4 %**) | 4.82 % (**-3.7 %**) | 210.8 | +2.0 % |
| A | 17.82 (+1.0 %) | 2.008 (-3.4 %) | 3.34 % | 195.2 | +2.0 % |
| C | 17.82 (+1.0 %) | 2.008 (-6.8 %) | 1.70 % | 183.9 | +2.0 % |
With cap 0.9543 instead: window mass 2.016 / 1.951 (nominal / derate 0.90); C fails the window by -2.8 %. Adding 4.1 (Lua) to PKG2 gives the PKG1 window figures (C: 2.093 vs 2.008, +4.1 %).
- **Fails target:** the window under (b) and (a)+(b) without Lua; stall at C is +1.0 % (below 2 %); CRUISE-AVAIL at C passes only against the flown leg (183.9 vs 143.2) and fails 201.6.
- **Sims / gates:** structures_run, flutter_d205, SITL set incl. a_plant.py / a_aero.py area, landing_a.py (24 mm limit; strokes unchanged), tip-over, rib / saddle FE, a_assembly, collide_a, collide_glb_a, drawings, Explorer refresh (later, not now).
- **Open risks:** CG / NP shift from the larger tip area (flying CG 26.87 mm vs the about 26 mm forward limit leaves 0.9 mm); tip-over -0.08 deg/mm foot; rib torsion MS +0.06 (stored); SCHED slack +2 d against added build work; the +10.5 g wing mass and the area effect on cruise power are EST (neutral EST: induced drag falls about 5 %, parasitic area rises 5.8 %, net about 0).

### PKG3: re-derive requirements (physics allows; real risk is in the stated hazard)
- **Contents:** cruise ratio 1.25; entry_high_frac 0.85; flown-leg need 143.2 s; reserve_frac 0.80 -> 0.85; spin cap 0.931 (2 % rpm margin); no hardware change.
- **Mass / cost:** 0 g, $0.

| Case | STALL-PRED | MASS-GATE-ROOM vs window | WINDOW-PRED | CRUISE-AVAIL (vs 143.2) |
|---|---|---|---|---|
| nominal | 17.37 (+3.5 %) | 1.949 / +5.5 % | 7.84 % (+56.7 %) | 241.2 (+68 %) |
| A | 17.63 (+2.1 %) | 2.007 / +2.7 % | 6.37 % | 225.0 |
| B | 17.37 (+3.5 %) | 1.949 / +2.4 % | 6.21 % | 230.0 |
| C | 17.63 (+2.1 %) | 2.007 / **-0.5 %** | 4.73 % (**-5.4 %**) | 213.7 |
At cap 0.9543 the window at C would be about +0.9 % (derived from the 0.85 / derate 0.90 run at cap 0.94, 2.026 vs 2.007, plus 2.4 % per +0.015): passes but thin. Landing stroke is not changed by this package (nominal 20.08 fails); pair with 2.1 / 2.3.
- **Fails target:** the window at C with the safe rpm cap; landing needs a section 2 lever.
- **Sims:** C3 pitch-over at the reduced reserve (T-A-C3-PITCHOVER), SITL transition cases, TP-11 stall test, run_all.
- **Open risks:** this package spends control reserve (0.85), the gust / bank margin (1.25), and the 20 % energy reserve; if CLmax is lower than 0.75 the combined hazard is a stall in a banked gust; the model-side evidence for relaxing each is not found in the repo.

## Summary: which limits are structural vs basis
| Limit | Set by | Physical or derived | Real risk if re-derived |
|---|---|---|---|
| 1.3 Vs <= cruise | A-P6 (DERIVED); MISSION s1 margin choice | derived; 1.075 bank factor is physical | gust stall at CLmax 0.75 unmeasured |
| Cruise 18 m/s | D-255 elevon trim | derived | throttle ceiling 18.5-18.8 m/s (A.param:178) |
| 20 mm stroke | 30 mm pad at 2/3 crush; D-243 | geometry choice; fallback 36 / 24 in repo | tip-over, rib lever |
| 1.2 m/s hard-landing sink | K09-L landing_sink_ms (landing_a.py:15) | derived | crash-case definition |
| Window +-5 %, 1.33 W, 0.80 | A-P3 (K09-L basis, C3 run) | derived | transition control loss |
| Spin cap 0.94 | APC "suggested" 105,000 / D rpm | vendor suggestion | prop over-speed |
| hot_sag 0.97, derate 0.93, rp, rm | EST | estimates | none (they are the uncertainty) |
| Cruise need 201.6 s | 300 m reference lap, 3.5 min (A-D2) | derived; flown course 143 s | none for the mission as flown |
| Box 1.2 x 0.5 x 0.4 m | assumed trunk | assumed | none until the trunk is measured |

## Blocked / not found
- S5010 measured CLmax: not located. UIUC Vol 2 PDF (https://m-selig.web.engr.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V2.pdf) opened but is a scanned image PDF; airfoiltools.com connection refused.
- Source for the 1.3 factor, the origin of the 3.5 min requirement beyond "A2 / H2 gate 1i precedent", the origin of 1.2 m/s beyond K09-L: not found.
- Build time and cost of a +50 mm span, wing-area effect on cruise power and mass: EST only; hot-wire / cut method: not found.
- Lua spin-cap rpm table for the X2216: not computed (script retired, D-256); the window numbers in 4.1 use the model with cap 1.0 applied at the sag state only (sag voltage 14.92 V rest).
- Real motor weight, pack IR, hot-pack sag, thrust derate: need parts or a bench.
- Landing numbers marked EST are slope extrapolations from the D-272 and D-275 runs; no sim was run.
- Not opened: `knowledge/pack-upsize-2026-12-02.md`, `subsystems/transport/CAR-FIT.md`, `mission_gate_a.py`, `T084_report.md`, `structures_run.md`.

## Sources opened in this run (2026-12-05)
- https://www.apcprop.com/technical-information/rpm-limits/ : MR and MRF max rpm = 105,000 / D (in); "suggested RPM limits"; no safety or static / flight wording.
- https://m-selig.ae.illinois.edu/uiuc_lsat_airfoilsTested.html : S5010 is listed in Vol 2; no Reynolds numbers.
- https://m-selig.web.engr.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V2.pdf : fetched; scanned image, no readable S5010 data.
- http://airfoiltools.com/airfoil/details?airfoil=s5010-il : connection refused.
- Repo files read: `knowledge/fc-mount-pad-material-2026-12-05.md`, `docs/audits/2026-12-05-sensitivity.md`, `knowledge/order-risk-2026-12-05.md`, `docs/reference/agent-standard/LOCAL.md`, `tools/sensitivity_a.py` (1-300 and tail), `redesign/qp/A/REQUIREMENTS-A.md`, `redesign/qp/A/mechanism/out/T115_mass_options.md`, `redesign/qp/A/mechanism/out/T135_report.md` (s5-s8), `redesign/qp/A/MASS-GATE.md` (headings, lines 26-31, 75-103 by grep), `redesign/qp/A/proofs/claims_a1_flight.py` (18-307), `redesign/qp/A/proofs/claims_a0_base.py` (76-84), `redesign/qp/A/proofs/claims_a3_program.py` (100-109), `redesign/qp/A/proofs/gen_params_a.py` (lines 81-151, 320 by grep), `redesign/qp/A/MISSION.md` (s1-s3), `redesign/qp/A/A.param` (grep lines), `redesign/qp/A/mechanism/out/D275_sims/REPORT.md`, `redesign/qp/A/mechanism/out/D275_sims/land_d275.txt` (head), `redesign/qp/A/mechanism/out/AM084_data/aero_am084.json` and `.py` (head), `redesign/qp/A/structures/landing_a.py` (grep lines), `redesign/qp/sizing_A/sizing_a.py` (grep line 29), `redesign/params/CHANGE-LOG.md` rows D-243, D-255, D-256, D-266, D-273 (by grep and sed).
- Computation (not a source): temp scripts in the session scratchpad import `tools/sensitivity_a.py` and `redesign/qp/A/proofs/claims_a*.py` in memory; nothing written to the repo.
