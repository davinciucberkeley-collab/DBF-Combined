# BOM unverified lines check, 2026-12-08 (T-149b)

Source list: `redesign/qp/A/BOM-A.csv`, rows with status `unverified` (20 rows). BOM-A.csv was not edited.

## Summary

20 unverified lines. 3 lines were read on a live vendor page today (W07, R16, S2): 2 prices confirmed (R16 $14.50, S2 $7.38), 1 changed (W07: no price on the BOM's Wiremasters page; the only live per-foot price read, from YourSpec for the red -2 colour, is $1.312/ft at 1 ft and for 20 ft against $0.31/ft in the BOM). 4 lines have a product URL or product name but the page could not be read (V07 Amazon 503 and camelcamelcamel 403; S1 Zoro 403; B03 Amazon 503; W07 prices only via another vendor). 13 lines are EST allowances with no single purchasable product (shipping-like allowances, local hardware, test gear); no real quote is possible without a product choice, and none was invented. Net change in total cost for read lines only = sum of (new unit - BOM unit) x (qty + spares): W07 +$20.04 (20 ft x +$1.002/ft, YourSpec red; vendor differs from the BOM's Wiremasters), R16 $0.00, S2 $0.00, net **+$20.04**. BOM margin is $8.44, so this one change would exceed the margin if the BOM adopted it; Wiremasters or AWC quote at 20 ft would likely be lower (AWC bulk price was only seen as a search snippet, and the AWC page itself shows no price).

## Table

| id | item (short) | vendor | BOM unit $ | page unit $ today | stock | qty+spares | line delta $ | URL read | spec differences / notes |
|---|---|---|---|---|---|---|---|---|---|
| W06 | Threadlocker | Local | 6.00 | not read (no URL, EST) | — | 1+0 | — | none | EST allowance; no product named. Quote possible once a product is chosen (e.g. one tube at a hardware vendor). |
| W07 | ETFE wire M22759/32-18, 20 ft | Wiremasters | 0.31/ft | Wiremasters: no price shown (MFT unit, quote only). YourSpec red -2: $1.312/ft at 1 ft, $1.246 at 25 ft, $0.425 at 100 ft. Wirecare red -2 page: "$1.12 each for a 10 ft cut" (ambiguous whether per cut or per foot) | Wiremasters 52,663 ft in stock (AZ 42,645; TN 9,910), min 1 ft, mfr lead time 154 d; YourSpec in stock but can be backordered | 20+0 | +20.04 (YourSpec 1 ft tier, $1.312) | https://www.wiremasters.com/m22759-32-18-4 ; https://shop.yourspec.com/product/milspec/m22759-32-wire/m22759-32-red-18-gauge/ ; https://www.awcwire.com/product/m22759_32-18 ; https://www.wirecare.com/products/tefzel-mil-spec-hookup-wire-18-awg-red | $0.31/ft is NOT supported by any page read. Spec matches BOM (18 AWG, 19/30 tinned copper, XL-ETFE, 150 C, OD 0.058-0.062 in = 1.47-1.57 mm, max 6.23 ohm/1000 ft = 6.23 mohm/m per AWC page; BOM text says 20.4 mohm/m, which does not match the AWC page figure; check which is per 1000 ft vs per m). Colour suffix matters (-4 on the Wiremasters URL, -2 red at YourSpec). Wiremasters quote and Wirecare cut price needed. |
| W09 | Anti-slip silicone sheet 1 mm | Amazon | 2.00 | not read (no URL) | — | 1+0 | — | none | EST; no product page. Product not located today. |
| V07 | SanDisk Ultra 32 GB microSDHC SDSQUA4-032G-GN6MA | Amazon | 21.30 | not read: Amazon 503, camelcamelcamel 403, Staples 403 | — | 1+0 | — | none | Search snippets only (not page reads): part number SDSQUA4-032G-GN6MA listed with adapter by RS/SHI; GN6MN suffix (Best Buy) is card only; eBay snippet US $34.00. BOM $21.30 is a third-party high price; Amazon-sold price not confirmed. |
| R01 | Foam, tape, glue (wing/fin core) | Local | 45.00 | not read (no URL, EST) | — | 1+0 | — | none | EST allowance; real quote possible per item (FOAMULAR sheet at a home-improvement store). |
| R05 | Fasteners, epoxy, hinge tape, cant hardware | Amazon | 10.00 | not read (no URL, EST) | — | 1+0 | — | none | EST multi-item allowance; quote needs a part list per supplier. |
| G02 | Load cell + HX711, IR thermometer, scale, caliper, knife-edge | Amazon | 45.15 | not read (no URL, EST) | — | 1+0 | — | none | EST bundle of several products; SparkFun HX711 amp listed at $11.50 in a search snippet only. |
| G03 | Thrust-stand and yaw-rig parts (wood, hardware) | Local | 25.00 | not read (no URL, EST) | — | 1+0 | — | none | EST local allowance. |
| G04 | Foam-board planform for yaw test | Local | 0.00 | not read (no URL, EST) | — | 1+0 | — | none | $0 by design (cut from R01 foam). |
| G05 | Handheld anemometer + pole | Amazon | 12.99 | not read (Walmart page returned a robot check; Amazon not tried) | — | 1+0 | — | none | Search snippets only: basic units around $11-20, 0-30 m/s typical. No product page read. |
| B03 | 1 kgf bar cell + HX711 | Amazon | 17.00 | not read: Amazon B0F52QCK3T 503 | — | 1+0 | — | https://www.amazon.com/dp/B0F52QCK3T (503) | SparkFun TAL221 URL tried: 404. Search snippet (not a page read) lists SparkFun 5 kg TAL220B at $15.50, 10 kg TAL220 at $12.95, HX711 amp $11.50; no 1 kg bar cell found at SparkFun. |
| B04 | Bench fixture: 608 bearings, plywood, M3/M6 hardware | Amazon | 15.00 | not read (no URL, EST) | — | 1+0 | — | none | EST multi-item allowance. |
| R11 | Lead sheet 1.3 mm + PETG | Local | 10.00 | not read (no URL, EST) | — | 1+0 | — | none | EST; price not looked up. Local fishing/roofing lead; real local quote possible. |
| R12 | Silicone damping fluid 35,000 cSt | Amazon | 15.00 | not read (Adrenaline RC 50,000 cps page returned 429) | — | 1+0 | — | none | Search found NO 35,000 cSt RC diff fluid listing. Nearest sold: 30,000 cSt (Team Associated 5457, eBay snippet) and 50,000 cSt (Ultimate Racing, 60 ml). Design grade changes with the product (50,000 cSt failed the servo torque factor per BOM note). |
| R13 | Silicone cord 0.5 mm 1 m + 8 O-rings | Amazon | 6.00 | not read (no URL, EST) | — | 1+0 | — | none | EST; not searched. |
| T10 | Lever-rig hardware (M8 rod, bolts, nuts) | Local | 8.00 | not read (no URL, EST) | — | 1+0 | — | none | EST local allowance. |
| R16 | CF tube 10x8 mm 1 m (3K) | RMRC | 14.50 | 14.50 (3K matte, 10 mm x 8 mm, 1 m); standard carbon $11.44 | In stock (both) | 2+0 | 0.00 | https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes | Confirmed. Page shows no bulk price for either tube. Plain carbon at $11.44 would save $6.12 for 2 tubes but is a different (non-3K) product. |
| S1 | Silicone sheet 30A 1/4 in 6x6 in, E-James 2830-1/4P | Zoro | 10.19 | not read: Zoro page 403 | — | 1+0 | — | https://www.zoro.com/e-james-sheet-rubber-14-6-x-6-silicone-30-2830-14p-2830-14p/i/G7934115/ (403) | Search-result snippet only (not a page read): $10.19, 1/4 x 6 x 6 in, Shore 30A, ASTM D2000 BC. Same search showed $10.89 for a second Zoro listing (G622438424, shape listed as strip, origin Korea) and $14.19 for the adhesive-backed 2830-1/4PTAPE (different SKU, G122437194). |
| S2 | Permatex Clear RTV 80050, 3 oz | Amazon (BOM) / SkyGeek page | 7.38 | 7.38 (sale price at SkyGeek; 12+ $7.26) | In stock (no count) | 1+0 | 0.00 | https://skygeek.com/permatex-clear-rtv-silicone-adhesive-sealant.html | Confirmed at SkyGeek (SGP145402, mfr PER80050). BOM ship group says Amazon, but the confirmed price is SkyGeek's, so adding SkyGeek as a shipment or finding it on an already-used vendor is open. 3 oz tube only size. |

## Needs a decision

- W07 (ETFE wire): no verified price at the BOM vendor. Read prices at YourSpec are about 4x the BOM $0.31/ft ($1.312/ft at 20 ft, red). Request a Wiremasters or AWC quote (AWC: 800-472-4655 per its page) for 20 ft, or accept about +$20. Also reconcile the BOM resistance figure (20.4 mohm/m) with the AWC page (6.23 ohm per 1000 ft).
- R12 (damping fluid): 35,000 cSt not found as a retail RC product; choose 30,000 cSt or 50,000 cSt, or a specialty silicone supplier. Affects the damper design (grade is set by flutter analysis).
- B03 (1 kgf bar cell): the Amazon page was unreadable and no 1 kg bar cell was found at SparkFun; an alternative capacity (5 kg TAL220B) changes resolution.
- S2 (RTV): confirmed at SkyGeek only; the BOM puts it in the Amazon group at $0 shipping. Decide vendor and shipping.
- V07, S1, G05: could not be read today (Amazon 503 / Zoro 403 / Walmart robot check); retry from a browser before ordering.

## Sources opened (fetched pages)

- https://www.wiremasters.com/m22759-32-18-4 : stock 52,663 ft, min 1 ft, no price, lead time 154 d
- https://www.awcwire.com/product/m22759_32-18 : specs (OD, resistance, 18 AWG 19/30), no price
- https://shop.yourspec.com/product/milspec/m22759-32-wire/m22759-32-red-18-gauge/ : price breaks $1.312 to $0.349/ft
- https://www.wirecare.com/products/tefzel-mil-spec-hookup-wire-18-awg-red : $1.12 for a 10 ft cut (ambiguous)
- https://skygeek.com/permatex-clear-rtv-silicone-adhesive-sealant.html : $7.38, in stock
- https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes : $11.44 and $14.50, in stock
- Failed to open: Amazon B0F52QCK3T (503), Amazon B08GY9NYRM (503), camelcamelcamel B08GY9NYRM (403), Zoro G7934115 (403), Staples SanDisk (403), Walmart anemometer (robot check), Adrenaline RC (429), SparkFun TAL221 (404)
- Web searches (snippets only, not page reads): E-James 2830-1/4P, M22759/32-18 price, 35,000 cSt diff fluid, SanDisk part number, handheld anemometer, SparkFun load cell/HX711
