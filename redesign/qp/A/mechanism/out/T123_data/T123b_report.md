# T-123b report: build guide tube stock (audit C2, m4, m2 guide items)

Check: redesign/qp/A/check_build_guide_stock.py (stdlib, imports CAD constants, reads BOM-A.csv). Generator: redesign/qp/A/make_build_guide_a.py, run alone with python -I.

## Before (exit 1)
```
L42 (b) R09 has BOM qty 0 but is named: **Consumables from BOM-A:** foam, tape, glue R01; CF tubes R02 (16x14), R08 (12x10 x 3), R
L42 (c) R08 x 3 vs BOM qty 2
L61 (a) Arm tubes names 12x10, CAD 10x8: | Arm tubes `CGE-002-A/B` | 12x10 CF (R08, tubes 2 and 3) | 552.5 | 2 | B0a | 25.0 each | 
L61 (a) Arm tubes names 12x10, CAD 10x8: | Arm tubes `CGE-002-A/B` | 12x10 CF (R08, tubes 2 and 3) | 552.5 | 2 | B0a | 25.0 each | 
L63 (a) Doublers names 14x12, CAD 12x10: | Doublers `CGE-009-*` | 14x12 CF (R09) | 36 | 4 | B0a | 1.7 each | `wing.py` `DBL_S0`, `D
L63 (a) Doublers names 14x12, CAD 12x10: | Doublers `CGE-009-*` | 14x12 CF (R09) | 36 | 4 | B0a | 1.7 each | `wing.py` `DBL_S0`, `D
L63 (b) R09 has BOM qty 0 but is named: | Doublers `CGE-009-*` | 14x12 CF (R09) | 36 | 4 | B0a | 1.7 each | `wing.py` `DBL_S0`, `D
L65 (a) V struts names 6x4.5, CAD 8x6: | V struts `CGE-005-*` | 6x4.5 CF (R10) | 286.2 | 2 | B0 | 10.2 each (CAD part value, EST)
L65 (a) V struts names 6x4.5, CAD 8x6: | V struts `CGE-005-*` | 6x4.5 CF (R10) | 286.2 | 2 | B0 | 10.2 each (CAD part value, EST)
L66 (a) Fin ribs names 14x12, CAD 25x23: | Fin ribs `FIN-002-*` | 14x12 CF (R09) | 215.5 | 2 | C1 | 26.0 each (from the drawn 215.5
L66 (a) Fin ribs names 14x12, CAD 25x23: | Fin ribs `FIN-002-*` | 14x12 CF (R09) | 215.5 | 2 | C1 | 26.0 each (from the drawn 215.5
L66 (b) R09 has BOM qty 0 but is named: | Fin ribs `FIN-002-*` | 14x12 CF (R09) | 215.5 | 2 | C1 | 26.0 each (from the drawn 215.5
L195 (d) arm mass 19.4 g vs 25.00 g computed
L201 (d) arm pair 38.8 g vs 49.99 g computed
L252 (a) Arm tubes names R08, BOM R16: | `CGE-002-B` x1 | Arm tube B 10x8 x 0.5525 m, ONE continuous tube from motor cup to motor
L310 (a) Arm tubes names R08, BOM R16: | `CGE-002-A` x1 | Arm tube A 10x8 x 0.5525 m, ONE continuous tube from motor cup to motor
L790 (a) Arm tubes names R08, BOM R16: | `CGE-002-A` x1 | Arm tube A 10x8 x 0.5525 m, ONE continuous tube from motor cup to motor
L791 (a) Arm tubes names R08, BOM R16: | `CGE-002-B` x1 | Arm tube B 10x8 x 0.5525 m, ONE continuous tube from motor cup to motor
L853 (c) R08 3 tubes vs BOM qty 2
L1321 (a) Fin ribs names 14x12, CAD 25x23: | `FIN-002` x2 | Fin rib tube 14x12 | made | R15 Carbonwebshop | 52.0 |
L2751 (b) R09 has BOM qty 0 but is named: - **Fin rib length (resolved, D-200):** the CAD draws 215.5 mm (x 70.5-286.0 mm); the part
```

## After (exit 0)
```
PASS: stock {'Arm tubes': '10x8', 'Doublers': '12x10', 'V struts': '8x6', 'Fin ribs': '25x23'}, arm 25.00 g
```

## Corrected strings (all now generated from CAD constants and BOM rows)
- Cut list rows: arms 12x10 R08 -> 10x8 R16 (tubes 1 and 2); doublers 14x12 R09 -> 12x10 R08 (second tube); struts 6x4.5 -> 8x6 R10; fin ribs 14x12 R09 -> 25x23 R15; spar row from SPAR constants.
- Consumables line: "R08 (12x10 x 3), R09 (14x12)" -> sizes, ids and quantities from BOM (R02 x1, R08 x2, R16 x2, R15 x1, R10 x1).
- Arm weigh checks: 19.4 g each / 38.8 g -> 25.0 g each / 50.0 g (pi/4 (OD^2-ID^2) L x 1600 kg/m3, same as CAD).
- Bug in bom_for: stale MAP entry CGE-002 (R08) shadowed CGE-002-A/B (R16); now longest prefix wins. Arm part tables show R16 RMRC.
- "R10 ... price -" -> BOM R10, $8.50 each, RMRC.
- "BOM R08, 3 tubes in all" -> 2.
- "6 mm forward to 29 mm aft" (3 places) -> 0 mm forward (D-272 moved nominal pack 8 mm forward, CHANGE-LOG D-272; TRIM_FWD) to 29 mm aft.
- Other scan finds: struts cut length 291.2 (text) and 286.2 (table) -> 290.0 mm (CAD STRUT_S to STRUT_E); open item "BOM R09, part mass now 14.1 g" -> R15, 26.0 g; "Fin rib tube 14x12" part name -> 25x23 (5 places); cage weigh line (hub 19.0, arms 61.2, doublers 5.6, cups 17.2, struts 13.0, clamps 3.0, saddle 2.0 = 128.3 g) -> CAD sums 225.4 g with centre node CGE-006; pin lengths 15-16 / 29 mm and 0.17-0.33 g -> 12.5-13.0 / 37.5 mm and 0.14-0.42 g; "proposed BOM line R15, BOM-P8.csv" -> BOM line R15.

## Not changed, for the owner
- Cause of the strings in a_build_steps.py / parts_links_a.py / a_model.py (not mine to edit): the generator now substitutes at write time (FIX list; prints a WARNING if a source string stops matching). The stale source text should be fixed there too, and the stale MAP entry 'CGE-002' removed.
- Guide weigh-in text still cites the retired 1.47 kg gate (D-190, retired by D-273) at steps 2710 / 2719 (not tube or part mass; outside T-123b).
- Motor / prop figures in the cage weigh line (270.0 + 36.8 + ... = 371.0 g) not re-checked against the CAD.
- m2 (CL-A-ASSY-STEPS count) is a claim definition, not a guide string: untouched.
- Not run: redesign/site/make_build_guide.py, tools/refresh.py.
