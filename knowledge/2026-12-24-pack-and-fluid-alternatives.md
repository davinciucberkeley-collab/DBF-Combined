# Flight pack and damper fluid alternatives, 2026-12-24 (T-332, AM-458, D4 and D6)

Scout file. No TEMPLATE file exists in knowledge/, so this follows the fallback layout of knowledge/pack-options-2026-12-21.md. W01 and R12 stay the chosen parts; this is a list to have ready. No design, BOM or CAD file was edited. Date read for every URL: 2026-12-24.

"read" = the page was opened. "snippet" = search result only. "—" = not stated or not found. Tax and shipping were not read unless stated.

## Question
If W01 or R12 cannot be had in time, which same-class pack (4S LiPo, 2,600 to 3,000 mAh, 270 +- 10 g, max 107 x 33 x 46 mm, XT60, 75 A peak / 22 to 44 A steady) or same-viscosity fluid (silicone, 40,000 cSt, about 5 ml) could replace it, and what would have to be re-run?

## Chosen parts today
| Item | Price | Stock text | Restock notice or date | Source |
|---|---|---|---|---|
| W01 RDQ 4S 2800 mAh 100C, XT60, 107 x 33 x 46 mm, 270 g (+-1 %) | $54.99 | page data "OutOfStock" (read) | none found: no date, and no notify-me text in the page HTML (a script-loaded button would not show in that) | https://www.racedayquads.com/products/rdq-series-11-1v-4s-2800mah-100c-lipo-battery-xt60 |
| R12 Flash Point 40,000 cSt 75 ml FPR040000 | $10.99 + $2.99 shipping | "Back Order" (read) | no date; page offers back order, and a stock notification after log-in | https://www.amainhobbies.com/flash-point-silicone-differential-oil-75ml-40000cst-fpr040000/p577361?v=568456 |

W01 page also says lithium batteries ship by ground only and not internationally.

## Part 1: pack candidates
No pack was found that meets every limit. All below state 100C (280 to 300 A nominal, well above 75 A), 14.8 V, XT60.

| # | Pack and seller | mAh | Mass | L x W x H (mm) as stated | Price | Stock text | Read or snippet | Limit broken |
|---|---|---|---|---|---|---|---|---|
| A | GNB (Gaoneng) 4S 2800 100C, maker store https://www.gaoneng.shop/products/gaoneng-gnb-4s-14.8v-2800mah-100c-xt60-lipo-battery | 2800 | 272 g +-8 | 107 x 34 x 37 (page: H 37, W 34, L 107) | $38.00; ships from China, about 2 to 3 weeks | no stock text; "Add to cart" shown | read | size: 34 vs 33 (+1 mm) |
| B | same GNB 2800, Rotorama (Europe) https://www.rotorama.com/product/gnb-2800mah-4s-100c | 2800 | 267 g | 107 x 34 x 37 | EUR 41.29 | "In Stock"; shop closed 24.12.2026 to 3.1.2027; USA shipping not stated | read | size +1 mm. Page text says 120C, spec list 100C |
| C | same GNB 2800, KiwiQuads (NZ) https://kiwiquads.co.nz/product/gnb-battery-14-8v-100c-2800mah-4s | 2800 | 267 g +-8 | 107 x 34 x 37 | $74.99 (currency not stated) | "Out of stock" | read | size +1 mm; not in stock |
| D | XTR 4S 3000 100C, Answer RC (UK) https://answer-rc.com/xtr-batteries/12339-xtr-4s-starter-box-148v-3000mah-100c-xt60-lipo-battery.html | 3000 | 281 g +-10 | 107 x 34 x 39 (page: H 39, W 34, L 107) | GBP 60.76 incl. VAT; USA shipping not read | "In Stock", "Last items" | read | mass +1 g over 280 nominal; size +1 mm |
| E | XTR 4S 3000 100C, RSRC (Europe) https://rsrc.biz/en/batteries/8783-xtr-lipo-battery-3000mah-148v-xt60-100c.html | 3000 | 285 g | 107 x 34 x 39 | EUR 59.90; USA shipping not read | "IN STOCK" | read | mass +5 g over; size +1 mm; title says "14.8V HV", so LiHV is not ruled out: confirm before any use |
| F | GNB 4S 3000 100C short, maker store https://www.gaoneng.shop/products/gaoneng-gnb-4s-14.8v-3000mah-100c-lipo-battery-xt60-1 | 3000 | 293 g +-10 | 107 x 34 x 39 | $41.00 | no stock text; "Add to cart" shown | read | mass +13 g over 280; size +1 mm |
| G | GNB 4S 3000 100C short, KiwiQuads https://kiwiquads.co.nz/product/gnb-battery-14-8v-100c-3000mah-4s | 3000 | 281 g | 107 x 34 x 39 | $84.99 (currency not stated) | "Out of stock" | read | mass +1 g; size +1 mm; not in stock. Disagrees with F on mass (281 vs 293 g) |

Same RDQ pack from other US sellers (meets all limits, if stock appears):

| Seller | Price | Stock | Read or snippet |
|---|---|---|---|
| FlyFive33 https://flyfive33.com/products/rdq-series-14-8v-4s-2800mah-100c-lipo-battery-xt60 (107 x 33 x 46 mm, 270 g) | $54.99 | page data "OutOfStock" | read |
| GetFPV https://www.getfpv.com/rdq-series-2800mah-4s-100c-lipo-battery-xt60.html | — | — | snippet (page refused, HTTP 403); snippet says GetFPV does not air-ship LiPo |
| WREKD https://wrekd.com/products/rdq-series-14-8v-4s-2800mah-100c-lipo-battery-xt60 | — | — | snippet (HTTP 429) |

Rejected on opening: GNB 3000 "long" at Drone Dynamics (https://dronedynamics.ca/products/gnb-4s-14-8v-3000mah-100c-lipo-battery-xt60): 22 x 44 x 136 mm (29 mm too long), 285 g, CAD 58.89, out of stock. Note that the same seller title is used for short and long bricks, so check the size before ordering. Longer 3.2 to 3.3 Ah bricks: see knowledge/pack-options-2026-12-21.md.

The RDQ product images carry the file name "gnb-rdq-series-..." which suggests Gaoneng makes the RDQ pack (inference, not stated on the page). The GNB 2800 is still a different case size (37 x 34 against 46 x 33), so it is not a drop-in copy.

### What must be re-run if chosen
Rule of thumb from knowledge/cruise-margin-options-2026-12-21.md (EST, computed at an earlier state): about 0.1723 s of cruise per mAh and -0.267 s per gram. Stall: about +11 g alone takes 1.3 Vs to the 18.00 m/s limit (same note in pack-options file).

| # | Mass / CG (CG, hover, stall claims) | Size (tray, straps, bay cover CAD, 3-D checks) | Capacity (cruise) |
|---|---|---|---|
| A | +2 g nominal (up to +10 g): re-state mass and CG; small | yes: cross-section 34 x 37 instead of 33 x 46. With 34 along chord, +1 mm in x and 9 mm lower (needs pad or strap change, pack CG moves about 4.5 mm down if the floor stays). With 37 along chord, +4 mm in x. Redraw tray lips and strap loops, re-run collide and assembly checks | none (2800) |
| B, C | -3 g nominal (to -11 g): re-state mass and CG; small | same as A | none |
| D | +11 g (up to +21 g): CG, stall (about at the limit), hover, landing sim (thin) | yes: 34 x 39; same redraw | +200 mAh, about +34 s less about 3 s for mass (EST) |
| E | +15 g: as D, stall past the limit by the rule above | same as D | about +34 s less 4 s (EST) |
| F | +23 g (up to +33 g): as E, larger | same as D | about +34 s less 6 s (EST) |
| G | +11 g: as D | same as D | as D |

The 46 mm height in our CAD is the RDQ case; all candidates are lower, so height is not a limit problem for them. Pack internal resistance is not stated on any page read; the 30 mohm in our sag claims is an estimate and is not confirmed for any candidate.

## Part 2: 40,000 cSt fluid
About 5 ml is needed; every bottle below is more than enough.

| Brand and seller | Volume | Price | Stock text | cSt stated? | "Silicone" stated? | Read or snippet |
|---|---|---|---|---|---|---|
| Team Associated SKU 5468, maker site https://60years.associatedelectrics.com/differential-fluid-40-000-cst/ | — on page (2 fl oz per rcMart snippet) | $10.99 | page data: in stock (instock true, stock 950); visible text also says item information "not available" | yes | no (page title "Differential Fluid 40,000 cSt") | read |
| Mumeisha MMD40K, Integy https://integy.shop/products/lube-oil-silicone-shock-diff-fluid-for-rc-cars-boats-planes-helicopters-mmd40k | — | $7.99 | "InStock" | yes | yes | read |
| Kyosho KYOSIL40000B, AMain (same shop as R12) https://www.amainhobbies.com/kyosho-silicone-differential-oil-40cc-40000cst-kyosil40000b/p1282611?v=1281128 | 40 cc | $13.75 | "Back Order Now" | yes | yes | read |
| HUDY 106540, RCJaz https://www.rcjaz.com/hudy-106540-premium-40000-cst-silicone-oil-50ml-p-90063078.html | 50 ml | $13.50 | "Add to Cart"; remark that some items are factory-ordered, 8 to 12 weeks | yes | yes | read |
| XRAY 359340, RCJaz Canada https://www.rcjaz.ca/xray-359340-premium-silicone-oil-40-000-cst-p-90027520.html | — | CAD 18.66 | no item stock text; factory-order remark, 4 to 6 weeks | yes | yes (name "Silicone Oil") | read |
| Team Losi TLR75001, HobbyEtc https://store.hobbyetc.com/parts/view/98664 | — (30 ml per Mikrotech) | $14.07 | "not currently in stock" | yes | yes | read |
| Team Losi TLR75001, Mikrotech (South Africa) https://mikrotech.co.za/product/silicone-diff-fluid-40000cs-30ml/ | 30 ml | ZAR 284.00 incl. VAT | "Out of stock" | yes | yes | read |
| Team Losi TLR75001, Horizon Hobby https://www.horizonhobby.com/product/silicone-diff-fluid-40000cs/TLR75001.html | — | — | listed as discontinued | yes | yes | read (page truncated) |

Not counted as cSt-stated: RC Bombshells https://rcbombshells.com/?p=7676 (read: Team Losi Racing silicone fluid, SKU TLR75001-2, 30 ml, $11.99, "4 in stock", in stock in page data; the page writes "40,000 wt", not cSt. The TLR75001 part is 40,000 cSt on the HobbyEtc, Mikrotech and Horizon pages above, so it is very likely the same fluid: inference); Kyosho #40000 40 cc at Absolute Hobbyz https://www.absolutehobbyz.com/kyosho-silicone-differential-oil-40000-40cc.html (read: $9.25, "In stock", page does not state cSt) and Kyosho maker shop https://rc.kyosho.com/en/sil40000b.html (read: 1,100 yen, "In Stock", cSt field empty).

Re-run if another brand is chosen: none for the analysis at nominal 40,000 cSt (same viscosity). The pages state no tolerance or temperature behaviour except Mikrotech (40,000 at 25 C), so the cold-servo margin (1.544 vs 1.5, thin) is not shown to carry over between brands; the coupon test would be the check (inference).

## Blocked or not read
RaceDayQuads and Shopify-hosted sellers rate-limit the fetch tool (429); RaceDayQuads and FlyFive33 were read with a single plain HTTP GET later. Not opened: WREKD, Superstition Hobbies, Nankin Hobby (429); GetFPV, rcdrone.top, Quad Junkie, rcMart, HobbyTown (403). No accounts, carts or forms were used.
