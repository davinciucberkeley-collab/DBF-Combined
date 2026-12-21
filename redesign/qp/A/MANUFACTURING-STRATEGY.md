# Concept A manufacturing and purchasing strategy (T-122)

Status: PLAN only, nothing bought. Every figure comes from the repo: `BOM-A.csv` and `bom_a.py` (prices, qty, tax 10.25 %, shipping EST per ship group, reserve rule), `ORDER-1.csv`, `SCHEDULE-A.md`, `drawings/out/DRAWINGS-A.md`, `TEST-PLAN-O4B.md`, `REQUIREMENTS-A.md`, `redesign/params/CHANGE-LOG.md` D-272. Anything not in those files is "—". EST = estimate. Machine-readable per-line data: `out/mfg_strategy.json` (built by `mfg_strategy_build.py`, checked by `tools/check_mfg_strategy.py`). "Goods" = qty x unit price before tax; "with tax and ship" = goods x 1.1025 + shipping of the vendor groups touched (shipping is EST, `bom_a.py` SHIP table). Whole-stock re-buys are upper bounds: leftover stock after a build is "—" in the repo.

**Update 2026-12-21 (T-270 / D-287: V02 22.83 -> 23.53 gives spend 1,635.24, reserve left 364.76, Order 1 $926.51; read those for the 2026-12-09 figures below). Update 2026-12-09 (T-189 / T-202, supersedes the 2026-12-08 values after the P04 46.11, V02 22.83 and V07 23.97 price fixes): the figures below are the T-122 state (2026-12-04) and are not recomputed. Current values: spend 1,634.47, reserve left 365.53 (2,000 - 1,634.47; `bom_a.py`); airframe subsystem 430.29 with tax (`bom_a.py` table); Order 1 $925.73 (`ORDER-1.csv`, corrected 2026-12-09; was 925.76 after T-189, 925.54 before; the 953.76 / 930.71 figures below are superseded), ON HOLD by Dillon (AM-140). Where this file says 356.91 or 1,643.09, read 365.53 or 1,634.47.**

## (a) Full aircraft

| Item | $ | Source |
|---|---|---|
| Goods, 58 BOM lines | 1,418.83 | `BOM-A.csv` (check script sums it) |
| Tax 10.25 % | 145.43 | `bom_a.py` |
| Shipping EST | 73.83 | `bom_a.py` SHIP |
| FAA | 5.00 | `bom_a.py` |
| Spend | 1,643.09 | `python -I bom_a.py` |
| Crash reserve (A-D5 rule) | 348.47 | `bom_a.reserve()`; = (pack 54.99 + motor 22.99 + servo 13.99 + R01 45.00 + tubes 139.57 + half R03 6.50) x 1.1025 + 3 shipments (10.71 + 15.00 + 10.71) |
| Total / margin | 1,991.56 / 8.44 | `bom_a.py` |

Caution: at +30 % on the 19 unverified lines the total is 2,104.91 (margin -104.91, `bom_a.py`). 291.21 of the goods are unverified (21 %). Line S2 (Permatex 80050 RTV, $7.38 goods, $8.14 with tax, T-135) is included.

## (b) Minimum viable prototype (tethered hover)

Scope (EST judgement, not a repo-defined list): all airframe lines, motors, props, ESC, 1 pack, power wiring, radio, RX, FC, SD card, FC isolation pads (S1) and their RTV bond (S2), servos and linkage. Left out: GPS V04 and pitot V05 (not needed by TP-1 / TP-2, `ORDER-1.csv` O1-18 note; cruise only), second pack, no spares.

| | Goods | With tax and ship | Source |
|---|---|---|---|
| MVP aircraft + avionics | 955.26 | **1,127.00** | `out/mfg_strategy.json` scenario `mvp_tethered_hover` |
| Shared ground gear (listed apart): W02 W03 W04 G01 G02 G03 G04 G05 B03 B04 T6 T7 T8 T9 T10 | 328.83 | **362.54** | scenario `shared_ground_gear` |
| MVP + ground gear | 1,284.09 | 1,489.54 | sum (955.26 + 328.83; 1,127.00 + 362.54) |

The MVP saves only about $153.55 against the full spend (1,643.09 - 1,489.54) because the airframe and ground gear dominate. FAA $5 is not in the MVP row.

## (c) Second airframe reusing motors, ESCs, FC, GPS, receiver, servos, packs, radio, charger

Re-bought: all airframe lines (R01 R02 R08 R10 R14 R15 R16 R03 R05 R07 R11 R12 R13 T1 T2 T3 T4 T5 T11 T12), new props P02, splice wire W07, XT90 / harness wire W10 W11, tray pad W09, linkage M02, FC silicone 30A pads S1 (D-274) and pad RTV S2 (T-135).

| | Goods | With tax and ship | Source |
|---|---|---|---|
| Second airframe increment (upper bound) | 454.82 | **564.56** (of which shipping EST 63.12: Carbonwebshop 25.00, Wicks, US Composites, Wiremasters 10.71 each, Zoro 5.99) | scenario `second_airframe_increment` |

Lower bound: not in the repo (leftover foam, glass, epoxy, tube offcuts "—"). Even the bare airframe subsystem is 434.72 with tax (`bom_a.py` table), so the second airframe fits in the 356.91 left only if at least about 18 % of that stock is already left over (356.91 / 434.72 = 0.82, arithmetic).

## (d) Cost per common crash event (replacement, goods; with tax and ship in brackets)

| Event | Replace | Goods $ | With tax and ship | Basis |
|---|---|---|---|---|
| Props | one P02 4-pack (no BOM spare, D-183) | 9.40 | 10.36 | `BOM-A.csv` P02 |
| One arm | one R16 tube (1 m gives 1 arm) | 14.50 | 15.99 | R16 (price EST, unverified) |
| Both arms | two R16 | 29.00 | 31.97 | R16 |
| Motor cups x 4 | printed PETG, 11.57 g each (D-272) at $12.99 per kg | 0.60 | 0.66 | R03; Prusa / Jacobs print policy "—" |
| One fin | R02 tube bought whole (offcut 0.225 m < 0.3874 m needed); XPS fin core from R01 offcut $0 EST | 27.46 | 30.27 | R02 |
| Wing core, skin, spar | R01 foam 45.00 + T3 glass 6.46 + T4 epoxy 20.20 + one R08 12x10 12.26 (whole units, upper bound) | 83.92 | 113.94 (ship: Wicks 10.71 + US Composites 10.71) | R01 R08 T3 T4 |
| Landing pads x 4 | Onyx GER-001 (X7) + EVA / PE foam GER-002 from the T7 / T8 offcut | 0.00 stock | 0.00; X7 material charge "—" | DRAWINGS-A print list |

Not covered by the reserve (A-D5): FC V03 129.01, ESC P04 45.66 (loss of either is outside the reserve, `bom_a.py` header).

## (e) Design changes that would cut cost (list only; design not changed)

| Change | Saving (with tax) | Requirement touched |
|---|---|---|
| One flight pack instead of two (W01) | 60.63 (RDQ shipping 10.71 stays) | A-D2 hover budget / flight cadence (SCHEDULE-A assumes two packs per morning) |
| Buy one pad foam instead of both T7 and T8 | 26.23 or 27.22 | A-P5 / A-P9 pad choice, decided by TP-3 |
| Defer pitot V05 until after the first hover | 66.14 (deferral, not a cut) | A-P14 airspeed error, A-P6 stall margin, TP-11 |
| Defer GPS V04 | 21.78 (deferral) | A-P18 HDOP, A-P19 failsafes |
| Borrow, not buy, the anemometer G05 | 14.32 | A-D12 wind measured before each sortie |
| Drop the ammo can W04 (bag W03 kept) | 15.42 | A-P23 battery handling |
| Defer yaw rig B03 + B04 | 35.28 | A-P7 yaw authority test (M3); G04 foam planform is $0 |
| Alternative 25x23 rib tube supplier for R15 | — (R15 is 50.09 + 25.00 shipping EST = 80.22 with tax; alternative not in repo) | A-P13 loads (fin ribs, D-226) |

## (f) Recommended spares (EST judgement, funded from the reserve)

The BOM carries 0 spares on every line (`bom_a.py` "Spares:" list is empty). The reserve already holds one pack, one motor, one servo, and the full tube set plus foam (`bom_a.reserve()`). It does not hold props.

| Spare | With tax | Why |
|---|---|---|
| 1 x P02 prop pack | 10.36 | first thing to break; not in the reserve rule |
| 1 x R16 arm tube (already in the reserve tube set) | 15.99 | arm crack in a strike |
| PETG R03 spool (already in the order) | 0 extra | cups, mounts, pads reprint |
| Do not stock: FC, ESC | — | 129.01 / 45.66; reserve margin too small (8.44 of 1,991.56) |

## (g) Initial test prints and coupons, about $0 of stock at Jacobs

PETG stock is $0.013 per g (R03 $12.99 per kg, EST). Print policy, bed booking and X7 material charges at Jacobs are "—" (`TEST-PLAN-O4B.md` s3). Jacobs prints only after it reopens (AM-037, assumed 19 Jan 2027; `SCHEDULE-A.md`).

| Print / coupon | Stock cost (EST) | De-risks | Source |
|---|---|---|---|
| Motor cup CGE-003 x 1, sleeve vertical (interlayer 0.63 in S2 strike) | about 0.15 | print orientation, slicer repair (open edges 3 to 16 in STL), 10.2 mm bore fit on an R16 offcut | D-272, DRAWINGS-A print list |
| AVN-010 carriers and AVN-013 wedges | about 0.02 | STL flagged "CHECK, a body is not attached" (13 and 8 pieces) | DRAWINGS-A print list |
| AVN-008 bay cover | about 0.2 (14.60 g, D-272) | tray / bay fit (CAD pack 8 mm forward) | D-272 |
| HRN-003 / HRN-004 harness clips | under 0.05 | clip fit on 1.52 mm ETFE strand OD | DRAWINGS-A, `BOM-A.csv` W07 |
| PETG joint coupons (TP-7) | per `TEST-PLAN-O4B.md`: ELEGOO spool | C-1 PETG 20 / 9.5 MPa EST allowables | TEST-PLAN TP-7 |
| Doubler slide-fit check (R08 offcut on a 10 mm arm) | $0 after R08 / R16 are bought | doubler bore sanding, wall kept >= 0.85 mm (D-272 M4) | D-272 |
| G04 foam planform from the R01 offcut | 0.00 | hanging yaw test (M3) | `BOM-A.csv` G04 |
| Pad EVA / PE foam cut from T7 / T8, with GER-001 Onyx feet | foam is already bought; Onyx charge "—" | TP-3 pad zeta (needs the drop rig and logger, both missing) | TEST-PLAN TP-3 |

## (h) Purchasing recommendation (goods, before tax; per-line in the JSON)

| List | Lines | Goods $ | Note |
|---|---|---|---|
| Ready to order | P02 P04 W01 W02 W03 W04 W05 W06 W07 W10 W11 W08 W09 V01 V02 V03 V04 V07 M01 M02 R01 R02 R08 R03 R05 R07 G01 G02 G03 G05 B03 T2 T3 T4 T5 T9 T12 | 949.98 | Order 1 (SCHEDULE-A O1) then Order 1b (Dec, config-independent lines) |
| Long lead | P01 (RMRC backorder to Nov 2026, lead after restock "—"), V06 (RMRC backorder; fallback Molicel P28A), R15 (Carbonwebshop, stock and lead "—", T-088) | 157.04 | order first; P01 gates TP-1 |
| Needs validation first | R14, R10, T1, T11 (after 29 Jan, TP-4 coupons); T6 (TP-9), T7, T8 (TP-3); R16 (D-272, TP-10b), S1 (D-274) and S2 (T-135), prices EST | 197.82 | R16, S1 and S2 are needed for the first airframe: buy after the tap-test plan is agreed |
| Do not buy yet | V05 (cruise only), B04, T10, R11 (after CG known), R12, R13 (after TP-15), R09 (qty 0) | 113.99 | none needed before the TP-1 / TP-2 go / no-go on 29 Jan 2027 |
| Test-print candidates | G04 (foam planform), printed parts of (g) | 0.00 | $0 stock |

Reconciliation: Order 1 lines at `BOM-A.csv` prices are 824.75 goods, 930.71 with tax and ship. `ORDER-1.csv` shows 953.76: it still lists V07 as SparkFun $34.95 (BOM since D-272 is Amazon $21.30), a 23.05 difference (stale file, not edited here). Lines after Order 1: 594.08 goods (707.38 with tax and ship). Schedule split B+ in `SCHEDULE-A.md` (1,478.94 bought in Dec, 113.29 after 29 Jan) predates D-262 / D-272 prices.

## (i) Crash reserve left of the $2,000

| Plan | Spend | Left as reserve | Source |
|---|---|---|---|
| One aircraft (full BOM) | 1,643.09 | **356.91** (2,000 - 1,643.09; rule value 348.47 plus margin 8.44) | `bom_a.py` |
| MVP + ground gear first | 1,489.54 | 510.46 at that stage (2,000 - 1,489.54) | scenarios `mvp_tethered_hover`, `shared_ground_gear` |
| MVP then finish | 1,643.09 | **356.91** after finishing (same lines, same groups) | `bom_a.py` |
| Two airframes | 1,643.09 + 564.56 = 2,207.65 | **-207.65** | scenario `second_airframe_increment` |

**Two airframes do not fit in $2,000.** The second airframe adds up to 564.56 against 356.91 left, over by 207.65, with no reserve at all. The repo has no figure for leftover stock, so the real overshoot could be smaller, but the airframe subsystem alone (434.72) already exceeds the 356.91 left. A second airframe is only affordable as a repair loop from the reserve, event by event (section d), not as a parallel build.
