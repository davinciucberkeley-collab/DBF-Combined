# T-171 remaining.md: the 44 "native with effort" parts (docs/integration/davinci-native-classification.md)
Counting rule: a left/right (or UR/UL/LR/LL) group is one shape when one source serves all. "done" = native preview build exists in T-158 / T-161 / T-169 / T-171; PASS/MISS as in those reports.

part id | shape note | why it needs effort | done by / remaining
---|---|---|---
CGE-002-A, -B | arm tube 10x8 + 2 exit holes | holes cut from axis plane | T-169 (A built; B same source with signs). Volume MISS vs faceted STEP, see T171_report C
CGE-009-LL/LR/UL/UR | tapered doubler + hole | revolve taper | T-158 (LL, UR built; UL/LR mirrors of the same source)
MEC-008-L/R | Z-bend keeper | stack offset | T-169 (R; L by sign)
MEC-004-L/R | horn core | two prisms at y offsets | T-169 (R)
MEC-009-L/R | horn CF cheeks | offset | T-169 (R)
WNG-007-L/R | elevon balance | 3 bodies at y offsets | T-169 (R)
GER-001-UR/UL/LR/LL | foot shoe | revolve + box | T-169 (UR; MISS 0.112 %, faceted STEP)
HRN-003-L/R | raceway | wall and windows at offsets | T-169 (R)
AVN-011 | FC carrier | 5 plates, webs, holes | T-169
FIN-003-L/R | root fitting | two axes | T-171 (R, as constructed and seat-trimmed; MISS 0.183 %, faceted STEP; numeric exact matches 0.001 %)
FIN-009-L/R | in-plane plates | rib notch on another axis | T-171 (R; MISS, faceted STEP -0.16 %; raw total carries a stale pre-cut solid)
FIN-005-L/R | node bulkheads | offsets, trims | T-171 (R; PASS; L differs only by the I2C hole, not built)
AVN-010 | 14 posts | each at its own y | T-171 PASS
WNG-008-LL/RL (lower) | lens cap, 8 prisms | many y-symmetric adds | T-171 (RL PASS; LL mirror)
WNG-008-LU/RU (upper) | same, STEP open | no volume reference | T-171 RU built, extents match 0.000 mm, volume not checkable
WNG-006-L/R | elevon prism + slot | repo loft is smooth | T-171 (R; MISS: STEP is a spline loft, extents differ 1.19 mm)
CGE-008 | pack tray | boxes, 24 window cuts | T-171 (extents 0.000; MISS +1.06 %: STEP trimmed by CGE-001 seat wing.py:1482)
HRN-004-UR/UL/LR/LL | hub conduit | features start at 4 different x planes, interior cuts overlap | REMAINING (analysed, not built: cut-back would also cut neighbouring features)
AVN-008 | bay cover | y offsets plus slots off both planes | REMAINING (analysed, not built)
FIN-004-L/R | fairing | STEP trimmed by FIN-001/003, GER shoes at z offsets | REMAINING
WNG-012 | cove strip | STEP cut by many guest parts (seat, shop=True) | REMAINING
CGE-006 | centre node | STEP open sheets | REMAINING (no volume reference)
