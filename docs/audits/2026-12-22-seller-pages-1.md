# Seller page re-read, part 1 (T-294 P1-1, AM-450)

Read on 2026-12-22, about 18:15 to 18:35 (computer clock, CST). 15 BOM lines. Nothing was ordered. No account, cart, form or sign-in was used.
Method: WebFetch of each page, then a plain HTTP GET of the same RMRC pages to check price and stock in the page's own data. The two methods agreed on every price.
All BOM pages are on RMRC (readymaderc.com). "Base" below means https://www.readymaderc.com/products/details/ .

## Result in short

- 15 of 15 lines read. No BOM line is blocked.
- 2 prices went up: V03 +$5.16, W02 +$4.99. Goods +$10.15, with tax +$11.19.
- Budget margin goes from $16.29 to $5.10 (total $1,994.90).
- 4 of my lines are on backorder: V01, V04, V06, W03. RMRC holds a whole order until every item is in stock.
- P01 (motors) and W02 (charger) are now In Stock.

## Table

| id | item | seller | page read (base + ...) | BOM unit | read today | change | stock as shown | variant confirmed | note |
|---|---|---|---|---|---|---|---|---|---|
| P01 | X2216 V3 880KV short shaft, qty 4 | RMRC | sunny-sky-x2216-brushless-motor-short-shaft-880kv | 22.99 | 22.99 | 0 | "In Stock" | yes (84776, SS-XV3-X2216-S-880-V3) | Was backorder. X mount, screws and prop adapter included. |
| P02 | APC 9x4.5MR 4-pack | RMRC | 86771-apc-multirotor-9x4-5-2-blade-4-pack-with-adapter-rings | 9.40 | 9.40 | 0 | "In Stock" | yes (APC09045MRB4) | 2 MR + 2 MRP + adapter rings. |
| P04 | SpeedyBee BLS 35A Mini V2 | RMRC | 86873-speedybee-bls-35a-mini-v2-20x20-4-in-1-esc | 46.11 | 46.11 | 0 | "In Stock" | yes (SB-BLS35A-V2) | Firmware still shown as BLHeli_S J-H-40. |
| W02 | ToolkitRC M6AC charger | RMRC | 86179-toolkitrc-m6ac-charger | 63.34 | **68.33** | **+4.99** | "In Stock" | yes (86179) | Was backorder. |
| W03 | TBS LiPo bag, qty 2 | RMRC | tbs-lipo-battery-bag | 7.61 | 7.61 | 0 | **"Backorder"**, "Availability Date: December 2026" (estimate) | yes (A-SAFE-LIBAG, 23 x 30 cm) | Page data date is 2026-12-21, already past. |
| W05 | Heat-shrink kit 500 pc | RMRC | rmrc-heat-shrink-tube-kit-case-500-pieces | 6.49 | 6.49 | 0 | "In Stock" | yes (HST-KIT, 84423) | BOM URL is the wrong page. See finding 6. |
| W08 | STRIX strap 20 x 300 mm, 2 pcs | RMRC | strix-battery-strap-20-300-mm-2pcs | 1.99 | 1.99 | 0 | "Only 4 left" | yes (STX-170064) | Low stock. Qty 1 pack needed. |
| V01 | RadioMaster Pocket ELRS, Charcoal, M2 | RMRC | 85660-radiomaster-pocket-radio-controller-expresslrs-elrs-2-4ghz-charcoal-mode-2 | 76.99 | 76.99 | 0 | **"Backorder"**, "Availability Date: January 2027" (estimate) | yes (BR0157.0054-M2) | Page data date 2027-01-17. |
| V02 | RadioMaster RP3 V2 RX | RMRC | 85670-radiomaster-rp3-expresslrs-2-4ghz-nano-receiver-v2 | 23.53 | 23.53 | 0 | "In Stock" | yes (HP0157.RX-RP3-V2) | 2 antennas and CRSF wire included. |
| V03 | Holybro Kakute H743-Wing | RMRC | 87185-holybro-kakute-h743-wing-flight-controller | 129.01 | **134.17** | **+5.16** | "In Stock" | yes (model 11063) | No sale price shown. |
| V04 | TBS M10Q GPS + compass | RMRC | 86501-tbs-m10q-gps-receiver-with-glonass | 19.76 | 19.76 | 0 | **"Backorder"**, "Availability Date: January 2027" (estimate) | yes (A-BEIT-252Q, QMC5883, 13.5 g); connector unclear | Page data date 2027-01-05. |
| V05 | RMRC MS4525 airspeed + pitot | RMRC | rmrc-digital-air-speed-sensor-pixhawk-ii-2 | 59.99 | 59.99 | 0 | "In Stock" | yes (RMRC-PIX-AIR-SEN, MS4525DO) | Pitot, 0.5 m tube, JST-GH cable included. |
| V06 | 2 x 18650 cells, 2-pack | RMRC | sony-vtc6-18650-3000mah-30a-10c-2pcs | 14.99 | 14.99 | 0 | **"Backorder"**, "Availability Date: January 2027" (estimate) | yes (title says VTC6M; model field says VTC6; 85828) | BOM has no URL. Page data date 2027-01-09. Flat or button top not stated. |
| M01 | EMAX ES3054HV servo, qty 2 | RMRC | 85975-emax-es3054-hv-high-voltage-17g-metal-gear-digital-servo | 13.99 | 13.99 | 0 | "In Stock" | yes (ES3054HV) | 20.5 g, 3.4 / 4.7 kg.cm. Page text also names "ES09MD HV" (seller copy error). |
| M02 | DuBro 2-56 Kwik-Link rod, qty 2 packs | RMRC | dubro-kwik-link-on-12-2-56-rod-1-pkg- | 1.89 | 1.89 | 0 | "In Stock" | yes (Model 108, 1 per pack) | |

## Findings, most serious first

### 1. RMRC will hold the whole order for backordered items (affects the schedule)
- Page shows (https://www.readymaderc.com/pages/shipping-returns): "Orders containing out-of-stock or backordered items cannot be split and will be held until all items are available. Place separate orders if you want in-stock items sooner."
- BOM says: V01, V04, V06, W03 and the in-stock parts are one RMRC ship group.
- Effect: one RMRC order with these four lines would hold motors, FC and ESC until mid January 2027 or later. The dates are automatic estimates.
- Fix (team decision):
  - a) Change V01 to the in-stock radio (finding 2). Then only V04, V06 and W03 are backordered. Put those three in a second RMRC order. **Cost: the second order is small (about $50 goods) and may pay shipping.** RMRC publishes no rate. Free shipping applies only when the lowest rate is under 5 % of the order total (about $2.50 here), so expect to pay. This could be more than the $5.10 margin.
  - b) One order, wait for everything. $0 extra. Delivery is not before about mid January; go/no-go is 2027-01-29.
  - c) Drop the backordered lines from RMRC and buy them elsewhere (findings 3 to 5).
- Also: the free shipping is a promotion. The buyer must tick "Shipping Discount" or enter the code shippingdiscount at checkout. The BOM counts RMRC shipping as $0. That is right only if this applies.

### 2. V01 transmitter is still on backorder; an in-stock Pocket exists at the same price
- Page shows: Charcoal Pocket ELRS $76.99, "Backorder", January 2027.
- Also read: Pocket **Crush** Edition ELRS 2.4 GHz, Blue, Mode 2, $76.99, **"In Stock"**, model BR0157.0091-BLU: base + 86042-radiomaster-pocket-crush-edition-radio-controller-expresslrs-elrs-2-4ghz-blue-mode-2 . Takes 2 x 18650, not included. Has built-in ELRS 2.4 GHz and Hall gimbals. The page does not state the switch count (the standard page does not either).
- The Slate Grey Crush is on backorder. Do not pick it.
- Recommended fix, $0 change: V01 item -> "Radiomaster Pocket Crush Edition ELRS TX (Blue, Mode 2)"; source_url -> the Crush page above; date_checked -> 2026-12-22. Same change in ORDER-1.csv line O1-13. Before ordering, check the switch layout in the maker's manual.
- Other options:
  - Wait for Charcoal: $0, January 2027 estimate.
  - RadioMaster's own store (https://radiomasterrc.com/products/pocket-radio-controller-m2), Charcoal / ELRS / FCC, $71.50, marked available today (store product data). Shipping cost, ship-from and import charge: not read (no shipping policy page found, 404). The 2026-12-21 file estimates net about +$4.66 with a new shipping group.

### 3. V06 cells are on backorder and the BOM has no URL
- Page shows: $14.99, "Backorder", January 2027.
- BOM says: source_url "—", date_checked 2026-11-29.
- Fix: source_url -> https://www.readymaderc.com/products/details/sony-vtc6-18650-3000mah-30a-10c-2pcs ; date_checked -> 2026-12-22. Same URL in ORDER-1.csv line O1-14.
- Decision: the radio cannot run without cells, so an in-stock radio (finding 2) still waits for these.
  - a) Wait for RMRC: $14.99, January 2027 estimate.
  - b) Molicel P28A at 18650batterystore.com: $7.99 each per the 2026-11-29 BOM note. **Not re-read: HTTP 429 today.** Adds a new shipping group.
  - c) Buy two cells from another seller: not read.

### 4. V04 GPS changed from In Stock to Backorder
- Page shows: $19.76, "Backorder", January 2027.
- BOM note says: "In Stock" (2026-11-15).
- TP-1 and TP-2 do not need the GPS (ORDER-1.csv O1-18). Recommended: keep the part, order it apart from the in-stock parts, or move it to a later order.
- Alternatives read today at RMRC:

| Part | price | change (with tax) | stock | connector | size, mass |
|---|---|---|---|---|---|
| NewBeeDrone M10Q (86995-newbeedrone-m10q-micro-gps-module-with-compass), QMC5883 | 19.99 | +0.23 (+0.25) | In Stock | JST 0.8 mm 6-pin | 17 x 12 x 5 mm, 2.16 g without harness |
| RMRC SAM-M10Q-5883 (86750-rmrc-gps-and-compass-module-m10q-5883) | 24.99 | +5.23 (+5.77) | In Stock | JST-SH 1.0 mm 6-pin + solder pads | about 23 x 23 x 4 mm, about 7.5 g |
| Foxeer M120Q V2 (86505-foxeer-m120q-gps-and-compass-module-m10q-5883) | 20.68 | +0.92 (+1.01) | BackOrder (page data 2026-12-26) | not read | not read |
| Foxeer M10Q-250 V2 (86863-foxeer-m10q-250-gps-w-5883-compass) | 20.68 | +0.92 (+1.01) | OutOfStock | not read | not read |

  A swap changes the CAD (size and mass). The RMRC SAM module does not fit the $5.10 margin.
- Connector problem in the BOM note: it says "check it mates the Kakute Wing Mini GPS port (JST-SH 6-pin ASSUMED)". The FC is now the H743-Wing, and its page lists a **JST-GH** harness for CAN, GPS and I2C. The TBS page states no connector. Fix the V04 note and check the TBS plug against the H743-Wing manual. A re-crimped or adapted lead may be needed.

### 5. W03 LiPo bags are on backorder
- Page shows: $7.61, "Backorder", December 2026 (data date 2026-12-21, passed). BOM says verified, no stock note.
- Needed before the first charge (ORDER-1.csv O1-06). The ammo can (W04) does not replace it in the BOM.
- Decision: a) wait (second order); b) buy two bags locally or from another seller (price not read). A RMRC search for another LiPo bag showed only this one.

### 6. W05 source_url points to the wrong product
- BOM URL: base + premium-silicone-wire-14ga-red-1m . That page is 14 AWG wire, $1.99. The BOM dropped that wire (AM-071).
- The kit is on base + rmrc-heat-shrink-tube-kit-case-500-pieces : $6.49, In Stock.
- Risk: a buyer following the link orders wire and no heat shrink.
- Fix: source_url -> https://www.readymaderc.com/products/details/rmrc-heat-shrink-tube-kit-case-500-pieces (BOM-A.csv W05 and ORDER-1.csv O1-08); date_checked -> 2026-12-22.

### 7. V03 flight controller price went up $5.16
- Page shows $134.17. BOM says $129.01 (2026-11-21).
- Fix: V03 unit_usd 129.01 -> 134.17; date_checked -> 2026-12-22. ORDER-1.csv O1-16 the same.

### 8. W02 charger: price up $4.99, now in stock
- Page shows $68.33, "In Stock". BOM says $63.34, backorder, December 2026.
- Fix: W02 unit_usd 63.34 -> 68.33; date_checked -> 2026-12-22; note: now in stock. ORDER-1.csv O1-05 the same.

### Order totals after findings 7 and 8
- BOM total $1,983.71 -> $1,994.90. Margin $16.29 -> **$5.10** (10.15 x 1.1025 = 11.19). Shipping and crash reserve unchanged (arithmetic; bom_a.py was not run).
- ORDER-1: goods 820.94 -> 831.09, tax 84.15 -> 85.19, total $926.51 -> $937.70.
- Other lanes' price changes come on top of this. The margin may be used up.

### 9. Smaller items
- P01: now In Stock. BOM and ORDER-1.csv notes still say backorder. Update the notes. No BOM spare, so order all 4 together.
- W08: "Only 4 left". Order early.
- V06 page title says VTC6M; its model field says VTC6. The body says VTC6M (US18650VTC6 / 6M).
- No page read showed "discontinued", a replacement model or a minimum quantity.

## Not read

- No BOM line of mine was left unread.
- https://18650batterystore.com/products/molicel-p28a (V06 fallback): HTTP 429 Too Many Requests, three tries. Same for /products/sony-vtc6.
- https://radiomasterrc.com/pages/shipping-policy and /policies/shipping-policy: HTTP 404.
- RMRC domestic shipping rates: the shipping page states no dollar rate.

## Sum of price change x qty (my 15 lines)

W02 +4.99 x 1 = +4.99. V03 +5.16 x 1 = +5.16. All others 0.
**Net +$10.15 goods (+$11.19 with 10.25 % tax).**
