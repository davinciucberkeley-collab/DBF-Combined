# Audit E1: flight physics of concept A at D-288 (T-289, 2026-12-22)

Reviewer lane E1. Nothing in the design was changed. "Raw" below means `redesign/qp/A/mechanism/out/T286_data/E1/`; other paths are from the repo root, or from `redesign/qp/A/` where they start with a bare file name. EST = estimate.

**Result: do not place the full order yet.** The arithmetic of the proof chain is right: every claim value I recomputed agrees within 0.5 %, except Cn_beta (E1-11) and one bench rpm (E1-8). Two of its inputs are not supported. The cruise drag leaves out most of the bare tubes (E1-1), and published thrust data for this propeller is below the thrust the hover budget assumes (E1-2). Either one can turn the cruise-time claim from +15 % to a fail, and the fix can change what is bought.

Counts: 2 BLOCKER, 6 MAJOR, 7 MINOR, 2 NOTE.

## 1. Checks run

| Check | Result | Raw output |
|---|---|---|
| `python -I redesign/qp/A/proofs/run_all.py` | exit 0; 114 claims, 0 failing; 4 warnings (coupon claims with no number yet). Git status the same before and after | `run_all_stdout.txt`, `status_before.txt` |
| Thin claims (margin under 5 %) | 11, 0 failing; read from `docs/audits/2026-12-21-sensitivity.md`, not re-run | - |
| `python -I tools/ledger_audit.py` | 126 requirements, 294 tasks, 0 errors | printed only |
| `python -I redesign/qp/A/bom_a.py` | runs; last lines "Caps sum 2010; room left to $2,000: -10", "Over cap: none" (cost is another lane's) | printed only |
| `recompute.py` (own formulas, full APC table) | table below | `recompute.txt` |
| `frontal_area.py` (areas from the exported CAD model) | E1-1 | `frontal_area.txt`, `dragitems.json` |
| `vlm_elevon.py` (own vortex-lattice model) | E1-3, E1-4, E1-10 | `vlm_elevon.txt` |
| `nf_s5010.py` (NeuralFoil section polars) | E1-4, E1-10 | `nf_s5010.txt` |
| `cg_growth.py` | E1-5 | `cg_growth.txt` |
| `options.py`, `tp1_lines.py` | fixes for E1-1, E1-2, E1-8 | `options.txt`, `tp1_lines.txt` |

No simulation was run (another lane does that).

| Quantity | Repo | Mine | Difference |
|---|---|---|---|
| Predicted mass, kg | 1.9788 | 1.9788 | 0.00 % |
| Wing area as drawn, m2 | 0.2262 | 0.2262 | 0.00 % |
| Vs / 1.3 Vs, m/s | 13.81 / 17.95 | 13.81 / 17.95 | -0.02 / 0.00 % |
| CLmax needed | 0.746 | 0.7458 | -0.02 % |
| 1.3 Vs at mass +3 % | 18.22 | 18.22 | -0.01 % |
| Cruise time needed, s | 201.6 | 201.6 | -0.01 % |
| Hover budget, s | 141.7 | 141.7 | -0.02 % |
| Cruise power at 1.37 kg, W | 179.9 | 179.9 | 0.00 % |
| Cruise time available, s | 231.6 | 232.6 | +0.42 % |
| T/W fresh / sagged | 2.274 / 2.008 | 2.272 / 2.008 | -0.08 / -0.03 % |
| Flying mass limit, script / static cap, kg | 2.163 / 1.971 | 2.162 / 1.970 | -0.05 / -0.07 % |
| Flying CG, mm | 27.53 | 27.53 | 0.00 % |
| Static margin at the flying CG, % | 7.5 | 7.50 | -0.03 % |
| Static margin in CL-A-SM, % | 9.362 | 9.362 (at the wrong CG, E1-6) | 0.00 % |
| Hard aft limit, mm | 30.75 | 30.75 | 0.00 % |
| Full-thrust rpm on the sagged pack | 10,343 | 10,209 | **-1.29 %** (E1-8) |
| Cn_beta | 0.1876 | 0.1765 | **-5.9 %** (E1-11) |
| Elevon pitch moment slope, per rad | 0.248 | 0.643 | **+159 %** (E1-3) |
| Elevon roll moment slope, per rad | 0.0668 | 0.254 | **+280 %** (E1-3) |
| Cruise drag at 18 m/s, N | 2.4 | 4.8 to 9.1, middle 7.1 | **about +200 %** (E1-1) |

Gain margin 2.119: output read (`mechanism/out/D286_sims/t152_rollgain_d286_stdout.txt`, s 0.95 row, roll 2.1188), not recomputed. SITL peaks (pitch use 0.50, elevon 18.8 deg, roll 61.8 deg/s): read in `D286_sims/`, not recomputed.

## 2. Findings

### E1-1  Cruise drag leaves out most of the bare tubes and boxes; cruise time probably fails
- **Severity:** BLOCKER. **Status:** NEW.
- **Evidence:** the claim uses CD0 0.0356, which is a drag area of 0.0081 m2 (`proofs/gen_params_a.py`, `_polar_power_w`). It comes from `redesign/qp/sizing_A/sizing_a.py` l.32: motors, plus "mounts_struts 0.004" (0.0009 m2) and "gear_misc 0.002". `redesign/review/QP-1/SIZING-A.md` l.39 labels it all EST. I measured frontal areas outside the wing outline in the exported model (`frontal_area.txt`) and applied drag coefficients of my own choosing (EST, `dragitems.json`):

| Item | Frontal area, m2 | Cd low / middle / high | Drag area, middle, m2 |
|---|---|---|---|
| Arm tubes, 10 mm, bare | 0.0092 | 0.9 / 1.1 / 1.2 | 0.0101 |
| Fins (16 mm tube behind a 3 mm plate) | 0.0117 | 0.3 / 0.7 / 1.0 | 0.0082 |
| Pack, tray, avionics | 0.0063 | 0.5 / 0.8 / 1.05 | 0.0051 |
| Wing section (on wing area 0.2262) | - | 0.0097 / 0.011 / 0.014 | 0.0025 |
| Cups | 0.0028 | 0.4 / 0.8 / 1.0 | 0.0022 |
| Motors and mounts | 0.0039 | 0.3 / 0.5 / 0.8 | 0.0020 |
| Struts, feet, hub, harness | 0.0052 | mixed | 0.0022 |
| **Total** | | **0.0202 / 0.0323 / 0.0421** | **0.0323** |

  The arm tubes alone exceed the whole repo figure, even at the low coefficient (0.0083 m2).

| Case at 1.979 kg, 18 m/s | Drag, N | Cruise power, W | Time available, s (201.6 needed) |
|---|---|---|---|
| Repo claim | 2.4 | 223 | 231.6 |
| Low drag | 4.8 | 227 | 228 |
| Middle | 7.1 | 295 | **176** |
| High | 9.1 | 353 | **147** |

  The low case still passes because the claim uses a pessimistic drive efficiency (0.26 x 0.76 = 0.20). Through the APC table the repo's own drag needs only 162 W. The two errors partly cancel.
- **Also affected:** level speed at the throttle ceiling (E1-7), climb, the transition, and every SITL run (`sitl/a_aero.py` l.23 uses 1.87 N at 17 m/s).
- **Cause:** the sizing allowance dates from before the arms, fins and tray were drawn, and was never rebuilt from the CAD.
- **Fix:**
  1. In `gen_params_a.py`, replace `cd0=0.0356` with a drag build-up by part (area from the CAD, Cd with a source, low / middle / high). Replace the 0.26 x 0.76 efficiency with the APC table at the cruise point.
  2. Set `CD0` in `sitl/a_aero.py` l.23 to the same value. Re-run `run_all.py`, `tools/sensitivity_a.py` and the SITL transition, Z5, RQ4 and roll sets.
  3. Reduce the drag. Options, middle case (`options.txt`; mass and faired Cd are EST; the second time also uses the lower hover thrust of E1-2):

| Option | Added mass | Time available, s | Cost and side effect |
|---|---|---|---|
| Re-derive the cruise need (fewer laps, shorter legs) | 0 g | need falls to the available time | $0; Dillon decides |
| Foam tail fillet behind each fin tube | about 6 g | 195 / 173 | $0 (foam in BOM); no stability cost |
| Foam fairings on the arms | about 8 g | 203 / 181 | $0; neutral point moves about 6 mm (20 mm chord) to 9 mm (30 mm chord) forward, static margin 7.5 % falls to 5.0 or 3.8 % |
| Both | about 14 g | 228 / 202 | as above |
| Both, plus a nose cover on the pack and avionics | about 24 g | 242 / 214 | cooling and access to check |
| Larger pack, no fairings | not sized | needs about 3.0 / 3.15 Ah | changes the order; moves CG |

  I would take the fin fillets now, size a short arm fairing together with a new pack position, and hold the pack choice until the rebuilt drag figure exists.
- **Pass check:** CL-A-CRUISE-AVAIL at or above need at mass +3 % with the middle drag; CL-A-SM at or above 5 % with the new neutral point.
- **Owner:** DBF-Combined source; Dillon if the need or pack changes. The first level flight closes it (throttle and power at 18 m/s, TP-11 / TP-19 logs).
- **Confidence:** areas measured from the exported model of 2026-12-16. The coefficients are my textbook-range estimates, with no source opened. Shielding between parts and the propeller wash are not modelled, so the size is uncertain by about 40 %. That the repo figure is too low is not in doubt.

### E1-2  Hover thrust assumption (0.93 of the APC table) is higher than published measurements
- **Severity:** BLOCKER. **Status:** KNOWN OPEN as TP-1 for the full-throttle figure; the measurements and the hover-point gap are NEW.
- **Evidence:** `params-A.json` l.540, derate 0.93 EST, applied at every rpm.

| Source | Propeller | Thrust / APC table |
|---|---|---|
| Univ. of Alabama Huntsville test, 2016 (https://d3if9wubzr0anm.cloudfront.net/manuals/MASMR08X45SG2-3.pdf, read 2026-12-22) | APC 9x4.5MR, the exact propeller | 0.85 to 0.87 at 6,030 to 7,990 rpm; 0.89 to 0.90 above |
| UIUC database, static test (file `src/apce_9x4.5_static_rd0995.txt`, read 2026-12-22) | APC 9x4.5E, same size, other blade | 0.90 to 0.92 at 5,450 to 6,922 rpm |
| SunnySky motor table (via `mechanism/out/T083_report.md` l.36; page refused my reads) | "APC9045" | 0.89 at equal rpm in my model; T083 states 0.80 to 0.88 |

  Hover is at about 7,240 rpm. Effect with the repo's own drag:

| Hover / full-throttle factor | Cruise time | Same, mass +3 % | Flying mass limit |
|---|---|---|---|
| 0.93 / 0.93 (repo) | +15.4 % | +8.1 % | 2.162 kg |
| 0.92 / 0.92 (UIUC level) | +13.8 % | +6.5 % | 2.139 kg |
| 0.855 / 0.89 (Alabama) | +2.7 % | **-4.9 %** | 2.069 kg |
| 0.82 / 0.88 (motor maker, middle) | **-4.3 %** | **-12.0 %** | 2.046 kg |

- **Cause:** 0.93 was never checked against published tests, and TP-1 only judges full throttle.
- **Fix:**
  1. Order one motor, one propeller set and the stand parts first. Run TP-1 before buying the other motors, the ESC and the packs. This adds a second shipping charge and delays the rest; the coordinator must weigh that against the 2027-01-29 go / no-go. If the order cannot be split, Dillon should accept the risk in writing.
  2. Until then use 0.855 for hover and 0.89 for full throttle in `gen_params_a.py` (two parameters instead of one). Update `_hover` and the T/W calculations in `proofs/claims_a1_flight.py`; re-run `run_all.py` and the sensitivity.
  3. Add the hover pass line of E1-8 to TP-1.
- **If TP-1 fails:** first cut hover time or laps ($0); then more pack; then a larger propeller, which needs a new clearance check.
- **Owner:** DBF-Combined source; Dillon for the split order; TP-1.
- **Confidence:** Alabama values are read off a chart (about +-10 gf) at density 1.166. That report's torque data for another propeller is physically impossible, so I used only its thrust.

### E1-3  The SITL elevon model is 2.6 times too weak in pitch and 3.8 times too weak in roll
- **Severity:** MAJOR. **Status:** NEW.
- **Evidence:** `sitl/a_aero.py` l.44-51. `EL_S` already holds only the flap chord (25 %), and is then multiplied by the flap effectiveness 0.5, which already accounts for the chord. The chord is discounted twice. My vortex-lattice model gives lift slope 1.67 per rad against 0.326, pitch moment about the CG 0.643 against 0.248, and roll moment 0.254 against 0.0668 (`vlm_elevon.txt`). A real hinge loses about 25 % of that (EST).
- **Why it matters:** pitch use and gust elevon are pessimistic, which is safe. But the fixed-wing roll and pitch loops were judged on a weak elevon. The real loop gain may be about 3 times higher in roll, so an oscillation in forward flight could be missed. `A.param` sets no `RLL_RATE_*` or `PTCH_RATE_*` gains, so the firmware defaults fly.
- **Fix:** in `a_aero.py` compute `CLD = CLA * EL_TAU * (2 * (EL_Y1 - EL_Y0) * C_W / S_W)`. Apply the elevon force at the quarter chord, plus a separate moment of -0.31 per rad about it (0.413 x 0.75) for trailing edge down. Re-run the transition, Z5, RQ4, NP 43 and roll sets, plus a run at slope +25 %. If the roll loop oscillates, set lower `RLL_RATE_*` gains for the first flight. **Pass check:** pitch use at or below 0.60, elevon below 20 deg, no growing roll or pitch oscillation.
- **Owner:** DBF-Combined source; first-flight logs.
- **Confidence:** two mesh sizes agree within 3 %; NeuralFoil flap results have the same order. Not checked in SITL.

### E1-4  Wing-section pitching moment has the wrong sign in the plant
- **Severity:** MAJOR. **Status:** KNOWN OPEN in part (D-253 noted XFOIL -0.003 and kept +0.008).
- **Evidence:** `sitl/a_aero.py` l.31 `CM0 = 0.008`. NeuralFoil gives about -0.004 to -0.010 at the cruise lift, and the UIUC file for the S5010 lists -0.0070 (possibly a nominal value).

| Cm0 | Cruise trim, repo elevon model | Cruise trim, corrected elevon |
|---|---|---|
| +0.008 | 6.4 deg up | 4.6 deg |
| -0.007 | **10.3 deg** (above the 9 deg pitch-use line) | 7.4 deg |

  With the elevon model as it is, this alone would fail the pitch-use limit. With E1-3 fixed the two errors roughly cancel.
- **Fix:** fix together with E1-3. Set `CM0 = -0.007`, and run +0.008 as the other end of the range. Correct the source note.
- **Owner:** DBF-Combined source; TP-11 / TP-19 cruise trim log.
- **Confidence:** two sources agree on the sign; neither is a confirmed wind-tunnel moment.

### E1-5  No CG is calculated for the 1.979 kg aircraft; it could pass the aft limit
- **Severity:** MAJOR. **Status:** NEW (the balance check is known, T-A-CG-BREADBOARD).
- **Evidence:** `proofs/claims_a1_flight.py` l.117-122 gives 27.53 mm by dividing by the basic mass, 1,714 g. The other 264.6 g has no position. My cases (`cg_growth.txt`):

| Where the extra mass goes | Flying CG, mm | Static margin |
|---|---|---|
| All parts in proportion | 26.92 | 7.7 % |
| All but the pack | 28.39 | 7.1 % |
| Only parts with estimated mass | **32.80** | 5.3 % |
| Only the made wing, fin and foot parts | **43.79** | 0.9 % |

  The hard limit is 30.75 mm. It is passed if the extra mass sits further aft than 51.6 mm on average. That is plausible: resin, filler and paint go on the wing and fins.
- **Mitigation that exists:** the pack can move forward. The "estimated parts" case needs 39 mm to get back to 27.53 mm, but the tray gives 29 mm and the forward stop has its own limits.
- **Fix:** add a calculation that places the growth by part group, and a claim "flying CG between 26 and 30.75 mm for each case". Add a weigh-and-balance gate to `BUILD-GUIDE-A.md` after the wing skin and after the fins, with a mass budget for each. Replace "pack against the 29 mm aft stop" in `TEST-PLAN-O4B.md` with "pack where the balance reads 27.5 mm".
- **Owner:** DBF-Combined source; bench balance.
- **Confidence:** arithmetic from the D-286 part table; the distribution of growth is unknown.

### E1-6  The static-margin claim uses a CG that is not flown
- **Severity:** MAJOR. **Status:** NEW.
- **Evidence:** CL-A-SM (`claims_a1_flight.py` l.125-141) uses 22.96 mm, the pack-forward CG, and reports 9.36 %. The aircraft flies at 27.53 mm, where it is 7.50 %, or 6.3 % at the forward end of the neutral-point band (43.0 mm). `TEST-PLAN-O4B.md` says the forward position is not a flight configuration.
- **Fix:** feed CL-A-SM from `CL-A-CG-TRIM-AFT`, and add a second value at 43.0 mm. It still passes the 5 % floor. Re-run `run_all.py`; expect 7.50 % and 6.3 %.
- **Owner:** DBF-Combined source. **Confidence:** recomputed.

### E1-7  Top speed at the throttle ceiling was worked out for the old motor
- **Severity:** MAJOR. **Status:** NEW.
- **Evidence:** `A.param` l.89-96 sets THR_MAX 68 so that level speed is 18.8 m/s and 1.25 times that stays under VD 24 (19.2 m/s maximum). Those speeds are for the MN2212 KV780. With the X2216 KV880 at the same 11.42 V I get 21.9 m/s with the repo drag, 20.2 at low drag and 18.9 at middle drag.
- **Cause:** not redone at D-227. The Z5 sim case even ran at THR_MAX 80 (`D286_sims/run_d286.sh` l.18).
- **Fix:** after E1-1, recompute level speed over pack voltage and set THR_MAX so it is at most 19.2 m/s. With the repo drag that is about 60. Do not lower it before the drag is settled: at middle drag 68 only just holds 18 m/s. Correct the comment. Keep AIRSPEED_MAX 20 and put "never exceed 24 m/s" on the flight card.
- **Owner:** DBF-Combined source; first cruise log. **Confidence:** own prop and motor model at derate 0.93.

### E1-8  TP-1 pass lines are for an older aircraft, and hover is not judged
- **Severity:** MAJOR. **Status:** KNOWN OPEN (TP-1), stale values NEW.
- **Evidence:** `TEST-PLAN-O4B.md` l.12 and the TP-1 re-spec (about l.240-251) use 1.913 kg, 204.6 s and derate 0.889. The rpm row 10,343 uses winding resistance 0.089 ohm; the claims now use 0.106, which gives 10,209.
- **Fix:** replace the lines with (`tp1_lines.txt`):

| Line | At 1.979 kg | At mass +3 % |
|---|---|---|
| Full thrust, 14.92 V rest, all-four condition, about 10,209 rpm, table 1,151 gf at density 1.225 | derate >= 0.851 (980 gf) | >= 0.877 (1,009 gf) |
| **New:** hold hover thrust | 533 gf | 549 gf |
| **New:** electrical power per motor at that thrust (repo cruise power) | <= 82.3 W | <= 80.2 W |

  Correct thrust for the day's air density. Recompute the power line once E1-1 changes the cruise power. Use the +3 % column as the go line. Note that a pass leaves no spare for higher drag.
- **Owner:** DBF-Combined source; TP-1. **Confidence:** recomputed with my model.

### E1-9  Stored simulation values in the claims are older than the current simulations
- **Severity:** MINOR. **Status:** NEW.
- **Evidence:** `params-A.json` l.1273 landing stroke 20.35 mm (source D279) against 20.52 in `D286_sims/REPORT.md` and README l.25; l.848 lean 28.6 deg against 28.5; roll 61.6 deg/s against 61.8. CHAIN.md therefore prints values that differ from README.md and CLAUDE.md.
- **Fix:** in `gen_params_a.py` set 20.52, 28.5 and 61.8, point the sources to D286_sims, and re-run `run_all.py`. Better, take them from the re-run after E1-1 and E1-3.
- **Owner:** DBF-Combined source. **Confidence:** both files read.

### E1-10  The repo says no measured CLmax exists for the S5010; one does
- **Severity:** MINOR. **Status:** KNOWN OPEN (TP-11, D-281); the data is NEW.
- **Evidence:** `aero_s5010.py` l.5 and ASM-A-CLMAX (`proofs/claims_a0_base.py` l.82-83). UIUC wind-tunnel tests give section CLmax 1.137 at Re 201,500 and 1.165 at 302,300 (https://m-selig.ae.illinois.edu/pd/pub/lsat/vol2/, read 2026-12-22). Stall is at about Re 225,000. My trimmed-wing estimate is CLmax 0.86 to 0.91, so 1.3 Vs is 16.3 to 16.8 m/s.
- **Fix:** cite the data and give ASM-A-CLMAX a range of 0.75 to 0.91. Keep 0.75 in the claim until TP-11.
- **Owner:** DBF-Combined source; TP-11. **Confidence:** section data measured; the step to the wing is my estimate, and a rough hand-laid skin lowers it.

### E1-11  Yaw-stability script uses an old propeller position and an unscaled inertia
- **Severity:** MINOR. **Status:** NEW.
- **Evidence:** `sitl/latdir_a.py` l.53 uses hub x -0.075 m; the CAD value is -0.1234 (`sitl/cad_mass.json`). Cn_beta becomes about 0.1765 instead of 0.1876 (limit 0.03, still far clear). l.21-22 use the inertia of the basic mass.
- **Fix:** `XP = -cad["prop_hub_x_aft_of_LE_m"] + CG`; multiply IXX and IZZ by M / basic mass; re-run and update `sim.cn_beta`. **Owner:** DBF-Combined source. **Confidence:** hand calculation; script not re-run.

### E1-12  The plant and the claims use different constants
- **Severity:** MINOR. **Status:** KNOWN OPEN in part (T143-T145 review, m2 and m8).
- **Evidence:** air density 1.225 in `a_aero.py` l.7 and `a_plant.py` l.10, 1.20 in the claims; X2216 resistance 0.089 ohm in `a_aero.py` l.137, 0.106 in `prop_a.py` l.11; the default motor is still the MN2212 unless `A_MOTOR=x2216` is set.
- **Fix:** read density, resistance and drag from `params-A.json` in the plant and make X2216 the default. This removes three typed copies. **Owner:** DBF-Combined source. **Confidence:** files read.

### E1-13  APC table is said to end at 12,000 rpm; it does not
- **Severity:** MINOR. **Status:** NEW.
- **Evidence:** `prop_a.py` l.18 and the `apc_table` note. The vendor file goes on to at least 15,000 rpm (13,000: 18.507 N, 339.8 W). The rows the repo uses match the vendor file.
- **Fix:** add the 13,000 row and correct the note. No claim should change (peak is 11,520 rpm). **Owner:** DBF-Combined source.

### E1-14  Old numbers left in current documents
- **Severity:** MINOR. **Status:** NEW. See section 5 for the list and the replacement values.
- **Fix:** apply that list, then grep for 1.9625, 1.915, 17.88 and 208.6. **Owner:** DBF-Combined source.

### E1-15  Mission script no longer reproduces the mission document
- **Severity:** MINOR. **Status:** NEW.
- **Evidence:** `mission_gate_a.py` l.21 uses 17 m/s, l.66 hover 180 s, l.67 cruise 161 W and an overrun of 0.032 x 1,500 g. MISSION.md tells the reader to reproduce with it.
- **Fix:** delete the mission part of the script and point MISSION.md to `proofs/run_all.py`. **Owner:** DBF-Combined source.

### E1-16  Flying without the spin-cap script is not allowed by the numbers
- **Severity:** NOTE. **Status:** KNOWN OPEN (README l.17).
- **Evidence:** static cap limit 1.971 kg against 1.979 kg predicted. With the Alabama thrust figure the shortfall grows.
- **Fix:** make "script loaded, cap logged" a no-fly item on the pre-flight card. **Owner:** flight card.

### E1-17  Cruise power scaling is a fit, not a formula
- **Severity:** NOTE. **Status:** NEW.
- **Evidence:** the exponent 0.58 gives 222.7 W at 1.979 kg; the polar itself gives 220.4 W (1 %). **Fix:** use the polar directly when E1-1 is done; three parameters can then go.

## 3. Estimated inputs that flight claims rest on

| Input | Value | Drives | Sensitivity | Closed by | Can it be firmed up now? |
|---|---|---|---|---|---|
| Parasite drag CD0 | 0.0356 | Cruise time, top speed, SITL | middle case takes cruise time from 232 to 176 s | first level flight | **Yes**, CAD build-up (E1-1) |
| Cruise drive efficiency | 0.198 | Cruise time | repo drag needs 162 W through the APC table, 223 W claimed | first level flight | Yes, APC and UIUC tables |
| Thrust derate | 0.93 | T/W, mass limit, hover, cruise time | cruise fails from -9.2 %; mass limit at about 0.851 | TP-1 | **Yes**, 0.855 hover / 0.89 full (E1-2) |
| CLmax | 0.75 | Stall | fails below 0.746 | TP-11 | **Yes**, 0.86 to 0.91 likely (E1-10) |
| Mass growth 1.1174, overrun 3.2 % | 265 g | All | stall fails from mass +1 %; cruise from growth +6.2 % | W-1, build weighing | Partly: weigh parts on arrival |
| Position of the growth mass | none | CG, static margin | limit passed beyond 51.6 mm | balance | Range only (E1-5) |
| Neutral point | 45.9 mm (43.0 to 49.7) | Static margin, pitch use | 1 mm = 0.41 % | first cruise flights, D-267 | No; arm fairings would move it |
| Cm0 | +0.008 | Elevon trim | -0.015 adds 2.8 to 3.9 deg | cruise trim log | **Yes**, sign (E1-4) |
| Elevon effectiveness | 0.248 per rad | SITL control | real value about 2 to 2.6 times higher | first-flight logs | **Yes** (E1-3) |
| Pack resistance | 30 mohm | Sagged T/W | not swept by me | TP-1 / TP-2 | No, needs the pack |
| Usable energy | 0.9 x 0.8 of 2.8 Ah | Cruise time | about 1 % capacity = 2.3 s | capacity test | No |
| Hover power margin | 1.1 | Cruise time | hover is 313 W | hover log | No |
| Download on the wing | 3 % | T/W, hover | not swept | tether hover | No |
| Transition and climb energy | 1.56 and 0.29 Wh at 1.37 kg | Cruise time | 0.62 Wh = 10 s | flight log | Partly, from the SITL battery log |
| Hold at 50 m | 15 s | Cruise time | 1.41 s of cruise per second | TP-19 | No |
| Propeller side force kp | 0.3 | Cn_beta | even 0.6 leaves about 0.14 | none needed | - |
| Pad stiffness and damping | EST | Gain margin | see T-145D | TP-10b 7b | No |

**What is independently checked:** wing lift slope (two methods), neutral point (repo VLM; mine gives 56.8 mm on the plain rectangle, against 56.8 in D-280), section data (UIUC), propeller static thrust (three sources, all below the assumption).
**What rests on one unchecked model:** transition through stall, elevons in separated flow, hover wind lean (flat-plate drag, no arm or fin-tube drag in the plant), gain margin, download.

## 4. Thin margins

| Claim | Margin | My view | Most useful step |
|---|---|---|---|
| Stall 17.95 vs 18 m/s | +0.28 % | Safe enough to build. Measured section data puts the real value near 16.3 to 16.8 m/s | Remove nothing, buy nothing; TP-11 |
| Gain margin 2.119 vs 2.0 | +6 % | Acceptable; the limit already holds a factor of 2. Not robust until the pads are measured | TP-10b 7b. If low, cut the roll gains a further 3 % (2.188 at x0.92; roll time must stay under 1.7 s) |
| Cruise, mass +3 % and thrust -3 % | +2.9 % | **Not robust.** Real drag or real thrust alone can use it up | E1-1 and E1-2, in the order: shorten the mission, fair the fins and arms, then a larger pack |
| Motor rpm 11,520 vs 11,667 | +1.2 % | Acceptable; the script limits it | TP-1 fresh-pack rpm |

Purchase flags: pack capacity and propeller / motor (E1-1, E1-2). Servos and wing size: no change needed from this lane.

## 5. Consistency and carry-through

| Quantity | Current | Old value found at |
|---|---|---|
| Cruise available | 231.6 s | `MISSION.md` l.2: 208.6 s |
| Mass, Vs, 1.3 Vs | 1.9788 kg, 13.81, 17.95 | `A.param` l.186: 1.9625, 13.75, 17.88; l.8 and l.192-194: 1.915 kg |
| Hover budget | 141.7 s | `A.param` l.273: 180 s, 1.396 kg |
| CG used for INS_POS1 | 27.53 mm | `A.param`: set for 22.05 mm (reset is already planned, `TEST-PLAN-O4B.md` l.258) |
| Stall requirement A-P6 | 18 m/s cruise | `REQUIREMENTS-A.md` l.38: "17 m/s", and l.128 of `claims_a0_base.py` |
| A-P4 limits | 30.35 / 30.75 mm | `REQUIREMENTS-A.md` l.28: older band kept in the row text |
| TP-1 lines | E1-8 | `TEST-PLAN-O4B.md` l.12, l.240-251 |
| Landing stroke, lean, roll rate | 20.52, 28.5, 61.8 | `params-A.json` (E1-9) |
| Vibration sweep mass | 1.9788 kg | stored results at 1.9625 kg (CLAUDE.md says so; lane S1 owns it) |

Carried through correctly: D-277 script (15.64 V, 0.90 floor), D-278 / D-279 wing area in the plant, D-280 neutral point in the plant and claims, D-282 roll gains in `A.param` l.123-125, D-286 mass and the 27.53 mm CG in the D286 runs (plant read-back 1.9788 kg, Ixx 0.10687), D-288 hold in TP-19 and TP-20. D-283 to D-285 and D-287 (fluid and prices) have no flight-physics input. **D-227 (motor change) was not carried into the THR_MAX basis (E1-7).**

## 6. Checked and found sound

- Mass, stall, cruise need, hover budget, T/W, mass limit and CG arithmetic.
- The D-280 neutral-point limits (43.0 mm and 30.75 mm) follow from its own formula.
- APC static rows match the vendor file.
- Pack current with four motors at full power: about 60 A, 22 C on 2.8 Ah, under the 72 A limit.
- Pack resistance loss is handled slightly on the safe side (motor current, not battery current).
- The SITL runs used the right mass, CG, motor, neutral point and gains.
- At neutral point 43.0 mm the transition run passes (pitch use 0.40, `side_by_side_d286.md` l.89).
- Bank of 30 deg at 18 m/s keeps 1.21 times the stall speed.

## 7. Scores against the named criteria (REQUIREMENTS-A.md rows)

| Criterion | Score | Reason |
|---|---|---|
| A-D2 mission time | **FAIL** | Claim passes only on drag and thrust inputs that published data and the CAD contradict (E1-1, E1-2) |
| A-P3 transition window | PASS, thin | 2.046 kg or more against 1.979 with measured full-throttle thrust; drag not included |
| A-P4 CG and static margin | **FAIL** | Claim uses a CG that is not flown; growth mass has no position (E1-5, E1-6) |
| A-P6 stall | PASS | 17.95 vs 18 m/s; measured section data supports more |
| A-P13 speed limit VD 24 | **FAIL** | Throttle-ceiling speed not redone for the fitted motor (E1-7) |
| A-P15 yaw stability | PASS | 0.1765 vs 0.03 after correction |
| A-P16 motor and ESC current | PASS | 18.66 A and 25.64 vs 35 A in the chain; not remeasured |
| Every number cites a source (CLAUDE.md) | **FAIL** | CD0 parts and the 0.93 derate have none |

**Process:** `plans/agent-log.jsonl` does not exist in this repo, so agents, models and steps cannot be scored (known, D-278 to D-280 review, M2). `standards/` does not exist either; `LOCAL.md` l.24 maps it to REQUIREMENTS-A.md, used above. This lane launched no agents.

**Non-blocking suggestions:** let the plant read its constants from `params-A.json` (E1-12); drop the mission part of `mission_gate_a.py` (E1-15); drop the cruise-power exponent (E1-17); move superseded text in REQUIREMENTS-A.md and MISSION.md to a history file.

## 8. Not covered

- No SITL, landing, FE or vibration run; the effect of E1-1, E1-3 and E1-4 on the transition is not simulated.
- Gain margin, dutch roll and hover wind lean were read, not recomputed.
- Propeller wash over the wing and elevons, and arm drag in hover wind, have no number.
- SunnySky's page could not be read (HTTP 429); its figures come from the repo record.
- Drag coefficients in E1-1 are my estimates; no CFD or tunnel data was used.
- MASS-GATE.md was read only in part. Flutter, structures, cost and wiring belong to other lanes.
