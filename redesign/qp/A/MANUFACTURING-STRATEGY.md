# Concept A manufacturing and purchasing strategy (T-122)

Status: PLAN only, nothing bought. Every figure comes from the repo: `BOM-A.csv` and `bom_a.py` (prices, qty, tax 10.25 %, shipping EST per ship group, reserve rule), `ORDER-TP1.csv` and `ORDER-1.csv`, `SCHEDULE-A.md`, `drawings/out/DRAWINGS-A.md`, `TEST-PLAN-O4B.md`, `REQUIREMENTS-A.md`, `redesign/params/CHANGE-LOG.md` D-272. Anything not in those files is "—". EST = estimate. Machine-readable per-line data: `out/mfg_strategy.json` (built by `mfg_strategy_build.py`, checked by `tools/check_mfg_strategy.py`). "Goods" = qty x unit price before tax; "with tax and ship" = goods x 1.1025 + shipping of the vendor groups touched (shipping is EST, `bom_a.py` SHIP table). Whole-stock re-buys are upper bounds: leftover stock after a build is "—" in the repo.

## (a) Full aircraft

| Item | $ | Source |
|---|---|---|
| Goods, 81 BOM lines | 1,456.98 | `BOM-A.csv` (check script sums it) |
| Tax 10.25 % | 149.34 | `bom_a.py` |
| Shipping EST | 88.94 | `bom_a.py` SHIP; no seller is assumed to ship free except MotionRC |
| FAA | 5.00 | `bom_a.py` |
| Spend | 1,700.26 | `python -I bom_a.py` |
| Crash reserve (A-D5 rule) | 299.28 | `bom_a.reserve()`; = (pack 54.99 + motor 22.99 + servo 13.99 + R01 30.98 + tubes 108.98 + half R03 6.495) x 1.1025 + 36.42 for 3 shipments (10.71 + 15.00 + 10.71). Tubes are one airframe set beyond the BOM spares (AM-018) |
| Total / margin | 1,999.54 / 0.46 | `bom_a.py` |
| Total / margin without V08 | 1,958.76 / 41.24 | 1,999.54 - 36.99 x 1.1025; V08 is reserved and not bought if the field is an FAA-recognized area (AM-459) |

Caution: at +30 % on the 33 unverified lines the total is 2,124.70 (margin -124.70, `bom_a.py`). 340.92 of the goods are unverified (23 %). Shipping is EST. RMRC is counted as two orders at 10.71 each, and RDQ as two shipments at 10.71 each. The splice wire W07 is unverified (quote only): get the quote before 8 Jan.

## (b) Minimum viable prototype (tethered hover)

Scope (EST judgement, not a repo-defined list): all airframe lines, motors, props, ESC, 1 pack, power wiring, radio and its cells, RX, FC, SD card, FC isolation pads (S1) and their RTV bond (S2), servos and linkage. Left out: GPS V04, pitot V05, Remote ID module V08, the second pack.

| | Goods | With tax and ship | Source |
|---|---|---|---|
| MVP aircraft + avionics | 1,020.75 | **1,192.90** | `out/mfg_strategy.json` scenario `mvp_tethered_hover` |
| Shared ground gear (listed apart): W02 W03 W04 G01 G02 G03 G04 G05 G06 G07 G08 G09 G10 G11 C07 C09 C10 C11 W18 T9 T10 | 264.50 | **313.03** | scenario `shared_ground_gear` |
| MVP + ground gear | 1,285.25 | 1,505.93 | sum (1,020.75 + 264.50; 1,192.90 + 313.03) |

The MVP and ground gear together come to about $194.34 less than the full spend (1,700.26 - 1,505.93). FAA $5 is not in these rows.

## (c) Second airframe reusing motors, ESC, FC, GPS, receiver, servos, packs, radio, charger

Re-bought: the airframe lines (R01 R02 R08 R10 R14 R15 R16 R03 R05 R07 R17 R18 R11 R12 C01 C02 C03 C04 C05 C06 C08 C12 C13 T1 T2 T3 T4 T5 T7 T11 T12), new props P02, splice wire W07, tray pad W09, harness wire and connectors W10 W11 W12 W13 W14, linkage M02, FC silicone 30A pads S1 (D-274) and pad RTV S2 (T-135).

| | Goods | With tax and ship | Source |
|---|---|---|---|
| Second airframe increment (upper bound) | 495.44 | **603.03** (of which shipping EST 56.81: RMRC, Wicks, US Composites, Wiremasters 10.71 each, Zoro 5.99, eBay 4.99, AMain 2.99) | scenario `second_airframe_increment` |

Lower bound: not in the repo (leftover foam, glass, epoxy, tube offcuts "—"). The airframe subsystem alone is 471.95 with tax (`bom_a.py` table), more than the 299.74 left after one aircraft.

## (d) Cost per common crash event (replacement, goods; with tax and ship in brackets)

| Event | Replace | Goods $ | With tax and ship | Basis |
|---|---|---|---|---|
| Props | one P02 4-pack (no BOM spare, D-183) | 9.40 | 21.07 | `BOM-A.csv` P02 |
| One arm | one R16 tube (1 m gives 1 arm) | 14.50 | 26.70 | R16 |
| Both arms | two R16 | 29.00 | 42.68 | R16 |
| Motor cups x 4 | printed PETG, 11.57 g each (D-272) at $12.99 per kg | 0.60 | 0.66 | R03; Prusa / Jacobs print policy "—" |
| One fin | R02 tube bought whole (offcut 0.225 m < 0.3874 m needed); XPS fin core from R01 offcut $0 EST | 27.46 | 40.98 | R02 |
| Wing core, skin, spar | R01 foam 30.98 + T3 glass 6.46 + T4 epoxy 20.20 + one R08 12x10 12.26 (whole units, upper bound) | 69.90 | 109.19 | R01 R08 T3 T4 |
| Landing pads x 4 | Onyx GER-001 (X7) + pad blocks cut from the T7 pad or the R01 offcut, as TP-3 decides | 0.00 stock | 0.00; Onyx charge is inside C12 (EST) | `BOM-A.csv` R01 T7 C12 |

The brackets include one shipment per vendor touched (EST), so parts bought together cost less than the sum of the rows. Not covered by the reserve (A-D5): FC V03 130.85, ESC P04 46.11 (loss of either is outside the reserve, `bom_a.py` header).

## (e) Design changes that would cut cost (list only; design not changed)

| Change | Saving (with tax) | Requirement touched |
|---|---|---|
| One flight pack instead of two (W01) | 60.63 | A-D2 hover budget / flight cadence (SCHEDULE-A assumes two packs per morning) |
| Standard 10x8 tube for R16 at $11.44 instead of $14.50, only after a stiffness check | 13.49 (includes the reserve share) | A-P13 loads; T-115 / D-272 arm tubes |
| Release V08 if the field is an FAA-recognized area (AM-459) | 40.78 | Remote ID |
| Defer pitot V05 until after the first hover | 66.14 (deferral, not a cut) | A-P14 airspeed error, A-P6 stall margin, TP-11 |
| Defer GPS V04 | 21.79 (deferral) | A-P18 HDOP, A-P19 failsafes |

## (f) Spares (EST judgement)

The BOM carries two spares: one servo (M01, 3 bought for 2 elevons) and one rib tube (R15, 2-pack) (`bom_a.py` "Spares:" list). Beyond these, the reserve holds one pack, one motor, one servo and one airframe set of foam, tubes and half the PETG (`bom_a.reserve()`). It does not hold props.

| Further spare | With tax | Why |
|---|---|---|
| 1 x P02 prop pack | 10.36 (21.07 if shipped alone, EST) | first thing to break; not in the reserve rule |
| 1 x R16 arm tube (already in the reserve tube set) | 15.99 | arm crack in a strike |
| PETG R03 spool (already in the BOM) | 0 extra | cups, mounts, pads reprint |
| Do not stock: FC, ESC | — | 130.85 / 46.11; margin too small (0.46 of 1,999.54) |

## (g) Initial test prints and coupons, about $0 of stock at Jacobs

PETG stock is $0.013 per g (R03 $12.99 per kg, EST). Print policy and bed booking at Jacobs are "—" (`TEST-PLAN-O4B.md` s3). The waterjet garnet and Onyx charges are line C12 ($10.55, EST). Jacobs prints only after it reopens (AM-037, assumed 19 Jan 2027; `SCHEDULE-A.md`).

| Print / coupon | Stock cost (EST) | De-risks | Source |
|---|---|---|---|
| Motor cup CGE-003 x 1, sleeve vertical (interlayer 0.63 in S2 strike) | about 0.15 | print orientation, slicer repair (open edges 3 to 16 in STL), 10.2 mm bore fit on an R16 offcut | D-272, DRAWINGS-A print list |
| AVN-010 carriers and AVN-013 wedges | about 0.02 | STL flagged "CHECK, a body is not attached" (13 and 8 pieces) | DRAWINGS-A print list |
| AVN-008 bay cover | about 0.2 (14.60 g, D-272) | tray / bay fit (CAD pack 8 mm forward) | D-272 |
| HRN-003 / HRN-004 harness clips | under 0.05 | clip fit on 1.52 mm ETFE strand OD | DRAWINGS-A, `BOM-A.csv` W07 |
| PETG joint coupons (TP-7) | per `TEST-PLAN-O4B.md`: ELEGOO spool | C-1 PETG 20 / 9.5 MPa EST allowables | TEST-PLAN TP-7 |
| Doubler slide-fit check (R08 offcut on a 10 mm arm) | $0 after R08 / R16 are bought | doubler bore sanding, wall kept >= 0.85 mm (D-272 M4) | D-272 |
| G04 foam planform from the R01 offcut | 0.00 | hanging yaw test (M3) | `BOM-A.csv` G04 |
| Landing-pad blocks from the T7 kneeling pad and from the R01 XPS, with GER-001 Onyx feet | both foams are in the BOM; Onyx charge in C12 (EST) | TP-3 decides which foam passes (needs the drop rig; the logger is the FC IMU) | `BOM-A.csv` R01 T7 C12, TEST-PLAN TP-3 |

## (h) Purchasing recommendation (goods, before tax; `order` and `readiness` per line in the JSON)

Two orders (AM-458 D2, `order_lists_a.py`):

| Order file | When (`SCHEDULE-A.md`) | Goods $ | Tax $ | Shipping EST $ | Total $ |
|---|---|---|---|---|---|
| `ORDER-TP1.csv`, first order: what bench test TP-1 needs, plus the flight controller, anemometer and hand tools (30 lines) | by Fri 8 Jan 2027 | 605.56 | 62.07 | 32.13 | **699.76** |
| `ORDER-1.csv`, main order: everything else (52 lines), held until TP-1 passes | plan Fri 22 Jan 2027 | 851.42 | 87.27 | 56.81 | **995.50** |

The two totals plus FAA 5.00 give 1,700.26, the spend. Without V08 the main order is 954.72. The first order includes the radio V01 and its cells V06 (99.64 with tax). P01 and W01 are split: 1 motor and 1 pack first; 3 motors and 1 pack (123.96 goods) in the main order. W03 is one LiPo pouch, bought with the first pack.

The order files decide what is bought when. The main order holds every remaining line except V08 (only if the field needs it): leaving a line out for later costs another parcel, which the margin does not cover. Two groups are bought elsewhere: Jacobs charges (C12) are paid when parts are cut and printed, and the lever rig wood (T10) is bought locally by 15 Jan.

Lines a later test can still change: R14, R10, T1, T11 (TP-4), R16 (TP-10b), S1, S2 (TP-10b) and T7 (TP-3). They are bought on 22 Jan all the same, because the schedule has no room for a third order.

## (i) Crash reserve left of the $2,000

| Plan | Spend | Left as reserve | Source |
|---|---|---|---|
| One aircraft (full BOM) | 1,700.26 | **299.74** (2,000 - 1,700.26; rule value 299.28 plus margin 0.46) | `bom_a.py` |
| One aircraft without V08 | 1,659.48 | **340.52** | 1,700.26 - 40.78 |
| MVP + ground gear first | 1,505.93 | 494.07 at that stage (2,000 - 1,505.93) | scenarios `mvp_tethered_hover`, `shared_ground_gear` |
| Two airframes | 1,700.26 + 603.03 = 2,303.29 | **-303.29** | scenario `second_airframe_increment` |

**Two airframes do not fit in $2,000.** The second airframe adds up to 603.03 against 299.74 left, over by 303.29, with no reserve at all. The repo has no figure for leftover stock, so the real overshoot could be smaller, but the airframe subsystem alone (471.95) already exceeds the 299.74 left. A second airframe is only affordable as a repair loop from the reserve, event by event (section d), not as a parallel build.

## If the total goes over $2,000 on the order day

The margin is $0.46 with the Remote ID module V08 reserved and $41.24 without it (0.46 + 40.78). Release in this order, one step at a time, until the total is under $2,000.

| Step | Release | Saves (with tax) | Margin after this step and the ones above | Condition |
|---|---|---|---|---|
| 1 | V08 Remote ID module | 40.78 (36.99 x 1.1025) | 41.24 | only if the field is an FAA-recognized area |
| 2 | the third servo (one M01) | 15.42 (13.99 x 1.1025) | 56.66 | Dillon's OK: they asked for this spare (AM-458 D14) |
| 3 | one of the two paracords in C11 | 1.65 (1.50 x 1.1025) | 58.31 | one 25 ft cord is cut in two |
| 4 | T7 foam kneeling pad | 1.65 (1.50 x 1.1025) | 59.96 | TP-3 then has the XPS foam only |

If step 1 is not allowed, steps 2 to 4 give a margin of 19.18.

Splice wire W07 has a quote-only price. The priced fallback (WireCare M22759/32-18) costs about 17.86 more with tax. With V08 still reserved, steps 2 to 4 pay for it and leave 1.32. The servo release needs Dillon's OK.

These steps do not cover a large price rise. At +30 % on the unverified lines the total is 2,124.70, over the limit by 124.70 (`bom_a.py`).

A back-ordered line holds a whole RMRC order. Take it out or swap it on the order day. For V04, the BOM note names an in-stock swap: NewBeeDrone M10Q with QMC5883, $19.99 (0.25 more with tax; the CAD must change). The other swap in that note, RMRC M10Q-5883 at $24.99, costs 5.77 more with tax, which is more than the 0.46 margin. The NewBeeDrone swap (0.25) fits.
