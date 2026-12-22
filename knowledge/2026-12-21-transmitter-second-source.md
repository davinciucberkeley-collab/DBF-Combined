# Transmitter second-source options, 2026-12-21 (T-277)

Scout file, same fallback layout as knowledge/pack-options-2026-12-21.md (no TEMPLATE file exists). Date read for every URL: 2026-12-21. No option is picked; the conductor decides. "—" = the page does not state it. "not read" = the page blocked (HTTP 429 / 403 / 503) or was not opened. Only RMRC pages and two others could be opened in this run; most other sellers returned 429 or 403 on every try (list under "Not checked"). Search-engine summaries are NOT evidence and are kept apart below. No design file, BOM or CSV was edited.

## Question
If the Radiomaster Pocket ELRS stays on backorder to January 2027 at RMRC, what other transmitter (same Pocket from another US seller, or another ELRS 2.4 GHz radio that binds to the RP3 V2) can be bought, and what does each cost against the BOM line and the $16.29 margin?

Short answer for the record: the Pocket from any other seller was not readable (every other seller page returned 429 or 403). Four other ELRS 2.4 GHz radios were read with a price and a stock line; none fits in the $16.29 margin (cheapest read is +$46.99 over, with the battery price still unknown). No page read states switch counts, so the 2 x 3-position plus 1 x 2-position need is not confirmed for any option, including the Pocket.

## Constraints from our files
| Item | Value | Source |
|---|---|---|
| BOM transmitter line V01 | Radiomaster Pocket ELRS TX, qty 1, spares 0, $76.99, ship group RMRC, status verified 2026-11-14. Variant on the page: "ExpressLRS (ELRS) 2.4GHz", Charcoal, Mode 2 (ELRS, not CC2500; no battery) | redesign/qp/A/BOM-A.csv:14; redesign/qp/A/ORDER-1.csv:14 (line O1-13) |
| URL on BOM | https://www.readymaderc.com/products/details/85660-radiomaster-pocket-radio-controller-expresslrs-elrs-2-4ghz-charcoal-mode-2 | BOM-A.csv:14 |
| Batteries | A separate BOM line: V06, 2 x 18650 cells (Sony VTC6M 3000 mAh 2-pack), RMRC, $14.99, note "the Pocket ships without cells"; the RMRC pack is itself BACKORDER per the AM-071 note; fallback Molicel P28A $7.99 each at 18650batterystore.com (about $15.98 for two, not on the BOM) | BOM-A.csv:19; ORDER-1.csv:15 (O1-14) |
| BOM line to beat | V01 + V06 = $76.99 + $14.99 = $91.98 | arithmetic from the two lines |
| Receiver | V02 Radiomaster RP3 V2 ELRS 2.4 GHz, $22.83 on BOM ($23.53 on the page, 2026-12-21; knowledge/order-risk-2026-12-21.md) | BOM-A.csv:15; knowledge/order-risk-2026-12-21.md |
| Backorder note | Pocket "Backorder", "Availability Date: January 2027", automatic estimate; TP-2 and S1 need the TX; go/no-go 2027-01-29 | redesign/qp/A/SCHEDULE-A.md:65; finding T-138-2 in docs/audits/2026-12-21-R6-review.md |
| Margin | $16.29 of $2,000 (T-270) | CLAUDE.md |
| Tax and shipping rule | tax 10.25 % on goods; RMRC shipping coded 0.0; any new vendor group is EST $10.71 (the code's own default for a small vendor). V01 and V06 are in the spend only, not in the crash reserve, so a price change moves the margin by delta x 1.1025 | redesign/qp/A/bom_a.py:14, 15, 29 |
| Need (from the task) | at least 8 channels, two 3-position switches, one 2-position arm switch, binds to RP3 V2 (ELRS 2.4 GHz) | task brief; not in a repo requirement read here |

## Candidates (only values the page states)
Source = page opened. Currency: every price shows "$"; no page states the currency name, so all are "$, currency not named" unless noted (RMRC pages do not name it; the existing BOM treats RMRC "$" as US dollars).

| # | Product (name on page) | Source URL (read 2026-12-21) | Price | Stock (as stated) | Batteries needed / included | EdgeTX | Channels | Switches (count, positions) | Shipping |
|---|---|---|---|---|---|---|---|---|---|
| 0 | RadioMaster Pocket Radio ELRS 2.4GHz Charcoal, Mode 2 (the BOM line) | https://www.readymaderc.com/products/details/85660-radiomaster-pocket-radio-controller-expresslrs-elrs-2-4ghz-charcoal-mode-2 | $76.99 | "Backorder", "Availability Date: January 2027" (automatic estimate, may not be accurate) | 2 x 18650 Li-ion, not included | yes, preloaded | up to 16 (receiver-dependent) | — (page silent) | — (not shown) |
| 1 | RadioMaster TX12 MKII ELRS 16ch EdgeTX / OpenTX Radio (HP0157.0032-M2) | https://www.readymaderc.com/products/details/86240-radiomaster-boxer-max-radio-control-system-expresslrs-elrs-2-4g (URL says "boxer-max"; the page title read is TX12 MKII) | $134.60 | "In Stock" | "2S LiPo (not included)"; whether 2 x 18650 fit: — | yes ("EdgeTX (OpenTX compatible)") | 16 | — ("customizable switches and trims", no count) | — |
| 2 | RadioMaster Zorro Transmitter ELRS | https://www.readymaderc.com/products/details/85706-radiomaster-zorro-transmitter-elrs | $151.36 | "In Stock" | 2 x 18350 Li-ion, not included | "OpenTX / EdgeTX Compatible" (not stated preinstalled) | up to 16 | — | — |
| 3 | RadioMaster Boxer Radio Control System ExpressLRS | https://www.readymaderc.com/products/details/85685-radiomaster-boxer-radio-control-system-expresslrs | $188.44 | "In Stock" | 2S LiPo or two 3.7 V 18650 Li-ion, not included (a 2S 6200 mAh pack is a separate $34.24 on the page) | yes, preinstalled | up to 16 | — | — |
| 4 | RadioMaster Zorro 2.4GHz 16-Channel Radio System (ELRS), AMain Hobbies | https://amainhobbies.com/radiomaster-zorro-2.4ghz-16channel-radio-system-elrs-rm-hp0157.015/p1587056 | $138.99 (currency not stated) | "no longer available for purchase" (discontinued online) | 2 x 18350, not included | yes ("OpenTX and EdgeTX Compatible") | — | — | not shown |
| 5 | Jumper T20 V2 Hall gimbals OLED radio, ELRS / EdgeTX (NewBeeDrone) | https://newbeedrone.com/a/p/products/jumper-t20-v2-2-4ghz-hall-sensor-gimbals-oled-screen-radio-controller-elrs-edgetx-multi-protocol | $119.99 (currency not stated) | "Sold out" | — on that page; Jumper's own T20 page (https://www.jumper-rc.com/transmitters/t20/): 2 x 21700, not included | yes ("Powered by EdgeTX firmware") | — | — (Jumper page: six buttons, no switch count) | not shown |

Notes on the rows:
- Row 2: the page says the ELRS RF is in an external nano-size module bay. Whether the "ELRS" listing includes the module: the page says "ExpressLRS (ELRS) is the listed internal RF option" while also describing the bay, so it is unclear. Check before buying.
- Row 1 and 3: both show "$" with no currency name. Row 3 page price ($188.44) differs from a search-result summary that showed $169.77 for a Boxer listing; the summary is not a read value.
- The RP3 V2 page on RMRC says "Compatible with 2.4GHz ExpressLRS modules and transmitters" and "bind effortlessly via a bind phrase" (knowledge/order-risk-2026-12-21.md). Any ELRS 2.4 GHz radio above therefore binds by phrase in principle; ELRS version match between each radio and the RP3 V2 (v3.0 pre-installed) was not read on any radio page.

## Per-candidate consequences (computed)
Baseline V01 + V06 = $91.98. "Battery change" = the cells a radio needs versus the V06 line. Margin effect = price difference x 1.1025 (tax), shipping unchanged (same RMRC group, coded 0.0). Fits = the effect is within +$16.29.

| # | Radio price | Battery change | Price difference vs $91.98 | With tax x 1.1025 | Fits $16.29? |
|---|---|---|---|---|---|
| 0 | $76.99 | none (V06 stays) | $0.00 | $0.00 | yes, but on backorder |
| 1 | $134.60 | needs 2S LiPo (price: —, not read); V06 could drop (-$14.99) if the 2S LiPo is not needed in addition | +$42.62 with V06 dropped and the LiPo free (best case); +$57.61 with V06 kept | +$46.99 (best case) to +$63.51 | no, even before the LiPo price |
| 2 | $151.36 | needs 2 x 18350 (price: —, not read); V06 is not usable in it | +$59.37 if V06 dropped and the 18350 cells free (best case); +$74.37 with V06 kept | +$65.45 (best case) to +$82.00 | no |
| 3 | $188.44 | 2 x 18650 fit, V06 stays (so only V01 is replaced) | +$111.45 | +$122.87 | no |
| 4 | $138.99 | needs 2 x 18350 (price: —) | +$47.01 (best case, cells free) | +$51.83 | no, and not purchasable per its page |
| 5 | $119.99 | 2 x 21700 (price: —) | +$28.01 (best case, V06 dropped, cells free) | +$30.88 | no, and sold out |

For rows 1 and 2 the larger figure keeps V06 (radio price minus $76.99); the smaller drops V06 (radio price minus $91.98).

New-vendor shipping would add an EST $10.71 if the seller is not RMRC (bom_a.py default); RMRC shipping for these items is not shown on any page.

## What is unknown
- Pocket ELRS from any other US seller (Radiomaster store, GetFPV, RaceDayQuads, Pyrodrone, NewBeeDrone, Rotor Riot, Amazon, Aloft Hobbies, Maker Shed): price, stock and shipping not read, all returned 429, 403 or 503 on every try (see below). This is the cheapest possible fix (same radio, same $76.99 to $84.49 class) and the main open question.
- Switch count and positions (2 x 3-position, 1 x 2-position) for every radio, including the Pocket: no page read states them. A user manual or the EdgeTX radio page would be needed.
- Prices of 2S LiPo, 18350 and 21700 cells for rows 1, 2, 4, 5: not read.
- Jumper T-Lite V2, BetaFPV LiteRadio 3 Pro: price, stock and batteries not read from a page (the BetaFPV and GetFPV pages returned 429 and 403). Search results name them, see below.
- Whether the Pocket also needs the V06 cells from a second source: RMRC's own VTC6M 2-pack is on backorder (AM-071), so the cells are a second supply item; fallback Molicel P28A at 18650batterystore.com was priced in a 2026-11-29 note, not re-read here.
- Shipping cost for every option; the currency name for every price.

## Search-result mentions only (NOT read, NOT evidence; do not use as prices)
- Maker Shed "RadioMaster Pocket EdgeTX RC Transmitter - Choose Version": search summary said $84.49, with some versions "in stock" and some "backordered". The page itself returned 429.
- Rotor Riot Pocket ELRS: summary said $64.99 and out of stock. Page 429.
- Pyrodrone Pocket M2: summary said mixed stock by colour and version. Page 429.
- Amazon Pocket ELRS (B0CG93QM4T): page returned HTTP 503. No price read.
- BetaFPV LiteRadio 3 Pro ELRS: summary said $89.99 and 8 in stock on betafpv.com, out of stock at GetFPV; it has an internal 2000 mAh 1S battery. Page 429 / 403.
- Jumper T-Lite V2 ELRS: summary said $59.99 at NewBeeDrone. Not opened.
- RMRC TX15 ELRS (about $171.93) and Boxer Crush ELRS ($203.29): summary only; both over any margin by a large amount.

## Not checked (blocked or not opened)
- radiomasterrc.com Pocket page: HTTP 429. GetFPV Pocket and Zorro pages: HTTP 403 (Zorro on GetFPV: 403). Rotor Riot, Pyrodrone, Maker Shed, BetaFPV: HTTP 429 on 2 to 3 tries each. Amazon: 503. RaceDayQuads Jumper T20 V2: 429. GetFPV BetaFPV page: 403.
- NewBeeDrone Pocket page, Aloft Hobbies: not opened.
- Pocket pairing with the RP3 V2 and ELRS firmware versions: not read.

## Sources opened (URL and what was read)
- https://www.readymaderc.com/products/details/85660-radiomaster-pocket-radio-controller-expresslrs-elrs-2-4ghz-charcoal-mode-2 : $76.99, Backorder Jan 2027, 2 x 18650 not included, EdgeTX, up to 16 channels, USB-C, 288 g, no switch statement, link to a CC2500 variant (85661).
- https://www.readymaderc.com/products/details/85685-radiomaster-boxer-radio-control-system-expresslrs : Boxer $188.44, In Stock, battery rule, EdgeTX, ELRS 2.4 GHz.
- https://www.readymaderc.com/products/details/86240-radiomaster-boxer-max-radio-control-system-expresslrs-elrs-2-4g : TX12 MKII ELRS $134.60, In Stock, 2S LiPo not included, EdgeTX, 16 ch.
- https://www.readymaderc.com/products/details/85706-radiomaster-zorro-transmitter-elrs : Zorro ELRS $151.36, In Stock, 2 x 18350 not included, OpenTX/EdgeTX, external nano bay.
- https://amainhobbies.com/radiomaster-zorro-2.4ghz-16channel-radio-system-elrs-rm-hp0157.015/p1587056 : Zorro $138.99, discontinued online, 2 x 18350 not included.
- https://newbeedrone.com/a/p/products/jumper-t20-v2-2-4ghz-hall-sensor-gimbals-oled-screen-radio-controller-elrs-edgetx-multi-protocol : Jumper T20 V2 $119.99, Sold out, EdgeTX.
- https://www.jumper-rc.com/transmitters/t20/ : T20 V2 batteries 2 x 21700 not included, six buttons, no switch count, no price.
- Repo files: redesign/qp/A/BOM-A.csv; redesign/qp/A/ORDER-1.csv; redesign/qp/A/SCHEDULE-A.md; redesign/qp/A/bom_a.py; docs/audits/2026-12-21-R6-review.md; knowledge/order-risk-2026-12-21.md; knowledge/pack-options-2026-12-21.md (layout).

## Conductor addendum, 2026-12-21 (AM-412): the same Pocket at two other sellers, read in a browser

The scout's fetches were refused; these two pages opened in the desktop browser pane on 2026-12-21. Values are what the page text states.

| Seller | URL (read 2026-12-21) | Price | Stock as stated | Notes from the page |
|---|---|---|---|---|
| RadioMaster's own store | https://radiomasterrc.com/products/pocket-radio-controller-m2 | $71.50 (currency not named), variants Charcoal or Transparent / ELRS or CC2500 / FCC or LBT, all listed at $71.50 | "ADD TO CART" and "BUY IT NOW" shown for the default variant; no stock or lead-time line read | Its own 2 x 18650 3200 mAh pair is $11.99; "Batteries can't be shipped separately, please purchase batteries with Radio units." Ship-from country, shipping cost and import duty: — (not read) |
| GetFPV | https://www.getfpv.com/radiomaster-pocket-radio-cc2500-elrs-2-4ghz.html | from $71.49; the search page shows the range $71.49 to $84.49 over the variants | "Select options for stock status": the stock of the Charcoal ELRS variant was not read (no option was selected) | "18650 Batteries compatible (not included)"; "FREE SAME DAY SHIPPING ... on most orders over $199"; shipping below that: — |

Effect on the budget (EST, arithmetic only; `bom_a.py` rules: tax 10.25 %, a new small-vendor shipping group EST $10.71): at $71.50 the line falls by $5.49, with tax $6.05; a new shipping group adds $10.71 EST; net about +$4.66, which fits the $16.29 margin and would leave about $11.63. Not confirmed: which GetFPV variant carries $71.49 and whether it is in stock; real shipping from either seller; whether the RadioMaster store ships from outside the US (delay and duty unknown). If GetFPV is already a shipping group on the BOM the $10.71 does not apply (not checked here). No BOM line, order file or price was changed.

## Conductor addendum 2, 2026-12-21 evening (AM-414): variant read

Read in the desktop browser pane with the options selected; nothing was added to a cart and no form was sent.

| Seller | Variant | Price | Stock as stated |
|---|---|---|---|
| GetFPV (same URL as above) | Charcoal, ExpressLRS 2.4GHz | $84.49 | "Out of Stock" |
| GetFPV | Transparent, ExpressLRS 2.4GHz | $84.49 | "Out of Stock" |
| RadioMaster's own store (same URL as above; values from the store's own product data for that page) | Charcoal / ELRS / FCC | $71.50 | marked available |
| RadioMaster's own store | Transparent / ELRS / FCC | $71.50 | marked available |

This corrects the first addendum: the $71.49 at GetFPV is the CC2500 version, not the ELRS one. GetFPV is therefore not an option today (out of stock, and at $84.49 the net would be about +$18.98 EST with a new shipping group, over the $16.29 margin). The one readable in-stock source of the same radio is RadioMaster's own store at $71.50 (net about +$4.66 EST, as computed above). Still not read: its shipping cost, ship-from country, delivery time and any import charge; "marked available" is the store's flag, not a delivery promise.

## Corrections after review R10, 2026-12-21 (`docs/audits/2026-12-21-R10-review.md`, findings R10-7 to R10-11)

- Receiver V02 is $23.53 on the BOM today (`redesign/qp/A/BOM-A.csv:15`, T-270); the "$22.83 on BOM" in the constraints table is the value before T-270.
- Zorro row: 151.36 - 91.98 = 59.38 (the table shows 59.37; with tax 65.47, with a shipping group 82.18 at $10.71).
- "+$46.99" is the cheapest option that was IN STOCK when read; the table also holds a sold-out one at +$30.88 and a discontinued one at +$51.83. Three radios were read at RMRC (TX12 MKII, Zorro, Boxer) and two elsewhere.
- The $10.71 shipping figure is not a default in `bom_a.py` (a new vendor has no entry there); it is the value the file gives to several small vendors, used here as an EST. The net +$4.66 for the RadioMaster store holds for any shipping up to $22.34. The store sells its battery pair only with a radio ($11.99); that is not netted against BOM line V06 here.
- No page read confirms that any option binds to the RP3 V2 beyond the receiver page's general ELRS 2.4 GHz statement; the firmware version match was not read.
