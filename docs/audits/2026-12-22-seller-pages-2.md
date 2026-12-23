# Seller pages, part 2 (T-294 lane P1-2)

Read on 2026-12-22. The reads finished at about 18:30 local machine time (UTC-6). Nothing was ordered. No account, cart or form was used.

Result: 22 lines. 17 pages were read. 5 are BLOCKED (W01, T1, T11, S1, W04). Confirmed net price change is **-$1.36** (R15 only, from the exchange rate). The other 16 read lines show no price change, except that W07 shows no price at all.

## Table

"RMRC" means readymaderc.com. Full URLs are in the list after the table. Prices are per unit. "Change" is today minus BOM.

| id | item (short) | seller | page | BOM unit | read today | change | stock as shown | variant confirmed | note |
|---|---|---|---|---|---|---|---|---|---|
| R02 | CF tube 16x14, 1 m | RMRC | u1 | 27.46 | 27.46 | 0 | "In Stock" | yes, 16X14X1M-CF-TUBE | First try HTTP 500, second read OK |
| R08 | CF tube 12x10, 1 m (qty 2) | RMRC | u2 | 12.26 | 12.26 | 0 | "In Stock" | yes, 12X10X1M-CF-TUBE | |
| R09 | CF tube 14x12, 1 m (qty 0) | RMRC | u3 | 15.36 | 15.36 | 0 | "In Stock" | yes, 14X12X1M-CF-TUBE | Line not needed |
| R14 | CF solid rod 3 mm, 1 m | RMRC | u4 | 2.30 | 2.30 | 0 | "In Stock" | yes, 3X1M-CF-ROD | CSV URL is the wrong page |
| R10 | CF tube 8x6, 1 m | RMRC | u5 | 8.50 | 8.50 | 0 | "In Stock" | yes, 8X6X1M-CF-TUBE | CSV URL is a collection page |
| R07 | Thin CA M5T + gap CA M1100G, 1 oz each | RMRC | u6, u7 | 13.98 | 8.49 + 5.49 = 13.98 | 0 | Thin: "Backorder", "January 2027". Gap: "In Stock" | yes, M5T1oz and M1100G1oz | Thin CA is backordered |
| G01 | WM150 watt meter | RMRC | u8 | 35.31 | 35.31 | 0 | "In Stock" | yes, TKRC-WM150 | |
| T5 | CF strip 3x1, 1 m | RMRC | u9 | 2.02 | 2.02 | 0 | "In Stock" | yes, 3X1X1M-CF-STRIP | CSV URL is a collection page |
| W10 | XT90 pigtails, 3 pairs | RMRC | u10 | 12.99 | 12.99 | 0 | "In Stock" | yes, XT90-LEADS-3PAIR | 3 male + 3 female, 12 AWG 10 cm |
| W11 | 12 AWG wire, 1 m red + 1 m black (qty 2) | RMRC | u11, u12 | 4.29 | 4.29 red, 4.29 black | 0 | "Only 10 left" (each colour) | yes, PSW-12GA-R and -B | CSV URL covers red only |
| R16 | CF tube 10x8, 1 m, 3K matte (qty 2) | RMRC | u13 | 14.50 | 14.50 | 0 | "In Stock" | yes, 10X8X1M-3K-CF-TUBE | CSV URL is a collection page |
| W01 | RDQ 4S 2800 100C XT60 (qty 2) | RaceDayQuads | BLOCKED | 54.99 | not read (snippet: 54.99) | unknown | not read | unclear | HTTP 429 |
| W07 | M22759/32-18-4 wire (20 ft) | Wiremasters | u14 | 0.31 | no price shown | unknown | "In Stock", 51,133 FT | yes for part number; colour not stated | Minimum 1 FT |
| R12 | Flash Point 40,000 cSt, 75 ml, FPR040000 | AMain | u15 | 10.99 | 10.99 | 0 | "Back Order Now" / "Back Order", no date | yes, FPR040000 | Still backordered |
| R15 | CF tube 25x23, 1 m | Carbonwebshop | u16 | 50.09 | EUR 45.58 incl VAT = 48.73 | **-1.36** | no stock stated | yes, CBU 2523 1005 TG | Closed 18/12 to 03/01/2027 |
| T3 | Glass cloth 1080, 50 in (qty 3 yd) | Wicks | u17 | 6.46 | 6.46 per yd | 0 | "Qty in Stock: 30" | yes, 1.45 oz, 50 in | |
| T4 | 635 thin epoxy + 556, 16 + 8 oz | US Composites | u18 | 20.20 | 20.20 | 0 | no stock stated | yes, row "16oz + 8oz" of "2 to 1" | Price list dated November 12, 2026 |
| T12 | Cotton flock, 1 qt | US Composites | u18 | 4.90 | 4.90 | 0 | no stock stated | yes, "4.90/quart" | Same page |
| T1 | 6061 bar 2 x 2.5 x 12 in | Zoro | BLOCKED | 43.29 | not read (snippet: 41.99) | unknown | not read | unclear | HTTP 403 |
| T11 | 6061 bar 1 x 4 x 12 in | Zoro | BLOCKED | 33.69 | not read (snippet: 28.99) | unknown | not read | unclear | HTTP 403 |
| S1 | Silicone sheet 30A, 1/4 x 6 x 6 in | Zoro | BLOCKED | 10.19 | not read (snippet: 10.19) | unknown | not read | unclear | HTTP 403 |
| W04 | 30 cal ammo can, 57767 | Harbor Freight | BLOCKED | 13.99 | not read (snippet: 13.99) | unknown | not read | unclear | HTTP 403 |

Page URLs:

- u1 https://www.readymaderc.com/products/details/86475-carbon-fiber-tube-16mm-x-14mm-1m-long
- u2 https://www.readymaderc.com/products/details/carbon-fiber-tube-12mm-x-10mm-1m-long
- u3 https://www.readymaderc.com/products/details/carbon-fiber-tube-14mm-x-12mm-1m-long
- u4 https://www.readymaderc.com/products/details/carbon-fiber-solid-rod-3mm-1m-long
- u5 https://www.readymaderc.com/products/details/carbon-fiber-tube-8mm-x-6mm-1m-long
- u6 https://www.readymaderc.com/products/details/mercury-adhesives-thin-ca-m5t-1oz
- u7 https://www.readymaderc.com/products/details/mercury-adhesives-gap-filling-ca-m1100g-1-ounce
- u8 https://www.readymaderc.com/products/details/toolkitrc-wm150-watt-meter
- u9 https://www.readymaderc.com/products/details/86484-carbon-fiber-flat-strip-3mm-x-1mm-1m-long
- u10 https://www.readymaderc.com/products/details/86593-xt90-male-female-adapters-with-12awg-10cm-leads
- u11 https://www.readymaderc.com/products/details/premium-silicone-wire-12ga-red-1m
- u12 https://www.readymaderc.com/products/details/premium-silicone-wire-12ga-black-1m
- u13 https://www.readymaderc.com/products/details/86694-3k-carbon-fiber-tube-10mm-x-8mm-1m-long-matte
- u14 https://www.wiremasters.com/m22759-32-18-4
- u15 https://www.amainhobbies.com/flash-point-silicone-differential-oil-75ml-40000cst-fpr040000/p577361?v=568456
- u16 https://www.carbonwebshop.com/carbon-fiber-tubes/high-performance-tubes/high-performance-tube-25x23x1000mm
- u17 https://www.wicksaircraft.com/shop/deck-cloth-1080/
- u18 https://www.uscomposites.com/prices.html

## Findings, most serious first

### F1. R12 damper fluid is still backordered
- Page (u15): $10.99, "Back Order Now", no expected date. "$2.99 flat rate shipping!"
- BOM: status verified, note says Back Order since 2026-12-09.
- Decision for the team. The price column does not change under option A.

| option | price | stock today | extra shipping | BOM effect |
|---|---|---|---|---|
| A. Keep FPR040000 and accept an open date | 10.99 | back order | $2.99 flat (AMain) | 0 |
| B. Team Losi TLR75001 40,000CS, https://www.absolutehobbyz.com/products/team-losi-racing-silicone-diff-fluid-40000cs-tlr75001 | 14.99 | "In stock" | not stated | +4.00 plus shipping |
| C. HUDY 106541 100 ml, https://www.rcjaz.com/hudy-106541-premium-40000-cst-silicone-oil-100ml-p-90063079.html | 19.20 | 8-12 weeks if factory order; stock not stated | not stated | +8.21 plus shipping |
| D. J&T JT12103 2 oz (AMain) | 12.49 | "Back Order Now" | $2.99 flat | no help |
| E. Kyosho KYOSIL40000B 40 cc (AMain) | 13.75 | "Back Order Now" | $2.99 flat | no help |

- Also seen: HobbyETC TLR75001 $14.07, "This part is not currently in stock." (https://store.hobbyetc.com/parts/view/98664).
- Option B page does not state the bottle size. Search results say 30 ml (snippet, not read on a seller page). The note says about 0.6 g per damper, 2 dampers.
- If B is chosen: set `item` to Team Losi TLR75001, `unit_usd` 14.99, `source_url` to the B page, `date_checked` 2026-12-22. Read its shipping cost first. $4.00 plus tax and shipping may not fit in the $16.29 margin. A different brand at the same labelled viscosity is not tested.

### F2. R07 thin CA is backordered
- Page (u6): "Mercury Adhesives - Thin CA M5T 1 Ounce", $8.49, "Backorder", "January 2027" (the note on the page says this date is an automated estimate). Gap filling CA (u7) is "In Stock" at $5.49.
- BOM: note says both "In Stock" (2026-11-15).
- Options: (a) order anyway and wait; (b) buy thin CA locally (price not read); (c) RMRC "Medium CA M300M" $8.49 "In Stock" on the glue category page, but it is a thicker glue, so the team must accept that.
- Fix: `status` stays; append to `note`: "2026-12-22: thin CA M5T Backorder, January 2027 (automated estimate); gap CA in stock"; `date_checked` 2026-12-22.

### F3. W01 flight packs not read (2 x $54.99)
- RaceDayQuads returned HTTP 429 Too Many Requests on every try (product page three times, plus the .js, hot-lipos and connector collection addresses).
- Search of racedayquads.com (snippet, not a page read): the product page is listed at $54.99, in stock, SKU G25011CN1Z. A collection listing shows $48.99 for the same specs, and another shows "Sold Out" at $54.99. These conflict.
- Fix: a person opens https://www.racedayquads.com/products/rdq-series-11-1v-4s-2800mah-100c-lipo-battery-xt60 in a browser before ordering. Record price and stock. Do not change the CSV from the snippet.

### F4. W07 wire price is not on the page today
- Page (u14): price and volume pricing fields are blank. Stock 51,133 FT (Arizona 42,645; Tennessee 8,380). Minimum 1 FT. "Manufacturer lead time is 154 days" and internationally sourced stock "may take up to 3 weeks to ship". Colour not stated.
- BOM: $0.31/ft, from a browser read on 2026-12-08.
- Fix: a person reads the page in a browser before ordering. Also confirm any order minimum in dollars and shipping; neither was seen. Do not change `unit_usd` yet.
- If Wiremasters will not sell at $0.31: WireCare M22759/32-18-2 (red), https://www.wirecare.com/products/tefzel-mil-spec-hookup-wire-18-awg-red, shows $11.20 for 10 ft. Two cuts are $22.40 against $6.20, so +$16.20 before tax. That is about the whole $16.29 margin, and over it with tax.
- The fetch tool reported an instruction-like text in the page's Comment area. I did not act on it.

### F5. Three Zoro lines are blocked (T1, T11, S1)
- All three CSV URLs returned HTTP 403. The Zoro search page and alternate T1 / T11 addresses also returned 403.
- Search snippets only (not page reads, undated):
  - T1 $41.99 (BOM 43.29), https://www.zoro.com/zoro-select-flat-al-6061-2-x-2-12-in-1-ft-61f2x25-12/i/G0529051
  - T11 $28.99 (BOM 33.69), https://www.zoro.com/zoro-select-flat-stock-al-6061-1-x-4-in-1-ft-61f1x4-12/i/G0792933
  - S1 $10.19 (BOM 10.19)
- The T1 and T11 snippets would save $6.00 if true. Do not count this.
- Fix: a person reads the three pages in a browser. If the prices match the snippets, set `unit_usd` T1 = 41.99 and T11 = 28.99.

### F6. W04 ammo can blocked
- The CSV URL, a second product address and the site search returned HTTP 403.
- Search snippet only: $13.99, in stock, at https://www.harborfreight.com/metal-030-caliber-ammo-can-57767.html. Its address differs from the CSV one, so the CSV link may be old (not confirmed).
- Fix: a person checks in a browser or a store. No CSV change until then.

### F7. R15 EU tube: closed now, stock and US shipping unknown
- Page (u16): EUR 45.58 incl VAT. No stock wording. "Closed 18/12 - 03/01/2027. We are processing orders from 04/01."
- Shipping page (https://www.carbonwebshop.com/shipping-and-delivery): "For orders outside of Europe, we will offer you a quotation with the shipping price included." Duties, VAT removal and the US are not mentioned.
- Exchange rate: 1.0690 USD per EUR, 2026-12-22 (https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html). 45.58 x 1.0690 = $48.73.
- BOM: $50.09, and $25.00 shipping marked EST.
- Fix: `unit_usd` 50.09 -> 48.73; `date_checked` 2026-12-22. Team action: ask for the shipping quote from 04/01/2027. The $25.00 estimate is still unverified, and a higher quote comes straight out of the $16.29 margin.

### F8. W11 wire: low stock
- Pages (u11, u12): "Only 10 left" for red and for black. BOM note says "1-3 left".
- Fix: update `note` to "2026-12-22: 10 left each colour"; `date_checked` 2026-12-22. Order 1 of each colour.

### F9. CSV links that are not product pages
| id | now | set `source_url` to |
|---|---|---|
| R14 | hardware tubes collection (does not match the rod) | u4 |
| R10 | tubes collection | u5 |
| T5 | strips collection | u9 |
| R16 | tubes collection | u13 |
| R07 | glue category | u6 (put u7 in `note`) |
| W11 | red page only | keep u11; put u12 in `note` |
| T4, T12 | price list (no product pages used) | keep; name the row in `note` |

### F10. R16 cheaper tube exists (option, not a fault)
- Standard "Carbon Fiber Tube: 10mm x 8mm, 1m Long" (10X8X1M-CF-TUBE) is $11.44, "In Stock" (https://www.readymaderc.com/products/details/carbon-fiber-tube-10mm-x-8mm-1m-long). The BOM uses the 3K matte at $14.50.
- Switching saves 2 x 3.06 = $6.12. It is a different product. The arm tubes are structural, so the team must check the layup against the arm analysis first. No change proposed.

### F11. R09 is not needed
- Qty is 0. The note says the hub doublers come from R08 and the fin ribs from R15. Do not order it. No CSV change needed.

## Other fixes

Set `date_checked` to 2026-12-22 for the lines read with no price change: R02, R08, R09, R14, R10, R07, G01, T5, W10, W11, R16, R12, T3, T4, T12. Set it for R15 with the new price. Do not set it for W07, W01, T1, T11, S1 or W04.

## Not read

| id | reason |
|---|---|
| W01 | HTTP 429 Too Many Requests (Retry-After 60), still 429 after several waits |
| T1 | HTTP 403 Forbidden |
| T11 | HTTP 403 Forbidden |
| S1 | HTTP 403 Forbidden |
| W04 | HTTP 403 Forbidden |

W07 was read, but its price was not shown.

## Sum of price change x qty

| basis | amount |
|---|---|
| Confirmed from pages read (R15: -1.36 x 1) | **-$1.36** |
| Not counted: T1 and T11 snippets | -$6.00 |
| Not counted: W01, if $48.99 were true (weak, conflicting snippets) | -$12.00 |

Figures are before tax and shipping. `bom_a.py` was not run. 6 lines have no confirmed price today (W01, W07, T1, T11, S1, W04), so the total is not fully re-verified.
