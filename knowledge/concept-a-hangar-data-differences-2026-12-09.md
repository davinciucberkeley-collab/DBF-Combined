# Concept A in the team hangar: where origin/main and our design data disagree (T-184, scout)

Scout, 2026-12-09, read-only. No TEMPLATE-*.md exists in knowledge/ (checked with ls), so this follows the structure the task gave (A to D, not-checked list) and the layout of knowledge/hangar-main-vs-our-viewer-work-2026-12-09.md. Nothing is picked or changed. "main" = origin/main:designs/concept-a-reborn/plane.yaml (7343caf per the T-183 note); "PR16" = 87f188d (same file); "CSV" = redesign/qp/A/BOM-A.csv in the working tree (last commit c53fca0a, 2026-12-09); "ours" = the CSV for the BOM. HANGAR was read only through `git show`. EST = estimate.

## Bottom line
1. BOM: 58 ids across the three records (main 55, PR16 57, CSV 58 rows, 57 with qty > 0). 42 ids are the same in price, qty, supplier and URL; 5 differ only in text or URL (G05, R05, R11, R13, R15); 11 differ in price, qty, part or presence (B03, M02, P04, R08, R09, R12, R16, S1, S2, V02, V07). Verdicts: ours right 9 (M02, R08, R09, R12, R16 by evidence; B03, V07, S1, S2 because ours is the later dated record but I could not open the Amazon / Zoro pages); main right 2 (P04 46.11, V02 22.83: our CSV is stale). 
2. Goods totals: main 1418.57, PR16 1408.12, CSV 1408.12, accurate set 1408.32 (CSV with P04 and V02 taken from main). Unresolved lines are listed in A.4.
3. R09 is on main because main predates our T-115 / D-272 (qty 1 to 0, 2026-12-04); the importer drops zero-qty lines, so PR16 has 57 rows. Main also lacks R16, S1, S2 (ours added 2026-12-05 to 12-08). 55 = 58 - R16 - S1 - S2.
4. Build steps: main has 44 steps (43 with parts plus a "mass proxies" step). All 43 ids exist in our 77; we have 34 steps main lacks. Main's D164 text contradicts our current plan or guide in 11 places (B.2): spar 900 mm (now 950, D-278), damper fluid 12,500 cSt (now 40,000, D-283), pushrod 1.2 mm / arm hole 1.3 mm (now 1.83 mm rod / 1.90 mm hole, D-269 / D-271), FC on foam tape (now silicone 30A pads, D-274), foot pad 30 mm (now 33 mm, D-277), and the spar plugs pushed up a spar already in the wing (ours: plugs fixed on the bench, spar slid through with them, D-270).
5. Outside bom and assembly, main is the 0.90 m / 1.918 kg / D-264 record (description, 131 components against 139 in PR16, 124 component diffs, 174 attachment diffs). `requirements`, `morphology`, `flight` are identical in main and PR16 and both carry mtow_g 1470 = params-A.json req.mass_gate_kg 1.47 (the old gate; CLAUDE.md: mass is not a gate, AM-103 / D-273, predicted 1.9625 kg): stale in both, see C.

## A. BOM line by line

### A.1 Method
- Parsed `bom.items` of both refs with PyYAML 6.0.4 in HANGAR/.venv/Scripts/python.exe (a real YAML parse; the T-183 total was a regex). Scripts and raw output are in redesign/qp/A/mechanism/out/T184_data/ (parse.py, cmp.py, cmp_out.txt, bom_table.json, bom_table.md, main_plane.yaml, pr16_plane.yaml, c_diff.txt). Item text is cut to 50 chars in the table; full text is in bom_table.json.
- Ours = BOM-A.csv read with Python csv. Totals = sum(qty x unit). Main 1418.57 over 55 items, PR16 1408.12 over 57, CSV 1408.12 (R09 qty 0).
- PR16 vs CSV: identical except B03 URL and S2 URL (CSV changed in c53fca0a, 2026-12-09, after the 87f188d import: "Amazon product links for B03 and S2") and the B03 verified date (CSV 2026-12-09, PR16 2026-12-08). PR16 is one commit behind the CSV, not a separate source.
- Row count: main 55 = PR16's 57 - R16 - S1 - S2 + R09. R09 was removed by us: BOM-A.csv R09 text "T-115 / D-272: qty 1 -> 0, no longer used: the hub doublers are 12x10 from R08 and the fin ribs are R15" (row kept at qty 0, price 15.36); R08 text "T-115 / D-272: 3 -> 2 tubes: spar 0.95 m from one (D-278), the 4 hub doublers from the other". The importer skips qty 0.

### A.2 Every id (same = qty, unit price, supplier, URL and text all equal; "verified rec" = only the verified record differs)
| id | item (ours, 50 chars) | qty main/PR16/CSV | unit $ main/PR16/CSV | supplier main / CSV | URL | verified main (date, method) | verified PR16 | CSV status, date | main vs CSV | main vs PR16 |
|---|---|---|---|---|---|---|---|---|---|---|
| B03 | 1 kgf load cell + HX711 (two sets ShangHJ; no K-ty | 1/1/1 | 17.0/9.99/9.99 | Amazon / Amazon | https://www.amazon.com/dp/B09K7G51KJ | none | 2026-12-08, browser | verified, 2026-12-09 | price, URL, text | price, URL, text, verified rec |
| B04 | Bench fixture: 2 x 608 bearings, plywood, M3/M6 ha | 1/1/1 | 15.0/15.0/15.0 | Amazon / Amazon | none | none | none | unverified, — | same | same |
| G01 | ToolkitRC WM150 watt meter | 1/1/1 | 35.31/35.31/35.31 | RMRC / RMRC | https://www.readymaderc.com/products/details/toolkitrc-wm150-watt-meter | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-14, browser | verified, 2026-11-14 | same | verified rec |
| G02 | Load cell + HX711, IR thermometer, 0.1 g scale, ca | 1/1/1 | 45.15/45.15/45.15 | Amazon / Amazon | none | none | none | unverified, — | same | same |
| G03 | Thrust-stand + hanging yaw-rig parts (wood and har | 1/1/1 | 25.0/25.0/25.0 | Local / Local | none | none | none | unverified, — | same | same |
| G04 | Foam-board planform for hanging yaw test (M3): cut | 1/1/1 | 0.0/0.0/0.0 | Local / Local | none | none | none | unverified, — | same | same |
| G05 | Handheld anemometer + pole (R-WIND-MEASURE: >= 3 R | 1/1/1 | 12.99/12.99/12.99 | Amazon / Amazon | https://www.amazon.com/s?k=handheld+anemometer | none | 2026-12-08, browser | verified, 2026-12-08 | URL | URL, verified rec |
| M01 | EMAX ES3054HV servo (2 elevons, no BOM spare per T | 2/2/2 | 13.99/13.99/13.99 | RMRC / RMRC | https://www.readymaderc.com/products/details/85975-emax-es3054-hv-high-voltage-17g-metal-gear-digital-servo | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-15, browser | verified, 2026-11-15 | same | verified rec |
| M02 | Linkage: DuBro Kwik-Link on 12 in 2-56 rod (spring | 1/2/2 | 8.99/1.89/1.89 | RMRC / RMRC | https://www.readymaderc.com/products/details/dubro-kwik-link-on-12-2-56-rod-1-pkg- | 2026-12-08, webfetch (U20.8 webfetch) | 2026-12-02, browser | verified, 2026-12-02 | qty, price, URL, text | qty, price, URL, text, verified rec |
| P01 | SunnySky X2216 V3 880KV SHORT shaft (4 with no BOM | 4/4/4 | 22.99/22.99/22.99 | RMRC / RMRC | https://www.readymaderc.com/products/details/sunny-sky-x2216-brushless-motor-short-shaft-880kv | 2026-11-21, browser | 2026-11-21, browser | verified, 2026-11-21 | same | verified rec |
| P02 | APC 9x4.5MR 4-pack (2 x 9x4.5MR standard rotation  | 1/1/1 | 9.4/9.4/9.4 | RMRC / RMRC | https://www.readymaderc.com/products/details/86771-apc-multirotor-9x4-5-2-blade-4-pack-with-adapter-rings | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-14, browser | verified, 2026-11-14 | same | verified rec |
| P04 | SpeedyBee BLS 35A Mini V2 4-in-1 ESC 20x20 (DShot3 | 1/1/1 | 46.11/45.66/45.66 | RMRC / RMRC | https://www.readymaderc.com/products/details/86873-speedybee-bls-35a-mini-v2-20x20-4-in-1-esc | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-14, browser | verified, 2026-11-14 | price | price, verified rec |
| R01 | Foam (wing core, fin core), tape, glue | 1/1/1 | 45.0/45.0/45.0 | Local / Local | none | none | none | unverified, — | same | same |
| R02 | RMRC carbon tube 16x14 mm 1 m (2 fin tubes 2 x 0.3 | 1/1/1 | 27.46/27.46/27.46 | RMRC / RMRC | https://www.readymaderc.com/products/details/86475-carbon-fiber-tube-16mm-x-14mm-1m-long | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-15, browser | verified, 2026-11-15 | same | verified rec |
| R03 | PETG 1.75 mm 1 kg (ELEGOO, black; printed cage, mo | 1/1/1 | 12.99/12.99/12.99 | Amazon / Amazon | https://www.amazon.com/s?k=PETG+filament+1.75mm+1kg+black | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| R05 | Fasteners, epoxy (local), hinge tape, 16 deg cant  | 1/1/1 | 10.0/10.0/10.0 | Amazon / Amazon | none | none | none | unverified, — | text | text |
| R07 | Mercury thin CA M5T 1 oz + gap-filling CA M1100G 1 | 1/1/1 | 13.98/13.98/13.98 | RMRC / RMRC | https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/glue-and-epoxy | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-15, browser | verified, 2026-11-15 | same | verified rec |
| R08 | RMRC carbon tube 12x10 mm 1 m (T-115 / D-272: 3 -> | 3/2/2 | 12.26/12.26/12.26 | RMRC / RMRC | https://www.readymaderc.com/products/details/carbon-fiber-tube-12mm-x-10mm-1m-long | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-15, browser | verified, 2026-11-15 | qty, text | qty, text, verified rec |
| R09 | RMRC carbon tube 14x12 mm 1 m (T-115 / D-272: qty  | 1/-/0 | 15.36/-/15.36 | RMRC / RMRC | https://www.readymaderc.com/products/details/carbon-fiber-tube-14mm-x-12mm-1m-long | 2026-11-21, browser | none | verified, 2026-11-21 | qty, text | ABSENT in PR16 |
| R10 | RMRC carbon tube 8x6 mm 1 m (V struts, T-077 p7 /  | 1/1/1 | 8.5/8.5/8.5 | RMRC / RMRC | https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes | 2026-11-21, browser | 2026-11-21, browser | verified, 2026-11-21 | same | verified rec |
| R11 | Lead sheet 1.3 mm (D-187 v2 balance strips: 2 x 15 | 1/1/1 | 10.0/10.0/10.0 | Local / Local | none | none | none | unverified, — | text | text |
| R12 | Silicone damping fluid 40,000 cSt, Flash Point Sil | 1/1/1 | 15.0/10.99/10.99 | Amazon / AMain | https://www.amainhobbies.com/flash-point-silicone-differential-oil-75ml-40000cst-fpr040000/p577361?v=568456 | none | 2026-12-08, browser | verified, 2026-12-08 | price, URL, supplier, text | price, URL, supplier, text, verified rec |
| R13 | Silicone rubber cord 0.5 mm 1 m and 8 small silico | 1/1/1 | 6.0/6.0/6.0 | Amazon / Amazon | none | none | none | unverified, — | text | text |
| R14 | Carbon fibre rod 3 mm solid, 1 m (D-202 hub pins:  | 1/1/1 | 2.3/2.3/2.3 | RMRC / RMRC | https://www.readymaderc.com/collections/hardware/build-hardware/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes | 2026-11-17, browser | 2026-11-17, browser | verified, 2026-11-17 | same | verified rec |
| R15 | CF tube 25x23 mm 1 m, roll-wrapped (T-077 p8 / D-2 | 1/1/1 | 50.09/50.09/50.09 | Carbonwebshop / Carbonwebshop | https://www.carbonwebshop.com/carbon-fiber-tubes/high-performance-tubes/high-performance-tube-25x23x1000mm | 2026-11-21, browser | 2026-11-21, browser | verified, 2026-11-21 | text | text, verified rec |
| R16 | CF tube 10x8 mm 1 m (T-115 / D-272 arm tubes: two  | -/2/2 | -/14.5/14.5 | - / RMRC | https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes | none | 2026-12-08, browser | verified, 2026-12-08 | ABSENT on main | same |
| S1 | Solid silicone sheet rubber, Shore 30A, 1/4 in (6. | -/1/1 | -/10.19/10.19 | - / Zoro | https://www.zoro.com/e-james-sheet-rubber-14-6-x-6-silicone-30-2830-14p-2830-14p/i/G7934115/ | none | 2026-12-08, browser | verified, 2026-12-08 | ABSENT on main | same |
| S2 | Permatex Clear RTV Silicone Adhesive Sealant 80050 | -/1/1 | -/5.37/5.37 | - / Amazon | https://www.amazon.com/dp/B0002UEPVI | none | 2026-12-08, browser | verified, 2026-12-08 | ABSENT on main | same |
| T1 | 6061-T6511 bar 2.00 x 2.50 in x 12 in (Zoro Select | 1/1/1 | 43.29/43.29/43.29 | Zoro / Zoro | https://www.zoro.com/zoro-select-flat-bar-stock-aluminum-25-in-over-w-61f2x25-12/i/G0529051/ | 2026-11-22, browser | 2026-11-22, browser | verified, 2026-11-22 | same | verified rec |
| T2 | CF sheet 0.5 mm 200 x 300 twill (FIN-005 plates, N | 1/1/1 | 15.98/15.98/15.98 | Amazon / Amazon | https://www.amazon.com/cncarbonfiber-200x300mm-Carbon-Laminate-Finish/dp/B07GCXX45Y | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T3 | Glass cloth style 1080 1.45 oz/yd2 50 in, 3 yd | 3/3/3 | 6.46/6.46/6.46 | Wicks / Wicks | https://www.wicksaircraft.com/shop/deck-cloth-1080/ | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T4 | US Composites 635 thin epoxy + 556 hardener 2:1, 1 | 1/1/1 | 20.2/20.2/20.2 | USComposites / USComposites | https://www.uscomposites.com/prices.html | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T5 | CF strip 3 x 1 mm 1 m (cove strip) | 1/1/1 | 2.02/2.02/2.02 | RMRC / RMRC | https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-strips | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T6 | APT UHMW tape 1 in x 5 yd 10 mil | 1/1/1 | 14.99/14.99/14.99 | Amazon / Amazon | https://www.amazon.com/s?k=APT+UHMW+tape+1+inch+5+yds+10+mil | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T7 | EVA foam sheet 1/2 in adhesive-backed (pad candida | 1/1/1 | 23.79/23.79/23.79 | Amazon / Amazon | https://www.amazon.com/s?k=EVA+foam+sheet+12x12+1%2F2+inch+high+density | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T8 | Closed-cell PE foam roll 1/2 x 13 x 60 in (pad can | 1/1/1 | 24.69/24.69/24.69 | Amazon / Amazon | https://www.amazon.com/s?k=EVA+foam+sheet+12x12+1%2F2+inch+high+density | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T9 | Nano V3 clone ATmega328P USB-C (HX711 logger) | 1/1/1 | 13.99/13.99/13.99 | Amazon / Amazon | https://www.amazon.com/s?k=arduino+nano+clone+atmega328p+usb-c | 2026-11-20, browser | 2026-11-20, browser | verified, 2026-11-20 | same | verified rec |
| T10 | Lever-rig hardware: M8 threaded rod, bolts, nuts ( | 1/1/1 | 8.0/8.0/8.0 | Local / Local | none | none | none | unverified, 2026-11-20 | same | same |
| T11 | 6061-T6511 flat bar 1.00 x 4.00 in x 12 in (Zoro S | 1/1/1 | 33.69/33.69/33.69 | Zoro / Zoro | https://www.zoro.com/zoro-select-flat-bar-stock-aluminum-4-in-over-w-61f1x4-12/i/G0792933/ | 2026-11-22, browser | 2026-11-22, browser | verified, 2026-11-22 | same | verified rec |
| T12 | Cotton flock, 1 quart (D-226 flox: fin-node rib fi | 1/1/1 | 4.9/4.9/4.9 | USComposites / USComposites | https://www.uscomposites.com/prices.html | 2026-11-21, browser | 2026-11-21, browser | verified, 2026-11-21 | same | verified rec |
| V01 | Radiomaster Pocket ELRS TX | 1/1/1 | 76.99/76.99/76.99 | RMRC / RMRC | https://www.readymaderc.com/products/details/85660-radiomaster-pocket-radio-controller-expresslrs-elrs-2-4ghz-charcoal-mode-2 | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-14, browser | verified, 2026-11-14 | same | verified rec |
| V02 | Radiomaster RP3 V2 ELRS RX | 1/1/1 | 22.83/23.08/23.08 | RMRC / RMRC | https://www.readymaderc.com/products/details/85670-radiomaster-rp3-expresslrs-2-4ghz-nano-receiver-v2 | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-14, browser | verified, 2026-11-14 | price | price, verified rec |
| V03 | Holybro Kakute H743-Wing FC (kept by D-259 after t | 1/1/1 | 129.01/129.01/129.01 | RMRC / RMRC | https://www.readymaderc.com/products/details/87185-holybro-kakute-h743-wing-flight-controller | 2026-11-21, browser | 2026-11-21, browser | verified, 2026-11-21 | same | verified rec |
| V04 | TBS M10Q GPS + QMC5883 compass (13.5 g; replaces F | 1/1/1 | 19.76/19.76/19.76 | RMRC / RMRC | https://www.readymaderc.com/products/details/86501-tbs-m10q-gps-receiver-with-glonass | 2026-11-15, browser | 2026-11-15, browser | verified, 2026-11-15 | same | verified rec |
| V05 | RMRC MS4525 airspeed + pitot | 1/1/1 | 59.99/59.99/59.99 | RMRC / RMRC | https://www.readymaderc.com/products/details/rmrc-digital-air-speed-sensor-pixhawk-ii-2 | 2026-11-14, browser | 2026-11-14, browser | verified, 2026-11-14 | same | verified rec |
| V06 | 2 x 18650 Li-ion cells for the Radiomaster Pocket  | 1/1/1 | 14.99/14.99/14.99 | RMRC / RMRC | none | 2026-11-29, browser | 2026-11-29, browser | verified, 2026-11-29 | same | verified rec |
| V07 | microSD card SanDisk Ultra 32 GB microSDHC UHS-I A | 1/1/1 | 34.95/23.99/23.99 | SparkFun / Amazon | https://www.amazon.com/SanDisk-Ultra-microSDHC-Memory-Adapter/dp/B08GY9NYRM | 2026-11-29, browser | 2026-12-08, browser | verified, 2026-12-08 | price, URL, supplier, text | price, URL, supplier, text, verified rec |
| W01 | RDQ 2800 mAh 4S 100C XT60 270 g (2 flight packs; O | 2/2/2 | 54.99/54.99/54.99 | RDQ / RDQ | https://www.racedayquads.com/products/rdq-series-11-1v-4s-2800mah-100c-lipo-battery-xt60 | 2026-11-19, browser | 2026-11-19, browser | verified, 2026-11-19 | same | verified rec |
| W02 | ToolkitRC M6AC charger | 1/1/1 | 63.34/63.34/63.34 | RMRC / RMRC | https://www.readymaderc.com/products/details/86179-toolkitrc-m6ac-charger | 2026-12-08, webfetch (U20.8 webfetch) | 2026-12-08, browser | verified, 2026-12-08 | same | verified rec |
| W03 | TBS LiPo bag | 2/2/2 | 7.61/7.61/7.61 | RMRC / RMRC | https://www.readymaderc.com/products/details/tbs-lipo-battery-bag | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-14, browser | verified, 2026-11-14 | same | verified rec |
| W04 | Metal ammo can (pack storage) | 1/1/1 | 13.99/13.99/13.99 | Local / Local | https://www.harborfreight.com/30-cal-metal-ammo-can-57767.html | 2026-11-14, browser | 2026-11-14, browser | verified, 2026-11-14 | same | verified rec |
| W05 | Heat-shrink kit 500 pc (bench stand and harness jo | 1/1/1 | 6.49/6.49/6.49 | RMRC / RMRC | https://www.readymaderc.com/products/details/premium-silicone-wire-14ga-red-1m | 2026-11-15, browser | 2026-11-15, browser | verified, 2026-11-15 | same | verified rec |
| W06 | Threadlocker | 1/1/1 | 6.0/6.0/6.0 | Local / Local | none | none | none | unverified, — | same | same |
| W07 | ETFE wire M22759/32-18 (19/30 tinned copper, OD 1. | 20/20/20 | 0.31/0.31/0.31 | Wiremasters / Wiremasters | https://www.wiremasters.com/m22759-32-18-4 | none | 2026-12-08, browser | verified, 2026-12-08 | same | verified rec |
| W08 | Battery strap 20 x 300 mm (STRIX Non-Slip Battery  | 1/1/1 | 1.99/1.99/1.99 | RMRC / RMRC | https://www.readymaderc.com/products/details/strix-battery-strap-20-300-mm-2pcs | 2026-12-08, webfetch (U20.8 webfetch) | 2026-11-15, browser | verified, 2026-11-15 | same | verified rec |
| W09 | Anti-slip pad: silicone rubber sheet 1 mm (cut to  | 1/1/1 | 2.0/2.0/2.0 | Amazon / Amazon | none | none | none | unverified, — | same | same |
| W10 | XT90 male + female pigtails, 12 AWG 10 cm, 3 pairs | 1/1/1 | 12.99/12.99/12.99 | RMRC / RMRC | https://www.readymaderc.com/products/details/86593-xt90-male-female-adapters-with-12awg-10cm-leads | 2026-11-21, browser | 2026-11-21, browser | verified, 2026-11-21 | same | verified rec |
| W11 | Wire 12 AWG silicone, 1 m red + 1 m black (aircraf | 2/2/2 | 4.29/4.29/4.29 | RMRC / RMRC | https://www.readymaderc.com/products/details/premium-silicone-wire-12ga-red-1m | 2026-11-29, browser | 2026-11-29, browser | verified, 2026-11-29 | same | verified rec |

Reading notes: main's `verified.by` is "DBF-Combined BOM-A.csv @ " (empty commit hash) with our CSV date for most lines. For G01, M01, P02, P04, R02, R07, V01, V02, W02, W03, W08 it is "W35-S2 web check (U20.8)", method webfetch, 2026-12-08, with an evidence URL; those are vendor reads ours lacks for those ids (ours: browser, 2026-11-14 to 11-15). Where main's check and the CSV price agree (G01, M01, P02, R02, R07, V01, W02, W03, W08) only the date differs.

### A.3 Lines that differ in price, qty, part, URL or presence: vendor pages opened 2026-12-09 and verdicts

| id | main | ours (CSV) | page read 2026-12-09 | verdict |
|---|---|---|---|---|
| P04 SpeedyBee ESC | 46.11, webfetch 2026-12-08 | 45.66, browser 2026-11-14 | https://www.readymaderc.com/products/details/86873-speedybee-bls-35a-mini-v2-20x20-4-in-1-esc: $46.11, In Stock | **main right**; CSV stale by 0.45 |
| V02 RP3 receiver | 22.83, webfetch 2026-12-08 | 23.08 (note "COST.md"), 2026-11-14 | https://www.readymaderc.com/products/details/85670-radiomaster-rp3-expresslrs-2-4ghz-nano-receiver-v2: $22.83, In Stock | **main right**; CSV stale by 0.25 |
| M02 linkage | qty 1, RMRC 10 pc pushrod set, 8.99 (1.2 mm rods) | qty 2, DuBro Kwik-Link on 12 in 2-56 rod, 1.89 (D-269: the RMRC set failed the beam-column check) | https://www.readymaderc.com/products/details/dubro-kwik-link-on-12-2-56-rod-1-pkg-: "Dubro KWIK-LINK ON 12" 2-56 ROD (1/PKG.)" $1.89 In Stock. https://www.readymaderc.com/products/details/rmrc-10pc-pushrod-linkage-set-control-horn: $8.99 In Stock | **ours right** (part decision D-269); both prices are live, main priced an obsolete part correctly |
| R12 damping fluid | qty 1, 12,500 cSt, Amazon, no URL, 15.00 | 40,000 cSt Flash Point FPR040000, AMain, 10.99 (D-283) | https://www.amainhobbies.com/flash-point-silicone-differential-oil-75ml-40000cst-fpr040000/p577361?v=568456: $10.99, **Back Order** ("Back Order Now"); the CSV note of 2026-12-08 says In Stock Online | **ours right** on part and price; **new: stock is now Back Order**, needs Dillon (lead time) |
| B03 load cell | 17.00, Amazon B0F52QCK3T, "1 kgf bar cell + HX711 (+K-type probes)", no verified record | 9.99, Amazon B09K7G51KJ, ShangHJ 2 sets 1 kg + HX711 (AM-131; Dillon's browser read 2026-12-08, CSV date 2026-12-09) | both Amazon URLs: HTTP 503, **not readable** | cannot tell by page. Ours is the later dated record with a human read; main has none: treat as ours right, price unconfirmed by me |
| V07 microSD | 34.95, SparkFun COM-19041, 2026-11-29 | 23.99, SanDisk Ultra 32 GB, Amazon B08GY9NYRM, Dillon browser read 2026-12-08 (D-272, replaces SparkFun) | https://www.sparkfun.com/microsd-card-32gb-class-10.html: "microSD Card - 32GB (Class 10)" $34.95, In stock (main's price is still true for the old part). https://www.amazon.com/SanDisk-Ultra-microSDHC-Memory-Adapter/dp/B08GY9NYRM: 503, not readable | **ours right on the part** (D-272); 23.99 not machine-confirmed; fallback is main's 34.95 (+10.96 goods) |
| R08 spar tubes | qty 3, text "spar 0.90" | qty 2, text "3 -> 2 tubes, spar 0.95 m" | unit price 12.26 equal on both; page not re-read (qty is a design fact, not a price) | **ours right** (T-115 / D-272, D-278; BUILD-GUIDE-A.md:851 "Spar, CF tube 12x10 x 0.95 m"); main's 2026-12-08 webfetch confirmed only the unit price |
| R09 14x12 tube | qty 1, 15.36 | qty 0 (kept in CSV, dropped by importer) | not read (qty, not price) | **ours right** (CSV R09 text, T-115 / D-272) |
| R16 10x8 arm tube | absent | qty 2 x 14.50 | https://www.readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes: "3k Carbon Fiber Tube: 10mm x 8mm, 1m Long, Matte" $14.50 In Stock (plain 10x8 $11.44 In Stock, bulk) | **ours right**; the arms are 10x8 in the current CAD (R16 text); 14.50 confirmed |
| S1 silicone 30A sheet | absent | 1 x 10.19, Zoro G7934115 | https://www.zoro.com/e-james-sheet-rubber-14-6-x-6-silicone-30-2830-14p-2830-14p/i/G7934115/: HTTP 403, not readable | line is required by D-274 (ours right that it exists); price per CSV note: Dillon browser read 2026-12-08; not confirmed by me |
| S2 Permatex RTV | absent | 1 x 5.37, Amazon B0002UEPVI | not opened (Amazon returned 503 for the three other Amazon URLs) | line exists by D-274 / T-135; 5.37 is Dillon's 2026-12-08 read per CSV, not confirmed by me |
| G05 anemometer | no URL, no verified record | Amazon search URL, 12.99, 2026-12-08 | not opened | same price; ours has the later record |
| R05, R11, R13, R15 | older text (16 deg cant; 15.6 g strips; hinge preload strips; "R09 stays") | corrected text (17 deg D-189; 10.5 g strips T-123c; preload strips removed D-271; R09 qty 0) | text only | **ours right** (CSV cites the correcting task) |

### A.4 Totals
| Set | Goods total | Lines | How |
|---|---|---|---|
| main | 1418.57 | 55 | sum(qty x unit_cost_usd), PyYAML on main_plane.yaml; equals the T-183 / test pin |
| PR16 | 1408.12 | 57 | same on pr16_plane.yaml |
| ours (CSV) | 1408.12 | 57 with qty > 0 | same on BOM-A.csv; equals the goods figure in CLAUDE.md |
| accurate set | **1408.32** | 57 | CSV with P04 45.66 to 46.11 (+0.45) and V02 23.08 to 22.83 (-0.25); every other differing line resolves to the CSV value |
| unresolved inside it | B03 9.99 (main 17.00, delta 7.01), V07 23.99 (main 34.95, delta 10.96), S1 10.19 and S2 5.37 (unreadable by me), W07 0.31 per ft (CSV note: no page supports it, EST), R12 10.99 (now Back Order) | | if B03 and V07 revert to main's prices: 1408.32 + 7.01 + 10.96 = 1426.29 |
| reconciliation | main - ours = 10.45 = 7.01 (B03) + 5.21 (M02: 8.99 - 2 x 1.89) + 0.45 (P04) + 12.26 (R08 third tube) + 15.36 (R09) + 4.01 (R12) - 0.25 (V02) + 10.96 (V07) - 29.00 (R16) - 10.19 (S1) - 5.37 (S2) | | arithmetic, checked |
Budget effect: +0.20 goods is about +0.22 on spend at 10.25 % tax, so the CLAUDE.md margin $17.26 would be about $17.04 (EST; bom_a.py was not re-run).

## B. Build-step text

### B.1 Structure
- Main: 44 steps. Step 44 is "mass proxies (hardware lumps, wiring harness)" (2 ids, no tool, no pipe text). Steps 1 to 43 have "ID: Title | line | Check: ..." notes and a `tool` field (hand-edited, D164, a32fc1b per T-183). PR16 has 49 steps with long importer notes, no pipe text, no `tool`.
- Ours: redesign/qp/A/cad/out/build-sequence-a.json counts: 77 steps = 48 main + 16 bench + 13 marker + 4 spar_bench; 137 unique parts, 162 placements. Source: cad/a_assembly_plan.py STEPS; long text: BUILD-GUIDE-A.md (2778 lines, "Step n of 77").
- All 43 main ids exist in ours (A1 B1 A2 A3 A4 A5 B2a B2b1-4 B3 B4 C1 C1a C1b C2 C2a C2b C3-C9 D1 D2 D3 D4 D2a D5 D5b E1 E2 E3 E3a E3d E3c E4 E4a E5 E7). Main folds our C2 + C2c into C2 and our E3 + E3e + E3f + E3g into E3.
- Ours but not on main (34): cage bench steps B0a, B0b, B0c, B0d, B0e, B0f, B0g1-4, B0h, B0i1-4, B0j1, B0j2 (17); bench markers B0m, B0k, B1a, B1b (4); spar bench A2b (1); markers B2c, D0, E3b, E3h, E4p, E4b, E6a, E6 (8); splits C2c, E3e, E3f, E3g (4). Main has no step for the hub / arm-tube bench build, motor-lead threading, any soldering, XT90 re-termination or servo-lead threading.

### B.2 Main's text against our plan and guide
| main step | main says | ours (file:line) | class |
|---|---|---|---|
| A1 | ShopBot "S5010 core (245 x 900 mm)" | 245 x 950 mm (BUILD-GUIDE-A.md:117; D-278, TE strips :152) | contradicts (dimension) |
| A2 | "Cut the 12x10 carbon spar to 900 mm; push it from the right tip ... bond it" | 950 mm (guide:843, :863); slid in WITH five bonded plugs (guide:1023) | contradicts (dimension) |
| A3, A4, A5 | plugs "pushed up the bore" to y 0, +300, +380, -300, -380 after the spar is in the wing | plugs fixed on the bench into the bare spar (a_assembly_plan.py:53-56, A2b..A5; guide:880, :946), then A2 slides spar and plugs in (D-270) | contradicts (order); the plug positions agree |
| B4 | "fill it with 12,500 cSt silicone"; tool "12,500 cSt silicone" | 40,000 cSt FPR040000 (guide:1267, :1284; D-283) | contradicts (value) |
| C9 | "four EVA/PE pads 12 x 15 x 30 mm" | 12 x 15 x 33 mm (guide:1813; D-277) | contradicts (dimension) |
| D2 | "Drill the arm hole 1.3 mm at 8.5 mm"; tool "1.3 mm drill" | 1.90 mm drill at 8.5 mm (guide:1931; D-271) | contradicts (dimension, tool) |
| D4 | "Z-bend the 1.2 mm rod into the 1.3 mm arm hole"; "rod test at 91 N passed"; tool "7.9 kg weight or spring scale" | 1.83 mm DuBro 2-56 rod, 1.90 mm hole (guide:1990, :1998; D-269); a different receipt test (guide:2010); "91 N" and "7.9 kg" not found in the guide (grep "91 N" no match) | contradicts (part, dimension); the check is unsupported |
| E2 | "seat four M2 thin nuts" in the bosses | FC posts carry no nuts; the nuts sit under the carrier (a_assembly_plan E2 caption; guide:2270) | contradicts (location) |
| E3 | "Stick the FC on four 3 mm foam-tape pads"; "hard mount" | soft mount: wedges, four inclined silicone 30A pads bonded with RTV, carrier, spacers (a_assembly_plan E3e; guide:2239-2280; D-272 / D-274) | contradicts (part, method) |
| E3a | screws "into the boss nuts" | into the thin nuts under the carrier plate, "not the wing bosses" (a_assembly_plan E3a) | contradicts (location) |
| E7 | "Cover, FC annex and RX hood fit" | RX hood deleted, RX under the aft annex roof (a_assembly_plan E7; D-272) | contradicts (part) |
| C2 | "lead strip 10.0 g each" | guide:1437 says 10.0 g too, but CSV R11 says the CAD strips are 10.5 g (T-123c, cad_mass.json) | main equals our guide; **our guide and R11 disagree**, needs a look |
| B1 | motors on X-mounts, cup bolts, props, dock from below | same as B0m, B1a, B1b, B1 | rewording |
| B2a, B2b1-4, B3, C1, C1a, C1b, C3-C8, D1, D3, D5, D5b, E1, E3d, E3c, E4, E4a, E5 | | titles, order and directions agree for those I opened (a_assembly_plan.py:58-60, guide:1341, :1950, :2068); mass numbers in main's Check fields not verified | rewording / agree |

Tools main adds that our guide supports: Tormach 440 / knee mill for C5 (guide:1674), ShopBot with hot-wire backup for C3 (guide:1588), VHB-class foam tape for the ESC bosses (guide:2226). Not supported or contradicted: 1.3 mm drill (D2), 7.9 kg weight (D4), 12,500 cSt silicone (B4). Other tool entries not individually checked.

## C. Everything else in main's concept-a-reborn data (parse of both refs, c_diff.txt)
| field | main | PR16 | current (OURS) | note |
|---|---|---|---|---|
| description | "0.90 m x 0.245 m XPS-foam wing ... D-264, 1.918 kg EST" | "0.95 m span ... 0.2262 m2, NP 45.9 mm ... D-283, 1.963 kg EST predicted ..." | span 0.95 m (CLAUDE.md, D-278; params-A.json:618), predicted 1.9625 kg (params-A.json:870, :889), D-283 (params-A.json:899) | PR16 is current; main is the D-264 value |
| components | 131 | 139 | 137 parts + HRN-001 + HRD-001 lumps (build-sequence-a.json counts, T-183) | main lacks avn-011 (FC carrier), avn-012 (spacers), avn-013 (wedges), mec-009-l/r, wng-015-l/r, wng-016; 34 shared ids have different mass_g (e.g. avn-007: 1.0 g foam tape vs 0.25 g silicone pads) |
| components mass sum (mass_g) | 1674.7 | 1714.2 | not compared with cad_mass.json | simple sums of the yaml, lumps included |
| attachments | 176 | 185 | n/a | 174 differing entries, mostly index shifts plus the new TE-strip and soft-mount edges |
| requirements | mtow_g 1470, cruise_speed_mps 18, stall_speed_max_mps 13.85, budget_usd 2000, transport_box_mm [1200, 500, 400] | identical | params-A.json:19 req.mass_gate_kg 1.47 (A-P1, "weigh-in gate", note D-190); params-A.json:295-303 box limit 1.2 x 0.5 x 0.4 m; cruise 18 (params-A.json:629 value 18.0 is a different key, not matched) | mtow_g 1470 is stale against the predicted 1.9625 kg (CLAUDE.md: mass not a gate, flying limit 2.163 kg); which number the hangar should show is a team decision (needs Dillon). stall_speed_max 13.85 not traced here |
| morphology | flying-wing, tailsitter, tail none, 4 propulsion | identical | matches | same |
| flight | cl_max 0.75, rho 1.2 | identical | params-A.json:621-625 CLmax 0.75 EST (TP-11 measures it) | same |
| propulsion max_thrust_n | 11.7 per motor, comment above it says "max_thrust_n 8.81 = 898 gf x 9.807 ... Q_M_SPIN_MAX 0.90 cap" | identical | not resolved: I did not run prop_a.py; CLAUDE.md says the cap is now a voltage-scheduled Lua with static fallback Q_M_SPIN_MAX 0.94 (D-277) | the value and its comment disagree in both refs; which is current: cannot tell |
| lineage / notes / files | "dbf-combined@ ..." (empty hash) | "dbf-combined@a77e7de4" | HEAD a77e7de4 for the design, c53fca0a for BOM links | provenance only |
| transport.disassembly | 131-id list | 139-id list | n/a | follows components |
Current for all of the above: PR16 (a77e7de4 data), except mtow_g 1470 and max_thrust_n 11.7 vs 8.81 which are open in both.

## D. What it would take (exact value changes; no merge method chosen)

### D.1 Main should take ours (BOM-A.csv / PR16 value is right)
| line | field | from (main) | to | evidence |
|---|---|---|---|---|
| M02 | item, qty, unit, url | RMRC 10 pc set, 1 x 8.99 | DuBro Kwik-Link 2-56, 2 x 1.89, .../dubro-kwik-link-on-12-2-56-rod-1-pkg- | D-269; page read 2026-12-09 |
| R08 | qty, text | 3, spar 0.90 | 2, spar 0.95 m | CSV R08; guide:851 |
| R09 | line | present, qty 1 | removed (qty 0) | CSV R09 text, T-115 / D-272 |
| R12 | item, unit, supplier, url | 12,500 cSt Amazon 15.00 | 40,000 cSt FPR040000 AMain 10.99, p577361 URL | D-283; page read 2026-12-09 (Back Order) |
| R16, S1, S2 | missing lines | absent | add: R16 2 x 14.50, S1 1 x 10.19, S2 1 x 5.37 | CSV rows; R16 page read 2026-12-09 |
| B03 | item, unit, url | 17.00, B0F52QCK3T | 9.99, B09K7G51KJ | CSV 2026-12-08/09 Dillon read; page not readable |
| V07 | item, unit, supplier, url | SparkFun 34.95 | SanDisk 23.99 Amazon B08GY9NYRM | D-272; Amazon page not readable |
| R05, R11, R13, R15, G05 | text, url | older text | corrected text, G05 search URL | CSV notes |
| components and attachments | 8 missing ids (avn-011, avn-012, avn-013, mec-009-l, mec-009-r, wng-015-l, wng-015-r, wng-016), avn-007 silicone pads, 34 mass diffs | D-264 set | the PR16 / a77e7de4 set | C |
| assembly.sequence | B.2 rows with "contradicts": A1, A2, A3-A5 order, B4, C9, D2, D4, E2, E3, E3a, E7 | D164 text | text consistent with the guide (950 mm, 40,000 cSt, 33 mm, 1.90 mm hole, 1.83 mm rod, silicone soft mount, plugs on the bench) | B.2 |
| description | span, mass, decision | 0.90 m, 1.918 kg, D-264 | 0.95 m, 1.963 kg, D-283 | C |

### D.2 Ours should take main's (then BOM-A.csv needs the change too)
| line | field | from (ours) | to | evidence |
|---|---|---|---|---|
| P04 | unit_usd (and date_checked, status) | 45.66, 2026-11-14 | 46.11, date 2026-12-09 | page read 2026-12-09; main's webfetch 2026-12-08 |
| V02 | unit_usd, note | 23.08 ("COST.md"), 2026-11-14 | 22.83, source URL page | page read 2026-12-09 |
| goods | pins in bom_a.py output, CLAUDE.md, MANUFACTURING-STRATEGY.md, order files | 1,408.12 | 1,408.32 (margin about $17.04) | A.4; bom_a.py not re-run |
| main's U20.8 date records | dates for G01, M01, P02, R02, R07, V01, W02, W03, W08 | 2026-11-14 to 11-15 browser | optionally 2026-12-08 webfetch | main's evidence URLs; prices equal, so a record-only change |
| C2 (guide) vs R11 | lead strip mass | guide 10.0 g, R11 note 10.5 g | to be reconciled in OURS | guide:1437; CSV R11 |

### D.3 Needs Dillon or Tristan
- R12: AMain 40,000 cSt FPR040000 is Back Order on 2026-12-09; lead time against the 2027-01-29 go/no-go (Dillon).
- B03, V07, S1, S2: prices could not be machine-checked (Amazon 503, Zoro 403); a person must re-read before ordering. V07 fallback (SparkFun 34.95) costs +10.96.
- W07: 0.31 per ft is EST with no vendor page (CSV note); unchanged between main and ours.
- mtow_g 1470 in requirements: show the old gate, or the predicted 1.9625 kg / flying limit 2.163 kg (Dillon; also affects the importer mapping `P:req.mass_gate_kg` to `requirements.mtow_g`, core/hangar/importers/dbf_claims.py:25 per T-183, Tristan's code).
- max_thrust_n 11.7 vs comment 8.81 (and the D-277 cap change): Dillon / the propulsion owner to say which is current.
- Which BOM source the hangar treats as primary (main's U20.8 webfetch records vs our CSV): both are right on different lines (P04, V02 main; M02, R08, R12, R16 etc. ours).
- Tristan: test pins (tests/test_build_index_design.py: 55 rows, 1418.57, 43 stages) change with any of the above; `designs/` PR may not touch `tests/`.

## Not checked
- Amazon pages (B03 x2, V07, S2) and Zoro (S1) could not be read (503 / 403 / not tried for S2); G05 search page and the 9 lines whose main and CSV prices already agree were not re-read.
- Vendor stock and price are as of the read time on 2026-12-09 only; no other shop was searched for alternatives.
- main's "W35-S2 / U20.8" evidence lines were taken from plane.yaml text, not re-opened.
- Build step Check fields (CAD masses such as 100.1 g, 155.9 g, 26.0 g) were not compared with cad_mass.json; the plugs' y positions and step order were compared only for the steps listed in B.2; the order of main's steps C2 to D5b against ours was not compared line by line.
- The T-183 report's counts of bench-tagged (20) and marker (13) steps differ from build-sequence-a.json counts (16 bench + 4 spar_bench, 13 marker); not reconciled here.
- Thrust rating (11.7 vs 8.81 N), stall_speed_max_mps 13.85 and the "cruise_speed" requirement were not traced to params-A.json.
- Main vs PR16 differences in components, attachments, files and transport were counted (124 component, 174 attachment diffs) but not read one by one beyond the first six of each.
- Whether PR16's data passes main's gates, and the importer behaviour for R09 beyond "57 rows in PR16", was not run.
- Order files (ORDER-1.csv) and MANUFACTURING-STRATEGY.md were not opened.
- HANGAR was only read through git; no CI or pytest was run.

## Sources opened (read 2026-12-09)
- Local: knowledge/hangar-main-vs-our-viewer-work-2026-12-09.md (whole); redesign/qp/A/BOM-A.csv (parsed; B03, B04, G05, M02, P04, R07, R08, R09, R12, R16, S1, S2, V02, V07, W07 notes read); redesign/qp/A/cad/a_assembly_plan.py (lines 1-60); redesign/qp/A/cad/out/build-sequence-a.json (all 77 titles; text of 37 steps); redesign/qp/A/BUILD-GUIDE-A.md (grep with line numbers); redesign/qp/A/params-A.json (grep); redesign/qp/A/bom_a.py (grep); redesign/params/CHANGE-LOG.md (grep D-262, D-264).
- HANGAR via git (read only): origin/main:designs/concept-a-reborn/plane.yaml and 87f188d:designs/concept-a-reborn/plane.yaml (full YAML parse); origin/main:core/hangar/importers/dbf.py (grep mtow_g); origin/main grep of importers.
- Vendor pages opened: readymaderc.com SpeedyBee ESC (86873), RadioMaster RP3 (85670), DuBro Kwik-Link 2-56, RMRC 10 pc pushrod set, carbon-fiber-tubes category; amainhobbies.com FPR040000; sparkfun.com microSD 32GB Class 10. Failed: amazon.com/dp/B09K7G51KJ, /dp/B0F52QCK3T, SanDisk B08GY9NYRM (HTTP 503); zoro.com G7934115 (HTTP 403).
