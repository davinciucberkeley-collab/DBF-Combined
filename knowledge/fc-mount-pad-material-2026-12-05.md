# FC mount pad material (T-133 phase 2): replacement for the Sorbothane 30 pads

Task T-133 scout, 2026-12-05. Research only: no option is picked (the conductor decides). Layout follows knowledge/fc-soft-mount-2026-12-02.md, because knowledge/TEMPLATE-approaches.md does not exist in this repo (checked 2026-12-05). A materials-sourcing question does not fit the approaches template anyway. "—" = searched, not located. EST = scout arithmetic or assumption. "snippet only" = search summary, page NOT opened, not evidence. "Opened" = fetched in this run on 2026-12-05.

## Question
Pads: four 4.0 x 4.0 x 6.35 mm, inclined 35.26 deg, BOM line S1 (`redesign/qp/A/BOM-A.csv`, Sorbothane 30, $14.98, eBay, unverified). T-133 K6 needs:
- E_dyn about 0.41 MPa at 30-100 Hz, room temperature (Shore 10A, per the T-133 brief; Gent relation, EST). Fallback: Shore 20A, E about 0.73 MPa (EST), cut to 3.0 mm square at 6.35 mm.
- tan delta 0.30-0.40 (zeta 0.15-0.20) at 30-100 Hz and 20 C. Below 0.20 or above 0.60 fails.
- Sheet 6.35 mm or 6 mm; about 2 cm2 needed.
- Delivered cost (price + shipping + 10.25 % tax) at most $17.33 (brief). See the budget section: this cap does not match the BOM arithmetic.

Source of the targets: `redesign/qp/A/mechanism/out/T133_screen.md` sections 3, 4, 1b.5.

## Bottom line (plain)
- No purchasable product with a documented tan delta in 0.30-0.40 AND a Shore 10A/20A stiffness AND a 6 mm sheet was found.
- The only vendor-documented tan delta inside the band is Sorbothane 70 durometer (0.36-0.37 at 30-50 Hz, repo data sheet record). It is about 5x too stiff (EST), and cut to match the stiffness it would be 1.7 mm square, below the 2.5 mm practical limit. It fails.
- Silicone (the usual "soft, low loss" choice) is documented only in vendor claims at tan delta about 0.07-0.28 with no frequency or temperature stated. Mid-range silicone (about 0.15) is below the band. Vendor silicone "damping grade" (ELASTOSIL R 752, 0.23-0.28) is close to the lower edge but not in the band, and no Shore 10A/20A sheet at 6 mm was found from it.
- Butyl / NR-IIR is the only family with an opened source giving tan delta above 0.3 near room temperature, at 10 Hz. Its window ends at about 20 C. No Shore 10A/20A butyl sheet or price was found.
- Recommendation for the conductor (not a pick): the material gate cannot be closed from datasheets. Either (a) order a few candidate sheets for a bench loss-factor test before committing (see the bench section), or (b) reopen the structural options in T-133 1b.5 if no candidate reaches the band.

## Candidates

| # | Product (vendor, part no.) | URL, date checked | Thickness | Shore | Modulus (measured or derived) | tan delta (freq, temp, source) | Temp sensitivity 5-40 C | Price / delivered | Unknown |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Sorbothane 30 (current S1; eBay 4 x 4 in listing, ID 115047919336) | Listing snippet 2026-12-02 (repo, `BOM-A.csv` S1); eBay page HTTP 403 to script | 1/4 in (6.35 mm) | Sorbothane scale "30 duro", which is Shore 00 scale per sorbothane.com material-properties page (repo `knowledge/fc-soft-mount-2026-12-02.md`, opened 2026-12-02) | E 0.66 MPa at 40 Hz, 15 % strain (EST, from Data Sheet 101 values, repo) | 0.80 at 30 Hz (Data Sheet 101 as read 2026-12-02, repo file; 50 Hz data sheet; 20 C not stated) | — | $14.98 + $8.95 ship; delivered in BOM = $25.47 | Fails: tan 0.80 is above 0.60. Replacing it is the reason for T-133 |
| 2 | Sorbothane 50 durometer sheet (Sorbothane Inc. 6 x 6 in sheet stock, 0.25 in; part number not found for 50 duro: repo lists 30 duro 0266025-30-10 and 40 duro 0206080-40-10 only) | sorbothane.com sheet-stock page, repo file 2026-12-02 (quote only) | 0.25 in | Shore 00 scale (as #1) | E 1.26 MPa at 40 Hz (EST, repo) | 0.64 at 30 Hz, 0.65 at 50 Hz (Data Sheet 101, repo) | — | quote only; no price | Fails: tan above 0.60 and E about 3x the target |
| 3 | Sorbothane 70 durometer (Sorbothane sheet, 0.25 in; 70-duro sheet listed in 1/8 in form by Edmund Optics, repo) | repo file 2026-12-02; not re-opened in this run | 0.25 in (stock) | Shore 00 scale (as #1) | E 2.18 MPa at 40 Hz, 15 % (EST, repo). Area for 0.41 MPa at 6.35 mm: 16 mm2 x 0.41/2.18 = 3.0 mm2, i.e. 1.73 mm square (EST) | 0.36 at 30 Hz, 0.37 at 50 Hz (Data Sheet 101, repo). Only vendor value inside 0.30-0.40 found in this search | — | quote only for 0.25 in; Edmund Optics 6 x 12 in 1/8 in, EUR 39.50 ex VAT (repo, 2026-12-02), wrong thickness | Fails on size: 1.73 mm square is below the 2.5 mm cut limit, and height/width 3.7 makes it a slender column. Stiffness 5x too high. Price for 6.35 mm small piece not found |
| 4 | ELASTOSIL R 752 (Wacker, silicone damping grade) | https://www.wacker.com/cms/en-us/products/insights/vibration-dampers.html, opened 2026-12-05 (the /cms/en-us/insights/ URL returned 404) | — | "all hardness levels", no number | — | "loss factor of between 0.23 and 0.28" (vendor, no frequency, temperature or hardness stated) | "loss factor only changes slightly within −50 to +200 °C" (vendor, no number) | — (sold to industrial customers; price and minimum not found) | Fails the 0.30 floor on the vendor number. No Shore 10A/20A 6 mm sheet, price or availability found |
| 5 | Silicone, mid-range hardness (generic, Wacker page) | same URL, opened 2026-12-05 | — | not stated | — | "about 0.15" (vendor claim, no frequency or temperature) | — | — | Below the band. Highly elastic grades about 0.07 (vendor) |
| 6 | Zoro Select silicone rubber sheet, no adhesive, 40A, 1/4 in x 6 in x 6 in (item G2416296, slug RS-S40-222) | Search snippet 2026-12-05; zoro.com page HTTP 403 to script, not opened | 1/4 in | 40A (stiffer than the 20A grade; E not stated, EST: above 0.73 MPa) | — | — (no loss factor listed in snippet) | — | $15.39 each (snippet). Delivered if added to the existing Zoro group (T1/T11, $5.99 ship counted once in `bom_a.py`): $15.39 x 1.1025 = $16.97 (EST, shipping shared) | Fails on stiffness (40A) and on the missing loss factor. Shown because it is the only 1/4 in 6 x 6 in silicone found under the cost cap |
| 7 | Zoro Select silicone sheet, 20A, 1/4 in x 12 in x 12 in (slug RS-S20-35) | Search snippet 2026-12-05; zoro.com page HTTP 403, not opened | 1/4 in (per snippet) | 20A | derived target 0.73 MPa, not measured | — | — | $110.99 (snippet); x 1.1025 = $122.36 delivered | Fails cost (7x the cap) and size (12 x 12 in against 2 cm2 needed) |
| 8 | Zoro Select silicone sheet, 20A, 1/8 in x 24 x 12 in (slug RS-S20-38) | URL in search results 2026-12-05; not opened | 1/8 in (3.2 mm) | 20A | — | — | — | $76.39 (snippet) | Fails cost, and thickness is 3.2 mm not 6.35 mm |
| 9 | McMaster-Carr silicone sheets, 10A | https://www.mcmaster.com/products/silicone-sheets/ opened 2026-12-05 (filter panel only, no listings shown); search snippet for 10A | 0.010 in (10A, snippet); 1/32 in (30A, snippet) | 10A and 30A | — | — | — | — | Fails: no 10A listing at 1/4 in or 6 mm found |
| 10 | Smooth-On Ecoflex 00-20 (castable silicone, Shore 00-20) | Search snippet 2026-12-05 (smooth-on.com compare pages, not opened); specialchem listing (snippet) | cast, any | Shore 00-20 (Smooth-On) | 100 % modulus 8 psi = 0.055 MPa (derived, 1 psi = 6,895 Pa; vendor snippet). E_small not published | — (no tan delta in the vendor tables seen) | — | — (no price found; one distributor page only) | Stiffness: 100 % modulus 0.055 MPa is well below the 0.41 MPa target (the small-strain E is higher, not stated). Needs a mould and cast-part cure time |
| 11 | 3M / E-A-R ISODAMP C-1000 series (elastomers; grommets, washers, molded parts) | https://www.digikey.gr/en/product-highlight/a/aearo/isodamp-c-1000-series-elastomers opened 2026-12-05 | molded parts only; no sheet thickness on page | Type A 54 (C-1002), 63 (C-1105), 71 (C-1100) | — | "a loss factor of up to 1.0" (no frequency, temperature) | — | — | Fails: Type A 54-71 is far too stiff; no sheet form; no frequency data. Datasheet links listed (3M material summary sheet, not opened) |
| 12 | Rogers PORON 4701-30 (very soft polyurethane foam) | Search snippet 2026-12-05; stockwell.com TDS PDF opened, but encrypted (unreadable) | 0.53-2.36 mm per snippet (not confirmed) | not confirmed | Static CFD 34 kPa at 25 % (snippet, Rogers, from knowledge/fc-soft-mount-2026-12-02.md) | None mechanical. Rogers "dissipation factor 0.05 (ASTM D150, electrical, 22 C)" is an electrical value, not a mechanical loss factor: NOT usable | — | — | Fails: no mechanical tan delta or dynamic modulus published |
| 13 | Butyl / NR-IIR (rubber compound, not a named product) | https://pmc.ncbi.nlm.nih.gov/articles/PMC10975628 (ACS Omega 2024, 9(12) 13897-13905), opened 2026-12-05 | — | not given | — | Neat IIR: "tan δ > 0.3 from about −57 to 20 °C" at 10 Hz, 0.3 % strain (DMA). Room-temperature value for neat IIR not given numerically; 30-100 Hz not measured | window ends at 20 C at 10 Hz; higher frequency shifts the peak to higher T (not measured here) | — | Borderline at the top end of the window; no product sheet, hardness or price found |

## Budget arithmetic (show the work)
Repo facts used: `redesign/qp/A/bom_a.py`: TAX 0.1025 on goods only; SHIP per distinct ship group, counted once (`ship()` sums the set of groups); `eBay` = $8.95 (S1 is the only eBay line). BOM margin $2.35 (`BOM-A.csv`/T-133 brief; BOM total $1,997.65).

1. S1 as the BOM counts it now:
   - goods + tax: 14.98 x 1.1025 = 16.52
   - eBay shipping (own group): 8.95
   - delivered: 25.47 (EST: tax and shipping per `bom_a.py`)
2. Allowed new delivered cost to keep the $2,000 cap = 25.47 + 2.35 = 27.82.
3. New line cost = 1.1025 x P + shipping (if the new vendor's group is new) or + 0 (if it joins an existing group, e.g. Zoro, Amazon, RMRC, RDQ, Wiremasters, Local: that group's shipping is already in the BOM and counted once, see `bom_a.py` `ship()`).
   - New group with $8.95 ship: P <= (27.82 - 8.95) / 1.1025 = 17.12
   - New group with $0 ship: P <= 27.82 / 1.1025 = 25.23
   - Existing group (shipping shared): P <= 25.23
4. The brief's rule: "$17.33 = 14.98 + 2.35". That number treats S1 as a pre-tax, pre-shipping line. Read literally as "delivered = price + shipping + tax <= $17.33":
   - shipping $0: P <= 17.33 / 1.1025 = 15.72
   - shipping $8.95: P <= (17.33 - 8.95) / 1.1025 = 7.60
   - The two rules differ by about $10 of price. **The conductor must pick the rule.** The arithmetic above is EST.
5. Order 1 shipping (`redesign/qp/A/ORDER-1.csv`, row "Shipping EST"): groups ['Amazon', 'Local', 'RDQ', 'RMRC', 'Wiremasters'] total $21.42 (RDQ $10.71, Wiremasters $10.71, others $0 in `bom_a.py`). eBay is NOT in Order 1. So S1 currently sits outside Order 1, and the $8.95 is added separately to the BOM total. Shared shipping is possible only if S1 joins an Order 1 vendor (Amazon, RMRC, RDQ, Wiremasters, Local). No 10A/20A sheet was found at those vendors (Amazon search returned none; RMRC not searched for silicone sheet).
6. Candidate cost check: #6 Zoro 40A 6 x 6 in $15.39 x 1.1025 = $16.97 (fits the brief rule only if shipping is $0, and it is stiffness-wrong). #7 and #8 cost $84-$122: over any rule.

## Family brackets (typical tan delta, for candidates without a datasheet value; ESTIMATES unless a source is cited)
| Family | Value found | Source | Status |
|---|---|---|---|
| Silicone, mid-range hardness | about 0.15 | Wacker page, opened 2026-12-05 (vendor, no frequency or temperature) | Vendor claim |
| Silicone, highly elastic | about 0.07 | Wacker page, opened 2026-12-05 | Vendor claim |
| Silicone damping grade ELASTOSIL R 752 | 0.23-0.28 | Wacker page, opened 2026-12-05 | Vendor claim |
| Silicone (Sylgard 527 gel, Sylgard 184) | numeric tan delta not read | PMC2840407 and OSTI 1365535 found in search; OSTI PDF unreadable (compressed), PMC2840407 not opened | — |
| Soft silicone dental lining (Silastic MDX 4-4210 with silica, Shore A not stated) | damping factor reported, no number | J-STAGE Dental Mater J 29(4) 2010 pp 454-460, opened 2026-12-05 (1 Hz, 0-60 C, 0.27 % strain) | Qualitative only |
| Sorbothane 30 / 50 / 70 | 30 / 50 / 70 duro: 0.80 / 0.64 / 0.36 at 30 Hz; 0.80 / 0.65 / 0.37 at 50 Hz (repo record of Data Sheet 101, 20 C not stated) | Data Sheet 101, read 2026-12-02 (repo `knowledge/fc-soft-mount-2026-12-02.md`); not re-opened 2026-12-05 (PDF binary) | Vendor, prior run |
| Butyl / IIR (neat) | > 0.3 from −57 to 20 C at 10 Hz | ACS Omega 2024 (PMC10975628), opened 2026-12-05 | Measured in paper, 10 Hz |
| Butyl blend, NR/IIR | > 0.1 at room temperature, 0.2-5 Hz | ACS Omega 2024 (same) | Measured in paper |
| ISODAMP C-1000 (3M / E-A-R) | up to 1.0 | DigiKey product highlight, opened 2026-12-05 | Vendor, no frequency or temperature |
| PORON foam | electrical dissipation factor 0.04-0.05 | Rogers datasheet search snippet 2026-12-05 (not opened) | NOT mechanical; not usable |
| EPDM / neoprene (CR) | no room-temperature 1 Hz number found | Search snippets, DTIC ADA183520 and NAVSWC TR 90-450 (not opened) | — |

Plain conclusion: silicone and EPDM/CR families sit at roughly 0.07-0.28 per the sources found, which is below the band; butyl/IIR is above 0.3 near 10 Hz up to 20 C; Sorbothane 70 is in the band but far too stiff. The band 0.30-0.40 at 30-100 Hz and 20 C is not documented for any 10A/20A purchasable part found.

## Bench test (what would close the gate)
- Standard: ASTM E756 (loss factor and modulus of damping materials by cantilever beam). Opened 2026-12-05 at https://store.astm.org/e0756-05r23.html: "Accurate over a frequency range of 50 Hz to 5000 Hz" and "rubbers" included; active; price $84.00. Our 30-100 Hz window is at the bottom edge (30-50 Hz outside the stated accuracy). It needs a rigid base beam and a cantilever specimen of the sheet, and a bond. Adds a part and a test step.
- Cheaper alternative (EST, not a standard): free-decay tap test of the drawn FC on its real carrier, with the four candidate pads in place (4.0 x 4.0 x 6.35 mm, inclined 35.26 deg). Record the translational mode (target 31-34 Hz, T-133 K6) and the log decrement delta of its decay. Then zeta = delta / sqrt(4 pi^2 + delta^2) and tan delta about 2 zeta (small-damping approximation, EST). Pass: zeta 0.15-0.20 at 31-34 Hz. Repeat at 5 C and 40 C for temperature sensitivity.
- Equipment: an accelerometer or a displacement sensor and a DAQ. Not checked against `BOM-A.csv`. AM-030 says no new test equipment: the conductor should confirm what the team already has.
- Sample count: one carrier with four pads per candidate sheet, which is about 2 cm2 of material per candidate.
- Pass / fail: zeta 0.15-0.20 at the measured frequency (T-133 s4). zeta below 0.10 or above 0.30 fails the sweep or GM (T133_screen s3).

## Knock-on checks (T-133 phase 2, unchanged from T133_screen s4)
- Creep / sag: a softer pad sags 1.6x more than Sorbothane at the same section (k x0.64, T133_screen s4). A 3.0 mm square Shore 20A pad at 6.35 mm has height/width 2.1 (EST) and is more prone to creep at 31 g plus landing load.
- Mass: about -0.1 g (T133_screen s4, EST). Cost: as above.

## Blocked / not found
- knowledge/TEMPLATE-approaches.md: not present (fallback layout, as in knowledge/fc-soft-mount-2026-12-02.md).
- Zoro product pages (403), eBay listing page (403, repo says so too), Sorbothane 101 PDF (binary, unreadable), Rogers PORON PDF (encrypted), OSTI Sylgard 184 PDF (compressed, unreadable), 3M VHB (not in scope here).
- Not found: any 10A or 20A silicone, polyurethane, butyl, EPDM or CR sheet at 6 mm with a price, from any US vendor, with a documented tan delta in 0.30-0.40 at 30-100 Hz.
- Not found: a documented loss factor vs frequency for any candidate (no vendor gave a frequency sweep).

## Sources opened in this run (2026-12-05)
- https://www.wacker.com/cms/en-us/products/insights/vibration-dampers.html : silicone loss-factor claims (0.15, 0.07, R 752 0.23-0.28); no hardness or frequency.
- https://www.digikey.gr/en/product-highlight/a/aearo/isodamp-c-1000-series-elastomers : C-1000 Type A 54/63/71, loss factor up to 1.0, no frequency.
- https://pmc.ncbi.nlm.nih.gov/articles/PMC10975628 : ACS Omega 2024 NR/IIR composites; neat IIR tan delta > 0.3 from −57 to 20 C at 10 Hz; NR/IIR > 0.1 at RT.
- https://store.astm.org/e0756-05r23.html : ASTM E756 scope (50-5000 Hz accuracy), active, $84.00.
- https://www.jstage.jst.go.jp/article/dmj/29/4/29_2009-126/_article/-char/en : soft silicone lining, damping factor at 1 Hz, 0-60 C, no numbers.
- https://www.mcmaster.com/products/silicone-sheets/ : filter panel only; no listings shown.
- https://www.osti.gov/servlets/purl/1365535 : PDF compressed, unreadable (Sylgard 184, Sandia/LANL report).
- https://www.sorbothane.com/wp-content/uploads/101-sorbothane-material-properties.pdf : PDF binary, unreadable this run (values taken from repo knowledge file, opened 2026-12-02).
- https://www.stockwell.com/data-sheets/TDS%20Poron%204701-30%20Supported%20Very%20Soft.pdf : PDF encrypted, unreadable.
- Repo files read: `redesign/qp/A/mechanism/out/T133_screen.md` (sections 0-4, 1b.5), `redesign/qp/A/BOM-A.csv` (row S1 and ship groups), `redesign/qp/A/bom_a.py` (TAX, SHIP, ship(), margin), `redesign/qp/A/ORDER-1.csv` (shipping total 21.42), `knowledge/fc-soft-mount-2026-12-02.md` (Sorbothane data-sheet record, durometer scale note, Poron and silicone-grommet notes), `docs/reference/agent-standard/LOCAL.md`.

## Sources from search snippets only (NOT opened; not evidence for any value above)
- Zoro silicone sheet 40A 1/4 x 6 x 6 in, $15.39 (zoro.com, item G2416296); 20A 1/4 x 12 x 12 in, about $110.99; 20A 1/8 x 24 x 12 in, $76.39 (zoro.com, RS-S20-38); 30A 1/4 in, $205.99. Used only to show price range; re-read before any order.
- Smooth-On comparison pages (100 % modulus 8 psi for Ecoflex 00-20): snippet text, but the Smooth-On technical data bullet is seen in the search summary, not on an opened page.
- PMC2840407 (Sylgard 527 G', G'' figures), OSTI 1365535 PDF (unreadable), DTIC ADA183520 (EPDM), DTIC ADA248757 (NAVSWC neoprene-NR DMA), Rogers PORON datasheet search summary (electrical dissipation factor 0.04-0.05).
