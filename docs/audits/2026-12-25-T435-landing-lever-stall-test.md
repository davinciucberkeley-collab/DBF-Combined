# Landing on a lever, home out of any landing, stall test, propeller rules (T-435, T-436, 2026-12-25)

Closes the findings that needed a flight. From `docs/audits/2026-12-25-T434-fix-check.md`: G1 (the landing was on no lever), G5 (RTL passed on the ground), G10 (no flown stall procedure). From `docs/audits/2026-12-25-T436-lever-review.md`: F3 (home out of a landing that began by itself), F6 and F8 (stall test flown as written, reading window). `A/` = `redesign/qp/A/`, `T352/` = `A/mechanism/out/T352_tip/`. EST = estimate. Decision: D-312. Simulated only; nothing here has been tried on hardware.

## In short

- **The landing by the script now has its own place on the transmitter.** 47 flights landed that way and one by hand (lost GPS): all touch down inside every line, none falls over.
- **One lever movement, SC to the middle, always gives a hover** (except with SB on "home").
- **"Home" is a hover also in a landing that began by itself.** Until T-436 SB up in a low-battery landing was a second change to forward flight, one motor at full. 14 of 14 flights now come home as a hover.
- **The stall test TP-11 has a flown procedure.** 19 of 19 flights recover and land. Lowest height 50 m, height lost 30 m at most.
- **Out of a stall go forward, not into the hover.** The direct way to the hover cost up to 49 m of height with a weak wing.
- **The simulated wing is weaker than the one in the proof chain:** 0.54 of lift when trimmed, against 0.75. See "What this says about the model".

## The levers

The table is on the flight card, `A/flight/FLIGHT-CARD-A.md`, "The two mode levers". Which lever is where comes from one web page ([oscarliang.com](https://oscarliang.com/radiomaster-pocket), read 2026-12-25). The maker's page did not open. Check it when the radio is here.

What `A/sitl/lua/entry.lua` does with position 2 of the mode switch (`FLTMODE2`, in RAM only; `A.param` keeps 19, QLOITER):

| State | Position 2 is | Why |
|---|---|---|
| Disarmed | FBWA | tilt test of the elevons |
| In a hover for 1 s or more | **QLAND** | the landing of every simulation |
| First second of a hover, and during the change to forward flight | QLOITER | a slip of the lever must not start a landing |
| Forward flight | QLOITER | SC pulled to the middle gives a hover wherever SB stands |
| Forward flight, first time after a start with `SCR_USER2` 1 | FBWA | stall test TP-11 only |
| Script stopped by an error, or never loaded | QLOITER | no landing, no change to forward flight; land with SB up |
| Scripting stopped from outside (bench only) | the last value stays | nothing puts it back |

73 cases in `A/sitl/lua_test_entry.lua` pass (`python -B A/mechanism/out/T353_table/test_entry_run.py`). Every new case failed with the script before the change.

## Flights with the levers

Round T435: `T352/run_t435.sh`, list `T352/prep/t435_list.txt`, log `A/mechanism/out/T336_sims/sitl_T435.log`. 84 flights, all with exit code 0, files unchanged during the round. `entry.lua` 890b8e56, `landing.lua` dde7d24b, `spin_cap.lua` b94f2f71. Wind as the flight card allows. Judged with the script of the last round (`A/mechanism/out/T353_table/results_t353.py`), limits unchanged.

| Group | Flights | Result | Worst value |
|---|---|---|---|
| Laps, back to the hover, landing by lever | 14 | all lines kept | median in the turns 1.239 (line 1.21, thin), lowest moment 1.161 (1.13, thin) |
| Break-off 1, 3, 10 s after the change, on the way down, in a turn, and with SB already down; lever slips to position 2 during the change | 23 | all lines kept; the 3 slips do not finish the change, as they should | lowest moment 1.144 (1.13, thin); motor over 0.85 for 0.30 s (0.5) |
| Landing out of a hover, one go-around, GPS lost during the landing | 11 | all lines kept | side speed belly to back 0.46 m/s (0.5), along the span 0.36 (0.9), both in the one landing by hand (`T435_land_gps`); sink 0.35 m/s |
| Lift-off in QLOITER, wind from four sides | 4 | all lines kept | - |
| RTL chosen by mistake on the ground, armed, 0.5 and 3 s | 3 | **stays on the ground**, motors at idle (0.10) | elevons at their stop for 1.5 s: counted as a miss by the script, no danger |
| Stall test, first version of the end (0.5 s of fast sinking) | 29 | all recovered and landed | see below |

**What changed since round FN7b.** FN7b (809 flights) was flown with `entry.lua` 2b17fba2. The two versions differ only in what position 2 of the mode switch does. Three FN7b flights used that position in the air, in FBWA (`FN7_roll100`, `_roll100_high`, `_roll125`, the roll rate of A-P11). They stay valid, but the aircraft can no longer be put into FBWA like that. In all others the landing was a command from the ground station. The laps and break-offs above repeat 34 of its cases with the new script and give the same picture.

## Home out of a landing that began by itself

The reviewer of T-436 found it: after a low battery, or a wrong airspeed sensor on the way home, the aircraft lands straight out of forward flight. `landing.lua` then still held "not from a hover", so SB up gave RTL in **forward flight**.

**Change:** in `A/sitl/lua/landing.lua`, function `fence`, QLAND counts as a hover (one constant; flown as 2ded3064, before dde7d24b; afterwards one comment line changed, S8 of `docs/audits/2026-12-25-T437-second-look.md`: 141c78c1 now, and `entry.lua` c986ac13 instead of 890b8e56). 25 new test cases in `A/sitl/lua_test_landing_gps.lua`: 8 of them failed with the old script, all pass now. 400 random histories give the same messages and settings as before, except the four values of the way home.

Round: `T352/run_t436.sh`, list `T352/prep/t436h_list.txt`, log `A/mechanism/out/T336_sims/sitl_T436h.log`, 25 flights, all exit code 0, files unchanged.

| Group | Flights | Result |
|---|---|---|
| Old script, SB up 15 s after the landing began | 2 | **goes into forward flight:** nose down to 24 deg, one motor at full for 0.85 s, the airspeed guard stops it, it lands 123 and 154 m from home |
| New script, SB up 15 s after | 7 | comes home as a hover at 20 m from 116 to 333 m away and lands within 2 m of home. Two small misses in the braking, before SB up: one motor over 0.85 for 0.55 s (0.5), one at full for 0.05 s (0) |
| New script, SB up in the first 1 to 2 s, while the nose still comes up | 7 | the same way home, but the nose drops back once: in 6 of 7 one motor at full for up to 0.8 s (0) and over 0.85 for 0.7 to 1.25 s (0.5), lean 63 to 79 deg (40); 8 m of height lost at most, down to 41 m. **Named miss.** The card says: leave both levers alone |
| The same landings without a lever | 9 | as in round FN7b: 8 keep every line; `snx_rtl_w` (three faults in 6 s) has one motor at full for 0.25 s, a named miss since FN7b (0.05 s there) |

**Flown again (T-438, 2026-12-26):** three of the 25 flights, five times each, from a clean copy of the repository. The simulator does not fly exactly the same flight twice. `T436_home_lbd_calm_h1`, the one of the 7 early flights that was clean, tips back too in 1 of the 5 (lean 74 deg, one motor at full for 0.3 s): so the named miss belongs to all 7. `T436_home_snx_h15` has a motor over 0.85 for 0.40 to 0.55 s (line 0.5; 0.50 in the round), over the line in 2 of 5. `T436_same_snx_rtl_w` keeps its named miss in 5 of 5; its lean is 30 to 36 deg (line 40).

The pack is not enough for the long way home: 931 mAh from the fence, 1,129 to 1,256 from 285 to 333 m (these flights), 790 left at the warning. Under 420 mAh the aircraft lands where it is. In these flights the warning was set by hand on a pack with more left, so that this end was not flown.

## Stall test

Final round: tag `T436_st_*`, list `T352/prep/t436f_list.txt`, log `sitl_T436f.log`, 19 flights, all exit code 0, read by `T352/stall435.py`. Procedure: `A/TEST-PLAN-O4B.md` TP-11.

| | Value (19 flights) |
|---|---|
| Wing in the simulation, highest trimmed lift | 0.52 to 0.86 |
| Mass, balance point, drag, wind at the hand | 1.98 and 2.02 kg; 24.0 and 27.06 mm; low, middle, high; 0 and 1.0 m/s |
| Height at the start, lowest height | 78 to 80 m, **50.1 m** |
| Height lost | 18 to 30 m |
| Highest point, farthest point | 82 m (line 100), 166 m (fence 215) |
| Highest speed in the recovery | 21.05 m/s (line 21.6, thin) |
| Motor over 0.85 after the stall | 0.35 s (0.5), none at full |
| Reading against the real lift of that wing | **-3.0 to -0.5 %**, never too high |
| Flights whose reading counts (lift past its peak 0.3 s before the recovery) | 19 of 19 |

The flights go over the lines for pitch use (0.87, line 0.60), angle of attack and stall margin. That is the stall itself, and it lasts through the recovery. From the change back to the hover on every line holds, the landing included. The reading uses the true speed, acceleration and mass of the simulation; the errors of the real sensors come on top.

**What was tried and dropped:**

| Variant | Why not |
|---|---|
| Start at 65 m, straight into the hover (QLOITER) | down to **24 m** with the weak wing at 2.02 kg, one motor over 0.85 for 4.4 s (`T435a_st_w54_hi`) |
| Start at 80 m, straight into the hover | up to 49 m lost, lowest 32 m (`T435u_w54_w0_s3_q50`) |
| Throttle stick in the middle (`T435u_*_p50`, `T435t_*1500*`) | loses only 7 to 14 m, but the reading is 11.5 to 12.9 % too high: with it a wing of 0.67 would pass |
| Throttle in the middle or a little above, strong wing (`T435t_*1500*`, `T435t_w75_1600`) | no stall within 20 s; 271 to 309 m away, over the fence |
| End after 1 or 2 s of fast sinking (`T435_st_*`, `T435v_*`) | in 17 of 44 flights the lift had not passed its peak; reading up to 12.1 % too low (`T435_st_w86_calm`): a good wing could fail |
| Throttle stick first up to three quarters (`T435v_*`) | one more thing to do, no gain |
| Throttle stick to idle in 1 s (`T436t_st_*`) | it sinks before the lift peaks: 4 % too low |
| Reading from the lever on, motors still turning | with low drag up to 8.6 % too high (`T435_st_w54_lo_w`) |

## What this says about the model

- The wing in `A/sitl/a_aero.py` is set to 0.75 and carries 0.726 at most **with straight elevons**. To hold the nose up at the stall the elevons go up by 8.5 deg, and that costs lift: 0.54 is left (27.06 mm, motors off).
- The proof chain takes 0.75 for the **trimmed** wing (ASM-A-CLMAX, EST). The range from the wind-tunnel data of the section is 0.75 to 0.91 for the trimmed wing (EST, audit E1-10).
- **So all flights so far were flown with a wing that stalls at 16.3 m/s without power, not at 13.8 m/s** (1.981 kg, sqrt(2 m g / (rho S CL))). They kept their lines all the same. The error is on the careful side.
- **It is a warning too.** If the real wing were as weak as the simulated one, 1.3 x stall speed would be 21.2 m/s. TP-11 then fails, there are no mission laps, and cruise at 18.5 m/s would be only 1.13 x stall speed. The stall margins in the results tables are worked out with 0.75, not with 0.54: against its own stall the simulated wing flew the turns at 1.02 (median line 1.21) and 0.96 (lowest line 1.13), CALC of the T-436 reviewer. That it did not fall is no proof that the real one has these margins.
- Nothing was changed in the model: a stronger wing would make later rounds look better without a measurement. TP-11 decides.

## Not covered

- A nose that comes up faster or a wing that drops on one side: the model stalls both halves together. The test plan asks for small roll inputs and 80 m of height.
- A stall by mistake at 45 m with the motors at idle. In CRUISE the autopilot holds the speed. The airspeed guard goes to the hover, which costs the most height out of a full stall; it reacts after 2 s of sinking at 3 m/s or more with less than 17 m/s (`landing.lua` line 79), and the 516 flights and the wrong-sensor cases of round FN7b were flown with the weak wing.
- The lever layout on the real radio.
