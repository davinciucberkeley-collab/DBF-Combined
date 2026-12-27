# T-446: GPS and radio lost together, the two simulated flights once more

2026-12-26. Dillon's go: AM-470, "Yes, two again", with 5 s allowed until the motors stop (was 2 s). First pair: `2026-12-26-T444-both-lost-two-flights.md`, its review `2026-12-26-T445-review.md`. The other 21 flights of T-441 need a new go. **The trial script was not loaded, so these flights say nothing about the idea (section 4).** Sections 1 to 3 were written before the flights and are left as they were; section 7 corrects them after the review `2026-12-26-T447-review.md`.

## 1. What flies

- **Second trial script** `redesign/qp/A/sitl/lua/landing_t446.lua`. Nothing on the aircraft changes: `landing.lua`, `entry.lua`, `A.param` and the flight card are as before.
- **The same two flights** as in T-444, same settings, same gusts, same moment of the loss: `T446_both_a340` (2.0 m/s from 340 deg) and `T446_both_calm`. Runner `run_fwd_t444.py`, unchanged. Start: `redesign/qp/A/mechanism/out/T441_contain/T446_flights/fly446.sh`.
- The setting `AHRS_OPTIONS` is **not** tried here. The go is for the script. So the distances should be about the same as before.

| Changed in the script | Before | Now |
|---|---|---|
| Radio comes back for a moment | the pilot gets it at once, afterwards 2 s and 10 s without sinking again | the pilot gets it after 1 s without a gap; the 10 s count once |
| Height for the touch test | raw, with noise of 0.2 m | smoothed over 0.5 s |
| The aircraft stands still when | height changes by less than 0.3 m from the start of the window, for 1 s | highest and lowest are less than 0.2 m apart, for 1.5 s |
| Throttle for it | under 0.6 of the hover throttle | the same |

**Why the test got stricter:** with smoothing alone it would stop the motors in the air when a gust turns the sinking round. A test case showed that. The 5 s line leaves room for it: replayed on the recording of the first wind flight it gives 4.2 s.

**What the test cannot see:** an aircraft that a gust holds within about 0.25 m for 1.5 s, with the throttle under 0.6 of the hover throttle. It would take that for the ground.

## 2. Tests before the flights

`redesign/qp/A/sitl/lua_test_landing_t446.lua`, 137 cases: the 108 of T-444 (two of their limits moved with the slower test) and 29 new ones for short radio contacts, noise, a late throttle, gusts and bobbing. The second script fails none, the first trial script 28, the settled script 62. Of 21 copies with one line broken every one is noticed (`lua_mutants_t446.py`). In 400 random histories without a double loss it writes the same as `landing.lua`. The 99 cases of T-428 pass.

## 3. Lines and verdict, fixed before the flights

- Touch inside 350 m from home.
- Sink at the touch 1.2 m/s or less.
- Motors off only on the ground, **within 5 s** of the first contact (AM-470).
- No motor at full.

Verdict rules as in T-444: a touch outside 350 m ends the idea; both flights with all four lines kept support it; anything else leaves it open. Side speed and falling over are written down and do not decide. Own motion as in T-444.

**What support would mean:** two flights at one moment of the lap. By the calculation of T-444 the worst moment of a lap ends 357 to 370 m from home in 2.0 m/s of wind. These two flights cannot change that.

## 4. Result

**No result for the idea: the trial script was never loaded. Both flights flew without it.** That was our mistake, not a finding about the aircraft. The two approved flights are used up; flying them again needs a new go.

- **What happened:** the autopilot refused the script with "too many local variables". ArduPlane 4.7.3 allows 100 at once (`lparser.c`, tag Plane-4.7.3; the simulator is 4.7.3-beta1, same file). The script had 102, the first trial script 95.
- **Why the tests did not notice:** they run on the PC, where 200 are allowed. All 137 cases passed on a script the autopilot does not load.
- **Why it still took off:** the autopilot reported the fault before arming ("PreArm: Scripting: Error"). The runner arms with the code that goes past this check. The real aircraft would not arm.
- **No verdict by section 3:** its lines are for the script. For the record: no touch, one motor at full for 1.8 and 1.6 s without a gap, in all 6.1 and 3.3 s.

**What the two flights show instead:** nobody acts and no landing script runs. The aircraft tries to fly home without a GPS and does not come down.

| | Wind 2.0 m/s | No wind |
|---|---|---|
| Over 350 m from home | 87 s after the loss | 73 s after the loss, for good after 141 s |
| At the end of the record, 255 s after the loss | 1,710 m away, 50 m high, still going | 1,362 m away, 50 m high, still going |

This fits the flight of T-428 that got 1.9 km away.

## 5. Corrected since, not flown

| What | Check |
|---|---|
| **Trial script:** its nine state variables are in one table, 94 local variables now | with the table name taken off, the code is letter for letter the one tested before; 145 and 99 cases, 0 failed; 21 of 21 broken copies noticed |
| **Load check** `lua_limits.py` | refuses the script that was not loaded (102), accepts the first one (95), which did load |
| **Take-off check** `prearm_check.py`, in all three runners (T-448) | stops on any script fault, a missing start message and every pre-arm text without an explanation. On 1,048 recorded flights it stops the two of today and no other. Not tried in the simulator |
| **Start script** `fly446.sh` | refuses to run again, a repeat would have overwritten the recordings of today |

**The scripts for the aircraft are not affected:** `landing.lua` has 81, `entry.lua` 68, `spin_cap.lua` 23 of 100.

**Memory:** the new script needs about 1.1 kB more than the three scripts of the first pair, which ran in the same 100 kB without a memory message. That it loads shows only in the simulator.

## 6. What a repeat of the same two flights could show

**Little. We advise against flying the same pair again.**

- It tests only the motor stop on the ground. Replayed on the first pair: 4.2 s in wind and about 2.8 s in still air (`EST`), line 5 s.
- The place is known too. The review expects 347 to 348 m in wind against the line of 350 m (`EST`). Two runs of the same flight differ by about 1 m. So chance would decide between "supports" and "ends the idea".
- The radio never comes back in it, so that change would not be flown.

**Flown since (AM-471): `2026-12-26-T450-both-lost-radio-contact.md`.** Two other flights for the same effort show more: 2.0 and 1.0 m/s of wind, each with a short radio contact on the way down. In 1.0 m/s the calculation gives 301 to 314 m for the worst moment of a lap (T-444), so there is room, and it answers whether less wind is the cure.

## 7. Limits of the script, named by the review (T-447)

- **The touch test sees less than section 1 says.** It takes an aircraft for landed when the throttle is under 0.6 of the hover throttle for 1.5 s without a gap and the aircraft in that time stands or sinks slower than 0.13 m/s, bobs slowly (up to +-0.9 m in 4 s), or turns from sinking to climbing in more than 3 s. In the two flights of T-444 the longest such time in the air was 0.04 s.
- **One more test change than section 2 says:** the stand-in stands at 9 m for 5 s before the cases with a low throttle. Before, it jumped there from 50 m, and two cases failed for that reason. Eight cases that start out of the sinking are added (145 now).
- **Every radio contact longer than about 0.1 s holds this version up,** because the autopilot calls the radio good for 1.0 s after the last frame. Found on the same day before the flights of T-450 and corrected there (`landing_t450.lua`). Section 1, first row of the table, is wrong on this.
- **Radio contacts longer than 1 s still hold the descent up.** On for 1.1 s, off for 1.9 s, again and again: the stand-in stays at 53 m. Wider than that: `2026-12-26-T450-both-lost-radio-contact.md`, section 7.
- **On the ground by hand, motors running, then the radio goes:** the script stops the motors only 13.5 s later.
- **A height reading that stands still under 10 m** would stop the motors in the air. That is a third fault at once.

The last three need an answer before the other 21 flights.

Files in `redesign/qp/A/mechanism/out/T441_contain/T446_flights/`: `judge446.txt`, `sitl_T446.log`; `logs446.py` (has these two names fixed in it; change them for a new pair). Recordings: `redesign/qp/A/sitl/runs/T446_both_a340` and `T446_both_calm`.
