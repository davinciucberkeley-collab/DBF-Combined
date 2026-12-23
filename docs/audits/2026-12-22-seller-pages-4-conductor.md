# Seller pages, part 4: the lines the three scouts could not read (T-294, conductor's own reads)

Read on 2026-12-22, about 19:00 CST, in the desktop app's browser pane. Nothing was ordered. No account, cart, form or sign-in.

| id | item | seller | page | BOM unit | read today | stock as shown | result |
|---|---|---|---|---|---|---|---|
| W01 | RDQ Series 4S 2800 mAh 100C XT60 (qty 2) | RaceDayQuads | https://www.racedayquads.com/products/rdq-series-11-1v-4s-2800mah-100c-lipo-battery-xt60 | 54.99 | 54.99 | **"Sold Out"** (page data: OutOfStock, SKU G25011CN1Z; no restock date shown) | price unchanged, **not buyable today** |
| W07 | M22759/32-18-4 wire (20 ft) | Wiremasters | https://www.wiremasters.com/m22759-32-18-4 | 0.31 | 0.31 / ft (1 to 249 ft) | "IN STOCK", minimum 1 | unchanged |
| W04 | 0.30 cal metal ammo can 57767 | Harbor Freight | https://www.harborfreight.com/30-cal-metal-ammo-can-57767.html | 13.99 | 13.99 (member-only deal 9.99, expires 12/31) | page data InStock | unchanged |
| T1 | 6061 bar 2 x 2.5 x 12 in | Zoro | https://www.zoro.com/zoro-select-flat-al-6061-2-x-2-12-in-1-ft-61f2x25-12/i/G0529051 | 43.29 | not read | not read | HTTP 403 in the browser pane too |
| T11 | 6061 bar 1 x 4 x 12 in | Zoro | https://www.zoro.com/zoro-select-flat-stock-al-6061-1-x-4-in-1-ft-61f1x4-12/i/G0792933 | 33.69 | not read | not read | HTTP 403 |
| S1 | silicone sheet 30A 1/4 x 6 x 6 in | Zoro | (BOM URL) | 10.19 | not read | not read | not tried after two 403s on the same site |
| V07, R03, G05, B03, T2, T6, T7, T8, T9, S2 | ten Amazon lines | Amazon | — | 158.75 together | not read | not read | the browser pane is not allowed to open amazon.com |

Notes
- W01 page text: "Regular price $54.99 ... Sold Out"; three structured-data blocks all say `OutOfStock`. Pack data on the page: 107 x 33 x 46 mm, 270 g (+/- 1 %), XT60 lead 80 mm, JST-XH balance lead.
- W07: scout P1-2 saw no price by page fetch; the rendered page shows the price table (1 ft $0.31, 250 ft $0.29, 500 ft $0.28).
- Still to be read by a person before ordering: T1, T11, S1 (Zoro) and the ten Amazon lines. Six of the Amazon lines have no fixed product (search-page URLs): R03, G05, T6, T7, T8, T9.
