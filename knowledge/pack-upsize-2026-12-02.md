# 4S pack upsize candidates (3,000-3,500 mAh) for the cruise-time shortfall

Task T-116 (AM-102). Date checked for every URL: 2026-12-02. Same fallback layout as knowledge/elevon-load-path-2026-12-02.md (no TEMPLATE file). The conductor picks; nothing here selects a pack. "not found" = searched, not located; EST = scout arithmetic or unverified; "snippet only" = web-search summary, page NOT opened, not evidence.

## Question
Cruise check is 4.4 % short (193.1 s vs 201.6 s), so about >= 2,950 mAh usable-equivalent is needed in a pack that fits the existing tray and strap (20 x 300 mm) and costs <= $58.89 each (margin $7.81 over 2 packs). Which 4S 3,000-3,500 mAh packs (XT60/XT90, >= 75C or >= 80 A continuous) exist, from which vendors, at what price, mass, size?

## Constraints read from the repo
| Item | Value | Source |
|---|---|---|
| Current pack W01 | RDQ Series 4S 2800 mAh 100C XT60, 270 g, $54.99, qty 2, ship_group RDQ, page dated 2026-11-19 | redesign/qp/A/BOM-A.csv row W01 |
| Modelled pack | PACK_L x PACK_W x PACK_H = 107 x 33 x 46 mm (L along y, W along x, H along z) | redesign/qp/A/cad/amodel/electrical.py line 576 |
| Tray end walls | inner face |y| 54.0 mm, i.e. 108 mm inside for a 107 mm pack (0.5 mm clearance each end) | redesign/qp/A/cad/amodel/common.py line 54 |
| Tray width (x) | tray plate x -57 to about -2.8 mm; pack x range 33 mm, held by two 20 mm straps | common.py lines 50, 56-57 |
| Pack height limit | 46 mm is the modelled value; a separate cover-roof clearance limit not found (not read) | electrical.py |
| Fit rule used below | length <= 107 mm (hard, wall to wall 108); width <= about 33-35 mm and height <= 46 mm (EST, check CAD) | scout |
| Shipping groups in BOM | RMRC $15.00, TMotor / Amazon / Prusa $10.71 each EST, Local $0 (RDQ is a ship_group in the BOM rows; its rate is not in the bom_a.py header read) | redesign/qp/A/bom_a.py lines 7-8; BOM-A.csv W01 |
| Vendor group for this task | RDQ (W01) and RMRC (W02, W03, W08 etc.) are both existing groups. GNB at Epic FPV (Canada), KiwiQuads (NZ), HobbyKing, Motion RC, Ovonic, CNHL, Tattu-direct would each be a NEW group (EST $10.71-$15 per the BOM convention; real rate not read) | BOM-A.csv, bom_a.py |

Note on the cap: $58.89 equals the Epic FPV GNB listing price quoted in a search summary, which is in CAD, not USD (see below). The USD cap stands as given in the brief.

## Candidates
Energy = mAh x 14.8 V. Wh/g and gain are scout arithmetic against baseline 2800 mAh x 14.8 V = 41.44 Wh, 270 g, 0.1535 Wh/g.

| # | Pack | Vendor / group | Price | Stock | Mass | Dims (mm) | Rating | Energy | Wh/g | dWh vs base | dmass vs base | Fits tray? | Under $58.89? | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | RDQ 2800 mAh 4S 100C XT60 (baseline) | RDQ (in BOM) | BOM $54.99 (2026-11-19); RDQ page returned HTTP 429 today, not re-read; a search summary showed $48.99, snippet only | BOM: in stock; today not read | 270 g (BOM) | 107 x 33 x 46 (CAD) | 100C, 280 A | 41.44 Wh | 0.1535 | - | - | yes (it is the tray) | yes | BOM-A.csv; S1 |
| 1 | GNB 4S 3000 mAh 100C XT60, "short" body | KiwiQuads NZ (new group, NZ ship, not US) | "$84.99" no currency shown (NZ store, probably NZD, not stated) | Out of stock | 281 g | 34 x 39 x 107 (order as given on page; assume W x H x L) | 100C continuous, 200C burst | 44.40 Wh | 0.1580 | +2.96 Wh (+7.1 %) | +11 g (+4.1 %) | length yes (107); width 34 vs 33 modelled (+1 mm, EST check); height 39 <= 46 yes | price not comparable (NZ, no USD); out of stock | S2 |
| 1b | Same GNB 3000 mAh 4S 100C XT60 | Epic FPV (Canada, new group) | $58.89 CAD per search summary; page NOT opened (HTTP 429 twice); snippet gives about 285 g, 4S1P, stock not seen | not found | about 285 g (snippet only) | not found | 100C (snippet only) | 44.40 Wh | 0.1558 if 285 g | +2.96 Wh | +15 g if 285 g | not verified | not verifiable: CAD, import / shipping / duty not read; 58.89 CAD is below 58.89 USD numerically but is not USD | snippet only (search listing for https://epicfpv.ca/products/gnb-4s-14-8v-3000mah-100c-lipo-battery-xt60) |
| 2 | GNB 4S 3000 mAh 100C XT60, "long" body | KiwiQuads NZ | "$84.99" no currency | Out of stock | 285 g | 22 x 44 x 136 | 100C / 200C burst | 44.40 Wh | 0.1558 | +2.96 Wh | +15 g | NO (136 mm > 107 mm) | no | S3 |
| 3 | Tattu 4S 3200 mAh 45C XT60 | RMRC (in BOM) | $57.68 | Discontinued (notify-me) | 361 g net +-20 g | 136 x 44 x 29 | 45C cont (144 A), 90C burst | 47.36 Wh | 0.1312 | +5.92 Wh (+14.3 %) | +91 g (+33.7 %) | NO (136 mm) | yes ($57.68) but not buyable | S4 |
| 4 | RMRC Orange 4S 3300 mAh 35C XT60 | RMRC (in BOM) | $29.99 (was $44.99) | Discontinued (notify-me) | 343.5 g incl. wires and connector | 135 x 43.8 x 27.3 | 35C cont (115.5 A by 35 x 3.3, EST arithmetic) | 48.84 Wh (listed name says 48.8 Wh) | 0.1422 | +7.40 Wh (+17.9 %) | +73.5 g (+27.2 %) | NO (135 mm) | yes but not buyable | S5 |
| 5 | Ovonic 4S 3500 mAh 130C XT60 | rcdrone.top (page HTTP 403) | not found | not found | 370 g (search snippet only) | not found | 130C (snippet only) | 51.80 Wh | 0.1400 if 370 g | +10.36 Wh | +100 g | not verified | not verified | snippet only; page 403 (https://rcdrone.top/products/ovonic-3500mah-lipo-battery-2) |
| 6 | Turnigy Graphene 4S 3000 mAh 100C XT90 | HobbyKing (page HTTP 403) | not found | not found | not found | not found | 100C (snippet only) | 44.40 Wh | not found | +2.96 Wh | not found | not verified | not verified | snippet only |
| 7 | Admiral 4S 3000 mAh 35C XT60 | Motion RC | not found | not found | not found | not found | 35C (snippet only; 105 A, EST) | 44.40 Wh | not found | +2.96 Wh | not found | not verified | not verified | snippet only |
| 8 | CNHL 4S 3,000-3,500 mAh 100C | CNHL / RDQ / GetFPV | not found: only 1100-2000 mAh Black Series 100C in search results; a "3200 mAh 30C Shorty" XT60 exists on chinahobbyline.com (snippet only, below the 75C / 80 A test unless 30C x 3.2 = 96 A counts, EST) | not found | not found | not found | see left | 47.36 Wh (3200) | not found | not found | not found | not verified | not verified | snippet only |
| 9 | Tattu 4S 3,000-3,500 mAh >= 75C | any | Only Tattu 3200 mAh 45C (row 3) found | - | - | - | - | - | - | - | - | - | - | - |
| 10 | RDQ 4S 3,000-3,500 mAh | RaceDayQuads | not found. Search summary listed RDQ 4S 2800, 2200, 1500, 1300, 5500 (445 g, 36 x 44 x 139 mm, 70C) and no RDQ 4S between 2800 and 5500. RDQ collection pages were HTTP 429 and could not be opened. | - | - | - | - | - | - | - | - | - | - | snippet only |
| 11 | RMRC 4S 3,000-3,500 mAh >= 75C | ReadyMadeRC | not found. RMRC pages opened: only Tattu 3200 45C and Orange 3300 35C, both discontinued; search also shows Orange 4200 / 5100 at 35C (not opened, 135+ mm class, too large) | - | - | - | - | - | - | - | - | - | - | S4, S5 |

## Findings (numbers as found)
- Fit: of every pack with a page actually opened, only the GNB 3000 mAh "short" body (34 x 39 x 107 mm) matches the 107 mm tray length. Every "long" 3,200-3,300 mAh brick is 135-136 mm long and would not fit the 108 mm tray (would need a CAD change to the tray, hub and straps).
- Cost: the one fitting pack is out of stock at the only vendor page opened and the price there carries no currency (NZ store). No US-vendor price for the GNB 3000 short was read. The only other price seen for GNB 3000 is $58.89 CAD (snippet), not USD.
- Gap: no 4S 3,000-3,500 mAh pack >= 75C was found at RDQ or RMRC (the two vendors already in the BOM). A fit pack from them does not exist in the pages that could be read; RDQ pages were rate-limited (HTTP 429) and could not be re-read, so "RDQ lists none" rests on a search summary only.
- Energy per mass: the GNB short pack adds 7.1 % energy for +4.1 % mass (0.158 vs 0.1535 Wh/g), the best ratio of the opened pages. Tattu 3200 (0.131) and Orange 3300 (0.142) are heavier per Wh and do not fit.
- Required energy: >= 2,950 mAh needs 43.7 Wh (EST 2,950 x 14.8 V); the GNB 3000 (44.4 Wh) clears that by 1.7 %. 4.4 % shortfall closed: 3000/2800 = +7.1 %.
- Mass effect: +11 g per pack, +22 g for two packs if both are flown (BOM qty 2 is one flight pack plus one spare, so +11 g on the aircraft; EST). The CG, pack aft travel and the 1.920 kg mass figure would shift by that amount; not computed here.
- Width: the GNB short is 34 mm vs 33 mm modelled, 1 mm wider; the pack x range is bounded by hub and straps (common.py), so a CAD check is needed.
- Connector: GNB is XT60, same as W01; the build already re-terminates to XT90 (W10).
- Shipping: LiPo ships ground only from RDQ (BOM note "ground shipping only"). GetFPV page text (search summary) says it cannot ship LiPo by air. Shipping of a new vendor not read.

## Cost to us
| Candidate | Mass | Parts | Money | Complexity / time |
|---|---|---|---|---|
| GNB 3000 short (1 / 1b) | +11 g per pack vs W01 (281 vs 270 g) | same count (qty 2 swap) | USD price not found; $58.89 CAD (about USD 41-43, EST, no rate page read) from a snippet; new ship group EST $10.71-$15 + import / duty not read | new vendor; stock was out at KiwiQuads; width +1 mm and CG check; XT90 swap unchanged |
| Tattu 3200 / Orange 3300 | +73 to +91 g per pack | same | $57.68 / $29.99 but discontinued | tray, hub and straps redesign (136 mm long), CG; not buyable |
| Ovonic / Turnigy / Admiral / CNHL | not verified | same | not verified | pages blocked or not opened |

## Sources opened (all fetched 2026-12-02)
- S1 Repo: redesign/qp/A/BOM-A.csv (W01 row and ship groups), redesign/qp/A/cad/amodel/electrical.py line 576 (pack 107 x 33 x 46), redesign/qp/A/cad/amodel/common.py lines 50-57 (tray), redesign/qp/A/bom_a.py header (shipping EST per group).
- S2 https://kiwiquads.co.nz/product/gnb-battery-14-8v-100c-3000mah-4s : GNB 3000 mAh 4S short, $84.99 (currency not stated), out of stock, 281 g, 34 x 39 x 107 mm, 100C / 200C burst, XT60.
- S3 https://www.kiwiquads.co.nz/product/gnb-battery-14-8v-3000mah-100c-4s-long/ : GNB 3000 mAh 4S long, $84.99, out of stock, 285 g, 22 x 44 x 136 mm, 100C / 200C, XT60.
- S4 https://www.readymaderc.com/products/details/tattu-3200mah-45c-4s-xt60 : $57.68, discontinued, 361 g +-20 g, 136 x 44 x 29 mm, 45C / 90C, XT60, 47.36 Wh.
- S5 https://www.readymaderc.com/products/details/rmrc-orange-series-3300mah-4s-35c-lipo-xt60-48-8wh : $29.99 (was $44.99), discontinued, 343.5 g, 135 x 43.8 x 27.3 mm, 35C, XT60.
- Failed to open (not evidence): racedayquads.com product, collection and 1500 mAh pages (HTTP 429, retried 4 times), epicfpv.ca GNB page (429 twice), getfpv.com RDQ 2800 page (403), rcdrone.top Ovonic 3500 (403), hobbyking Turnigy Graphene 3000 (403). Statements marked "snippet only" come from web-search summaries of these pages.
- Unblocking step for the conductor: re-open the RDQ 2800 page (to re-confirm $54.99 and any 3000+ listing) and the Epic FPV GNB page (USD / CAD, stock, mass) after the rate limit clears; also look for a US reseller of GNB 3000 short (RDQ lists GNB 1550 per a search summary, so RDQ may carry the 3000).
