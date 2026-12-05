# T-123d: stale strings fixed at source

Reference: copy of BUILD-GUIDE-A.md before the edit (scratch ref.md). Each new text is the text the generator produced in the reference.
Verified: Grep (old string gone from active sources), regenerated guide byte-identical to the reference (`cmp`).
Active sources only; backups under `mechanism/out/T0xx_data/` are records and were not edited.

| Old string | Fixed at (file, line before edit) | New text | Verified |
|---|---|---|---|
| Fin rib tube 14x12 | cad/amodel/wing.py:967 (part name) | Fin rib tube 25x23 | cmp identical |
| 19.4 g each, CALC, 10x8 | cad/a_build_steps.py:175 | 25.0 g each, CALC, 10x8 | cmp |
| Weigh the two arm tubes: 38.8 g | cad/a_build_steps.py:178 | ...: 50.0 g | cmp |
| BOM line, availability and price -: R10 6x4.5 no longer fits | cad/a_build_steps.py:174 | BOM R10, $8.50 each, RMRC; the 6x4.5 tube no longer fits | cmp |
| Struts: cut 2 x 291.2 mm (CAD) | cad/a_build_steps.py:176 | Struts: cut 2 x 290.0 mm (CAD `STRUT_S` to `STRUT_E`) | cmp |
| (0.17-0.33 g) | cad/a_build_steps.py:176 | (0.14-0.42 g) | cmp |
| BOM R08, 3 tubes in all | cad/a_build_steps.py:98 | BOM R08, 2 tubes in all | cmp |
| hub 19.0 + 2 arm tubes 61.2 ... = 128.3 g | cad/a_build_steps.py:334 | hub 43.3 + 2 arm tubes 50.0 + ... = 225.4 g without motors and props (literal) | cmp |
| \| 15-16 / 29 \| | make_build_guide_a.py:175 (table row typed in generator) | \| 12.5-13.0 / 37.5 \| | cmp |
| cut 4 x 15-16 mm and 1 x 29 mm | cad/a_build_steps.py:176 | cut 4 x 12.5-13.0 mm and 1 x 37.5 mm | cmp |
| Push the 29 mm crossing pin | cad/a_build_steps.py:226 | Push the 37.5 mm crossing pin | cmp |
| The UR and LL pins are 16 mm | cad/a_build_steps.py:230 | ...are 13 mm | cmp |
| (proposed BOM line R15, T077p8_data/BOM-P8.csv) | cad/a_build_steps.py:414 | (BOM line R15) | cmp |
| 6 mm forward to 29 mm aft | cad/a_build_steps.py:384 and :786; make_build_guide_a.py:342 | 0 mm forward (D-272 moved the nominal pack 8 mm forward, CHANGE-LOG D-272; `TRIM_FWD`) to 29 mm aft | cmp |

All new texts are literals (not formatted from model constants) to keep the text byte-identical.
The FIX list in make_build_guide_a.py is now empty (`FIX = []`); the loop and its WARNING are kept. No entry remains unfixed.

Not fixed (outside the guide or not in FIX): "6 mm forward to 29 mm aft" also in proofs/claims_a0_base.py:160 and proofs/claims_a1_flight.py:131 (claims, not edited per brief).
Note: the "0 mm forward (D-272 moved the nominal pack 8 mm forward ...)" wording reads awkwardly in the guide; reference text kept.

## Step 5 hits (not changed; active sources, excluding mechanism/out backups)
- "30.6 g": cad/a_build_steps.py:172 (arm tube check, also 291.2 mm strut and 552.4 mm tube), :181 (callout "552.4 mm tube per diagonal, 30.6 g"). These are NOT in the guide FIX list, so check whether the guide shows them (cards use them).
- "1.47 kg" as a live gate: cad/a_build_steps.py:851 ("the 1.47 kg gate (D-190) is already missed on paper"), :855 ("1.47 kg gate missed"), cad/gen_interfaces.py:60 (note "weigh-in mass gate 1.47 kg (A-P1, D-190 ..."). Retired/context wording at make_build_guide_a.py:341, cad/viewer_data_a.py:90,103.
- "14x12": cad/amodel/wing.py:113 (history comment), :652 (comment "15 mm of 14x12 CF"), :844 (comment "keep the 14x12 rib"); all comments.

## Checks
- `python -I redesign/qp/A/make_build_guide_a.py`: no WARNING; 2763 lines, 77 steps, 56.5 h.
- `cmp BUILD-GUIDE-A.md ref.md`: identical (after fixing the third occurrence, make_build_guide_a.py:342).
- `python -I redesign/qp/A/check_build_guide_stock.py`: PASS (arm 25.00 g; ~75 s run).
- ast.parse on make_build_guide_a.py, cad/a_build_steps.py, cad/amodel/wing.py: OK.
