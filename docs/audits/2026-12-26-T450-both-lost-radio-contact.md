# T-450: GPS and radio lost together, two flights with a short radio contact

2026-12-26. Dillon's go: AM-471, "Yes, fly the two". Before this: `2026-12-26-T444-both-lost-two-flights.md` (first pair) and `2026-12-26-T446-both-lost-second-pair.md` (script not loaded). The other 21 flights of T-441 need a new go. Review: `2026-12-26-T451-review.md`, pass with fixes, worked in here.

**What the trial script does:** when GPS and radio are both gone, nobody can fly the aircraft and it does not know where it is. The script then stops it, lets it sink on the spot and switches the motors off on the ground. **It is a trial copy and not on the aircraft.**

**Result:** both flights keep every line. Touch 346 m from home in 2.0 m/s of wind and 283 m in 1.0 m/s, line 350 m. A radio contact of 0.8 s does not disturb the descent. Longer or repeated contacts still do (section 7).

**Sections 1 to 3 were written before the flights** (two numbers in section 2 are corrected after the review, marked there). After the flights only comments were changed in the runner and in the judge (how to start it), no calculation.

## 1. What flies

| Flight | Wind at the hand | Loss | Radio contact |
|---|---|---|---|
| `T450_both_w2` | 2.0 m/s from 340 deg, gusts as in the round | GPS and radio together, course 126 deg in the first turn | 0.7 s, 22 s after the script acts, about 30 m high |
| `T450_both_w1` | 1.0 m/s from 340 deg, gusts half as strong | the same | the same |

- **All other settings are those of T-444 and T-446.** New: the memory report of the scripts is on (`SCR_DEBUG_OPTS` 8, `LOG_DISARMED` 1).
- **In the contact the pilot's sticks are centred and the switch is on QHOVER,** as the flight card asks after "GPS LOST". So the autopilot sees a moved switch and tries to change the mode. That is the harder case.
- Runner `redesign/qp/A/sitl/run_fwd_t444.py` with a new key `contact`, test `test_contact.py`. Start `redesign/qp/A/mechanism/out/T441_contain/T450_flights/fly450.sh`, judge `judge450.py` beside it.
- Nothing on the aircraft changes: `landing.lua`, `entry.lua`, `A.param` and the flight card are as before.

## 2. A fault of the trial script, found by reading before the flights

**The second trial script would have failed at every radio contact longer than about 0.1 s.** The autopilot goes on calling the radio good for 1.0 s after the last frame (`RC_FS_TIMEOUT` 1.0 in `A.param`; `rc_failsafe_active()` in `radio.cpp`, 4.7.3). The script gives the aircraft back to the pilot after 1.0 s of good radio. So a contact of 0.7 s would have looked like 1.6 s, and the aircraft would have hung in QHOVER for about 2.6 s and drifted on with the wind. The tests on the PC did not show it, because their stand-in radio is gone at once. The review T-447 did not find it either.

- **Third trial script** `landing_t450.lua`: the time before the pilot gets the aircraft back is 2.0 s instead of 1.0 s, nothing else. A radio that really comes back gives the pilot the aircraft 1 s later than before.
- **Tests** `lua_test_landing_t450.lua`: the stand-in radio now behaves like the autopilot's. 181 cases: the third script fails none, the second one 28. 22 of 22 copies with one broken line are noticed. *(After the review the stand-in counts exactly as `radio.cpp`: 186 cases, 0 and 31 failed. Before, it did not see contacts under 60 ms, and that hid a gap, section 7.)* The 99 cases of T-428 pass. 94 of 100 local variables.

## 3. Lines and answers, fixed before the flights

**Lines for each flight, unchanged:** touch inside 350 m from home; sink at the touch 1.2 m/s or less; motors off only on the ground, within 5 s of the first contact (AM-470); no motor at full.

**New line for the radio contact:** the descent goes on. In another mode than QLAND for at most 0.2 s together, and at most 1 s lost against a steady 2.0 m/s in the 5 s after the contact begins. It counts only if the log shows a contact of 0.2 to 1.0 s during the sinking.

| Question | Yes | No |
|---|---|---|
| Does the way down work (script, touch, motor stop)? | all four lines and the contact line kept in both flights | one of them missed; each miss is named |
| Is 1.0 m/s of wind the cure for the 350 m? | touch inside 350 m **and** the worst moment of a lap by the calculation of T-444, with the way of these flights, inside 350 m | one of the two outside |
| Does 2.0 m/s stay possible? | not from these flights: the calculation already gives 357 to 370 m for the worst moment | touch outside 350 m |

**The rule "a touch outside 350 m ends the idea" (T-441) now counts for the wind it happens in.** That is a change, made before the flights, because the question of this pair is whether less wind helps. In 1.0 m/s it ends the idea.

**Expected** (`judge450.py --calc`, EST): touch at 344 to 358 m in 2.0 m/s, 301 to 308 m in 1.0 m/s. The review of T-446 expected 347 to 348 m for the first. So the wind flight may well end outside 350 m, and that would not be a surprise.

Written down without a line: side speed, falling over, script memory.

## 4. Result

**Both flights keep every line, and the radio contact does not disturb the descent.** In 1.0 m/s of wind the aircraft stays inside 350 m, also by the calculation for the worst moment of a lap. In 2.0 m/s it stays inside by 4 m here, but by the calculation not at every moment.

| | Line | Wind 2.0 m/s | Wind 1.0 m/s |
|---|---|---|---|
| Lost at | | 159 m from home, 53 m high | 161 m from home, 55 m high |
| **Touch, distance from home** | 350 m | **346.4 m**, kept by 3.6 m; comes to rest at 349.7 m | **283.4 m**, kept |
| **Sink at the touch** | 1.2 m/s | 0.91, kept | 0.94, kept |
| **Motors off after the first contact** | 5 s | 4.0 s, kept | 3.3 s, kept |
| Motors stopped in the air | never | never | never |
| **A motor at full** | never | never | never |
| Highest output before / after the touch | | 0.82 / 0.88 (over 0.85 for 0.05 s) | 0.81 / 0.81 |
| **Radio contact** by the log | 0.2 to 1.0 s | 0.80 s, 30.6 m high | 0.78 s, 32.0 m high |
| Radio "good" for the script | | about 1.8 s | about 1.7 s |
| Time in QHOVER because of it | 0.2 s | 0.01 s | 0.03 s |
| Time lost in the 5 s after it began | 1 s | none | none |
| Jumps after the first contact, stands for good after | written down | 2.4 s, up to 0.2 m off the ground | 1.8 s, up to 0.2 m |
| Side speed at the touch | written down | 3.6 m/s | 2.6 m/s |
| Largest lean after the touch, at the end | written down | 11 deg, stands | 7 deg, stands |

The place is that of the centre of mass at the first contact. The contact was asked for 0.7 s and became 0.8 s, because the clock of the runner has steps of 0.1 s.

**The answers to section 3:**

| Question | Answer |
|---|---|
| Does the way down work? | **Yes, in both flights** |
| Is 1.0 m/s of wind the cure for the 350 m? | **Yes by our rule, with the new script:** touch at 283 m, worst moment of a lap 305 to 312 m (calculation from two flights, EST) |
| Does 2.0 m/s stay possible? | **Not shown.** The touch is inside, the worst moment 355 to 369 m. 0.3 to 2.0 % of the moments of a lap end outside |

- **The changed rule of section 3 was not needed.** Both touches are inside 350 m, so the old rule gives the same.
- **The second script would have failed here.** The radio was "good" for 1.7 to 1.8 s, and it gave the aircraft away after 1.0 s. That comes from its text and the tests, it was not flown.
- The simulated aircraft stands on four feet on flat ground. That it stays upright shows nothing about grass.
- The aircraft again moves by itself at 2.2 to 2.5 m/s in the last 10 s, for the reason of T-444: the fallback attitude estimate is wrong about level.

## 5. What it means for the wind limit

**All of this holds only with the new script.** With today's `landing.lua` the same double loss ended in a crash 57 m from home or in a flight of 1.9 km (T-441). No wind limit and no larger circle helps against that.

The same calculation for other winds, with the way of all four flights (`windlimit450.py`, EST). **"Worst moment of a lap":** the loss is moved to each of 1,781 moments of recorded laps, and the farthest touch counts.

| Wind at the hand | 1.0 | 1.4 | 1.5 | 1.6 | 1.7 | 1.8 | 2.0 m/s |
|---|---|---|---|---|---|---|---|
| Farthest place over all moments of a lap | 305 to 314 m | 323 to 335 | 328 to 341 | 333 to 346 | 338 to 352 | 344 to 358 | 355 to 370 |

- **Up to 1.6 m/s every moment ends inside 350 m.** Today's limit for flights with a transition is 2.0 m/s.
- **A limit of 1.5 m/s for all of them does not fit the schedule.** The share of flyable mornings falls from 0.58 to about 0.45 (Oakland, `2026-12-25-T425-first-flight-wind.md`), and with 0.45 the plan has -9 days of slack instead of +3 (`SCHEDULE-A.md`, 5 booked mornings a week and one crash).
- **A clear circle of 380 m instead of 350 m does it at 2.0 m/s and costs no mornings.** 380 = 370 calculated + 3 until it stands still + 7 of room (EST). It is 45 instead of 38 hectares to keep clear, and the field is not chosen yet.
- **Not in the 380 m:** a radio contact of more than 1 s (section 7), and an aircraft that is already past the fence when both fail (up to 306 m, flight card).
- The first level flight is planned in 1.0 m/s at most (D-308). With the new script on the card it would be inside; without it, it is not covered.

**Out of date since T-452: with the radio lost first, two flights came down at 377 and 373 m, and the calculation gives up to 444 m for a normal lap. The advice is now 400 m (`2026-12-26-T452-both-lost-21-flights.md`, section 5).**

**We recommended:** keep 2.0 m/s, and ask for 380 m or more when the field is chosen. If a field has only 350 m, the rest is 0.3 to 2 % of the moments of a lap, and only if GPS and radio fail together. Dillon decides with the field. A-P24, the flight card and the comments in `A.param` say 350 m and would change with it.

**A cheaper gain, from the review, not tried:** the aircraft stops about 6 s after the script acts and then hangs for 4 s where the wind is strongest. Sinking 4 s earlier would save about 9 m in 2.0 m/s of wind (EST: 222 to 231 m from home in that time).

## 6. What else the flights showed

| Open point of T-448 | Now |
|---|---|
| Does the take-off check of the runner work in the simulator? | **Yes.** Both flights passed it and took off |
| Can a second fault hide behind the early estimator text? | **No in the simulator.** The runner had the pre-arm checks run once more with the main estimate in use. Only the battery text came. It could hide another battery text, but the two flights with a full pack (`FN7_hi_fresh`, `T430v_mid_v162`) had none. The other two runners now do this too (`run_case.py` not tried in the simulator) |
| How much memory do the scripts use? | **81,610 of 100,000 bytes at most** (`SCR.Total_mem`, trial script with `entry.lua` and `spin_cap.lua`), 79,419 at the start. No memory text. The settled `landing.lua` is 4,364 bytes smaller (21,377 against 25,741, each loaded alone), so expect **about 77,200 bytes** for the three settled scripts (EST) |

**So the settled scripts leave about 23 % free in the simulator, inside the 80,000 bytes of TP-2.** The trial script leaves 18 % and would miss that line there. The board has pointers half as long, so it should need less; TP-2 measures it. If the trial script is ever taken, `SCR_HEAP_SIZE` may have to go up, and that changes `A.param`.

## 7. Limits

- Two flights, one moment of the lap, one gust pattern, the same one as in T-444. The flight in 2.0 m/s is nearly a repeat of `T444_both_a340` (346.4 and 345.9 m), so it is not a second proof. Other gusts, other places and one of the two lost first are the 21 flights of T-441.
- One contact of 0.8 s at 30 m height. Not flown: a contact in the first 10 s, near the ground, or again and again.
- **The radio question is not closed.** 0.8 s is just under the step. By the stand-in (EST):

| Radio | What happens |
|---|---|
| one contact up to 1.0 s | costs nothing |
| one contact of 1.5 / 3 s | costs 2.4 / 3.9 s in QHOVER. In the flight in 2.0 m/s that is about 10 / 17 m, so a touch at about **357 / 363 m, outside** |
| contacts over 1 s again and again, gaps under about 2.9 s | the aircraft stays up and drifts |
| about one frame a second, a radio at the edge of its range | the autopilot calls that a good radio. The aircraft stays up and drifts. What the real receiver sends there is not known |

- **Two more gaps** (T-446 section 7): the radio lost only after a landing by hand with running motors; a height reading that stands still.
- **All of them need an answer before the 21 flights,** and one of those flights should have a contact of about 1.5 s.
- Not checked, as before: a real barometer beside propellers, steadiness at 2.0 m/s of sink in real air, the fall at the touch.

Nothing on the aircraft changes: `landing.lua`, `entry.lua`, `A.param`, the flight card and the parts list are as before.

Files in `redesign/qp/A/mechanism/out/T441_contain/T450_flights/`: `judge450.txt` (every number of section 4), `windlimit450.txt`. Recordings: `redesign/qp/A/sitl/runs/T450_both_w2` and `T450_both_w1`.
