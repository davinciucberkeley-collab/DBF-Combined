# Flight card: concept A

Status `PROPOSED`. Nothing flown, card not signed. `EST` = estimate, `-` = unknown, `OPEN` = not decided.
Transition height 35 m: D-290. Cruise speed, throttle ceiling, bank, laps, fence and wind limit: D-300. Position hold: D-299. Airspeed guard and the way home as a hover: D-301. Mission times are provisional until TP-1. Source keys are at the bottom.

## Limits (any one "no" = no-go; anyone may call it)

| OK | Limit | Value | Source |
|---|---|---|---|
| [ ] | Weighed mass, spin-cap script running | **<= 2.02 kg.** Over that: no transition. (Predicted 1.981 kg EST.) **Over 1.99 kg:** no level flight before the airspeed sensor is calibrated (TP-24); after that transitions in still air only, hand reading under 1.0 m/s, until TP-11 has measured a CLmax of 0.77 or more | T370, T425, CHAIN |
| [ ] | Script messages seen on the radio screen (telemetry over the ELRS link, `RC_OPTIONS` bit 8 is set; free Yaapu script on the Pocket) or on the laptop over USB: "spin_cap.lua loaded" and "spin_cap V .. cap .." every 10 s. **Without it: no-fly** | seen | CHAIN, LUA |
| [ ] | Message "landing.lua loaded: lean cap, no motor stop" seen the same way (turns a wing tip into the wind in automatic landings, comes home as a hover, watches the airspeed sensor, goes to QHOVER when the GPS is lost) | **Without it: no flight** (D-301, D-309) | T352, T428 |
| [ ] | Message "entry.lua loaded" seen the same way (flies the transition, D-307) | **Without it: hover flight only** | T421 |
| [ ] | Pack voltage on the screen in the hover, just before the transition | >= 15.0 V. Lower: land, change the pack | T370 |
| [ ] | Heading before the transition (belly towards the direction of flight) | Into the wind, within 20 deg. More: turn first or wait | T354 |
| [ ] | CG aft of the leading edge, measured with the pack in | 24.0 to 30.35 mm (hard aft limit 30.75 mm) EST | TPL |
| [ ] | CG left or right of the middle | <= 5 mm to either side (drawn: 4.2 mm left) | T354 |
| [ ] | **Wind for a flight with a transition.** Anemometer 2 m above the ground, in the open, not behind trees or buildings; mean of 60 s / highest reading | **<= 2.0 m/s / <= 3.3 m/s** | T390 |
| [ ] | **The same, airspeed sensor not calibrated yet** (TP-24 step c or the pole not done): the first level flight | **<= 1.0 m/s / <= 1.6 m/s**, aircraft 1.99 kg or less | T425 |
| [ ] | Wind for a hover-only flight, read the same way | **<= 2.5 m/s / <= 4.1 m/s** (8 m/s: land at once). T-405: at 3.0 m/s 8 of 36 ways home leaned over 40 deg, at 2.5 m/s none of 36 (worst 37.7) | REQ, T393 |
| [ ] | Time of day for a flight with a transition | early in the morning, before the sun has warmed the ground. Rising warm air can use up the lift margin in the turns (42 % of the simulated flights on a sunny late morning, 0.8 % without it) | D-300 |
| [ ] | Lean in the hold before the transition, mean of 10 s on the screen | <= 10 deg. More: the wind up there is stronger than the reading at 2 m. The flight stays a hover | T390 |
| [ ] | Airspeed: cruise / never exceed | 18.5 m/s / **21.6 m/s** | T390 |
| [ ] | Before arming: "EKF3 active" on the screen, no "DCM active" after it | - | T-403 |
| [ ] | Inside the fence nothing higher than 15 m (trees, poles, lines): the way home as a hover is flown at 20 m | - | D-301 |
| [ ] | Stall margin speed 1.3 Vs (thin, EST; stall not yet measured) | 17.96 m/s | CHAIN |
| [ ] | Fence radius / height | 215 m / 110 m | PAR |
| [ ] | Sight distance / height above ground | <= 500 m / <= 400 ft | REQ |
| [ ] | Hover budget per flight | 136.7 s EST | CHAIN |

## The two mode levers (radio RadioMaster Pocket; D-312)

| | **SB up: HOME** | **SB middle: normal** | **SB down: LAND** |
|---|---|---|---|
| **SC down: FORWARD** | 5, RTL | **3**, forward flight | **3**, forward flight |
| **SC middle: HOVER** | 5, RTL | **6**, QLOITER | **2**, landing |
| **SC up: BY HAND** | 5, RTL | **4**, QHOVER | **1**, QSTABILIZE (last resort: the aircraft climbs or sinks by itself in every other mode) |

**One rule: SB stands in the middle.** Down only in a hover that has lasted 2 s, to land. Up only to call the aircraft home. **Before SC goes up: SB to the middle first,** else SC up is QSTABILIZE.

**In the air, SC up: never SB down. With the throttle stick at the bottom the motors stop pulling and the aircraft falls** (6 m in 2.4 s in the simulator, `T452_gap`). After "GPS LOST" too: land with SB in the middle. Only exception: the last resort in the table, and then the throttle stick to the middle first.

| What you want | Lever |
|---|---|
| Lift off, hold, move about | both in the middle (6) |
| Forward flight, after "FORWARD READY" | SC down |
| **Break off, or come back to the hover** | **SC to the middle** (SB is in the middle) |
| **Land** | in the hover: **SB down.** The script turns a wing tip into the wind, comes down, stops the motors |
| Break off a landing (one go-around) | SB to the middle |
| Come home and land there | SB up. In a hover it comes at 2 m/s and 20 m height; in forward flight it banks and turns for home at once. **Not with the low-battery warning on:** the way home as a hover needs 931 mAh from the fence and about 1,250 from 330 m, 790 are left |
| "GPS LOST" | SB to the middle, SC up |

**The landing needs a movement:** if SB was left down on the way back to the hover, put it to the middle, wait 2 s, then down. When the aircraft has gone to the hover by itself and SB is down, SC to the middle starts the landing at once. **Without `entry.lua` SB down is QLOITER:** then land with SB up (home). The numbers are the positions of `FLTMODE1` to `6`; test plan step 4b checks every place of the table on the bench. Lever names from one web page ([oscarliang.com](https://oscarliang.com/radiomaster-pocket), read 2026-12-25), not from the maker's manual: check them when the radio is here, and mark both levers with tape.

## Mission and time budget (EST)

| Phase | Mode | Time |
|---|---|---|
| **Lift off with both levers in the middle (position 6, QLOITER)**, throttle stick up, climb to 35 m | QLOITER | 17.5 s |
| Hold at 35 m. **Start the transition within 15 s** | QLOITER | 15 s |
| **Transition.** Stick centred, wait for "FORWARD READY" on the screen. **SC down (position 3), nothing else.** The script climbs 1 s, brings the nose down and goes to CRUISE by itself (about 6 s). The throttle stick stays centred until the landing. "NOT READY" or no message: no transition, land. **Break off: SC to the middle.** Position 5 (SB up) is no break-off: out of forward flight the aircraft banks and turns for home. **After a break-off land (SB down):** the pack is under the line for "FORWARD READY" by then (simulated). Nose not visibly coming down after 4 s (3.0 s at most in 345 simulated flights), or no CRUISE on the screen when "Transition FW done" appears: break off. **You may break off at any moment, also right after CRUISE** (83 simulated break-offs in the first 8 s: no motor at full, 10.7 m of height lost at most, `T430v_ab*`, `T430h_*`). **Something wrong on a straight leg: break off at once, wherever the aircraft is.** Past the turn point in still air it then slides over the fence, up to 226 m from home (keep-clear circle 350 m), leans over 50 deg while it brakes and comes home by itself as a hover (`FN7_ab1_10_calm`, `FN7_ab2_10_calm`). Nothing wrong: turn first, then break off (`FN7_ab1_turn_*`, `FN7_ab2_turn_*`) | QLOITER, position 3 | - |
| Racetrack at 18.5 m/s and **45 m height**: legs 75 m, turns 25 deg (75 m circles): settle, 2 laps, go-around lap, run-in. **The change to forward flight ends at 54 to 70 m** (334 simulated flights, middle 61): bring the aircraft down to 45 m with the pitch stick during the first lap. **No turn under 40 m** (a stall in a turn costs about 25 m, simulated). **Before TP-11 has passed: one lap per flight, no mission laps** | CRUISE | 132.3 s needed |
| Back-transition into the wind, wings level, from 45 m: SC to the middle (height change under 1 m in the simulation). When it stands still: **SB down, it lands by itself** (39.2 + 20 + 5 s) | QLOITER, QLAND | 64.2 s |
| One hover go-around (only one) | QLOITER | 40 s |

**End the cruise by the pack, not only by the clock: start the back-transition no later than at 1,500 mAh left** (1,360 mAh for a go-around, the descent and the landing down to BATT_LOW, plus about 150 mAh for the back-transition; EST, corrected after TP-20).
**First level flight: `THR_MAX` 70, `TRIM_THROTTLE` 67. One lap, then come back and land** (`FN7_first_*`, simulated). Nobody reads numbers in the air: after the landing take the mean throttle and the GPS speed on the two straight legs (about 4 s each) from the log. Write the throttle into `TRIM_THROTTLE` and the throttle + 4 into `THR_MAX` (D-302; 63 to 70 expected, simulated), and work out the airspeed ratio (TP-24 c).
**Never over 21.6 m/s.** Between 21.6 and 22 on the screen: no stick forward, wait 3 s, the autopilot is throttling back. Not falling after 3 s, or 22: SC to the middle.
**OPEN:** thrust and watts (TP-1). Cruise time available: CL-A-CRUISE-AVAIL in CHAIN, also provisional until TP-1.

**Start point: 50 m downwind of home** (D-300, T-401). Pace it off before the flight and put a cone there. Take off at home, fly back to the cone in QLOITER while you climb, hold over it, start the transition there. Without this the first turn of a normal flight in still air comes within 3 m of the old 235 m fence. After the first flight read the farthest point of the first turn from the GPS track: over 205 m, move the cone back by the difference.

**Transition into the wind, never downwind.** With a 5 m/s tail wind the simulated aircraft was 240 m from home before its first turn (`T336_n_tail`).
**Never change back to hover out of a turn or with the wind behind.** Wings level, nose into the wind, then SC to the middle. In the simulation a change back with the wind behind kept every line (7 flights, `FN7_ab1_down_*`, `FN7_ab2_down_*`), farthest point 178 m.
**First turn into the wind:** wind from the left, laps to the left; wind from the right, laps to the right. Turned the other way, the first turn drifted out to 277 m (simulated, `FN3_st270_turn`); turned into the wind, 8 of 8 flights stayed within 219 m (`T363*`).
**Wings level for 2 s before the back-transition** (bank under 10 deg, EST). Started from a 46 deg turn, the simulated aircraft rolled past 90 deg and lost 16 m (same run). Level starts lost under 1 m.

**Roll check, inside the field:** mode CRUISE, one bank reversal per straight leg: full roll stick right until the bank stands at 25 deg (about 1 s), full left until it stands again (about 1 s), centre. Start it at the beginning of the straight leg, wings level again before the turn. Pass, read from the log: from 20 deg right to 20 deg left in 0.73 s or less, largest roll rate 67 deg/s or more (simulated 0.66 s and 75 deg/s, 9 flights `T424_25_*`, `docs/audits/2026-12-25-T424-roll-check.md`). The 60 deg in 1.7 s of A-P11 is shown in the simulation only: the bank limit allows 50. The step takes 2.8 s, or 52 m at 18.5 m/s (simulated); the straight leg is 75 m. Not finished at the end of the leg: centre the stick and turn. Do not fly the reversals one after another in a straight line: that simulated test ran 506 m out, with the radius fence off.
**Gusts of 6.4 m/s in forward flight are simulation only.** Do not try to repeat them; fly within the wind limit above.
**Correct for wind drift on the laps:** keep the racetrack centred on home. Flown without correction the laps drifted to 286 m in 4 m/s of wind (simulated, `FIN_batL_w270`).
**The fence is not a wall.** A normal flight stays within 191 m of home (simulated). Past the fence at 215 m the aircraft turns back by itself, but it goes on first, up to 306 m. **With a second fault out there it does not come home, it lands where it is:** 238 to 288 m from home when battery and radio are lost at the fence (30 flights), 291 and 332 m when the airspeed sensor dies on the way home (2 flights). Nobody stands at the edge of the circle, least of all downwind. **Keep a circle of 350 m around home clear of people, cars and buildings (700 m across).**

**Break off the change to forward flight** with SC to the middle and the sticks centred, then land (SB down), if one of these happens: "Transition FW done" does not come within 10 s of the switch to position 3; the aircraft is more than 5 m under the height at which you switched; after "Transition FW done" the airspeed reaches 22 m/s, or, from 1 s after that message on, the nose stands more than 20 deg above or below the horizon. A normal simulated flight needs 6.9 s at most, never goes under that height, flies up to 20.6 m/s and keeps the nose between -8 and +14 deg (507 changes to forward flight in round FN7b, the nose in the 385 without a break-off). Pitch rate is no reason to break off: most normal flights pass 18 deg/s right after the change to cruise. Heading in hover: wing edge into wind, within 10 deg, by pilot yaw. Take off and land edge-on. **Side drift at touchdown <= 0.5 m/s, every landing.** The automatic landings of the last simulated round keep it: 0.30 m/s at most belly to back, 0.25 along the span. A landing by hand without GPS does not always (up to 0.69). Land within 1 m of the height of the arming point: the landing script measures from there.

**Landing by hand without GPS is the riskiest landing of this aircraft.** With the wing tip into the wind and the wait at 1 m none of 64 simulated landings fell over (about 1 in 16 cannot be excluded), but 6 touched down faster sideways than 0.5 m/s, at most 0.69. Without the wait 5 of 120 fell, without the turn 6 of 48 (`docs/audits/2026-12-25-T427-landing-without-gps.md`). Practise it (TEST-PLAN, landing steps 5a and 5b) before the first flight with a transition.

**Landing flat to the wind can tip the aircraft over.** In the simulation without `landing.lua`, 13 of 40 automatic landings fell in 4 m/s of wind and 1 of 8 in 3 m/s; none of 8 in 2 m/s. After any landing the pilot switches the motors off as soon as the feet are down. **Land by script (SB down) whenever the GPS works.** A landing by hand in QLOITER has no lean limit on the ground and was never simulated: do not do it.

## Crew

[ ] Pilot: -  [ ] Spotter (sky and fence only): -  [ ] Ground station (script, volts, mAh): -  [ ] Safety and battery lead: -

## Before the day

[ ] Legal, owner Dillon, none started (AM-458 D12): aircraft registered with the FAA and the number on the outside; pilot has the TRUST certificate with them; Remote ID module on board, unless the field is an FAA-recognized area (field not decided, AM-459). Steps: `knowledge/2026-12-24-sedan-trunk-and-faa.md` part 2.
[ ] Field permission, UC flight request (7 business days) and insurance: `redesign/team/H3/COMPLIANCE.md` (all open).
[ ] `PREFLIGHT-A.md` and `BATTERY-SHEET-A.md` done.

## Failsafes (from `A.param`)

**By heart, before every flight (the pilot says it aloud):**

1. Something wrong in forward flight: SC to the middle, sticks to the middle (SB is in the middle). When it stands: SB down.
2. "GPS LOST": SB to the middle, SC up, hands off the right stick for 15 s, wing tip into the wind, wait at 1 m (battery warning: do not wait), land, disarm at once.
3. "AIRSPEED WRONG" or "TOO LOW": all sticks to the middle, SC to the middle, SB down.
4. Radio lost: everybody clear, it comes home or lands by itself.
5. People at risk and no control: motor kill switch.

Simulated at 1.981 kg: low battery in still air and with wind from ahead and 20 deg to either side, on the upwind leg, in the turn and on the downwind leg, at 70 m and at 35 m; radio loss, radius breach, and battery, radio and breach one after the other. A height breach during the transition was simulated at 1.979 kg: RTL, mode change refused, pitch use over the limit (up to 0.84 against 0.60). Breach in a hover, a blocked, lost or wrong airspeed tube (10 to 30 % low, 6 % high) were simulated on 2026-12-24 at 2.02 kg. **Not simulated: the 72 A current limiter** (E4-9; `../mechanism/out/T293_report.md`).

| Event | Aircraft does | Pilot does |
|---|---|---|
| Low battery: 790 mAh left or 14.4 V | Cruise above 50 m: flies 75 m circles down to 50 m where it is, then QLAND. Cruise under 50 m: QLAND at once, where it is. It does not level the wings or turn into the wind first. Hover: QLAND at once. It does not come home. In QLAND it turns the wing edge into the wind; on the ground the motors run about 6 s more, then stop by themselves. The fence does not break off this landing | Clear the landing area. No go-around. **Leave both levers alone.** Bad place under it: SC to the middle, move a few metres, SB down. SB up brings it home as a hover (since T-436), but the pack ends on the way: at 420 mAh it lands where it is |
| Critical: 420 mAh left or 14.0 V | QLAND where it is | Clear the area below |
| Radio lost (after 1 s) | Hover: QLAND. Nose coming down (the 5 s after the switch): hover, then QLAND 5 s after the loss (`entry.lua`). Cruise: circles, after 5 s RTL | Call "link lost"; watch; do not approach a spinning aircraft |
| GPS and radio lost together | **Flies on with a guessed position and can leave the field.** In the simulation one of two such flights crashed and one was 1.9 km away when the calculation ended (`T428_no_rc_*`) | Nobody can steer it. Everybody out from under it, call out its direction, get the radio back (antenna upright, walk towards it): with the radio back it goes to QHOVER |
| Fence breach | In forward flight: RTL, comes home in forward flight. **In a hover: comes home as a hover at 2 m/s** and lands (158 s, 931 mAh from the fence, simulated) | Keep clear of the path. You can take over at any time: move SC. **Taken over outside the fence: fly straight back inside.** The autopilot does nothing for 10 s after you take over, and its next line is 100 m farther out |
| "AIRSPEED WRONG" (tube blocked, off, or reading low) or "TOO LOW" (under 30 m in forward flight) on the screen | Goes to a hover by itself: QLOITER out of FBWA and CRUISE. **Out of RTL or the low-battery circle it lands where it is, also with a good radio** (SC to the middle takes it over). The airspeed sensor stays switched off until the next start | All sticks to the middle, **the throttle stick too**, SC to the middle, then SB down. **No second transition:** the guard and its 30 m floor have both ended for this flight. No flight until the fault is found |
| "landing.lua STOPPED" on the screen | The lean caps, the ground cap and the airspeed guard are gone. **SB up is now forward flight, also out of a hover** | **Never SB up. Stay inside the fence:** over it the aircraft flies off forward by itself. SC to the middle (QLOITER), fly back over an open place, turn a wing tip into the wind yourself, then SB down: the landing goes on without the lean limits. Wind over 2 m/s: the aircraft may fall over after the touch, nobody near it. Reboot and find the cause before the next flight |
| Lean cap ("lean cap 10 deg", then 15) for up to 15 s after coming out of forward flight | The aircraft answers the sticks slowly in QLOITER | If you must move away at once: QHOVER, the cap is off there |
| "entry.lua STOPPED" or "spin_cap.lua STOPPED" | The script is off until the next start. A stopped `entry.lua` can leave the hover throttle too high: in QSTABILIZE the aircraft then climbs with the stick centred. SB down is then QLOITER, no landing | **QLOITER only (SC to the middle), no transition.** Land with SB up (home and down) after `entry.lua`, with SB down after `spin_cap.lua`. Restart before the next flight |
| `landing.lua` **and** `entry.lua` stopped, or "Script error" without a name | Neither SB up nor SB down lands it safely | SC to the middle, fly back over an open place, SC up (QHOVER), land by hand: wing tip into the wind, stick at the bottom, disarm at once |
| **"GPS LOST"** on the screen, in any phase | Goes to QHOVER by itself about 1 s after the loss: level, holds the height, **drifts with the wind**. The fence and the way home do not work any more: the aircraft does not know where it is. | **SB to the middle, SC up (position 4, QHOVER) and leave them there. Hands off the right stick, count to 15:** the aircraft brakes and stands by itself. Then turn a wing tip into the wind, within 10 deg, by yaw. Throttle stick down, land by hand at once where it is. Above 10 m lean 10 deg at most (a quarter of the stick). **Stop with the feet about 1 m up and wait until it hardly drifts (under 0.3 m/s for 1 s), then down; climb back when it starts to slide. After 40 s land anyway. Low-battery warning on: do not wait, land.** **Stick at the bottom and disarm at once after the touch:** QHOVER does not stop the motors by itself. It drifts up to 250 m from home (simulated, 73 flights, `T430v_*gps*`, `T430h_g*`). No second flight before the cause is found |
| **"GPS back"** on the screen | The position is good again for 10 s; the aircraft stays in QHOVER until the switch is moved | SC to the middle (QLOITER), then SB down. The flight is over |
| Doubt in any phase | - | SC to the middle (QLOITER), sticks centred. Without GPS: SB to the middle, then SC up (QHOVER) |
| Out of control, people at risk | Motor kill switch stops the motors | Use it |

Modes by position: see "The two mode levers". FBWA is on position 2 only while disarmed (tilt test) and in the stall test TP-11.

## After each landing

[ ] Disarm, unplug, then approach the props.
[ ] After a landing by hand (every mode but the script landing): the motors do **not** stop by themselves. Throttle stick at the bottom, disarm at once.
[ ] Look at all 4 foot pads (33 mm, not flattened or torn).
[ ] Landing harder than 1 m/s: tap and look at both fin-rib ends. A bottomed pad: retire that rib.
[ ] Z-bend keepers snug and uncracked. No damper fluid. Props and arms sound.
[ ] Log: time, mAh used, pack volts, wind, anything odd.

## Sign (one per flying day)

Date - | Wind - | Mass - | CG - | Pack ids - | Go / no-go - | Pilot - | Safety lead -

**Sources:** CHAIN = `../proofs/out/CHAIN.md`; PAR = `../A.param`; REQ = `../REQUIREMENTS-A.md`; TPL = `../TEST-PLAN-O4B.md` (flight settings, TP-19); LUA = `../sitl/lua/spin_cap.lua`; T390, T393 = `docs/audits/2026-12-24-T390-cruise-rule.md`, `-T393-airspeed-fence-bank.md`; T352, T354, T370 = `docs/audits/2026-12-24-T352-tip-over.md`, `-T354-phase-limits.md`, `-T370-mass-limit.md`. Time budget: `../params-A.json` (`hover_s`).
