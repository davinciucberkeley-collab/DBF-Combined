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
