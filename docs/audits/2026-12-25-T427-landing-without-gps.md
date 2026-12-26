# T-427: landing by hand after a GPS loss

2026-12-25. Asked by the conductor (04:52): put the hand landings with too much side speed through the tip-over model before the report says that none fell. One does fall.

## What was found

In the full round (FN7) the GPS goes 3 s into an automatic landing. The simulated pilot takes over in QHOVER 3 s later, at about 14 m, and lands by hand in the full hover wind: 2.5 m/s at the hand, gusts of 1.0 m/s (1 sigma). All 8 flights (`FN7_gps3_*`) touch down with 0.51 to 1.54 m/s from belly to back; the line is 0.5. Along the span they have 0.00 to 0.34; the line is 0.9.

All 16 no-GPS touchdowns went through the rigid-body landing model at seven ground frictions (`T351_trim/touch_t386.py`, output `T351_trim/touch_TGPS.json`, 1,792 cases). Lines: 22 mm of foot stroke, 3 deg of end tilt, fin-rib factor 1.0.

| Flight | Side speed belly to back, m/s | Flat side turned from the wind at the touch, deg | Friction 0.4 | 0.5 to 0.6 | 0.7 | 0.8 to 0.85 | 0.9 |
|---|---|---|---|---|---|---|---|
| `gps3_a0_s1` | 1.53 | 31 | stands | **falls over** | **falls over** | **falls over** | **falls over** |
| `gps3_a0_s2` | 0.68 | 47 | stands | stands | tilts 5 deg | **tilts 14 to 30 deg** | **tilts 43 deg** |
| `gps3_a90_s2` | 0.81 | 81 | stands | stands | stands | stands | tilts 5 deg |
| the other 5 `gps3` flights | 0.51 to 0.71 | 53 to 84 | stand | stand | stand | stand | stand |
| all 8 `gps12` flights | 0.11 to 0.33 | 60 to 86 | stand | stand | stand | stand | stand |

**So this miss is a fall in 1 of 8 landings from friction 0.5 up. A second one is over the 3 deg line from 0.7 and on its way over from 0.8.** "Practise hand landings" is no answer to it.

## Cause

The two worst landings are the two with the flat side of the wing nearest to the wind (31 and 47 deg away from it; 90 is edge-on). The flat side catches the gusts, and the pilot, who reacts 0.4 s late (EST), chases them: belly-to-back speed over the whole descent 0.51 to 0.76 m/s root mean square, against 0.23 to 0.36 in the flights within 10 deg of edge-on. In `gps3_a0_s1` the wind drops from about 3.0 to about 1.0 m/s in the last 4 s. The aircraft still leans into the wind that is gone and runs forward at up to 1.5 m/s. In `gps3_a0_s2` a gust of 4 to 4.7 m/s pushes it back during the last 3 s.

In the `gps12` flights `landing.lua` has had time to turn a wing tip into the wind before the GPS goes, and all 8 pass. In the `gps3` flights it has not finished the turn, and the simulated pilot does not finish it either. The flight card already asks for "wing edge into wind, within 10 deg, by pilot yaw" in the hover and at landing. The simulated pilot broke that rule.

## What is compared

Written 06:08, before the flights. Script `redesign/qp/A/mechanism/out/T352_tip/run_t427.sh`, 104 flights, `run_fwd_t427.py` (a copy of `run_fwd.py` with two more pilot rules; the full round keeps the unchanged file). Four wind directions, same wind and gusts.

| Version | What the pilot does | Flights |
|---|---|---|
| o | As flown: goes down at once | 8 new seeds, plus the 8 of FN7 |
| a | Holds the height, turns the nearer wing tip into the wind, then goes down. Stops 10 deg beside the wind, the most the card allows | 16, and 8 at 2.02 kg |
| a20 | The same, 20 deg beside the wind: what a poor guess of the wind costs | 16 |
| w | Goes down at once, stops with the feet about 1 m up, waits until the drift has been under 0.3 m/s for 1 s, climbs back when it grows over 0.5, lands anyway after 40 s | 16 |
| b | a and w together | 16, and 8 at 2.02 kg |
| l | As flown, in 1.5 m/s of wind at the hand instead of 2.5 | 16 |

**Rules, fixed before the flights**

1. A version is taken when it keeps side speed 0.5 / 0.9 m/s in every flight, and stands in the tip-over model at every friction from 0.4 to 0.9 in every flight.
2. The simplest one that does is taken, in the order a, w, b. For a the 20 deg flights must also stand (they need not keep 0.5 m/s).
3. When none does, the hover wind limit is lowered to what version l shows to be safe with GPS loss, or the fall stays a named risk with its share of landings. No further rule is tuned on these flights.
4. The pilot is a stand-in (EST: 0.4 s late, sees the drift exactly). A real student pilot may be better or worse. The numbers compare the rules with each other; they do not promise a landing.

## Result

104 of 104 flights ran (08:31), judged with the unchanged lines (`redesign/qp/A/mechanism/out/T353_table/final_T427.json`). Tip-over model: `redesign/qp/A/mechanism/out/T351_trim/touch_T427.json`, all 112 touchdowns at friction 0.4, 0.5, 0.6, 0.7, 0.8, 0.85 and 0.9 (12,544 cases). Its lines: foot stroke 22 mm, end tilt 3 deg, rib factor 1.0. "Falls" means that the model ends on its side, or is still going over at the end of the 1.5 s it calculates.

| Version | Flights | Over a side-speed line | Worst belly to back (line 0.5 m/s) | Worst along the span (line 0.9 m/s) | Falls in the tip-over model | Leans over the 3 deg line, does not fall |
|---|---|---|---|---|---|---|
| o, as flown | 16 | 9 | 1.53 | 0.65 | 2 (from friction 0.5 and from 0.7) | 1 (4.9 deg at 0.9) |
| l, as flown, 1.5 m/s of wind | 16 | 7 | 1.10 | 0.29 | 1 (from 0.5) | 0 |
| w, waits at 1 m | 16 | 5 | 1.57 | 0.59 | 3 (at every friction, from 0.6, from 0.8) | 0 |
| **a, wing tip into the wind** | 16 | 3 | 0.60 | 0.82 | 0 | 1 (3.3 deg at 0.9) |
| a at 2.02 kg | 8 | 3 | 0.69 | 0.55 | 0 | 0 |
| a20, 20 deg beside the wind | 16 | 5 | 0.76 | 0.66 | 0 | 0 |
| b, a and w together | 16 | 2 | 0.51 | 0.93 | 0 | 0 |
| b at 2.02 kg | 8 | 1 | 0.60 | 0.53 | 0 | 1 (4.3 deg at 0.9) |

**By the written rules**

- Rule 1: **no version passes.** Every one goes over the side-speed line in some flights.
- Rule 3, less wind: 1.5 m/s of wind with the old habit is not safe either: 7 of 16 over the line, one fall. A lower wind limit alone does not cure it, so the hover limit of 2.5 m/s stays.
- What is left is the named risk of rule 3. No further rule was tuned on these flights.

**Chosen after the results, outside rules 1 and 2: version a, as the best habit under the named risk of rule 3.** It does not keep every line (3 of 16 over the side speed, one over 3 deg), so by the rules it is not a cure (review T-429, M5). Requirement A-P9 (side speed 0.5 / 0.9 m/s "in every landing, automatic or by hand", `redesign/qp/A/REQUIREMENTS-A.md`) is **not met** for a hand landing without GPS. Hold the height, turn the nearer wing tip into the wind to within 10 deg, then go down. It is the simplest version without a fall. The 40 landings with the wing tip within 25 deg of the wind (a, a at 2.02 kg, a20) have no fall at any friction. The 48 landings that did not turn first (o, l, w) have 6. The wait at 1 m (b) roughly halves the misses of the side-speed line, 3 of 24 against 6 of 24, but the flights are too few to call that a real difference, it takes up to 71 s of hover instead of 32 s, and without the turn (w) it had the most falls. It may be practised; it is not required.

**The risk that stays, for the flight card and the report**

- 11 of the 40 landings with version a touch down faster sideways than the line, at most 0.76 m/s against 0.5. That is a **miss**, not a pass.
- None of the 40 falls in the model, one ends 3.3 deg over against the 3 deg line. That does not prove 0. The 40 flights use only 16 different wind and gust cases, flown up to three times, so a true share of falls somewhere between 7 % (40 independent flights) and 17 % (16) cannot be excluded (95 %; review T-429, S4). **The second set below shows that it is not 0.**
- The smallest margin is foot stroke 21.8 of 22 mm (`T427_a_a0_s2`, 0.82 m/s along the span, 6.6 deg of lean, friction 0.85 and 0.9).
- The tip-over model has no wind on the aircraft after the touch (`redesign/qp/A/structures/landing_a.py:122` to `:141`). With the flat side to the wind it is therefore too kind.
- The pilot is a stand-in (EST: 0.4 s late, sees the drift exactly). A hand landing without GPS has to be practised at low height before the first flight where a GPS loss matters. TEST-PLAN gets that step.
- The friction of the field is not measured. At friction 0.4 only one of the 112 falls (`T427_w_a180_s3`, 1.57 m/s with 0.87 m/s of sink); from 0.5 on `FN7_gps3_a0_s1` (1.53 m/s) falls too.

Two test flights (`T427_sign`, `T427_try`, 06:09 and 06:15) checked the yaw direction and the wait rule before the set; they are not in the table.

## Second set: the same landings with the pilot of the card (11:34)

The card now says "lean 10 deg at most above 10 m" (T-428). The 40 landings of versions a, a at 2.02 kg and a20 were flown again with that pilot and with `landing_t428.lua` (`T427s_*`), same winds and gusts, and put into the tip-over model (`redesign/qp/A/mechanism/out/T351_trim/touch_T427s.json`, 4,480 cases).

| Version | Flights | Over a side-speed line | Worst belly to back | Falls | Over 3 deg, does not fall |
|---|---|---|---|---|---|
| a | 16 | 6 | **1.20** | **2** (`a270_s3` at every friction, `a180_s4` from 0.6) | 0 |
| a20 | 16 | 6 | 1.10 | **2** (`a270_s3` at every friction, `a180_s1` from 0.5 to 0.7) | 1 (3.2 deg) |
| a at 2.02 kg | 8 | 1 | 0.69 | 0 | 0 |

**The sentence "none falls with a wing tip into the wind" is wrong.** Both sets together: **4 of 80 fall (5 %; 95 % interval 1.4 to 12 %), 24 of 80 are over the side-speed line.** Without the turn it was 6 of 48 (12.5 %). The turn helps, but the difference is not proven (Fisher, one-sided, 0.12).

**Cause.** In both falls the drift swings to and fro with a period of about 7 s, up to 1.26 m/s, while the aircraft goes down at a steady 0.3 m/s: the pilot answers 0.4 s late and overshoots. The touch comes at whatever point of the swing the ground arrives. The lean limit above 10 m does not act there (under 5 m it is off). So what decides is the moment of the touch, and that is what the wait at 1 m (version b) is about: go down only when the drift is small.

## Third set (written 11:36, before the flights)

`run_t427t.sh`, 80 flights `T427t_*`, new gust patterns 5 to 14, four wind directions, pilot of the card. Versions a and b, 40 each (24 at 1.98 kg, 16 at 2.02 kg), the same gusts for both. No number of the wait rule is changed.

- **b goes on the card instead of a** when it has fewer falls and fewer landings over the side-speed line than a in this set, and no flight with b takes more than 90 s from the pilot's take-over to the touch.
- Otherwise a stays on the card.
- Either way the report gives the share of falls over all landings with that version, with its 95 % interval, as a **named risk**. A-P9 stays not met for this landing unless all 40 keep the lines.
- No fourth set. What is left is practice (TEST-PLAN steps 5a and 5b) and the fact that a fall from standing height costs parts, not the aircraft on a guessed way 1 km from home.

### Result (13:35, 80 of 80 flights, 8,960 cases in the tip-over model)

| Version | Flights | Over a side-speed line | Worst belly to back / along the span | Falls | Over 3 deg, does not fall | Take-over to touch |
|---|---|---|---|---|---|---|
| a, wing tip into the wind | 40 | 4 | 0.87 / 1.19 m/s | **1** (`a_a180_s8`, from friction 0.7) | 1 (3.1 deg at 0.9, `a2_a270_s11`) | 33 to 38 s |
| **b, the same and wait at 1 m** | 40 | 3 | 0.69 / 0.77 m/s | **0** | 0 (largest 1.6 deg) | 36 to 77 s |

**By the written rule version b goes on the card:** fewer falls (0 against 1), fewer landings over the side-speed line (3 against 4), 77 s at most (line 90 s). In 19 of the 40 the pilot climbed back at least once, in 14 the 40 s ran out and the pilot landed anyway; all three misses are in that group or at the line (0.50).

**All three sets together**

| Landing | Landings | Falls | 95 % interval | Over a side-speed line |
|---|---|---|---|---|
| no turn, no wait or wait only (o, l, w) | 48 | 6 (12.5 %) | 5 to 25 % | 21 |
| wing tip into the wind (a, a20) | 120 | 5 (4.2 %) | 1.4 to 9.5 % | 28 (23 %) |
| **wing tip into the wind and wait at 1 m (b)** | 64 | 0 | **0 to 6.4 %** | 6 (9 %) |

- "0 falls in 64" does not prove 0. The 64 landings use 56 different wind and gust cases, so up to 6.4 % stays possible, about 1 in 16 (T-431). From the third set alone it is 8.8 %.
- The difference to version a is not proven, neither for the falls (one-sided 0.11) nor for the side speed: on the same 40 gusts it is 3 against 4. Version b is taken because the rule says so. (Corrected after T-431 F5: "for the side speed it is proven, 0.014" mixed sets with different pilots and different turns.)
- The 120 landings of version a use 56 cases too; 4 of them contain a fall.
- **A-P9 stays not met for a hand landing without GPS:** 6 of 64 over the line, at most 0.69 m/s.
- The first 24 landings with b were flown with a pilot that leans up to 20 deg, the other 40 with the pilot of the card.
- **The wait costs up to 40 s of hover, about 230 mAh (5.8 mAh per second, 632 mAh in 109 s, `FN7_hx_take`). With the low-battery warning on that is too much:** a GPS loss in cruise takes 514 to 530 mAh from the warning to the touch without the wait (`T428c_lb3_*`, `T428c_lb15_a20_s1`), with it about 760 of the 790 mAh that are left (EST, T-431 F4). So the card says: low-battery warning on, do not wait, land. The supplement flies it that way.

**The named risk, for the card and the report:** a landing by hand without GPS can fall over. With this procedure none of 64 did in the simulation (about 1 in 16 cannot be excluded), with a pilot who reacts 0.4 s late and sees the drift exactly. No fourth set.
