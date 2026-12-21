T-122b: MANUFACTURING-STRATEGY.md old -> new (D-274, S1 silicone 30A, Zoro). Sources: J = out/mfg_strategy.json, B = `python -I redesign/qp/A/bom_a.py` output.

| Item | Old | New | Source |
|---|---|---|---|
| Goods, 57 lines | 1,416.24 | 1,411.45 | J goods_total |
| Tax | 145.16 | 144.67 | J overheads TAX |
| Shipping EST | 82.78 | 73.83 | J overheads SHIP |
| Spend | 1,649.18 | 1,634.95 | J spend |
| Total / margin | 1,997.65 / 2.35 | 1,983.42 / 16.58 | B |
| +30 % total / margin | 2,110.14 / -110.14 | 2,094.33 / -94.33 | B |
| Unverified goods | 288.62 | 283.83 (20 %) | B |
| MVP goods / with tax+ship | 952.67 / 1,133.10 | 947.88 / 1,118.87 | J scenario mvp_tethered_hover |
| MVP + ground gear goods / with tax+ship | 1,281.50 / 1,495.64 | 1,276.71 / 1,481.41 | sum 947.88+328.83; 1,118.87+362.54 |
| MVP saving | 153.54 | 153.54 (1,634.95 - 1,481.41; unchanged) | arithmetic |
| Second airframe goods / with tax+ship | 452.23 / 570.65 | 447.44 / 556.42 | J second_airframe_increment |
| Second airframe shipping | 72.07 incl. eBay 8.95 | 63.12 (25.00 + 3 x 10.71 + 5.99 Zoro; no eBay) | J shipping_est |
| Reserve left (rule 348.47 + margin) | 350.82 | 365.05 (348.47 + 16.58 = 2000 - 1,634.95) | J reserve, B |
| Leftover-stock fraction needed | 19 % (350.82/434.72 = 0.81) | 16 % (365.05/434.72 = 0.84) | arithmetic; 434.72 airframe row unchanged in B |
| MVP stage reserve | 504.36 | 518.59 (2000 - 1,481.41) | arithmetic |
| Two airframes | 2,219.83 / -219.83 | 2,191.37 / -191.37 (1,634.95 + 556.42; 556.42 - 365.05) | J |
| Needs-validation list goods | 195.23 | 190.44 (S1 now 10.19); label S1 as D-274 | J line unit costs |
| Lines after Order 1 | 591.49 / 713.48 | 586.70 / 699.25 | J later_lines |
| Spares row text | 2.35 of 1,997.65 | 16.58 of 1,983.42 | B |
| (c) re-bought list | "FC pads S1" | "FC silicone 30A pads S1 (D-274)" | wording |

Unchanged (no change in J/B): 348.47 reserve rule, Order 1 824.75 / 930.71, ready 949.98, long lead 157.04, do-not-buy 113.99 (buckets sum 1,411.45), ground gear 328.83 / 362.54, section d and e figures.

Figures with no source in J or B, left as is: ORDER-1.csv 953.76 and the 23.05 difference; SCHEDULE-A split 1,478.94 / 113.29 (marked as predating D-262/D-272); section e savings (60.63, 26.23/27.22, 66.14, 21.78, 14.32, 15.42, 35.28) and R15 80.22 (derived from per-line prices, none involve S1); reserve formula components in section a.

Document had no "Sorbothane" text; no history lines to keep. Pass check: `python -I tools/check_mfg_strategy.py` PASS (57 lines, goods 1411.45, 13 scenarios); grep for the old values returns nothing.
