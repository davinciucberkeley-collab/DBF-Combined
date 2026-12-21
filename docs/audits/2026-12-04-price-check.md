# Order-week price and stock check, 2026-12-04 (T-123d)

Scope: the 19 BOM lines marked unverified, U or EST (flag or status, `redesign/qp/A/BOM-A.csv`), plus the long-lead lines P01, V06, R15, R16 and S1. Each vendor page given in the BOM was opened with WebFetch on 2026-12-04. WebSearch was used once, to find the V06 product page (the BOM gives "—" as its URL). No account, cart or form was touched. BOM-A.csv and bom_a.py were not edited.

Reading rule: "—" means not read, with the reason in the Note column. No price was estimated.

## 1. Table

| ID | Item | BOM $ (unit x qty) | Page price today | Stock | Stated lead time | Shipping (page) | URL opened | Change vs BOM | Note |
|---|---|---|---|---|---|---|---|---|---|
| P01 | SunnySky X2216 V3 880KV short shaft, 4 | 22.99 x 4 | $22.99 | In Stock (BOM note of 2026-11-21 said BACKORDER) | not stated | not stated; banner "FAST SHIPPING FROM OHIO" | https://www.readymaderc.com/products/details/sunny-sky-x2216-brushless-motor-short-shaft-880kv | 0.0 % | Stock moved from backorder to in stock on the page. Model SS-XV3-X2216-S-880-V3 matches. |
| V06 | 2 x 18650 cells (Sony VTC6M 2-pack) | 14.99 x 1 | $14.99 | Backorder | "Availability Date: December 2026" | Stand-alone battery +$0.00 (fee line, no shipping figure) | https://readymaderc.com/products/details/sony-vtc6-18650-3000mah-30a-10c-2pcs (found by WebSearch; BOM URL is "—") | 0.0 % | Price and backorder match the BOM note. Product name on page "VTC6M"; model field "Sony-VTC6-18650". |
| R15 | CF tube 25x23 mm 1 m (Carbonwebshop) | 50.09 x 1 (EUR 45.58 x 1.0990, ECB 2026-11-20) | EUR 45.58 incl. VAT = $49.23 at ECB 1.0801 (USD per EUR, dated 4 Dec 2026) | not stated (Add to cart button only) | not stated | not stated (BOM EST $25.00) | https://www.carbonwebshop.com/carbon-fiber-tubes/high-performance-tubes/high-performance-tube-25x23x1000mm | -1.7 % (FX only; EUR price unchanged) | Article CBU 2523 1005 TG. The USD figure is computed here with the ECB rate, not a vendor USD price. Whether VAT is removed for a US buyer is not stated. |
| R16 | CF tube 10x8 mm 1 m, 2 pcs (BOM uses RMRC 3K 86694) | 14.50 x 2 | $14.50 (3K listing 86694) | In Stock | not stated | not stated (banner only) | https://www.readymaderc.com/products/details/86694-3k-carbon-fiber-tube-10mm-x-8mm-1m-long-matte ; BOM category page https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes | 0.0 % | Standard (non-3K) 10x8 listing at $11.44 is In Stock, with bulk tiers 5+ $10.87, 10+ $10.30, 25+ $9.72 (https://www.readymaderc.com/products/details/carbon-fiber-tube-10mm-x-8mm-1m-long). Product choice, not a price move: the standard tube would save $6.12 for 2. |
| S1 | Sorbothane 30D sheet (eBay 115047919336) | 14.98 x 1 + eBay shipping 8.95 (BOM) | — | — | — | — | https://www.ebay.com/itm/115047919336 | — | Blocked: HTTP 403. Not re-searched. |
| W07 | ETFE wire M22759/32-18, 20 ft | 0.31 x 20 ft (EST, snippet) | — | IN STOCK, 54,663 ft listed | Manufacturer lead time 154 days; international stock may take up to 3 weeks | not stated | https://www.wiremasters.com/m22759-32-18-4 | — | Read, but the unit-price field and volume pricing are blank. The page is inconsistent: "in stock" against a 154-day manufacturer lead time. Price unresolved. |
| V07 | microSD SanDisk Ultra 32 GB | 21.30 x 1 (EST, 2026-10-04 snippet) | — | — | — | — | https://camelcamelcamel.com/product/B08GY9NYRM (HTTP 403); https://www.amazon.com/SanDisk-Ultra-microSDHC-Memory-Adapter/dp/B08GY9NYRM (HTTP 503) | — | Both blocked. |
| T11 | 6061 flat bar 1 x 4 x 12 in (Zoro 61F1X4-12) | 33.69 x 1 | — | — | — | — (BOM cart estimate $5.99) | https://www.zoro.com/zoro-select-flat-bar-stock-aluminum-4-in-over-w-61f1x4-12/i/G0792933/ | — | Blocked: HTTP 403. Line is flagged U but its status is verified. |
| B03 | 1 kgf bar cell + HX711 | 17.00 x 1 | — | — | — | — | https://www.amazon.com/dp/B0F52QCK3T | — | Blocked: HTTP 503. |
| W06 | Threadlocker | 6.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| W09 | Silicone anti-slip sheet 1 mm | 2.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| R01 | Foam, tape, glue (FOAMULAR 150) | 45.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| R05 | Fasteners, epoxy, hinge tape, cant hardware | 10.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| R11 | Lead sheet 1.3 mm + PETG | 10.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| R12 | Silicone damping fluid 35,000 cSt | 15.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| R13 | Silicone cord and O-rings | 6.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| G02 | Load cell + HX711, IR thermometer, scale, caliper | 45.15 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| G03 | Thrust-stand and yaw-rig parts (wood, hardware) | 25.00 x 1 | — | — | — | — | none in BOM | — | Local; no URL; not searched. |
| G04 | Foam-board planform (cut from R01) | 0.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| G05 | Handheld anemometer + pole | 12.99 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| B04 | Bench fixture: 2 x 608 bearings, plywood, hardware | 15.00 x 1 | — | — | — | — | none in BOM | — | No vendor URL; not searched. |
| T10 | Lever-rig hardware (M8 rod, bolts, nuts) | 8.00 x 1 | — | — | — | — | none in BOM | — | Local; no URL; not searched. |

## 2. Totals (lines with a page price read today)

Lines priced: P01, V06, R15, R16 (W07 was read but has no price).

| Basis | BOM $ | Page $ | Difference |
|---|---|---|---|
| P01 (4 x 22.99) + V06 (14.99) + R15 (50.09 / 49.23) + R16 (2 x 14.50) | 186.04 | 185.18 | -0.86 (-0.5 %) |

Computed from the read lines only, using the bom_a.py formulas by hand (tax 10.25 % on goods; crash reserve uses the R15 unit price in its tube set; the other 53 lines stay at BOM prices):

- Goods: -0.86. Spend (with tax): -0.95.
- Crash reserve: -0.95 (R15 is in the reserve tube set).
- Total change: -1.90, so the margin moves from $2.35 to about $4.25 (+1.90).
- This is not a full re-run of bom_a.py. No other line was changed.

## 3. Still unverified

- Of the 19 unverified lines (flag U/EST or status unverified; $322.31 at qty x unit; bom_a.py reports 18 and $288.62 because it excludes T11, which is flagged U but has status verified), 1 was priced today (R16). 18 remain unverified.
- Among the 18: 13 have no vendor URL in the BOM (not searched); 4 are blocked (S1, V07, T11, B03); 1 was read but has no price (W07).

## 4. Price moves above 10 %

None among the priced lines. Largest move: R15 at -1.7 % (FX only, EUR price unchanged).

## 5. Other findings

- P01 changed from backorder (BOM note, 2026-11-21) to In Stock on the page today.
- V06 is still on backorder, with an availability date of December 2026.
- R15 has no stated stock, lead time or US shipping.
- W07 page conflicts (in stock vs 154-day lead) and shows no unit price.

## 6. Sources opened (2026-12-04)

- https://www.readymaderc.com/products/details/sunny-sky-x2216-brushless-motor-short-shaft-880kv: P01 price, stock, shipping banner.
- https://www.carbonwebshop.com/carbon-fiber-tubes/high-performance-tubes/high-performance-tube-25x23x1000mm: R15 EUR price incl. VAT, no stock or shipping stated.
- https://www.wiremasters.com/m22759-32-18-4: W07 stock 54,663 ft, lead 154 days, no unit price.
- https://www.readymaderc.com/products/details/86694-3k-carbon-fiber-tube-10mm-x-8mm-1m-long-matte: R16 3K price $14.50, In Stock.
- https://www.readymaderc.com/products/details/carbon-fiber-tube-10mm-x-8mm-1m-long: standard 10x8 $11.44 and bulk tiers.
- https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes: category listing (R16 BOM URL), read via WebFetch.
- https://readymaderc.com/products/details/sony-vtc6-18650-3000mah-30a-10c-2pcs: V06 price $14.99, Backorder, availability December 2026.
- https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html: USD per EUR 1.0801, dated 4 Dec 2026 (as reported by the fetch summary).
- Blocked, opened with HTTP error: https://www.ebay.com/itm/115047919336 (403); https://camelcamelcamel.com/product/B08GY9NYRM (403); https://www.amazon.com/SanDisk-Ultra-microSDHC-Memory-Adapter/dp/B08GY9NYRM (503); https://www.amazon.com/dp/B0F52QCK3T (503); https://www.zoro.com/zoro-select-flat-bar-stock-aluminum-4-in-over-w-61f1x4-12/i/G0792933/ (403); https://www.zoro.com/zoro-select-flat-bar-stock-aluminum-25-in-over-w-61f2x25-12/i/G0529051/ (403, T1, out of scope, read in error for a verified line).
- WebSearch "readymaderc Sony VTC6M 18650 2 pack 3000mAh price": used only to find the V06 product URL; results were snippets, not used as prices.
