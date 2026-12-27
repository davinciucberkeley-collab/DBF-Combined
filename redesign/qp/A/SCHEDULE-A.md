# Concept A schedule to 30 April 2027

Status `PROPOSED`. Nothing ordered. **No fabrication before Jacobs reopens (AM-037; access from 19 Jan 2027, published). First order (TP-1 bench set): early January, last date about Fri 8 Jan. Main order: held until TP-1 has passed, plan Fri 22 Jan. Go / no-go Fri 29 Jan 2027 (D-248).** **Every test flight stays in the plan, and 40 team hours a week is a minimum and not a cap (AM-467, 2026-12-26).** With 5 booked flight mornings a week the flights end on 27 April, 3 days before the deadline, one crash included. With 4 they end on 11 May, 11 days late, or on 21 April if nothing breaks. Up to 80 h a week more hours alone do not change that; the calm mornings set the end. **Open for Dillon: how many mornings a week the four can book, and when the main order goes out** (section "The options"). Every case with a crash needs one repair set made before Jacobs closes on 20 March (without it the plan as written ends 8 days later). Flight dates and slack: `python -I redesign/qp/A/schedule_a.py`. Older timelines are in git history.

## Basis

| Input | Value | Source |
|---|---|---|
| Soldering | Electronics Lab only (Jacobs), from 19 Jan | `team/I2/SCHEDULE.md` |
| RFS | request >= 7 business days ahead, 07:00-10:00 flights. Hover limit: mean wind 2.5 m/s, highest reading 4.1 m/s (D-301, T-405; was 4 and 6.4, D-192); heading rule: wing edge into the wind. These are the limits of a hover-only flight. **Every flight with a transition: <= 2.0 m/s, read at 2 m over 60 s (D-300)** | H2 plan s1; `A-P8/P8a`; `review/QP-4/CLAIMS-FIX.md` s3 |
| Flyable share of the booked mornings | **0.66** for hover only (F01, F02: 2.5 m/s), **0.58** for flights with a transition (F03 to F06: 2.0 m/s). Oakland airport, 446 mornings, 7 to 11 h; Concord gives 0.69 and 0.61. Afternoons: 12 to 27 %, so fly in the morning. RFS itself unmeasured (0 of 3 mornings, `team/H3/WIND-RFS.md`). Was 0.72 for every flight, a K09-L basis | `mechanism/out/T352_tip/wx390.txt`, `docs/audits/2026-12-24-T390-cruise-rule.md` |
| Flight mornings | F01 2, F02 5, F03 4, F04 3, F05 5, F06 3 = 22 (K09-L numbers, H2 s6; two sorties per morning, two packs) | H2 plan |
| Build hours | K09-L stages 2-10 = 82 h (`team/G4/BUILD-STEPS.md` s2) scaled **x0.65** to A (a smaller wing, no pod; `EST`, range 0.5-0.8): **53 h** (41-66), of which 8.5 h before first cut (power stack, flash, feet); checks 10 h; range check 2 h; 6 serial 24 h cures (K09-L 8) | `EST` |
| Lead times | RMRC / SparkFun 5-7 d (`EST`); restock time of backordered lines —; Prusa 7 d; Rock West >= 4 weeks (page) | `EST` unless noted |

## Dates and sources

| Input | Value | Source |
|---|---|---|
| Spring instruction begins | **Tue 19 Jan 2027**; Mon 18 Jan and Mon 15 Feb holidays; spring recess Mon 22 - Thu 25 Mar (Fri 26 Mar holiday) | UC Berkeley Registrar, `registrar.berkeley.edu/wp-content/uploads/UCB_AcademicCalendar_2026-27_a11y.pdf`, read 2026-11-23 (this replaces the earlier third-party calendar) |
| Jacobs last fall access day | Fri 18 Dec 2026 | `jacobsinstitute.berkeley.edu/making-at-jacobs/`, read 2026-11-23 |
| Jacobs spring access | **19 Jan to 14 May 2027**, closed 13 to 15 Feb and 20 to 28 Mar; pass registration opens 12 Jan | `jacobsinstitute.berkeley.edu/making-at-jacobs/` and `/hours-and-access/`, read 2026-12-24 (`knowledge/2026-12-24-jacobs-tools.md`) |
| Hands-on tool trainings | "only available in the first half of each semester" (fall: 31 Aug - 23 Oct); spring window opens with the term, dates not published; a ShopBot / printer / electronics training missing on 19 Jan costs days (not modelled, "-") | same page |
| Team hours | 40 h/wk: 4 people x 10 h, the minimum Dillon states (AM-458 D16). Not a cap (AM-467); he named no upper figure. Nothing is fabricated over winter break | `schedule_a.py` RATE |
| Hours before first hover | bench stand + prints + solder + campaign 12 h + power stack 8.5 h + first cut 30 h + B2 14.5 h + checks 12 h = 77 h, plus coupon tests 48 h = **125 h** (all `EST`) | `schedule_a.py` |

## Coupon test hours

Test days as `TEST-PLAN-O4B.md` s1 states them, cures not counted: TP-3 and its drop rig 2, TP-4 1, TP-5 1, TP-7 1.5, TP-8 1.5, TP-9 0.5, TP-10b 0.5 = **8 days**. At 6 team hours a day (`EST`, the plan states days only) = **48 h**. TP-12 to TP-18, TP-21 and TP-22 have no stated duration and are not counted, so the real total is higher. D-312 (2026-12-25): TP-9 is withdrawn, so 7.5 days and 45 h; the plan below still counts 48 h.

## Timeline (with 5 booked mornings a week: not confirmed, see "The options")

| ID | Task | Dates | Fabrication? |
|---|---|---|---|
| M1 | **Owner Dillon, none started (AM-458 D12):** register the aircraft with the FAA ($5, 3 years, number on the outside); every pilot passes TRUST (free, online); Remote ID module, unless the field is an FAA-recognized area (field not decided, AM-459). Also the UC drone program request. Steps and links: `knowledge/2026-12-24-sedan-trunk-and-faa.md` part 2 | before the first outdoor flight (F01, 17 Feb) | no |
| O1 | First order: the TP-1 bench set only (`ORDER-TP1.csv`, AM-458 D2). Dillon places it | order by **Fri 8 Jan** (7 d lead, `EST`) | no |
| O1b | Pack W01: sold out, no restock date; TP-1 needs one. If it is not back by 8 Jan use an alternative from `knowledge/2026-12-24-pack-and-fluid-alternatives.md` for the bench only | watch weekly | no |
| O2 | Parts arrive; incoming weigh-in (W-1) and measure-on-arrival table | by 15 Jan `EST`; a backordered line moves this (RMRC holds an order until every line is in stock) | no |
| S1 | SITL with the Pocket TX (>= 10 h) | when the TX arrives (on backorder to January 2027, `knowledge/order-risk-2026-12-21.md`) | no |
| WN1 | RFS wind measurement, 3 mornings | January | no |
| FC0 | Optional: H743-Wing firmware, `A.param` and `spin_cap.lua` load (D-277), ELRS bind, on USB power, about 6 h `EST` | after arrival | no |
| B0 | Bench stand, solder | 19 - 21 Jan | yes |
| TP | TP-1 (derate, current, watts) | by Fri 22 Jan | yes |
| O2b | Main order (`ORDER-1.csv` and the rest of `BOM-A.csv`), once TP-1 passes | **Fri 22 Jan**, arrives about 29 Jan `EST`. **This is the money decision:** no TP-1 pass, no main order | no |
| TP2 | TP-2 (limiter, current sensor, spin cap) | when the main order is in | yes |
| D1 | **Go / no-go** (D-248): confirms the TP-1 result of 22 Jan and the parts weighed on arrival; the main order is already placed. TP-2 needs all four motors (main order, about 29 Jan `EST`), so it is its own gate: passed before the harness is fitted | **Fri 29 Jan** | no |
| B1-B3 | Cut, skin, harness, linkage, checks (56.5 h) plus coupon tests (48 h); TP-3 before the feet are bonded, TP-4 / 5 / 12-14 before the cage bonds, TP-8 before the skin. Jacobs is closed 13 to 15 Feb: those days are for the checks that need no shop (12 h `EST`: balance, range check, settings) | 29 Jan - 16 Feb | yes |
| F01 | First tethered hover | 17 - 21 Feb | |
| F02 | Free hover, landing practice | 21 Feb - 4 Mar | |
| RS | **One repair set made: arms, cups, ribs, feet (from the crash reserve stock)** | before the first transition, **by 10 Mar**; Jacobs closes 20 Mar | yes |
| F03 | Fixed-wing tune | 4 - 14 Mar | |
| F04 | First transition and back | 14 - 21 Mar | |
| CR1 | One crash-repair loop. Jacobs is closed 20 to 28 Mar: the ready repair set is glued in the team's own room (not named yet, "Needed" item 4); soldering waits for 29 Mar, so solder what the repair needs before 20 Mar | 21 Mar - 1 Apr | yes |
| F04b | F04 repeated | 1 - 8 Apr | |
| F05 | Round trips, landing practice | 8 - 20 Apr | |
| F06 | Full mission flights | 20 - 27 Apr | |
| END | Deadline | 30 Apr | **slack +3 d** |

A failed test at D1 reopens the configuration (AM-016). Wing cores cut before 29 Jan could then be wasted; cut the spar and fin parts first.

## Slack and sensitivities (`schedule_a.py`)

| Case (5 booked mornings a week, one crash, repair set ready, unless stated) | F01 | F06 ends | Slack |
|---|---|---|---|
| **Plan:** main order after TP-1 on 22 Jan | 17 Feb | 27 Apr | **+3 d** |
| **4 booked mornings a week** | 17 Feb | 11 May | **-11 d** |
| 6 booked mornings a week | 17 Feb | 18 Apr | +12 d |
| 3 booked mornings a week | 17 Feb | 5 Jun | -36 d |
| the repair waits until Jacobs opens on 29 Mar | 17 Feb | 5 May | -5 d |
| the repair waits, 6 mornings a week | 17 Feb | 27 Apr | +3 d |
| only 45 % of the mornings calm enough for a transition | 17 Feb | 9 May | -9 d |
| wind limit raised to 2.5 m/s after TP-11, from F05 on | 17 Feb | 25 Apr | +5 d |
| main order takes 10 d instead of 7 | 20 Feb | 30 Apr | 0 d |
| main order takes 14 d | 24 Feb | 4 May | -4 d |
| main order after 29 Jan | 24 Feb | 4 May | -4 d |
| everything ordered at once | 10 Feb | 19 Apr | +11 d |
| no crash | 17 Feb | 9 Apr | +21 d |
| 28 h a week | 24 Feb | 4 May | -4 d |
| 21 h a week (old plan) | 6 Mar | 14 May | -14 d |
| hours x1.25 | 22 Feb | 2 May | -2 d |
| hours x0.8 | 16 Feb | 26 Apr | +4 d |

**First level flight in 1.0 m/s at most (D-308, 2026-12-25):** until the airspeed sensor is calibrated. One hour that calm comes on 40 % of the mornings in Oakland (52 % in Concord), against 72 % (79 %) with one hour under the normal 2.0 m/s. That one flight then takes 1 / 0.40 = 2.5 booked mornings instead of 1.4, about 1.6 days more with 5 booked mornings a week, two in a row without luck 36 % of the time (EST, not in the table above). Hover flights can use the mornings between. If the sensor is calibrated on a pole from a car first, that time is not lost; the pole costs $26.27 that the parts list does not have (T-440, Dillon's choice).

**What the lower wind limit costs (D-300):** with the old share of 0.72 the plan with 4 mornings a week had 1 day of slack. At 2.0 m/s for a transition it is 7 days late, so the plan now books 5 mornings a week. The hover-only limit of 2.5 instead of 4 m/s (D-301, T-405) costs four more days: +3 instead of +7.

## What a flight morning costs, and what is left (T-411)

All `EST`, `schedule_a.py`. Three people at the field: the flight card names four roles, ground station and safety lead are one person here.

| Item | Hours each | People | Team hours | Source |
|---|---|---|---|---|
| Travel both ways, loading | 1.0 | 3 | 3.0 | Richmond Field Station is 5.2 miles from campus in a straight line (`knowledge/2026-12-24-sedan-trunk-and-faa.md`); time `EST` |
| Set-up, wind reading, range check, pre-flight list, packing up | 1.0 | 3 | 3.0 | `EST` |
| Two sorties with 20 min turnaround | 1.3 | 3 | 3.9 | `team/E2/ENERGY.md`, CALC-E2-TESTDAY (K09-L) |
| Charging two packs one after the other; the logs are read meanwhile | 2.0 | 2 | 3.9 | 59 min a pack, one charger, `ENERGY.md`; two people present, `flight/BATTERY-SHEET-A.md` |
| Flight request and report | | | 0.5 | `team/H3/COMPLIANCE.md` |
| **One flown morning** | | | **14.3** (17.6 with four people) | |
| **One morning lost to wind at the field** (travel and half an hour) | 1.5 | 3 | **4.5** (0 if called off the evening before) | `EST` |

| Booked a week | Team hours for flying, F03 on | Hover weeks (17 Feb to 4 Mar) with the repair set | Hours per person, F03 on | Hours per person, hover weeks | Field mornings per person |
|---|---|---|---|---|---|
| 3 | 31 (25) | 39 (35) | 7.6 (6.2) | 9.8 (8.6) | 2.2 |
| **4** | **41 (33)** | **50 (44)** | **10.2 (8.3)** | **12.5 (11.0)** | **3.0** |
| **5** | **51 (41)** | **61 (53)** | **12.7 (10.4)** | **15.3 (13.4)** | **3.8** |
| 6 | 61 (50) | 72 (63) | 15.3 (12.4) | 18.0 (15.7) | 4.5 |

In brackets: windy mornings are called off the evening before. The repair set (arms, cups, ribs, feet) takes about 19 h (`EST`, K09-L stages 4, 8 and 10 x 0.65), spread here over three weeks. Not in it: a repair after a crash. In those 11 days nobody flies.

**The practice landings fit in.** Steps 5a and 5b (AM-467: 20 landings by hand) are flown in the 7 hover mornings F01 and F02. With the other hover landings before the first transition (steps 4f, 5 and 6) that is 40 landings. At about 6 a pack they take 7 of the 14 packs of those mornings (`EST`; TP-23 and the first hovers share the rest). **Open (T-448): with `BATT_ARM_VOLT` 16.0 the aircraft does not arm again after about 1 minute of hover, so a pack gives one or two landings, not 6, and the 40 landings would take 10 to 20 mornings instead of 7. Proposed: a lower value for the hover sessions, measured in TP-1 step 3a. Dillon decides: `docs/audits/2026-12-26-T448-pre-arm-check.md`, section 2.**

## The options, with every test flight kept (T-439, AM-467)

22 flown mornings, and 3 more after a crash. Days left before 30 April, one crash in the plan; in brackets without a crash. All `EST`, `mechanism/out/T439_schedule/nocap439.py`.

| Team hours a week until the first hover (per person) | Main order | First hover | 4 booked mornings | 5 booked mornings |
|---|---|---|---|---|
| 40 (10) | after TP-1, 22 Jan | 17 Feb | 11 May, **-11** (+9) | 27 Apr, **+3** (+21) |
| 50 (12.5) | after TP-1, 22 Jan | 16 Feb | 10 May, **-10** (+10) | 26 Apr, **+4** (+22) |
| 60 (15) | after TP-1, 22 Jan | 10 Feb | 4 May, **-4** (+16) | 19 Apr, **+11** (+29) |
| 80 (20) | after TP-1, 22 Jan | 7 Feb | 1 May, **-1** (+21) | 16 Apr, **+14** (+32) |
| 40 (10) | with the first order, by 8 Jan | 10 Feb | 4 May, **-4** (+16) | 19 Apr, **+11** (+29) |
| 50 (12.5) | with the first order, by 8 Jan | 6 Feb | 30 Apr, **0** (+22) | 16 Apr, **+14** (+33) |
| 60 (15) | with the first order, by 8 Jan | 3 Feb | 25 Apr, **+5** (+23) | 12 Apr, **+18** (+35) |
| 80 (20) | with the first order, by 8 Jan | 30 Jan | 23 Apr, **+7** (+29) | 9 Apr, **+21** (+39) |

- **4 booked mornings, one crash:** closes only if everything is ordered by 8 January **and** the team works 50 h or more a week until the first hover. That puts the main order, $995.50, before TP-1 has shown the thrust, and it reverses Dillon's answer to D2.
- The rows "by 8 Jan" need every part in the room on 19 January, so nothing may be back-ordered. On 22 December the GPS and the flight pack were.
- **4 booked mornings, no crash:** closes in every row.
- **5 booked mornings:** closes in every row, with or without a crash.
- From 40 to 50 h only one day is gained with the main order after TP-1: Jacobs is closed from 13 to 15 February.
- 3 booked mornings end in May or June with a crash, whatever the hours. 6 booked end between 30 March and 18 April.

### What limits the plan now

| Limit | What it does |
|---|---|
| **1. Booked mornings and calm air. This is the binding one** | 25 flown mornings are needed with a crash. Of 5 booked mornings about 3 are calm enough, of 4 about 2.3. From 5 booked mornings, one a week more or less moves the end by 9 to 14 days (from 4 to 3 by 25); ten team hours a week more move it by 1 to 7 days |
| **2. Class timetables** | Not known. 5 booked mornings need each person on 3.8 mornings a week from about 06:45 to 10:15, 4 booked need 3.0. Whether the field can be booked at weekends: — |
| **3. The day of the main order** | Every day it slips moves the end by a day. The latest first hover is 20 February with 5 booked mornings and 6 February with 4 (with a crash), 12 March and 27 February without |
| 4. Team hours | No longer a limit by themselves. They still cost: 12.7 h per person a week with 5 booked mornings, 15.3 h in the hover weeks |

**If fewer mornings are calm than the airports say** (days left, one crash, 40 h, main order after TP-1):

| Booked | 45 % calm | 50 % | 58 % (plan) | 70 % |
|---|---|---|---|---|
| 4 | -26 | -22 | -11 | -3 |
| 5 | -9 | -3 | +3 | +10 |
| 6 | +1 | +6 | +12 | +19 |

The field itself has not been measured (WN1, 3 mornings in January).

### Other ways, for information

| Way | 4 booked | 5 booked | State |
|---|---|---|---|
| Transition wind limit 2.5 instead of 2.0 m/s from F05 on | -8 d | +5 d | keeps every flight; only if TP-11 measures enough lift and flights at 2.5 m/s are simulated and pass: not done |
| Tethered hover F01 in a hall | -10 d | +4 d | keeps every flight; needs a hall: — |
| Fewer flights (F03 and F04 merged, 10 instead of 20 landings after a transition, two missions instead of three) | +7 d | +17 d | **not proposed: no test flight is cut for the hours alone (AM-467).** Figures in `schedule_a.py` |

**Afternoons are no lever.** 12 % of them are calm enough for a transition and 19 % for a hover (Oakland, `wx390.txt`): 8 bookings and 47 team hours for one flown transition session, against 18 team hours in the morning.

## Parts of the main order: from which day the time counts

- It counts in **calendar days from the day the main order is placed**, 22 January in this plan. Nothing has been ordered: Order 1 is on hold (AM-140, again AM-467), and both orders wait for Dillon's go.
- As written (5 mornings) the parts must be there by **1 February**: 10 days after 22 January. If the order goes out later, the days shrink one for one: placed on 25 January, 7 days are left; the lead time is 7 days (`EST`).
- With 4 mornings and one crash in the plan there is no date that works, unless the main order goes out with the first one and the team works 50 h a week or more (table above).
- The first order (TP-1 bench set) has its own limit: its parts must be there when Jacobs opens on 19 January. With 7 days of lead time (`EST`) that is an order by **12 January** at the latest; the plan says 8 January. After that every day of delay moves the whole plan by a day.

Latest first hover for the plan as written: **20 February**. TP-1 has to pass the first time.

## Needed from the team

1. Work at least 40 team hours a week from 19 January, and check with Jacobs right after the break that printing, cutting, soldering and testing are possible as planned (assumed, AM-458 D13).
2. Place the first order by Fri 8 Jan, if Dillon releases it (on hold, AM-467).
3. **Say how many flight mornings a week the four can book from 17 February** (open, question for Dillon): each checks the own class timetable for 06:45 to 10:15, on 3 mornings a week for 4 booked and on nearly 4 for 5 booked. Look at the forecast the evening before: about two mornings in five are too windy for a transition; call them off.
4. Name workspace W (glue, cures; it is also the only room for the repair while Jacobs is closed 20 to 28 March). Ask Jacobs that XPS may go on the ShopBot (D-203), and whether they supply the cutters: 1/8 in and 1/4 in end mills and a boring head for the hub, ShopBot cutters for the core. The budget has no line for them. Ask before the main order.
5. Find a force frame or build the lever rig by 15 Jan (TP-4, TP-5, TP-13, TP-14).
6. Make one repair set by 10 March, before the first transition; Jacobs is closed from 20 March.
7. Measure the wind at the field on 3 mornings in January (WN1), at 2 m with the hand anemometer, 60 s mean and highest reading. The shares above are from two airports, not from the field.

## Open

All durations are `EST` and are replaced by measured hours after the first foam core. A second crash loop is not covered. Flight mornings are modelled by week, not by weekday.
