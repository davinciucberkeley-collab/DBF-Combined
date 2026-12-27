# Audit decisions D1 to D16: what was done (T-330, 2026-12-24 and 25)

`A/` = `redesign/qp/A/`. EST = estimate. Decisions: `docs/spec-amendments.md` AM-458 to AM-461. Questions: `docs/audits/2026-12-22-preorder-audit.md` section 2. Design records: D-290 to D-312 in `redesign/params/CHANGE-LOG.md`. **Nothing is ordered or pushed; committed locally on 26 December (AM-462).**

## In short

- **Proof chain:** 4 of 134 claims fail at the audited drag (`A/proofs/out/CHAIN.md`). All four are flights of the last round, named below:
  - farthest point 225.7 m against 215 (CL-A-FENCE): two break-offs after 10 s straight ahead;
  - median speed in the turns 1.195 against 1.21 x stall (CL-A-TURN-MEDIAN): 9 flights;
  - one motor over 0.85 for 0.65 s against 0.5 (CL-A-WIND-OUTPUT): the same two break-offs, and three flights with a low battery or several faults;
  - one motor at full for 0.20 s against 0 (CL-A-WIND-CAP): four flights with a sensor 30 % low, one of the break-offs, one with several faults.
- **Parts list:** $1,999.54 of $2,000, everything new, nothing borrowed. **The $0.46 is not a reserve:** 33 of the 81 lines ($340.92) have no confirmed price yet. If those rise by 30 % the total is $2,124.70 (`A/bom_a.py`, G7). The hand read of the prices comes before the order.
- **3-D checks on the final files:** all three pass on the final CAD (25 December, 01:32 to 03:03; the build order once more at 16:21, after the last change of the step texts). Overlaps: 754 bodies in 138 parts, 3 elevon poses, 0 over 0.05 mm, 0 loose wire ends. Build order: 78 steps, 0 blocked. Exported model: 138 parts, largest contact 0.045 mm (lead strip in the elevon, limit 0.05), 0 loose wire ends.
- **Flights:** 786 simulated flights inside the flight card: 734 keep every line, 52 miss one or more. 26 of the 52 have an airspeed sensor that reads 20 % low or worse, or is dead. The other 26: 9 in the turn margin by 1.3 % at most, 3 where the script refused on purpose, 3 landings by hand without GPS, 3 break-offs in the same moment as the switch, 3 false misses of the judge, 2 break-offs after 10 s straight ahead, 2 by 0.05 s of motor time, 1 by 0.65 m of height. Each is named with its cause under "Every miss, one by one".
- **Twelve real faults were found and cured in the simulation only:** the low-battery failsafe crashed; the autopilot pushed the aircraft over after a landing in wind; the nose swung far past vertical in the change back to hover; the pitch gain margin was 1.86, under the 2.0 limit; an airspeed tube that reads 10 % low flew the aircraft into the ground; a fence breach in a hover started a new forward transition and ended 450 to 490 m away; the wind at 50 m is 1.77 times the wind you measure at 2 m, and no earlier flight had flown that; a hand on the throttle stick cannot hold the thrust that the change to forward flight needs, so a script flies it now; a radio lost in that change sent the hand-flown aircraft into a dive from 65 m to under 37 m; a lost GPS made the autopilot follow a guessed position, and 7 of 8 such flights were lost, 6 of them crashed 715 to 1,510 m from home; a break-off right after the change to forward flight ran one motor at full; the lever "home" in a landing that began by itself started forward flight again on a low battery. Several cures sit in a script that has not run on hardware.
- **Wind limits, read by hand at 2 m, mean of 60 s:** 2.0 m/s for a flight with a transition, 2.5 m/s for a hover-only flight. Both were 4 (D-300, D-301).
- **The old mass limit, 2.163 kg, was wrong on a used pack.** The new limit is 2.02 kg, with the change to forward flight on a fresh pack only (D-297). The predicted aircraft has 1.981 kg.
- **Two risks have no full cure:** a landing by hand after a lost GPS can fall over (none of 64 simulated landings with the final procedure, but about 1 in 16 cannot be excluded), and GPS and radio lost together leave an aircraft that nobody can bring home.
- **Most margins that matter are thin and rest on estimates.** See "Every margin under 10 %".

## Decisions

| Id | Dillon's answer | State | What was done | Evidence |
|---|---|---|---|---|
| D1 | b: keep the aircraft, derive a mission it can fly | done on paper; TP-1 and the first cruise measure it | Audited drag area 0.0336 m2 (0.0239 to 0.0419). Cruise needed 132.3 s, available 170.8 s, 139.1 s at high drag with 3 % more mass. **Not safe yet:** with the hover power measured by the University of Alabama on this propeller (87 W a motor, the model says 75) it is 140 s at middle drag (+6 %) and 120 s at high drag (9 % short). TP-1 measures it: up to 79 W passes, 79 to 90 W only with the middle drag | D-290, `A/MISSION.md` |
| D2 | recommended: bench set first | done; waits for Dillon's go | First order $699.76 (`A/ORDER-TP1.csv`), main order $995.50 held until TP-1 has passed | D-291 |
| D3 | nothing borrowed; revise the design if over budget | done | Every missing line is priced; swaps bring the total under $2,000 with $0.46 left | D-291, `A/BOM-A.csv` |
| D4 | keep the flight pack, list others | done; waits for the restock | Pack kept. If it is not back by 8 Jan, one other pack for TP-1 only | `knowledge/2026-12-24-pack-and-fluid-alternatives.md` |
| D5 | same radio and price: take the one in stock | done | Charcoal, in stock at MotionRC, $76.99 | `A/BOM-A.csv` V01 |
| D6 | keep the fluid, list others | done; waits for the restock | Two fluids of the same viscosity named | same knowledge file |
| D7 | standard sedan | done, EST; a cardboard box in the real car decides | Fits Camry, Accord, Altima and Civic with a 5 % allowance on the lid opening. Sentra and Elantra fit only without it. The Corolla is 0.4 in too narrow | `knowledge/2026-12-24-sedan-trunk-and-faa.md`, CL-A-SEDAN-FIT |
| D8 | recommended: start at 35 m, 120 m leg | done, leg changed | Start at 35 m as decided. The lap keeps its length (620 m, 33.5 s) but is flown with 75 m legs and 25 deg of bank instead of 120 m and 30 deg, because 30 deg left too little margin to the stall in gusts. You may veto it | D-290, D-300 |
| D9 | run what is needed | done, except the film's flights | Flights, landings, hover, vibration and gain margin, flutter, bridge torsion on the settled aircraft | "Simulation results" |
| D10 | not mentioned; hangar target as taken | with the hangar session | | AM-456 |
| D11 | confirmed | done | Sockets on the packs, pins on the aircraft | |
| D12 | not started | open, owner Dillon | Registration, TRUST, Remote ID and field are on the flight card and in the schedule | `A/flight/FLIGHT-CARD-A.md` |
| D13 | assume Jacobs can | assumed; check from 19 Jan | Not stated on their pages: end mills, boring head, reamers, own PETG, cutting carbon, lay-up. The budget has no line for cutters | `knowledge/2026-12-24-jacobs-tools.md` |
| D14 | buy if possible | done | Third servo in the list; second line to release if prices rise | `A/BOM-A.csv` M01 |
| D15 | commit and push the audit files | done before this task | c6d692db, a165d1a7, 1f5dd3ea | AM-453 to AM-455 |
| D16 | 10 h per person and week, a minimum (AM-467) | **the plan needs more** | A flown morning costs 14.3 team hours, one lost to wind 4.5 (EST). Since AM-467 the 40 h are a minimum and not a cap. With 5 booked mornings a week the flights end 27 April (+3 d) and take 51 to 61 team hours a week; with 4: 11 May, 11 days late with one crash, 9 days early without. Question 6 below | `A/SCHEDULE-A.md`, "What a flight morning costs" |

## Simulation results

Aircraft: 1.981 kg, flying CG 27.06 mm, inertia from the CAD, neutral point 45.9 mm EST. **Wind:** the number is always the mean of 60 s, read by hand 2 m above the ground: 2.0 m/s for a flight with a transition, 2.5 m/s for a flight that stays in the hover. The wind grows with height (roughness 0.03 m, open grass, EST): x 1.38 at 10 m, 1.68 at 35 m, 1.77 at 50 m. Behind trees and houses it can be 2.6 to 3.0 times at 50 m; the flights do not cover that. The table gives the worst value over every flight inside the flight card. Raw table: `A/mechanism/out/T353_table/final_FN7b.md`. The round was flown on the final files: the drawn balance point (4.2 mm left, 7.0 mm back), the drawn thrust lines, the final script.

| Limit | Phase | Worst | Limit | Margin | Result | Worst flight | Flights over |
|---|---|---|---|---|---|---|---|
| pitch use | hover | 0.133 of 15 deg | at most 0.6 of 15 deg | 78 % | pass | `FN7_way_L_a90_s4` | 0 of 786 |
| pitch use | forward | 0.498 of 15 deg | at most 0.6 of 15 deg | 17 % | pass | `T430h_gcr2_down_a20` | 0 of 554 |
| pitch use | return | 0.573 of 15 deg | at most 0.6 of 15 deg | 4.4 % | thin | `T430h_b0_cg24.0_high_a350_s2` | 0 of 512 |
| elevon at the stop | hover | 0 s | at most 0 s | - | pass | `T430v_way_1_a90_s1` | 0 of 786 |
| elevon at the stop | forward | 0 s | at most 0 s | - | pass | `T430v_th_cg24_a20_s6` | 0 of 554 |
| elevon at the stop | return | 0 s | at most 0 s | - | pass | `T430v_th_cg24_a20_s6` | 0 of 512 |
| motor at 0.85 or more | hover | 0.35 s | at most 0.5 s | 30 % | pass | `FN7_way_1_a90_s4` | 0 of 786 |
| motor at 0.85 or more | forward | 0.5 s | at most 0.5 s | 0.0 % | thin | `T430h_sn30_high_w` | 0 of 554 |
| motor at 0.85 or more | return | 0.65 s | at most 0.5 s | -30 % | **FAIL** | `FN7_ab1_10_calm` | 5 of 540 |
| motor at full | hover | 0 s | at most 0 s | - | pass | `T430v_way_1_a90_s1` | 0 of 786 |
| motor at full | forward | 0.2 s | at most 0 s | - | **FAIL** | `T430v_sn30_high_w` | 4 of 554 |
| motor at full | return | 0.1 s | at most 0 s | - | **FAIL** | `FN7_ab2_10_calm` | 2 of 540 |
| motor winding current | hover | 13.4 A | at most 24.94 A | 46 % | pass | `FN7_way_2_a90_s4` | 0 of 786 |
| motor winding current | forward | 13.2 A | at most 24.94 A | 47 % | pass | `T430h_sn30_high_w` | 0 of 554 |
| motor winding current | return | 14.9 A | at most 24.94 A | 40 % | pass | `FN7_ab2_10_calm` | 0 of 512 |
| highest point | all | 78.2 m | at most 100 m | 22 % | pass | `T430h_b1.5_cg30.35_low_a350_s4` | 0 of 786 |
| farthest point | all | 226 m | at most 215 m | -5 % | **FAIL** | `FN7_ab2_10_calm` | 2 of 661 |
| farthest point, breach on purpose | all | 333.9 m | at most 350 m | 4.6 % | thin | `FN7_snx_rtl` | 0 of 110 |
| airspeed | hover | 7.83 m/s | at most 21.6 m/s | 64 % | pass | `FN7_hd10_a180_s2` | 0 of 786 |
| airspeed | forward | 21.5 m/s | at most 21.6 m/s | 0.5 % | thin | `T430v_sn30_low_w` | 0 of 554 |
| airspeed | return | 20.4 m/s | at most 21.6 m/s | 6 % | pass | `T430h_b2.5_cg24.0_low_a350_s4` | 0 of 538 |
| hover lean | hover | 37.8 deg | at most 40 deg | 6 % | pass | `FN7_way_L_a180_s3` | 0 of 786 |
| hover lean | return | 55.9 deg | at most 40 deg | -40 % | **FAIL** | `FN7_ab2_10_calm` | 2 of 538 |
| sink at touchdown | touchdown | 1.04 m/s | at most 1.2 m/s | 13 % | pass | `T430v_gps12_a270_s2` | 0 of 756 |
| side speed, belly to back | touchdown | 0.679 m/s | at most 0.5 m/s | -36 % | **FAIL** | `T430v_gps12_a90_s2` | 3 of 756 |
| side speed, along the span | touchdown | 0.624 m/s | at most 0.9 m/s | 31 % | pass | `T430h_ghd15_a180_s2` | 0 of 756 |
| fell over | touchdown | 0.04 deg | at most 45 deg | 100 % | pass | `FN7_calm_s24` | 0 of 756 |
| lean after contact | touchdown | 6.07 deg | at most 20.5 deg | 70 % | pass | `FN7_grip_calm_s2` | 0 of 756 |
| hand-over completed | forward | 0  | at least 1 | - | **FAIL** | `FN7_hv0.31` | 11 of 548 |
| landed | touchdown | 1  | at least 1 | - | pass | `FN7_2laps` | 0 of 756 |
| airspeed guard takes out a good sensor | forward | 0  | at most 0 | - | pass | `T430v_th_cg24_a20_s6` | 0 of 516 |
| climb in the transition | forward | 38.1 m | at most 60 m | 36 % | pass | `T430v_mix_low_1.44_a0` | 0 of 554 |
| time to 1.3 Vs | forward | not reached | at most 15 s | - | **FAIL** | `FN7_hv0.31` | 6 of 460 |
| stall margin in the turns, median | forward | 1.195 x stall at the flown bank | at least 1.21 x stall at the flown bank | -1.2 % | **FAIL** | `T430h_gcr2_turn_a20` | 9 of 442 |
| stall margin in the turns, lowest moment | forward | 1.132 x stall at the flown bank | at least 1.13 x stall at the flown bank | 0.2 % | thin | `FN7_sd_mf_cg24.0_a340_s5` | 0 of 442 |
| lowest height in forward flight | forward | 32 m | at least 15 m | 114 % | pass | `FN7_sn20_high` | 0 of 545 |
| angle of attack in forward flight | forward | 12.14 deg | at most 12.3 deg | 1.3 % | thin | `FN7_RQ4s2` | 0 of 534 |
| speed over stall speed after the switch to cruise | forward | 0.923 x stall in level flight | at least 1 x stall in level flight | -8 % | **FAIL** | `T430h_b0_cg24.0_high_a350_s2` | 3 of 537 |
| height lost after the switch to cruise | forward | 19 m | at most 10 m | -90 % | **FAIL** | `T430h_sn30_high` | 17 of 537 |
| height reached | hover | 1  | at least 1 | - | pass | `FN7_2laps` | 0 of 786 |
| a turn was flown | forward | 1  | at least 1 | - | pass | `FN7_2laps` | 0 of 195 |
| farthest point after a failsafe | all | 254 m | at most 350 m | 28 % | pass | `FN7_c_leg_a340_s4` | 0 of 241 |
| flies again after the landing | touchdown | 0.351 m | at most 1 m | 65 % | pass | `FN7_land0_s2` | 0 of 756 |
| 60 deg bank change | roll test | 1.05 s | at most 1.7 s | 38 % | pass | `FN7_roll100_high` | 0 of 3 |
| roll rate | roll test | 87.6 deg/s | at least 44.8 deg/s | 96 % | pass | `FN7_roll100_high` | 0 of 3 |
| dead airspeed sensor answered | forward | 1  | at least 1 | - | pass | `FN7_snoff0_high` | 0 of 14 |

**The line "motor winding current" proves nothing about the aircraft.** The motor model of the simulator reaches 17.4 A at most, on a full pack at full output; current peaks while a motor speeds up are not in it (T-420 V4). The thrust stand (TP-1) has to measure them.

**Assumed for every flight of the round:** wind read by hand at 2 m, 2.0 m/s for flights with a transition and 2.5 m/s for hover-only flights, growing with height (log profile, roughness 0.03 m, EST), with gusts of 0.26 x that wind (EST); the change to forward flight is flown by `entry.lua`, the pilot moves the switch and leaves the stick centred until the landing, so no stick timing enters the change itself; where the simulated pilot does act (break-off, a landing by hand without GPS), he acts at a fixed time and sees the drift exactly, which no person does (EST until the practice landings); pack at 15.65 V at rest for the change to forward flight and at 14.92 V from the change back on; warm motors, 3 % less thrust (EST); airspeed tube reads 2.7 % high after its calibration; cruise throttle from the first level flight (63, 67 or 70 % by drag); start 50 m downwind of home; the autopilot arms only on its main position estimator, as the real one does.

### Every miss, one by one

| Flight | Missed line | What happened | What follows |
|---|---|---|---|
| `FN7_RQ4`, `FN7_RQ4s2` | median speed in the turns 1.207 and 1.200 x stall speed, line 1.21 | Elevon test in the simulator: a roll reversal at 37.5 deg of bank with a gust at the same moment, bank limit raised to 45 deg for it | The real aircraft never flies it: no step of the test plan or the card asks for it, and `ROLL_LIMIT_DEG` 25 stops the stick at 25 deg (`docs/audits/2026-12-25-T424-roll-check.md`) |
| `FN7_hv0.31`, `FN7_hv0.31_w`, `T430v_hv0.31_turn` | "hand-over completed", "time to 1.3 Vs" | The stored hover throttle was set 10 % too low on purpose. `entry.lua` saw it ("NOT READY, hover throttle 0.33 not 0.29"), refused the change to forward flight, and the aircraft hovered and landed inside every line | This is what the script is for. It means that forward flight with a stored value 10 % too low is no longer possible, and was not flown |
| `FN7_ab1_10_calm`, `FN7_ab2_10_calm` | lean 54 and 56 deg (line 40), motor over 0.85 for 0.65 s (0.5), 2.02 kg also 0.10 s at full. Farthest point 225 and 226 m (fence 215) | The pilot flies straight on for 10 s after CRUISE without the first turn, then goes back to the hover in still air. 3.5 s later, still braking from 11 m/s, the aircraft crosses the fence. The fence answers with QRTL, whose own lean limit is 45 deg; the nose swings through to 54 | The way out ends at 226 m, 124 m inside the 350 m keep-clear circle, 3 m of height lost. The aircraft then comes home as a hover at up to 2 m/s, and the pilot lands it 180 m from home. **The fence, the lean and the motor time stay misses.** In an emergency the pilot breaks off at once, wherever the aircraft is; without one, after the turn (6 of 6 keep lean and fence, farthest 176 m) |
| `FN7_ab2_turn_a20`, `FN7_ab2_turn_a340`, `T430v_c_gpsc_turn_a340`, `_a20`, `T430h_gcr2_turn_a340`, `_a20`, `T430h_gcr1_turn_a20` | median speed in the turns 1.195 to 1.208 (line 1.21), lowest moment 1.147 or more (line 1.13, kept) | The flight ends in the first turn, by a break-off or a lost GPS, in 2 m/s of wind. Only the entry of one turn is in the median. Six at 2.02 kg, one at 1.981 kg (1.208) | Over 1.99 kg: still air only, also after TP-11, until TP-11 measures a CLmax of 0.77 or more. At 1.0 m/s 3 of 3 pass, lowest 1.211 (`T425_abturn_*`). At 1.981 kg it is a named miss of 0.002; the whole-lap flights at that mass keep the line |
| `T430v_gps3_a90_s2`, `T430v_gps3_a270_s2`, `T430v_gps12_a90_s2` | side speed at touchdown 0.56, 0.57 and 0.68 m/s, belly to back (line 0.5) | GPS lost in an automatic landing, landed by hand as the card says: hands off, a wing tip into the wind, wait at 1 m, down. 70 hand landings of this kind are in the table, these three are over the line. **In the landing model none of the three falls, at four ground frictions: pad stroke 7.7 of 22 mm, lean at the end 0.6 deg at most (`T351_trim/touch_FN7b.txt`)** | A-P9 is not met for a landing by hand without GPS. Over all sets of T-427 0 of 64 fall with this procedure (up to 6.4 % possible, 95 %). It stays a named risk and is question 8 to Dillon |
| `FN7_lb2_mid_d_a0_s1`, `FN7_bxl_a20_s1` | motor over 0.85 for 0.55 s (line 0.5) in the return | 2.02 kg, low battery (14.3 to 14.4 V) on the leg with the wind behind; in the second one the radio is lost and the fence crossed in the same 2 s. While it brakes, the nose swings 24 to 28 deg past the vertical (up to 95 deg/s). All four motors then run at 0.77 to 0.89 to hold the height at that lean on the emptying pack; one stays over 0.85 a little longer. No motor at full, no height lost | The end of a range, not odd flights: of the 100 flights with a low battery or a fence crossing that change to the hover, 2 have 0.55 s, 1 has 0.45 s and 15 have 0.30 to 0.40 s. Both are at 2.02 kg. No cure flown; it stays a named miss of 0.05 s. (The first one gave 0.50 s when it was flown again in T-428: one log step, chance) |
| `T430h_b0_cg24.0_high_*` (3 of 3) | speed over the stall speed after the switch 0.92 to 1.00 (line 1.00) | The pilot breaks off in the same moment in which CRUISE comes, at 2.02 kg, forward balance limit, high drag. The speed falls because the aircraft is already on its way back to the hover; the motors carry the weight | At that moment the angle of attack is 5 to 7 deg and the motors carry 77 to 83 % of the weight (T-431). 1.8 m of height lost at most, lowest point 60.9 m, a motor over 0.85 for 0.30 s at most, none at full. Accepted by the review T-431 |
| `T430h_via_a20_s3` | height lost after the switch 10.65 m (line 10) | The pilot rests the switch for 0.6 s on position 5 (RTL) on the way to 6. RTL turns towards home, the change starts with 20 deg of bank | A named miss of 0.65 m, 47 m under the aircraft. The old script lost 39.7 m in the same flight and came down to 4.5 m. The card says: switch straight through |
| `T430h_crt_*` (3 of 3) | "time to 1.3 Vs" | The battery becomes critical 1 s after CRUISE. The judge ends the forward part 4 s before the hover is reported, so it never sees the speed | A false miss of the judge: 17.95 m/s is reached 6.9 to 7.2 s after the nose starts down (line 15 s), read from the logs (T-431 F6) |
| `FN7_sn20_*` (4 of 4) | height lost after the switch to cruise 13.1 to 15.2 m (line 10). Lowest point 32 to 40 m, line 15 kept | The airspeed sensor reads 20 % low from the start of the flight. The autopilot thinks that it is at the lowest speed it may fly and keeps the nose down, at 20 m/s true. At 25 and 30 % `landing.lua` sees it 3.2 s after CRUISE and goes to the hover, but the height is lost all the same (next row) | A named miss since T-413. The sensor check before each flight and the first level flight (TP-24) find an error of this size; it takes a change after them |
| `T430v_sn25_*` (4), `T430v_sn30_*` (4), `T430h_sn30_*` (4) | height lost after the switch to cruise 11.0 to 19.0 m (line 10). Lowest point 47.4 m, line 15 kept. With 30 % also a motor at full for 0.05 to 0.20 s (line 0) in 4 | The sensor reads 25 or 30 % low. The same dive as above until `landing.lua` answers 3.2 s after CRUISE, then the change to the hover costs the rest. The motor runs at full right after the hand-over, before the script acts: the autopilot thinks it is far too slow | A named miss. The sensor check before each flight and the first level flight find an error of this size; it takes a change after them. The aircraft keeps 47 m under it |
| `FN7_snoff0_*` (4), `T430h_snoff0_*` (4) | "hand-over completed" | The sensor is dead from the start. `landing.lua` sees it 4.8 s after the change to forward flight and goes to the hover; the aircraft lands inside every other line | This is what the script is for |
| `FN7_snx_rtl`, `_rtl_w` | motor over 0.85 for 0.55 s (line 0.5); in wind 0.05 s at full (line 0) | The sensor dies on the way home after a fence crossing with the radio lost: three failures in 6 s. The hover starts at once, from 18 m/s | Named since T-413 (then 0.4 s at full). Lands inside the other lines |

### The 57 misses of round FN7, and where they went

Round FN7b is round FN7 with 96 flights flown again on the cures and 127 more flights, chosen to be hard. So its count must not be set beside "57 of 659".

57 flights of round FN7 miss a line with today's rules.

| Why it left the table | Flights | Still a miss in FN7b |
|---|---|---|
| stays | 20 | 20 |
| GPS part of `landing.lua` and the hand-landing rule (D-309) | 15 | 4 |
| new `entry.lua` (D-310) | 14 | 8 |
| **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | 7 | 0 |
| control flight, nothing changed | 1 | 1 |

| Flight | Missed in FN7 | Why it left | Result in FN7b |
|---|---|---|---|
| `FN7_RQ4` | stall margin in the turns, median 1.207 | stays | stall margin in the turns, median 1.207 |
| `FN7_RQ4s2` | stall margin in the turns, median 1.2 | stays | stall margin in the turns, median 1.2 |
| `FN7_ab1_10_calm` | motor >= 0.85, motors steer 0.65; hover lean 54.2; farthest point 224.8 | stays | motor >= 0.85, motors steer 0.65; hover lean 54.2; farthest point 224.8 |
| `FN7_ab1_1_a20` | motor at full 0.4; motor >= 0.85, motors steer 0.65 | new `entry.lua` (D-310) | every line kept |
| `FN7_ab1_1_a340` | motor at full 0.4; motor >= 0.85, motors steer 0.65 | new `entry.lua` (D-310) | every line kept |
| `FN7_ab1_1_calm` | motor at full 0.3; motor >= 0.85, motors steer 0.6 | new `entry.lua` (D-310) | every line kept |
| `FN7_ab2_10_calm` | motor at full 0.1; motor >= 0.85, motors steer 0.65; hover lean 55.92; farthest point 225.7 | stays | motor at full 0.1; motor >= 0.85, motors steer 0.65; hover lean 55.92; farthest point 225.7 |
| `FN7_ab2_1_a20` | motor at full 0.45; motor >= 0.85, motors steer 0.7 | new `entry.lua` (D-310) | every line kept |
| `FN7_ab2_1_a340` | motor at full 0.45; motor >= 0.85, motors steer 0.75 | new `entry.lua` (D-310) | every line kept |
| `FN7_ab2_1_calm` | motor at full 0.45; motor >= 0.85, motors steer 0.7 | new `entry.lua` (D-310) | every line kept |
| `FN7_ab2_turn_a20` | stall margin in the turns, median 1.2 | stays | stall margin in the turns, median 1.2 |
| `FN7_ab2_turn_a340` | stall margin in the turns, median 1.203 | stays | stall margin in the turns, median 1.203 |
| `FN7_bxl_a20_s1` | motor >= 0.85, motors steer 0.55 | stays | motor >= 0.85, motors steer 0.55 |
| `FN7_c_gps_a0` | elevon at the stop 0.35; motor at full 3.7; motor >= 0.85, motors steer 12.15; hover lean 65.85; farthest point, breach on purpose 1093; side speed, belly to back 7.776; side speed, along the span 6.705; fell over 180; lean after contact 180 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_c_gps_a180` | elevon at the stop 0.05; motor at full 0.05; motor >= 0.85, motors steer 2.2; hover lean 59.13; farthest point, breach on purpose 973.8; side speed, belly to back 9.292; side speed, along the span 7.978; fell over 180; lean after contact 180 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_c_gps_a90` | elevon at the stop 0.15; motor at full 0.05; motor >= 0.85, motors steer 1; hover lean 51.72; farthest point, breach on purpose 714.8; side speed, belly to back 10.71; side speed, along the span 3.756; fell over 180; lean after contact 180 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_c_gpsc_down_a20` | motor at full 0.2; motor >= 0.85, motors steer 2.7; hover lean 74.46; farthest point 1171; farthest point after a failsafe 1171; side speed, belly to back 6.839; side speed, along the span 1.286; fell over 180; lean after contact 180 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_c_gpsc_down_a340` | motor >= 0.85, motors steer 1.1; hover lean 49.11; farthest point 1327; farthest point after a failsafe 1327; side speed, belly to back 4.57; side speed, along the span 5.669; fell over 180; lean after contact 180 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_c_gpsc_turn_a20` | stall margin in the turns, median 1.198; farthest point 1114; farthest point after a failsafe 1114; lean after contact 48.05; flies again after the landing 20.63 | GPS part of `landing.lua` and the hand-landing rule (D-309) | stall margin in the turns, median 1.202 |
| `FN7_c_gpsc_turn_a340` | hover lean 47.85; stall margin in the turns, median 1.197; farthest point 1510; farthest point after a failsafe 1510; side speed, belly to back 5.24; side speed, along the span 4.567; fell over 180; lean after contact 180 | GPS part of `landing.lua` and the hand-landing rule (D-309) | stall margin in the turns, median 1.202 |
| `FN7_first_high_a0` | stall margin in the turns, median 1.207; stall margin in the turns, lowest moment 1.123 | **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | every line kept |
| `FN7_first_high_a340` | stall margin in the turns, median 1.208; stall margin in the turns, lowest moment 1.128 | **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | every line kept |
| `FN7_first_low_a0` | stall margin in the turns, median 1.209; stall margin in the turns, lowest moment 1.122 | **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | every line kept |
| `FN7_first_low_a20` | stall margin in the turns, lowest moment 1.108 | **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | every line kept |
| `FN7_first_low_a340` | stall margin in the turns, median 1.207; stall margin in the turns, lowest moment 1.126 | **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | every line kept |
| `FN7_first_mid_a0` | stall margin in the turns, median 1.207; stall margin in the turns, lowest moment 1.119 | **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | every line kept |
| `FN7_first_mid_a340` | stall margin in the turns, median 1.206; stall margin in the turns, lowest moment 1.114 | **only the lower wind limit**, 1.0 instead of 2.0 m/s (D-308) | every line kept |
| `FN7_gps3_a0_s1` | side speed, belly to back 1.535 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_gps3_a0_s2` | side speed, belly to back 0.684 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_gps3_a180_s1` | side speed, belly to back 0.55 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_gps3_a180_s2` | side speed, belly to back 0.665 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_gps3_a270_s1` | side speed, belly to back 0.646 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_gps3_a270_s2` | side speed, belly to back 0.513 | GPS part of `landing.lua` and the hand-landing rule (D-309) | side speed, belly to back 0.57 |
| `FN7_gps3_a90_s1` | side speed, belly to back 0.713 | GPS part of `landing.lua` and the hand-landing rule (D-309) | every line kept |
| `FN7_gps3_a90_s2` | side speed, belly to back 0.814 | GPS part of `landing.lua` and the hand-landing rule (D-309) | side speed, belly to back 0.556 |
| `FN7_hv0.31` | hand-over completed 0; time to 1.3 Vs none | stays | hand-over completed 0; time to 1.3 Vs none |
| `FN7_hv0.31_turn` | hand-over completed 0; time to 1.3 Vs none | control flight, nothing changed | hand-over completed 0; time to 1.3 Vs none |
| `FN7_hv0.31_w` | hand-over completed 0; time to 1.3 Vs none | stays | hand-over completed 0; time to 1.3 Vs none |
| `FN7_lb2_mid_d_a0_s1` | motor >= 0.85, motors steer 0.55 | stays | motor >= 0.85, motors steer 0.55 |
| `FN7_sn20_high` | height lost after the switch to cruise 15 | stays | height lost after the switch to cruise 15 |
| `FN7_sn20_high_w` | height lost after the switch to cruise 15.22 | stays | height lost after the switch to cruise 15.22 |
| `FN7_sn20_low` | height lost after the switch to cruise 13.16 | stays | height lost after the switch to cruise 13.16 |
| `FN7_sn20_low_w` | height lost after the switch to cruise 14.17 | stays | height lost after the switch to cruise 14.17 |
| `FN7_sn25_high` | height lost after the switch to cruise 13.31 | new `entry.lua` (D-310) | height lost after the switch to cruise 13.77 |
| `FN7_sn25_high_w` | height lost after the switch to cruise 12.62 | new `entry.lua` (D-310) | height lost after the switch to cruise 13.57 |
| `FN7_sn25_low` | height lost after the switch to cruise 11.11 | new `entry.lua` (D-310) | height lost after the switch to cruise 11.48 |
| `FN7_sn25_low_w` | height lost after the switch to cruise 11.01 | new `entry.lua` (D-310) | height lost after the switch to cruise 11.05 |
| `FN7_sn30_high` | height lost after the switch to cruise 16.66; motor at full 0.1 | new `entry.lua` (D-310) | height lost after the switch to cruise 16.58; motor at full 0.1 |
| `FN7_sn30_high_w` | height lost after the switch to cruise 15.9; motor at full 0.1 | new `entry.lua` (D-310) | height lost after the switch to cruise 17.02; motor at full 0.2 |
| `FN7_sn30_low` | height lost after the switch to cruise 14.31 | new `entry.lua` (D-310) | height lost after the switch to cruise 14.29 |
| `FN7_sn30_low_w` | height lost after the switch to cruise 14.46 | new `entry.lua` (D-310) | height lost after the switch to cruise 14.25 |
| `FN7_snoff0_high` | hand-over completed 0 | stays | hand-over completed 0 |
| `FN7_snoff0_high_w` | hand-over completed 0 | stays | hand-over completed 0 |
| `FN7_snoff0_low` | hand-over completed 0 | stays | hand-over completed 0 |
| `FN7_snoff0_low_w` | hand-over completed 0 | stays | hand-over completed 0 |
| `FN7_snx_rtl` | motor >= 0.85, motors steer 0.55 | stays | motor >= 0.85, motors steer 0.55 |
| `FN7_snx_rtl_w` | motor at full 0.05 | stays | motor at full 0.05 |

Seven of them left the table only because the first level flight is now flown in half the wind. Not in FN7b at all: five flights of T-428 with a low battery, a lost GPS and a stick moved while the aircraft still brakes, motor over 0.85 for 0.55 to 1.20 s (`docs/audits/2026-12-25-T428-gps-lost.md`). The card forbids that stick.

Runs that do not count against the limits, and why:

- **Heavier than the card allows** (3): `FN7_stab_a0`, `FN7_stab_a20`, `FN7_stab_a340`.
- **Landing script changed** (8): `FN7_wrong0_s1`, `FN7_wrong0_s2`, `FN7_wrong0_s3`, `FN7_wrong0_s4`, `FN7_wrong180_s1`, `FN7_wrong180_s2`, `FN7_wrong180_s3`, `FN7_wrong180_s4`.
- **Lift coefficient at the switch to cruise:** 0.65 at most (`T430h_b1_cg30.35_high_a350_s2`), 0 of 537 flights over 0.75. Information only: the line as it stood when round FN6 started. The simulated wing gives less lift once it has stalled, so this line cannot show a stall (review T-404 M4). Judged instead: angle of attack, speed and height lost.
- **Flights in which `landing.lua` took a broken airspeed sensor out:** after that moment only survival and the landing count (T-404 M5, signed by the reviewer). Lines missed later in the same flights: pitch use, return: 0.669 of 15 deg against 0.6, 3 of 28 flights (`T430v_sn25_high_w`); motor at full, forward: 0.250 s against 0, 6 of 28 flights (`FN7_snoff_high_w`); time to 1.3 Vs, forward: not reached, 8 of 28 flights (`FN7_snoff0_high`).
- **Radius fence off on purpose**, straight test legs, farthest point not judged: `FN7_RQ4`, `FN7_RQ4_25`, `FN7_RQ4_25_cg24.0`, `FN7_RQ4_25_cg30.35`, `FN7_RQ4_30`, `FN7_RQ4_30_cg24.0`, `FN7_RQ4_30_cg30.35`, `FN7_RQ4s2`, `FN7_RQ4s2_30`, `FN7_RQ5`, `FN7_cg24.0_RQ4_NP47`, `FN7_roll100`, `FN7_roll100_high`, `FN7_roll125`, `T430v_RQ4s2_25`.
- **Hover runs in 7 m/s of wind and one 8 m/s gust:** outside the card, limit 45 deg of lean (A-P8); worst 33.6 deg.
- **Attitude error over 30 deg after the change back to hover:** 24 of 536 returns, 51 deg at most, for up to 1.7 s. ArduPilot limits its heading control in that time. Information only, no line of the card (rule E5 of `docs/audits/2026-12-24-T354-phase-limits.md`).
- **Motor time by the wider count** (as long as any motor is over 0.85, also when they take turns): 9 returns over 0.5 s instead of 5, 0.70 s at most. The card counts each motor for itself (same page, M2).

### Hover, landing load, vibration, structure

| Check | Worst | Limit | Margin | Result |
|---|---|---|---|---|
| Hover lean, wind to 5 m/s | 28.6 deg (`FN7_belly5`) | 40 deg | 28 % | pass (8 runs) |
| Hover lean, 7 m/s of wind or a gust of 8 m/s | 33.6 deg (`FN7_w7_0`) | 45 deg | 25 % | pass (4 runs) |
| Hover, a motor at 0.85 or more | 0.00 s | 0.5 s | 100 % | pass (12 runs, highest output 0.79) |
| Landing pad stroke, hard landing with 0.70 m/s of side speed, 1.981 kg | 21.45 mm | 22 mm | 2.5 % | thin (`T351_trim`) |
| The same at 2.02 kg, balance point 24.0 mm | 21.88 mm | 22 mm | 0.5 % | thin (`T351_trim/land_m202_v070.txt`) |
| Leg tilt in the hard landing, 2.02 kg | 2.79 deg | 3 deg | 7 % | pass (same file) |
| Tip-over angle standing, pack at the forward stop | 30.74 deg | at least 30 deg | 2.5 % | thin (`T351_trim/tip_2704.txt`) |
| Fin rib tube, hard landing | factor 1.01 | at least 1.0 | 1.0 % | thin (`T337_land/path_final_fly.txt`) |
| Wing skin shear at the centre, hard landing | factor 1.01 | at least 1.0 | 1.0 % | thin (same file) |
| Gain margin, pitch | 3.01 | at least 2.0 | 50 % | pass (T-365, motors and air data +-20 %) |
| Gain margin, roll | 2.37 | at least 2.0 | 19 % | pass (same) |
| Gain margin, yaw | 2.16 | at least 2.0 | 8 % | pass (same) |
| Vibration at the flight controller | 25.36 m/s2 | 30 m/s2 | 15 % | pass (T-347, pads EST, bench test TP-10b) |
| Elevon flutter, 50 C, damper full | 34.5 m/s | at least 28.8 m/s | 20 % | pass (T-346) |
| Elevon flutter with a half-filled damper (a fault) | 27.0 m/s | at least 28.8 m/s | -6 % | **FAIL** (T-346; the preflight damper check excludes it) |
| Stall speed x 1.3 at 1.981 kg | 17.96 m/s | 18.0 m/s, the slowest true speed when the screen says 18.5 | 0.2 % | thin (CL-A-STALL-PRED) |
| Speed held in cruise with the allowed airspeed error | 19.0 m/s | 19.2 m/s | 1.0 % | thin (CL-A-SPEED-HELD) |
| First level flight, sensor reads low, low drag | 20.33 m/s | 21.6 m/s | 6 % | pass (CL-A-LEVEL-SPEED) |
| Later flights by the throttle rule, sensor reads low | 19.5 m/s | 21.6 m/s | 10 % | pass (CL-A-LEVEL-SPEED-RULE) |
| Level speed late in the flight, high drag | 19.0 m/s | at least 18.5 m/s | 2.7 % | thin (CL-A-LEVEL-SPEED-HIGH-DRAG) |
| Servo torque, cold, thick damper fluid | factor 1.544 | at least 1.5 | 2.9 % | thin (CL-A servo torque) |
| Balance point to the side | 4.19 mm | 5 mm | 16 % | pass (CAD) |

### Column check (conductor message, point 4)

Every column was checked against its requirement by a fresh reviewer (`docs/audits/2026-12-24-T353-column-check.md`, `-T353b-review.md`, and the reviews T-355, T-385, T-404 to T-422, T-429 and T-431). Three overlapping scripts were replaced by `A/mechanism/out/T353_table/results_t353.py` (flights) and `hover_t353.py` (hover).

| Column | Definition now | Limit and source | Outcome of the check |
|---|---|---|---|
| Pitch use | mean of the two elevons, largest value in the phase, over 15 deg | 0.60, A-P11, D-245 | was wrong: return left out, two bases in use |
| Elevon at the stop | time either elevon is at 19.9 deg or more | 0 s, A-P11 | added |
| Motor at 0.85 or more | longest unbroken time of one motor | 0.5 s in every phase, A-P8 | was wrong: a flight phase was missing, and a looser line (1.0 s) was used for the forward transition |
| Motor at full | longest time at the cap the script had set | 0 s, A-P8 | was wrong: fixed 0.94 instead of the live cap |
| Winding current | share of the pack current x 0.98 / duty | 24.94 A, A-P16 | was wrong: pack share compared with the winding limit |
| Highest point | over the whole flight | 100 m, A-P3 | right |
| Farthest point | from the arming point until contact | 215 m, A-P24 (was 240) | right; flights with the wind behind now stand apart, a breach with battery and radio lost is held against the 350 m circle |
| Airspeed | true speed through the air | 21.6 m/s, A-P13 (was 24) | corrected: 24 is the design speed, the never-exceed speed is 0.9 of it (14 CFR 23.1505) |
| Hover lean | largest lean in hover, and after the hand-over from the first time within 8 deg of vertical | 40 deg to 5 m/s, 45 above, A-P8 | was wrong: return left out |
| Sink and side speed at touchdown | last sample before contact; side speed on each axis of the feet since T-385 | 1.2 m/s, SITL-FLIGHT.md; 0.5 m/s belly to back and 0.9 m/s along the span, A-P9 | was wrong: read after contact; the total speed against one number hid which way it drifts |
| Lean after contact, fell over | largest lean from contact to the end of the log (5 s or more) | static angle / 1.5, D-294 | added; "Land complete" had been taken for "stands" |
| Landed | a flight that should land has a touchdown | yes | added: a missing value now fails |
| Climb, time to 1.3 Vs | from the switch to forward flight | 60 m, 15 s, SITL-FLIGHT.md line 25 | added |
| Bank change, roll rate | 60 deg from the commanded reversal; peak in the test | 1.7 s, 44.8 deg/s, A-P11 | right; a roll that never happens now fails |
| Lowest height before the descent | - | no requirement gives a number | information only, not in the table |
| Leg tilt in the landing model | largest tilt until rest | 3 deg, `A/structures/landing_a.py`; not in the requirements | kept as the model's own line |
| Heading, position, time at the lower motor limit in hover | - | no requirement gives a number for a held heading | information only |

## Every margin under 10 %

| Item | Value | Limit | Margin | What measures it |
|---|---|---|---|---|
| pitch use, return | 0.573 of 15 deg (`T430h_b0_cg24.0_high_a350_s2`) | at most 0.6 of 15 deg | 4.4 %, thin | first transitions, flown log |
| motor at 0.85 or more, forward | 0.5 s (`T430h_sn30_high_w`) | at most 0.5 s | 0.0 %, thin | first transitions, flown log |
| motor at 0.85 or more, return | 0.65 s (`FN7_ab1_10_calm`) | at most 0.5 s | -30.0 %, **miss** | first transitions, flown log |
| farthest point, all | 226 m (`FN7_ab2_10_calm`) | at most 215 m | -5.0 %, **miss** | first transitions, flown log |
| farthest point, breach on purpose, all | 333.9 m (`FN7_snx_rtl`) | at most 350 m | 4.6 %, thin | first transitions, flown log |
| airspeed, forward | 21.5 m/s (`T430v_sn30_low_w`) | at most 21.6 m/s | 0.5 %, thin | first transitions, flown log |
| airspeed, return | 20.4 m/s (`T430h_b2.5_cg24.0_low_a350_s4`) | at most 21.6 m/s | 5.6 % | first transitions, flown log |
| hover lean, hover | 37.8 deg (`FN7_way_L_a180_s3`) | at most 40 deg | 5.5 % | first transitions, flown log |
| hover lean, return | 55.9 deg (`FN7_ab2_10_calm`) | at most 40 deg | -39.8 %, **miss** | first transitions, flown log |
| side speed, belly to back, touchdown | 0.679 m/s (`T430v_gps12_a90_s2`) | at most 0.5 m/s | -35.7 %, **miss** | first transitions, flown log |
| stall margin in the turns, median, forward | 1.195 x stall at the flown bank (`T430h_gcr2_turn_a20`) | at least 1.21 x stall at the flown bank | -1.2 %, **miss** | first transitions, flown log |
| stall margin in the turns, lowest moment, forward | 1.132 x stall at the flown bank (`FN7_sd_mf_cg24.0_a340_s5`) | at least 1.13 x stall at the flown bank | 0.2 %, thin | first transitions, flown log |
| angle of attack in forward flight, forward | 12.14 deg (`FN7_RQ4s2`) | at most 12.3 deg | 1.3 %, thin | first transitions, flown log |
| speed over stall speed after the switch to cruise, forward | 0.923 x stall in level flight (`T430h_b0_cg24.0_high_a350_s2`) | at least 1 x stall in level flight | -7.7 %, **miss** | first transitions, flown log |
| height lost after the switch to cruise, forward | 19 m (`T430h_sn30_high`) | at most 10 m | -90.2 %, **miss** | first transitions, flown log |
| Landing pad stroke, hard landing with 0.70 m/s of side speed, 1.981 kg | 21.45 mm | 22 mm | 2.5 %, thin | TP-3 pad test |
| The same at 2.02 kg, balance point 24.0 mm | 21.88 mm | 22 mm | 0.5 %, thin | TP-3 pad test |
| Leg tilt in the hard landing, 2.02 kg | 2.79 deg | 3 deg | 7.0 % | TP-3 pad test |
| Tip-over angle standing, pack at the forward stop | 30.74 deg | at least 30 deg | 2.5 %, thin | weigh-in and a tilt test on the floor |
| Fin rib tube, hard landing | factor 1.01 | at least 1.0 | 1.0 %, thin | TP-3 pad test |
| Wing skin shear at the centre, hard landing | factor 1.01 | at least 1.0 | 1.0 %, thin | coupon tests |
| Gain margin, yaw | 2.16 | at least 2.0 | 8.1 % | - |
| Elevon flutter with a half-filled damper (a fault) | 27.0 m/s | at least 28.8 m/s | -6.2 %, **miss** | damper check before each flight day |
| Stall speed x 1.3 at 1.981 kg | 17.96 m/s | 18.0 m/s, the slowest true speed when the screen says 18.5 | 0.2 %, thin | TP-11 stall test |
| Speed held in cruise with the allowed airspeed error | 19.0 m/s | 19.2 m/s | 1.0 %, thin | two opposite legs against GPS, first level flight |
| First level flight, sensor reads low, low drag | 20.33 m/s | 21.6 m/s | 5.9 % | first level flight |
| Later flights by the throttle rule, sensor reads low | 19.5 m/s | 21.6 m/s | 9.7 % | throttle reading |
| Level speed late in the flight, high drag | 19.0 m/s | at least 18.5 m/s | 2.7 %, thin | throttle reading |
| Servo torque, cold, thick damper fluid | factor 1.544 | at least 1.5 | 2.9 %, thin | bench check of the elevon speed in the cold |
| Mass | 1.981 kg predicted, 2.02 kg flown | 2.02 kg | 1.9 % | weigh-in |
| Money | $1,999.54 | $2,000 | $0.46 | hand read of the prices |
| Schedule | the plan as written needs 5 mornings a week (27 April); recommended plan 23 April | 30 April 2027 | | progress each week |

**How much an estimate may be wrong:** `docs/audits/2026-12-24-sensitivity.md` (run 25 December on the final numbers). It moves each of 55 estimated inputs by 5 and 10 %, one at a time. 23 of 108 claims with a limit have less than 5 % margin or fail; 50 of these moves turn a pass into a fail.

## Centre of gravity (T-351, D-293)

- **Lowest CG at which every flight limit passes: 24.0 mm** (96 flights of the last round at 24.0 mm without a broken airspeed sensor: pitch use at most 0.573 of 0.60, no motor at full. 7 miss a line: `T430h_b0_cg24.0_high_a20_s3`, `T430h_b0_cg24.0_high_a350_s2`, `T430h_b0_cg24.0_high_calm`, `T430h_crt_a20_s3`, `T430h_crt_a350_s2`, `T430h_crt_calm`, `T430h_via_a20_s3`, all after a break-off in the first second or a critical battery (see the table of misses)). It replaces the 26 mm estimate. Further forward, with the pack at the forward stop (21.57 mm), three runs on the older pull-up rate broke a limit (pitch use 0.639 and 0.668 against 0.60; 1.35 s at full output, 281 m out). Between the two nothing was flown, so 24.0 is the lowest point that passed, not the exact edge.
- The aircraft flies at 27.06 mm. That leaves 3.1 mm for a nose-heavy build. About 50 g more than drawn at the motors, or 42 g at the propellers, would use it up (EST, `A/mechanism/out/T351_trim/trim_240.txt`).
- The pack is almost at the end of its tray; moved the last 2 mm it gives 0.31 mm more.
- **If the built aircraft balances ahead of 24.0 mm:** lead at the aft end of the fin tubes, 6.5 g per mm. About 8 g fits before the stall line is reached (EST), and each 8 g costs about 0.4 % of mass and about 1 s of cruise (EST). A larger error means moving a part.
- **Landing at the forward limit:** stroke 21.45 of 22 mm, tilt 2.70 of 3 deg at 0.70 m/s of side drift. With the pack at the forward stop, which is not a flying position: 21.38 mm and 2.89 deg at 0.65 m/s.

## Landing in wind (T-352, D-294)

- **Without the new script the aircraft can fall over.** 13 of 40 automatic landings in 4 m/s of wind on the belly ended on the back, 1 of 8 in 3 m/s, none of 8 in 2 m/s.
- The aircraft lands upright. The autopilot then leans it over, because it still wants to hold its position and needs about 5 s to notice the ground.
- **Cure:** a small script, `A/sitl/lua/landing.lua`. It turns the wing edge into the wind and, once the ground carries the aircraft, allows only 3 deg of lean. The autopilot then stops pushing and switches the motors off itself about 6 s after contact. Final round: 756 landings, none fell, largest lean after contact 6.1 deg against 20.5.
- **It never stops a motor.** The first two versions did. A wrong stop at 3 m would have been a crash; a wrong lean cap at 3 m is a drift (forced on from 3 m: 8 of 8 landed upright, side speed up to 2.1 m/s, `T357_h3_*`). Both second lines were flown side by side (T-357, `docs/audits/2026-12-24-T352-tip-over.md`).
- **It also keeps the fence from breaking off a landing.** A breach during a low-battery landing used to start a second forward transition; the simulated aircraft then sank from 50 to 27 m.
- **Not proved on hardware.** Steps in `A/TEST-PLAN-O4B.md` 2.0b. Without the script loaded there is no flight (flight card).

## Mass limit (T-370 to T-384, D-297)

Full record: `docs/audits/2026-12-24-T370-mass-limit.md`.

| Built mass | Change to forward flight, fresh pack | Return, used pack (limit 0.5 s) | Verdict |
|---|---|---|---|
| 1.981 kg (predicted) | every line kept inside 1.30 to 1.44 x weight | 0.40 s; 0.65 s in one break-off after 10 s straight ahead, named miss | flies |
| **2.02 kg** | the same | 0.45 s; two low-battery flights 0.55 s and one break-off after 10 s straight ahead 0.65 s, named misses | **limit on the card** |
| 2.04 kg | passes | 0.50 s, 8 of 8, no room | not allowed |
| 2.08 kg | passes | 0.60 s, 5 of 8 pass | not allowed |
| 2.12 kg | 0.95 s over 0.85 | 0.60 to 0.75 s | not allowed |
| 2.163 kg (the old limit) | misses in 12 of 12 on a used pack, 0.6 to 6.7 s | one loss of control | not allowed |

The rows from 2.04 kg on were flown with the older entry window (1.22 to 1.37) and the same wind at every height (T-376, T-380, T-384). The rows at 1.981 and 2.02 kg are from the last round.

- **Room for the build:** 39 g over the predicted 1.981 kg. The prediction already has 265 g more than the drawing in it. With every part at the high end of its estimate the aircraft weighs about 1.93 kg (EST).
- **The old 2.163 kg was too kind:** it compared total thrust with weight. It left out the off-centre balance point, wind from the side and the extra work of one motor while the nose goes down. It also held only if the pack was fresh.
- **Stall:** at 1.981 kg 1.3 x the stall speed is 17.96 m/s, at 2.02 kg 18.14 m/s, against 18.5 m/s of cruise, with today's lift estimate. What binds is the turn in gusts: the lowest moment of any flight must stay 1.13 times above the stall at that bank, and it is 1.132 (`FN7_sd_mf_cg24.0_a340_s5`), thin. That is why the wind limit for a transition is 2.0 m/s and an aircraft over 1.99 kg flies the transition in still air only until the stall test TP-11 has passed. The one mass limit on the card is 2.02 kg. TP-11 has to measure a CLmax of 0.77 or more before an aircraft over 1.99 kg changes to forward flight in wind (D-308).
- **Loss of control in one test flight, for the record:** `T368_R60_m216`, 2.163 kg, with weaker pitch gains and a 60 deg/s rate limit, both dropped. In the change back to hover the height controller closed the throttle, the motors lost pitch control, the nose swung 78 deg past vertical, and the aircraft hit the ground at 11 m/s. The same swing was in every setting, only smaller. Cured by `Q_A_THR_MIX_MAX` 0.7 and a 10 deg braking cap: largest lean 34.5 deg (two named misses reach 54 and 56, after a break-off that slides over the fence), limit 40 (D-296).

## Fence, position hold and airspeed guard (T-386 to T-404, D-299 to D-301)

- **Fence and start point.** Fence 215 m, start 50 m downwind of home. The two margins, the wind limit and the share of flyable mornings of each choice are in one table in `docs/audits/2026-12-24-T393-airspeed-fence-bank.md`. Last round: farthest point of a flight without a fault 191 m, with the radio lost 206 m. Two break-offs after 10 s straight ahead in still air slide to 225 and 226 m: fence misses. After a low battery above 50 m the aircraft lands up to 254 m from home (350 m circle, D-303), After a fence crossing on purpose it goes out to 306 m and comes home (7 of 7). **With a second fault at the fence it lands out there:** battery and radio lost, 238 to 288 m from home (30 flights); airspeed sensor dead on the way home, 291 and 332 m (2 flights, farthest point 334 m). That is 18 m inside the 350 m circle.
- **The way home after a breach is a hover.** 30 of 30 flights in 2.5 m/s of wind land inside every line, lean 37.8 deg at most of 40 (thin). The state of the pack at the breach decides how it ends; the table is in the same file.
- **Position hold.** With the stock gain the aircraft swung by up to half a metre in a hold and touched down with too much side speed. The gain is 1.7 now (D-299). Last round, automatic landings: side speed 0.30 m/s at most belly to back (line 0.5) and 0.25 along the span (0.9).
- **What the line "speed over stall speed after the switch" does not say.** It starts 1 s after ArduPlane reports the hand-over. The real change to CRUISE comes 1.0 to 1.1 s earlier; from that moment on 279 of 438 flights of round FN7 are under 1.00 for a moment, lowest 0.894 (`FN7_li_high`). No height is lost there and the angle of attack stays at 8.0 deg or less (line 12.3), because the motors still carry 26 to 33 % of the weight.
- **Airspeed guard.** If the airspeed tube reads too low for 2 s in forward flight, the script turns to hover and lands. No false trip in 516 flights. With a sensor 10 % low 4 of 4 flights keep every line. With 20 % and more the aircraft loses 11 to 19 m before the script can act (line 10), lowest point 32 m above the ground: named misses.
- **Wind grows with height.** All flights of the last round have it: a log profile with 0.03 m roughness (EST, short grass). The wind at 50 m is then 1.77 times the wind at 2 m. Behind trees or houses it can be 2.6 to 3.0 times. Older results that rest on the same wind at every height are listed one by one in `docs/audits/2026-12-24-T390-cruise-rule.md`, "Earlier results that used the same wind at every height": 3 fail as they were, 1 was wrong, the others pass again or were not flown again.
- **One flight is one sample.** The simulator does not fly the same flight twice in exactly the same way, and most of the 786 flights were flown once. Three flights flown five times each (T-438): in two of them the time with a motor over 0.85 moves by up to 0.15 s (0.40 to 0.55 s, line 0.5) and the lean by up to 6 deg. The third kept every line in 4 of 5 and tipped back to 74 deg (line 40) in the fifth, with a motor over 0.85 for 0.60 s; it is the named miss of the lever "home" moved in the first 2 s of a landing. So one clean flight is no proof, and 734 of 786 is a count of this round, not a fixed number. Numbers: `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`.
- **How every finding of the two pre-round reviews was closed:** `docs/audits/2026-12-24-reviews-closed.md`.

## Change to forward flight by a script (T-409 to T-423, D-304 to D-307)

Full record: `docs/audits/2026-12-24-T409-entry-thrust.md`, `-T421-entry-by-script.md`.

- **The finding: with a hand on the stick this change has no safe setting.** The thrust has to stay between 1.30 and 1.44 x weight. Under it the wing comes down stalled, over it one motor works too hard. A stick mark is good to 2 to 3 % (EST), and the moment the pilot centres the stick decides the rest: centred 0.5 s early, 19 of 20 flights fell under the stall speed. No order of the two hands held over a spread from 1 s before to 2 s after the switch.
- **Even the lower edge that passed was partly luck.** 39 of 39 flights were clean by hand at the worst corner, with a mean of 1.02 x stall speed after the switch and a scatter of about 0.02: about one flight in nine would fall under 1.00 (EST, normal distribution).
- **The cure:** `A/sitl/lua/entry.lua` measures the hover throttle, checks the pack, climbs 1 s, brings the nose down and goes to CRUISE by itself. The pilot moves one switch and leaves the stick alone. Set value 1.37 x weight, setting error 4.6 % up and 4.0 % down (two sigma, EST), window 5.1 % to each side. Last round: every one of the flights that start it comes through, except the three with a stored hover throttle 10 % too low, where the script refuses, as it should. Longest time over 0.85 before the hand-over 0.05 s, speed after the switch 1.085 x stall or more in every flight that goes on.
- **A-P3 keeps its +-5 %.** It was written for a hand on a stick. For the script a second condition is added: the window reaches at least twice the script's own setting error. Both hold, with 0.1 % and 0.5 % to spare: thin. You may veto the change.
- **The upper edge was 1.46 for some hours.** The tenth flight there had one motor at 0.85 or more for 0.75 s (limit 0.5 s), so the edge is 1.44 and the set value 1.37.
- **One failure is still missed:** the script is killed without a chance to clean up in the 3 s before the hand-over. One motor then works at 0.85 or more for 0.55 to 0.65 s and at full output up to 0.4 s. All 8 flights landed.
- **Two faults of the script were found by the reviewers, not by me.** (1) A pause of 0.1 s in the script would have started the nose-down phase at hover thrust. Three flights with such a pause did not show it; by the code it could happen (T-422). (2) After a flight, one click of the mode switch in the automatic landing started a new transition at hover thrust. Flown on purpose with the old version: the wing met the air at 39 deg and the aircraft lost 18 to 20 m (T-423). Both are cured. The script is now run in a test with 63 cases; my tests before only compared its text.
- **Not flown:** a second transition in one flight, a restart of the autopilot in the air, a radio lost in the 1 s climb, and a low battery, a fence breach or a lost position in the 6 s of the change itself.

## GPS lost (T-427, T-428, D-309)

Full record: `docs/audits/2026-12-25-T428-gps-lost.md`, `-T427-landing-without-gps.md`.

- **The finding.** Without a GPS the autopilot goes on with a guessed position that runs away. The fence acts on the guess, takes the aircraft from the pilot and flies it off. This was the most serious result of round FN7.
- **The cure:** `landing.lua` changes to QHOVER 1 s after the last good fix. The aircraft holds its height, drifts with the wind and leaves the rest to the pilot. The fence only reports. Last round: 73 flights lose the GPS, 70 of them for good; the autopilot takes none of them back, all 73 land, farthest 249 m. A signal that is gone for 2 to 4 s ends the flight in the hover (3 of 3 land inside every line); a poor signal without a gap does not set it off (3 of 3).
- **What the pilot does:** hands off the right stick for 15 s, then turns a wing tip into the wind and lands at once. A stick moved while the aircraft still brakes runs a motor over 0.85 for up to 1.20 s (5 of 6 flights).
- **The landing itself is not safe.** Fall-over model with friction 0.4 to 0.9, 232 landings by hand (T-427):

| Procedure | Falls | 95 % interval | Over the side-speed line |
|---|---|---|---|
| no turn into the wind | 6 of 48 | 5 to 25 % | 21 of 48 |
| wing tip into the wind | 5 of 120 | 1.4 to 9.5 % | 28 of 120 |
| **the same, and wait at 1 m until the drift is small (on the card)** | **0 of 64** | 0 to 6.4 % | 6 of 64, worst 0.69 m/s against 0.5 |

- A-P9 (side speed at the touch) is not met for this landing. The difference between the last two rows is not proven: on the same 40 gusts it is 1 fall against none. The simulated pilot sees the drift exactly; whether a person can judge 0.3 m/s by eye is EST until the practice landings.
- **Not covered:** GPS and radio lost together. One simulated flight crashed, one was 1.9 km away when the calculation stopped. Since then a trial script brings it down in every phase flown in the simulator, but up to 377 m from home, outside the 350 m, and by calculation up to 444 m (`2026-12-26-T452-both-lost-21-flights.md`). It is not on the aircraft.

## Break-off right after the change to forward flight (T-426, D-310)

Full record: `docs/audits/2026-12-25-T426-early-break-off.md`.

- **The finding.** When the pilot goes back to the hover 1 s after the switch to cruise, ArduPlane hands the motors over after a fixed time, with the nose still low. At the forward balance limit (24.0 mm) and high drag one motor then runs at full for 1.9 s and the aircraft loses 12 m.
- **The cure:** `entry.lua` lets the nose come up further before the motors take over: 75 deg when the pilot breaks off in the first 2 s of cruise, 60 deg from 2 to 4 s. Last round, 83 break-offs 0 to 8 s after the switch: no motor at full, 0.45 s over 0.85 at most (line 0.5), pitch use 0.573 of 0.60 (thin). Height lost: 9.9 m at most (line 10, thin), 10.65 m in one flight that rests the switch on RTL (named miss).
- **Never flown:** a nose that comes up faster than the model. The first real break-off is flown at 45 m with nobody inside 350 m (test step 4g).

## Landing by a lever, stall test (T-434 to T-437, D-312)

Full record: `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`.

- **The finding (reviewer T-434).** The script landing was on no lever: the simulator had always sent it from the ground station. The pilot's only landing was one by hand, which has no lean limit on the ground and was never simulated.
- **The cure:** position 2 of the mode switch lands. The six modes are now places of two levers, and one move, SC to the middle, always gives a hover.
- **Flown:** 55 flights with laps, break-offs, landings by the lever, lift-offs in QLOITER and RTL chosen by mistake on the ground: 47 landings by the lever and one by hand, all inside their lines, none fell over.
- **A second fault, found by the next reviewer (T-436):** in a landing that began by itself (low battery, wrong airspeed sensor) the lever "home" started forward flight again, one motor at full. One constant in `landing.lua` cures it: 14 of 14 flights come home as a hover. With the lever moved in the first 2 s one motor still runs at full for up to 0.8 s and 8 m are lost: named, and the card says to leave the levers alone.
- **Stall test TP-11:** it had no flown procedure. It has one now: from 80 m, throttle to idle in 3 s, back stick until the nose falls. 19 of 19 simulated flights recover and land, 50 m high at the lowest point, and read the lift 0.5 to 3.0 % too low, never too high. Out of a stall the pilot goes forward, not into the hover: the way to the hover cost up to 49 m of height in the simulation, the way through forward flight 30 m. The test therefore starts at 80 m.
- **What the stall flights showed about the model:** the wing in the simulator is weaker than the wing in the proof chain. It carries 0.73 with straight elevons, but only 0.54 when the elevons hold the nose up. The proof takes 0.75 for the trimmed wing (EST; the wind-tunnel data of the section point to 0.75 to 0.91). So the flights were flown on the careful side. If the real wing is as weak as the simulated one, it stalls at 16.3 m/s instead of 13.8: TP-11 fails, there are no mission laps, and the cruise speed has to go up.

## Found on the way

1. **The low-battery failsafe crashed the simulated aircraft.** It switched to landing in a 44 deg turn and handed over to hover after 0.6 s, before the wings were level. Wider circles (75 m, 25 deg of bank) and a later hand-over angle (32 deg) cure it. Low battery in still air and in wind from ahead and 20 deg to either side, radio loss and a fence breach now land.
2. **The flying centre of gravity was wrong.** The wiring was one lump in the wrong place. The real figure was 25.6 mm, ahead of the old 26 mm limit. With the wiring on its routes and the pack 35 mm aft it is 27.06 mm. A claim and a check in the CAD build now watch it.
3. **The hand-over to hover came too late** for the audited drag and lost 12 to 55 m. `Q_TAILSIT_ANG_VT` 32 cures it.
4. **The simulator flew gains the aircraft did not have.** `A/A.param` was silent on them. They are written out now.
5. **The old pitch-use claim (0.50) had left out the return to hover** and the worst run of its own round (0.72). Two parameters bring every phase under 0.60 (D-295).
6. **Every pitch gain margin since T-089 was about 12 % too high, every roll margin about 12 % too low.** The model did not count the 17 deg lean of the motors. With the right factor the pitch margin was 1.86 at 88 Hz against 2.0 (the model had said 2.67 for the D-286 aircraft and 2.09 for today's). The 2.13 and 2.119 in the older papers are roll margins. A slower D filter brings it to 3.01 (D-296). The 5 % roll gain cut of D-282 was not needed; it stays.
7. **The autopilot learns its hover throttle, and a stick mark moves with it** by up to 7 %. The value is now learned once and then locked (D-296). The thrust of the forward transition no longer comes from a stick mark at all: a script sets it from the hover throttle it has just measured (D-307).
8. **The fence holds only under two conditions:** the pilot keeps the laps centred on home, and the transition goes into the wind. Drifting laps reached 287 m, a transition with the wind behind 252 m. The autopilot then flew home and landed.
9. **Every simulated flight before the last round was armed too early.** The simulator armed after 30 s with the arming checks off, while the autopilot was still on its backup position estimator. It changed to the main one 51 to 64 s after the start, in the air. The target position jumped by half a metre and the aircraft leaned to 40 deg in a steady hover (`T402_hold180`). The real aircraft refuses to arm like that ("not using configured AHRS type", ArduPlane 4.7.3 `AP_AHRS.cpp` pre_arm_check). The simulator now waits as the aircraft does (T-403), and the last round is flown that way. In the flights with a transition the change came 20 s or more before the switch to forward flight, so their results do not rest on it; lean figures of earlier hover flights do.

## Statements of mine that were wrong

- "Worst motor time 0.45 s": it was 0.70 s. The script had left out a flight phase.
- "The failsafe loses about 10 m": that was the commanded descent.
- "Two changes cure all four fails", later "three" and "six": it takes seven (`docs/audits/2026-12-24-T354-phase-limits.md`).
- "After the hand-over the motors only push" and "no limit was loosened": both wrong. The motors still steer, and I had used 1.0 s there instead of 0.5 s.
- Two throttle ranges, 1.26 to 1.40 and 1.19 to 1.32 x weight: withdrawn. The first was flown with the balance point in the centre, the second was the asked thrust, not the flown one. Valid: 1.30 to 1.44.
- "Weaker pitch gains (x 0.85) cure the margin": dropped, they made the swing worse.
- "The wind from the left is worse than from the right": it was only the draw of the gusts.
- The fence claim had left out the flights that crossed the fence.
- At one point 31 solver processes ran on 20 cores, over the agreed limit. Those flights were stopped and flown again.
- 32 of 40 runs of one set were refused because a CAD comment was edited while they ran. Flown again.
- "If the height reads low, the other two conditions still protect": in the hand-over they did not.
- The Corolla does not fit (an earlier draft said 0.4 in to spare). The slack is not +2 days.
- "2.04 kg, 6 of 6 pass": true, but with one gust pattern per case. More patterns found a miss in about 1 return of 10, at the predicted mass too, when the drag is high. Cured by D-298, then flown again.
- "The highest mass that passes on a fresh pack is 2.12 kg": it is 2.08 kg. "The 135 flights of the predicted aircraft passed": 7 touched down at more than 0.5 m/s and one took 27.0 s to 1.3 Vs. "Two of 39 heavy flights missed a limit": five did.
- The cause I gave for the high motor time in the return (a gust drops the nose) was wrong: the nose drops in every return. What 55 % lacked was climb: the aircraft sank, and the height controller added thrust on all motors at the same moment (D-298).
- "The low-battery landing turns into the wind by itself, 12 of 12": it does not. It hands over in whatever bank and direction it has.
- "The side speed at touchdown is inside what the feet hold": only on ground with low friction. With the friction of asphalt one flown touchdown fell over in the load model.
- The break-off limits on the flight card (18 deg/s, 15 deg, 20 m/s) are passed by nearly every normal flight. I had left them there without checking.
- "Every flight cruised at 18 m/s": the autopilot flew 18.5 from the centred stick and ignored the setting (D-300).
- "The wind limit is 4 m/s", later 2.5 m/s: the simulator had blown the same wind at every height. With the wind growing with height 2.0 passes for a flight with a transition.
- "A hover-only flight may fly in 4 m/s": nobody had flown its way home after a fence breach. It leaned 48 deg there; the slower way home stays under 40 at 2.5 m/s. "At 3 m/s it passes" was wrong too: 8 of 36 flights lean more, up to 55 deg (T-400 M3, T-402, T-403, T-405).
- "The way home as a hover passes": only in 2.0 m/s of wind, at the first speed I chose.
- "A fence at 200 m stays quiet in a normal flight", "a fence at 235 m holds": neither left room on both sides (T-401).
- "Never exceed 24 m/s": 24 is the design speed; the limit is 21.6.
- "No flight with a good sensor was stopped by the guard": one was, with the first waiting time of 1 s (`T397_lap2_a0_s3`). It is 2 s now.
- "Seven days of slack", then "five": three, with the hover limit of 2.5 m/s (T-405).
- "The wing does not stall from 1.28 x weight on": true for the first eight flights, the ninth to twelfth had one with high drag. Without a cure the window was 1.30 to 1.37 (`2026-12-24-T409-entry-thrust.md`).
- "The entry window meets +-5 %, 1.28 to 1.42 at 9 deg per second": withdrawn half an hour later. I had flown the lower edge with one gust pattern and without the forward balance point. The window now is 1.30 to 1.44 at 14 deg per second with 3 deg of pitch trim and a fresh pack (same page, sections 7 to 11).
- "The entry window holds from 1.30 to 1.44 on a pack of 15.45 V": the lower edge then missed 1 flight in 39 and the upper edge 3 in 4 (T-418, T-419). A hand on the stick does not hold it. The script does (`2026-12-24-T421-entry-by-script.md`).
- "The motors stay at 0.74 or more after the hand-over": 0.72 in five of six flights, one short dip to 0.10 in the sixth.
- "Throttle set at 1.38 x weight, window to 1.46": the tenth flight at 1.46 missed. 1.37 and 1.44 now.
- "After a lost radio the automatic landing leans 42 to 57 deg": that was the nose still coming up out of the nose-down phase. My script starts the return phase 4 s too early there. The real lean is 7.5 to 19.4 deg.
- "Three flights show 26 to 29 A in a motor": the peak does not exist. The script divided the current of one moment by the command of the next.
- "The new script passes its tests": they compared text and never ran it. The version the reviewer rejected fails 20 of the 48 cases that the test had then (63 now).
- "The arm tube at the hub pins has 5 to 8 % left in a propeller strike": that was the printed hub. The drawn aluminium hub leaves 67 % even at the edge itself (`2026-12-24-T346-structure-reruns.md` section 10).
- "With a sensor that reads low the aircraft leaves the fence": in five flights it was my simulated pilot, who never finished a wide turn (`2026-12-24-T413-low-sensor.md` section 3).
- "A sensor that dies on the way home is covered": on the last landing script that test did not happen. Flown again with a fence breach alone (same page).
- "51 flights of the round miss a line": 57. The height line was written for 6 s after the switch to cruise, my script stopped reading at the first hover mode (T-429 M4).
- "The distance of the two late break-offs is only information": no, 225 and 226 m are fence misses (T-429 M2).
- "One flight landed after a lost GPS": it took off again by itself and flew 1,114 m away (T-429 M1).
- "With a wing tip into the wind none of the landings by hand falls over": true for the first 40, wrong for the next 40 (5 of 120 in the end).
- "No script change is needed for an early break-off": I had flown it only at the predicted balance point. At the forward limit it was three times worse.
- One flight set was flown on the first landing script, which then failed its review. The final round was flown again on the second one.
- "223 of 223 flown": 19 flights of the last supplement never took off and 2 turned at the wrong place, because my list carried a stray line-end character. My check stripped that character and did not see it. The 21 were flown again (`2026-12-25-T430-supplement.md`).
- "An airspeed of 12 to 17 m/s right after the change is normal, anything else: break off": in the last round 80 of 507 good flights would have been broken off for nothing, 369 with a tube that reads 6 % high (T-433 F1). The line is gone.
- "The flight that got 334 m away had lost its radio and comes back": neither. It crossed the fence, then its airspeed sensor died, and it landed 332 m from home.
- "With the Alabama hover power the cruise time is at worst 2 % short": worked out before the hover budget grew from 128 to 137 s. It is 9 % short at high drag, and 16 % with 3 % more mass as well.
- "The landing is flown by the script": in the simulation yes, but no lever on the transmitter started it (T-434 G1).
- "One lever movement gives a hover wherever the other lever stands", "no FN7b flight used position 2", "the stall reading is at most 0.4 % too high": three sentences of my first version of the lever page, all corrected (T-436 F7, F8, F12).

## Waiting on Dillon

1. **Flying field.** It decides the Remote ID module (an FAA-recognized field frees $40.78) and whether 350 m around home can be kept clear of people, cars and buildings (a circle 700 m across, about 38 ha). A normal flight stays inside 191 m; the rest is for a flight with several faults at once near the 215 m fence (it lands there, up to 332 m from home; farthest point 334 m: fence crossed, then the airspeed sensor dies) plus a margin. A smaller field needs a smaller fence and shorter laps, flown again in the simulator.
2. **Registered owner and legal steps** (D12).
3. **First order, $699.76.** The radio, the cells and the flight controller ride along so that TP-1 can run. Prices of the Amazon, Zoro, Harbor Freight and eBay lines and the wire quote W07 need a hand read first.
4. **If prices rise by more than $0.46,** may the third servo go? **Answered, AM-467: yes.** It stays in the list until a price rise needs the money.
5. **Veto or accept:** the landing script (D-294), the control settings, the throttle window and the wind angle (D-295, D-296), the forward CG limit (D-293), the mission (D-290), the mass limit and the fresh-pack rule (D-297), the throttle in the return (D-298), the position hold (D-299), cruise speed, bank, fence, start point and wind limits (D-300), the airspeed guard and the way home as a hover (D-301), cruise throttle, fence in the circle down, entry window, assist speed and pitch trim (D-302 to D-306), the script that flies the change to forward flight and the second condition in A-P3 (D-307), the still-air rule for the first level flight (D-308), the hover after a lost GPS (D-309), the later hand-over after an early break-off (D-310), the corrections after the last review (D-311).
6. **Schedule: how many flight mornings a week can the four book, and when does the main order go out?** (Rewritten 2026-12-26, T-439. AM-467: 40 team hours a week is a minimum and not a cap, and no test flight is cut for the hours.) One crash is in the plan; without a crash in brackets.
   - **5 mornings a week:** ends 27 April, 3 days before the deadline (9 April). 51 team hours a week for flying, 61 in the hover weeks with the repair set: 12.7 and 15.3 h per person. Windy mornings called off the evening before: 41 and 53, or 10.4 and 13.4 h per person. Each person at the field on 3.8 mornings a week.
   - **4 mornings a week:** ends 11 May, 11 days late (21 April, 9 days early). 41 and 50 team hours a week: 10.2 and 12.5 h per person, or 8.3 and 11.0. Each person on 3 mornings a week.
   - **4 mornings and still in time with a crash:** only if everything is ordered by 8 January and the team works 50 h a week or more until the first hover (30 April, 0 days left; with 60 h 25 April). That puts the main order, $995.50, before TP-1 has shown the thrust, and it works only if nothing is back-ordered.
   - **What limits the plan now:** the calm mornings, not the hours. Up to 80 h a week more hours alone do not save 4 mornings with a crash. Next come the class timetables (not known, 06:45 to 10:15) and the day of the main order: each day it slips moves the end by a day.
   - A case with a crash needs a repair set by 10 March and a room for glue while Jacobs is closed. All EST: `redesign/qp/A/SCHEDULE-A.md`, "The options".
7. **Jacobs:** do they supply the end mills, the boring head and the ShopBot cutters? Ask before the main order.
8. **Two risks after a lost GPS.** (a) The landing by hand can fall over (about 1 in 16 cannot be excluded). Fly with it after the practice landings of TEST-PLAN steps 5a and 5b (recommended), or fly forward flight only in less wind. **Answered, AM-467: fly after the practice landings.** (b) **GPS and radio lost together: nobody can steer the aircraft, and it can come down outside the clear circle.** That is a risk for people who are not on the team, so it is your decision, not ours. **One way to contain it is worked out on paper (2026-12-26, T-441): the script brings the aircraft down where it is, and it is probably damaged. By calculation that is up to 317 m from home if it only goes with the wind, and 356 to 389 m if its own motion from the recordings lasts, against a clear circle of 350 m. In 1.0 m/s of wind it is 263 to 337 m. The first two flights are flown (AM-468): it came down 346 m from home in 2.0 m/s of wind and 244 m without, but the motors stopped 7.9 and 2.3 s after the touch, line 2 s. By calculation the worst moment of a lap ends 357 to 370 m away in 2.0 m/s of wind. With a corrected script and your motor line of 5 s two more flights kept every line (AM-471, T-450): 346 m in 2.0 m/s and 283 m in 1.0 m/s of wind. Then the gaps of the script were closed and the other 21 flights flown (AM-472, T-452): 19 keep every line, two with the radio lost 3 s before the GPS came down 377 and 373 m from home. By calculation that order gives up to 444 m from a normal lap in 2.0 m/s of wind (EST), more from an aircraft already past the fence. Open: ask for a clear circle of 400 m when the field is chosen, or accept the rest; and whether the script is ever taken onto the aircraft. Done: the flight card warns against SB down while SC is up, because the motors can go to idle there, also with today's aircraft (AM-473, D-313)** (`2026-12-26-T452-both-lost-21-flights.md`, `2026-12-26-T450-both-lost-radio-contact.md`, `2026-12-26-T441-gps-and-radio-lost.md`, `2026-12-26-T444-both-lost-two-flights.md`). A field with nobody around it lowers the risk in any case.
9. **The airspeed sensor:** calibrate it on a pole from a car on a closed lot before the first level flight, or fly the first level flight in still air with the uncalibrated sensor. **The pole is not in the budget (corrected 2026-12-26, T-440; the papers said $0):** $26.27 are missing and $0.46 are left. Even without the third servo it is $10.39 short; a $10.19 set with spare wood would fit then, but the servo's money is also the only buffer for price rises. It gains about 1.6 days (`2026-12-26-T440-airspeed-pole.md`).
10. **The car:** try a 0.95 x 0.50 x 0.39 m cardboard box in it.

## Not done, and why

- **Film:** not rendered again, and its own flights not flown again. It waits for your go. It still shows the aircraft of 21 December.
- **Three simulated failures have no cure:** GPS and radio lost together (a trial script to contain it kept every line in 19 of 21 simulated flights, the other two landed outside the clear circle, T-452; it is not on the aircraft); `entry.lua` killed without a chance to clean up in the 3 s before the hand-over; an airspeed sensor that reads 20 % low or worse at the first switch to cruise (11 to 19 m of height, lowest point 32 m).
- **Not flown in the simulator:** a second transition in one flight, a restart of the autopilot in the air, a radio lost in the 1 s climb before the nose comes down, a nose that comes up faster than the model, a GPS position that jumps while the receiver still reports a fix.
- **`T426s_gps_calm`** (one flight of a trial set) ran out of time and was not repeated.
- **Not in the CAD:** the mass of the Remote ID module (5.2 g); the length of the airspeed probe and the inner diameter of the rib tube are to be measured on arrival.
- **Four old tests of the K09 aircraft fail** (`redesign/fusion/tests/test_framework.py`: `test_datums_and_stations`, `test_skeleton_passes_strict`, `test_skeleton_rollup_is_the_allocations`, `test_transport_also_contacts`). They failed before this work and concern the former design.
- **CLAUDE.md status paragraph:** a new text is prepared (`docs/audits/2026-12-25-claude-md-status-text.md`) and not written; that file is yours.
- **Arm tube, shear between the layers where the glue ends: not verified.** No allowable exists, and the calculated value at the edge grows with every finer mesh (15 to 19 MPa half a millimetre away, 38 at the edge, propeller strike). The coupon test TP-5 decides it before the cage is glued; its load now covers the strike.

## Reviews

| Batch | Report | Result |
|---|---|---|
| Parts list, first | `docs/audits/2026-12-24-T330-review-1-bom.md` | FAIL, 4 blocking; fixed |
| Parts list, second | `docs/audits/2026-12-24-T344-review-2-bom.md` | FAIL, 1 blocking; fixed |
| Parts list, third | `docs/audits/2026-12-24-T348-review-3-bom.md` | FAIL, 0 blocking, 4 major; fixed |
| CAD batch | `docs/audits/2026-12-24-T349-review-cad.md`, `-T349b-review.md` | FAIL, then 10 of 14 closed; the rest fixed |
| Wire rule | `docs/audits/2026-12-24-T350-review-same-part-wire.md` | PASS; 9 of 9 remarks closed |
| Mission, drag, schedule | `docs/audits/2026-12-24-T342-review.md` | FAIL, 3 blocking; fixed |
| Table columns | `docs/audits/2026-12-24-T353-column-check.md` | FAIL; script replaced |
| Results script and landing script | `docs/audits/2026-12-24-T353b-review.md` | FAIL, 5 blocking; both rewritten |
| Second landing script, results scripts | `docs/audits/2026-12-24-T355-review.md` | script PASS; tables FAIL, 2 blocking; fixed |
| Aircraft settings, landing in wind, card | `docs/audits/2026-12-24-T385-review.md` | FAIL, 3 blocking, 5 major; each closed one by one in `2026-12-24-reviews-closed.md` |
| Files before round FN6 | `docs/audits/2026-12-24-T400-pre-round-review.md` | 3 blocking, 16 major; closed, same page |
| Files of round FN6 | `docs/audits/2026-12-24-T404-round-files-review.md` | 0 blocking, 7 major; FN6 was then stopped for a cure; answers in `-T404-answers.md` |
| Judging rules and round scripts | `docs/audits/2026-12-24-T408-rules-review.md` | 5 blocking, 4 rules rejected; changed |
| The same, second look | `docs/audits/2026-12-24-T410-second-look.md` | 4 blocking, 3 rules rejected; changed |
| The same, third look | `docs/audits/2026-12-24-T417-third-look.md` | 1 blocking; rules signed |
| The same, fourth look | `docs/audits/2026-12-24-T420-fourth-look.md` | 2 blocking; rule signed |
| Script for the change to forward flight | `docs/audits/2026-12-25-T422-entry-script-review.md` | REJECT, 1 blocking; fixed; rules R30 and R31 signed |
| The fixes to that script | `docs/audits/2026-12-25-T423-entry-fix-check.md` | REJECT, 1 blocking (a fault nobody had seen); fixed; second look PASS |
| Roll check, wind of the first level flight, early break-off, landing without GPS, GPS lost | `docs/audits/2026-12-25-T429-round-review.md` | 5 major; all fixed, page `2026-12-24-reviews-closed.md` |
| The same, second look, and the files of the supplement | `docs/audits/2026-12-25-T431-second-review.md` | PASS WITH FIXES on five of six points, PASS on one; the two that touch the flights fixed before them, the rest in the texts |
| **The whole batch, last look** | `docs/audits/2026-12-25-T433-final-review.md` | PASS WITH FIXES: 0 blocking, 5 major, 9 minor. Table recomputed and equal, no hidden miss, judging rules signed. The faults were in the card, the pre-flight list and the test plan; all 14 fixed (D-311) |
| **The fixes after it, the card read as a pilot, the rest of the test plan** | `docs/audits/2026-12-25-T434-fix-check.md` | The 14 fixes PASS. Card and test plan NOT PASS: 2 blocking (the landing was on no lever; no rules for turning propellers), 9 major, 8 minor, all older than the fixes; closed by D-312 and the flights of T-435 |
| **The levers, the stall test, the closures of T-434** | `docs/audits/2026-12-25-T436-lever-review.md` | NOT PASS: 3 blocking (propellers fitted on a live aircraft before the stall test; "home" is forward flight after a stopped script and in a landing that began by itself), 7 major, 6 minor. All 16 closed: one constant in `landing.lua`, 25 flights for it, 19 for the stall test, the rest in the texts |
| The 16 fixes, second look | `docs/audits/2026-12-25-T437-second-look.md` | Script and 44 flights PASS, all numbers equal. Papers: 0 blocking, 1 major, 7 minor; all fixed in the texts |
