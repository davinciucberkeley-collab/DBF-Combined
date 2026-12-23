# Seller page re-read, part 3 (T-294 lane P1-3)

Read on 2026-12-22, about 17:45 to 18:30 CST. Nothing was ordered. No account, cart, form or sign-in was used.
Input: `redesign/qp/A/BOM-A.csv`. Lines: 10 Amazon lines with a URL, 11 allowance lines.

**Result: 0 of the 10 Amazon lines could be read.** Every amazon.com fetch returned "HTTP 503 Service Unavailable".
Their prices and stock are unchanged in the BOM and are still unconfirmed today.

How to read this report:
- "read" = the page opened in this run. The fetch tool returns a summary of the page, not a screenshot.
- "snippet" = a web-search result summary. The page was not opened. It is not a price check.

## Table

| id | item | seller | page read (URL) | BOM unit $ | price today $ | change | stock as shown | product fixed | note |
|---|---|---|---|---|---|---|---|---|---|
| V07 | SanDisk Ultra 32 GB microSD | Amazon | none (503): https://www.amazon.com/SanDisk-Ultra-microSDHC-Memory-Adapter/dp/B08GY9NYRM | 23.97 | not read | — | not read | yes: B08GY9NYRM | bare /dp/ also 503; camelcamelcamel 403 |
| R03 | ELEGOO PETG 1 kg black | Amazon | none (503) | 12.99 | not read | — | not read | no: search page | maker's US store returned 429 on every try |
| G05 | handheld anemometer | Amazon | none (503) | 12.99 | not read | — | not read | no: search page | note names Mcbazel S8606 |
| B03 | 1 kg load cell + HX711, 2 sets | Amazon | none (503): https://www.amazon.com/dp/B09K7G51KJ | 9.99 | not read | — | not read | yes: B09K7G51KJ | tried twice |
| T2 | CF sheet 0.5 x 200 x 300 | Amazon | none (503): https://www.amazon.com/cncarbonfiber-200x300mm-Carbon-Laminate-Finish/dp/B07GCXX45Y | 15.98 | not read | — | not read | yes: B07GCXX45Y | bare /dp/ also 503 |
| T6 | APT UHMW tape 1 in x 5 yd | Amazon | none (503) | 14.99 | not read | — | not read | no: search page | |
| T7 | EVA foam 1/2 in adhesive | Amazon | none (503) | 23.79 | not read | — | not read | no: search page | |
| T8 | PE foam roll 1/2 x 13 x 60 | Amazon | none (503) | 24.69 | not read | — | not read | no: search page | URL is the EVA search, same as T7 |
| T9 | Nano clone USB-C (HX711 logger) | Amazon | none (503) | 13.99 | not read | — | not read | no: search page | |
| S2 | Permatex 80050 clear RTV 3 oz | Amazon | none (503): https://www.amazon.com/dp/B0002UEPVI | 5.37 | not read | — | not read | yes: B0002UEPVI | maker page read, shows no price |
| W06 | threadlocker | Local | https://www.harborfreight.com/02-oz-removable-threadlock-96059.html | 6.00 EST | 3.99 | option | "Add to Cart", no stock text | allowance | enough |
| W09 | 1 mm silicone sheet | Amazon | https://www.doonx.com/collections/silicone-rubber-sheet | 2.00 EST | 24.01 (size not listed) | option | not shown | allowance | too small |
| R01 | foam, tape, glue | Local | none for foam (403) | 45.00 EST | foam not read | — | — | allowance | probably enough, not proven |
| R05 | fasteners, epoxy, hinge tape | Amazon | see finding 4 | 10.00 EST | over 10 | option | tape "Unavailable" at RMRC | allowance | too small |
| G02 | load cell, HX711, IR, scale, caliper | Amazon | see finding 3 | 45.15 EST | 85.77 non-Amazon | option | see finding 3 | allowance | only holds at Amazon prices |
| G03 | stand and yaw-rig wood | Local | https://www.nationalbalsa.com/collections/select-12x12-birch-plywood | 25.00 EST | cannot judge | — | in stock | allowance | BOM gives no part list |
| G04 | foam-board planform | Local | none needed | 0.00 | 0.00 | none | — | allowance | cut from the R01 offcut |
| B04 | bearings, plywood, hardware | Amazon | see finding 9 | 15.00 EST | 11.24 before hardware | option | see finding 9 | allowance | probably enough |
| R11 | lead sheet 1.3 mm, PETG | Local | https://www.rotometals.com/sheet-lead-1-64-1-lb-sq-ft-1-x-3 | 10.00 EST | 11.99 | option | "in stock" | allowance | slightly small |
| R13 | silicone cord, O-rings | Amazon | theoringstore.com, see finding 5 | 6.00 EST | 19.50 | option | in stock | allowance | too small; 0.5 mm not found |
| T10 | M8 rod, bolts, nuts | Local | none (403) | 8.00 EST | not read | — | — | allowance | not proven |

## Findings, most serious first

### 1. Ten Amazon lines are unconfirmed
- Page shows: HTTP 503 on all of them.
- BOM says: status `verified` with dates from 2026-11-20 to 2026-12-09.
- Lines at BOM unit price: V07 23.97, R03 12.99, G05 12.99, B03 9.99, T2 15.98, T6 14.99, T7 23.79, T8 24.69, T9 13.99, S2 5.37. Together $158.75.
- Fix: a person opens each page in a browser before ordering. Until then leave `unit_usd` and `date_checked` as they are.

### 2. Six "verified" lines are search pages, not products (R03, G05, T6, T7, T8, T9)
- BOM says: status `verified`, `source_url` is `amazon.com/s?k=...`. No price is tied to an item.
- Fix now: set `status` to `unverified` on these six, or pick a product, open its page, then set `source_url` to the /dp/ URL and `unit_usd` and `date_checked` from that page.
- Options below. The team picks. All come from web search. None could be opened. No price was read for any of them.

| id | option A | option B | caution |
|---|---|---|---|
| R03 | B0D41Y3WWZ ELEGOO PETG black 1 kg, https://www.amazon.com/ELEGOO-Filament-Dimensional-Accuracy-Printers/dp/B0D41Y3WWZ | B0CPF7FDTG ELEGOO Rapid PETG black 1 kg, https://www.amazon.com/dp/B0CPF7FDTG | snippet: maker's US store lists PETG Pro 1 kg at $13.99, shipping extra |
| G05 | B0D7Z43M9S Mcbazel 3 in 1 (the S8606 the note names), https://us.amazon.com/Mcbazel-Anemometer-Precision-Measuring-Backlight/dp/B0D7Z43M9S | B0C7QLV9L8 Soonkoda 3 in 1, https://www.amazon.com/Handheld-Anemometer-Speedometer-Temperature-Measuring/dp/B0C7QLV9L8 | check range is at least 10 m/s |
| T6 | B08CGC7221 APT 1 in x 5 yd 10 mil, https://www.amazon.com/APT-Ultra-high-Polyethylene-Tape-Protection/dp/B08CGC7221 | B08NVCY5P7 APT (size not in the title), https://www.amazon.com/APT-Ultra-high-Polyethylene-Tape-Protection/dp/B08NVCY5P7 | 5 mil and 0.5 in versions have look-alike titles |
| T7 | B0GG9LLF95 gray 12 x 59 x 1/2 adhesive, https://www.amazon.com/Adhesive-Foam-Padding-Insulation-12x59x1/dp/B0GG9LLF95 | B0GG9H9KBG white, same line, https://www.amazon.com/Adhesive-Foam-Padding-Insulation-12x59x1/dp/B0GG9H9KBG | no density is stated |
| T8 | B088D2QC7B Artilife 1/2 x 13 x 60, https://www.amazon.com/Artilife-Closed-Insulation-Cushion-Projects/dp/B088D2QC7B | none found | snippet: the listing calls it polyethylene but its material field says EPDM. Confirm it is PE before TP-3 |
| T9 | B0DZBJY5X1 ALMOCN 2 pcs USB-C, https://www.amazon.com/ALMOCN-ATmega328P-Module-Microcontroller-Pre-soldered/dp/B0DZBJY5X1 | B0DFGX3MSL AYWHP 3 pcs USB-C, https://www.amazon.com/AYWHP-ATmega328P-Microcontroller-Compatible-Arduino/dp/B0DFGX3MSL | |

### 3. G02 allowance holds only at Amazon prices that were not re-read
- BOM says: $45.15, built from Amazon search-page prices of 2026-11-20 (cells 9.99, caliper 15.18, scale 9.99, IR 9.99).
- Pages show today:
  - SparkFun TAL220 10 kg cell $12.95, "In stock": https://www.sparkfun.com/load-cell-10kg-straight-bar-tal220.html
  - SparkFun HX711 $4.95, "In stock": https://www.sparkfun.com/sparkfun-load-cell-amplifier-hx711.html
  - Harbor Freight Pittsburgh 6 in caliper $11.99: https://www.harborfreight.com/hand-tools/measuring-marking/calipers-micrometer.html
  - Harbor Freight Ames IR thermometer $22.99 and Cen-Tech pocket scale $14.99 (resolution not listed): https://www.harborfreight.com/hand-tools/measuring-marking/thermometers-scales.html
- Two cell sets plus the three tools: 2 x 17.90 + 11.99 + 22.99 + 14.99 = $85.77. That is $40.62 over, before tax and SparkFun shipping. It alone is more than the $16.29 margin.
- Decision: keep G02 on Amazon and read the four product pages in a browser, or raise `unit_usd` to the route chosen.

### 4. R05 allowance is too small
- BOM says: $10.00 for 16 M3x14 SHCS, 16 M3 nyloc, 4 M5 nyloc, epoxy, hinge tape, cant hardware.
- Pages show:
  - RMRC black-oxide lock nuts 10 pc: M3 $1.49 "In Stock", M5 $1.49 "Closeout". Two M3 packs are needed. https://www.readymaderc.com/collections/hardware/standoffs-fasteners-dampening/nuts
  - RMRC M3 screw pack $8.99 "In Stock". **It has no M3x14.** https://www.readymaderc.com/products/details/86832-rmrc-m3-hardware-pack-12-9-grade-7-screw-sizes-460-pcs-socket-head
  - Harbor Freight 5 min epoxy 0.34 oz $1.99: https://www.harborfreight.com/super-strong-quick-drying-epoxy-92665.html . 3 oz $9.99: https://www.harborfreight.com/quick-setting-epoxy-68386.html
  - RMRC DuBro hinge tape #916 $6.99, "Unavailable": https://www.readymaderc.com/products/details/dubro-electric-flyer-hinge-tape-15ft-pkg-number-916
  - RMRC 15 min epoxy 8 oz $19.99, "Backorder": https://www.readymaderc.com/collections/hardware/adhesives-and-tape/glue-and-epoxy
- Nuts 4.47 + small epoxy 1.99 + tape 6.99 = $13.45, still without the M3x14 screws.
- Fix: raise R05 `unit_usd` to at least 20.00 (EST), or price the M3x14 screws and a tape at a local shop. 20.00 is my estimate, not a read price.

### 5. R13 allowance is too small and the 0.5 mm cord was not found
- BOM says: $6.00 for 0.5 mm silicone cord 1 m and 8 small O-rings (size not given).
- Pages show:
  - 1.0 mm (not 0.5 mm) cord, $0.650/ft, minimum 20 ft = $13.00, 8,507 in stock: https://www.theoringstore.com/index.php?main_page=product_info&products_id=27504
  - 1 x 2 mm ID O-ring $0.130, minimum 50 = $6.50, 9,351 in stock, $10 minimum order: https://www.theoringstore.com/store/index.php?main_page=product_info&products_id=39516
  - Polymax smallest cord is 1.00 mm: https://www.polymax.co.uk/white-silicone-cord
- Total $19.50 plus shipping, $13.50 over.
- Decision: (a) confirm the 0.5 mm cord is still needed (the item text says the preload strips were removed, D-271, and the build guide only calls for an "O-ring strip"); if not, drop the cord and buy O-rings only. (b) If needed, find a 0.5 mm source. None found.

### 6. W09 allowance is too small
- BOM says: $2.00 for 1 mm silicone sheet, cut to 100 x 30 mm.
- Page shows: DoonX 1 mm natural $24.01, black $27.19; sheet size and stock not listed.
- Snippets only: LEMES 1 mm 12 x 19.7 in $14.99 (Walmart, page shows a robot check); Zoro 1/32 in 12 x 12 $11.35 to $13.15.
- Decision: find a scrap or local offcut (keeps $2), or raise `unit_usd` to about 15.00 (EST).

### 7. R11 lead allowance is slightly small
- Pages show: RotoMetals 1/64 in 1 x 1 ft $11.99 (about 0.4 mm; three layers make about 1.2 mm), "in stock". 1/16 in 1 x 1 ft $19.00 (about 1.6 mm), "in stock": https://www.rotometals.com/sheet-lead-1-16-4-lbs-sq-ft-1-x-1/ . Shipping is extra on both.
- No 1.3 mm sheet found.
- Decision: buy local fishing or roofing lead (keeps $10, not priced), or raise `unit_usd` to 12.00 plus shipping.

### 8. T10 is not proven
- Snippets only, pages refused: M8 x 1 m rod $3.45 plain (Zoro), $8.00 (Albany County Fasteners), $11.25 (Bolt Depot). Nuts about $0.12 each.
- Local purchase with the cheap rod fits $8.00. Mail order with shipping probably does not.
- Fix: none now. Price it at a local hardware store.

### 9. B04 is probably enough
- ServoCity 608-size bearings, 2 pack, $3.99, marked InStock in page data: https://www.servocity.com/8mm-id-x-22mm-od-non-flanged-ball-bearing-2-pack/
- National Balsa 1/4 x 12 x 12 birch ply $7.25 sale (regular $10.15), in stock.
- VXB single 608-2RS $7.77: https://vxb.com/products/skate-bearing-just-one-608-2rs . Adafruit 4 pack $6.95, out of stock: https://www.adafruit.com/product/1178
- 3.99 + 7.25 = $11.24, leaving $3.76 for M3 and M6 hardware. Shipping from two sellers is not covered.

### 10. W06 is enough
- Harbor Freight 0.2 oz $3.99. Second option: RMRC Mercury blue 10 ml $8.49 "In Stock" (over by $2.49): https://www.readymaderc.com/products/details/mercury-adhesives-blue-threadlocker-with-brush-in-cap

### 11. R01, G03, G04
- R01 ($45.00): Home Depot and Lowe's pages returned 403. Snippets only: 1 in x 4 x 8 XPS $17.68 to $30.98. With the $10 tape estimate that fits. Keep as EST.
- G03 ($25.00): the BOM has no part list, so adequacy cannot be checked. One 12 x 12 ply sheet is $7.25.
- G04 ($0.00): a foam-board outline for the hanging yaw test, cut from the leftover of the R01 foam sheet. It costs nothing because it uses offcut.

## Not read
| id | reason |
|---|---|
| V07, B03, T2, S2 | product page returned 503 (bare /dp/ form also 503) |
| R03, G05, T6, T7, T8, T9 | search page returned 503; no product is fixed in the BOM |
| R01 foam | homedepot.com 403, lowes.com 403 |
| T10 | boltdepot.com 403, zoro.com 403; Albany page showed no price |
| G02 and B04 Amazon route | not attempted product by product; the BOM names no Amazon product |

## Net price change
No line with a fixed BOM price was read, so the sum of (price change x qty) is over zero lines: $0.00.
**This does not mean prices are unchanged.** The allowance figures above are options, not price changes, and are not in the sum.

## Sources opened
- https://www.harborfreight.com/02-oz-removable-threadlock-96059.html : price 3.99
- https://www.harborfreight.com/hand-tools/measuring-marking/calipers-micrometer.html : caliper prices
- https://www.harborfreight.com/hand-tools/measuring-marking/thermometers-scales.html : IR and scale prices
- https://www.harborfreight.com/quick-setting-epoxy-68386.html : 9.99
- https://www.harborfreight.com/super-strong-quick-drying-epoxy-92665.html : 1.99
- https://www.sparkfun.com/load-cell-10kg-straight-bar-tal220.html : 12.95
- https://www.sparkfun.com/sparkfun-load-cell-amplifier-hx711.html : 4.95
- https://www.readymaderc.com/products/details/mercury-adhesives-blue-threadlocker-with-brush-in-cap : 8.49
- https://www.readymaderc.com/collections/hardware/adhesives-and-tape : tape, epoxy, threadlocker list
- https://www.readymaderc.com/collections/hardware/adhesives-and-tape/glue-and-epoxy : epoxy backorder
- https://www.readymaderc.com/collections/hardware/adhesives-and-tape/tape : no hinge tape listed there
- https://www.readymaderc.com/products/details/dubro-electric-flyer-hinge-tape-15ft-pkg-number-916 : 6.99, unavailable
- https://www.readymaderc.com/collections/hardware/standoffs-fasteners-dampening/nuts : lock nuts
- https://www.readymaderc.com/products/details/86832-rmrc-m3-hardware-pack-12-9-grade-7-screw-sizes-460-pcs-socket-head : 8.99
- https://www.rotometals.com/sheet-lead-1-64-1-lb-sq-ft-1-x-3 : 1/64 sizes and prices
- https://www.rotometals.com/sheet-lead-1-16-4-lbs-sq-ft-1-x-1/ : 19.00
- https://www.theoringstore.com/index.php?main_page=product_info&products_id=27504 : 1 mm cord
- https://www.theoringstore.com/store/index.php?main_page=product_info&products_id=39516 : O-ring
- https://www.polymax.co.uk/white-silicone-cord : cord sizes
- https://www.doonx.com/collections/silicone-rubber-sheet : 1 mm sheet prices
- https://www.nationalbalsa.com/collections/select-12x12-birch-plywood : 7.25
- https://www.servocity.com/8mm-id-x-22mm-od-non-flanged-ball-bearing-2-pack/ : 3.99
- https://vxb.com/products/skate-bearing-just-one-608-2rs : 7.77
- https://www.adafruit.com/product/1178 : 6.95, out of stock
- https://www.permatex.com/products/gasketing/gasket-makers/permatex-clear-rtv-silicone-adhesive-sealant/ : no price
- https://www.albanycountyfasteners.com/metric-zinc-threaded-rod-m8-125-x-1-meter-8408-026-0022/ : no price shown
- https://horizonhobby.com/product/electric-flyer-hinge-tape/DUB916.html : marked discontinued, no price
