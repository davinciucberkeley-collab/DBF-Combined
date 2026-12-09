# T-161 report: fin fittings and tip ribs, native (2026-12-08)

Method: preview builds only (`preview: true`, nothing stored, no agent route), runner `T161_data/run.py` (T-158 runner; the stop rule counts only HTTP 5xx without a `CAD_` code, break on the third in a row), generator `T161_data/mk.py` (reads the repo CAD by import, read only), compare `T161_data/cmp.py`, sources `T161_data/native/*.cadl.txt`, responses `T161_data/build_out.json`. Dimensions come only from the repo CAD (file:line in each source header). Two build rounds, 12 builds, all HTTP 200, no 5xx. Round 1 (`build_out_run1_chained_cut_bug.json`) had both cuts `target: body`; each cut then produced its own solid (2 solids, volume about twice), a source error of mine, not a part miss. Round 2 chains the second cut on the first (`target: cut1`). `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical (stale asOf). Token scan of `T161_data/`: 0 files with the key prefix.

Seat trim (found). FIN-006 and FIN-010 are cut by `ctx.seat(..., 'WNG-011', ...)` (wing.py:1376, 1370). `fusionkit.py:773` seat subtracts `filled(skin shell)` = the solid of the outer loop `core_loop()` (wing.py:176-179, skin y +-400, wing.py:1266-1267), which over x 70.5..176.25 is the airfoil polyline through the 33 cosine stations XS (common.py:165, zu/zl = `k9.surface_z(COORDS...)`, common.py:158-163). So the cut is a polygon of the station points, reproduced exactly (not a spline approximation): the trim polygon on `front_plane` (x, z), cut symmetric in y. Station indices 13..29 were used (x 70.5 and 176.25 lie inside the segments).

Comparison: native world bounds against the CARTESIAN_POINT bounds of the repo STEP, all three axes (absolute, not sorted). Volume: the STEP volume cannot be read without a CAD kernel and the repo has no geometric volume for these parts (FIN-006/010 mass 0.6 / 0.4 g and WNG-013 mass are typed or plate-area estimates, EST), so the volume reference is an independent numerical integration of the repo dimensions in `mk.py` (slice polygon clipping and groove strip sum for the fairings; shoelace area x 0.5 mm minus holes for the bulkheads). It checks that the native cuts are the intended ones; it is not a STEP volume.

| Part | Native exact V (mm3) | Reference V (mm3, independent integration of repo dimensions) | V diff | Max bound diff vs STEP, 3 axes (mm) | Result | Source |
|---|---|---|---|---|---|---|
| FIN-006-R | 2868.79 | 2868.54 | +0.01 % | 0.000 | PASS | `native/FIN-006-R.cadl.txt` |
| FIN-006-L | 2868.79 | 2868.54 | +0.01 % | 0.000 | PASS | `native/FIN-006-L.cadl.txt` |
| FIN-010-R | 2178.94 | 2179.20 | -0.01 % | 0.003 | PASS | `native/FIN-010-R.cadl.txt` |
| FIN-010-L | 2178.94 | 2179.20 | -0.01 % | 0.000 | PASS | `native/FIN-010-L.cadl.txt` |
| WNG-013-R | 1584.43 | 1584.43 | -0.00 % | 0.000 | PASS | `native/WNG-013-R.cadl.txt` |
| WNG-013-L | 1587.75 | 1587.75 | -0.00 % | 0.000 | PASS | `native/WNG-013-L.cadl.txt` |

Pass line (bounding box within 0.1 mm per axis, volume within 1 % of the reference): 6 of 6 PASS. Before the trim the volume was 5089.94 mm3 (T-158 batch 2); the trim removes 44 % (FIN-006) and 57 % (FIN-010).

WNG-013 dimensions (all found): outline `bulkhead_loop()` (wing.py:317-320; core_loop offset inward by SKIN_N x SKIN_T + 0.02 mm, 62 points), thickness FNB_T 0.5 mm (wing.py:125), inboard face |y| 60 (CN_Y wing.py:129); spar hole r 6 at x 60, z 0 (wing.py:1284, 1168, common.py:39); R only: servo-lead slot x 61..67, z 7.75..10.95 (electrical.py:1866, SRV_XD 64 at electrical.py:273, servo_zc electrical.py:419-420 = 9.354); L only: I2C hole 4 mm at x 109.5, z 3.78 (electrical.py:1891-1892, wing.py:135). The earlier note that the I2C hole position "was not read" is resolved: it is on WNG-013-L (and CGE-006), the 3 mm hole at x 64 is on FIN-005-L, a different part. Native is not placed: sources are own-origin (y -0.5..0), the STEP pose (y +-60..60.5) is a placement.

Classification verdicts. FIN-006/010: NATIVE-EFFORT in practice is now NATIVE (as a polygon cut with the 33 airfoil station points; no spline needed, because the CAD itself uses that polyline). WNG-013: NATIVE (outline polygon plus three cuts). Nothing needs the STEP route. Limits: the airfoil points are taken from the repo model by import, so the native source carries 17 numbers per trim from COORDS; a future change of the airfoil needs a regeneration.

New grammar fact: two cuts with `target: body` in one document do not chain; each yields a separate solid (summary solidCount 2, volume summed). Chain them (`target: cut1`).

Running total (T-163 recount): 31 distinct native parts PASS before this task + 6 = 37 (earlier text said 38 by counting the T-154 straight doubler twice); list in `T163_data/native_count.md`. The volume reference is an integration of the same repo dimensions (not independent); the STEP bounding box is the independent check.
