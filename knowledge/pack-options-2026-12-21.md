# 4S 3.0 to 3.3 Ah flight-pack options, 2026-12-21 (T-269)

> Superseded in part, 2026-12-21 (T-276): the cruise figures below are at the D-286 state (hover 161.7 s), before D-288 (hover 141.7 s; baseline now 231.6 s), so each is about 28 s lower than today's. Candidate 1's price currency is not stated on the page (a New Zealand shop), so its cost verdict (overrun of the margin) is unconfirmed. The BOM margin is $16.29 (T-270), not $17.06. Fit, mass and stall conclusions are unchanged.

Scout file, same fallback layout as knowledge/pack-upsize-2026-12-02.md (T-116) and knowledge/cruise-margin-options-2026-12-21.md (no TEMPLATE file exists). Date read for every URL: 2026-12-21. No option is picked; the conductor decides. "—" = the page does not state it. "not read" = the page blocked (403 / 429) or was not opened. Scripts: the pack_calc script (cruise, stall) was written in a scratchpad and was not kept, so the cruise and stall columns cannot be regenerated from the repository as they stand (it called `endurance()` as `tools/cruise_options_a.py` does; stall column checked by hand in review R6) and the margin run described under Budget. No design file, BOM, params or CAD was edited.

## Question
Which real, in-production 4S (14.8 V nominal) standard LiPo packs of 3.0 to 3.3 Ah could replace the W01 flight pack (RDQ 2800 mAh 100C, 270 g, 107 x 33 x 46 mm), and what does each cost us in space, current, money, CG, cruise time and stall margin?

Short answer for the record: only one of the eight packs read has a body short enough for the tray (GNB 3000 "Short", 107 mm), and its only page read is out of stock at a New Zealand shop. The other seven are 135 to 138 mm long bricks; three of those seven are discontinued, one is on backorder. Prior art: T-116 (2026-12-02) reached the same set from the same pages.

## Constraints from our files
| Item | Value | Source |
|---|---|---|
| Current pack | RDQ 4S 2800 mAh 100C, 270 g, 107 x 33 x 46 mm, XT60 re-terminated to XT90 by us, $54.99, qty 2, ship_group RDQ | redesign/qp/A/BOM-A.csv:5 (W01); redesign/qp/A/cad/amodel/electrical.py:601 (PACK_L, PACK_W, PACK_H = 0.107, 0.033, 0.046) |
| Pack orientation | 107 along y (span), 33 along x (chord), 46 up (z) | electrical.py:601 comment; fit_check.py:30 (`P = ...PACK_X, -PACK_L/2, PACK_Z0`) |
| Length limit (y) | tray end wall inner face |y| = 54.0 mm, pack half length 53.5: 0.50 mm each end, so 108.0 mm wall to wall = +1.0 mm over 107. Beyond the wall (tray plate is 76 x 112 mm; what lies outboard of |y| 56) not read in the files above | common.py:56 (TRAY_YI = 0.0540, TRAY_YO = 0.0560); fit_check output `tray inner wall |y| 54.0, pack half length 53.5: gap 0.50 mm` (run 2026-12-21, scratchpad t269\fit_now.txt); BUILD-GUIDE-A.md:1250 (76 x 112 mm plate) |
| Width limit (x) | pack front stop x = -53.5 (TRIM_FWD = 0, 0.6 mm from hub conduits, so no room forward); pack x -53.5..-20.5; 29 mm aft trim travel (TRIM = 0.029) keeps pack aft face at +8.5 mm; cover AVN-008 starts x = 22.5: gap 14.0 mm. So up to +14 mm more width (33 -> 47) with the 29 mm trim kept, before the pack touches the cover; the tray plate end (TRAY_X1 = PACK_X[1] + TRIM + 2.7 mm) and the two strap loops would have to be re-cut and re-drawn | common.py:52, 54, 55, 59; fit_check output `cover AVN-008 bbox x0 (mm): 22.5 pack aft face at +trim: 8.5 gap 14.0` |
| Height limit (z) | pack top z = 55.0 (floor 9.0 + 46); strap top run inner face z = 58.0 (3 mm over the pack top, reserved for the balance lead); PWR-001 incl. connectors top z 62.2. The stored script flags WNG-011 / WNG-014 bounding-box overlaps (3.38 mm in z) at the aft trim end for the CURRENT pack; those are bounding boxes of a shell with openings, so they do not prove a clash, but they show the height headroom above 46 mm is not demonstrated. Taller than 46 mm: unknown, not tested | common.py PACK_Z0 (electrical.py:603), electrical.py:621; fit_check output (2026-12-21 run; the script prints the label `trim +10 (aft)` but applies TRIM = 29 mm, an old label) |
| Stale script note | fit_check.py (T-077) was run read-only as it is; its printed ALT B (46 along x) line is an old layout and not used here | fit_check.py:46-52 |
| Tray / strap parts | CGE-008 tray (PETG, plate x -57..+19.2, lips at the trim ends), PWR-002 two outboard straps (|y| 35, closed loops round plate + pack, x-z plane), PWR-003 silicone pad 100 x 30 x 1.0 | BUILD-GUIDE-A.md:1250, 2477; electrical.py:619-621 |
| Strap length | inner loop perimeter 236 mm (current CAD) vs BOM W08 strap 300 mm (20 x 300 mm, 5.5 g, 2 pcs) | fit_check output; BOM-A.csv:12 (W08) |
| Battery current need | Q_M_BAT_CURR_MAX 72 A (the duty at which four motors reach it set Q_M_SPIN_MAX; now 0.94); connector XT90 (90 A = 1.25 x 72 A) | REQUIREMENTS-A.md:54 (A-P16 row); params-A.json:570 note; BOM-A.csv:5 note ("A-P16 needs >= 1.25 x 72 A = 90 A burst") |
| Hover / cruise current (model) | hover 314.6 W = 21.3 A at 14.8 V; cruise 222.7 W = 15.0 A (scout arithmetic from `endurance()` outputs, EST) | pack_calc output (script not kept) |
| Pack resistance in the models | 30 mohm EST (not a pack datasheet value); none of the pages read states a resistance | params-A.json:537 |
| Current pack rating | 100C x 2.8 Ah = 280 A (BOM calls it 100C) | BOM-A.csv:5 |
| Budget | margin $17.06 of $2,000 (total 1,982.94 = spend 1,634.47 + crash reserve 348.47) | CLAUDE.md; reproduced by loading `redesign/qp/A/bom_a.py` read-only (`totals()`: goods 1408.30, tax 144.35, ship 76.82) |
| Tax / shipping rule | tax 10.25 % on goods, not on shipping (`TAX = 0.1025`); shipping per distinct ship_group from the `SHIP` table (RDQ 10.71, RMRC 0.0, Amazon 0.0 in the table; RDQ's only BOM line is W01, so the 10.71 disappears if W01 leaves RDQ). The crash reserve also holds ONE W01 at the same unit price x 1.1025 plus 3 fixed shipments (`reserve()`), so a price change moves the margin by 3 x delta x 1.1025 (two packs in spend, one in reserve) | bom_a.py:14, 15, 24, 29, 31 |
| CG | the pack is the trim mass ("fly only with the pack at the 29 mm aft stop", forward flying limit about 26 mm EST); a heavier pack moves the CG; FLAG ONLY, not computed | CLAUDE.md; common.py:54-55 |
| Cruise need and sensitivity | need 201.6 s; +0.9 % at nominal, fails at mass +1 %; about 0.1723 s per mAh and -0.267 s per gram | knowledge/cruise-margin-options-2026-12-21.md |
| Stall claim | CL-A-STALL-PRED 1.3 Vs = 17.94987 m/s vs 18 at m = 1.978814 kg (Vs ~ sqrt(m)); the added mass alone that reaches 18.00 is +11.06 g (+0.56 %) | proofs/out/graph.json (CALC-A-STALL-PRED, CL-A-STALL-PRED); scout arithmetic |
| Mass flying limit | 2.163 kg with the script (CL-A-WINDOW-MASS); mass is not a gate | CLAUDE.md |

## Candidates (only values the page states)
Mass and size as the page gives them. "Source" is the page opened. C ratings are as stated; amps are capacity x C (scout arithmetic).

| # | Product (exact name on page) | Source URL (read 2026-12-21) | Price | Stock | Capacity | C cont. / burst | Mass | L x W x H (mm) | Discharge conn. | Balance conn. |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GNB Battery 14.8V 100C 3000mAh 4S (Short) | https://www.kiwiquads.co.nz/product/gnb-battery-14-8v-100c-3000mah-4s/comment-page-1 | $84.99 (no currency shown; NZ shop) | Out of stock | 3000 mAh | 100C / 200C | 281 g | 107 x 34 x 39 (page: "34*39*107mm", H and W not labelled) | XT60 | — |
| 2 | GNB Battery 14.8V 3000mAh 100C 4S (Long) | https://www.kiwiquads.co.nz/product/gnb-battery-14-8v-3000mah-100c-4s-long/ | $84.99 (no currency shown) | Out of stock | 3000 mAh | 100C / 200C | 285 g | 136 x 44 x 22 (page: "22 x 44 x 136 mm") | XT60 | — |
| 3 | RMRC Orange Series - 3300mAh 4S 35C Lipo - XT60 (48.8Wh) | https://www.readymaderc.com/products/details/rmrc-orange-series-3300mah-4s-35c-lipo-xt60-48-8wh | $29.99 (reduced from $44.99) | Discontinued (notify-me) | 3300 mAh | 35C / — | 343.5 g incl. wires and connector | 135 x 43.8 x 27.3 | XT60 | JST-XH charge plug (balance type not named) |
| 4 | Tattu 3200mAh 45C 4S1P Lipo with XT60 | https://www.readymaderc.com/products/details/tattu-3200mah-45c-4s-xt60 | $57.68 | Discontinued | 3200 mAh | 45C / 90C | 361 g (net, +-20 g) | 136 x 44 x 29 | XT60 | JST-XHR charge plug |
| 5 | Gens ace 3300mAh 4S 45C 14.8V G-tech Lipo Battery Pack with EC3 | https://www.readymaderc.com/products/details/86401-gens-ace-3300mah-4s-45c-14-8v-g-tech-lipo-battery-pack-with-ec3 | $62.99 | Backorder, "Availability Date: January 2027" (page: automatic estimate, may not be accurate) | 3300 mAh | 45C / 90C | 333 g (+-20 g) | 138 x 42 x 27 | EC3 | G-tech-5P (JST-XHR with ID chip) |
| 6 | Gens ace 3300mAh 4S 45C 14.8V Lipo Battery / Deans Plug / Air Classic (genstattu.com, the maker's own store) | https://genstattu.com/gens-ace-3300mah-4s-45c-14-8v-lipo-battery-pack-with-deans-plug/ | $56.69 (was $62.99) | "InStock" in page structured data, no count | 3300 mAh | 45C / 90C | 366 g (+-20 g) | 136 (+-5) x 42 x 31 | Deans | JST-XHR-5P |
| 7 | TATTU 3300mAh 4s 35c Lipo Battery (Lumenier) | https://www.lumenier.com/products/tattu-3300mah-4s-35c-lipo-battery | $67.49 | not stated (page shows "Add to cart") | 3300 mAh | 35C / 70C | 378 g | 136 x 42 x 31 | XT-60 | JST-XH |
| 8 | Spektrum 14.8V 3200mAh 4S 100C Smart LiPo Battery: IC3 (maker page; retailer page for price) | https://www.spektrumrc.com/product/3200mah-4s-148v-smart-g2-lipo-battery-100c-ic3/SPMX32004S100.html ; https://www.smalladdictionsrc.com/spektrum-3200mah-4s-14-8v-smart-lipo-battery-g2-100c-ic3 | maker: none listed; retailer: $79.99 | maker: "not available any longer" (discontinued); retailer: out of stock | 3200 mAh | 100C / — | maker: "300 g to 399 g"; retailer: — | maker: 135 x 42 x 26.5; retailer: 138 L x 46 W x 35 H (the two pages disagree) | IC3 (the only connector listed) | none (balance through the IC3 data wire) |

Standard LiPo: all eight state 14.8 V / 4S; none is LiHV or Li-ion. Li-ion 4S packs (GEPRC VTC6 18650 4S1P 3000 mAh, Lumenier NAV 3000 mAh, CNHL 3200 mAh 3C) appeared in searches; not opened, excluded as not LiPo (30C / 3C class). A LiHV Tattu 3000 mAh 15.2 V 120C appeared on gensace.de (search result only, not opened; LiHV, 15.2 V, would change the voltage in every model).

## Per-candidate consequences (computed)
Baseline for all columns: m = 1.9788 kg, 2.80 Ah, need 201.6 s. Cruise from `endurance()` with the candidate pack_ah and m = 1.9788 + added mass; "both" = mass +3 % and thrust -3 % (derate x 0.97). Stall: 1.3 Vs = 17.94987 x sqrt(m_new / 1.978814). Added mass uses the page mass; where the page gives +-, the +- is not in the numbers.

### Size and current

| # | Added mass vs 270 g | Length vs the 108 mm wall gap | Width / height vs space | Fit | Continuous A (cap x C) | vs 72 A / vs 90 A connector rule | Burst A |
|---|---|---|---|---|---|---|---|
| 1 | +11 g | 107 mm: 1 mm slack | 34 and 39: either as width or as height fits (width up to 47, height 46 modelled) | fits (by the page dimensions; the page does not label W and H) | 300 A | 4.2 x / 3.3 x | 600 A |
| 2 | +15 g | 136 mm: 28 mm over | 44 wide (+11, ok), 22 high | does not fit by 28 mm (tray as drawn; the space beyond |y| 56 not read) | 300 A | 4.2 x / 3.3 x | 600 A |
| 3 | +73.5 g | 135: 27 mm over | 43.8 wide (+10.8), 27.3 high | does not fit by 27 mm | 115.5 A | 1.6 x / 1.28 x | — |
| 4 | +91 g | 136: 28 mm over | 44, 29 | does not fit by 28 mm | 144 A | 2.0 x / 1.6 x | 288 A |
| 5 | +63 g | 138: 30 mm over | 42, 27 | does not fit by 30 mm | 148.5 A | 2.1 x / 1.65 x | 297 A |
| 6 | +96 g | 136 (+-5): 28 mm over | 42, 31 | does not fit by 28 mm | 148.5 A | 2.1 x / 1.65 x | 297 A |
| 7 | +108 g | 136: 28 mm over | 42, 31 | does not fit by 28 mm | 115.5 A | 1.6 x / 1.28 x | 231 A |
| 8 | +30 to +129 g (page range 300 to 399 g; no point value) | 135 or 138: 27 or 30 mm over | 42 / 46, 26.5 / 35 | does not fit by 27 to 30 mm | 320 A | 4.4 x / 3.6 x | — |

Pack internal resistance is not stated on any page read; the 30 mohm EST in our sag claims is not checked against any candidate. Higher-C packs (1, 2, 8) are the more likely to keep it; the 35C packs (3, 7) are the most likely to sag more under the 72 A limit: unknown, not measured. Discharge connectors: all candidates would be re-terminated to XT90 as W01 is (BOM W10); EC3 / Deans / IC3 are not XT60 so the cut-and-solder is the same job, but the page-stated lead gauge is not stated on any of the eight pages read.

### Cost (two packs; margin by `totals()` with only W01 unit price and ship_group changed)
Two columns: shipping group stays a new vendor group at the RDQ-equivalent EST 10.71 (unknown for a new vendor, as T-116 noted), or group RMRC (SHIP table 0.0, only valid for candidates 3, 4, 5).

| # | Price each | 2 packs | vs 2 x $54.99 = $109.98 | Margin left, ship 10.71 (new vendor, EST) | Margin left, RMRC group (0.0) |
|---|---|---|---|---|---|
| 1, 2 | $84.99 (currency not stated; NZ shop; ships from NZ, rate not read) | $169.98 | +$60.00 | -$82.16 | not applicable |
| 3 | $29.99 | $59.98 | -$50.00 | +$99.75 | +$110.46 |
| 4 | $57.68 | $115.36 | +$5.38 | +$8.17 | +$18.88 |
| 5 | $62.99 | $125.98 | +$16.00 | -$9.40 | +$1.31 |
| 6 | $56.69 | $113.38 | +$3.40 | +$11.44 (genstattu.com shipping not read) | not applicable |
| 7 | $67.49 | $134.98 | +$25.00 | -$24.28 (Lumenier shipping not read) | not applicable |
| 8 | $79.99 (retailer; maker lists none) | $159.98 | +$50.00 | -$65.62 | not applicable |

Margins are for the BOM rule as coded (tax 10.25 %, one pack also in the crash reserve), starting from $17.06. Candidate 3 is cheap because it is a discontinued clearance price: not buyable per the page. For 4, 5 the "RMRC" column is the only case where shipping falls; RMRC shipping for a pack was not read (SHIP table says 0.0, the bom_a.py header says RMRC $15.00; the two disagree inside the file). Batteries: lithium packs may not ship by air (a GetFPV / RDQ search snippet said so; page not opened), so a real shipping rate may be higher than the EST.

### Cruise time and stall

| # | Pack | Cruise nominal (s, margin) | mass +3 % | thrust -3 % | both | 1.3 Vs at 1.9788 kg + added mass (limit 18) | Added mass alone over the stall limit? |
|---|---|---|---|---|---|---|---|
| 1 | 3.0 Ah, +11 g | 234.8 (+16.5 %) | 218.6 (+8.4 %) | 224.3 (+11.3 %) | 207.9 (+3.2 %) | 17.9997 | no, but only by 0.0003 m/s: it sits on the limit; the page gives no mass tolerance, and RDQ's own 270 g is +-1 % |
| 2 | 3.0 Ah, +15 g | 233.7 (+15.9 %) | 217.5 (+7.9 %) | 223.1 (+10.7 %) | 206.8 (+2.6 %) | 18.018 | yes (+0.02) |
| 3 | 3.3 Ah, +73.5 g | 268.5 (+33.2 %) | 251.5 (+24.8 %) | 257.8 (+27.9 %) | 240.7 (+19.4 %) | 18.280 | yes (+0.28) |
| 4 | 3.2 Ah, +91 g | 246.8 (+22.4 %) | 230.2 (+14.2 %) | 236.1 (+17.1 %) | 219.3 (+8.8 %) | 18.358 | yes (+0.36) |
| 5 | 3.3 Ah, +63 g | 271.4 (+34.6 %) | 254.4 (+26.2 %) | 260.8 (+29.4 %) | 243.7 (+20.9 %) | 18.234 | yes (+0.23) |
| 6 | 3.3 Ah, +96 g | 262.2 (+30.1 %) | 245.3 (+21.7 %) | 251.5 (+24.8 %) | 234.5 (+16.3 %) | 18.380 | yes (+0.38) |
| 7 | 3.3 Ah, +108 g | 258.9 (+28.4 %) | 242.0 (+20.1 %) | 248.2 (+23.1 %) | 231.1 (+14.7 %) | 18.433 | yes (+0.43) |
| 8 | 3.2 Ah, +30 g (low end of page range) | 263.7 (+30.8 %) | 247.0 (+22.5 %) | 253.2 (+25.6 %) | 236.3 (+17.2 %) | 18.086 | yes (+0.09) |
| 8 | 3.2 Ah, +129 g (high end) | 236.5 (+17.3 %) | 220.0 (+9.1 %) | 225.8 (+12.0 %) | 209.1 (+3.7 %) | 18.526 | yes (+0.53) |

Every candidate passes the cruise claim in all four cases, including the "both" case that the current pack fails (-12.1 %). All candidates except #1 fail the stall claim from their added mass alone (CLAUDE.md: the stall claim is already thin, and TP-11 measures CLmax first; the 18.22 figure at mass +3 % in CLAUDE.md is the same mechanism). These stall numbers use the model CLmax 0.75; if TP-11 measures more (needs 0.746 nominal, 0.768 at +3 %, D-286), the mass row changes: not computed.

### CG, strap, tray (flags, not computed)
- CG: every candidate is heavier than 270 g (+11 to +129 g) and the pack is the trim mass at the 29 mm aft stop; a heavier pack moves the flying CG and the aft/forward limits (hard aft limit 30.75 mm, flying 27.53 mm, forward flying limit about 26 mm EST per CLAUDE.md). Not computed.
- Strap: loop perimeter 236 mm vs W08 300 mm strap; candidate height or width changes the loop; not computed.
- Candidate 1: height 39 mm or 34 mm instead of 46 mm changes the pack top z (55.0 now) and so the strap top run (z 58.0) and the lead exit height (PACK_ZL = mid thickness); the CAD, strap and tray constants all depend on 33 / 46 and would be re-derived: not done here.
- Candidate 1 is 1 mm slack on length and the page states no tolerance on size or mass.

## What is unknown
- Candidate 1's price currency and any US source: KiwiQuads (NZ) shows "$84.99" with no currency, out of stock. T-116 reports the Epic FPV (Canada) listing at $58.89 CAD (found by search summary; its page returned 429 in both T-116 and today's run, so it is NOT a read value here).
- Whether any short-body (~107 mm) 3.0 to 3.3 Ah pack is sold in the US: not found. Searches returned the 135 to 138 mm class only, except GNB 3000 Short and the Turnigy 3300 "Shorty" (search result only: 113 x 32 x 31 mm, 273 g, 30C, 3300 mAh, XT60; page HTTP 403, not read; its 113 mm length would still be 5 mm over the wall gap, and 30C x 3.3 Ah = 99 A).
- Balance connector for candidate 1 and 2 (not stated), H / W labels for candidate 1.
- Height headroom above the 46 mm pack top: only bounding boxes were read; not tested by CAD.
- What lies beyond the tray end wall (|y| 56 and outward): not read, so "does not fit" for the long packs is for the tray as drawn; a redesigned tray is not assessed.
- Pack internal resistance for any candidate; sag at 72 A.
- Shipping for each new vendor and whether lithium packs can ship to the team's address at the EST rate.
- The Spektrum pages disagree on dimensions and give no point mass.
- Whether the stall claim would pass with a measured CLmax (TP-11).

## Not checked (blocked or not opened)
- racedayquads.com collection and product pages: HTTP 429 (RDQ lists no 4S between 2800 and 5500 mAh by the T-116 search summaries; not re-read here).
- getfpv.com 4S category, Lumenier-on-GetFPV 3300 page, GEPRC and Li-ion Solutions pages: HTTP 403.
- readymaderc.com collection page: HTTP 404.
- hobbyking.com (all pages tried, three locales): HTTP 403, so Turnigy 3000 40C, Turnigy Heavy Duty 3000 / 3300 60C XT90, Turnigy Graphene 3000 100C XT90, Turnigy 3300 Shorty, Rhino 3300 50C XT90, Turnigy nano-tech 3300 35-70C are search-result names only, not candidates here.
- epicfpv.ca (GNB 3000 100C), chinahobbyline.com (CNHL 3000 40C and 70C), ampow.com and rcdrone.top (Ovonic 3000 35C), rcvisions.com (3200 mAh): HTTP 429 or 403 on every try.
- Thunder Power, Dinogy, Zeee, Ovonic 4S 3.0 to 3.3 Ah at 50C or more: searched, no maker or vendor listing matching found.
- RMRC / Gens ace 86904 (EC3 + Deans adapter, 339 g): not opened (same pack as #5 with an adapter).
- Motion RC Admiral / Fly Wing 3000 mAh 4S, Adorama Lectron Pro: search results only, not opened.
- Any datasheet pack resistance; any bench test.

## Sources opened (URL and what was read)
- https://www.kiwiquads.co.nz/product/gnb-battery-14-8v-100c-3000mah-4s/comment-page-1 : GNB 3000 Short, price, stock, C, weight, 34*39*107 mm, XT60.
- https://www.kiwiquads.co.nz/product/gnb-battery-14-8v-3000mah-100c-4s-long/ : GNB 3000 Long, 22 x 44 x 136 mm, 285 g.
- https://www.kiwiquads.co.nz/product/gnb-battery-14-8v-100c-2800mah-4s/comment-page-1 : GNB 2800 (107 mm class, context only, not a candidate).
- https://www.readymaderc.com/products/details/rmrc-orange-series-3300mah-4s-35c-lipo-xt60-48-8wh : candidate 3.
- https://www.readymaderc.com/products/details/tattu-3200mah-45c-4s-xt60 : candidate 4.
- https://www.readymaderc.com/products/details/86401-gens-ace-3300mah-4s-45c-14-8v-g-tech-lipo-battery-pack-with-ec3 : candidate 5.
- https://genstattu.com/4s-14-8v-lipo-battery.html?page=4 : maker 4S listing page 4, only one 3000-3300 mAh pack.
- https://genstattu.com/gens-ace-3300mah-4s-45c-14-8v-lipo-battery-pack-with-deans-plug/ : candidate 6.
- https://www.lumenier.com/products/tattu-3300mah-4s-35c-lipo-battery : candidate 7.
- https://www.spektrumrc.com/product/3200mah-4s-148v-smart-g2-lipo-battery-100c-ic3/SPMX32004S100.html : candidate 8, maker page.
- https://www.smalladdictionsrc.com/spektrum-3200mah-4s-14-8v-smart-lipo-battery-g2-100c-ic3 : candidate 8, retailer price and stock.
- Repo files: docs/reference/agent-standard/LOCAL.md; knowledge/cruise-margin-options-2026-12-21.md; knowledge/pack-upsize-2026-12-02.md (layout and prior art); tools/cruise_options_a.py; redesign/qp/A/mechanism/out/T077_data/fit_check.py and fit_check_out.txt; redesign/qp/A/cad/amodel/common.py and electrical.py; redesign/qp/A/bom_a.py; BOM-A.csv; REQUIREMENTS-A.md; params-A.json; proofs/out/graph.json; BUILD-GUIDE-A.md.
