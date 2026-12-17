# Distinct native parts validated (T-163 recount, 2026-12-08)

Rule: one count per part id that has a native source built in a preview build and compared with its STEP bounding box
(<= 0.1 mm per axis) and the constructor volume (<= 1 %). A part rebuilt later (T-154 straight doubler, then the CGE-009-LL / UR
doublers of batch 1, then the same two with the exit hole) counts once, as CGE-009-LL and CGE-009-UR.
Sources read: `T154_data/native/`, `T158_data/cmp_b1.json`, `T158_data/cmp_b2.json`, `T161_data/cmp.json`, `T161_data/native/`.

| Group | Part ids (one native build each) | Count |
|---|---|---|
| T-154 (shapes, not a drawn id each) | WNG-002 (spar), CGE-002-A/B (one arm-tube shape, the ids share it), FIN-001-L/R (one fin-tube shape) | 3 |
| T-158 batch 1 (13 PASS, 2 of them doublers) | WNG-003-C, WNG-004-R, WNG-004-L, WNG-005-R, WNG-005-L, FIN-002-R, FIN-002-L, CGE-010-C, CGE-010-LL, CGE-005-R, CGE-005-L | 11 |
| Doublers (batch 1, rebuilt with hole in batch 2; T-154 straight doubler is superseded and not counted) | CGE-009-LL, CGE-009-UR (CGE-009-LR and CGE-009-UL have four ids in the repo, only two were built) | 2 |
| T-158 batch 2 (15 new PASS) | CGE-010-LR, CGE-010-UL, CGE-010-UR, CGE-004, GER-002-UR, GER-002-UL, GER-002-LR, GER-002-LL, WNG-009-R, WNG-009-L, WNG-010-R, WNG-010-L, WNG-015-R, WNG-015-L, WNG-016 | 15 |
| T-161 (6 built, 6 PASS) | FIN-006-R, FIN-006-L, FIN-010-R, FIN-010-L, WNG-013-R, WNG-013-L | 6 |
| **Total distinct** | | **37** |

Before T-161: 31 (3 + 11 + 2 + 15). The old figures 32 (T-158) and 38 (T-161) double counted the T-154 straight doubler
(4 T-154 shapes + 13 + 15 = 32; 32 + 6 = 38). The 4 MISS rows of batch 2 (FIN-006-R/L, FIN-010-R/L) are not in the 31 and are
the same four ids that pass in T-161, so there are no double counts in 37.
Counting by the T-154 shape instead of by id would give 39 ids covered (CGE-002-A and -B, FIN-001-L and -R counted as 4); the
count above uses one per build.
Corrected numbers for the DaVinci API Guide (not a repo file): 31 validated before T-161, 37 after T-161 (not 32 / 38).
