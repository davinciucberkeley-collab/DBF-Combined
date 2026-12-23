# Concept A schedule to 30 April 2027

Status `PROPOSED`. Nothing ordered. **No fabrication before Jacobs reopens (AM-037; 19 Jan 2027, assumed). Order 1 is on hold until early January 2027; last order date about Fri 8 Jan. Go / no-go Fri 29 Jan 2027 (D-248). Baseline slack is -11 d: the plan does not fit 30 April as it stands.** Flight dates and slack: `python -I redesign/qp/A/schedule_a.py`. Older timelines are in git history.

## Basis

| Input | Value | Source |
|---|---|---|
| Soldering | Electronics Lab only (Jacobs), from 19 Jan | `team/I2/SCHEDULE.md` |
| RFS | request >= 7 business days ahead, 07:00-10:00 flights. Hover limit mean wind 4 m/s, gust 6.4 m/s (D-192); A heading rule: edge-on, belly-on only <= 3 m/s. With 4 / 6.4 the flyable fraction is about 0.58 (`EST`, D-192), so read the p 0.60 row | H2 plan s1; `A-P8/P8a`; `review/QP-4/CLAIMS-FIX.md` s3 |
| Flyable fraction of booked mornings | **0.72** (low end of 72-81 %, `config-study/tiebreak/DECISION.md` l.175, a K09-L basis); 0.60 as a sensitivity. RFS itself unmeasured (0 of 3, `team/H3/WIND-RFS.md`); February not measured | |
| Flight mornings | F01 2, F02 5, F03 4, F04 3, F05 5, F06 3 = 22 (K09-L numbers, H2 s6; two sorties per morning, two packs) | H2 plan |
| Build hours | K09-L stages 2-10 = 82 h (`team/G4/BUILD-STEPS.md` s2) scaled **x0.65** to A (a smaller wing, no pod; `EST`, range 0.5-0.8): **53 h** (41-66), of which 8.5 h before first cut (power stack, flash, feet); checks 10 h; range check 2 h; 6 serial 24 h cures (K09-L 8) | `EST` |
| Lead times | RMRC / SparkFun 5-7 d (`EST`); restock time of backordered lines —; Prusa 7 d; Rock West >= 4 weeks (page) | `EST` unless noted |

## Dates and sources

| Input | Value | Source |
|---|---|---|
| Spring instruction begins | **Tue 19 Jan 2027**; Mon 18 Jan and Mon 15 Feb holidays; spring recess Mon 22 - Thu 25 Mar (Fri 26 Mar holiday) | UC Berkeley Registrar, `registrar.berkeley.edu/wp-content/uploads/UCB_AcademicCalendar_2026-27_a11y.pdf`, read 2026-11-23 (this replaces the earlier third-party calendar) |
| Jacobs last fall access day | Fri 18 Dec 2026 | `jacobsinstitute.berkeley.edu/making-at-jacobs/`, read 2026-11-23 |
| Jacobs spring reopening date | **not published** on that page; assumed = 19 Jan 2027 (`ASSUMED`; confirm with Jacobs staff before 15 Jan) | same page: no spring date listed |
| Hands-on tool trainings | "only available in the first half of each semester" (fall: 31 Aug - 23 Oct); spring window opens with the term, dates not published; a ShopBot / printer / electronics training missing on 19 Jan costs days (not modelled, "-") | same page |
| Team hours | spring 21 h/wk (middle of 20-22, `EST`); nothing is fabricated over winter break | `schedule_a.py` RATE |
| Hours before first hover | bench stand + prints + solder + campaign 12 h + power stack 8.5 h + first cut 30 h + B2 14.5 h + checks 12 h = 77 h, plus coupon tests 48 h = **125 h** (all `EST`) | `schedule_a.py` |

## Coupon test hours

Test days as `TEST-PLAN-O4B.md` s1 states them, cures not counted: TP-3 and its drop rig 2, TP-4 1, TP-5 1, TP-7 1.5, TP-8 1.5, TP-9 0.5, TP-10b 0.5 = **8 days**. At 6 team hours a day (`EST`, the plan states days only) = **48 h**. TP-12 to TP-18, TP-21 and TP-22 have no stated duration and are not counted, so the real total is higher.

## Timeline (baseline)

| ID | Task | Dates | Fabrication? |
|---|---|---|---|
| M1 | Compliance (TRUST, UC drone program, FAA, AMA) | before any RFS request | no |
| O1 | Order 1 (`ORDER-1.csv`, $937.70 EST) with the other long-lead and TP-1 / TP-2 lines. Put the in-stock RMRC lines in their own order: RMRC holds a whole order until every line is in stock. **On hold by Dillon (AM-140) until early January** | order by **Fri 8 Jan** (7 d lead, `EST`) | no |
| O2 | Parts arrive; incoming weigh-in (W-1) and measure-on-arrival table | by 15 Jan `EST`; a backordered line moves this (RMRC holds an order until every line is in stock) | no |
| S1 | SITL with the Pocket TX (>= 10 h) | when the TX arrives (on backorder to January 2027, `knowledge/order-risk-2026-12-21.md`) | no |
| WN1 | RFS wind measurement, 3 mornings | January | no |
| FC0 | Optional: H743-Wing firmware, `A.param` and `spin_cap.lua` load (D-277), ELRS bind, on USB power, about 6 h `EST` | after arrival | no |
| B0 | Bench stand, PETG prints, power stack solder, flash | 19 - 22 Jan | yes |
| TP | TP-1 (derate, current) and TP-2 (limiter, current sensor, spin cap) | 25 - 28 Jan | yes |
| D1 | **Go / no-go** | **Fri 29 Jan** | no |
| O3 | Order 2: config-dependent lines | 29 Jan, arrives about 5 Feb `EST` | no |
| B1-B3 | Cut, skin, harness, linkage, checks (56.5 h) plus coupon tests (48 h); TP-3 before the feet are bonded, TP-4 / 5 / 12-14 before the cage bonds, TP-8 before the skin | 26 Jan - 1 Mar | yes |
| F01 | First tethered hover | 2 - 7 Mar | |
| F02 | Free hover, landing practice | 7 - 19 Mar | |
| F03 | Fixed-wing tune | 19 - 28 Mar | |
| F04 | First transition and back | 28 Mar - 4 Apr | |
| CR1 | One crash-repair loop | 4 - 15 Apr | yes |
| F04b | F04 repeated | 15 - 22 Apr | |
| F05 | Round trips, landing practice | 22 Apr - 4 May | |
| F06 | Full mission flights | 4 - 11 May | |
| END | Deadline | 30 Apr | **slack -11 d** |

A failed test at D1 reopens the configuration (AM-016). Wing cores cut before 29 Jan could then be wasted; cut the spar and fin parts first.

## Slack and sensitivities (`schedule_a.py`)

| Case | F01 | F06 ends | Slack |
|---|---|---|---|
| Baseline: 4 mornings a week, p 0.72, one crash | 2 Mar | 11 May | **-11 d** |
| Main order waits for the bench result | 12 Mar | 21 May | -21 d |
| p 0.60 | 2 Mar | 24 May | -24 d |
| 3 mornings a week | 2 Mar | 31 May | -31 d |
| 5 mornings a week | 2 Mar | 1 May | -1 d |
| No crash | 2 Mar | 23 Apr | +7 d |
| Team 28 h a week | 19 Feb | 1 May | -1 d |
| Hours x1.25 | 12 Mar | 21 May | -21 d |

Latest-safe F01 start (4 mornings, p 0.72, one crash): **18 Feb**. Levers, none applied without the team: 28 team hours a week together with 5 booked mornings a week gives +9 d (0 d at p 0.60; `schedule_a.run` with `f01_start(rate=28)`); a lab or a second pair running the coupon tests outside the build hours; dropping F06 (the last gate).

## Needed from the team

1. Choose how to recover the -11 d (above).
2. Place the order by Fri 8 Jan.
3. Commit to booked RFS mornings from mid February (request 7 business days ahead), at least three of four people each.
4. Name workspace W (glue, cures) and ask Jacobs that XPS may go on the ShopBot (D-203).
5. Find a force frame or build the lever rig by 15 Jan (TP-4, TP-5, TP-13, TP-14).

## Open

All durations are `EST` and are replaced by measured hours after the first foam core. A second crash loop is not covered. Flight mornings are modelled by week, not by weekday.
