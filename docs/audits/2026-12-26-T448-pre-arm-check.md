# T-448: what the forced arm of the simulator may have hidden

2026-12-26. Question of the audit session after T-446. From recordings only, nothing flown, `A.param` and the settled scripts unchanged. The simulator arms with the code 21196, which goes past the autopilot's pre-arm checks. Looked at: round FN7b (809 flights), T-435 to T-437 (143 counted flights and 92 trials). Script and numbers: `redesign/qp/A/mechanism/out/T448_prearm/prearm448.py`, `.txt`.

**Answer: no flight with a transition or a landing flew without its scripts. No fault in `A.param` was hidden. One rule was: the aircraft does not arm on a pack under 16.0 V at rest, and the plan for the practice landings needs that.**

## 1. Scripts

| Flights | Number | All three scripts loaded | Script error or out of memory |
|---|---|---|---|
| FN7b, transitions and landings | 797 | 797 | 0 |
| FN7b, hover-only | 12 | **`spin_cap.lua` only** | 0 |
| T-435 (84 + 15) | 99 | 99 | 0 |
| T-436 / T-437 | 44 | 44 | 0 |
| Trials of T-435 and T-436 | 92 | 92 | 0 |

- **Running to the end:** `spin_cap.lua` wrote its text every 10 s in all 1,044 flights, longest gap 10.7 s.
- **The 12 hover-only runs flew without `landing.lua` and `entry.lua`:** `FN7_belly5`, `_h60s1` to `_h60s3`, `_h70s1`, `_h70s2`, `_h80s1`, `_h90s1`, `_w7_0`, `_w7_45`, `_w7_90`, `_w8g`. Another runner flies them (`run_case.py`), which puts only the spin cap on the card. They hold a hover in QLOITER for 49 s, with no transition and no landing.
- **Their verdict:** strictly it holds for an aircraft without the two scripts. By the code the scripts change nothing that acts on such a hold: the lean cap of `landing.lua` starts only after a change of mode at over 8 m/s (`V_ON`), and `entry.lua` waits for the switch. The round table says so now. **They do not count as flights of the final configuration until flown again.** They stand in a table of their own, none is among the 797.

## 2. Pre-arm messages

Before arming there were two texts, in every round the same:

| Text | Flights | Simulator only? |
|---|---|---|
| `PreArm: AHRS: not using configured AHRS type` | 1,044 of 1,044 | **Yes.** It comes once, 30.7 s after the start. The main position estimate is in use at 47.8 s, the runner waits for it and arms at 50.9 s. The aircraft waits for it too |
| `PreArm: Battery 1 below minimum arming voltage` | 1,042 of 1,044 | **No, a real rule.** `BATT_ARM_VOLT` is 16.0. The simulated packs start part-used on purpose, at 14.92 to 15.65 V. The two flights without the text have 16.2 and 16.8 V. The aircraft starts on a full pack (battery sheet), so the setting is right |

**The battery rule collides with the plan for the practice landings.** Nobody had seen it.

- `SCHEDULE-A.md` counts about 6 landings a pack for 40 landings (steps 4f, 5, 5a, 5b and 6). Each one ends with the motors off, so each needs a new arming.
- We take a pack to be at 16.3 V at rest after 250 mAh (`EST`, T-421, never measured). In a straight line that is 16.0 V after about 400 mAh. A hover takes about 25 A (384 W measured in Alabama, `proofs/claims_a1_flight.py`, at 15.5 V), so **after about 1 minute of hover the aircraft does not arm again.** That is one or two landings a pack, not 6.
- Six a pack is tight in any case: 2,010 mAh down to the warning at 790 mAh are 4.8 minutes, 48 s for each landing with its take-off.
- The battery sheet is stricter still: one full pack per flight, never fly a part-used pack again.

| Way | What it gives | What it costs |
|---|---|---|
| **(a) A lower `BATT_ARM_VOLT` for the hover sessions only** | 6 landings a pack, if the number is right | The number is not known yet. 15.2 V would give only 2 or 3 landings on the straight line. Simulated hovers at 14.92 V at rest are covered (257 flights) |
| (b) One or two landings a pack | No setting changes | 20 to 40 packs. At two packs a morning that is 10 to 20 mornings; the plan has 7 hover mornings and 3 days of slack. **Does not fit** |
| (c) Several landings without switching off | No setting changes | Does not practise the last step, motors off at once |

**We recommend (a), with the number measured in TP-1 and not guessed now:** the voltage at rest at which about 1,100 mAh are left (the 790 mAh of the warning and one more landing). TP-1 step 3a now measures it, with no new equipment. Way (a) needs three things with it:

- **The pack stays plugged in and the autopilot is not restarted between the landings.** The autopilot counts the charge from its own start. A part-used pack that is plugged in again counts from 0, and the 790 mAh warning would come too late. After unplugging or a restart: a full pack.
- Three texts have to say the same: A-P23 in `REQUIREMENTS-A.md`, the battery sheet, the pre-flight list (parts B and D). **Not changed, Dillon decides.**
- 16.0 V is set back and read back before the first flight with a transition.

**The rule touches other steps too.** With the props off and armed (test plan 2, 2b to 2d, 4b, 4b2) a pack at storage charge does not arm: use a full one. Step 7c has to arm first and then take the battery reading away. Step 4d cannot try the text for a weak pack from the ground, only at the end of a hover. The test plan says so now.

**What the one message at 30.7 s cannot show:**

- The attitude check reports only its first fault. "Not using configured AHRS type" can cover a later one of the estimator. **Partly closed:** 148 flights reported again after the landing. The 131 with a GPS name no attitude fault, only the pack, the landing mode, in which nobody can arm, and in 14 flights the radio that was switched off on purpose. The other 17 are flights with a lost GPS.
- The checks that run only at the moment of arming never ran: sticks centred, throttle at the bottom, motor kill switch off, log running. The pre-flight list asks for the throttle and the kill switch. Sticks that are not centred give a text ("Arm: ... is not neutral") and no arming, so that is safe.
- **Settings that only the aircraft has**, so no simulated flight tested them: board orientation, receiver and telemetry ports, the airspeed sensor `ARSPD_TYPE` 1 (100 in the simulator), motor signal type 5 (0), `INS_LOG_BAT_MASK` 1, the switches of the radio (`RC5_OPTION`, `RC9_OPTION`, `RC_OPTIONS`), the places of GPS and board, the scaling of the battery sensor, calibration of compass and accelerometers. A pre-arm fault in one of them shows on the calibrated board. TP-2 now asks for it. **Proposed for the pre-flight list, part D, not changed:** "no PreArm text for 1 minute" before arming.

## 3. Script memory

| Question | Answer |
|---|---|
| Heap in the simulator | 100,000 bytes, the same as `A.param`, shared by all scripts |
| Do three scripts fit? | **Yes in the simulator.** If they need more, version 4.7.3 enlarges the heap while armed and says "Required SCR_HEAP_SIZE over ..." (`lua_scripts.cpp`). Disarmed it gives a fault text instead. Neither is in any of the 1,032 flights with three scripts |
| How much do they use? | **About 77,200 bytes in the simulator (EST):** 81,610 at most, measured the same day in the two flights of T-450 with the trial script, which is 4,364 bytes larger than `landing.lua`. The compiled scripts alone take 44,800 bytes on the PC (`mem448.lua`) |
| Does it carry over to the 32-bit board? | Probably on the safe side: pointers are half as long, numbers the same. **Not shown.** Whether the board can give 100,000 bytes at all is not shown either |

**New pass line in TP-2 (`TEST-PLAN-O4B.md`):** all three scripts running for 10 minutes with `SCR_DEBUG_OPTS` 8 and `LOG_DISARMED` 1. The log then has a table `SCR`; the largest `Total_mem` is at most 80,000 of 100,000 bytes (20 % free, `EST`), none of the memory texts, then both settings back to 0. In the simulator the settled scripts leave about 23 % free (EST, T-450, section 6).

## 4. The runners

- **Before:** the load check and the stop were only in the copy of the runner for T-446, and the stop knew one kind of script fault.
- **Now:** `run_fwd.py`, `run_case.py` and `run_fwd_t444.py` all use `redesign/qp/A/sitl/prearm_check.py`. Before the simulator starts, every script on the card is counted (`lua_limits.py`; `landing.lua` 81, `entry.lua` 68, `spin_cap.lua` 23 of 100). Before the arm command the run stops with exit code 1 on any of these: a script fault or memory text, a missing start message, a pre-arm text without an explanation, and the script texts that the pre-flight list calls no flight ("out of range", "differs from the script", "cannot set").
- **The list of explained texts has two lines,** and each holds only under its condition: the estimator text before the main estimate is in use, the battery text when the simulated pack starts below `BATT_ARM_VOLT`.
- **`run_case.py` now puts all three scripts on the card.** Before, the next hover-only round would have flown without `landing.lua` and `entry.lua` again. Every result file now names the scripts that were on the card.
- **`texluac` is needed for every flight now** (`sitl/TOOLCHAIN.md`). `prearm_check.py` and `lua_limits.py` are new and must go into the same commit as the runners.
- **Checked:** 1,048 recorded flights, stopped are the two of T-446 and no other; 27 made-up cases; 3,179 recordings since T-400, stopped besides those two only 38 trials of T-400, whose command line set `Q_WP_SPD` to 3 while the script had 5 (24 December, not in the final round); the start part of each runner with made-up messages. **Tried in the simulator on the same day** with `run_fwd_t444.py` (T-450: both flights passed it and took off); `run_fwd.py` and `run_case.py` not yet. `run_case.py` starts listening after 30 s, so it cannot see the start messages. It checks the faults and the text of the spin cap.
- **The gap of section 2** (the check speaks once, too early): all three runners now ask the autopilot to run its pre-arm checks again when the main estimate is in use (command 401). In the two flights of T-450 only the battery text came then, so nothing was hidden behind the estimator text.

Reviewed: `2026-12-26-T449-review.md`, pass with fixes, all worked in here.
