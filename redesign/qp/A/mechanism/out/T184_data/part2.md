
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
