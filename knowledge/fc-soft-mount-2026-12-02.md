# FC soft mount options for 490 N/m per point (30.9 g FC + carrier, 4 points, about 40 Hz)

Task T-115. Date checked for every URL: 2026-12-02. No TEMPLATE-approaches.md exists in knowledge/; same fallback layout as knowledge/pack-upsize-2026-12-02.md. The conductor picks; nothing here selects an option. "—" or "not found" = searched, not located. EST = scout arithmetic or assumption. "snippet only" = web-search summary, page NOT opened, not evidence.

## Question
Hit k_total about 1,950 N/m (490 N/m per point, 4 points), zeta about 0.3, 30-40 Hz, with a stable, buildable element. Current design: 4 Sorbothane 50 duro pads in compression, 1.13 x 1.13 x 3 mm (BOM row S1, no price found).

Check (EST): f = sqrt(1950 / 0.0309) / (2 pi) = 40.0 Hz. Zeta from loss factor: zeta about tan delta / 2 (EST, viscous-equivalent assumption).

## Sourced material data (Sorbothane Data Sheet 101, effective 8/17/21)
Extracted with pdftotext from the opened PDF; the layout was scrambled, so the row/column mapping below is my reconstruction (it matches the distributor figures in the search summary: 30 duro 76 psi at 30 Hz 10 %, 95 psi at 50 Hz 10 %; 50 duro 175 psi at 50 Hz 10 %; 70 duro 298 psi at 50 Hz 10 %). Dynamic Young's modulus, psi at 10 / 15 / 20 % strain:

| Freq | 30 duro | 50 duro | 70 duro |
|---|---|---|---|
| 5 Hz | 36 / 41 / 48 | 77 / 89 / 106 | 186 / 209 / 240 |
| 15 Hz | 57 / 64 / 75 | 113 / 129 / 154 | 186 / 258 / 295 (as extracted; 186 at 10 % looks duplicated from 5 Hz, uncertain) |
| 30 Hz | 76 / 86 / 100 | 145 / 165 / 195 | 266 / 299 / 342 |
| 50 Hz | 95 / 105 / 119 | 175 / 199 / 231 | 298 / 334 / 382 |

Tan delta (loss factor), 5 / 15 / 30 / 50 Hz: 30 duro 0.72 / 0.78 / 0.80 / 0.80; 50 duro 0.57 / 0.62 / 0.64 / 0.65; 70 duro 0.28 / 0.33 / 0.36 / 0.37. Density 83 / 84 / 85 lb/ft3 (specific gravity 1.30 / 1.36 / 1.36 as extracted). Shear modulus: not in the sheet (not found). Data stops at 50 Hz; nothing at 100-300 Hz. Sheet note: "At 50 Hz. Transmission loss increases with frequency."

EST conversion to 40 Hz (linear between 30 and 50 Hz), 1 psi = 6,895 Pa, at 15 % strain: 30 duro E about 0.66 MPa, 50 duro about 1.26 MPa, 70 duro about 2.18 MPa. EST shear modulus G = E / 3 (rubber, near-incompressible; not a vendor value): 30 duro 0.22 MPa, 50 duro 0.42 MPa, 70 duro 0.73 MPa. Vendor accuracy statement for shape-factor properties: +/-15 % (snippet only).

## Options
Element area from k = E A / t (compression) or k = G A / t (shear), 490 N/m per point. EST arithmetic throughout.

| # | Option | Sourced stiffness / loss | Element for 490 N/m (EST) | Stability evidence | Mass (4 pads) | Price | Freq data 30-300 Hz |
|---|---|---|---|---|---|---|---|
| 1 | Sorbothane 50 duro, compression (current) | E 1.14-1.37 MPa at 30-50 Hz; tan d 0.64-0.65 (zeta about 0.32 EST) | t 3 mm: A = 490 x 0.003 / 1.26e6 = 1.17 mm2 (1.08 mm square, height/width 2.8). t 0.080 in (2.03 mm stock): 0.79 mm2. For height/width <= 1 the pad would be 0.39 mm thick (k/E) | Vendor shape-factor table (snippet only): max static deflection 20 % at SF 0-1.0, 10 % at SF 1.0-1.6, 5 % at 1.6-2.0, 3 % above 2.0; guide "does not take into account any buckling" (snippet). SF of a square pad = side / (4 t) = 0.09 here, below the table's range. Vendor h/w limit: not found | about 0.02 g (EST, 1.35 g/cm3 x 3.8 mm3 x 4) | Sorbothane Inc. 6x6 sheet: quote only; 0.080 in sheet exists for 40-70 duro; Edmund Optics 6x12 x 1/8 in, 70 duro only: EUR 39.50 ex VAT (qty 1), 15 in stock | 5, 15, 30, 50 Hz only |
| 2 | Sorbothane 50 duro, shear (sheet strip between carrier and frame) | G about 0.42 MPa (EST from E / 3); tan d as row 1 | t 2.03 mm (0.080 in sheet): A = 2.4 mm2 (1.5 x 1.6 mm). t 3 mm: 3.5 mm2. t 6.35 mm (0.25 in): 7.4 mm2 (2.7 mm square) | Shear shape-factor guidance: not found. Pad width/thickness 0.75-1.3 here, so still small; loaded sideways, not a column. Vendor h/w limit: not found | about 0.03-0.1 g (EST) | quote only (see row 1) | 5-50 Hz only; shear loss data: not found |
| 3 | Sorbothane 30 duro, compression | E about 0.66 MPa at 40 Hz 15 %; tan d 0.80 (zeta about 0.40 EST, above the 0.3 target) | t 3 mm: A = 2.2 mm2 (1.5 mm square, height/width 2.0). t 6.35 mm: 4.7 mm2 (2.2 mm square, h/w 2.9) | as row 1; ArduPilot page recommends 30 duro at 15-20 % compression "for optimal damping" and warns Sorbothane may take a permanent set. 30 duro sold in 0.25 in and thicker sheets only | about 0.05 g (EST) | quote only (6x6 x 0.25 in, PN 0266025-30-10); McMaster lists 30 duro only from 3/16 in in 12x12 in sheets, price not shown on page | 5-50 Hz only |
| 4 | Sorbothane 30 duro, shear | G about 0.22 MPa (EST); tan d 0.80 | t 3 mm: A = 6.7 mm2 (2.6 mm square). t 6.35 mm (0.25 in sheet): 14.1 mm2 (3.8 mm square, or 3 x 4.7 mm strip) | as row 2 | about 0.12 g per pad at 6.35 mm, 0.5 g for 4 (EST) | quote only | 5-50 Hz only |
| 5 | Sorbothane 40 duro (compression or shear) | Not in Data Sheet 101 (30/50/70 only). 40 duro sold as 0.080 in sheet in stock sizes | — | — | — | quote only (PN 0206080-40-10); McMaster carries 40 duro | — |
| 6 | Silicone bobbin / grommet (FC "gummies"), M3 | Stiffness, durometer, loss: not found (RMRC page: "Durometer not listed", no stiffness or frequency data) | Fixed part: 6 mm OD, 4 mm centre, 5 mm tall, M3 hole. Needed stiffness 490 N/m not published; would need a bench test | ArduPilot warns grommets carry screw-path vibration; a UAVModel guide (snippet only) says over-tightening gives "zero vibration isolation" and suggests nylon washers | 0.3 g per set of 4 (RMRC page) | RMRC 12 pcs $2.19, in stock (RMRC is an existing BOM ship group) | not found |
| 7 | O-ring suspension | ArduPilot page: 1/16 in nylon O-rings, 1/2-3/4 in OD, silicone damps better than Buna-N. Stiffness: not found. Oscar Liang (snippet only): O-rings "too thin / often too hard" | — | — | — | McMaster 9311K64 (25 pcs) named by ArduPilot; price not read | not found |
| 8 | Foam in compression, Poron 4701-30 (very soft urethane) | Rogers CFD typical 34 kPa (21-55 kPa) at 25 % deflection, snippet only (stockwell.com datasheet not opened); dynamic modulus and loss factor: not found | Static secant E about 34 kPa / 0.25 = 136 kPa (EST, not dynamic): t 3 mm A = 10.8 mm2 (3.3 mm square, h/w 0.9). Dynamic modulus is normally higher than the static secant: not quantified | Foam sold 0.53-2.36 mm thick (snippet only); vendor h/w guidance: not found | below 0.1 g (EST) | not found | not found |
| 9 | VHB / foam tape | 3M 4930F design factor 12 psi (85 kPa) for dynamic stresses, snippet only, a stress allowance and not a modulus; 3M VHB TDS returned HTTP 403; modulus and loss factor: not found | — | — | — | not found | not found |
| 10 | Wire-rope isolator | Smallest catalog item found: min load 200 N (about 20 kg), 2-4 mm deflection (snippet only); ACE smallest cable 1.59 mm. No gram-scale part found | A part for 0.3 N per point: not found | Nonlinear stiffness, amplitude dependent (snippet only) | — | — | not found |
| 11 | Stock gel / foam pads per ArduPilot page | No stiffness. Pads 1-2 cm squares per corner (100-400 mm2), designed for 5-10x an autopilot's mass, so far too stiff for 30.9 g at 40 Hz unless cut small (EST) | — | Page: do not clamp so tight the pad cannot damp; gel pads may take set | — | Kyosho Zeal gel, 3M foam named, prices not read | not found |

## Findings (numbers as found)
- Compression of any 30-70 duro Sorbothane at 490 N/m per pad needs an area of 0.8-5 mm2 at 2-6 mm height, so height/width stays above 1 for every compression case computed (rows 1, 3). Reaching height/width = 1 needs t = k / E = 0.39 mm (50 duro) or 0.74 mm (30 duro, 0.49/0.66e6), thinner than the thinnest stock sheet found (0.080 in = 2.03 mm).
- Shear (rows 2, 4) gives 2-3x the area for the same t (E / 3), which is 2.4-14 mm2 depending on grade and thickness. The vendor does not publish shear modulus here; G = E / 3 is an assumption.
- Loss factor fit: 50 duro tan d 0.64-0.65 gives zeta about 0.32 (EST), near the 0.3 target; 30 duro 0.80 gives about 0.40; 70 duro 0.36-0.37 gives about 0.18.
- Vendor frequency data covers 5, 15, 30, 50 Hz only. Nothing at 100-300 Hz found for any option.
- Silicone grommets are cheap ($2.19) and from an existing vendor group but have no published stiffness; the 490 N/m fit is unknown without a bench test.
- Foam (Poron) gives the largest area per 490 N/m (EST 10.8 mm2 at 3 mm) but its dynamic modulus and loss factor were not found.
- Price: no Sorbothane price at Sorbothane Inc. or McMaster (quote only / not shown). Only price seen is Edmund Optics 70 duro 6x12 in 1/8 in at EUR 39.50 ex VAT, wrong grade. Budget margin is $4.77.

## Cost to us
| Option | Mass | Parts | Money | Complexity / time |
|---|---|---|---|---|
| 1 compression 50 duro | about 0.02 g | as current S1 | no price found | 1.1 mm pads; tall slender columns |
| 2 / 4 shear strips | 0.1-0.5 g | 4 strips plus bonding to carrier and frame | no price found | cutting 2-4 mm strips; adhesive choice (Sorbothane Data Sheet 103, not opened) |
| 3 compression 30 duro | about 0.05 g | as current | no price found | 0.25 in minimum stock thickness |
| 6 silicone bobbins | 0.3 g per 4 | 1 pack | $2.19 plus shipping (RMRC group existing) | stiffness unknown; bench test needed |
| 8 foam | below 0.1 g | 4 pads | not found | dynamic data missing |
| 10 wire rope | — | — | — | no gram-scale part found |

## Sources opened (all fetched 2026-12-02)
- https://www.sorbothane.com/wp-content/uploads/101-sorbothane-material-properties.pdf : Data Sheet 101 (30/50/70 duro dynamic E at 5-50 Hz, tan delta, density), decoded with pdftotext.
- https://www.sorbothane.com/technical-data/material-properties/ : durometer range 30-70 Shore 00, 10-30,000 Hz absorption claim, no numeric moduli.
- https://www.sorbothane.com/technical-data/technical-data-sheet/ : list of data sheet PDFs (101-107), no numbers.
- https://www.sorbothane.com/technical-data/engineering-design-guide/ : landing page, no numbers.
- https://www.sorbothane.com/sorbothane-products/standard-industrial-products/product/sheet-stock-6-x-6/ : 6x6 sheet part numbers, thicknesses 0.080 / 0.25 / 0.5 / 0.75 / 1.0 in, 30-70 duro; quote only.
- https://www.mcmaster.com/products/sorbothane/ : sheet, strip (50 duro only) and adhesive-backed listings and part numbers; no prices shown.
- https://www.edmundoptics.eu/p/6quot-x-12quot-sorbothane-sheet/13853 : 70 duro 1/8 in 6x12 in sheet, EUR 39.50.
- https://ardupilot.org/plane/docs/common-vibration-damping.html : soft mounting guidance (30 duro Sorbothane at 15-20 % compression, O-rings, foam, gel pads, mass).
- https://www.readymaderc.com/products/details/RMRC-M3-Flight-Controller-Bobbins-12PCS : silicone bobbins, $2.19 for 12, 6 mm OD, 5 mm tall, 0.3 g per 4.
- Repo: docs/reference/agent-standard/LOCAL.md, knowledge/pack-upsize-2026-12-02.md (layout), redesign/qp/A/BOM-A.csv row S1.
- Search summaries only (pages not opened, used only where marked "snippet only"): Sorbothane shape-factor deflection table (scribd and sorbothane.com pages), stockwell.com Poron 4701-30 datasheet, 3M VHB 4930F, Oscar Liang and UAVModel grommet guides, wire-rope isolator catalogs.
- Failed to open: sorbothane.com/data-sheets/material-properties (404), knowde.com distributor pages (403), getfpv.com grommet page (403), 3M VHB TDS PDF (403), racedayquads.com dampener page (429).
