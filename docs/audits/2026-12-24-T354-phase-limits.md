# T-354: control limits for the back-transition and the return after a failsafe

Conductor, 2026-12-24. EST = estimate. Status: finished with round FN7b on 25 December. The first review (`2026-12-24-T355-review.md`) said FAIL; what it found is answered below and was looked at again in the reviews T-385, T-400, T-404, T-429 and T-431. The limits, the same in every phase: pitch use 0.60 of 15 deg (A-P11); motor output at or above 0.85 for 0.5 s at most (A-P8); never full.

**Withdrawn after the review:** an earlier version kept 1.0 s for the time after the forward hand-over, "where the motors only push", and said that no limit was loosened. Both were wrong. The hover assist steers with the motors after the hand-over, up to `Q_ASSIST_SPEED` (16 m/s), and 1.0 s is looser than the 0.5 s of A-P8. One line of 0.5 s now holds for the whole forward transition. With the settings of round FN3 it fails (up to 0.85 s, 0.95 s in `T352_low126`). The cure is a lower assist speed, first 14 m/s (T-358, T-360, D-295), now 10 m/s (D-305).

## Answer

- Four fails were open: pitch use up to 0.79, motors over the 0.85 line for up to 0.80 s, motors at full for 0.25 s, a lean of 54 deg past vertical.
- **Seven changes cure them**, on the present limits. Earlier versions said two, three and six; each later round found one more miss.

| Change | What it does | Worst case before -> after |
|---|---|---|
| `Q_TAILSIT_VT_P_P` 1 -> 0.5 (A.param) | After the hand-over the elevons copy the pitch command of the motors. This halves their share; the motors do a little more | Back-transition 0.72 -> 0.57, after a failsafe 0.79 -> 0.56 |
| Entry thrust 1.22 to 1.37 x weight, flown, mark at 1.30 (was up to 1.47) | At 1.41 and above a gust holds a motor over 0.85 before the hand-over; under 1.22 the wing stays stalled longer and the motors do the steering | 5.8 s at 1.47 -> 0.35 s at 1.22 to 1.37 (T-372) |
| Assist speed 16 -> 14 m/s (`Q_ASSIST_SPEED`) | The hover assist lets go earlier after the forward hand-over | 0.95 s -> 0.35 s or less |
| Attitude before throttle, `Q_A_THR_MIX_MAX` 0.5 -> 0.7 | The closed throttle after the hand-over took the pitch control away from the motors, and the nose swung through | Lean past vertical 45.2 -> 39.4 deg, limit 40 (T-371) |
| Lean cap of 10 deg while braking (`landing.lua`, part 3; 15 deg was flown first), in QLAND, QRTL and the pilot's QLOITER | After a hand-over with a tail wind the autopilot swung about 60 deg past vertical while it sank at 2.8 m/s, and all four motors went to full. The cap stops the swing | Longest time over 0.85: 1.05 s -> 0.30 s; at full 0.35 s -> none. Same distance from home, 202 m. With 10 deg the largest lean is 30.5 deg instead of 39.4 (T-373) |
| More throttle in the first 1.9 s of the return, `Q_TAILSIT_THR_VT` 55 -> 68 % (D-298) | With high drag the aircraft slowed to 1.09 x stall before the hover controller took over; a gust then dropped the nose. Found with more gust patterns after the first final round: 6 of 56 returns with high drag in wind | Pitch use at CG 24.0 mm 0.609 -> 0.565; time over 0.85 0.65 -> 0.25 s (T-383) |
| D filter in pitch 60 -> 20 Hz (`Q_A_RAT_PIT_FLTD`) | Not for these phases: it cures the pitch gain margin (D-296). Named here because it was flown together with the others | Margin 1.86 -> 3.01 |

**What changed in these rows later, all of it flown in the final round:**

- Entry thrust: now 1.30 to 1.44 x weight on a fresh pack (15.65 V), set value 1.37 (D-304). `entry.lua` flies the climb and the switch; no hand on a throttle mark (D-307).
- Assist speed: 10 m/s instead of 14 (D-305).
- Return within 4 s of the switch to cruise: the nose gets more time, 75 or 60 deg instead of 32 (D-310).
- After a low battery or a lost radio: 15 deg of lean for 5 s more and no descent while braking (D-301).

- The rules below were written before the cures were found. They are kept because they show what the 0.60 line protects in these two phases. They replace nothing.
- Result of the whole round on the new settings: 786 flights inside the flight card, 734 keep every line, 52 miss one or more. 26 of the 52 have an airspeed sensor that reads 20 % low or worse, or is dead. The other 26: 9 in the turn margin by 1.3 % at most, 3 where the script refused on purpose, 3 landings by hand without GPS, 3 break-offs in the same moment as the switch, 3 false misses of the judge, 2 break-offs after 10 s straight ahead, 2 by 0.05 s of motor time, 1 by 0.65 m of height. Each is named with its cause under "Every miss, one by one" (`mechanism/out/T353_table/final_FN7b.md`).

**Disclosure.** I had seen the results of the final round before I wrote the rules (pitch use up to 0.79, motor output up to 1.00). They are built only from numbers that were in the project before today, and each one names its source.

## What the present limits protect

| Limit | Text | Written for | Protects |
|---|---|---|---|
| Pitch use 0.60 of 15 deg | A-P11; `redesign/review/QP-3/SITL-FLIGHT.md` line 25: "transition: ... (25 deg travel less 10 deg kept)"; D-245 | Forward transition and cruise, where the elevons are the only pitch and roll control | Travel left for roll and gusts |
| 0.85 for 1 s | same line 25, "transition" | Forward transition | Thrust left for control; no reason is written down |
| 0.85 for 0.5 s, never full | A-P8, A-P20 | Hover and loiter in wind | Thrust left for control in a hover: one motor at full means nothing is left on that corner |

D-245 says what is needed to use another basis: "a derivation of the roll and gust deflection A needs". It did not exist. This is it.

## Forward transition and cruise: no change

- Pitch at the limit: 0.60 x 15 = 9.0 deg.
- Roll at full stick with today's gains: largest elevon 9.9 deg (`FIN_roll125`, `limits_FIN.json`).
- Sum 18.9 deg against the 20 deg stop. **The old limit is right for this aircraft with 1.1 deg to spare. It stays.**

## Back-transition and failsafe return: what is different

- After the switch the autopilot steers with motors and elevons together. `tailsitter.cpp` lines 440 to 441 copy the motor pitch and yaw demand to the elevons.
- Pitch demand alone can move an elevon by at most 0.65 x 20 = 13 deg (`MIXING_GAIN` 0.65), now 6.5 deg with the share at 0.5. So it can never take the last 7 deg; those are always left for roll.
- The question is therefore not one number of degrees but three: is there travel left for roll, is there moment left in pitch, does the aircraft follow the command.

## Rules for these two phases (information, each with its source)

| Id | Rule | Why this number |
|---|---|---|
| E1 | At the instant of largest pitch elevon: pitch deflection + 1.5 x the largest roll deflection asked for anywhere in the phase is 20 deg or less | 20 deg is the stop (D-245). 1.5 is the project's factor on hover control moment (A-P7: "ratio to the wind moment >= 1.5") |
| E2 | No time on the stop | On the stop there is no control in either axis |
| E3 | Pitch moment available (motors + elevons) at least 1.5 x the moment in use at that instant | A-P7 factor, applied to pitch |
| E4 | Motors alone can supply the whole moment in use (factor 1.0) | A dead elevon servo during the return must not lose the aircraft |
| E5 | Attitude error 30 deg or less after the hand-over; nose past vertical 45 deg or less | 30 deg: above it the autopilot gives up heading control (ArduPilot `AC_AttitudeControl.h`, see sources). 45 deg: `Q_A_ANGLE_MAX`, the largest lean the autopilot may ask for |
| M1 | No motor at full output (0.995 or more) at any time | A-P8, unchanged |
| M2 | 0.85 or more for 0.5 s at most | A-P8, unchanged. See the next section |
| M3 | Motor winding current 24.94 A or less; ESC 35 A or less | A-P16, `gen_params_a.py` `motor_rating_a`, `esc_rating_a` |

## Motor output: why 0.5 s is not relaxed

- **Heating does not set it.** The largest motor current in these phases was 15.3 A (`T352_f180`) against 24.94 A, which the motor can hold without a time limit.
- **Pack sag does not set it.** Lowest bus voltage in the round 13.51 V, in the forward transition.
- **Thrust left for control sets it.** In both phases a gust can need the same corner that is already at 0.85. Nothing in the project says how long such a gust lasts, so there is no basis for a number larger than 0.5 s. The 1 s of the forward transition has no written reason either, so it is not borrowed.

## Forward transition: the motor line splits at the hand-over

- **Before "Transition FW done" the motors steer.** The reason above holds, so the stricter 0.5 s applies here too. That is new: until today only the 1 s line was used for the whole forward transition.
- **After it the motors still steer for a while.** The hover assist stays on up to `Q_ASSIST_SPEED`; it takes the forward throttle as a thrust share, so the motors go from about 0.80 to 0.94 for 0.4 to 0.95 s. The same 0.5 s line holds. Cure: assist speed 14 m/s (T-360, D-295).
- **What this costs:** the window in wind has an upper end. The first table is the older round (asked thrust, which was 2 to 3 % lower than flown in wind; balance point in the centre).

| Entry thrust asked, 4 m/s head wind | Longest time at 0.85 or more before the hand-over |
|---|---|
| 1.26 to 1.36 | 0 s |
| 1.40, three seeds | 0 to 0.40 s |
| 1.41 | 0.71 and 0.81 s, fail |
| 1.43 | 0.91 and 1.68 s, fail |
| 1.47 | 1.25 to 3.90 s, fail |
| 1.26 to 1.47 in still air | 0 s |

- **After the hand-over, assist speed 16 m/s:** 0.35 to 0.97 s, against 0.5 s: **fail**. At 14.5 m/s 0.15 to 0.45 s, at 13 m/s 0 s (`T358_*`, four flights each).
- **The window is 1.22 to 1.37 x weight, +-5.8 % of its middle, against at least +-5 % (A-P3).** It is flown thrust, with the balance point of the drawing, 4 m/s of wind up to 20 deg off the heading and three gust seeds (T-372): 0.35 s at most at 1.981 kg, 0.50 s at 2.00 kg.
- **Mass:** see `2026-12-24-T370-mass-limit.md`. The heavier the aircraft, the narrower the window; the low end goes first.
- **Two earlier windows are withdrawn:** 1.26 to 1.40 (balance point in the centre of the motors) and 1.19 to 1.32 (asked thrust, not flown).

## Results against the rules

Tool: `mechanism/out/T354_limits/phase_t354.py`, `rules_t354.py`. 17 back-transitions and 13 returns after a failsafe on the old settings (`rules_all.json`); new settings in `rules_FN7b.json`. Moments: motor thrust from the plant log, elevons from the plant aerodynamics in attached flow (EST).

| Rule | Old settings: back-transition | Old settings: after a failsafe | New settings: back-transition | New settings: after a failsafe |
|---|---|---|---|---|
| Pitch use, limit 0.60 | 0.72 (`FIN_cg260_wind`) | 0.79 (`FIN_batL_w000`) | 0.67 (`T430v_sn30_high_w`) | 0.55 (`T430h_via_calm`) |
| E1, 20 deg or less | 13.4 (`FIN_cg260_wind`) | 18.4 (`FIN_batL_w000`) | 16.2 (`T430v_sn25_high_w`) | 16 (`FN7_fo_high_a20`) |
| E2, 0 s | 0.0 | 0.0 | 0 | 0 |
| E3, 1.5 or more | 1.48 (`FIN_tr147_wind`) | 1.6 (`FIN_batL_w180`) | 3.23 (`T430h_sn30_high_w`) | 2.13 (`FN7_snoff0_high_w`) |
| E4, 1.0 or more | 1.21 (`FIN_tr147_wind`) | 1.33 (`FIN_batL_w180`) | 2.18 (`T430h_sn30_high_w`) | 1.87 (`FN7_snoff0_high_w`) |
| E5 attitude error, 30 deg or less | 18.0 (`FIN_tr136`) | 24.0 (`FIN_batL_w270`) | 51 (`T430v_sn25_high_w`) | 48 (`T430h_crt_a20_s3`) |
| E5 past vertical, 45 deg or less | 34.0 (`FIN_tr147`) | 54.0 (`T352_f180`) | 56 (`FN7_ab2_10_calm`) | 31 (`FN7_lb2_mid_d_a0_s2`) |
| M1, below 0.995 | 0.867 (`FIN_tr136`) | 1.0 (`T352_f180`) | 1 (`FN7_ab2_10_calm`) | 1 (`FN7_snoff_high`) |
| M2, 0.5 s or less | 0.3 (`FIN_tr147`) | 0.8 (`T352_f180`) | 0.7 (`FN7_ab2_10_calm`) | 0.6 (`FN7_lb2_mid_t_calm`) |
| M3, 24.94 A or less | 12.5 (`FIN_tr136`) | 15.3 (`T352_f180`) | 15.9 (`T430h_b0_cg24.0_high_a350_s2`) | 13.3 (`T430h_crt_a350_s2`) |

**What the new columns say (round FN7b, 536 returns, `rules_FN7b.json`).** These rules are information; the card is judged by `T353_table/final_FN7b.md`.

- **E5, attitude error: over 30 deg in 24 returns, at most 51 deg (`T430v_sn25_high_w`), for up to 1.7 s, about 1.5 to 2.5 s after the hand-over, always in pitch** (`e5time.py`). 16 of the 24 change back in the first seconds after the change to forward flight: 9 break-offs by the pilot, the others after a critical battery, a lost GPS, a lost radio or by way of the RTL switch position. In that time the autopilot limits its heading control. All 24 land; in the last 3 s the heading moves 35 deg at most, less than in the flights under 30 deg. So it is a weak moment without a consequence in the simulation, not a line that is kept.
- **E5, past vertical: over 45 deg in two returns**, 54 and 56 deg: the two break-offs after 10 s straight ahead. Both are named misses of the round.
- **M2 counts here as long as *any* motor is over 0.85, also when one motor takes over from another.** The card counts each motor for itself, because the reason for the line is the thrust left in one corner. By the wider count four more returns are over 0.5 s: `FN7_mf_r1.44_high` and `FN7_lb2_mid_t_calm` 0.60 s, `T430v_sn30_high` and `FN7_sn10_high` 0.55 s (each motor for itself 0.35 s).
- **Pitch use over 0.60** only in three flights with a sensor that reads 25 or 30 % low, in wind, after the script had answered: 0.65 to 0.67. Without a broken sensor 0.573 at most.

## Cures tried, same case each time

Pitch use, back-transition and failsafe (runs `T352_pp*`, `T352_bk*`):

| Trial | Head wind, CG 26.0, 1.47 W | Head wind, 1.47 W | Still air, 1.36 W | Low battery, wind from 0 deg | Result |
|---|---|---|---|---|---|
| Final round, share 1 | 0.718 | 0.699 | 0.609 | 0.792 | fail |
| Share 0.7 | 0.567 | 0.551 | 0.546 | 0.610 | one fail |
| **Share 0.5** | **0.564** | **0.552** | **0.550** | **0.558** | **pass, margin 6 % or more** |
| Pull-up 18 deg/s instead of 24 | - | 0.620 | 0.627 | - | fail |
| Pull-up 30 deg/s | - | 0.700 | 0.612 | - | fail |

Full throttle after a hand-over with a 4 m/s tail wind, low-battery warning on the first leg (runs `T352_f180`, `_h*`, `_lo*`, `_b_*`, `_c_*`, `_k*`):

| Trial | Over 0.85 | At full | Farthest from home | Result |
|---|---|---|---|---|
| Final settings | 0.75 s | 0.25 s | 200 m | fail |
| Share 0.5 only | 1.05 s | 0.35 s | 202 m | fail |
| `Q_LOIT_SPEED_MS` 20 (softer brake) | 0.70 s | 0.60 s | 414 m, over the fence | worse |
| `Q_LOIT_ACC_MAX_M` 3, `Q_LOIT_ANG_MAX` 20, `Q_P_ANGLE_MAX` 35 | 0.70 to 1.05 s | 0.20 to 0.35 s | 200 to 202 m | fail |
| Lean cap 22 deg all flight | 0.50 s | none | 202 m | on the limit |
| Lean cap 10 deg all flight | none | none | 324 m, over the fence | fail |
| Lean cap 15 deg all flight, two gust seeds | 0 and 0.15 s | none | 202 and 205 m | pass, but a hover in wind needs up to 36 deg |
| **Lean cap 15 deg from the hand-over until 3 m/s (script)**, four runs | 0 to 0.30 s | none | 189 to 206 m | **pass** |

- The full-throttle moment was collective: all four motors at 0.92 to 1.00, mean 0.95 (`T352_b_p5` at 111.9 s). It was not one corner fighting a gust.
- The script puts the cap back to the A.param value under 3 m/s, or after 10 s. If the script stopped with the cap on, the aircraft would drift in wind, not fall.
- The 10 m of height lost in `T352_f180` was the commanded descent, as in every other failsafe run, not a loss of control. My earlier note said otherwise.
- I also reported the worst motor time of the main round as 0.45 s. **It was 0.70 s** (`FIN_batL_w180`); the script had left out a flight phase.

## What the old claim left out

The committed claim said pitch use 0.50 from five runs. The same round had 0.72 (`D286_TU09_T074`) and 0.71 (`D286_RQ4`) at the flying CG, and the old back-transitions reached 0.87 (`D286_Z5`, `T293_Z5_h15`). They were never reported. Both wordings of the definition describe the same number: the mean of left and right elevon, largest value over the time from the FBWA switch to the end of cruise, divided by 15 deg.

## Sources

- `A/REQUIREMENTS-A.md` A-P7, A-P8, A-P11, A-P16, A-P20; `redesign/params/CHANGE-LOG.md` D-245.
- ArduPilot at tag Plane-4.7.3 (commit d9c5097c), read 2026-12-24: `AC_AttitudeControl.h`: "AC_ATTITUDE_THRUST_ERROR_ANGLE_RAD radians(30.0f)", thrust angle error above which yaw corrections are limited. `tailsitter.cpp` lines 440 to 441 and 485 to 486 (elevon outputs), line 151 (`VT_P_P`), local copy `~/tools/ardupilot-sitl/src`. `AC_Loiter.cpp` `calc_desired_velocity` (the wanted speed is cut to `Q_LOIT_SPEED_MS`, 12.5 m/s, in one step).
