# T-421: the thrust of the forward transition set by a script, not by hand

Conductor, 2026-12-24. EST = estimate, CALC = calculated in the plant model. `A/` = `redesign/qp/A/`. Asked for by the conductor of the audit at 22:35: both the +-5 % window that keeps failing and the 19 of 20 misses of T-418 come from a hand on a stick. Status: taken as D-307 (section 7). Reviews: T-422 (REJECT, E1), T-423 (REJECT, F1; second look PASS 2026-12-25). Flown in the last round FN7.

## 1. What sets the thrust (ArduPlane 4.7.3)

| Question | Answer | Source |
|---|---|---|
| Thrust while the nose comes down | `MAX(Q_M_THST_HOVER, last throttle)`. The stick is not read. The result becomes the "last throttle", so it holds until the hand-over | `tailsitter.cpp:869`, `AC_AttitudeControl_Multi.cpp:351` |
| Does it depend on the forward mode? | No. FBWA, CRUISE, AUTO and RTL run the same lines | `tailsitter.cpp:830 to 882` |
| So what did the hand do? | It set the last throttle in QSTABILIZE, one second before the switch | `A/sitl/run_fwd.py`, `t_qstab` |
| After the hand-over | FBWA: the stick is the throttle. CRUISE, AUTO: the speed controller | `servos.cpp:630`, `Attitude.cpp:505` |
| The short drop to idle in CRUISE | Every change to a mode with automatic throttle starts with the throttle held at zero until the next check | `mode.cpp:113`, `servos.cpp:97 to 150` |

**The cures side by side**

| Cure | Sets the thrust? | Verdict |
|---|---|---|
| A parameter alone: `Q_M_THST_HOVER` 1.5 times too high all the time | Yes | No. The position hold, the landing check and `landing.lua` use the same value: the aircraft climbs when a hover mode starts, and the ground cap of D-294 looks at the wrong line |
| Automatic take-off and transition in AUTO | No. It starts with the throttle of the height hold, about 1.0 x weight, far under 1.30 | No, not without a script as well |
| A few lines in a script | Yes: the hover value 1.51 times too high for 0.1 s | **Tried here** (`A/sitl/lua/entry.lua`) |

## 2. What the pilot does

1. Hover in QLOITER at 35 m, throttle stick centred. Wait for "FORWARD READY" on the screen.
2. Move the mode switch to position 3. Nothing else. The stick stays centred until the landing.
3. **To break off: move the switch back.** That is the autopilot's own mode change and works without the script.

The CRUISE position of the switch is QLOITER in `A.param`. Only the script turns it into QSTABILIZE, when the hover throttle, the pack (15.6 V at rest or more; the autopilot's own estimate reads 0.14 V less in the simulator, so the line in the script is 15.45) and the height (30 m or more) are good. Then the script flies one second straight up, brings the nose down in FBWA and goes to CRUISE just before the hand-over. Without the script the switch does nothing: no script, no forward flight. If the script dies between "ready" and the switch, the switch gives a hover in QSTABILIZE, never a forward transition at hover thrust.

## 3. How exact is it?

| Source of error | Hand on a stick mark | Script | Basis |
|---|---|---|---|
| Mass, air density | The mark is set once. 1.85 to 2.02 kg moves the hover throttle from 0.308 to 0.344 (12 %) | None: they are in the hover throttle measured seconds before | CALC, plant model |
| Pack voltage, 15.45 to 16.6 V | The hover throttle moves between 0.319 and 0.336 (5 %) | 0.6 %: the factor would have to be 1.504 to 1.521, the script uses 1.51 | CALC, plant model |
| Reading of the hover throttle, with the rows above, in wind up to 2.0 m/s | in the mark | -1.0 to +1.3 %, mean +0.2 %, scatter 0.7 % | 18 flights, section 6 |
| Factor between hover and entry throttle | the same | 1 % (EST) once the thrust stand has measured it (TP-1); until then the thrust curve 0.55 is an estimate | EST |
| Hand | 2 to 3 % (EST), and the switch-and-stick timing of T-418 | none | EST |

## 4. What A-P3 becomes

A-P3 asks for a window of +-5 % because a student's hand sets the thrust. With the hand out of the loop the number has no basis. In its place:

> **A-P3 (entry set by the script):** the window that keeps every limit reaches at least twice the setting error of the script to each side of the set value. The setting error is the sum (not the root of squares) of the errors in section 3, measured where the table says so.

The stall and motor lines stay as they are. This is a derived requirement; Dillon may veto. The hand on the mark stays judged by +-5 %.

## 5. Rules, written at 22:41 before the flights that count

One flight (`T421_smoke`, 1.37, still air) was flown first to see whether the script runs.

1. **Exactness** (18 flights): 1.85, 1.981 and 2.02 kg, 15.45 and 16.4 V, still air and wind. The flown static thrust over weight, worked back from the motor output in the nose-down phase, is compared with 1.37.
2. **Window** (54 flights): the factor of the script is moved so that the asked thrust is 1.26, 1.30, 1.34, 1.40, 1.44 and 1.48. Nine cases each: the corners that missed before (CG 30.35 mm with high drag, CG 24.0 mm, 2.02 kg with wind from 340 deg, low drag), gust patterns 1 to 9. Same lines as before. The speed after the hand-over is judged from the same moment as with the hand, 1 s after it.
3. **Failures** (24 flights): the script stops 40 ms, 1 s and 3 s after the entry, with and without its own clean-up; the stored hover throttle is 7 % and 12 % wrong; the pack is under the line; the pilot breaks off after 1, 3 and 5 s; the airspeed tube dies; the radio is lost in the nose-down phase. Each has to end in a hover or a landing with every line kept, or it is named.
4. **Taken** if the clean window meets section 4, no failure flight ends worse than the same failure with the hand, and a fresh reviewer has read the script. Then FN7 flies it. The hand on the mark stays on the card only as long as the script is not proved on the bench.
5. If it is not better than the hand, the edges are moved as T-409 section 14 says.

**Added 23:04, before the flights:** the test flight entered at 1.378 x weight (asked 1.37), but fell to 0.961 x the stall speed after the hand-over. Cause: the script went to CRUISE at 35 deg of nose, 1.1 s before the hand-over. CRUISE holds the height it has at the switch. The aircraft climbed 5 m more, so it was too high and too slow, and the speed controller cut the motors to 0.45 (`T421_smoke`). The switch has to come just before the hand-over (20 deg of nose). Rule 0: three angles, 21, 23 and 26 deg, six cases each (18 flights). The one with the highest lowest speed at 1.30 and 1.37 is taken, if no other line is missed; it is then fixed for rules 1 to 3.

**Added 23:11, after 14 of the 18 flights of rule 0:** the switch angle cures the speed (1.08 to 1.21 x stall speed in all 14), but in 9 of them the angle of attack before the hand-over is over the limit (12.7 to 17.9 deg, limit 12.3). Cause: with the hand the aircraft flies straight up for one second at the entry thrust before the nose comes down; the script left that second out. It then climbs 10 m less until the hand-over (15.6 m against 25 m in the same gust pattern) and the air comes from the belly side. Rule 0b: the same six cases with that second put back (switch to CRUISE at 21 and 23 deg), and without it but with the nose coming down at 10 and 12 deg/s (24 flights). Taken is the one without a miss; if several, the one with the largest smallest margin over angle and speed; if none, the script is not the cure.

**Added 23:22, after rule 0b and before the flights of rules 1 and 2:** taken is the second straight up with the switch to CRUISE at 21 deg (section 6). Rule 2 flies seven thrusts instead of six, asked 1.22, 1.26, 1.30, 1.34, 1.38, 1.42 and 1.44, nine cases each (63 flights), because the lower edge now has room and the upper one is held by the motor line of the 2.02 kg aircraft on 15.45 V. The clean window goes from the lowest to the highest asked thrust with no miss in all nine cases and none in between. **The set value is the middle of that window** (in percent), not 1.37 because it was 1.37.

**Added 00:41, after the 41 flights of rule 3 and before the 26 that check the fixes.** Three things came out of rule 3 (table in section 6): (1) A pilot who moves the switch in the moment "FORWARD READY" appears got 3.4 % too little thrust. The script had kept its reading from the ground, and the filter had not forgotten it yet. A new steady hover now starts a new reading. (2) A radio lost in the first seconds of the nose-down phase: ArduPlane answers with CIRCLE at the height of that moment, the aircraft climbs on, and at the hand-over the speed controller cuts the motors. The aircraft dived from 65 m to under 37 m (`T421_radio1`; my simulated pilot had ended the flight there, so the bottom is not known). A failsafe that takes over before the wing carries now becomes QLAND. (3) A script that dies without its own clean-up in the nose-down phase leaves FBWA; the pilot who went back 2 s after the hand-over got 0.55 s at 0.85 and up to 0.3 s at full. The pilot now looks for "CRUISE" on the screen at "Transition FW done" and goes back after 1 s. **Asked of the 26 flights:** thrust within the -1.0 / +1.3 % of rule 1 when the switch follows READY at once; the radio lost 0, 1, 2 and 3 s after the nose starts down lands with every line kept; the late break-off keeps every line, or stays a named miss. The same radio loss is flown with the hand for comparison (rule 4).

**Added 00:52, after those 26 flights and before 18 more:** (The lean named here was not real, see the note under rule 3c in section 6; the change was kept for another reason.) the answer QLAND to a lost radio landed 8 of 8, but leaned 42 to 57 deg to stop in 5 of them (limit 40), because QLAND has no lean limit of its own while the aircraft still flies 8 to 12 m/s. The pilot's break-off into QLOITER leans 30. The script now answers with QLOITER; ArduPlane itself changes to QLAND 5 s after the loss. Every break-off now also takes the permission away: the next entry needs a new steady hover. A switch moved back to position 1 (also QSTABILIZE) in the first second stops the entry. **Asked:** the same as at 00:41, no lean over 40 deg, and six normal flights incl. both edges without a miss.

**Added 01:01, before 36 more flights: the upper edge.** `T421_z146` (1.46, 2.02 kg, wind from 340 deg) kept a motor at 0.85 for 0.75 s. The window flight of the same case had passed with 0.45 s (`T421_v15.65_w1.46_m2_a340_s1`), at the same flown thrust of 1.473. So 1.46 passed by luck: the line of 0.5 s lies there. Both edges had been flown with one gust pattern per case. Now: 1.44 with 18 other cases (15 of them at 2.02 kg) and 1.30 with high drag and 18 gust patterns. An edge holds with no miss in 18. If 1.44 holds, the window is 1.30 to 1.44 and the set value its middle, 1.37 (factor 1.51); section 4 then asks for 4.6 % up and 4.0 % down, and there would be 5.1 % on both sides.

## 6. Results

**Rule 0 and 0b** (42 flights, 23:21, `T421_n2*`, `T421_L2*`, `T421_S1*`; high drag, wind 2.0 m/s, patterns 1, 2, 4 and 8, six cases each):

| What the script does | Largest angle, deg (limit 12.3) | Lowest speed / stall speed | Flights that miss |
|---|---|---|---|
| No second straight up, CRUISE at 21 / 23 / 26 deg, 14 deg/s | 17.9 / 17.9 / 17.1 | 1.14 / 1.12 / 1.00 | 4 / 4 / 4 of 6 |
| None, CRUISE at 21 deg, 12 deg/s | 18.3 | 1.14 | 3 of 6 |
| None, CRUISE at 21 deg, 10 deg/s | 19.9 | 1.12 | 2 of 6 |
| **One second straight up, CRUISE at 21 deg, 14 deg/s** | **9.5** | **1.08** | 1 of 6: motor at 0.85 or more for 1.45 s at 1.44, 2.02 kg |
| One second straight up, CRUISE at 23 deg, 14 deg/s | 10.0 | 1.05 | 1 of 6: the same case, 1.40 s |

- Without the second no variant is clean. With it the angle and the speed are better than with the hand (T-419: 11.1 deg, 0.997 at 1.30).
- The dip after the hand-over is gone because CRUISE starts 1 deg before it, while the thrust is still held: in five of the six flights the motors stay at 0.72 or more. In the sixth the hand-over came before the first step of the speed controller and the motors went to 0.10 for one sample (0.05 s); the speed stayed at 1.18 x stall speed. With the hand it was 0.11 for 0.05 to 0.1 s after 0.4 s at 0.50 (T-409 section 13).
- 1.44 for 2.02 kg on 15.45 V does not hold here either. The limit is the motor, not the hand.

**Rule 1, exactness** (18 flights, asked 1.37, 23:48): flown 1.356 to 1.388, error -1.0 to +1.3 % over 1.85 to 2.02 kg, 15.45 and 16.4 V, still air and wind. It is highest with wind from the left and lowest with wind from the right (yaw work on the motors), +0.0 to +0.9 % in still air. No flight misses a line. The 63 window flights lie in the same range.

**Rule 2, window, one second straight up** (63 flights, nine cases each, 23:48):

| Asked thrust / weight | Largest angle, deg | Lowest speed / stall speed | Longest time at 0.85 or more, s | Flights that miss |
|---|---|---|---|---|
| 1.22 | 19.5 | 1.11 | 0.20 | 8 of 9, angle |
| 1.26 | 17.6 | 1.15 | 0.15 | 6 of 9, angle |
| **1.30** | 9.6 | 1.08 | 0 | 0 |
| **1.34** | 9.6 | 1.08 | 0.05 | 0 |
| **1.38** | 9.5 | 1.09 | 0.05 | 0 |
| **1.42** | 9.7 | 1.13 | 0.35 | 0 |
| 1.44 | 9.8 | 1.10 | 1.55 | 1 of 9, motor (2.02 kg, wind from 340 deg) |

Clean from 1.30 to 1.42, middle 1.36, 4.4 % to each side. **By section 4 that is not enough:** the setting error is 1.3 % measured plus 1 % for the factor of the thrust stand, so the upper side needs 2 x 2.3 = 4.6 %. It misses by 0.2 %.

**Added 23:50, before the next flights:** the lower edge is the angle of attack, and that comes from the climb before the nose comes down (rule 0b). The same nine cases with 1.5 s straight up instead of 1 s, asked 1.22, 1.26, 1.30, 1.42 and 1.44 (45 flights). Taken if the clean window gets wider at the bottom, does not lose 1.42 at the top, and the climb (60 m) and the highest point (100 m) hold. The rule of section 4 stays as it is.

**Result, 00:04: 1.5 s is not taken.** At 1.26 three of nine still miss (12.8, 13.5 and 16.3 deg; six with 1 s), so the lowest clean thrust stays 1.30. At 1.42 the motor time goes up to 0.50 s. One second stays.

**Added 00:05, before the next flights: the pack line.** The upper edge is a motor at 0.85 on a pack of 15.45 V at rest. The forward transition comes early: about 250 mAh of 2,800 are used, the pack then has about 16.3 V at rest (T-370). A line at 15.65 V costs nothing in the flight, and the script reads it, not the pilot. Flown: 1.42, 1.44, 1.46 and 1.48 at 15.65 V, nine cases each, **with the 3 % thrust loss of warm motors kept** (key `hot=0.97`; without it the simulator drops that loss over 15.5 V, T-409 section 15), and 1.28 at 1.0 and 1.5 s to find the lower edge between 1.26 and 1.30 (54 flights). The script used from here on has two changes: "ready" after 8 s of steady hover instead of 5, the first 2 s not read (in the first test the reading was still 0.303 at "ready" and 0.316 two seconds later), and the reading is compared with 0.92 x `Q_M_THST_HOVER` +-12 %, because that parameter belongs to a used pack. Section 4 is applied as it stands, with the set value in the middle.

**Rule 2, window at 15.65 V at rest with warm motors** (54 flights, 00:21):

| Asked thrust / weight | Largest angle, deg | Lowest speed / stall speed | Longest time at 0.85 or more, s | Flights that miss |
|---|---|---|---|---|
| 1.28, one second straight up | 13.6 | 1.11 | 0.15 | 3 of 9, angle |
| 1.28, 1.5 s straight up | 9.6 | 1.09 | 0 | 0 |
| **1.42** | 9.7 | 1.11 | 0 | 0 |
| **1.44** | 9.8 | 1.13 | 0.05 | 0 |
| 1.46 | 9.9 | 1.10 | 0.45 | 0 (a tenth flight missed with 0.75 s, `T421_z146`) |
| 1.48 | 9.8 | 1.11 | 1.50 | 2 of 9, motor |

**(Superseded at the end of this section: 1.30 to 1.44, set value 1.37.)** Clean from 1.30 to 1.46, set value 1.38 (factor 1.524), 5.8 % to each side. Asked by section 4: 2 x (1.3 + 1.0) = 4.6 % up and 2 x (1.0 + 1.0) = 4.0 % down. **Met**, with 1.2 % to spare on the upper side. The factor has to be measured to 1 % (TP-1); with 1.6 % the reserve is gone.

**A check for the real aircraft:** the climb speed at the end of the second straight up tells the thrust that was flown: 2.63 m/s + 7.14 x (thrust / weight - 1.349), scatter 0.10 m/s, that is 1.0 % of the thrust (81 flights, `T421_w*`, `T421_ex_*`). At 1.38 it is 2.85 m/s.

**Rule 3, failures** (41 flights, 00:24 to 00:36, all at 1.38 and 15.65 V, wind 2 m/s at the hand; "mid" and "high" drag where two are named):

| Failure | Flights | What happens | Lines |
|---|---|---|---|
| Script stops with its own clean-up 0.04, 0.5, 2 and 4 s after the switch | 8 | Message "entry.lua STOPPED", QLOITER by itself, lands | all kept |
| Script dies between READY and the switch | 2 | Position 3 gives a hover in QSTABILIZE at hover thrust. After 3 s the pilot goes back, lands | all kept |
| Script dies without clean-up 0.04 and 0.5 s after the switch | 4 | Climbs straight up at 1.38 x weight (54 m after 3 s) until the pilot goes back, lands | all kept |
| The same 2 and 4 s after the switch | 4 | The hand-over comes, but no CRUISE. The aircraft stays in FBWA at half throttle, the nose drops, 5 m/s of sink. Pilot goes back 2 s after the hand-over, lands | **missed in 4 of 4: 0.55 s at 0.85 (limit 0.5), 0.1 to 0.3 s at full** |
| Stored hover throttle 7 % wrong, both ways | 2 | Same thrust as with the right one (1.37) | all kept |
| Stored hover throttle 0.300 and 0.400 | 2 | Refused, stays in the hover, lands. Both sit on the 12 % line: READY for 1 s, then NOT READY | all kept |
| Pack at 15.45 V | 1 | Refused ("NOT READY, pack 15.26 V"), lands | all kept |
| Switch moved in the moment of READY | 4 | Enters at 1.332 to 1.340 instead of 1.38 | all kept, but **3.4 % under the asked thrust: a fault in the script** |
| Pilot breaks off after 1, 3 and 5 s | 6 | Back to the hover from 48 to 70 m, lands | all kept (longest 0.50 s at 0.85, limit 0.5: `T421_off5`) |
| Stick 30 or 100 us off the centre | 4 | 1.387 to 1.403 x weight, no difference seen | all kept |
| Airspeed tube comes off 1 and 3 s after the nose starts down | 2 | `landing.lua` sees it at the hand-over, hover, lands | all kept |
| Radio lost 3 s after the nose starts down | 1 | CIRCLE, RTL after 5 s, comes home, lands | all kept |
| Radio lost 1 s after | 1 | CIRCLE holds the height of that moment (54 m). At the hand-over the aircraft is at 65 m: the motors go to idle for 2 s, it dives at 9 m/s to under 37 m, `landing.lua` calls the hover | **missed: 1.1 s at 0.85, 0.5 s at full, 21.8 m/s (limit 21.6), 14.8 deg, pitch use 0.72** |

GPS lost during the entry is not flown. FBWA and QSTABILIZE do not use the position; CRUISE and QLOITER do. The pilot rule for it is the one of the card (QHOVER).

**Rule 3b, first 26 check flights** (00:42 to 00:50):

| Failure | Flights | With the script | Lines |
|---|---|---|---|
| Switch moved in the moment of READY | 4 | 1.387 to 1.395 x weight (was 1.332 to 1.340) | all kept, thrust error +0.5 to +1.1 % |
| Stored hover throttle 0.300, 0.400 | 2 | Refused | all kept |
| Script dies without clean-up, pilot goes back 1 s after the hand-over instead of 2 | 4 | No better: 0.55 to 0.65 s at 0.85, 0.25 to 0.4 s at full | **missed in 4 of 4** |
| Radio lost 0, 1, 2 and 3 s after the nose starts down, answer QLAND | 8 | Lands 8 of 8, lowest height in the next 25 s 22 m on the way down | reported as lean 42 to 57 deg in 5 of 8 (limit 40), which is not real: see the note under rule 3c |

| The same radio loss **with the hand** | Flights | Lowest height in the next 25 s | Lines |
|---|---|---|---|
| 0 s | 2 | 19 and 20 m, on the way down (the loss comes 1 s earlier here: QLAND straight from the climb) | all kept |
| **1 s** | 2 | **16 and 8 m, then climbs again** | missed: 3.7 and 3.9 s at 0.85, 1.7 s at full, 22.2 and 22.5 m/s, 15 deg |
| **2 s** | 2 | **5 and 5 m, then climbs again** | missed: 2.7 and 4.9 s at 0.85, up to 4.75 s at full, 22.8 m/s, lean 47 deg |
| 3 s | 2 | 36 m | angle 14.2 and 13.7 deg (limit 12.3) |

**So a radio lost in the first 3 s of the nose-down phase nearly flies the hand-flown aircraft into the ground, and nobody had looked at it before.** It is the strongest reason for the script.

**The dead script stays a named miss.** Two cures were looked at. The earlier pilot (above) does not help. `FLIGHT_OPTIONS` bit 10 would give the cruise throttle at a centred stick in FBWA (`reverse_thrust.cpp:161`), but it also moves the point where the stick counts as "zero" to the centre (`radio.cpp:393`), for arming and for the hover; that is a bigger change than the fault is worth. The fault needs a script that dies without reaching its own clean-up (ArduPlane stops a script that calculates for too long like that) in the 3 s before the hand-over. All 8 flights came back to the hover above 36 m and landed.

**Rule 3c, 18 check flights of the final script** (00:52 to 01:00):

| Case | Flights | What happens | Lines |
|---|---|---|---|
| Radio lost 0, 1, 2 and 3 s after the nose starts down, answer QLOITER | 8 | Hover, sinks at 0.5 m/s, QLAND 5 s after the loss, lands | all kept, see the note |
| Mode switch to RTL 1 and 3 s after | 2 | Hover (at 1 s ArduPlane itself comes home as a hover), lands | all kept |
| Script stops with clean-up; pilot breaks off after 3 s | 2 | Hover, lands | all kept |
| Normal, 1.38: still air, wind from 340 deg, high drag with CG 30.35 mm, 2.02 kg with the switch in the moment of READY | 4 | 1.387 to 1.395 x weight | all kept |
| Lower edge 1.30, high drag | 1 | 1.305 | all kept |
| Upper edge 1.46, 2.02 kg | 1 | 1.473 | **missed: 0.75 s at 0.85** (limit 0.5) |

**Note: the lean of 42 to 58 deg is not real, in both sets of radio flights.** The judging starts the return 4 s before "Transition VTOL done" when the pilot gives no command (`results_t353.py:69`). In these flights that is while the aircraft still stands upright before the nose comes down, so the lean it then reports is the nose-down itself. From the first moment within 8 deg of vertical after the break-off the lean is 7.5 to 12.0 deg in all 16 flights. So the reason given at 00:52 for the change from QLAND to QLOITER was wrong. The change stays, for another reason: it is the same way back as the pilot's break-off, which is flown more often, and a radio that comes back within 5 s finds a hover. No judging rule was changed; no flight of the final round loses the radio in this phase.

**The two edges with other gust patterns** (36 flights, 01:01 to 01:12, `t421_edge_judged.txt`):

| Edge | Flights | Largest angle, deg (limit 12.3) | Lowest speed / stall speed (1.00) | Longest time at 0.85, s (0.5) | Misses |
|---|---|---|---|---|---|
| 1.30, high drag, CG 30.35 mm, wind from 340, 0 and 20 deg, 6 gust patterns each | 18 | 9.4 | 1.08 | 0.15 | 0 |
| 1.44, 15 of 18 at 2.02 kg | 18 | 10.1 | 1.11 | 0.25 | 1, not from the entry |

The miss: `T421_u44_m2_a340_s5`, lowest moment in a turn 1.129 x the stall speed against 1.13. It happens in the second turn of the lap, 22 s after the entry thrust has ended, in 26 deg of bank with a gust. The rule of 01:01 said "no miss in 18", so it is written down as a miss; the edge is still taken, because the entry thrust cannot reach that turn. **It is a finding of its own:** of the 68 flights at 2.02 kg in this set the lowest moment in the turns is 1.129 to 1.2, half of them under 1.164, one under the line. The last round will tell how often. The line itself carries a gust reserve on top of the gust that was flown (T-395).

**Result: window 1.30 to 1.44, set value 1.37 (factor 1.51), 5.1 % to each side.** Asked by section 4: 4.6 % up, 4.0 % down. **Met, with 0.5 % to spare upwards.** The factor has to be measured to 1 %; with 1.25 % the reserve is gone. At 1.37 the climb speed after the first second is 2.8 m/s.

The failure flights were flown at 1.38. One hundredth of the weight changes none of their endings; the last round flies 1.37.

## 7. Decision

Taken (D-307), if the fresh review T-422 finds no blocker. By the rules of section 5: the window meets section 4; no failure ends worse than with the hand; two end much better (radio lost 1 and 2 s after the nose starts down). One named miss stays: a script that dies without its own clean-up in the 3 s before the hand-over.

## 8. After the review T-422 (REJECT until its finding E1 is fixed)

`docs/audits/2026-12-25-T422-entry-script-review.md`. **E1 is right:** the script put the hover throttle back 1.1 s after the switch, on the clock of the switch, and one line before the one that starts the nose-down phase. A pause of about 0.1 s in the script at that moment would have given a nose-down phase at 1.00 to 1.03 x weight (CALC). Changed before the round, tests first (`test_t421.py`, 7 new tests, all failed before):

| Finding | Change |
|---|---|
| E1 pause in the script | The thrust is lowered 0.1 s after the command that starts the nose-down phase, whenever that comes |
| E2 forward mode commanded in the climb second | Refused, back to QLOITER. By the mode switch it could not happen: the script reads the switch itself and stops 0.2 s before the mode follows |
| E3 position 2 was FBWA without the script | `FLTMODE2` 19 (QLOITER) in `A.param`; the script makes it FBWA in forward flight and while disarmed (tilt test) |
| E4 script dead with the value raised: no ground cap | `landing.lua` takes the hover value once at the start |
| E5 READY never ran out | It ends 10 s after the last steady moment and in every mode other than QHOVER and QLOITER |
| E6 dead bands, tube off, switch moved in the nose-down phase | 0.1 V, 2 m, 1 %; no READY while `ARSPD_USE` is 0; the switch leaving position 3 stops the entry at once |

**Written 01:24, before 34 flights:** (a) with a pause of 150 and 400 ms at 0.98 s the new script keeps every line; the old script with the same pause shows whether the fault is real; (b) a pause of 0.6 s over the hand-over keeps every line; (c) the wrong switch position in the climb and in the nose-down phase ends in a hover and a landing; (d) a script that dies with the value raised: `landing.lua` reports "on the ground"; (e) radio, RTL, break-off and tube off as before; (f) eight normal entries repeat the old numbers within 0.01 x weight, no miss from the entry; (g) the roll test still gets FBWA from position 2 in cruise.

**Result (34 flights, 01:24 to 01:36, all with exit 0, group `fix3` of `run_t421.sh`, `T421_r*` new script, `T421_o*` old script):**

| Rule | Flights | Result |
|---|---|---|
| (a) pause of 150 or 400 ms at 0.98 s | 4 new, 3 old | New: all lines kept, 1.377 to 1.386 x weight. **Old: also kept, 1.377 to 1.386.** The fault of E1 did not show in the simulator: the script lowered the value and changed the mode in one pass, and no pass of the autopilot fell between the two. It stays possible by the code, on the board as well; the new script does not depend on it |
| (b) pause of 0.6 s over the hand-over | 2 | All lines kept |
| (c) switch in position 2 after 0.5 and 3 s; forward mode forced in position 1 | 4 | Hover, landing, no motor time. Listed only as "hand-over completed 0" and "time to 1.3 Vs", which is right: there was no transition |
| (d) script dead with the value raised, 40 and 500 ms | 2 | Hover, landing; "landing.lua: on the ground" comes in both (the same flights before the change: in neither) |
| (e) radio lost at 0, 1, 2, 3 s | 4 | Hover, landing. From the loss to the start of QLAND never under 42 m; the 24 m in `fail421.py` is the height 25 s after the switch, in the landing. The judge lists a lean of 45 and 59 deg at 2 and 3 s: that is the nose-down phase itself (note under rule 3c); from the first moment within 8 deg of vertical it is 8.0 to 19.4 deg |
| (e) RTL after 1 and 3 s, break-off after 3 and 5 s, tube off after 3 s, script error after 0.5 s | 6 | Hover, landing, no line missed. The simulated tube failure is listed as "guard takes out a good sensor" because the judge does not know that key; the guard was right |
| (f) normal entries: 1.30 (2), 1.37 (4), 1.44 (2) | 8 | 1.305, 1.377 to 1.385, 1.447 to 1.454 x weight, no miss (old numbers 1.305, 1.387 to 1.395, 1.440 to 1.455). |
| (g) roll test | 1 | FBWA from position 2 in cruise, four roll steps flown. Listed as "landed 0", as in every round: this test ends in cruise |

The wrong word in finding E2: by the mode switch the case could not happen before either (`T421_rwrong05g`: the script stops when the switch leaves position 3, 0.2 s before the mode follows).

### 8b. After the check T-423 (REJECT until its finding F1 is fixed)

`docs/audits/2026-12-25-T423-entry-fix-check.md`. **F1 is right and older than all the fixes:** after a flight position 3 stayed CRUISE in QLAND and QRTL, and the script refused a forward mode only out of modes 17 to 19. After a low battery or RTL one click to position 3 would have started a transition at about hover thrust (1.0 to 1.1 x weight, EST), low, in the landing, without a message. Neither I nor T-422 saw it; the tests compared text and did not run the script.

- **The script is now run in a test:** `sitl/lua_test_entry.lua` with a stand-in for the autopilot, 48 cases, called by `test_entry_run.py`. The version of 01:24 fails 20 of them, the version flown in T-421 fails 31, the present one none.
- F1: positions 2 and 3 are QLOITER in every hover mode, QLAND and QRTL included; a forward mode out of any of them is refused.
- F3: one message when the switch leaves position 3 during the entry. F4: READY runs out 10 s after the last reading. F5: the tube is checked while READY stands. F7: corrected above.
- F6: "without the script positions 2 and 3 never start a transition" is true for a script that was never loaded or that stopped by itself. A script that is killed in cruise leaves CRUISE and FBWA on the switch. The card says so: any script error: QLOITER only, land.

**Written 01:48, before 17 flights** (group `fix4`, `T421_n*` new, `T421_p*` the version of 01:24): (h) position 3 in QLAND and in QRTL gives a hover and a landing, and the version before shows what would have happened; (i) wrong position, RTL, radio and pause as in section 8; (j) six normal entries repeat the numbers of section 8 within 0.01 x weight, no miss.

**Result (25 flights, 01:48 to 02:01, all with exit 0):**

| Rule | Flights | Result |
|---|---|---|
| (h) position 3 in the hover, 12 s after QLAND or QRTL, 44 to 49 m up (`T421_nhov_*` new, `T421_phov_*` the version of 01:24) | 4 new, 4 old | New: QLOITER, hover, landing, largest motor output 0.77. **Old: CRUISE at once, in all 4.** After QLAND the wing met the air at 39 deg, a motor was at 0.85 or more for 1.8 to 1.9 s and the aircraft lost 18 to 20 m before the airspeed guard brought it back to the hover. After QRTL it flew away in cruise. From 20 m the first case would have ended on the ground (EST). All 14 flights of rule (h) are listed with "farthest point" 270 to 285 m, old and new version alike: the test flies straight out without laps until the fence turns it back |
| (h) the same 3 s after the mode change (`T421_nlate_*`, `T421_plate_*`) | 4 new, 2 old | The aircraft still flew at 16 m/s, so this was not the case meant. New: hover, landing |
| (i) wrong position after 0.5 and 3 s, RTL after 3 s, radio after 2 s, pause of 150 ms | 5 | As in section 8. The message "switch left position 3, hover" comes |
| (j) normal entries 1.30, 1.37 (4), 1.44 | 6 | 1.306, 1.377 to 1.386, 1.454 x weight, no miss |

The 14 flights of the two rows (h) are 270 to 285 m from home at their farthest, old and new script alike. That is the test path (straight out without laps, until the fence sends the aircraft home), not the script, and it is no fence result (review T-423, last note).

## 9. Turn line 1.13: what a miss in the last round means (written 01:26, two gaps filled 01:48 after T-423 F2, before the round)

T-422 finding E7: 1 of 68 flights at 2.02 kg went under the line (1.129). The last round flies laps at 2.02 kg 201 times, so about 3 misses are to be expected (EST). Fixed now, before any of them is flown:

- **Every flight under 1.13 is a miss** and stays in the table with its name. The line is not moved and the flight is not repeated with another gust pattern.
- **Miss at more than 1.99 kg:** aircraft of that mass fly transitions and laps only in still air (hand reading under 1 m/s), also after the stall test TP-11, unless TP-11 measures a CLmax of at least 0.75 x (1.13 / lowest value)^2. Before TP-11 the card already says so.
- **Miss over 1.99 kg in still air:** the mass limit goes down to 1.99 kg.
- **Miss at 1.99 kg or less:** the design misses its own line at the wind limit of the card. It is an open failure in the report, and the wind limit for laps goes down to the highest wind below the lowest wind that had a miss, with every flight at that wind and below it clean. With this plan that is still air.
- **Under 1.00 at any mass:** the wing stalls. The round has failed.
