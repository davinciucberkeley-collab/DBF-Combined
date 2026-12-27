# T-444: GPS and radio lost together, the first two simulated flights

2026-12-26. Dillon's go: AM-468, "Yes, fly 2". Stage 1 of `2026-12-26-T441-gps-and-radio-lost.md`. The other 21 flights need a new go. **Sections 1 to 3 were written before the flights.** Sections 4 to 6 are corrected after the review `2026-12-26-T445-review.md` (T-445, pass with fixes).

## 1. What flies

- **Trial script** `redesign/qp/A/sitl/lua/landing_t444.lua`: a copy of `landing.lua` with one part more, the sketch of T-441 section 2. `landing.lua`, `entry.lua`, `A.param` and the flight card are not changed.
- **Both flights** use the settings of `FN7_hi_a340_s1`, the recorded lap with the farthest calculated place (317 m). GPS and radio go off in the same moment, at 126 deg of course in the first turn, where that calculation has it. Nobody acts after that.

| Flight | Wind at the hand |
|---|---|
| `T444_both_a340` | 2.0 m/s from 340 deg, gusts as in the round |
| `T444_both_calm` | none |

- Runner: `redesign/qp/A/sitl/run_fwd_t444.py`, a copy of `run_fwd.py` with the key `bothlost`. Start: `redesign/qp/A/mechanism/out/T441_contain/T444_flights/fly444.sh`. Judge: `judge444.py` beside it. It reads the simulator's true record, not the autopilot's guess.

## 2. Tests before the flights

`redesign/qp/A/sitl/lua_test_landing_t444.lua`, 108 cases. The settled script fails 47 of them, the trial script none. Fourteen copies of the trial script with one line broken each fail at least one case (`lua_mutants_t444.py`). A gap found by the review: the stand-in aircraft has no height noise and drops its throttle at once, so the late motor stop did not show before the flights. In 400 random histories in which the two are not lost together for 2 s, both scripts write the same parameters, modes and messages. The 99 cases of T-428 pass too. One difference is meant: a GPS that is back for less than 10 s still counts as lost, so a radio loss in that time also brings the aircraft down on the spot.

## 3. Lines and verdict, fixed before the flights

From T-441, unchanged: touch inside 350 m; sink at the touch 1.2 m/s or less; motors off only on the ground, within 2 s of the touch; no motor at full. Side speed and falling over are written down and do not decide.

- **Ends the idea:** a touch outside 350 m. If it is the wind flight, stop there, as T-441 says.
- **Supports it:** both flights keep all four lines.
- **Leaves it open:** both inside 350 m, another line missed.
- **Own motion lasted:** 2.0 m/s or more through the air as the mean of the last 10 s before the touch. Gone: under 1.0. Between: partly.

## 4. Result

**Verdict by section 3: open.** Both flights end inside 350 m, but the motors stop later than 2 s after the touch in both. In wind only 4 m are left to the line.

| | Line | Wind 2.0 m/s from 340 deg | No wind |
|---|---|---|---|
| Lost at | | 160 m from home, 53 m high | 166 m from home, 56 m high |
| Script acts after the loss | | 3.4 s | 3.4 s |
| **Touch, distance from home** | 350 m | **346 m**, kept by 4 m; comes to rest at 349 m | **244 m**, kept |
| Time from the loss to the touch | | 45.3 s | 46.7 s |
| **Sink at the touch** | 1.2 m/s | 1.02, kept | 1.14, kept |
| **Motors off after the touch** | 2 s | **7.9 s, missed** | **2.3 s, missed** |
| Motors stopped in the air | never | never | never |
| **A motor at full** | never | never | never |
| Highest output before / after the touch | | 0.82 / 0.87 (over 0.85 for 0.05 s) | 0.80 / 0.73 |
| Side speed at the touch | written down | 3.4 m/s | 1.9 m/s |
| Largest lean after the touch, at the end | written down | 15 deg, stands | 3 deg, stands |

The time after the touch counts from the first contact of a foot. In wind the aircraft hops, so from its last lift-off it is 5.2 s, without wind 1.2 s. The normal lines for side speed are 0.5 and 0.9 m/s. The simulated aircraft stands on four feet on flat ground; a wing tip or a propeller that hits the ground is not in the model. **That it stays upright here shows nothing about grass.**

### Against the three calculated rows

| Row of T-441 (2.0 m/s of wind) | Farthest of all moments | The same calculation for the moment of the wind flight | Flown |
|---|---|---|---|
| Only with the wind | 317 m | 329 m | 346 m |
| Own motion lasts | 356 to 389 m | 291 to 325 m straight on, 329 to 387 m turning | 346 m |
| Largest one in the worst direction | 418 m | 429 m | 346 m |

329 m is more than 317 m because the turn ends 1 to 2 s after the radio is lost. The calculation of T-441 let the aircraft go on turning for 3 s, so its rows are up to about 12 m too low.

### Did its own motion last?

**Yes, in both flights, down to the ground.** Over the last 10 s it is 2.7 m/s in wind (2.5 in `judge444.txt`, which does not know the direction of the gusts; rebuilt by the review) and 2.1 m/s without. It turns, as in the recordings: first back against the flight direction, then across to the left. In the flight without wind it alone carries the aircraft 67 m during the descent.

Both flights make nearly the same way through the air: 150 and 157 m ahead of the place of the loss, 4 and 9 m to the right of its flight path there. So it repeats in the simulator.

**For the rest of the lap** (`moments444.py`, calculation from two flights, EST): with this way through the air a loss at the worst moment ends **357 to 370 m from home in 2.0 m/s of wind, over the line.** That is 0.4 to 2 % of the moments of a lap. In 1.0 m/s it is 301 to 314 m, inside. The review found the same with its own calculation (355 to 374 and 310 to 317 m). Two flights with one gust pattern do not cover other gusts.

## 5. Why

**Own motion: the autopilot's fallback estimate is wrong about level.** T-441 called this likely; the log shows it (`logs444.py`).

- 10.1 s after the loss the autopilot changes from its main estimate of position and attitude to a simpler one.
- At that moment the simpler one is 10 to 11 deg off after the hard pull-up, the main one 0.3 to 0.4 deg.
- The aircraft then holds "level" by the wrong estimate. It really leans up to 10 deg, later 1 to 3 deg, and so it moves.

The aircraft also has little drag edge on, so the speed stays for a while after the lean is gone. The review confirmed the cause from a second message in the log.

**Late motor stop: two causes.**

1. The throttle has to be under 0.6 of the hover throttle. In wind that takes 2.6 s after the first contact, because the aircraft hops and slides (up to 0.3 m high). Without wind it takes 1.2 s. The test then needs 1 s more, **so the 2 s cannot be kept with this test**, in wind or without.
2. In wind the height signal then jumps by up to 0.4 m on the ground, and each jump over 0.3 m starts the 1 s again, 10 times. The simulator gives its barometer 0.2 m of noise. How the real one behaves beside the propellers is not known.

**What the motors did until then:** in wind they still carried most of the weight for the first 2.5 s (output 0.5 to 0.7), then ran low (0.23 to 0.38) for 5 s, then stopped. The script stopped them, not the autopilot's own landing check.

## 6. What follows

- **The idea is not dead and not shown.** It ends the flight near the field, at 1 m/s down and 3.4 m/s sideways in wind, instead of a crash at 15.9 m/s or a flight 1.9 km away.
- **In 2.0 m/s of wind the circle of 350 m is up to 20 m too small for this version (EST).** In 1.0 m/s it is large enough by the calculation.
- **The other 21 flights make no sense with this version.** Three things come first:

| What | Why | Who |
|---|---|---|
| The 2 s line | This test cannot keep it. With a smoothed height, or without the height, it is still 3.7 s in wind and 2.3 s in still air (`logs444.py`), because the throttle falls slowly. Either a test without the throttle, which is faster, but a gust that holds the aircraft up for 1 s would stop the motors in the air. Or a later line, set before the next flights, **5 s for example: in the automatic landings of today the motors stop 6 to 7 s after the contact** (`landing.lua`, line 3). The line protects people near turning propellers | **Dillon** |
| The radio comes back for a moment | That starts the 2 s and the 10 s without sinking again. With one short contact every 11 s the aircraft never comes down (review, in the stand-in). The stop has to count once only | trial script |
| Noisy height | a smoothed height for the touch test, and a stand-in test with the noise and the slow throttle of these flights | trial script |

- **A lead for the own motion, not tried:** the setting `AHRS_OPTIONS` 2 keeps the main estimate in the hover (`AP_AHRS.cpp:2153`, 4.7.3). Its error at the change-over was 0.4 deg instead of 10. But in these flights it grows to about 2 deg after 30 to 35 s, as large as that of the fallback. The review's rough model gives 57 instead of 67 m of own motion (EST), so it may help little. Whether the main estimate stays healthy without a GPS is not checked. It would give the touch test a smoother height.
- **Smallest next step, needs a new go:** the same two flights with the three points settled.

Nothing on the aircraft changes: `landing.lua`, `entry.lua`, `A.param`, the flight card and the parts list are as before.

**Not checked:** a real barometer beside propellers, steadiness at 2.0 m/s of sink in real air, the fall at the touch, other gusts, other places on the lap, one of the two lost first.

Files in `redesign/qp/A/mechanism/out/T441_contain/T444_flights/`: `judge444.txt` (every number of section 4, second by second), `moments444.txt`, `logs444.txt`, each beside its script. The recordings are in `redesign/qp/A/sitl/runs/T444_both_a340` and `T444_both_calm`.
