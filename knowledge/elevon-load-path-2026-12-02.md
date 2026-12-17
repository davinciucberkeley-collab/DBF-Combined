# Elevon load path fixes: evidence for options (a)-(f)

Task T-114 (AM-102). Date checked for every URL: 2026-12-02. No existing knowledge/TEMPLATE file was present, so this uses the fallback layout (Question / Options with evidence table / Cost to us / Sources). The conductor picks; nothing here recommends one option. EST = estimate by the scout; "not found" = searched, not located.

## Question
Concept A elevons (61.25 x 310 mm FOAMULAR 150 XPS strip, tape skin, 2 mm PETG horn rib in a slot at y 191.5 mm, DuBro Kwik-Link on 2-56 / 1.83 mm rod, horn hole 1.0 mm) fail: foam carries horn load (440-980 kPa vs 86 kPa EST allowable), foam torsion 522 kPa, PETG bearing 40.9 vs 20 MPa, free play 1.24 vs 1 deg. Which load-path fix has credible evidence, and what does each cost?

## Findings by topic (numbers as found)

### 1. 1080 E-glass / epoxy wet layup
| Item | Value | Source |
|---|---|---|
| 1080 dry fabric thickness | 0.0025 in (0.064 mm); 1.42 / 1.41 oz/yd2; count 60 x 47 | S1 |
| Dry thickness, other vendors | 0.05 mm (Aircraft Spruce 1080-50, 1.45 oz/yd2, $8.50/yd, 50 in wide); 0.0510 +-0.013 mm, 48.5 gsm (Carolina Technical Fabrics via search snippet only, page not opened) | S2 |
| Cured ply thickness, wet layup | not found as a published number. EST 0.05-0.07 mm per ply (scout: 48.5 g/m2 / (2.54 g/cm3 x Vf 0.35-0.45) = 0.042-0.055 mm fibre+resin; vendor dry 0.05-0.064 mm brackets it). Use a coupon, not this EST. | S1, S2 |
| Laminate tensile / in-plane shear for 1080 wet layup | not found. No vendor or test for 1080 specifically. | - |
| Nearest published glass: ACP lists E-glass fibre tensile 500 ksi, "guide only, not a specification" (fibre, not laminate) | 500 ksi (3.45 GPa) fibre | S1 |
| Rail-guard sheet: forum claim only, not usable as a design value | glass/epoxy 0/90 laminate "near 63,000 psi" (434 MPa) in one RC forum post, with an implausible follow-up post | search snippet, page not opened (not cited as evidence) |

Gap: no sourced 1080 wet-layup strengths. Closest: plain-weave glass/epoxy with in-plane shear ~72 MPa and tensile ~216 MPa appeared in a TU Delft report snippet, but the file returned 404 when opened, so it is NOT verified and not used. Conclusion: need to cut and test 3 coupons (+-45 tensile per ASTM D3518 style) if option (a) is chosen, or take a conservative design shear of 20-30 MPa EST.

### 2. Bond strength
| Item | Value | Source |
|---|---|---|
| XPS own strength (DuPont Styrofoam Panel Core 40 as proxy; FOAMULAR 150 shear not in OC bulletin) | shear 40 psi (276 kPa) min, ASTM C273; shear modulus 500 psi (3.4 MPa); tensile 75 psi (517 kPa) min, ASTM D1623; compressive 40 psi min | S3 |
| FOAMULAR 150 compressive (OC ASTM C578 bulletin, column reading from PDF text, EST on column alignment) | 15 psi (104 kPa) min at yield/10% | S4 |
| Repo foam shear allowable | 86 kPa EST (foam_103.py) | repo file redesign/qp/A/mechanism/linkage_loads_check.py line 33 |
| Epoxy-to-XPS bond shear / peel | not found as a number. Because XPS fails cohesively at roughly its own shear/tensile strength (276 / 517 kPa proxy), a skin bond is expected to be foam-limited. Forum anecdote (search snippet only) says non-abraded XPS peels easily; scuff + epoxy primer coat is the common mitigation. | - |
| Flox fillet shear | not found | - |
| PETG-to-epoxy bond | not found for PETG. Master Bond lab report (snippet only) says plastics need degreasing/abrasion before lap-shear testing; metals give 18-35 MPa in patent examples, not applicable. Test 3 printed lap coupons if used. | - |

### 3. Pultruded CF rod, 3 mm (option b)
| Item | Value | Source |
|---|---|---|
| Goodwinds minimum, rods < 0.156 in (3 mm = 0.118 in applies), standard modulus | tensile 320 ksi (2.34 GPa); tensile modulus 19.5 msi (134 GPa); compressive 270 ksi (1.90 GPa); Vf 65% | S5 |
| Shear (same sheet, rods > 0.156 in only, so not strictly 3 mm) | ultimate shear 6.0 ksi (41.3 MPa) | S5 |
| Easy Composites typical pultrusion (all sections, 3 mm rod listed) | tensile 400-500 MPa lengthways, modulus 28-40 GPa (both look low vs Goodwinds), short beam shear 30-40 MPa, widthways tensile 18-30 MPa | S6 |
| Torsion strength / torsional shear modulus | not found. EST: torsional shear modulus G ~ 3-5 GPa (UD CFRP, transverse-shear-dominated); limit shear ~ 30-40 MPa from S5/S6. Scout arithmetic, EST only: T = pi d^3 tau / 16 with d 3 mm, tau 35 MPa gives about 186 N mm (0.19 N m) ultimate; torsional rigidity G J = 4 GPa x 7.95 mm4 = 31,800 N mm2 (0.032 N m2). Verify by test. | S5, S6 + scout arithmetic |

### 4. Woven CF bearing (option c)
| Item | Value | Source |
|---|---|---|
| NCAMP/NIAR MTM45-1 3K plain weave G30-500, quasi-isotropic pin bearing (PB1), 2% offset, as measured, RTD | mean 88.3 ksi (609 MPa), B-basis 80.0 ksi (551 MPa); ETW2 mean 73.9 ksi (509 MPa). Autoclave prepreg, ASTM D5961-type, with edge distance/width rules; not wet layup, not twill, not 0.5 mm. | S7 (Table 4-38, p.92) |
| 0.5 mm twill sheet (BOM T2) own bearing value | not found. Derate for a 0.5 mm part (bearing strength depends on e/D, w/D and clamp-up; 1 mm hole in 0.5 mm: t/D = 0.5, thin). Doubler bonded to a 2 mm PETG horn gives a hybrid; PETG still sees shear transfer through the bond line. | - |

### 5. DuBro hardware (options d, e)
| Item | Value | Source |
|---|---|---|
| DUB109 2-56 Spring Steel Kwik-Link (pair) | 2-56 thread, wire/rod 1.82 mm (0.072 in), nickel-plated steel, "designed to reduce slop", 1 in link guards, $2.25 (HobbyETC) | S8, S9 |
| Pin diameter, cheek-gap (slot) width | not found. No retailer or DuBro page opened gave either. Measure a unit (calipers) before final CAD. Search snippets (unopened) give DUB815 safety-lock 1-1/8 in long x 5/16 in wide. | - |
| DUB367 2-56 Swivel Ball Link set with hardware | $3.15 (HobbyETC); 2-56 self-threading shank 0.997 in; 2-56 x 1/2 in cap screw, nut, brass spacer 0.084 ID x 0.186 OD x 0.081 in; ball diameter and slop not given. Search snippets: $5.99 two-pack, $3.29 single (Nankin). | S10 |
| Ball-link slop data | not found | - |
| Brass tube for a 1 mm or 1.83 mm pin | K&S brass round tube 3/32 in OD x 12 in exists (stock numbers 8126 / "9-series"); the opened listings did not give wall or price (one page truncated, one 403). Search snippet only: Zoro 260 brass 3/32 OD x 3 ft, 0.014 in wall, $3.65 ea in 5-pack (not opened). EST by scout: 3/32 in OD x 0.014 wall gives ID 1.71 mm, too small for the 1.83 mm rod; 1/8 in OD x 0.014 gives ID about 2.46 mm. For the 1.0 mm horn pin the usable tube is 1/16 in OD (ID about 0.88 mm with 0.014 wall), also EST. | S11 (partial) |

### 6. Hole clearance from printing / drilling (option f)
| Item | Value | Source |
|---|---|---|
| FDM PETG sliding-fit clearance | 0.2-0.3 mm per side (0.4-0.6 mm diametral); press fit 0.05-0.15 mm per side; printed holes "tend to print slightly undersized", no number given; article says nothing on drilling or reaming | S12 |
| Drilled / reamed hole in printed or CF part, achieved clearance | not found as a sourced number. Scout EST: a pin-matched drill (e.g. #53 = 0.0595 in for 1.5 mm, or 1.0 mm drill for a 1.0 mm pin) cuts 0.02-0.05 mm over pin diameter in rigid material; the current 0.1 mm diametral is therefore likely the printed-hole value. Verify by drilling 3 test holes. | scout EST |

## Options with evidence table
| Option | Evidence found | Counter / gaps | Targets which failure |
|---|---|---|---|
| (a) glass skin closed cell + horn rib bonded to skins, flox fillets | Fabric thickness known (0.05-0.064 mm dry); foam shear/tensile known (S3); BOM already holds 1080 and 635 epoxy | No sourced 1080 wet-layup strengths, no flox or XPS-epoxy bond number; bond will be foam-limited (276 kPa proxy) unless the horn rib is bonded to skins not foam | foam load path, foam torsion (closed cell, Bredt) |
| (b) 3 mm CF torque rod on hinge line | Tensile 2.34 GPa and modulus 134 GPa for rods under 0.156 in (S5); 41 MPa shear is listed for larger rods only | No torsion data; rod must be bonded into foam, bond limited by foam; Goodwinds/EC shear low (30-41 MPa) | foam torsion; also stiffens horn load path if horn is bonded to rod |
| (c) 0.5 mm twill doublers | QI woven bearing 551-609 MPa (autoclave, S7) | Wet-layup 0.5 mm sheet not tested; PETG may still be the weak link at the bonded joint | PETG bearing 40.9 vs 20 MPa |
| (d) brass bushing | Tube stock exists (K&S) | Sizes in EST column only; wall too thin to cut under 1 mm hole drilling, bond to PETG not found | bearing, free play |
| (e) 2-56 ball link | DUB367 $3.15; DUB109 spring steel link $2.25 | Pin / slot dimensions not found; slop not published | free play |
| (f) drilled / reamed hole | Printed clearance 0.2-0.3 mm per side (S12) | Drill clearance not sourced | free play (clearance part only) |

## Cost to us
| Option | Mass | Parts | Money | Complexity / time | Source |
|---|---|---|---|---|---|
| (a) | 2 elevons x 61.25 x 310 mm x 2 faces x ~0.1 kg/m2 per ply (1.42 oz/yd2 = 48.1 g/m2 dry + resin, EST x2) ~ 2-4 g EST per elevon per ply | 0 new (BOM T3 / T4) | $0 new | wet layup + vacuum or tape, cure; needs jig; coupon tests | scout EST |
| (b) | 3 mm rod density about 1.5 g/cm3 (S5), 310 mm = 3.2 g per elevon, 6.4 g for two | 0 new (BOM R14 offcut) | $0 | slot or groove in foam, bond with epoxy | S5 + EST |
| (c) | 0.5 mm CF, doubler 10 x 10 mm both faces ~ 0.15 g EST | 0 new (T2 offcut) | $0 | cut + bond | EST |
| (d) | < 0.1 g EST | 1 or 2 per horn | K&S tube from $3.65 (one unopened snippet) to $27 | cut, bond | S11 partial |
| (e) | ~1-2 g per link | 2 links + hardware | $3.15 each (S10), $2.25 pair (S9) | needs 2-56 thread on rod (already) | S9, S10 |
| (f) | 0 | 0 | $0 | drill-bit set | - |

## Sources opened (all fetched 2026-12-02)
- S1 https://acpcomposites.com/shop/fabrics/woven-composite-fabrics/1-4-oz-fiberglass-fabric-style-108-1080 : 1080 thickness 0.0025 in, 1.42 oz/yd2, 60 x 47, E-glass fibre tensile 500 ksi (fibre only).
- S2 https://www.aircraftspruce.com/catalog/pnpages/1080-50.php : 1080-50 0.05 mm thick, 1.45 oz/yd2, $8.50/yd, no laminate strength.
- S3 https://www.pp.dupont.com/products/styrofoam-brand-panel-core-40.html : XPS shear 40 psi, shear modulus 500 psi, tensile 75 psi, compressive 40 psi (proxy for FOAMULAR 150).
- S4 https://dcpd6wotaa0mb.cloudfront.net/mdms/dms/EIS/10015702/10015702-ASTM-C578-Types-and-Physical-Properties-for-FOAMULAR-Tech.-Bulletin.pdf?v=1786369982000 (via https://www.owenscorning.com/dms/10015702) : FOAMULAR ASTM C578 types, compressive min psi; no shear/bond.
- S5 https://www.aircraftspruce.com/catalog/pdf/Goodwinds%20RodsTubes%20Specs.pdf : Goodwinds carbon rod, tube and glass-rod minimum properties.
- S6 https://media.easycomposites.eu/datasheets/EC-TDS-Carbon-Fibre-Pultrusions.pdf : typical pultrusion tensile, shear, flexural, compressive values.
- S7 https://www.wichita.edu/industry_and_defense/NIAR/Research/cytec-mtm45-1/3K-PW-G30-500-Fabric-3.pdf : NCAMP report, PB1 pin bearing statistics (Table 4-38).
- S8 https://motionrc.com/products/du-bro-2-56-spring-steel-kwik-links-2-pack-dub109 : DUB109 2-56 spring steel Kwik-Link, 1.82 mm rod (price shown as "$169" is cents, ignored).
- S9 https://store.hobbyetc.com/parts/view/18132 : DUB109 $2.25, 0.072 in wire.
- S10 https://store.hobbyetc.com/parts/view/18467 : DUB367 swivel ball link $3.15, contents, spacer size.
- S11 https://www.doitbest.com/product/277037/k-s-brass-3-32-in-o-d-x-1-ft-round-tube-stock-277037/ : K&S brass 3/32 in OD x 1 ft round tube exists (no wall or price in opened text).
- S12 https://www.sovol3d.com/blogs/news/fdm-3d-printing-tolerances-clearances-how-to-design-parts-that-fit : FDM clearances per side by fit type and material.
- Repo: redesign/qp/A/mechanism/linkage_loads_check.py (foam shear 86 kPa EST at line 33).
- Failed to open: motionrc DUB122 and DUB181 pages (404), acehardware brass tube (403), zoro (403), TU Delft report (404), store.acpcomposites.com (redirected, replaced by S1). Statements marked "snippet only" above come from web-search summaries, not opened pages, and are not evidence.
