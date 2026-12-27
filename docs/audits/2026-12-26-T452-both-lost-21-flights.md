# T-452: GPS and radio lost together, the other 21 simulated flights

2026-12-26. Dillon's go: AM-472, "Yes, fix and fly". Before this: `2026-12-26-T450-both-lost-radio-contact.md` (last pair, section 7 lists the gaps) and `2026-12-26-T441-gps-and-radio-lost.md` (the plan, section 5). Reviews: `2026-12-26-T453-review.md` before the flights, `2026-12-26-T454-review.md` after them.

**Result: 19 of 21 flights keep every line of section 3. The way down works in every phase we flew. The other two came down 377 and 373 m from home, outside the 350 m: there the radio was lost 3 s before the GPS.** With only one of the two lost, nothing changes.

**The clear circle has to be larger. We recommend 400 m,** not the 380 m of T-450: one of the two stood still at 381 m. The worst moment of a normal lap gives up to 444 m in 2.0 m/s of wind by calculation (EST, section 5).

**Expect damage.** The aircraft touches at up to 4.2 m/s sideways. The landing rule A-P9 allows 0.5 to 0.9 m/s.

**Also for today's aircraft, without the trial script:** SB down while SC is up means QSTABILIZE. With the throttle stick at the bottom the motors then go to idle and the aircraft falls (section 6).

**What the trial script does:** when GPS and radio are both gone, nobody can fly the aircraft and it does not know where it is. The script stops it, lets it sink on the spot and switches the motors off on the ground. **It is a trial copy and not on the aircraft.**

**Sections 1 to 3 were written before the flights** and changed after the review `2026-12-26-T453-review.md`, also before the flights.

## 1. What changed in the script

Fourth trial script `redesign/qp/A/sitl/lua/landing_t452.lua`. Compared with the third one (T-450):

| Gap before | Rule now |
|---|---|
| One radio contact of over 1 s cost 2 to 4 s of hovering | the pilot gets the aircraft back only after 2 s of good radio **and with a stick moved** (over 60 us from the middle, about 4 deg of lean; the yaw stick counts too, T-453 P6). Sticks in the middle: it goes on down |
| Contacts again and again held it up without end | after the first time it goes down again **at once** when the radio goes. A radio that comes and goes from the start counts by the sum of its gaps, and only 2 s of good radio start to pay it back |
| About one frame a second held it up without end | one frame every 1.1 s: it acts after about 16 s, every 1.4 s after 7 s (T-453). **At one frame a second or more it does not act the first time,** because the autopilot calls this a good radio: once it has acted, it goes on down with the sticks in the middle. With a moved stick the pilot has it. He can bring it down |
| Radio lost after a landing by hand, motors still turning: motors off only after 13.5 s | under 5 s. The wait before sinking counts from the last forward flight, so out of a hover there is none |
| **New, T-453 P4:** radio lost and the GPS gone for only 1.1 s ended the flight on the spot, where `landing.lua` flies home | only the time in which **both** are gone counts. With the fix back, the way home goes on as today |
| A height reading that stands still under 10 m would have stopped the motors in the air | a height that has not changed for 0.5 s proves no ground. In the two flights of T-450 the barometer gave 52 and 53 different values among the last 60 before the motor stop |
| **Not a gap, but cheap:** 10 s of waiting before it sinks | **7 s.** In 14 of 14 recorded losses in cruise the aircraft hangs upright 6 s after it leaves forward flight, at 1.7 m/s through the air or less. That saves about 7 m in 2.0 m/s of wind (EST) |

By the stand-in, a contact of 1.5 s with moved sticks costs 0.4 s now, one of 3 s costs 1.9 s, and with the sticks in the middle none costs anything.

**New rule for the pilot, if the script is ever taken:** radio back means move a stick, or the aircraft goes on down. The mode switch alone is not enough.

**Limits that stay, named by T-453:**

- Once the script has acted, a radio gap of just over 1.0 s takes the aircraft from the pilot for about 2 s, held level and sinking. That is the price of "at once".
- After the first action it sinks at once also out of a fast hover. At the 10 deg of lean of the flight card the wing carries little (EST), at 45 deg about half of the weight (EST). No flight here shows it.
- 7 s is the least. At 5 s the motors are still catching the aircraft.

**Tests, written first:** `lua_test_landing_t452.lua`, 309 cases. The third script fails 80 of them, the fourth none. 52 of 52 copies with one broken line are noticed. The 99 cases of T-428 pass. 98 of 100 local variables, so there is no room for more in this file. With only one of the two lost, or none, 400 random histories give the same commands as `landing.lua`, now also with the radio gone in the 10 s after a GPS gap.

## 2. What flies

21 flights, once each. Simulated wind 2.0 m/s at the hand with gusts unless stated.

| Group | Flights | What happens |
|---|---|---|
| Far turn, course 126 deg | `tog_s2` | both together, second gust pattern, **radio contact of 1.5 s** 22 s after the script acts, the pilot pulls the throttle stick up |
| | `rc1_s1`, `rc1_s2` | radio first, GPS 3 s later, two gust patterns |
| | `gps1_s1`, `gps1_s2` | GPS first, radio 3 s later. The pilot lets go of the sticks 1 s after "GPS LOST" |
| Another place | `down_calm` | no wind, middle of the leg back |
| Other phases, two gust patterns each | `home_s1`, `home_s2` | 15 s after the way home as a hover began at the fence |
| | `land_s1`, `land_s2` | 8 s after the automatic landing began (low battery) |
| | `hov_s1`, `hov_s2` | position hold at 45 m |
| Start of forward flight | `entry1`, `entry3` | 1 s and 3 s after the nose starts down |
| Only one lost | `orc_a20`, `orc_a350` | only the radio, in cruise; the arguments of `T430h_rcc_a20_s3`, `_a350_s2` |
| | `ogps_a20`, `ogps_a340` | only the GPS, in the turn, landing by hand; the arguments of `T430h_gcr1_turn_a20`, `_a340` |
| The way back | `rcback` | radio back for good 22 s after the script acts, the simulated pilot lands |
| | `gpsback` | GPS back 5 s after the script acts, no radio |
| | `gap` | GPS lost, landing by hand, radio out for **3.5 s** at 20 m. T-441 says 3 s, but that is the very edge of the rule, so chance would decide |

Names have `T452_` in front. Arguments: `redesign/qp/A/mechanism/out/T441_contain/T452_flights/list452.txt`, start `fly452.sh`, judge `judge452.py`. The runner `run_fwd_t444.py` got the new keys, tested without the simulator (`test_lose.py`, 23 cases). The judge is tested on made-up results, good and bad (`test_judge452.py`, 238 cases).

## 3. Lines and answers, fixed before the flights

| Flights | Lines |
|---|---|
| **All 21** | loads the trial script without a fault; the first loss comes in the planned mode: FBWA (`entry`), QRTL (`home`), QLAND (`land`), QLOITER (`hov`), CRUISE (the rest). Otherwise the flight does not show what it is for, and that is a miss (T-453 P1) |
| All 14 double losses | touch inside 350 m; sink 1.2 m/s or less; motors off by the script, within 5 s of the first contact (AM-470); never stopped in the air; no motor at full; the script acts once |
| `tog_s2` as well | contact of 1.2 to 1.8 s in the log; at most 1.5 s in another mode than QLAND |
| 4 single losses | part 7 of the script, the way down, stays silent; the same modes in the same order as the recorded flight, each change within 3 s of it (see below) |
| `rcback` | the lines above without the motor stop by the script; the script acts once and stops no motor; the pilot has the aircraft for 0.5 s or longer, within 3.5 s of the first frame |
| `gpsback` | the same; from "GPS back" on the normal automatic landing, the autopilot stops the motors |
| `gap` | the same as `rcback`, or it stands on the ground by then |

**The 3 s line of the single losses:** in nine groups of earlier flights with equal arguments the first mode change after the loss came within 0.11 s, but none of them shows a late change, and the QLAND of `T430h_rcc_a20_s3` comes 86.9 s after the loss. So a miss of this line alone, with part 7 silent and the same order, is printed as a miss, but answers the second question with "the same, later", not with "it differs". The time is given.

**A flight that breaks off** is a miss, and it is not flown again without a new go.

| Question | Yes | No |
|---|---|---|
| Does the way down work in every phase of the flight? | the 14 double losses keep every line but the 350 m | one misses; each miss is named |
| Does it change anything when only one is lost? | no: in all 4 part 7 is silent and the modes come in the same order | one speaks or has another order |
| Does the way back to the pilot or to the GPS work? | the last 3 keep their lines | one misses |
| Is 350 m enough in 2.0 m/s of wind? | all 14 inside | one outside: the circle has to be larger or the wind less, as T-450 says already |

**A touch outside 350 m does not end the idea any more,** it says how large the circle must be. That follows from T-450, where the calculation already gave up to 370 m for the worst moment of a lap.

**Expected** (`expect452.txt`, EST): far turn 322 to 353 m, `rc1_s1` 347 m, so one of these five may well end outside. Hover at home 93 to 170 m. Way home 218 to 368 m, depending on how high it still is. The number for `rc1` takes the loss as one 3 s later on the lap. In truth the aircraft leaves the lap about 1 s after the radio is gone and circles, so it may be off by several metres (T-453 P12).

Written down without a line: side speed, falling over, script memory.

## 4. Results

Flown once each, 2026-12-26, no repeat. The check sums of script, runner, judge, list and this paper were the same before and after the round (`sitl_T452.log`). Every number: `judge452.txt`.

**The 14 double losses**

| Flight | Lost at, m from home / height | Touch, m from home | Expected (EST) | Sink, m/s | Motors off after the touch, s | Side speed, m/s | Lines |
|---|---|---|---|---|---|---|---|
| `tog_s2` | 155 / 53 | 339.2 | 337 to 343 | 1.06 | 4.0 | 3.7 | all kept |
| `rc1_s1` | 160 / 54 | **377.2** | 347 | 0.95 | 3.1 | 4.2 | **outside 350 m** |
| `rc1_s2` | 155 / 53 | **373.1** | 342 | 1.09 | 3.5 | 4.2 | **outside 350 m** |
| `gps1_s1` | 159 / 53 | 302.4 | 332 | 0.97 | 3.9 | 3.7 | all kept |
| `gps1_s2` | 155 / 54 | 304.8 | 322 | 0.99 | 4.6 | 3.2 | all kept |
| `down_calm` | 134 / 44 | 166.0 | — | 1.02 | 2.7 | 2.1 | all kept |
| `home_s1` | 207 / 31 | 257.7 | 218 to 368 | 1.04 | 3.3 | 2.1 | all kept |
| `home_s2` | 208 / 31 | 251.0 | 218 to 368 | 0.99 | 3.1 | 2.2 | all kept |
| `land_s1` | 136 / 55 | 163.4 | — | 1.01 | 3.6 | 2.2 | all kept |
| `land_s2` | 175 / 52 | 148.3 | — | 0.94 | 2.4 | 3.0 | all kept |
| `hov_s1` | 20 / 45 | 85.8 | 93 to 170 | 1.01 | 2.8 | 1.4 | all kept |
| `hov_s2` | 20 / 45 | 96.1 | 93 to 170 | 1.04 | 3.2 | 2.0 | all kept |
| `entry1` | 47 / 42 | 123.0 | — | 1.08 | 2.2 | 0.8 | all kept |
| `entry3` | 45 / 56 | 119.8 | — | 0.94 | 2.4 | 0.7 | all kept |

- **The lines are 350 m, 1.2 m/s and 5 s.** The closest that is kept: sink 1.09, motors off 4.6 s.
- In `tog_s2` the contact was 1.6 s long. The aircraft was out of the way down for 0.47 s, line 1.5 s.
- No motor at full, no motor stop in the air, no script fault. Highest motor output before the touch 0.88, for 0.2 s over 0.85 in `gps1_s2` (line A-P8: 0.5 s).
- **All distances are the touch.** After it the aircraft slides on: 4 to 5 m after a loss on the far turn, about 1 m or less in the others. `rc1_s1` stands at 381.2 m, `rc1_s2` at 377.7 m.
- **The landing rule A-P9 is not met, and that was no line here.** It allows 0.5 m/s belly to back and 0.9 m/s along the span, and 20.5 deg of lean after the touch. At least 12 of the 14 touch faster, at 1.4 to 4.2 m/s. `gps1_s2` leans 24 deg. None fell over, but nobody has checked the ground of the simulator at this speed.

**The other seven**

| Flight | What happened | Lines |
|---|---|---|
| `orc_a20`, `orc_a350` | same modes in the same order as the recorded flights, each change within 0.4 and 1.0 s; touch 0.3 and 0.2 m from home | all kept |
| `ogps_a20`, `ogps_a340` | QHOVER 1.4 s after the loss, as recorded (1.36 and 1.27 s); touch 94.7 and 157.5 m (recorded 94.6 and 152.4) | all kept |
| `rcback` | the pilot has it 2.1 s after the first frame and lands it, 0.19 m/s, 264 m from home | all kept |
| `gpsback` | "GPS back" 18.5 s after the loss, then the normal automatic landing, 0.30 m/s, 251 m from home | all kept |
| `gap` | the script acts at 17 m, gives it back at 12 m, 2.2 s after the first frame; the pilot lands it, 0.13 m/s, 154 m from home | all kept, but see section 6 |

## 5. The four questions

| Question | Answer |
|---|---|
| Does the way down work in every phase of the flight? | **Yes, in every phase flown.** All 14 keep every line but the 350 m. Section 7 names what was not flown |
| Does it change anything when only one is lost? | **No**, 4 of 4 |
| Does the way back to the pilot or to the GPS work? | **Yes**, 3 of 3 |
| Is 350 m enough in 2.0 m/s of wind? | **No.** 12 of 14 inside. Both outside had the radio lost first |

**Why radio first is worse:** after the radio is lost the autopilot goes on in forward flight, 4 s in a wide circle and then in a turn for home. As long as the GPS works that is right. When the GPS goes in this time, the aircraft is farther out and still flies away from home at about 8 m/s. My estimate before the flights let it fly on along the lap, which turns back earlier. That was wrong by 30 m. T-453 P12 had warned of several metres.

**How large would the circle have to be?** `circle452.py`, a calculation on 1,527 recorded moments of **normal laps**, with the way down of the two `rc1` flights (EST). Distances are the touch; add 5 m until it stands.

| GPS lost after the radio by | Farthest touch, 2.0 m/s of wind | Moments outside 350 m | outside 380 m | outside 400 m | Farthest, 1.0 m/s of wind |
|---|---|---|---|---|---|
| 0 s, both together | 367 m | 2.0 % | 0 % | 0 % | 311 m |
| 3 s | 399 m | 5.6 % | 1.4 % | 0 % | 336 m |
| 5 s | 432 m | 13.5 % | 6.1 % | 3.1 % | 363 m |
| 7 s | **444 m** | 17.0 % | 9.6 % | 5.5 % | 370 m |
| 8 s | 443 m | 18.6 % | 9.8 % | 6.0 % | 370 m |
| 10 s | 440 m | 17.6 % | 9.5 % | 5.1 % | 358 m |
| 15 s | 383 m | 7.9 % | 0.7 % | 0 % | 314 m |

The laps themselves are the recorded ones in 2.0 m/s, also for the last column.

**How good is it?**

- The two flights with 3 s between the losses: off by +20 and -3 m. Each used the way down of the other one. Two flights with both lost together: +2 and -3 m.
- For longer gaps no flight exists. The part before the loss of the GPS we checked on four recordings that lost only the radio: the distance from home is off by -8 to +5 m up to 15 s after the loss.
- The review T-454 did the calculation again on its own and got 445 m. Our first version said 461 m, because it did not let the aircraft come down to 50 m on the way.

**What follows:**

- **The 380 m of T-450 hold only when both go at the same time.** They were advised before anyone looked at the radio first.
- **GPS first by 3 s is better:** the hover starts at once. 302 and 305 m.
- **We recommend to ask for 400 m** when the field is chosen, 50 hectares instead of 38 at 350 m. It covers every moment of a normal lap when both go together, and all but 6 % in the worst case of the table. 450 m would be 64 hectares.
- **The other way: 380 m and at most 1.0 m/s of wind** for forward flight. That covers every moment of a normal lap (370 m and 5 m of sliding), but costs mornings.
- This needs two faults within about 15 s of each other, during a lap. How likely that is, we do not know.

## 6. New, seen in the flights

1. **SB down while SC is up lets the aircraft fall when the throttle stick is at the bottom.** That lever position is QSTABILIZE, and there ArduPlane puts the motors to idle when the throttle stick is at the bottom (`quadplane.cpp`, `hold_stabilize`). In `gap` the simulated pilot went through it for 4 thousandths of a second. The output fell to a third (0.23 instead of 0.65) and was back after 0.5 s. **The aircraft came down from 12.3 to 6.1 m in 2.4 s, at up to 3.5 m/s.** Below about 6 m that would be a hard touch (EST).
   - **This is not the trial script.** It gave QHOVER back at once. With today's aircraft nothing takes the mode back: the motors would idle as long as the lever stays there.
   - **It is an easy mistake.** After "GPS LOST" the flight card has the throttle stick at the bottom and SC up. In every other landing the pilot moves SB down. The card said "SB to the middle first", but not what happens otherwise.
   - **The flight card has a warning now** (Dillon, AM-473, D-313): "In the air, SC up: never SB down. With the throttle stick at the bottom the motors stop pulling and the aircraft falls." The only exception is the last resort in the lever table, with the throttle stick in the middle.
   - **Rule for the pilot with the trial script:** SB in the middle and SC up, also while the radio is out. Throttle stick to the middle. Radio back: move the right stick. The script counts a throttle stick at the bottom as moved.
2. **After a contact it sinks faster for a moment.** In `tog_s2` the pilot had started to climb. When the radio went again, the aircraft sank at up to 2.9 m/s for about 1 s at 15 m, then 2.0 again. Under 10 m the script asks for 1.0 m/s, so we expect less there (EST).
3. **Script memory:** up to 89,523 of 100,000 bytes, against 81,610 in T-450. It fits, but 10 % is little. If the script is ever taken, raise `SCR_HEAP_SIZE` first.

## 7. Limits

- One flight per case, two gust patterns at most, all in the simulator. The wind is the 2.0 m/s of the flight card at the hand.
- The radio-first flights show a gap of 3 s only. Longer gaps are calculated.
- **Not in the 400 m and not in the 444 m: an aircraft that is already past the fence when both fail,** up to 306 m from home (flight card). From the loss of the GPS the two `rc1` flights came down 194 and 198 m farther out. So this can end well outside 400 m (EST, not calculated).
- Not flown: a loss of the GPS on the way home in forward flight, in the circle down after a low battery, and in the climb before the change to forward flight.
- The calculation takes the way down of a loss in the wide circle also for a loss in the turn for home.
- The check sum in the log covers this whole paper, and the paper has changed since. That sections 1 to 3 stayed the same but for one explained word shows only in the judge, which did not change.
- Not checked: a real barometer beside propellers, the fall at the touch with 2 to 4 m/s of side speed, a real receiver at the edge of its range.
- The limits of the script in section 1 stay.

**Nothing on the aircraft has changed:** `landing.lua`, `entry.lua`, `spin_cap.lua`, `A.param` and the parts list are as before. The flight card got the warning of section 6.

## 8. Open for Dillon

- **The field:** 400 m of clear circle, or 380 m with at most 1.0 m/s of wind, or accept the rest. To decide with the field.
- **Whether the trial script is ever taken onto the aircraft.** Without it nobody can steer the aircraft when both are lost, and one simulated flight was 1.9 km away. With it, it comes down near the field and is probably damaged. It would need the lines on the flight card (section 1 and 6), the memory setting, the bench steps and a look at the script by a person.

Files in `redesign/qp/A/mechanism/out/T441_contain/T452_flights/`: `judge452.txt`, `circle452.txt`, `expect452.txt`, `sitl_T452.log`. Recordings: `redesign/qp/A/sitl/runs/T452_*`.
