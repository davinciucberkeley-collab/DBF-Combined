# T-171: second batch of "native with effort" parts (2026-12-09)

Method as T-169. Preview builds only, nothing stored, no agent route. 13 preview POSTs (limit 40): 2 probes, 8 builds, 3 re-builds. No 429, no 5xx. `GET /usage` before and after identical (usd 49.060351, 1093 events, stale asOf). Token grep over `T171_data/`: 0 occurrences. Files: `T171_data/` (`mk.py`, `run.py`, `cmp.py`, `xcheck.py`, `native/*.cadl.txt`, `build_out_r1..r3.json`, `cmp_table.txt`, `cmp.json`, `remaining.md`). Pass rule as T-169 (exact volume within 0.1 % of the STEP volume, extents within 0.05 mm).

## Result (7 shapes + 1 extents-only variant)

| Part | Native exact V (mm3) | STEP V (mm3) | V diff | Max extent diff (mm) | Result | Source |
|---|---|---|---|---|---|---|
| FIN-005-R | 3030.061 | 3030.375 | -0.010 % | 0.000 | PASS (corrected 2026-12-09 after review T-185): the response carries `CAD_MESH_NON_MANIFOLD` (2 edges with more than two triangles); not export-tested (STEP export never run) | `native/FIN-005-R.cadl.txt` |
| AVN-010 | 1544.662 | 1544.674 | -0.001 % | 0.000 | PASS | `native/AVN-010.cadl.txt` |
| WNG-008-RL | 2939.564 | 2939.531 | +0.001 % | 0.000 | PASS (corrected 2026-12-09 after review T-185): the response carries `CAD_MESH_NON_MANIFOLD` (3 edges; WNG-008-RU 1 edge); knowledge/davinci-loft-2026-12-09.md section 7 says this warning means the shape would not export; not export-tested | `native/WNG-008-RL.cadl.txt` |
| FIN-003-R+seat | 2330.901 | 2326.643 | +0.183 % | 0.015 | MISS (faceted STEP; numeric exact of the repo dimensions 2330.918, native -0.001 %) | `native/FIN-003-R+seat.cadl.txt` |
| FIN-003-R (as constructed) | 4452.979 | 2326.643 | +91 % | 29.9 | MISS (STEP is trimmed by the rib seat wing.py:1366, removing the plug; repo voxel reference 4460.896, -0.18 %) | `native/FIN-003-R.cadl.txt` |
| FIN-009-R | cut solid 2882.480; document total 7283.259 | 2887.368 | -0.169 % (cut solid) | 0.000 | MISS (faceted STEP; numeric exact 2881.989, +0.017 %; raw total wrong, see grammar 4) | `native/FIN-009-R.cadl.txt` |
| WNG-006-R | 75860.411 | 76529.452 | -0.874 % | 1.194 | MISS (STEP is a spline-smoothed loft with overshoot, z extent 9.831 vs 8.637; native is the straight prism of the same polyline) | `native/WNG-006-R.cadl.txt` |
| CGE-008 | 10538.722 | 10427.716 | +1.065 % | 0.000 | MISS (STEP trimmed by `ctx.seat('CGE-008','CGE-001')` wing.py:1482; native vs the constructor's own `tray_volume_m3` 10542.688: -0.038 %) | `native/CGE-008.cadl.txt` |
| WNG-008-RU | 2913.615 | none (STEP open sheet) | n/a | 0.000 | extents only, not a pass | `native/WNG-008-RU.cadl.txt` |

3 of 7 shapes PASS (corrected 2026-12-09 after review T-185): 2 of the 3 (FIN-005-R, WNG-008-RL) carry the non-manifold warning above; volume and extents only, no export test. Every miss is a seat trim or STEP facet/loft effect, not a wrong native dimension (numeric references agree to 0.02 % or better where the repo dimensions can be integrated). Dimensions come only from the repo CAD, cited file:line in each source header. Round-part analytic references: `T171_data/xcheck.py`.

## C. CGE-002-A residual 0.27 %: found
STEP 15498.273 vs analytic 15584.92 (diff 86.65 mm3, 0.556 %). Arithmetic:
1. 48-gon end faces (outer and inner both 48 points, checked): area 28.1937 vs 28.2743, deficit 0.2853 %, so faceted tube 15577.60 (-44.6 mm3 on 15622.18).
2. The repo trims the tube by pin seats: `ctx.seat('CGE-002-'+T, 'CGE-010-'+st, 'pin hole 3.0 mm through the tube')` (wing.py:1476) for the two station pins on tube A (UR, LL), plus the crossing pin CGE-010-C (3 mm through both walls). The native source has no pin holes. One 3 mm pin across both walls removes 14.345 mm3 (numeric integration over the 1.0 to 1.1 mm walls), three pins 43.04.
3. Exit holes removed 37.26 mm3 (T-169 xcheck).
4. Faceted 15577.60 - 37.26 - 43.04 = 15497.31 against STEP 15498.27: 0.006 %, under 1 mm3 left. So the unexplained 0.27 % was the pin holes (about 0.28 %); the 48-gon explains the other 0.29 %. Caveat: that the third pin (crossing pin) also trims tube A is inferred from the numbers matching (2 pins give 15511.65, 3 give 15497.31); its tube seat line was not located.
Consequence: CGE-002-A native with the three pin holes would be 15541.9 exact; the STEP stays 0.28 % lower from facets only.

## Grammar findings new since T-169
1. `top_plane` sketch (x, y) maps to world (x, y); extrusion is along z (symmetric verified, bbox z +-2). Circles at offset centres work, so a z-axis ring at an offset needs no Revolve (FIN-003).
2. Disjoint `add` (second profile not touching the first) builds (probe P2, AVN-010, WNG-008).
3. Many offset bodies in one document by `new` + cut-back with the same polygon (14 posts, one source, 14 solids, all exact) works; a cut with `target:` consumes only its own target.
4. FIN-009-R: a cut by a right_plane circle on a `new` first body left a stale copy of the pre-cut solid in the document (parts `up` 4400.78 and `cu` 2882.48, solidCount 2, raw `massProperties.volume` 7283.259). Same in three variants (two `new` plates; add; one sketch with two polygons). Not seen in the other builds. Cause not proven (corrected 2026-12-09 after review T-185): T-175 reproduced the binding failure with `target: up` but also found a stale output it cannot explain, see T175_report.md section 3. Read the per-part volumes in `massProperties.parts`.
5. Symmetric extrude + symmetric cut of the middle with the same loop builds mirror pairs of bodies about the origin (WNG-008, CGE-008); order the features so a middle cut does not hit bodies already added.
6. Plate windows: rectangles on top_plane cut symmetric in z through a z-offset plate work when nothing else lies inside the window (CGE-008, 18 windows in one cut).
7. All 8 first-time sources built (HTTP 200).

## Not attempted / limits
- HRN-004 (4 variants): features begin at four different x planes and the interior cuts overlap neighbouring walls, so cut-back would remove wanted material; AVN-008: slots off both base planes; FIN-004: seat trims by FIN-001/003 and shoes at z offsets; WNG-012: shop cuts for many guest parts; CGE-006: open-sheet STEP. Stale-solid issue (4) unresolved. Only 7 shapes built, by instruction.
- Seat trims were reproduced only where the trimming shape is in the repo constructor lines read (FIN-003 rib, FIN-005 plates and spar, FIN-009 rib). CGE-008's hub-collar seat (CGE-001 geometry) was not reproduced.
- Printed-mass density not set (T-158 note); placement into the aircraft frame not done.
