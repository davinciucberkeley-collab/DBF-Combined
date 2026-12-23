# Audit verification V4: CAD and build (E3), seller pages, simulations (S1) (T-295, AM-451, 2026-12-22)

Paths are relative to the repo root. `A/` means `redesign/qp/A/`. `V4/` means `A/mechanism/out/T286_data/V4/` (my scripts and outputs). EST = estimate. "With tax" = x 1.1025. I fixed nothing.

## 1. Summary

1. 59 findings checked: **34 CONFIRMED, 20 CORRECTED, 0 WRONG, 5 NOT CHECKABLE** (E3: 15 / 12 / 0 / 0; seller pages: 15 / 3 / 0 / 5; S1: 4 / 5 / 0 / 0). In E3-6 and S1-9 the problem is real, but the number proposed in the fix must not be used.
2. **Budget: $1,991.90 of $2,000, margin $8.10, not $5.10.** It fits on paper only while RMRC shipping is $0 and the missing items are not counted. With them counted it does not fit until foam line T8 is dropped and the decisions in section 4 are made.
3. Most serious new fact: **the +-5 % entry window and the 110 m altitude fence cannot both be met from a 50 m start.** The top of a +-5 % window peaks at 115.5 m EST. Under the fence only about +-2.8 % is usable (section 6, M1).

**Settled in one line each**
- **E3-4 = E2-4.** One fix. Use the string list in section 3. Final ream size comes from coupon TP-4 / C-5 (tube OD + 0.2 mm, as V2 says).
- **E3-6 = E2-6.** One fix. E2-6 is right (a narrower strip). E3's 10 x 0.79 x 112 mm strip does not fit the 108 mm pocket.
- **E3-10 = E4-11.** One fix, words and names only. The geometry does not change.
- **T7 / T8 (E3-2 and E2-1).** Delete T8. Turn T7 into one line, "TP-3 landing pad foam", `unverified`. Buy it only after a crush test of the free candidates, and only with a stated 25 % / 50 % compression curve.

**For the person who fixes these:** `tools/refresh.py:106` lists `a_build_steps.py` as an input of the 45 minute build-sequence gate. Any text edit there marks that gate stale. Make all step edits first, then run the gate once.

## 2. Verdict table

### E3 (CAD, drawings, build guide, BOM)

| id | verdict | what I checked | correction or caveat |
|---|---|---|---|
| E3-1 | CORRECTED | `A/REQUIREMENTS-A.md:12`; `A/proofs/gen_params_a.py:129`; note in `A/params-A.json` | Unmeasured: true. `params-A.json` is generated, so the numbers go into `gen_params_a.py:129` |
| E3-2 | CORRECTED | Searched `BOM-A.csv` and the step file for each item; `V4/budget.txt` | Missing items: true. The margin before them is 8.10. Signal wire costs about $3.40, not a large part of $15 |
| E3-3 | CORRECTED | My own nest: `V4/nest_draw.txt`, `V4/nest_v4.png` | All 19 parts fit with a 1.6 mm gap and 2.0 mm edge. Five 60 x 30 mm coupons did not fit as well (`V4/nest_coup.txt`) |
| E3-4 | CORRECTED | `A/cad/a_build_steps.py:188-192`; `A/cad/amodel/wing.py`; drawing CGE-001 | True, but more strings are wrong than listed: box, block length, collar, mass |
| E3-5 | CONFIRMED | `A/make_build_guide_a.py:171` types 900; CAD `B` = 950 mm | Fix is right |
| E3-6 | CORRECTED | `a_build_steps.py:452-465`; `V4/lead.txt` | Conflict true. The proposed 112 mm strip does not fit. See section 3 |
| E3-7 | CONFIRMED | `A/drawings/make_drawings_a.py:95` takes `max(r)`; bore radius 8.0 + mouth 0.5 mm | The bore is 16.00. Fix the label, not the part |
| E3-8 | CORRECTED | Step A1 text; `V4/tape.txt` | Order conflict true. Tape under the glass is 21.5 g. Removing it moves the CG **forward** by 0.75 to 1.2 mm |
| E3-9 | CONFIRMED | `A/cad/out/EXPOSED-WIRING.md`: route 350.3 mm, lead 240 mm | Also change "about 75 mm" (`a_build_steps.py:603`) and "about 74 mm short" (`:767`) to 110 mm. TBS plug type: look at the part |
| E3-10 | CORRECTED | components101.com XT60 page (2026-12-22): the female side is "normally connected to the battery terminals" | Both CAD halves are the same 15 mm block at 4.5 g, so there is no geometry or mass change |
| E3-11 | CORRECTED | `A/cad/a_assembly_plan.py`; `a_build_steps.py:313`, `:851`, `:863` | True. A text change is enough; the step need not move |
| E3-12 | CONFIRMED | `A/cad/parts_links_a.py:83`; `A/cad/out/parts-a.csv:47-48` | The entry to delete is on `:38` |
| E3-13 | CORRECTED | Drawings FIN-003 and FIN-005-R opened; `A/cad/step/parts/step_check.csv` (2026-12-21) | Nine parts are not closed, not thirteen. The four motor cups are now closed solids. Drawing faults confirmed |
| E3-14 | CONFIRMED | `A/TEST-PLAN-O4B.md:284`; R09 quantity 0 | Also remove the 14x12 fallback in `a_build_steps.py:417`. Keep the lever-rig text: TP-13 uses it |
| E3-15 | CONFIRMED | `A/bom_a.py:7`, `:15`; RMRC shipping page (2026-12-22) | RMRC goods are 765.35 today, so free shipping needs a rate under $38.27 |
| E3-16 | CORRECTED | All 58 rows of `BOM-A.csv` | 14 lines link to a page that is not the product (6 search, 5 category, 2 price lists, W05). V06 has no link |
| E3-17 | CONFIRMED | `wing.py:187` 6 x 0.5 mm; BOM T5 3 x 1 mm | Same area. A redraw needs the gates |
| E3-18 | CONFIRMED | `A/MANUFACTURING-STRATEGY.md:11`, `:15`, `:17`, `:79`, `:106`, `:112` | Also `:41`, `:55`, `:114`, `:117`. Use the values in section 4, not 1,983.71 |
| E3-19 | CONFIRMED | `COV_T` 0.4 mm; guide print list 0.6 mm | Fix is right |
| E3-20 | CORRECTED | Step order: B0a cuts the struts before A3 | "Use the full tube first" does not work in the plan order. Use a wood dowel of 600 mm or more |
| E3-21 | CORRECTED | `V4/masses.txt` | True. The right weights are in section 3; the spar rows are wrong too |
| E3-22 | CONFIRMED | `a_build_steps.py:602`, `:851` | Fix is right |
| E3-23 | CONFIRMED | `V4/lengths.txt`: R02 uses 889 of 1,000 mm | Fix is right |
| E3-24 | CONFIRMED | `tools/refresh.py:120`; E3's re-run output shows 0.207 m | Fix is right |
| E3-25 | CONFIRMED | `A/cad/step/README.md:1-19` | Also correct its "13 parts" to 9 (see E3-13) |
| E3-26 | CONFIRMED | No reply from Jacobs in the files I read | Add to the email: does Jacobs supply tape, solder, gloves and IPA? |
| E3-27 | CONFIRMED | RMRC page (2026-12-22): 10x8 tube $11.44, In Stock | Worth $13.49. Check modulus and real diameters first |

### Seller pages

| id | verdict | what I checked (pages opened 2026-12-22) | correction or caveat |
|---|---|---|---|
| V03 | CONFIRMED | RMRC page: 134.17, In Stock, 4 left | +5.16 |
| W02 | CONFIRMED | RMRC page: 68.33, In Stock | +4.99. Output connector not stated |
| R15 | CORRECTED | Seller page: EUR 45.58, closed to 03/01/2027, no stock text | 48.73 at the scout's rate of 1.0690 (rate not re-read). R15 is also in the crash reserve, so the fall is worth **+3.00**, not +1.50 |
| Totals | CONFIRMED | `V4/budget.txt`, `V4/order1.txt` | 5.10 is right for V03 and W02 alone; it is 8.10 with R15. Order 1 = 937.70 is right |
| V01 | CONFIRMED | Charcoal Pocket 76.99, Backorder, January 2027 | Crush Blue (BR0157.0091-BLU) 76.99, In Stock: a right swap |
| V04 | CONFIRMED | 19.76, Backorder, January 2027 | Connector not stated |
| V06 | CONFIRMED | 14.99, BackOrder in the page data | An in-stock radio still waits for cells |
| W03 | CONFIRMED | 7.61, Backorder, December 2026 | |
| P01 | CONFIRMED | 22.99, In Stock; X mount, screws and prop adapter included | Update the old backorder note |
| R12 | CONFIRMED | 10.99, Back Order, no date, $2.99 flat | Losi 40,000 cSt 14.99, In stock (absolutehobbyz.com); shipping and bottle size not stated |
| R07 | CONFIRMED | Thin CA 8.49, BackOrder in the page data | Gap CA not re-opened |
| W08, W11 | CONFIRMED | W08 1.99, 4 left. W11 red 4.29, 8 left | Order early |
| RMRC rules | CONFIRMED | Shipping page: orders with backordered items are held whole; free only when the rate is under 5 % of the order | Needs the box or code at checkout |
| Other RMRC prices | CONFIRMED | P02 9.40, P04 46.11, V02 23.53, V05 59.99, M01 13.99, G01 35.31, W05 6.49, W10 12.99, R16 14.50 | All In Stock |
| R16 option | CONFIRMED | 11.44, In Stock | Same as E3-27 |
| R05 | CORRECTED | RMRC screws page: M3 cap head 14 mm, 10 for $0.75, closeout | The scout found no M3x14 at RMRC. There is one. Read parts add to 9.45 plus tape |
| R11 | CORRECTED | RotoMetals: 1/16 in, 1 x 1 ft, 19.00, in stock | 1/16 in is too thick. Three layers of 1/64 in ($11.99, scout's read) work. See E3-6 |
| W09, R13, G02 | CONFIRMED | DoonX 24.01 and 27.19; SparkFun cell 12.95; O-ring store $0.130, minimum 50 | The O-ring store says "Shipping from $14.95". The scout left that out |
| W01 | NOT CHECKABLE | RaceDayQuads returned HTTP 429 to me, twice | The conductor's browser read stands: 54.99, **Sold Out**. Needs a person with a browser |
| W04, W07 | NOT CHECKABLE | W07 page shows 51,133 ft in stock but no price to my tool; W04 not opened | The conductor's browser reads stand: 13.99 and 0.31 |
| T1, T11, S1 | NOT CHECKABLE | Zoro blocks our tools (403 in the scout's and conductor's reads) | Needs a person |
| Ten Amazon lines | NOT CHECKABLE | Amazon blocks our tools (503 in the scout's reads) | Needs a person |
| S2 $7.38 or $5.37 | NOT CHECKABLE | My search found no SkyGeek listing | See section 4 |

### S1 (simulations, `A/mechanism/out/T293_report.md`)

| id | verdict | what I checked | correction or caveat |
|---|---|---|---|
| S1-1 | CORRECTED | Peaks re-read from the run files (`V4/trans_alt.txt`); "Max Alt fence breached" found in the three flight logs | Peaks right. The pass line "r +5 %" uses the wrong centre. See section 3 |
| S1-2 | CORRECTED | `A/structures/foam_103.py:18`, `structures_a.py:123`, `:150` | Retiring the claim is right. "At today's load it fails" is not: at 11.70 N per motor the margin is about +0.08 |
| S1-3 | CORRECTED | Re-ran the model with the CAD mass (`V4/flutter_gjy.txt`, `flutter_gjy_span.txt`) | Numbers right. Use the stiffness of each span zone, not one value |
| S1-4 | CORRECTED | `V4/cg_growth.txt`; `TEST-PLAN-O4B.md:362`, `:366` | Numbers right. Merge with E1-5; the forward case is missing |
| S1-5 | CONFIRMED | Read `gm_inertia_t293.txt` and its script: 2.062 | Not re-run; 8 of 432 tasks. The real margin may be lower still, about 2.03 EST: see section 3 |
| S1-6 | CONFIRMED | Run file: side speed 0.63 m/s; `land_t293.txt`: 20.95 mm at 0.65 m/s | Fix is right |
| S1-7 | CONFIRMED | Calculation: 5.16 N m on a 16x14 tube x 1.725 = 26.7 MPa | Fix is right |
| S1-8 | CONFIRMED | `tools/refresh.py:183` | Fix is right |
| S1-9 | CORRECTED | `A/A.param:328-329`; run-outs re-computed; ArduPilot fence source | The breach is at 240 m, not 230 m. The shortfall is 2.4 m |

## 3. Corrections in full

**E3-1.** Put the measured trunk in `A/proofs/gen_params_a.py:129` (`box_limit_m`), then run the generator. An edit to `params-A.json` is overwritten. Pass: the note names the car and the date.

**E3-2.** Start from 8.10. Split the $15 line:
- Signal wire: $3.37 from RMRC (three-wire servo extensions and 1 m of 22 AWG servo wire, read 2026-12-22). One of these items had 1 left.
- R05: 10.00 -> 20.00 EST. Read parts: 20 M3x14 screws 1.50, nuts 4.47, small epoxy 1.99, M2x8 1.49 = 9.45. Hinge tape is about 7.00 more, and the DuBro tape is unavailable.
- Consumables (solder, VHB tape, peel ply, gloves, IPA, syringe, 1.90 mm drill, servo tester, dowel): one line at $15 EST, only for what the team or Jacobs cannot supply.
- R13: O-rings only. Drop the 0.5 mm cord (D-271).
- Pass: `bom_a.py` margin at or above 0, and every item has a line or a named owner.

**E3-3.** One T2 sheet is enough for the aircraft. Start the DXF from `V4/nest_v4_layout_mm.json`. Its gap is 1.6 mm, so confirm that the waterjet kerf is 1.5 mm or less. For TP-13, drop the five "as drawn" specimens: the plan itself expects them to fail (RF 0.90). Make the five wrapped ones from another 0.5 mm laminate, or buy a second sheet ($17.62 with tax). My nest ignores weave direction.

**E3-4 (same as E2-4).** Text only. CAD values: arm bore 10, doubler bore 12 over s 11..32, 14 mm across flats, block 37.5 mm, collar to x -33, box 58.5 x 107.8 x 47.7 mm, mass 43.3 g.

| file:line | now | change to |
|---|---|---|
| `A/cad/a_build_steps.py:188` | 12 mm (14 mm over s 11..32); 16 mm across flats; about 61.5 g | 10 mm (12 mm over s 11..32); 14 mm; 43.3 g |
| `:190` | 59.5 x 107.8 x 49.3 mm; 0.89 mm over the hub | 58.5 x 107.8 x 47.7 mm; 2.49 mm |
| `:191` | 16 mm across flats; 38.5 x 20 x 20; collar to x -24 | 14 mm; 37.5 x 20 x 20; x -33 |
| `:192` | tube bores 12.0; counterbore 14.0 | drawn 10.0; drawn 12.0. Keep the 16.0 bridge bore |
| `A/cad/amodel/wing.py:756` | 12 mm; 14 mm | 10 mm; 12 mm |
| `wing.py:1049`, `:1407` | 16 mm across flats; 38.5 | 14 mm; 37.5 |
| `wing.py:1469` | 14 mm over s 11..24 | 12 mm over s 11..32 |
| `A/cad/parts_links_a.py:38`, BOM T1 note, ORDER-1 | 59.5 x 107.8 x 49.3 | 58.5 x 107.8 x 47.7 |

- Final ream size: measured tube OD + 0.2 mm, set by coupon TP-4 / C-5. At 12.2 mm the wall at the flats is 0.9 mm against 1.0 mm (D-220). That needs a decision.
- Pass: no "16 mm across", "38.5 x 20", "59.5 x 107" or 12.0 mm arm bore in the guide or drawing.

**E3-6 (same as E2-6).** The flutter case is 10.0 g of lead 20 mm ahead of the hinge, 10.5 g with tabs. Keep that. Rule: 106 mm long, width = 8.32 mm2 / sheet thickness, never over 10 mm.

| sheet | strip, mm | mass | cap clearance (0.5 mm needed) |
|---|---|---|---|
| 1.3 mm (no seller found) | 6.4 x 1.3 x 106 | 10.00 g | 0.548: passes |
| three layers of 1/64 in, 1.19 mm | 7.0 x 1.19 x 106 | 10.01 g | 0.582: passes |
| 1/16 in, 1.59 mm | 5.3 x 1.59 x 106 | 10.11 g | 0.414: **fails** |
| 1.3 mm, 10 mm wide (guide text now) | 10 x 1.3 x 106 | 15.63 g | 0.29: **fails** |

- `a_build_steps.py:452`, `:455`: name the sheet actually bought. `:453`, `:458`, `:465`: strip size from the table, 10.0 +- 0.3 g. `:463`: 16.1 -> 10.5 g.
- CAD: set `BAL_L` and `BAL_T` (`wing.py:430`) to the strip bought. The 6.4 mm strip makes the tabs 1.8 mm longer and moves the stop bosses. Do it together with E2-2, then run the CAD, sequence and exported-model gates once.
- Pass: strip on the scale 10.0 +- 0.3 g; clearance 0.5 mm or more in the collision report.

**E3-8.** Glass on bare sanded foam for |y| <= 400 mm; tape only on the tips, after the cure. Tape is 25.5 g in total: 21.5 g under the glass, 4.0 g at the tips. The CAD mass of `WNG-001` (105.7 g) is foam and tape; glue has no mass of its own, so weigh the glue on the first core. Expected effect: basic mass 1,714.2 -> 1,692.7 g, predicted mass about -24.8 g, flying CG 27.53 -> 26.8 or 26.3 mm. The forward limit is about 26 mm EST. Before accepting it, re-run `cad_mass`, the CG and stability claims, and the pitch-use flight case.

**E3-10 (same as E4-11).** Sockets on the packs, pins on the aircraft tail and the charge lead. When the packs arrive, copy the half already on them. Three of each half is enough. Change the words in `A/cad/amodel/electrical.py` (`:3`, `:601`, `:615`, `:973`, `:979`, `:1022`, `:1118-1124`, `:1134`, `:1189`, `:1749`, `:1802-1804`), in steps E4p, E4a, E4 and E7, and in the BOM W01 and W10 notes.

**E3-11.** Keep B1b where it is. Change its text to: "dry-fit, mark the direction, take off and bag; final fit with threadlocker after the first power-up and motor-direction check". Add the final fit to E7. Pass: no powered step with props fitted before that check.

**E3-13.** Not closed: CGE-006, MEC-003-L/R, WNG-008-LU/RU, FIN-005-L/R, PRP-004-UL, WNG-012. The cups are closed and equal in volume in the STEP files (11,782 mm3). Make CGE-006 a true solid first, because it is machined. FIN-003 calls out 16.00 mm for a 16.2 mm bore. FIN-005 calls out two 110 mm boxes that would cut away the bulkhead top and bottom.

**E3-16.** Same list as E3, plus W05. Rule for `bom_a.py`: no `verified` line without a product link.

**E3-20.** `a_build_steps.py:117`: name a wood dowel, 3/8 in or 8 mm, 600 mm or longer. Buy it under the consumables line.

**E3-21.** Weights from the part table: hub 43.3, cup 14.96, clamp 6.34, tray 13.3, centre node 36.3 (replaces "saddle"), plug 1.42, spar with five plugs 59.6 g. At `a_build_steps.py:336` the cups are 59.8 and the sum 239.0 g, not 225.4. Lines to change: `:114`, `:119`, `:131`, `:143`, `:149`, `:153`, `:165`, `:296`, `:336`. BOM R14 note: pins 12.5 to 13 and 37.5 mm.

**R15.** `unit_usd` 50.09 -> 48.73. Shipping of $25 stays EST until the seller quotes after 2027-01-04.

**R05, R11.** See E3-2 and E3-6. R11: 10.00 -> 12.00, plus shipping, if bought from RotoMetals.

**S1-1.** The proof counts the window from 1.33 W upward. For +-5 % the top is r 1.470 and the centre 1.400, not 1.356.
- The four fence-on runs lie on a line: peak = 85.9 r - 10.8 (`V4/window_fence.txt`). At r 1.470 the peak is 115.5 m EST from a 51 m start.
- Fix: start at **35 m**. The peak at r 1.470 is then about 99.5 m (EST, same climb assumed). S1's "35-40 m" is good only at its 35 m end.
- Pass: runs at r 1.36, 1.40 and 1.47 from 35 m, with the scheduled spin cap and the fence on: peak <= 100 m, no fence event, pitch use <= 0.60. Do the back-transition too; it peaked at 104.4 m.
- Do not raise the fence to 118 m: that leaves 3.9 m to the 400 ft limit (121.9 m).
- Owner: Dillon (transition height). It also changes the hover budget (`gen_params_a.py:186`) and the flight card. Judge the recovery height first.

**S1-2.** Retire `CL-A-FOAM-SPAR-BOND` (`A/proofs/claims_a2_struct.py:122`) and `foam_ms_spar_bond` (`gen_params_a.py:270`). Reason: not a load path since D-226 (the spar is a slip fit in the 12.3 mm centre-node bore). Do not write "fails": 3.77 N m uses an old 13.08 N per motor (`structures_a.py:123`). At 11.70 N the moment is 3.34 N m and the stress 79.6 kPa against 86. Change servo stall to 0.51 (`:273`) and cap peel to 0.19 (`:274`).

**S1-3.** Take masses from the CAD (263.4 g) and stiffness per zone from `A/mechanism/out/T084_data/cell_props.txt`: 39.56, 109.36 and 4.65 N m2. Flutter speed in m/s at the lower bound, against 28.8 needed:

| case | spar and tape only | one value, 39.56 | per zone |
|---|---|---|---|
| fin on | 39.3 | 59.6 | 91.2 |
| fins off | 25.9 | 97.5 | over 100 |
| damper half filled | 29.0 | 38.0 | 46.5 |

The skin stiffness is calculated, not measured, so keep the twist test.

**S1-4 (merge with E1-5).** The CG depends on where the extra mass lands. Values are pack forward / pack at the aft stop, in mm:
- growth by class 29.48 / 33.44 (S1 has 33.74 because it also moves the strap and pad)
- estimated parts only 28.84 / 32.80
- spread evenly 22.96 / 26.92
- wing, fins and feet only 40.18 / 44.14: the pack cannot correct this

In the first case, a pack about 6 mm aft of its forward stop gives 30.35 mm. Use V1's rule: limit where added mass may sit, then weigh. Change "every flight at the aft stop" to "at the position that gives 26 to 30.35 mm" in `TEST-PLAN-O4B.md:362`, `:364`, `:366` and `a_build_steps.py:863`, `:867`.

**S1-5.** 2.062 includes the pack position but not the grown mass. S1 also ran 42 tasks with every FE mass x 1.1543, at the old roll gains: pitch fell from 2.127 to 2.094, or 1.55 % (`T293_report.md` section 4). Both effects together give 2.140 x 0.9636 x 0.9845 = **about 2.03 EST** against 2.0. So treat the 5 % lower pitch rate gains as part of the fix, not as an option. By the same estimate roll stays at about 2.11. S1's combined run was still going at my last read; use its result in place of my estimate. Pass: 2.0 or more on all axes with both effects in, and pitch use <= 0.60 after the gain change.

**S1-9.** ArduPilot records a breach at the radius itself; the margin gives only a warning (AC_Fence.cpp, master branch, opened 2026-12-22; the 4.6 branch address returned 404). `A.param` sets the radius to 240 m, so the limit stays **240 m**.
- `gen_params_a.py:190` `runout_m` 94 -> 110.2. `:191` `fence_m` 250 -> 240. `:126` keep 240 and correct its note. Same words in `REQUIREMENTS-A.md:71` and `claims_a1_flight.py:301`.
- `:179` `leg_m` 150 -> **120**: bound 227.4 m, 5.2 % margin. A 140 m leg also passes, at 237.4 m (1.1 %).
- The cruise-time claim uses a separate 300 m reference lap (`leg_ref_m`), so it does not change. The extra power in turns is not in the model.
- Pass: `CL-A-FENCE` <= 240 m, and `run_all` with 0 failing. Owner: Dillon (leg length).

## 4. Budget table

Method: the repo's own `bom_a.py` functions, called from `V4/budget.py`. Tax 10.25 % on goods, shipping by group, FAA $5, crash reserve.

| state | goods | shipping | spend | reserve | total | margin |
|---|---|---|---|---|---|---|
| Committed BOM | 1,409.00 | 76.82 | 1,635.24 | 348.47 | 1,983.71 | 16.29 |
| + V03, W02 | 1,419.15 | 76.82 | 1,646.43 | 348.47 | 1,994.90 | 5.10 |
| **+ R15: today** | 1,417.79 | 76.82 | 1,644.93 | 346.97 | **1,991.90** | **8.10** |

**Check of "5.10 + 27.22 - 11.03 - 16.54 = 4.75":** the sum is right. From today's 8.10 the same changes give 7.76 (`bom_a.py` functions). Neither figure includes RMRC shipping.

**Not yet in the total** (change in margin, with tax; EST unless read)

| item | low | high |
|---|---|---|
| R05 screws, nuts, epoxy, tape | -7.11 | -22.05 |
| Signal wire | -3.72 | -11.03 |
| Shop consumables | 0 (team or Jacobs has them) | -49.61 |
| W06 threadlocker | +2.22 (scout read 3.99) | 0 |
| W09 silicone sheet | 0 (offcut) | -14.33 |
| R13 O-rings | 0 (local) | -29.83 |
| R11 lead | 0 (local) | -19.92 |
| G02 cell, scale, caliper, IR thermometer | 0 (Amazon price holds) | -52.78 |
| S2 sealant | 0 (5.37) | -2.22 (7.38) |
| RMRC shipping | 0 (free) | -30.00 (two paid orders) |
| R15 shipping | 0 (25.00 holds) | -35.00; duty "—" |
| R12 other brand | 0 (wait) | -9.42 |
| **Sum, then margin** | -8.61, **-0.51** | -276.20, **-268.10** |

My middle case (R05 $20, wire, $15 of consumables, one paid RMRC order) gives **-38.18** EST.

**Possible removals** (added in order; the last three columns are the resulting margin)

| removal | worth | low case | middle case | high case |
|---|---|---|---|---|
| T8 foam | +27.22 | +26.71 | -10.96 | -240.88 |
| T7 foam as well | +26.23 | +52.94 | +15.27 | -214.65 |
| R16 to the $11.44 tube | +13.49 | +66.43 | +28.76 | -201.16 |
| G05 anemometer borrowed | +14.32 | +80.75 | +43.08 | -186.84 |

**Does it fit today?** On paper yes, by $8.10. In practice no: even the low case is $0.51 over. Dropping T8 fixes the low case. The middle case also needs T7 out. These removals cannot fix the high case; then tools must be borrowed and paid shipping avoided.

**Decisions needed (Dillon)**
1. Drop T8 now, and T7 unless the crush test needs it.
2. Say who already has solder, tapes, gloves, scale, caliper and IR thermometer.
3. Read the real RMRC shipping rate at checkout, without paying, for one order and for two.
4. W01 is sold out: wait, or approve another pack.
5. Get the R15 quote after 2027-01-04.

**Hangar and our S2 price.** The hangar has $7.38 (SkyGeek), we have $5.37 (Amazon). Neither was read today. The difference is $2.22 with tax. Keep 5.37, mark it `unverified` until a person reads one page, and use the same source in both places.

Do not count the search snippets: T1 41.99 and T11 28.99 (+6.62), W01 48.99 (+19.85).

## 5. Hand-read list

No tool of mine could confirm price and stock for these today. Open each in a browser before ordering.

| id | BOM price | URL |
|---|---|---|
| W01 (conductor read it: Sold Out; read again) | 54.99 | https://www.racedayquads.com/products/rdq-series-11-1v-4s-2800mah-100c-lipo-battery-xt60 |
| T1 | 43.29 | https://www.zoro.com/zoro-select-flat-al-6061-2-x-2-12-in-1-ft-61f2x25-12/i/G0529051 |
| T11 | 33.69 | https://www.zoro.com/zoro-select-flat-stock-al-6061-1-x-4-in-1-ft-61f1x4-12/i/G0792933 |
| S1 | 10.19 | https://www.zoro.com/e-james-sheet-rubber-14-6-x-6-silicone-30-2830-14p-2830-14p/i/G7934115/ |
| V07 | 23.97 | https://www.amazon.com/SanDisk-Ultra-microSDHC-Memory-Adapter/dp/B08GY9NYRM |
| B03 | 9.99 | https://www.amazon.com/dp/B09K7G51KJ |
| T2 | 15.98 | https://www.amazon.com/cncarbonfiber-200x300mm-Carbon-Laminate-Finish/dp/B07GCXX45Y |
| S2 | 5.37 | https://www.amazon.com/dp/B0002UEPVI |
| R03 | 12.99 | BOM has a search page; candidate https://www.amazon.com/ELEGOO-Filament-Dimensional-Accuracy-Printers/dp/B0D41Y3WWZ |
| G05 | 12.99 | search page; candidate https://us.amazon.com/Mcbazel-Anemometer-Precision-Measuring-Backlight/dp/B0D7Z43M9S |
| T6 | 14.99 | search page; candidate https://www.amazon.com/APT-Ultra-high-Polyethylene-Tape-Protection/dp/B08CGC7221 |
| T9 | 13.99 | search page; candidate https://www.amazon.com/ALMOCN-ATmega328P-Module-Microcontroller-Pre-soldered/dp/B0DZBJY5X1 |
| T7, T8 | 23.79, 24.69 | search page https://www.amazon.com/s?k=EVA+foam+sheet+12x12+1%2F2+inch+high+density ; skip if both are dropped |
| R01 foam, T10 rod | 45.00, 8.00 EST | no link in the BOM; read in a local store |
| G02 | 45.15 EST | no link in the BOM; choose four products first |

The candidates come from the scout's web search and were not opened.

## 6. Missed by the first pass

**M1 (MAJOR). The entry window does not fit under the altitude fence.**
- Evidence: `V4/window_fence.txt`. From a 51 m start the 110 m fence is reached at r 1.406, so the usable window is 1.33 to 1.406, or +-2.8 %. A-P3 asks for +-5 %, and `CL-A-WINDOW-PRED` reports 9.4 % (`A/proofs/out/CHAIN.md:1337`). Run `D286_Z5_lua` already peaked at 108.2 m, 1.8 m under the fence.
- Cause: the window claims test thrust only. `A/sitl/run_fwd.py:97-100` also still uses the old 0.90 cap, so its runs aim at r 1.356.
- Fix: S1-1 in section 3. Add peak altitude to the A-P3 pass line. Owner: Dillon, then DBF-Combined source.

**M2 (MAJOR). A fence breach during the transition makes the transition worse.**
- Evidence: at r 1.51 pitch use is 0.44 with the fence off and 0.84 with it on. At r 1.42 with it on, it is 0.76. The limit is 0.60 (`V4/trans_alt.txt`).
- Cause: probably the switch to RTL in the middle of the pitch-over. I did not trace the control output.
- Fix: keep the peak away from the fence (S1-1) and add "no fence event" to the pass line. Owner: DBF-Combined source.

**M3 (MAJOR). No second source is named for the sold-out flight packs (W01).**
- Evidence: conductor's read, "Sold Out", no restock date. The pack sets mass, CG, tray size and cruise time.
- Leads from search results only: the same RDQ pack at GetFPV (403 to my tool), and a GNB 2800 mAh 4S 100C pack at rcdrone.top for $52.50.
- Fix: read both pages by hand. Proposed limits (mine): 270 g +- 10 g, no larger than 107 x 33 x 46 mm, XT60. Owner: Dillon.

**M4 (MINOR). A price change on some lines counts more than once.** The crash reserve in `bom_a.py:25-29` repeats all tubes, W01, P01 and M01. $1 more on R15 costs $2.21 of margin; $1 more per W01 pack costs $3.31. No fix needed. Use it when judging quotes. Owner: DBF-Combined source.

**M5 (MINOR). The guide's cut list still says "R14, price not found".** Evidence: `A/make_build_guide_a.py:175`, `A/BUILD-GUIDE-A.md:64`. The price is $2.30. Fix: delete the words. E3-12 lists only the copy in the CAD map. Owner: DBF-Combined source.

**M6 (MINOR). `structures_a.py` still uses 13.08 N per motor at the spin cap.** Evidence: `:123`, used at `:125`, `:278`, `:298`. Today's value is 11.70 N. The old number is on the safe side, so its margins read low. Fix: read the thrust from `prop_a.py`, re-run, compare. Owner: DBF-Combined source.

## 7. Not covered

- I ran no flight simulation, FE sweep or CAD gate.
- S1-5, S1-6 and S1-8 were checked by reading outputs and scripts, not by re-running.
- `T293_report.md` was last read at 19:30 on 2026-12-22. One run was still open there (`COMBO_STATUS`: gain margin with grown mass, new roll gains and the pack at the aft stop). Its result is not covered.
- Not re-opened: the euro rate, Wicks, US Composites, HobbyETC, Harbor Freight, ServoCity, National Balsa, and RMRC pages for R02, R08, R10, R14, T5 and M02. Those rest on the scouts' reads.
- The ArduPilot fence check used the master branch, not the version the aircraft will fly.
- E3-17: I checked the cove strip only, not every estimated size.
- `plans/agent-log.jsonl` does not exist in this repo, so agent process was not scored.
- My files are this report and `V4/`. I changed no tracked file.
