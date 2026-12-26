# T-338: purchasing documents brought in line with D-291 (2026-12-24)

## Changed
- `redesign/qp/A/MANUFACTURING-STRATEGY.md`: intro and sections (a) to (i) rewritten to today's script output.
- `redesign/site/sync_bom_a.py`: reads `ORDER-TP1.csv` and `ORDER-1.csv`; shows both totals; Order column and filter "First order (TP-1)" / "Main order (held)"; a split line counts as first order; old servo note and `SERVOS` removed; Dollar Tree and US Composites spelled out.
- `redesign/site/app.html` was NOT rebuilt (another session is editing it). The script writes it, so it was run on a copy in the scratch folder. The hash of the real file is unchanged.

## Checks
- `python -I redesign/qp/A/bom_a.py`: total 1,995.12, margin 4.88, 78 lines.
- `python -I redesign/qp/A/order_lists_a.py`: first order 511.18, main order 1,175.23.
- `python -I tools/check_mfg_strategy.py`: PASS, 78 BOM lines, goods $1458.66, 14 scenarios, exit 0.
- `sync_bom_a.py` on the copy, run twice: exit 0 both times; "BOM tab: 78 lines, total $1,995.12, margin $4.88, first order $511.18, main order $1,175.23". Rows: 24 first order, 53 main, 1 in neither (G04, $0 offcut). The filter was not tried in a browser.

## Open points
- `ORDER-1.csv` includes lines the BOM judgements say to buy later (after 29 Jan, after CG known, after TP-15, V08 only if needed). Stated in section (h); the team should decide whether the 22 Jan order leaves them out.
- W03 restock: the BOM note says December 2026, `ORDER-TP1.csv` says January 2027.
- `tools/refresh.py` line 204 does not list `ORDER-TP1.csv` as an input of the `bom` step (not edited).

## Text now wrong elsewhere (not edited)
New figures: total $1,995.12, margin $4.88, 78 lines, spend $1,691.40, reserve $303.72, first order $511.18, main order $1,175.23 (held).

| File:line | Old | New |
|---|---|---|
| README.md:18 | BOM $1,991.90, spend $1,644.93, reserve $346.97, margin $8.10 (check the rest of the paragraph for line counts) | new figures |
| README.md:27 | Order 1 ($937.70 EST) on hold | first order $511.18, main order $1,175.23 held until TP-1 |
| README.md:154 | BOM $1,991.90, margin $8.10 | $1,995.12, $4.88 |
| README.md:164 | Order 1 ($937.70 EST) | as line 27 |
| redesign/README.md:5 | BOM $1,991.90, margin $8.10 | $1,995.12, $4.88 |
| redesign/qp/A/REQUIREMENTS-A.md:10 | BOM $1,991.90, margin $8.10 | $1,995.12, $4.88 |
| CLAUDE.md status paragraph | $1,991.90, $8.10, 57 lines, 17 unverified, Order 1 $937.70 | new figures, 25 unverified |
| TEST-PLAN-O4B.md:51 | IR thermometer (G02) | G08 |
| TEST-PLAN-O4B.md:85 | which foams are bought is decision D3 (open) | blocks cut from the R01 foam; TP-3 decides; no T7 / T8 |
| TEST-PLAN-O4B.md:135, 275 | Dial gauge: borrow | nothing may be borrowed (AM-458 D3); keep laser pointer / scaled photo |
| TEST-PLAN-O4B.md:170 | G02 scale + caliper; 1 kg mass weighed on G02 | G02 cell, G07 scale, G06 caliper |
| TEST-PLAN-O4B.md:183 | or a borrowed force frame | lever rig only |
| TEST-PLAN-O4B.md:245 | the G02 0.1 g scale | G07 pocket scale (0.01 g) |
| cad/a_build_steps.py:71 | Calipers, 0.1 g scale (BOM G02) | calipers G06, scale G07 |
| cad/a_build_steps.py:80 | tape films "—", BOM R05 | hinge tape is R17; skin tape "—" |
| cad/a_build_steps.py:117 | dowel (no BOM line yet) | C07 |
| cad/a_build_steps.py:160 | epoxy (BOM R05, bought locally) | R18 or T4 (builder of the step to confirm which) |
| cad/a_build_steps.py:578 | EVA/PE foam (BOM T7), also the step text for GER-002 | foam block cut from the R01 sheet, TP-3 decides |
| cad/a_build_steps.py:767 | servo and airspeed extensions (no BOM line yet) | W13 (servo leads); airspeed lead W14, to be confirmed |
| cad/parts_links_a.py:46 | GER-002 from T7 or T8 | R01 |
| make_build_guide_a.py:154 | BOM G02 lists scale, caliper, IR thermometer, load cell | G02 load cell, G06 caliper, G07 scale, G08 IR thermometer |
| make_build_guide_a.py:254, 405 | BOM R05 epoxy | R18 |
| BUILD-GUIDE-A.md:40, 96, 142, 156, 900, 1021, 1329, 1827, 1833, 2431-2433, 2799 | generated copies of the above; :1329 shows R15 Carbonwebshop | rebuild after the sources are fixed; R15 is eBay |

## T-343 (builder, 2026-12-24): documents brought in line with the 80-line parts list

### Changed
- `redesign/qp/A/MANUFACTURING-STRATEGY.md`: sections (a) to (i) updated to today's script output; removed lines taken out; new section "If the total goes over $2,000 on the order day".
- `redesign/qp/A/REQUIREMENTS-A.md` row A-U1: total, margin, total without V08, first order.
- `redesign/qp/A/mfg_strategy_build.py`: labels "Order 1" / "Order 1b" now read "Main order" (file ORDER-1.csv, held); the value "later" is kept. Code logic unchanged. `out/mfg_strategy.json` rebuilt.
- `redesign/site/sync_bom_a.py`: not changed (it did not stop).

### Checks
- `bom_a.py`: total 1,996.79, margin 3.21, 80 lines. `order_lists_a.py`: first order 525.76, main order 1,166.74.
- `check_mfg_strategy.py`: PASS, 80 BOM lines, goods $1454.48, 14 scenarios.
- `sync_bom_a.py` on a scratch copy of app.html, run twice: exit 0 both times. The real app.html hash is the same before and after.
- `A/flight/*.md` and the other `A/*.md`: no remaining text names a removed line as still bought, or an old total.

### Lines still old (not edited)
| File:line | Old |
|---|---|
| README.md:18, :19, :154 | BOM $1,991.90 and margin $8.10; $2,104.91 at +30 % (now $2,117.97) |
| README.md:27, :164 | Order 1 $937.70 |
| redesign/README.md:5 | BOM $1,991.90 and margin $8.10 |
| CLAUDE.md:42-43 | $1,991.90, $8.10, 57 lines, 17 unverified, Order 1 $937.70 |

New figures: total $1,996.79, margin $3.21, 80 lines (31 unverified), first order $525.76, main order $1,166.74 held.

### Open points
- G05 anemometer is wanted before 15 Jan but is in the main order (22 Jan).
- V04 swap to the RMRC M10Q-5883 costs $5.77 more with tax, above the $3.21 margin. The NewBeeDrone swap (+$0.25) fits.
- Releasing the third servo reverses AM-458 D14, so it needs Dillon's OK.

## T-343b (builder, 2026-12-24): figures after review T-344-2

### Changed
- `redesign/qp/A/MANUFACTURING-STRATEGY.md`: all figures and line lists, table (h) and its open points; the over-$2,000 section now gives $0.83 with V08 reserved, $41.61 without it, and how the W07 fallback is paid.
- `redesign/qp/A/mfg_strategy_build.py`: G05 and G11 are in the first order; V05 and R11 are ordinary main-order lines. `out/mfg_strategy.json` rebuilt.
- `redesign/qp/A/REQUIREMENTS-A.md` row A-U1.

### Figures and checks
- Goods 1,456.64, tax 149.31, shipping 88.94, spend 1,699.89, reserve 299.28, total 1,999.17, margin 0.83; +30 % on 32 unverified lines 2,124.21. First order 555.50 (29 lines), main order 1,139.39 (52 lines).
- `check_mfg_strategy.py`: PASS, 80 BOM lines, goods $1456.64, 14 scenarios, exit 0.
- The T-343 table of old README and CLAUDE.md lines still applies; the new figures are the ones above. `sync_bom_a.py` was not run again.

### Stale instructions found (listed, not edited)
| File:line (under `redesign/qp/A/`) | Text |
|---|---|
| make_build_guide_a.py:154 | "No. 48 and No. 58 drill bits"; C07 now has a 1.90 mm bit |
| TEST-PLAN-O4B.md:123 | "buy UHMW tape (about $15)" if the tape face fails; not in the parts list or margin |
| TEST-PLAN-O4B.md:126, :136 | laser pointer; no parts-list line (C07 gives the dowel as the pointer) |
| BUILD-GUIDE-A.md:40, 1876, 1880, 1933, 2115, 2127 | servo tester (no longer bought; a_build_steps.py:588-592 uses the flight controller) |
| BUILD-GUIDE-A.md:46, 2561 | TBS LiPo bag (W03 is now an RDQ pouch) |
| cad/amodel/electrical.py:1039 | AVN-012 spacers "nylon"; they are now printed PETG |

No hit for "nylon spacer" or "#48" in the searched files. `proofs/*.py` had no hit. `a_build_steps.py` has no stale instruction for these terms.
