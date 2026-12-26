# The entry thrust: the wing stalls at the lower edge of the window (T-409)

## 1. What was found

Finding B2 of the review T-408, checked again here from the logs. The flight card allows a thrust of 1.22 to 1.37 times the weight for the switch to forward flight. **At 1.22 the wing goes through a stall in every flight.** When the aircraft passes its stall speed the angle of attack is still 20 to 23 deg; the simulated wing gives its most lift at 12.3 deg. It stays over 12.3 deg for 1.25 to 1.6 s.

| Entry thrust / weight | Flights read | Over 12.3 deg after the stall speed | Highest angle, deg | Longest, s |
|---|---|---|---|---|
| 1.16 to 1.20 | 14 | 14 | 24.6 | 1.70 |
| 1.22, trials | 38 | 38 | 23.4 | 1.65 |
| 1.22, round FN6 | 12 | 12 | 22.9 | 1.60 |
| 1.24 | 7 | 7 | 21.5 | 1.40 |
| 1.25 | 4 | 4 | 19.2 | 1.05 |
| 1.26 | 10 | 2 | 16.3 | 0.50 |
| 1.285 | 4 | 0 | 9.9 | 0 |
| 1.30, trials | 22 | 0 | 11.5 | 0 |
| 1.32 to 1.40 | 43 | 0 | 11.4 | 0 |

Source: `sitl/runs/T366_*`, `T371_*`, `T372_*`, `T377_*`, `T379_*`, `T380_*`, `T401_*`, `FN6_*`, `case.fwd.csv`; from the moment the airspeed first reaches the stall speed after the FBWA command until 4 s after "Transition FW done". `FN6_cg30.35_high` at 1.30 goes over 12.3 deg later, after the switch to cruise (T-407).

**Why no line saw it.** Weak thrust gives a flat path: the aircraft is fast enough to fly before the nose is down. The aircraft keeps climbing at 0.6 m/s or more, so the simulator shows no loss of height. The simulated wing cannot drop on one side; the real one can. The old lift line cannot show a stall, and the angle line that replaced it opened 0.1 to 0.25 s after the wing had come back.

**What follows:** 1.22 is not a usable lower edge. Up to 1.26 it can stall, so the window has to start higher, and it needs a higher upper edge to stay wide enough for the pilot (requirement: at least +-5 %).

## 2. Rules, written at 18:05, before the first of these flights was started

84 flights, `T352_tip/run_t409.sh`, with `TRIM_THROTTLE` 67 and the landing script with the quiet fence:

| Group | Flights | Entry thrust | Conditions |
|---|---|---|---|
| lo | 40 | 1.25, 1.26, 1.27, 1.28 | 1.981 and 2.02 kg; still air, and 2 m/s at the hand from 340, 0 and 20 deg; at 1.27 and 1.28 also CG 24.0 and 30.35 mm, high drag, and the side CG limits |
| hi | 32 | 1.40, 1.42, 1.44 | the same; at 1.40 and 1.42 also the CG limits, low drag, and the side CG limits |
| pre | 12 | 1.22, 1.24, 1.37 | the pilot climbs for 1.5 s instead of 1.0 s before the switch |

1. **The angle of attack is judged from the moment the airspeed first reaches the stall speed after the FBWA command until the first hover mode. Limit 12.3 deg, no time allowed over it.**
2. The new lower edge is the lowest value at which every flight of that value and of every higher value passes every line that counts.
3. The new upper edge is the highest value at which every flight of that value and of every lower value down to the lower edge passes every line that counts.
4. The window is wide enough if upper / lower is at least 1.105 (+-5 %). If it is not, the requirement is reported as failed, and cures are compared; the line is not moved.
5. The longer climb is taken only if the window without it is too narrow.
6. The chosen edges, not only the middle, are flown again in round FN7 with every group that used 1.22 and 1.37.

## 3. Results (84 flights, all exit 0, 18:56)

Judged with `T353_table/judge409.py` (the rules of the final round, versions of 18:37).

| Entry thrust / weight | Flights | With a miss | What misses |
|---|---|---|---|
| 1.22, 1.24 (climb 1.5 s) | 8 | **8** | angle 19.1 to 22.0 deg |
| 1.25 | 8 | **8** | angle 12.7 to 19.9 deg |
| 1.26 | 8 | **5** | angle 15.4 to 18.2 deg; the other three 9.6 deg |
| 1.27 | 12 | **1** | angle 15.6 deg (2.02 kg, still air); the others 9.2 to 9.9 deg |
| 1.28 | 12 | **1** | angle 14.1 deg (**high drag**, 1.981 kg, still air); the others at most 9.8 deg |
| 1.30 (41 in T-407, 55 in FN6) | 96 | 0 at the entry | 12 of them with high drag, highest 11.2 to 12.5 deg, and that after the switch |
| 1.37 (climb 1.5 s) | 4 | 0 | |
| 1.40 | 12 | **3** | motor 2 at 0.85 or more for 1.3 and 1.45 s (limit 0.5), wind from 340 deg, 1.981 kg; height lost after the switch 10.2 m (limit 10), CG 24.0 mm |
| 1.42 | 12 | **2** | motor 2 at 0.85 or more for 2.1 and 2.15 s, the same two cases |
| 1.44 | 8 | **2** | motor 2 at 0.85 or more for 1.45 and 4.85 s |

- **What the angle line catches.** In every pitch-over the wing starts past its stall angle while the motors carry the weight. The question is whether the flow is back before the aircraft is as fast as the stall speed. With enough thrust it is, and the angle at that moment is 6 to 7 deg. With too little the nose hangs at 27 to 30 deg, and the angle at that moment is 13 to 22 deg for 0.05 to 1.4 s. No flight lies in between. At 1.25 all are on the wrong side, from 1.26 to 1.28 some are, and which side a flight lands on is partly chance.
- **The upper edge is a slow slope.** At 1.40 motor 2 stands at 0.849 for the first 3 s, the four together at 0.80. A little more thrust pushes it over the line for as long as the nose comes down. No motor reaches full.
- **All misses on the motor line are on a used pack (14.92 V at rest).** The flights with 2.02 kg start with 15.45 V (rule D-297) and stay under the line up to 1.44.
- The longer climb does not help: at 1.24 the angle still reaches 19 deg. Rule 5: not taken.

**Verdict by the rules of section 2: 1.28 is not clean, so the lower edge is the next value that was flown without a miss, 1.30. The upper edge is under 1.40; the highest value flown without a miss is 1.37. 1.37 / 1.30 = 1.054, that is +-2.6 %. The requirement A-P3 (+-5 %) is not met with the settings of today.** The line is not moved. Cures: section 4.

## 4. Cures for the narrow window, rules written at 19:00, before the first flight

| Cure | What changes | What it could cost |
|---|---|---|
| fresh | every forward transition starts with at least 15.45 V at rest (3.86 V per cell). Today this holds only above 1.99 kg | no second transition late in the same pack. The mission has one, early in the flight |
| r9 | nose comes down at 9 deg/s instead of 10 (`Q_TAILSIT_RAT_FW`) | about 5 m more height; T-109 rejected it when the start was at 50 m (peak 100.7 m), it is at 35 m now |
| r8 | 8 deg/s | about 10 m more height, climb limit 60 m |
| r9f, r8f | both | both |

118 flights, `T352_tip/run_t412.sh`: lower edge at 1.22 to 1.28 (fresh pack alone: 1.28 and 1.30), upper edge at 1.37, 1.42 and 1.44, still air and wind from 340, 0 and 20 deg, 1.981 and 2.02 kg, high drag at the lower edge, CG 24.0 mm with two gust patterns, side CG limits and low drag at the upper edge.

1. Every line of the final round counts, also climb (60 m) and highest point (100 m).
2. Edges as in section 2, rules 2 and 3. An edge counts only if every flight at it passes, in T-409 and T-412 together for the same settings.
3. A cure is enough when upper / lower is at least 1.105.
4. If more than one is enough, the one with the fewest changes is taken, in the order of the table. "Fresh" alone uses the flights of T-409 with 2.02 kg as well, they had the same pack.
5. If none is enough, the requirement is reported as failed and the window that was flown goes on the card, for Dillon to accept or not.
6. The chosen edges are flown again in FN7 with every group.

Not taken without a flight: turning the nose so that the wind never comes from the left (it would clear the motor line at 1.42, but the wind swings more than the 20 deg that would be left); moving parts to bring the side CG from 4.2 mm to 0; a script that sets the thrust instead of the pilot (it removes the error of the hand, not the error of the thrust itself).

## 5. Results of the cures (118 flights, all exit 0, 19:53)

| Cure | Lower edge | Upper edge | Upper / lower | Misses at the edges |
|---|---|---|---|---|
| none | 1.30 | 1.37 | 1.054 | see section 3 |
| fresh pack | 1.28, 7 of 7 | under 1.42 | not enough | 1.42: height lost 10.4 m (limit 10), CG 24.0 mm. 1.44 passed 8 of 8, but rule 3 of section 2 asks for every value below it too |
| 9 deg/s | 1.28, 7 of 7 | 1.37, 8 of 8 | 1.070 | 1.26: 6 of 7 over the angle line |
| 8 deg/s | over 1.28 | 1.37, 8 of 8 | not enough | 1.28: 15.8 deg with high drag |
| **9 deg/s and fresh pack** | **1.28**, 7 of 7 | **1.42**, 8 of 8 | **1.109** | none |
| 8 deg/s and fresh pack | over 1.28 | under 1.42 | not enough | 1.42: climb 60.7 to 63.9 m (limit 60), highest point 100.004 m (limit 100) |

**Taken by rule 4: nose down at 9 deg/s (`Q_TAILSIT_RAT_FW` 10 -> 9) and a fresh pack, at least 15.45 V at rest, for every forward transition. Window 1.28 to 1.42 x weight, set at 1.35, that is +-5.2 %. A-P3 asks for +-5 %: met, with almost nothing to spare.** The lower edge was flown on the used pack, which is the harder case.

- The motor line is no longer a miss anywhere on a fresh pack: 0.35 s at most (limit 0.5).
- Slower pitch-over does not move the lower edge, but it costs height: 55 m of climb at 1.42 (limit 60), 92 m highest point (limit 100), 10.5 to 11.1 s to 1.3 x stall speed.
- **Thin: height lost after the switch, 9.26 of 10 m at CG 24.0 mm.** Two flights with 10 deg/s missed this line (10.2 and 10.4 m). It moves by about 1 m from one gust to the next, so more gusts may find a miss at 9 deg/s too. Section 6.

## 6. Height lost after the switch: trial and rules, written at 19:55, before the first flight

Cause of what is left after `TRIM_THROTTLE` 67: in the second between the hand-over and the switch FBWA holds the nose at 0 deg. In level flight the wing needs about 7 deg. So the aircraft already sinks at 1 to 2 m/s when CRUISE starts, and the nose is still on its way down to -6 to -9 deg.

Cure to test: `PTCH_TRIM_DEG` 3 or 5 (now 0). FBWA then holds the nose 3 or 5 deg up with a centred stick. 36 flights, `T352_tip/run_t414.sh`, all with the cure of section 5 and `Q_ASSIST_SPEED` 10 (T-413): 0, 3 and 5 deg at 1.28 and 1.42; CG 24.0 mm with four gust patterns; CG 30.35 mm with high and low drag.

1. Every line of the final round counts.
2. A value is taken if none of its 12 flights has a miss and the most height lost is 9.0 m or less (10 % left). If both do it, the smaller one.
3. If neither does it, the setting stays 0 and the height lost stays a named thin margin, or a named miss if one of the flights with 0 misses.

## 7. Results of section 6 (36 flights, all exit 0, 20:26)

| `PTCH_TRIM_DEG` | Most height lost at the switch, m (10) | Lowest speed / stall speed (1.00) | Highest angle after the stall speed, CG 30.35 mm, high drag (12.3) | Flights with a miss |
|---|---|---|---|---|
| 0 | 9.6 | 1.02 | 11.2 | 2 of 12 |
| 3 | **6.2** | 1.01 | 12.0 | 1 of 12 |
| 5 | 5.2 | **0.98** | 12.1 | 4 of 12 |

- The trim does what it should: at 3 deg a third less height is lost. At 5 deg the aircraft gets too slow in one flight.
- **The lower edge of section 5 does not hold.** At 1.28 with CG 24.0 mm and the second gust pattern the wing stays stalled: 15.2 to 16.4 deg in 2 of 4 flights without trim, 1 of 4 with 3 deg, 2 of 4 with 5 deg. Section 5 had flown CG 24.0 mm at the upper edge only. **The verdict "A-P3 is met" of section 5 is withdrawn.**
- **By rule 3 of section 6 the setting would stay 0**, because 1 of the 12 flights with 3 deg has a miss. That miss (16.4 deg at 1.28) comes from the entry thrust, not from the trim: the same flight misses with 0 deg too. So 3 deg is kept as a fixed condition of the next trials, and those have to confirm it (review T-417, T3).
- Side effect of the setting: the horizon on the ground station sits 3 deg lower in forward flight (`ArduPlane/GCS_MAVLink_Plane.cpp:140`, version 4.7.3).

**Cause of the edge** (`T414_p0_1.28_cg24_a0_s1` and `_s2`, same thrust, other gusts). The nose follows its command in both, 10 deg per second (here 9). The flight path does not. In the good flight the angle of attack stays at 9 to 13 deg from 2 s on. In the other it is at 19 to 25 deg from the start, the stalled wing carries less, the path drops further, and that keeps the angle high. Two stable paths, chosen in the first 2 to 3 s at 4 to 7 m/s. Angle of attack is nose minus path. The path can only fall as fast as gravity allows, so **a faster nose makes the angle smaller**, a slower one larger. The trials of section 5 agree: at 1.26 the wing stays stalled in 5 of 8 flights at 10 deg/s and in 6 of 7 at 9 and 8. Going from 10 to 9 was the wrong direction for this edge. It was chosen for the height lost at the upper edge, which the trim now cures.

## 8. Third trial: faster pitch-over, rules written at 20:28, before the first flight

`Q_TAILSIT_RAT_FW` 10, 12 and 14 deg/s, all with 3 deg of trim, a fresh pack and `Q_ASSIST_SPEED` 10. 99 flights, `T352_tip/run_t415.sh`. Lower edge at 1.26, 1.28 and 1.30 in the seven cases that stall first: CG 24.0 mm with three gust patterns, high drag in still air, CG 30.35 mm with high drag and wind, 2.02 kg, and the plain case. Upper edge at 1.44 and 1.46 in the six cases that came closest to a line there.

1. Every line of the final round counts.
2. Lower edge: the lowest value at which all seven flights pass, and all flights of every higher value too. Upper edge: the highest at which all six pass, and all of the lower one too.
3. A rate is enough at upper / lower of 1.105 or more. If more than one is enough, the one with the wider window is taken; if two are equal, the one nearer to today's 10.
4. The taken rate is then flown at the edges and the mark with the cases of both edges and three more gust patterns (at least 30 flights) **before** the full round starts. Section 5 showed that one gust pattern per case is not enough for an edge.
5. If none is enough, A-P3 is reported as failed with the widest clean window, for Dillon to decide.

## 9. Results of section 8 (99 flights, all exit 0, 21:23)

Flights with a miss, of 7 at the lower values and of 6 at the upper ones:

| Pitch-over, deg/s | 1.26 | 1.28 | 1.30 | 1.44 | 1.46 | Clean window | Upper / lower |
|---|---|---|---|---|---|---|---|
| **10** | 4 | 3 | **0** | **0** | 3 | **1.30 to 1.44** | **1.108** |
| 12 | 4 | 1 | 0 | 1 | 3 | 1.30 to under 1.44 | not enough |
| 14 | 1 | 1 | **0** | **0** | 3 | 1.30 to 1.44 | 1.108 |

- Lower edge: the angle of attack. Under 1.30 the wing comes down stalled in the second gust pattern, with high drag and at 2.02 kg.
- Upper edge: motor 2 with wind from 340 deg, 0.7 to 1.65 s at 0.85 or more. At 1.44 it is 0.45 s at most in the clean rows (limit 0.5).
- **The cause of section 7 is right, but it explains only part.** A faster nose gets the wing out of the stall earlier: at 14 deg/s none of the CG 24.0 mm flights misses, down to 1.26. It does not keep the wing out of the stall on the way: before that moment the angle is still 20 to 22 deg at 1.26 and 1.28. From 1.30 on the wing is not stalled at any rate (10 to 13 deg, one flight 16). **What decides is the thrust.** That is why the edge is at 1.30 for all three rates.
- At 14 deg/s what is left under 1.30 is one case, aft CG with high drag, over the line by 0.1 and 0.3 deg after the switch.

**By rule 3 the rate stays at 10 deg/s** (equal windows, the one nearer to today). Window 1.30 to 1.44, mark 1.37, +-5.1 %.

**Thin at 10 deg/s:** angle of attack 12.2 of 12.3 deg (1.30, CG 30.35 mm, high drag), motor time 0.40 of 0.50 s, window 1.108 against 1.105.

## 10. Confirmation, rules written at 21:24, in the minute the first flights started, before any had finished

Rule 4 of section 8: 39 flights at 1.30, 1.37 and 1.44 with three gust patterns that none of the trials above used (`T352_tip/run_t416.sh`), at 10 deg/s. The same 39 at 14 deg/s as the reserve.

1. All 39 flights at 10 deg/s without a miss: the window is taken as D-304 and goes into FN7.
2. A miss at 10 deg/s and none at 14: 14 deg/s is taken.
3. A miss at both: A-P3 is reported as failed. The rate with fewer misses is installed with the widest window in which no flight of any trial missed.

## 11. Results of section 10

| Pitch-over | Flights at 1.30 with a miss | at 1.37 | at 1.44 |
|---|---|---|---|
| 10 deg/s | **2 of 18** | 0 of 6 | 0 of 15 |
| 14 deg/s | **0** of 18 | **0** of 6 | **0** of 15 |

Both misses at 10 deg/s have high drag and the third new gust pattern, 0.5 to 1.3 s after the switch to CRUISE: `T416_v10_1.30_cg30_high_a0_s6` 12.7 deg (limit 12.3), `T416_v10_1.30_high_a340_s6` 0.992 x the stall speed (limit 1.00).

**This is not the stall of section 7.** The wing is not stalled at the hand-over (6 deg). The motors fall from 0.68 to 0.50 for 0.4 s and to 0.11 for 0.1 s at the switch, and the aircraft is only 1 m/s over its stall speed there. The 0.4 s are the throttle stick: the simulated pilot centres it in the same moment as he moves the mode switch, and the autopilot takes over 0.4 s later (`2026-12-24-T407-cruise-switch.md`, section 1).

**By rule 2 of section 10 the pitch-over goes to 14 deg/s** (`Q_TAILSIT_RAT_FW` 10 -> 14).

**But 14 deg/s does not cure the dip; that it passes here is partly luck.** The six flights at 1.30 with high drag, same gusts, side by side:

| Pitch-over | Lowest speed / stall speed, mean (range) | Highest angle, mean | Height lost, mean |
|---|---|---|---|
| 10 deg/s | 1.022 (0.992 to 1.05) | 11.2 deg | 3.8 m |
| 14 deg/s | 1.023 (1.0025 to 1.05) | 11.2 deg | 4.3 m |

The means are the same. With a scatter of about 0.02 from gust to gust, roughly one flight in nine at this corner would fall under 1.00 (EST, normal distribution), at either rate. What 14 deg/s really gives is the way out of the stall under 1.30 (section 9). The dip itself has to be cured at its cause, which is what section 12 tries.

**Thin at 14 deg/s:** speed after the switch 1.0025 x the stall speed (`T416_v14_1.30_cg30_high_a0_s4`), angle 12.2 of 12.3 deg (`..._s5`), height lost 8.75 of 10 m (`T416_v14_1.44_cg24_a0_s6`). Motor time 0.15 of 0.50 s here, 0.45 s in section 9.

## 12. How much depends on the throttle stick? Rules written at 21:52, before the first flight (T-418)

If a limit is missed because of 0.4 s of hand timing, "mode switch first, then the stick" is no cure: nobody holds 0.4 s by hand (conductor, 2026-12-24). In CRUISE the stick does nothing (`FLIGHT_OPTIONS` 8, `ArduPlane/navigation.cpp:162`). So the pilot could also leave it alone.

78 flights (`T352_tip/run_t418.sh`) at the pitch-over rate section 11 gives. The pilot centres the stick 1 s before, 0.5 s before, with, 0.5, 1, 2 or 5 s after the switch, or never before the next hover. Seven cases at 1.30 (both misses among them), two at 1.37 and four at 1.44. Four more flights have the airspeed tube come off 1.5 or 4 s after the switch while the stick is still up, because then the script goes to the hover by itself with the stick asking for a climb.

1. Every line of the final round counts. The worst value over all timings is reported, whatever is chosen.
2. **No miss at any timing:** the timing does not matter. The card says "leave the stick where it is until the aircraft is level in cruise, then centre it", because that takes the hurry out of the step.
3. **Misses only when the stick moves with or before the switch, none from 0.5 s to never:** the same card step. The report says as a finding that moving the stick too early costs the margin, with the worst case and the range that passes.
4. **Misses at later timings too:** the lower edge does not hold. A-P3 is reported as failed.
5. The four flights with a dead sensor have to pass every line for "never" or "5 s" to be allowed on the card.

FN7 flies the timing of the card. Its table states the timing as an assumption in the header.

## 13. Results of section 12

78 flights, all finished (22:20). Judged flight by flight in `A/mechanism/out/T353_table/t418_judged.txt`.

Worst value over the cases; limits: speed over stall speed at least 1.00, angle at most 12.3 deg, height lost at most 10 m.

| Entry thrust | Stick centred, s after the switch | Flights | Lowest speed / stall speed | Largest angle, deg | Height lost, m | Flights that miss one of these three |
|---|---|---|---|---|---|---|
| 1.30 | -1 | 7 | **0.877** | **14.1** | 8.1 | 7 |
| 1.30 | -0.5 | 7 | **0.931** | **12.8** | 6.9 | 7 |
| 1.30 | 0 | 7 | 1.010 | 11.9 | 6.2 | 0 |
| 1.30 | 0.5 | 7 | 1.010 | 10.4 | 5.9 | 0 |
| 1.30 | 1 | 7 | 1.010 | 11.0 | 5.5 | 0 |
| 1.30 | 2 | 7 | 1.020 | 11.1 | 5.5 | 0 |
| 1.30 | 5 | 7 | 1.010 | 11.1 | 6.0 | 0 |
| 1.30 | never | 7 | 1.030 | 10.3 | 5.6 | 0 |
| 1.37 | -1 | 2 | **0.929** | **13.8** | 7.6 | 2 |
| 1.37 | 2 / never | 4 | 1.080 | 9.9 | 5.7 | 0 |
| 1.44 | -1 | 4 | **0.953** | **13.3** | 8.2 | 3 |
| 1.44 | 2 / never | 8 | 1.160 | 9.6 | 7.5 | 0 |

**The timing does matter, in one direction.** A stick centred half a second or more before the switch misses in 19 of 20 flights, also in the middle and at the upper edge of the window. FBWA is still flying then, and in FBWA the stick is the throttle: the motors go to half. From the switch on it makes no difference to the pass: 0 to 5 s and never all stay inside, with 1.01 as the lowest speed.

**Card step (rule 3):** "Switch to CRUISE. Leave the throttle stick where it is until the aircraft is level in cruise. Then centre it." This takes the timing out: with 2 s and never there is no miss that comes from the stick at 1.30, 1.37 or 1.44. 5 s was flown at 1.30 only (T-419 flies it at 1.37 and 1.44). The four flights with a dead airspeed tube and the stick still up go to the hover and pass every line (rule 5).

**What it does not do:** it does not lift the lowest speed clear of the line at the high-drag corner. The mean there goes from 1.026 (stick with the switch) to 1.040 (5 s) and 1.052 (never), scatter 0.013 to 0.027, five flights each. Section 14 decides.

**Two other things in these flights:**

- *A false peak.* Three flights show 26 to 29 A in a motor winding (limit 24.9) for one log step, 0.4 s after the switch. It does not exist. The log held the commanded output and the current of the real one, which follows 0.04 s later. When the command falls from 0.75 to 0.11 in one step, the judging divided the old current by the new command. In that step the bus current falls from 5.5 to 3.3 A and the winding current from 7.0 to 4.8 A (EST, worked back from the log by review T-420). The plant now logs the winding current itself (`iw1` to `iw4`, `A/sitl/a_plant.py`), and the judging uses it (rule R29). The physics did not change.
- *A real miss at the upper edge.* `1.44_m2_a340_s1` with the stick at 2 s holds motor 2 at 0.85 or more for 0.70 s (limit 0.5). It happens 1 to 3 s after the nose starts down, before the hand-over, so the stick has no part in it. The same conditions gave 0.40, 0.45 and 0.45 s in three other flights. **So 1.44 with a pack of 15.45 V does not hold, and A-P3 is open again.** Rules 5 and 6 of section 14 deal with it.

## 14. When is the dip cured? Rules written at 21:59, before any result of section 12 (T-419)

A clean set is not enough at this corner (section 11). So the cure is judged by the mean and the scatter as well.

**The corner:** 1.30 x weight, high drag, CG 30.35 mm with wind from ahead and CG as drawn with wind from 340 deg, gust patterns 1 to 6. Twelve flights for each setting.

**Second possible cause (conductor, 2026-12-24): the throttle the speed controller starts from.** The high-drag flights above already start at 70 (`env7.sh`: the first-flight reading for that drag), not at 67, and dip all the same. The log speaks against this cause: 0.6 s after the switch the controller is already at its ceiling (0.83 to 0.84). It is flown anyway: 67, 70, 72 and 74 with the ceiling at 74 (`T352_tip/run_t419.sh`), with the stick timing section 13 gives.

**What a start that is too high does at low drag:** 30 flights at 1.37 and 1.44 with a start of 63 (right), 67, 70 and 72: airspeed against 21.6 m/s, height gained, highest point against 100 m. **First level flight** (ceiling 70, drag not known yet): 16 flights with a start of 67 and 70, high and low drag.

1. **Cured** means: no miss in the twelve flights, and the mean of the lowest speed is at least two standard deviations over 1.00 x the stall speed (then about 1 flight in 40 at this corner would fall under it, EST), and the same for the angle under 12.3 deg.
2. If the stick step alone cures it, the start throttle stays tied to the reading of the first level flight, as it is (D-302).
3. If a higher start is needed or clearly helps (mean higher by more than one standard deviation), the card value becomes the reading plus that difference, provided no low-drag flight misses a line. The value for the first level flight is then chosen for high drag.
4. If neither cures it, the lower edge goes up: 1.32 and 1.34 are flown with the same twelve cases, and the edge is the lowest value that meets rule 1. The window that leaves is reported, and A-P3 as failed if it is under +-5 %.

**Added at 22:27, after section 13 and before the first flight of T-419: the upper edge.** One case at 1.44 (2.02 kg, wind from 340 deg, gust pattern 1) was flown four times under the same conditions and held motor 2 at 0.85 or more for 0.40, 0.45, 0.45 and 0.70 s. The limit is 0.5 s. All of it happens before the hand-over, so before any stick or start throttle matters. The motor output sits at 0.849, right under the line, and noise does the rest. 18 flights:

5. The limit stays 0.5 s. Two cures are compared in the same case, four flights each: a fuller pack (15.65 V at rest instead of 15.45; the same thrust needs less output) and a lower edge of 1.43.
6. The fuller pack is taken if no flight at 1.44 is over 0.25 s, half the limit, in four repeats, five more gust patterns and four flights with CG 24.0 mm. Otherwise the upper edge becomes 1.43 or lower. A full pack has about 250 mAh of its 2,800 used at this point (`2026-12-24-T370-mass-limit.md`, line 82), so 15.65 V costs the mission nothing; the figure on the card is the one the screen shows in the hover.

The stick is centred 5 s after the switch in all flights of T-419, as section 13 says.

## 15. Results of section 14

112 flights, all finished (23:05). Flight by flight: `A/mechanism/out/T353_table/t419_judged.txt`. The hand sets the thrust, the stick is centred 5 s after the switch.

**The dip at 1.30, high drag, twelve flights for each start throttle** (ceiling 74):

| Start throttle | Lowest speed / stall speed, mean | Scatter | Lowest | Mean clear of 1.00 by | Largest angle, deg | Flights that miss |
|---|---|---|---|---|---|---|
| 67 | 1.047 | 0.027 | **0.997** | 1.7 standard deviations | 11.1 | 1 |
| 70 (the reading for that drag) | 1.044 | 0.022 | 1.010 | 2.05 | 11.2 | 0 |
| 72 | 1.048 | 0.020 | 1.010 | 2.4 | 10.9 | 0 |
| 74 | 1.042 | 0.019 | **0.999** | 2.2 | 11.3 | 1 |

- **The start throttle is not the cause.** The means are the same within 0.006, a third of the scatter.
- **By rule 1 the dip is cured with the stick step and the start at the reading (70), by a hair:** no miss, 2.05 standard deviations where 2 are asked. Before (section 11, stick centred with the switch) it was 1.25. At this corner about 1 flight in 50 would still fall under the stall speed (EST, normal distribution; 1 in 10 before).
- **Too high a start does no harm at low drag:** 30 flights, no miss. The airspeed goes up to 21.4 m/s with a start of 72 and a ceiling of 74 (limit 21.6), 20.5 with the right values. Highest point 75 m.
- **First level flight** (ceiling 70, drag not known): 16 flights with a start of 67 and 70, no miss.

**The upper edge** (2.02 kg, wind from 340 deg, limit 0.5 s with a motor at 0.85 or more):

| Entry thrust, pack at rest | Flights | Time at 0.85 or more, s | Flights that miss |
|---|---|---|---|
| 1.44, 15.45 V (sections 9, 13) | 4 | 0.40, 0.45, 0.45, 0.70 | 1 |
| 1.43, 15.45 V | 4 | 0.40, 0.70, 0.70, 0.70 | 3 |
| 1.44, 15.65 V | 13 | 0 in all | 0 |
| 1.46, 15.65 V | 1 | 0 | 0 |

- **1.43 on 15.45 V does not hold either.** The upper edge is lower than both.
- **The fuller pack looks better than it is.** The plant takes 3 % off the thrust for warm motors only under 15.5 V at rest (`A/sitl/a_plant.py:76`, `run_fwd.py:107`). At 15.65 V that loss is gone in the model, on the aircraft it is not. So the 13 clean flights do not prove the fuller pack (rule 6 not met). They have to be flown again with the 3 % kept (key `hot=0.97`).

**Verdict: the hand on the mark does not meet A-P3 (+-5 %) with a pack of 15.45 V.** From 1.30 up to something under 1.43 is less than +-4.8 %. The next step is not another edge but the script that takes the hand out (`2026-12-24-T421-entry-by-script.md`).
