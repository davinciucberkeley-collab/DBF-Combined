# Concept A schedule to 30 April 2027

Status `PROPOSED`. Nothing ordered. **No fabrication before Jacobs reopens (AM-037; access from 19 Jan 2027, published). First order (TP-1 bench set): early January, last date about Fri 8 Jan. Main order: held until TP-1 has passed, plan Fri 22 Jan. Go / no-go Fri 29 Jan 2027 (D-248).** Flights to 27 April, 3 days before the deadline, need **5 booked flight mornings a week, and that does not fit in 40 team hours a week** (section "What a flight morning costs"; T-411). As written the plan closes with 4 mornings on 11 May (11 days late), with 3 on 5 June (36 days late), with 2 on 24 July. **Open question for Dillon: which levers to take.** The recommended set closes with 4 mornings on 23 April. Every case needs one repair set made before Jacobs closes on 20 March (without it the plan as written ends 8 days later). Flight dates and slack: `python -I redesign/qp/A/schedule_a.py`. Older timelines are in git history.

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
| Team hours | 40 h/wk: 4 people x 10 h, the minimum Dillon states (AM-458 D16); nothing is fabricated over winter break | `schedule_a.py` RATE |
| Hours before first hover | bench stand + prints + solder + campaign 12 h + power stack 8.5 h + first cut 30 h + B2 14.5 h + checks 12 h = 77 h, plus coupon tests 48 h = **125 h** (all `EST`) | `schedule_a.py` |

## Coupon test hours

Test days as `TEST-PLAN-O4B.md` s1 states them, cures not counted: TP-3 and its drop rig 2, TP-4 1, TP-5 1, TP-7 1.5, TP-8 1.5, TP-9 0.5, TP-10b 0.5 = **8 days**. At 6 team hours a day (`EST`, the plan states days only) = **48 h**. TP-12 to TP-18, TP-21 and TP-22 have no stated duration and are not counted, so the real total is higher. D-312 (2026-12-25): TP-9 is withdrawn, so 7.5 days and 45 h; the plan below still counts 48 h.

## Timeline (as written, only with 5 booked mornings a week: not confirmed, see below)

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

**First level flight in 1.0 m/s at most (D-308, 2026-12-25):** until the airspeed sensor is calibrated. One hour that calm comes on 40 % of the mornings in Oakland (52 % in Concord), against 58 % for a normal transition. That one flight then takes 1 / 0.40 = 2.5 booked mornings instead of 1.7, about one day more with 5 booked mornings a week, two in a row without luck 36 % of the time (EST, not in the table above). Hover flights can use the mornings between. If the sensor is calibrated on a pole from a car first, it costs nothing (T-425, Dillon's choice).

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

| Booked a week | Flown, F03 on | Team hours for flying | **Left of 40 h for building and repairs** | In the hover weeks | Field mornings per person | Plan as written ends | If nothing crashes |
|---|---|---|---|---|---|---|---|
| 2 | 1.2 | 20 | +20 | +18 | 1.5 | 24 Jul, -85 d | 25 Jun, -56 d |
| 3 | 1.7 | 31 | +9 | +7 | 2.2 | 5 Jun, -36 d | 13 May, -13 d |
| 4 | 2.3 | 41 | **-1** | **-4** | 3.0 | 11 May, -11 d | 21 Apr, +9 d |
| 5 | 2.9 | 51 | **-11** | **-15** | 3.8 | 27 Apr, +3 d | 9 Apr, +21 d |

In the same weeks (17 February to 10 March) the repair set has to be made: about 19 h (`EST`, K09-L stages 4, 8 and 10 x 0.65). In the crash loop itself nobody flies, so its 11 days have 63 team hours.

**Finding: at 10 hours per person a week the plan as written does not close.** Three booked mornings is the most that leaves time for the repair set, and that ends in June. Five mornings take 51 to 55 team hours, 13 to 14 h per person, with nothing left over.

**Timetable: not known.** The slot is 07:00 to 10:00. With travel that is about 06:45 to 10:15, on 3 mornings a week per person for 4 booked and on nearly 4 for 5 booked. Nobody has checked this against the class timetables of the four. Whether the field can be booked on weekends: —.

### Levers

| Lever | 3 booked | 4 booked | 5 booked | What it risks |
|---|---|---|---|---|
| Plan as written | -36 d | -11 d | +3 d | |
| A. Everything ordered at once, by 8 Jan | -27 d | -4 d | +11 d | about $1,300 is spent before TP-1 has shown the thrust; against Dillon's answer to D2 |
| **B. F03 and F04 merged: 5 mornings instead of 7** | -26 d | -5 d | +8 d | the first transition and the tuning share flights. This aircraft cannot be tuned without a transition anyway (it takes off as a hover). A surprise in the transition then also stops the tuning |
| **C. F05 with 10 landings after a transition instead of 20: 3 mornings instead of 5** | -28 d | -5 d | +8 d | 10 good landings out of 10 prove only 74 % (95 % confidence), 20 of 20 prove 86 %. F02 still has 20 landings with the same landing script |
| **D. Two full missions instead of three, F04 repeated on 2 mornings instead of 3** | -28 d | -5 d | +7 d | one failed mission leaves a single good one to show |
| E. Transition wind limit 2.5 instead of 2.0 m/s from F05 on | -33 d | -8 d | +5 d | only if TP-11 measures enough lift and the flights at 2.5 m/s are simulated and pass: not done |
| F. Tethered hover F01 in a hall | -34 d | -10 d | +4 d | needs a hall: — |
| **B + C + D** | **-10 d** | **+7 d** | +17 d | the three risks above |
| B + C + D + E | -8 d | +9 d | +19 d | |
| A to E together | -3 d | +17 d | +27 d | |

**Afternoons are no lever.** 12 % of them are calm enough for a transition and 19 % for a hover (Oakland, `wx390.txt`): 8 bookings and 47 team hours for one flown transition session, against 18 team hours in the morning.

**Recommended to Dillon: B + C + D with 4 booked mornings, and call a windy morning off the evening before.** It ends 23 April, 7 days before the deadline. Flying then takes 33 team hours a week, 38 in the hover weeks. That leaves 2 to 7 h a week for the repair set, about 11 of its 19 h: some 8 h more are needed before 10 March, or the set is made before the first hover. With 3 mornings no set of levers closes with a crash in the plan; without a crash, B + C + D ends 9 days early.

## Parts of the main order: from which day the time counts

- It counts in **calendar days from the day the main order is placed**, 22 January in this plan. Nothing has been ordered: Order 1 is on hold (AM-140), and both orders wait for Dillon's go.
- As written (5 mornings) the parts must be there by **1 February**: 10 days after 22 January. If the order goes out later, the days shrink one for one: placed on 25 January, 7 days are left; the lead time is 7 days (`EST`).
- With B + C + D and 4 mornings they must be there by **6 February** (15 days). With 4 mornings and no levers there is no date that works.
- The first order (TP-1 bench set) has its own limit: its parts must be there when Jacobs opens on 19 January. With 7 days of lead time (`EST`) that is an order by **12 January** at the latest; the plan says 8 January. After that every day of delay moves the whole plan by a day.

Latest first hover for the plan as written: **20 February**. TP-1 has to pass the first time.

## Needed from the team

1. Keep 40 team hours a week from 19 January, and check with Jacobs right after the break that printing, cutting, soldering and testing are possible as planned (assumed, AM-458 D13).
2. Place the order by Fri 8 Jan.
3. **Decide how the flights fit (open, question for Dillon):** the levers B, C and D with 4 booked mornings a week from 17 February, or more than 40 team hours a week. Each of the four checks the own class timetable for 06:45 to 10:15 on 3 mornings a week. Look at the forecast the evening before: about two mornings in five are too windy for a transition; call them off.
4. Name workspace W (glue, cures; it is also the only room for the repair while Jacobs is closed 20 to 28 March). Ask Jacobs that XPS may go on the ShopBot (D-203), and whether they supply the cutters: 1/8 in and 1/4 in end mills and a boring head for the hub, ShopBot cutters for the core. The budget has no line for them. Ask before the main order.
5. Find a force frame or build the lever rig by 15 Jan (TP-4, TP-5, TP-13, TP-14).
6. Make one repair set by 10 March, before the first transition; Jacobs is closed from 20 March.
7. Measure the wind at the field on 3 mornings in January (WN1), at 2 m with the hand anemometer, 60 s mean and highest reading. The shares above are from two airports, not from the field.

## Open

All durations are `EST` and are replaced by measured hours after the first foam core. A second crash loop is not covered. Flight mornings are modelled by week, not by weekday.
