# T-353: every printed or stored column checked against its requirement

Fresh reviewer (Agent Standard v0.2), 2026-12-24, 03:15 to 03:30. Read only; no simulation started. EST = estimate.
Paths: `A/` = `redesign/qp/A/`, `T336/` = `A/mechanism/out/T336_sims/`, `T352/` = `A/mechanism/out/T352_tip/`, `REQ` = `A/REQUIREMENTS-A.md`, `GEN` = `A/proofs/gen_params_a.py`, `WP5` = `docs/audits/2026-12-22-WP5-simulation-plan.md`.
"Own value" = computed by my own code from `sitl/runs/<tag>/case.fwd.csv`, `case.csv` or the stored result rows, without calling the script (exceptions are named in the last section).

## Verdict: FAIL

- The 15 deg basis of pitch use is now right in all three T-336 scripts. The arithmetic of most columns is right.
- **20 of 55 rows are WRONG:** a flight phase is left out, a speed is read after contact, a limit is not applied, or the column does not measure what the limit is about.
- Some of them hide a result that fails its limit (B1 to B3 below). B4 is about the cases behind a right column.
- **Landings that end more than 45 deg from upright: 13 of 229** touchdowns under 3 m/s sink (03:25:31, 810 run folders). The stored "1 of 193" is out of date.

## Table

| # | Script | Column | Meant to show | Requirement and limit (file:line) | Verdict | Own value / script | Fix |
|---|---|---|---|---|---|---|---|
| 1 | table_fin.py | peak | Highest point | 100 m: A-P3 (REQ:27), WP5:26 | OK | FIN_tr136 80.2 / 80.2 | none |
| 2 | table_fin.py, limits_t336.py | far | Farthest point from home | 240 m: A-P24 (REQ:71, GEN:165), WP5:30 | OK | FIN_batL_w270 286.3 / 286.3 | Mark the 6 runs flown with the altitude fence only |
| 3 | table_fin.py | use | Pitch use | 0.60 of 15 deg: A-P11 (REQ:44, GEN:150) | **WRONG** | Whole flight, FIN_batL_w000 0.792 / 0.34 | Covers FBWA and laps only. Print the largest of all phases |
| 4 | table_fin.py | back | Pitch use, back-transition | Same 0.60: WP5:27 | **WRONG** (rounding) | FIN_cg260 0.6047 / 0.6; FIN_cg3035_NP43 0.6023 / 0.6 | Compare before rounding, print 3 decimals |
| 5 | table_fin.py | elev | Largest elevon angle | Stop 20 deg (A-P11, REQ:44) | **WRONG** | FIN_batL_w000 15.6 / 8.2 | FBWA and laps only. Use the whole flight |
| 6 | table_fin.py | umax | Highest motor output | 0.85 for 0.5 s at most: A-P8 (REQ:40, GEN:156-157) | **WRONG** | FIN_tr147 0.982 / 0.863 | Prints `back_u_max`. Use the whole flight and add the time |
| 7 | table_fin.py | Vmin | Lowest pack voltage | No limit on this value. Failsafes 14.4 / 14.0 V (`A/A.param`:304-305) | OK | FIN_tr136 13.62 / 13.62 | Rename "pack V": it reads like airspeed |
| 8 | table_fin.py | Wh | Energy, whole log | None on this value | OK | FIN_tr136 14.73 / 14.73 | none |
| 9 | table_fin.py | low | Lowest height before the descent | 20 m, only in `T336/run_final.sh`; no requirement found | **WRONG** | FIN_tr136 33.9 / 35.9 | Stops at the CRUISE switch. Run it to the descent; write the 20 m down |
| 10 | table_fin.py, analyse_t336.py | touch vz vh | Sink and side speed at touchdown | Sink 1.2 m/s (SITL-FLIGHT.md:25), drift 0.5 m/s (FLIGHT-CARD-A.md:36) | **WRONG** | FIN_cg3035 sink 0.30 / 0.14 upward; FIN_tr147_wind drift 0.34 / 0.32 | Read after contact. Use samples before contact (row 40) |
| 11 | table_fin.py | lean at the end | Upright after landing | No tip-over (SITL-FLIGHT.md:25) | OK | FIN_batL_w090 0.1 / 0.1 | none |
| 12 | table_fin.py | events | Fence, failsafe, "Land complete" | No fence event (WP5:26) | OK | FIN_batL_w180 breach at 92.7 s / same | "Land complete" is not "upright" |
| 13 | analyse_t336.py | r_actual | Entry thrust over weight | 1.33 W: A-P3 (REQ:27) | OK as a number | FIN_tr136 1.325 / 1.325 | In-flight thrust. The 1.33 line is static thrust (`2026-12-24-T336-simulator.md`:63). Rename |
| 14 | analyse_t336.py | fail_pitch_use, fail_u_max | Failsafe flight | 0.60; 0.85 | **WRONG** | FIN_batL_w180 0.671 / 0.06; 0.925 / 0.747 | Still starts at the battery warning. Same fix as `limits_t336.py` |
| 15 | analyse_t336.py | runout_m | Distance flown on after the failsafe | 110.2 m in CL-A-FENCE (REQ:71, GEN:255) | **WRONG** | FIN_batL_w090: 85.3 when the fence turned it / 247.8 | Counts the flight home. Stop at the turn; report the farthest point beside it |
| 16 | analyse_t336.py | roll_first_60deg_s | Bank change of 60 deg from the reversal | 1.7 s: A-P11 (REQ:44, GEN:149), D-255 | OK | FIN_roll100 1.05 / 1.05 | none |
| 17 | analyse_t336.py | roll_minus30_to_30_s | Bank change of 60 deg | Same 1.7 s | **WRONG** | 1.05 / 0.81 | Leaves out 0.25 to 0.30 s of delay. Not the D-255 definition: delete |
| 18 | analyse_t336.py | roll_rate_peak | Roll rate | 44.8 deg/s (GEN:150) | OK | FIN_roll100 89.7 / 89.7 | none |
| 19 | analyse_t336.py | lean_max_after_touch | Largest lean after contact | None (row 11 decides) | OK | FIN_tr147_wind 11.0 / 11.0 | none |
| 20 | analyse_t336.py | cruise W, V, s, output, alpha, elevon, all Wh columns | Cruise state | None on these values | OK | FIN_tr136 288 W, 18.6 m/s, 39.6 s / same | none |
| 21 | limits_t336.py (03:17) | use15 | Pitch use per phase | 0.60 of 15 deg | OK | FIN_batL_w180 "fail" 0.671 / 0.67 | Print 3 decimals (row 4) |
| 22 | limits_t336.py | elev, sat | Elevon peak, time at the stop | 20 deg | OK | FIN_batL_w000 15.6, 0.0 s / same | none |
| 23 | limits_t336.py | umax, vbus | Highest output, pack voltage there | 0.85 | OK | FIN_batL_w000 0.885, 13.88 V / same | none |
| 24 | limits_t336.py | ge85 | Longest time a motor is at or above 0.85 | 0.5 s: A-P8 (REQ:40), A-P20 (REQ:59); 1 s in transition (SITL-FLIGHT.md:25) | **WRONG** | FIN_cg260_wind one motor 3.15 s / 6.15 s | Counts "some motor", not "one motor". Take the longest per motor. Pass or fail does not change |
| 25 | limits_t336.py | full | Time at full output | None allowed: A-P8 (REQ:40) | **WRONG** (basis) | FIN_tr136_fresh cap 0.938, 0 s / threshold 0.995, 0 s | On a fresh pack 0.995 can never be reached. Use `spin_max_entry`. No value changes |
| 26 | limits_t336.py | phases | All flight time | All of the above | **WRONG** (small gap) | 33.0 to 76.5 s and 97.3 to 99.3 s not covered | See "New version of limits_t336.py" |
| 27 | limits_t336.py | V, alt, vbus, ipack, wind (JSON) | State in the phase | None | OK | FIN_batL_w000 34.6 A, 5.4 m/s / same | none |
| 28 | run_case.py | lean_max | Hover lean | 40 deg (GEN:155, WP5:29); 45 at 7 m/s (REQ:40) | OK | FIN_belly5 27.4 / 27.4 | none. No run at 7 m/s exists in the round |
| 29 | run_case.py | u_max, t_ge85_s | Motor output in hover | 0.85, 0.5 s (REQ:40) | OK | FIN_h60s3 0.797, 0 s / same | none (sum of time, so on the safe side) |
| 30 | run_case.py | t_cap_s, t_cap_run_s | Time at full output | None allowed (REQ:40, GEN:158) | OK, old basis | 0 / 0 | 0.895 is the retired cap; the cap here is 1.0. On the safe side |
| 31 | run_case.py | t_floor_s, t_floor_run_s | Time at the lowest motor output | No requirement | **WRONG** | Floor 0.23 (`A/A.param`:84) / 0.16 | Can never count anything. Use `Q_M_SPIN_MIN` or delete |
| 32 | run_case.py | yaw_err_max, rms | Heading held | +-10 deg from edge-on: A-P8a (REQ:41) | OK as a number | FIN_h60s3 9.3 / 9.3 | Error from the starting heading, not from edge-on (30 deg more in the h60 runs). Say so |
| 33 | run_case.py | pos_err, alt_dev | Position hold | No requirement | OK | FIN_h70 1.09 from 8 s, 1.20 from 0 s / 1.09 | The first 8 s of wind are left out. Lean and output are the same with them |
| 34 | run_case.py | wind_ms, u_min, u_mean_max, diag_spread | State | No requirement | OK | FIN_belly5 7.33 / 7.33 | none |
| 35 | fwd_sum.py | pitch_use_15 | Pitch use (CL-A-PITCH-USE) | 0.60: REQ:44; window in TEST-PLAN-O4B.md:208 | **WRONG** (window) | D286_Z5: 0.457 / 0.46, and **0.865** in the back-transition / not shown | Add the back-transition; delete pitch_use_20 and pitch_use_25 |
| 36 | fwd_sum.py | p_peak_deg_s | Roll rate | 44.8 deg/s (GEN:150) | **WRONG** | Log is already in deg/s: about 61 / 3,489 (T293_roll) | Remove `math.degrees` in line 127. No claim uses it |
| 37 | fwd_sum.py | sink_ms, lateral_speed_ms | Touchdown speeds | 1.2 and 0.5 m/s | **WRONG** | T293_land4e2: sink 0.31, side 0.72 / 0.15, 0.63 | Read after contact. `sink_peak_last1s_ms` (0.31) is right |
| 38 | fwd_sum.py | t_cap_run_s | Time at the cap | A-P8 | OK, old basis | not recomputed | As row 30 |
| 39 | fwd_sum.py | tipped_over | Fell over | No tip-over (SITL-FLIGHT.md:25) | OK | T293_land4e2 upright / False | none |
| 40 | touchdowns_t352.py | sink, v_narrow, v_wide, lean | State just before contact | Drift 0.5 m/s (FLIGHT-CARD-A.md:36) | **WRONG** in 33 of 229 runs | FIN_tr136 sink 0.30 / -0.04 | The foot touched between two samples. Use the median of the samples 0.1 to 0.3 s before |
| 41 | touchdowns_t352.py | lean_n | Lean toward the drift | T-352 rule | OK | Sign checked with nose direction times velocity: T352_f0b -18.4 / -18.4, T352_fS0 +18.3 | none |
| 42 | touchdowns_t352.py | lean_end, lean_max_after | Fell over | No tip-over | OK | T352_f0b 179.7 / over 45 | File: see M7 |
| 43 | tipsim.py, map_t352.py | tilt, v | Drift speed that tips the aircraft | 25 deg end tilt (own number) | OK | Hand, motors cut, no lean: 1.29 / 1.33 m/s | none |
| 44 | margin_t352.py | ratio, "ok" / "FAIL" | Distance from tipping | 1.22 (`2026-12-24-T352-tip-over.md`:8) | **WRONG** | 5 of 13 fallen runs come out at 1.48 or more, so "ok" | See B2 |
| 45 | land_t337.py | stroke | Pad crush | 22 mm: A-P13 (REQ:46), WP5:31 | OK | 21.08 at 27.04 mm, 21.38 at 21.57 mm / same | none |
| 46 | land_t337.py | n | Load factor | 12 g: A-P5, A-P13 (REQ:30, 46) | OK | 10.64 / 10.64 | none |
| 47 | land_t337.py | tilt | Upright at the end | 3 deg: TEST-PLAN-O4B.md:99, `landing_a.py`:213. No requirement row; "no recorded basis" (`2026-11-20-landing-demand-rootcause.md`:99) | OK | 2.79 and 2.89 / same | Add it to REQ with a reason |
| 48 | land_t337.py | rib RF | Fin-rib strength | 1.0 (TEST-PLAN-O4B.md:99) | OK | 2.40 / 2.40 | Not the governing row: at x2.23 the ribs are at 1.011 (`2026-12-24-T337-landing.md`:21). Say so in the print |
| 49 | land_t337.py | peak foot force, PASS | Load on the frame | 56 N (TEST-PLAN-O4B.md:99) | **WRONG** | 59.0 to 59.5 N / "PASS" | The check runs only with a measured pad curve. Always run it |
| 50 | summary_t347.py | vib_fc, worst | Vibration at the flight controller | 30 m/s2: A-P10 (REQ:43, GEN:163) | OK (code read) | 25.35 with 60 of 432 cases / not stored yet | none |
| 51 | summary_t347.py | gain margins | Rate-loop gain margin | 2.0, modes +-20 %: A-P10 (REQ:43) | OK (code read) | Lowest 2.094, roll, 60 cases / not stored yet | none |
| 52 | summary_t347.py | PASS / FAIL on a part sweep | Result | Same | **WRONG** | 60 of 432 would print PASS | Print "-" until all 432 are in |
| 53 | trim_t351.py | g to lose the margin, % | Room before the CG passes 26 mm | 26 mm: A-P4 (REQ:28, GEN:140) | OK | Motors 20.4 g, 6.6 % / same | From the tray end. From the stop where the pack is flown it is **15.7 g**: print both |
| 54 | trim_t351.py | ballast g per mm | Fin-tube ballast | A-P4 | OK | 6.54 / 6.5 | none |
| 55 | trim_t351.py | centre of the rest, growth lines | Where added mass may sit | A-P4 | OK | 32.28 / 32.3 mm | none |

Wrong rows: 3, 4, 5, 6, 9, 10, 14, 15, 17, 24, 25, 26, 31, 35, 36, 37, 40, 44, 49, 52.

## New version of limits_t336.py (03:17)

- **The change is right.** FIN_batL_w180 and FIN_allfs_w now show pitch use 0.67 and 0.66, output 0.925 and 0.928, 0.70 and 0.65 s at or above 0.85. My own values are the same.
- **Still in no phase, all 33 runs:** from arming to the FBWA switch (climb, hover and the 1 s throttle hold in QSTABILIZE). Highest output there 0.884; 0.55 s at or above 0.85 in the three 1.47 W wind runs. That is over 0.5 s and is not printed.
- **Still in no phase, three roll runs:** 2 s between the laps and the roll test. Pitch use 0.27, output 0.79. No limit is touched.
- Nothing after contact is counted. In the runs that fall over, the motor command is still 0.55 to 0.73 one second after contact.
- Line 3 still says "fail (failure to ground)". It now starts at the end of the laps.

## Findings

### Blocking

**B1. Pitch use fails in every back-transition, and two of them print as 0.60.**
- All 17 back-transitions of the FIN round are over 0.60: 0.602 to 0.718.
- Four of ten failsafe runs are over too: 0.792 (FIN_batL_w000), 0.742, 0.671, 0.660. `table_fin.py` shows none of these four.
- The committed claim CL-A-PITCH-USE (0.50, PASS) covers only the forward transition and five chosen runs. In the same D286 round the back-transition reached **0.865** (Z5, Z5_lua, Z5b), and gust or doublet runs at the flying CG reached 0.71 (RQ4), 0.67 (RQ4b) and 0.603 (RQ5b).
- WP5:27 sets the same 0.60 for the back-transition. Decide if A-P11 covers it. Then the claim uses the worst run or says what it leaves out.

**B2. The tip-over margin calls runs "ok" that fell over.**
- 13 runs fell. I read the tipping speed for each from the stored map (friction 0.7, 0.9 and 2.0, the lowest).
  - 5 get a ratio of 1.48 to 3.6, so "ok": T352_f0, f0b, fV0, fVS0, cS0_s1.
  - 4 are flagged correctly: b180_s4, b45_s2, cS180_s1, fS0.
  - 4 touch down with more than 20 deg of lean, outside the map: b0_s2, b180_s1, b180_s3, cV180_s1.
- Reason: the model has no wind after contact and lets the motor lift fade. In the fallen runs the motor command is still 0.55 to 0.73 a second after contact, against 0.36 to 0.48 in the runs I looked at that stood.
- The rule cannot be used as a pass. Use "ends upright in the simulator" first and the ratio as information.

**B3. The motor-output limit is broken in the transition, and `table_fin.py` hides it.**
- "umax" prints the back-transition only. In the entry the output reaches 0.94 to 0.98.
- 26 of 31 entries are at or above 0.85 for more than 0.5 s. The three 1.47 W runs into 4 m/s wind stay there 2.85 to 3.15 s on one motor. That fails the 1 s transition line too (SITL-FLIGHT.md:25).
- A-P8 is written for hover and loiter. Rule which line applies to the transition, and write it in REQ.

**B4. The landing cases do not cover the touchdowns that are simulated.**
- Side speed 0.65 m/s came from "0.63 m/s seen at touchdown" (WP5:18). That was read after contact. Before contact the same run (T293_land4e2) had **0.72 m/s**.
- The largest now is 0.91 m/s (T352_e90_s8), then 0.84 and 0.76. Six runs are over 0.65.
- The landing cases lean 10 deg at most. 41 of 225 touchdowns lean more; an upright one had 29.2 deg (Z5_b0).
- Stroke has 0.62 mm left at 0.65 m/s (21.38 of 22 mm). Run the true side speed and lean before using it as a pass.

### Major

- **M1. Two of the wind failsafe runs do not test a low battery in cruise.** FIN_batL_w180 and FIN_allfs_w crossed the fence at 92.7 s and flew home. The battery warning came at 163.4 s, in hover 0.6 m from home. The tail-wind case is still untested.
- **M2. Five failsafe runs leave the 240 m fence:** 287.4 (allfs), 286.3 (w270), 251.6 (w180), 251.2 (allfs_w), 243.6 m (w090). CL-A-FENCE says 227.4 m with a run-out of 110.2 m. FIN_batL_w090 breaks that bound.
- **M3. Touchdown speeds are read after contact** in `analyse_t336.py`, `table_fin.py` and `fwd_sum.py` (rows 10, 37). `touchdowns_t352.py` is better but wrong in 33 of 229 runs (row 40). A sink of 0.02 goes into the margin as 0.05 instead of 0.30.
- **M4. `land_t337.py` prints PASS with 59 N** against the 56 N line. The T-337 report names this; the script does not.
- **M5. `limits_t336.py` "ge85" mixes motors** (row 24) and misses the throttle hold before FBWA.
- **M6. `runout_m` counts the flight home** (row 15). It must not feed CL-A-FENCE.
- **M7. `touchdowns.json` was overwritten at 03:19** by a run with a tag prefix. It held one touchdown when I read it, so the 193-run set was no longer in it. It was written again at 03:26 and now holds 4 touchdowns, 4 under 3 m/s, 0 of them over 45 deg. Write a separate file per prefix.

### Minor

- m1. `fwd_sum.py` roll rate is 57.3 times too high in 17 stored `sum.json` files (3,489 to 7,173 deg/s). CL-A-ROLL-141 used another script and is not affected.
- m2. `run_case.py` motor floor 0.16 is below `Q_M_SPIN_MIN` 0.23.
- m3. "full" at 0.995 ignores the scheduled cap (0.938 on a fresh pack).
- m4. Limits without a requirement row: 3 deg tilt, 20 m lowest height, 1.22, 25 deg for "tipped".
- m5. Two stated limits have no run in this round: 45 deg lean at 7 m/s, and the 8 m/s gust to survive (both A-P8).
- m6. The forward stop CG (21.57 mm) and the flying CG (27.04 mm) are kept apart in every table I read. FIN_tr136_fwd is the only forward-stop run in the FIN tables and its name says so.

## Landings that did not stay upright

Own rule: first foot contact after the aircraft was above 5 m; largest sink in the last second under 3 m/s; final angle from upright over 45 deg.

| Time | Run folders | Touchdowns under 3 m/s | Ended over 45 deg |
|---|---|---|---|
| 03:18:54 | 790 | 213 | 6 |
| 03:23:12 | 806 | 225 | 13 |
| 03:25:31 | 810 | 229 | **13** |

- The 13: T352_b0_s2, b180_s1, b180_s3, b180_s4, b45_s2, cS0_s1, cS180_s1, cV180_s1, f0, f0b, fS0, fV0, fVS0.
- All in 4 m/s wind from belly, back or 45 deg. None with the wind along the span (80 to 100 deg).
- No run ends between 10 and 45 deg. All 13 end near 180 deg, because the simulator has contact only at the four feet.
- Seven more runs hit the ground at 10 m/s or more and are left out as crashes, not landings.
- An automatic landing does not turn the aircraft edge-on. A-P8a allows belly-on only to 3 m/s (REQ:41).

## Validators and process

- `python -I tools/ledger_audit.py`: 126 requirements, 340 tasks, 0 errors.
- `run_all.py`, the CAD gates and `bom_a.py` were not run: the brief forbids the first, and no part or price is in scope.
- There is no `plans/agent-log.jsonl` here (hooks not adopted, `LOCAL.md`), so agents, models and steps cannot be listed.
- Process miss: T-353 had no row in `docs/task-ledger.md` at 03:25.
- Process miss: `limits_t336.py` was changed during its review. I checked the new version.

## Could it be simpler

- Three scripts compute the same columns from the same log with three definitions. Keep `limits_t336.py`, add the touchdown block, and delete the overlap in `analyse_t336.py` and `table_fin.py`.
- Print the limit and pass or fail next to each value, compared before rounding. This error would then have shown at once.

## Not checked

- `margin_t352.py` was not run (it simulates). Its verdict on the fallen runs comes from the stored map. For a lean away from the drift I used the map value at zero lean as the lower bound, and the map's lowest sink (0.31 m/s) for all.
- The landing, tip-over and vibration models were not re-run. I recomputed the summaries from their stored rows, plus one hand estimate of the tipping speed.
- For row 26 I executed the script's own phase lines to find the gaps. Summary T-347 has no stored output yet, so rows 50 to 52 are my value and a reading of the code.
- Not recomputed: the oscillation columns, fail_profile, fail_to_ground_s, the "alt" gain margin, the hinge and handover columns of `fwd_sum.py`, `cures_t352.py`.
- Simulator positions and elevon angles are the true ones. The autopilot sees its own estimate. I did not compare the two.
- D286 hover runs, and any run added after 03:25:31.
