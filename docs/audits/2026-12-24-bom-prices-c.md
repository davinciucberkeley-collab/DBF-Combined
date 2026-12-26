# BOM price scout (T-331c, AM-458, decisions D3 and D5)

Read on 2026-12-24. Nothing was ordered. No account, cart, form or sign-in was used. Nothing in the repo was changed except this file.
"read" = the seller's page was fetched in this run (WebFetch or plain HTTP GET). "snippet" = search result text only, not a page read.
Savings are per BOM line x quantity, before the 10.25 % tax. `bom_a.py` was not run.

## Result in short

1. **Best safe move (no design change): buy the radio, cells and charger from motionrc.com.** Charcoal Pocket ELRS $76.99 (HP0157-0054-M2), RadioMaster 18650 2-pack $13.39, ToolkitRC M450 charger $39.99: $130.37, over MotionRC's $99 free-shipping line. All three show InStock. Saving against the BOM (V01 + V06 + W02 = $160.31): **$29.94 goods, $33.01 with tax**. It also removes the two backorders V01 and V06.
2. Larger saving that is **not** recommended without a team view: ToolkitRC C4 $25.08 (saves $43.25) has no storage-charge mode in its manual.
3. Largest saving found at all: a TBS Lucid H7 Wing FC at $79.05 (saves $55.12), but it needs a redraw and new mount and vibration work.
4. No cheaper in-stock item was confirmed for G01, V04, V05, T1, T11 or R15.

## 1. Published shipping rates

| Seller | Rule, in my words | URL | read or snippet |
|---|---|---|---|
| RMRC | Free shipping only if the cheapest rate is under 5 % of the order total; tick "Shipping Discount" or use code shippingdiscount; discount is capped at 5 %; not combinable. No dollar rates. No long-tube surcharge stated. An order with a backordered item is not split and is held until all items are there. | https://www.readymaderc.com/pages/shipping-returns | read |
| RaceDayQuads | No rates or free-shipping line on either policy page. Mostly USPS; other carriers typically for LiPo. | https://www.racedayquads.com/pages/shipping-policy-1 | read |
| AMain | $2.99 flat on items labelled for it, no minimum, 48 states. Free shipping on most orders over $99 (fuel, oversize, hazardous, clearance excluded). | https://www.amainhobbies.com/shipping-information/i748 | read |
| AMain | A $49.99 limited-time free-shipping line also appears. | https://www.amainhobbies.com/shipping-information/i893 | snippet (page fetch showed no rates) |
| Zoro | Signed in: free from $50, else $5 fee; guest: free from $75. | https://www.zoro.com/customer-service/faqs/shipping/ | snippet (HTTP 403) |
| Zoro | Repo record: Dillon read checkout on 2026-12-08: $5.99, free standard from $100 (BOM S1 note). This conflicts with the snippet; keep $5.99. | redesign/qp/A/BOM-A.csv | repo |
| Wicks | Billed at the carrier's published rate (UPS by default) plus $4.00 handling on all orders, plus crating if needed. No minimum or free line stated. | https://www.wicksaircraft.com/shipping-info/ | read |
| US Composites | No minimum order. Price depends on weight, box count and ZIP. The UPS Ground chart starts at 10 lb ($34.50 in the Western and Mountain column); for smaller parcels call. Hazmat fees are for 5 gal pails. | https://uscomposites.com/orders.html and /faq.html | read |
| Wiremasters | No shipping rate or minimum order value on the FAQ. | https://www.wiremasters.com/ressourcen/faq | read |
| Carbonwebshop | Accepts direct orders from Europe only; others get a quote with shipping included. USA, VAT and duty are not mentioned. Closed 18/12 to 03/01/2027. | https://www.carbonwebshop.com/shipping-and-delivery | read |
| Amazon | Threshold without Prime: **not found on a page that opens** (amazon.com 403/503; a help page on an amazon subdomain states no amount). Repo record: Dillon read "free delivery on Amazon-shipped orders over $25" on 2026-12-08. Secondary reports say $35. | https://digprjsurvey.amazon.com/csad/help/node/GZXW7X6AKTHNUP6H | read (no figure) |
| MotionRC (new) | Free Basic Economy shipping on any order reaching $99, continental US, "no exceptions". Under $99: paid options, rate not stated. | https://motionrc.com/pages/shipping-policy | read |
| Pyrodrone (new) | Policy text says free over $100; the site banner says over $199. Rates otherwise carrier-calculated. | https://pyrodrone.com/policies/shipping-policy | read (conflicting) |
| Holybro (new) | Ships from China, DAP: buyer may owe tariff and tax. | https://holybro.com/policies/shipping-policy | read |

Note on AMain: `bom_a.py` charges $2.99 for AMain. The R12 page still shows "$2.99 flat rate shipping" (read).

## 2. Radio (D5)

- **Crush Blue at RMRC** (86042, BR0157.0091-BLU): $76.99, **InStock**, page shows "Only 3 left" / "Only 9 left" strings (which applies to it is not clear). ELRS 2.4 GHz, 250 mW max, Hall X5 gimbals, no 18650 cells. **FCC or LBT is not stated.** https://www.readymaderc.com/products/details/86042-radiomaster-pocket-crush-edition-radio-controller-expresslrs-elrs-2-4ghz-blue-mode-2 (read)
- **Charcoal at RMRC** (85660, BR0157.0054-M2): $76.99, **Backorder**, "January 2027". FCC or LBT not stated. (read)
- **Maker's variant list** (read, product data of https://radiomasterrc.com/products/pocket-crush-radio-controller and /pocket-radio-controller-m2): Crush Iceberg Blue ELRS/FCC = HP0157.0091-BLU, ELRS/LBT = HP0157.0091-BLU-LBT. Charcoal ELRS/FCC = HP0157.0054-M2, ELRS/LBT = HP0157.0054-LBT-M2. Both $71.50 there.
- **Same radio?** Same maker spec on both pages: 288 g, same dimensions, 2.400 to 2.480 GHz, internal ELRS 2.4GHz, EdgeTX, 16 channels, 128 x 64 LCD. It is a different edition (model .0091 against .0054: shell, extras), not the identical product. Switch layout and the internal RF board revision: not stated.
- **FCC version:** RMRC's model code has no "-LBT" suffix, which matches the maker's FCC code. This is my inference (RMRC writes BR where the maker writes HP); RMRC does not say FCC.
- **Option that avoids the question:** the exact Charcoal FCC code HP0157-0054-M2 is $76.99 **InStock** at https://motionrc.com/products/radiomaster-pocket-16-channel-elrs-transmitter-charcoal-hp0157-0054-m2 (read). No BOM item change.

## 3. Cheaper equivalents

| BOM line | today $ | option | price $ | saving $ | stock text | what differs | URL | read or snippet |
|---|---|---|---|---|---|---|---|---|
| V07 microSD | 23.97 | SanDisk Ultra 32 GB, blank, no adapter (PiShop) | 13.95 | 10.02 | InStock, "Current Stock: 2700" | No SD adapter. New seller; shipping rate not found, may eat the saving. | https://www.pishop.us/product/microsd-card-32-gb-class-10-blank/ | read |
| V07 | 23.97 | RMRC SanDisk Ultra 32 GB | 11.99 | none | page data OutOfStock / Discontinued | Not buyable. | https://www.readymaderc.com/products/details/sandisk-ultra-32gb-microsdhc-uhs-1-card-with-adapter | read |
| V07 | 23.97 | SparkFun 16 GB | 18.95 | 5.02 | mixed text (Backorder / Out of stock) | 16 GB. Not confirmed buyable. | https://www.sparkfun.com/microsd-card-16gb-class-10.html | read |
| W02 charger | 68.33 | **ToolkitRC M450**, AC 100-240 V, 50 W, 1-5 A, 1-4S (MotionRC) | 39.99 | 28.34 | InStock | One-touch 3.85 V storage mode. XT60 output. Free shipping only if MotionRC order reaches $99. 50 W gives about 2.8 A at 4S full voltage (1C of 2800). | https://motionrc.com/products/toolkitrc-m450-50w-4-cell-4s-lipo-ac-battery-charger-tk13300 | read |
| W02 | 68.33 | ToolkitRC C4, AC, 50 W, 0.5/1/2/4 A, 2-4S (RMRC) | 25.08 | 43.25 | InStock, "Only 9 left" | **No storage mode** (manual read: only type and current keys); LED display only; balance 400 mA. Storing packs at storage voltage would be by hand timing, not advised. | https://www.readymaderc.com/products/details/85703-toolkitrc-c4-compact-ac-charger-2-4s-50w-4-0a-lipo-lihv ; manual https://www.rotorama.com/assets/docs/994e8b7f7bfa92f88d1ddb2585070c34/42355-1/toolkitrc-c4-manual-en.pdf | read |
| W02 | 68.33 | DC-only charger + supply | n/a | n/a | n/a | Not priced: the AC units above are already cheaper. ToolkitRC Q4AC at RMRC is $101.89, backorder (read). | https://www.readymaderc.com/products/details/85687-toolkitrc-q4ac-4x50w-ac-dc-smart-charger-xt60 | read |
| G01 watt meter | 35.31 | none cheaper confirmed | n/a | 0 | n/a | WM150 elsewhere: MotionRC $39.99 OutOfStock (read); Pyrodrone $51.99 (read); GetFPV $34.99 (snippet, saves $0.32 only). Unbranded 150 A meter $18.95 + $3.49 at Fruugo marketplace (snippet, not recommended). | https://motionrc.com/products/toolkitrc-wm150-150a-advanced-watt-meter-and-power-analyzer-tk30600 | read |
| V02 receiver | 23.53 | RadioMaster XR2 Nano (RMRC) | 11.40 | 12.13 | InStock, "Only 8 left" / "Only 10 left" | 0.8 g, 16 x 12 mm, antenna fixed on the board (no two T antennas, no diversity). LR1121 chip: check ELRS firmware match with the TX. Antenna placement near carbon needs a range check. Small CAD change. | https://www.readymaderc.com/products/details/86183-radiomaster-xr2-nano-2-4ghz-expresslrs-receiver-2-4ghz | read |
| V02 | 23.53 | EMAX Aeris Link with one T antenna (RMRC) | 15.99 | 7.54 | InStock | 15 x 10 x 2 mm, 0.6 g without antenna, external T antenna (closer to the drawn RP3 routing). Small CAD change. | https://www.readymaderc.com/products/details/85572-emax-aeris-link-2-4ghz-expresslrs-receiver-with-micro-t-antenna | read |
| V04 GPS + compass | 19.76 | none cheaper | n/a | 0 | TBS was Backorder on 12-22 | NewBeeDrone M10Q $19.99 InStock "Only 9 left" (+0.23, read); RMRC M10Q $24.99 InStock (read); Pyrodrone cheapest listed with compass or GPS about $21.99 to $25.99 (read, search list). | https://www.readymaderc.com/products/details/86995-newbeedrone-m10q-micro-gps-module-with-compass | read |
| V05 airspeed | 59.99 | Holybro AS1318C sensor $36.59 + PT40 pitot $7.99 | 44.58 | 15.41 before China shipping and tariff | both "available" true | AS1318C is **not on the ArduPilot airspeed page** (it lists 4525DO, ASP5033, DLVR). Do not buy without proof of support. | https://shop.holybro.com/products/digital-air-speed-sensor-standard ; https://ardupilot.org/plane/docs/airspeed.html | read |
| V05 | 59.99 | RMRC MS4525DO board only | 54.99 | 5.00 | InStock, "Only 4 left" / "Only 7 left" | Page is a sensor board only; with a Holybro pitot ($7.99) it costs more than today. | https://www.readymaderc.com/products/details/86845-rmrc-digital-airspeed-sensor-for-pixhawk-ardupilot-inav-sensor-board-only | read |
| V05 | 59.99 | Matek ASPD-4525 | 49.87 | none | RMRC: Discontinued / OutOfStock; DefianceRC $62.99 unavailable; Holybro MS4525 variants unavailable | Not buyable. | https://www.readymaderc.com/products/details/matek-digital-airspeed-sensor-aspd-4525 | read |
| W03 LiPo bags | 2 x 7.61 | buy one bag only | 7.61 | 7.61 | Backorder, "January 2027" (was December) | One charger charges one pack at a time; second pack waits in the ammo can. Procedure change: packs share no bag in transport. Team safety call. | https://www.readymaderc.com/products/details/tbs-lipo-battery-bag | read |
| W04 ammo can | 13.99 | drop, keep two bags | 0 | 13.99 | n/a | Loses the metal box (BOM note: "kept: battery fire safety"). I do not advise this one. Dropping only one of W03 or W04 is the most; not both. | BOM | repo |
| V06 2 x 18650 | 14.99 | RadioMaster 3200 mAh 2-pack (MotionRC) | 13.39 | 1.60 | InStock | Same brand as the radio. Flat or button top not stated. Only worth it inside the MotionRC order. | https://motionrc.com/products/radiomaster-3200mah-3-7v-18650-li-ion-battery-2-pack-hp0157-18650-3200 | read |
| V06 | 14.99 | Molicel P28A x2 (Battery Junction) | 15.40 | none | BackOrder, ships 01/04 | Free shipping only over $70. 18650batterystore: $7.99, OutOfStock (read). | https://www.batteryjunction.com/molicel-inr18650-p28a | read |
| T1 bar 2 x 2.5 | 43.29 | Speedy Metals cut to length | "Base Price: $5.61" per inch | not computable | n/a | Page does not show the total for a cut piece; its fixed 12 in piece was reported $101.00, so no saving at full length. Shipping by FedEx, calculated. | https://www.speedymetals.com/p-2363-2-x-2-12-6061-t6511-aluminum-extruded.aspx | read |
| T11 bar 1 x 4 | 33.69 | Speedy Metals cut to length | $4.35 per inch base; 12 in $78.34 | about 7.59 only if 6 in costs 6 x 4.35 = 26.10 (EST) and ships for under that | n/a | 6 in holds one 125 mm blank, not the two in the BOM. Shipping unknown, so likely no real saving. | https://speedymetals.com/p-2345-1-x-4-6061-t6511-aluminum-extruded.aspx | read |
| T1, T11 | 43.29, 33.69 | Zoro (same parts) | 41.99, 28.99 | 6.00 total | not read | Snippet prices carried from the 12-22 file; pages 403. Metals Depot, OnlineMetals, Midwest Steel: 403. | docs/audits/2026-12-22-seller-pages-2.md | snippet |
| R15 25x23 tube | 48.73 + 25.00 ship | uxcell 25 x 23 x 500 mm (Walmart) | 21.59 | about 52 if real and free shipping | not read | 500 mm covers 0.45 m with little spare. Layup and stiffness unknown. Walmart shows a bot check, so **not confirmed**. | https://www.walmart.com/ip/Uxcell-Carbon-Fiber-Round-Tube-16x12x500mm-3K-Roll-Wrapped-Matt-for-RC-Airplane-1-Pack/654739478 | snippet |
| R15 | 48.73 + 25.00 | Rock West PBRT-2325, 2 m pullbraided (US) | 148.99 or 188.99 | none | not read | Dearer; page 404. | https://www.rockwestcomposites.com/pbrt-2325 | snippet |
| R16 10x8 tube (qty 2) | 2 x 14.50 | RMRC standard 10x8 x 1 m (10X8X1M-CF-TUBE) | 11.44 | 6.12 | InStock | Not 3K woven matte. **Neither page states modulus, strength, layup, mass or wall data** (only generic text; both say I.D. can vary). Shipping weight field: 0.18 (standard) vs 0.083 (3K), units not stated. Arm stiffness must be measured before swapping. | https://www.readymaderc.com/products/details/carbon-fiber-tube-10mm-x-8mm-1m-long | read |

### l. Flight controllers with 2 MB flash (list only, each needs a redraw)

| option | price $ | saving $ vs 134.17 | stock | notes | URL | read or snippet |
|---|---|---|---|---|---|---|
| MicoAir H743 V2 (Pyrodrone) | 72.99 | 61.18 | InStock | H743, 2 MB, microSD, 11 PWM, voltage + current ADC (external sensor, e.g. from the ESC), 36 x 36 x 8 mm, 10 g. BEC 5 V and 12 V only: **no servo rail for the 7.2 V servos**, so it needs an added BEC. | https://pyrodrone.com/products/micoair-h743-v2-2-6s-flight-controller-with-bluetooth-and-pre-loaded-with-ardupilot-30-30mm | read |
| TBS Lucid H7 Wing (RMRC) | 79.05 | 55.12 | InStock, "Only 7 left" / "Only 9 left" | ArduPilot page: H743, 2 MB, 13 PWM, MicroSD, servo BEC 5 / 6 / 8.4 V selectable (no 7.2 V), current sensor (page says both 165 A on board and an external input to 130 A: confirm). | https://www.readymaderc.com/products/details/86458-tbs-lucid-h7-wing-flight-controller ; https://ardupilot.org/plane/docs/common-tbs-lucid-h7-wing.html | read |
| Triumph Lucid H7 Wing (RMRC) | 124.99 | 9.18 | InStock | US-made (NDAA) TBS-compatible; specs not read. | https://www.readymaderc.com/products/details/87225-triumph-lucid-h7-wing-flight-controller-icm42688-ndaa-made-in-usa-by-triumph | read (price, stock) |

F405 boards (CoreWing Mini $52.07, Kakute F405 Wing Mini $93.46, both read) are excluded: the F405 is a 1 MB part (my knowledge; not read on those pages; ArduPilot notes flash limits on F405 boards, snippet).
A swap away from the Kakute also reopens the pad mount tuning (D-274), CAD, wiring, parameters and sims.

## Savings you could take (not summed with the redraw items)

| Set | goods $ | with 10.25 % tax | condition |
|---|---|---|---|
| A. MotionRC order (V01, V06, W02 = M450) | 29.94 | 33.01 | none beyond checking cart total is at least $99 |
| B. A + one LiPo bag | 37.55 | 41.40 | team safety call |
| C. B + Aeris receiver | 45.09 | 49.71 | small CAD change |
| D. C + standard 10x8 tubes | 51.21 | 56.46 | stiffness test first |

Today's total $1,991.90 leaves $8.10; set A would give about $41.11 (arithmetic only). Moving lines off RMRC lowers the RMRC order, which changes nothing in `bom_a.py` (RMRC is counted at $0 shipping, which the RMRC rule does not guarantee). Add MotionRC at $0 to the SHIP table if set A is taken.

## Not found or blocked

- Amazon non-Prime threshold on an official page. RaceDayQuads rates. Wiremasters rates. US Composites small-parcel rate. Wicks rate table.
- A US page for a 25x23 tube that opens. Zoro, Metals Depot, OnlineMetals, Midwest Steel (403).
- FCC statement on RMRC radio pages. Material data for either 10x8 tube.

## Sources opened

- readymaderc.com: /pages/shipping-returns; product pages 85660, 86042, 85671, 85669, 86183, 85572, sandisk-ultra-32gb, 85703, 85687, 86995, 86750, both 10x8 tubes, matek ASPD-4525, AS-DLVR-I2C, 86845, sony-vtc6, tbs-lipo-battery-bag, 86458, 87225, 87184, 87174; chargers, FC-sensor and search listing pages. Read: prices, stock, specs.
- motionrc.com: shipping policy; Pocket Charcoal and Transparent; 18650 2-pack; C4; M450; WM150. Read: price, stock, free-shipping line.
- radiomasterrc.com: Pocket and Pocket Crush product pages and their product data. Read: variants, FCC/LBT codes, specs.
- racedayquads.com: /policies/shipping-policy, /pages/shipping-policy-1 (no rates); P28A 2-pack data ($22.99, unavailable).
- amainhobbies.com: shipping-information i748 and i893, faq cp166, /shipping/i1, R12 product page. Read: flat rate and thresholds.
- wicksaircraft.com/shipping-info/; uscomposites.com/orders.html and faq.html; wiremasters.com/ressourcen/faq; carbonwebshop.com/shipping-and-delivery. Read: shipping rules.
- pyrodrone.com: shipping policy, search lists, MicoAir H743 V2. progressiverc.com Matek H743-Slim data ($95.99, discontinued, unavailable). defiancerc.com ASPD-4525 data.
- pishop.us: two 32 GB card pages and search. sparkfun.com and adafruit.com card pages (Adafruit 8 and 16 GB out of stock or discontinued).
- holybro.com shipping policy and airspeed product data. ardupilot.org airspeed and TBS Lucid H7 Wing pages.
- speedymetals.com: two bar pages and shipping page. 18650batterystore.com and batteryjunction.com P28A pages. rotorama.com C4 manual (PDF). digprjsurvey.amazon.com help node.
