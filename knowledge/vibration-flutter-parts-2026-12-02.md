# FC soft mount, 9x7 carbon tube, 50k silicone fluid: sourced parts

Task T-115 / T-114 (AM-102). Date checked for every URL: 2026-12-02. Fallback layout as in knowledge/elevon-load-path-2026-12-02.md (no TEMPLATE file). The conductor picks; nothing here recommends one option. EST = scout estimate; "not found" = searched, not located; "snippet" = seen only in a search result, page not opened or blocked (403), so NOT sourced.

## 1. FC soft mount with a damping value

Target: zeta >= 0.3 or eta >= 0.6 (zeta ~ eta/2) at 20-50 Hz, room temperature. FC about 40 g isolated (EST), 30 Hz isolation.

### 1a. Sorbothane (damping SOURCED, Sorbothane Inc. data sheet 101, effective 8/17/21)
Read from the PDF text; column order in the extracted text was 50 / 30 / 70 (headers "50 ... 30 70"), cross-checked against the Knowde listings' 30 and 70 values.

| Property (Shore 00) | 30 | 50 | 70 |
|---|---|---|---|
| tan delta (= loss factor eta) at 5 Hz | 0.72 | 0.57 | 0.28 |
| at 15 Hz | 0.78 | 0.62 | 0.33 |
| at 30 Hz | 0.80 | 0.64 | 0.36 |
| at 50 Hz | 0.80 | 0.65 | 0.37 |
| zeta ~ eta/2 at 30 Hz (EST) | 0.40 | 0.32 | 0.18 |
| dynamic Young's modulus at 30 Hz, psi (10 / 15 / 20 % strain) | 76, 86, 100 | 145, 165, 195 | 266, 299, 342 |
| dynamic modulus at 50 Hz, psi | 95, 105, 119 | 175, 199, 231 | 298, 334, 382 |

Meets target: 30 durometer (eta 0.80) and 50 durometer (eta 0.64 at 30 Hz; 0.57 at 5 Hz is below 0.6). 70 does not. Data sheet note: "Reduced strength and damping up to 200 F"; operating range 50 durometer -20 to +150 F column (-29 to +72 C page text), not for outdoor use (McMaster). Room temperature is inside the range. Density 1.33-1.36 g/cm3 (data sheet).

Stiffness arithmetic (EST, scout): k needed = m (2 pi f)^2 = 0.040 kg x (2 pi 30)^2 = 1,420 N/m total. Compression k = E A / t. With 50 durometer, E about 1.14 MPa (165 psi at 30 Hz, 15 % strain), the total pad area per thickness is A/t = 1.25e-3 m, i.e. 4 mm2 of area at 3.2 mm thickness. In shear (G about E/3 EST) about 12 mm2 total. So pads are tiny (about 3 x 3 mm each, 4 of them) and the material is stiff for a 40 g load; static strain would be about 0.4 mm / 3.2 mm pad = under 15 % only if loaded per this sizing. Verify with a tap test. No per-pad load rating is published for sheet stock; not found.

| Product | Size / durometer | Price | Source status |
|---|---|---|---|
| Sorbothane Inc. 6x6 sheet stock | 6x6 in; durometer 30/40/50/60/70 (0.080 in only 40-70); 0.25/0.5/0.75/1.0 in | not listed (quote only) | sourced (page opened) |
| McMaster-Carr 1/8 in sheet | 4x4 (8514K51), 12x12 (8514K61), 24x24 in; 40/50/60/70 OO (4x4: 40, 50, 70) | price not shown in fetched text | sourced for sizes, price "not found" |
| Edmund Optics 6x12 in, 1/8 in (+-0.020) | 6x12 in | GBP 31.88 per sheet, qty 1-9 (UK site) | snippet only |
| RMRC / Amazon / RDQ stocking | not found | not found | - |

New vendor and shipping would be needed; no BOM vendor was found with Sorbothane.

### 1b. Kyosho Zeal gel (damping NOT found)
| Item | Value | Source status |
|---|---|---|
| Z8006 3 mm blue sheet | 145 x 45 mm, 3 mm, one sheet; $13.99 + $2.99 flat shipping; on back order (AMain) | sourced (page opened) |
| Flying Tech UK, Z8006 | GBP 19.90 inc VAT; page returned 403 | snippet only |
| 5 mm green Z8006B | $13.99 | snippet only |
| Loss factor / durometer / load rating | not found (no manufacturer figure located) | - |
Reputation (APM wiki cited by a UK retailer, reviews) is not a sourced damping number.

### 1c. Silicone gel FC grommets (M3 / 20x20 / 30.5x30.5), EVA, alpha-gel
| Item | Value | Source status |
|---|---|---|
| iFlight M3 damper balls, 20 pcs | US$20.92 | snippet only |
| GetFPV M2 silicone dampeners, 4 pcs | $3.99, out of stock | snippet only |
| Taica alpha gel (NP GEL / GT / GC / SN) | tan delta defined in the catalogue; no number found for any grade; distributor sheet prices GBP 165-170 per 1000-2000 mm sheet; SN-2 100x100x7 GBP 49.58 | snippet only |
| Silicone grommet loss factor, EVA loss factor | not found | - |

### Sourced vs snippet-only (item 1)
Sourced: Sorbothane tan delta and dynamic modulus (data sheet 101); Sorbothane sheet size/durometer list; Kyosho Zeal size and price. Snippet only: all gel grommet, Taica, Edmund and Flying Tech prices. Not found: any damping value for Zeal, silicone grommets, EVA; any per-pad load rating; Sorbothane price.

## 2. Carbon tube 9 x 7 mm

| Item | Value | Source status |
|---|---|---|
| RMRC carbon tubes page (28 items) | no 9x7. Nearest: 8x6 $8.50 (bulk) / $13.98 (3K matte); 10x8 $11.44 (bulk) / $14.50 (3K matte); 12x10 $12.26 (bulk) / $15.80; all 1 m. Layup stated only as "3K, matte" or "standard carbon tube"; modulus not given | sourced |
| Lindinger.at R&G wound 9/7 x 1000 mm (roll-wrapped, "3K-LW" in title) | EUR 9.20 incl. VAT + shipping (page: was 15.89); page says "No longer available"; no US shipping listed; modulus not given | sourced (page opened) |
| Lindinger pultruded 9/7 x 1000 mm (no. 9780611) | EUR 9.30, "in stock" | snippet only |
| eBay roll-wrapped 3K 9 x 7, 500 mm lengths | $7.99-17.79 per a seller category page; 1000 mm not found; the listing page returned 403 | snippet only |
| Modulus for any of the above | not found | - |

Outcome: RMRC does not stock 9x7; a 1 m 9x7 in the US was not found. Two arms of 0.5524 m need two 1 m tubes (one per tube) or one 1.1 m+ tube; 0.5 m lengths are too short.

## 3. Silicone damping fluid 50,000 cSt

| Item | Value | Source status |
|---|---|---|
| Core RC 50,000 cSt, 60 ml (Wheelspin Models, UK) | GBP 5.69 inc UK VAT; density not stated | sourced (page opened); UK vendor, shipping to US not checked |
| HobbyKing TrackStar 50,000 cSt 50 ml | price not found (page 403) | snippet only |
| HobbyKing TrackStar 30,000 cSt 50 ml | price not found | snippet only |
| Losi-branded 50,000 cSt, 30 ml tube | $10.99 (eBay) | snippet only |
| Team Associated 30,000 cSt diff fluid | eBay listing exists; price not found (403) | snippet only |
| Team Associated 5,000 / 7,000 / 15,000 cSt, 2 oz | $8.99-13.69 at various retailers; not 50k | snippet only |
| HobbyETC Core RC 525 cSt 60 ml | $6.49, not in stock (wrong viscosity) | sourced |
| RMRC and Amazon 50,000 cSt | not found | - |
| Density | not found for any 50k listing (earlier repo figure 0.974 for PSF-12500 / PMX-200) | - |

## BOM cost delta (EST; margin now $7.81)
- R08: 3 x $12.26 for 12x10 at RMRC. The two arm tubes (2 of 3) would move to 9x7. No US 9x7 price was found, so the delta is "—". Reference only: if the arms used RMRC 10x8 bulk ($11.44) instead, delta = 2 x (11.44 - 12.26) = -$1.64 (saving; 10x8 is not 9x7).
- Foreign 9x7 (Lindinger EUR 9.20 x 2 = EUR 18.40 plus shipping and fees) would add new-vendor shipping; amount "—", likely larger than the $7.81 margin (EST; not verified).
- R12 fluid: EST $15 today. Sourced 50k price is GBP 5.69 (about $7-8, EST conversion, rate not checked) plus UK shipping, or a $10.99 snippet. Delta about -$4 to -$8 if sourced from a US seller at about $11 (EST); "—" until a US listing is opened.
- FC mount: Sorbothane 50 or 30 durometer sheet price not found; Zeal $13.99 + $2.99 = $16.98 sourced but with no damping value. Adds cost, not in BOM today; a zero-cost option is none found.

## Sources opened (all 2026-12-02)
- https://www.readymaderc.com/collections/hardware/build-hardware/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes : 28-item tube list and prices.
- https://www.sorbothane.com/wp-content/uploads/101-sorbothane-material-properties.pdf : data sheet 101 (text extracted locally).
- https://www.sorbothane.com/technical-data/technical-data-sheet/ : data sheet list.
- https://www.sorbothane.com/technical-data/material-properties/ : temperature range, durometer range, qualitative damping.
- https://www.sorbothane.com/technical-data/articles/what-is-the-tan-delta-for-damping-material/ : definition only.
- https://www.sorbothane.com/sorbothane-products/standard-industrial-products/product/sheet-stock-6-x-6/ : sheet sizes and durometers.
- https://www.mcmaster.com/products/sorbothane/ : 1/8 in sheet sizes.
- https://amainhobbies.com/kyosho-zeal-3mm-vibration-absorption-gyro-receiver-mounting-gel-blue-kyoz8006-3b/p1391946 : Zeal size and price.
- https://lindinger.at/en/SUPPLIES-MISC/BUILDING-MATERIALS/Rods-Tubes-Solid-Strips-Panels/Tubes/R-G-CARBON-FIBER-TUBE-WOUND-9-7MM-X-1000MM/9749095 : 9/7 price, unavailable.
- https://wheelspinmodels.co.uk/i/core-rc-silicone-oil-50000cst-60ml-118261/ : 50k oil price.
- https://store.hobbyetc.com/parts/view/156531 : 525 cSt oil (wrong viscosity).
- Blocked (403, not cited as evidence): knowde.com Sorbothane 30/70 pages, hobbyking 50k page, ebay 155572101913 and 175405729145, flyingtech.co.uk.
- Search-result snippets only (not opened): hobbyking 50k/30k, eBay Losi 50k, Team Associated listings, Taica/RS pages, Edmund Optics, iFlight/GetFPV, Lindinger pultruded.
