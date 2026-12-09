# T-169: first batch of "native with effort" parts (2026-12-09)

Method as T-158 / T-161: DaVinci CAD Language sources built as **preview** only (`POST {dataPlane}/api/v1/hardware/build`, `preview: true`), nothing stored, no agent route. 8 preview POSTs (limit 40), 2 s between calls, no 429, no 5xx, no HTTP error at all. `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical (stale asOf, as in T-158). Token grep over `T169_data/`: 0 matches.
Files: `T169_data/mk.py` (generates the sources from the repo CAD constants), `run.py`, `cmp.py`, `xcheck.py`, `native/*.cadl.txt`, `build_in.json`, `build_out_r1.json` (raw responses), `cmp.json`, `dims.json`.
Pass rule (T-158): `massProperties.volume` (exact) within 0.1 % of the STEP part volume (`cad/step/parts/step_check.csv`, `step_volume_mm3`) and every extent within 0.05 mm of the STEP point extents (axis roles mapped; tube A with its CAD pose removed).

## Result

| Part | Native exact V (mm3) | STEP V (mm3) | V diff | Max extent diff (mm) | Result | Source |
|---|---|---|---|---|---|---|
| HRN-003-R | 1507.176 | 1507.176 | -0.000 % | 0.000 | PASS | `native/HRN-003-R.cadl.txt` |
| MEC-008-R | 80.437 | 80.437 | +0.000 % | 0.000 | PASS | `native/MEC-008-R.cadl.txt` |
| MEC-004-R | 589.341 | 589.386 | -0.008 % | 0.001 | PASS | `native/MEC-004-R.cadl.txt` |
| MEC-009-R | 182.778 | 182.816 | -0.021 % | 0.000 | PASS | `native/MEC-009-R.cadl.txt` |
| WNG-007-R | 1093.538 | 1093.574 | -0.003 % | 0.000 | PASS | `native/WNG-007-R.cadl.txt` |
| AVN-011 | 1890.322 | 1890.406 | -0.004 % | 0.000 | PASS | `native/AVN-011.cadl.txt` |
| GER-001-UR | 4166.109 | 4161.455 | +0.112 % | 0.013 | MISS (0.012 points over the 0.1 % line) | `native/GER-001-UR.cadl.txt` |
| CGE-002-A | 15584.514 | 15498.273 | +0.557 % | 0.000 | MISS | `native/CGE-002-A.cadl.txt` |

6 of 8 PASS. The two misses are volume only; extents match.

## Why the two MISS rows (not adjusted)

Both parts are round and the repo STEP is **faceted**, so its volume is below the true volume of the same dimensions; the native `massProperties.volume` is exact. Independent analytic volume of the repo dimensions (`xcheck.py`):
- GER-001-UR: ring + cap + box union = 4166.109 mm3 (closed form, segment area of the box overlap); native 4166.109 (0.0000 %). STEP is 0.112 % lower.
- CGE-002-A: tube pi(25-16) x 552.5215 = 15622.18, minus the two exit holes. With the repo hole cylinder (z 3.5..7.5) the analytic volume is 15584.92; with the native cut that starts at the axis plane (z 0..7.5, removes 0.4 mm3 more wall sliver) it is 15584.51, native 15584.514 (0.0000 %). The STEP is 0.557 % lower; its end faces have 48 points per circle (0.29 % area deficit), so the 48-gon explains about half; the other 0.27 % is not explained (not investigated; the mesh is the repo's own export).
So the native geometry equals the repo dimensions to 0.001 %; the miss against the STEP is the STEP's facet error. The verdict stays MISS by the stated criterion.

## Why these 8 shapes

Chosen for distinct shape and because every feature is inside the proven set: HRN-003-R (nested-rect prism, offset wall and two windows, with the origin placed on the window start so no cut starts off-plane), MEC-008-R (two stacked prisms: extrude full height + L-shaped cut-back + hole), MEC-004-R (polygon with a nested hole + second symmetric add), MEC-009-R (two separated plates: symmetric extrude + symmetric cut of the middle), WNG-007-R (three y-prisms at offsets: lead + tabs by cut-back), AVN-011 (5 overlapping plates by chained adds, 4 webs by a reverse add, 4 holes), GER-001-UR (Revolve + symmetric box add), CGE-002-A (tube + one-wall holes cut from the axis plane). Mirror pairs (L / R, UR/UL/LR/LL, tube B) are the same source with signs; not built separately. CGE-009 (taper doubler), FIN-006/010 and WNG-013 were already native (T-158, T-161), so they are not repeated.

## Grammar findings worth adding to the guide (section 9)

1. Extrude `operation: "add"` with `direction: "symmetric"` and `"reverse"` works (GER-001-UR, HRN-003-R, MEC-004-R, AVN-011); `new` + `symmetric` works; `cut` + `reverse` works (HRN-003-R). Distance for symmetric is the **total** (as for cut, T-158 b2): the thicknesses match the STEP.
2. A second `new` Extrude in the same document makes a second solid (`summary.solidCount` 2, WNG-007-R), and a `cut` with `target:` on that second solid leaves the first alone.
3. Offset features without an offset plane, three methods that built exactly: (a) choose the part origin on the feature (HRN-003-R window start; features behind it by `reverse`), (b) extrude past and cut back with a polygon of the difference region (MEC-008-R L-shape), (c) extrude symmetric over the outer extent and cut the middle symmetric (MEC-009-R, WNG-007-R tabs). A cut-back tool that shares a face with another solid (WNG-007-R tab polygon touches the lead block face) built without error.
4. Several closed curves in one sketch: four disjoint polygons (webs) and four disjoint circles (holes) in one sketch extrude together in one feature (AVN-011); a polygon plus a nested circle gives a hole (MEC-004-R, MEC-009-R, as in 9.1).
5. Overlapping cap plates work as successive `add` features each targeting the previous one (AVN-011: 5 plates, 1 web add, 1 hole cut: 1 solid).
6. A cut that begins at the axis plane of a tube removes only the one wall when the lumen is empty on the other side (CGE-002-A hole on `right_plane`: forward for the +x wall, reverse for the -x wall); one hole per Extrude, chained on the previous cut.
7. A Revolve profile may have an edge on the axis (x = 0 edge of the cap, GER-001-UR): built, 1 solid.
8. All eight sources built first time (HTTP 200); no compile error occurred in this batch.

## Not attempted / limits

- Not built: FIN-003 (ring on z, plug on x at a 3 mm y offset, end plate, two cuts: several axes, more effort), FIN-004 (STEP carries the seat cuts, 2 bodies), FIN-005, FIN-009, CGE-006 and WNG-008 (STEPs are open sheets, so no volume check), WNG-006 (elevon is a lofted section in the repo, `k9.elevon`), CGE-008 (36 window cuts), HRN-004, AVN-008, AVN-010, MEC-002 and others. Only 8 shapes were asked.
- Sources are in each part's own frame (each file header gives the axis map to the repo frame); placement into the aircraft frame is not done (no translate/rotate in the language, guide 9.7).
- Printed-mass density cannot be set natively (T-158 note), so no mass is compared.
- Runner rule: stops at once on any 5xx that is not a `CAD_` compile/build error (T-158 precedent); none occurred.


## Conductor notes, 2026-12-09 (review m-6, m-7, m-8)

- "The repo STEP is faceted" is shown for CGE-002-A only (48 points per circle, xcheck.py). For GER-001-UR it is inferred (native equals the analytic volume, the STEP is 0.112 % lower; no facet count was taken).
- The CGE-002-A difference in cmp.json is +0.556 % (0.5564); +0.557 % above is a rounding slip.
- posts.txt is empty; the count of 8 preview POSTs rests on build_out_r1.json (8 builds). run.py also opens and closes one data-plane session (one POST, one DELETE), as T-167 did.
