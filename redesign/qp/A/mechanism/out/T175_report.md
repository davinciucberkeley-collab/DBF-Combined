# T-175: seat-trimmed parts, third batch (2026-12-09)

Method as T-171: preview builds only, nothing stored, no agent route. 11 preview POSTs so far (limit 30): 2 (seats), 2 (CGE-002-A), 4 (stale-solid probes), 2 (FIN-009 renamed), 1 (FIN-009 48-gon). No 429, no 5xx. `GET /usage` before and after each run identical every time (usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13Z; the asOf date is stale, so this shows no charge but cannot prove none). Token grep over `T175_data/` and this report: 0 occurrences. Files: `T175_data/` (`mk175.py`, `run.py`, `cmp.py`, `native/*.cadl.txt`, `build_out_r1..r5.json`, `README.md`). Pass rule as before (exact volume within 0.1 % of the STEP volume, extents within 0.05 mm).

## Result

| Part | Native exact V (mm3) | STEP V (mm3) | V diff | Extents diff (mm) | Result | Cause / note |
|---|---|---|---|---|---|---|
| CGE-008 + hub-collar seat | 10425.595 | 10427.716 | -0.020 % | 0.000 | PASS | exact circle (T-171 without the seat: +1.065 %). Seat = disc R 9.25 about (y 0, z -2.0), x -54 to -33 (collar `POCKET_R` wing.py:713, bridge axis `BR_Z` wing.py:111, collar mouth `COL_X1` wing.py:710, hub x -78 common.py:44-45). The cut removes the tray where it lies above z 6 inside the collar; sketch source `native/CGE-008+seat.cadl.txt` |
| FIN-003-R + rib seat (48-gon circles) | 2327.303 | 2326.643 | +0.028 % | 0.000 | PASS | T-171 had the exact-circle version at +0.183 % (the STEP carries every circle as a 48-gon, vertices on the circle, one at 0 deg: checked on the STEP points). With the same 48-gons the volume agrees. Honest label: this is the STEP's tessellation reproduced, not the true circle; the true-circle source stays `T171_data/native/FIN-003-R+seat.cadl.txt` (numeric exact 2330.918, native -0.001 %) |
| CGE-002-A + 3 pin holes (exact circles) | 15541.479 | 15498.273 | +0.279 % | 0.000 (tube frame) | MISS | facets only (48-gon tube ends, -0.29 %) |
| CGE-002-A + 3 pin holes (48-gon tube) | 15497.022 | 15498.273 | -0.008 % | 0.000 (tube frame) | PASS | tube circles as 48-gons, exit holes and pin holes circles |
| FIN-009-R (renamed, exact circle notch) | 2882.480 (one solid) | 2887.368 | -0.169 % | 0.000 | MISS | facets only (numeric exact of the repo dimensions 2881.989, native +0.017 %) |
| FIN-009-R (48-gon notch) | 2888.680 (one solid) | 2887.368 | +0.045 % | 0.000 | PASS | notch as the STEP's 48-gon |

Extents of CGE-002-A are compared in the tube frame (axis, x, v): STEP 552.521 x 10.0 x 10.0 against native 552.521 x 10.0 x 10.0 (the STEP file is in the placed, tilted frame, so the world bbox is not comparable; T-169 compared the same way).

## 2. CGE-002-A third pin: CONFIRMED (not inferred)
`wing.py:1482-1483`: `for T in 'AB': ctx.seat('CGE-002-' + T, 'CGE-010-C', 'crossing pin hole 3.0 mm through the tube')`. The crossing pin CGE-010-C (x from `PINC_X0`, y = z = 0, 3.0 mm, wing.py:715, 721, 1479-1480) trims both tubes. The two station pins are `wing.py:1476` (`ctx.seat('CGE-002-' + T, 'CGE-010-' + st, ...)`), on tube A at s = +8 (UR) and s = -8 (LL) (`STN_S` wing.py:724, `TUBE_OF` common.py:86, `PIN_S` 8 mm). Native result with all three holes plus both exit holes and the 48-gon tube: -0.008 % against the STEP, which closes the T-171 residual completely (the third hole is what takes it from 15511.65 to 15497.31 in the T-171 arithmetic).

## 3. FIN-009-R stale pre-cut solid: CAUSE FOUND
The feature name `up` used as `target: up`. In the response the feature tree of the cut lists only its sketch as dependency (`dependencies: ["n1"]`, no `up`), and both features keep `output: true`, so the target is never consumed and stands as a second solid. Evidence: 4 minimal probes (E1 plain rectangle 110 x 0.5 x 40 cut by a right_plane circle, E2 the real band polygon, E3 shorter cut, E4 full-cross-section cut) all show two parts (`up` 2200.00 and `cu`), identical to FIN-009; the same source with `up` renamed `pu` (E5, and FIN-009-R itself) gives `cu` with dependencies `["n1","pu"]`, `pu` output false, solidCount 1 and total = cut solid (2882.480). So the problem was the identifier, not the geometry, the plane or the cut tool. Probable reason (not tested): `up` is a reserved word (an axis/direction name) and `target: up` resolves to it instead of to the body. Consequence for earlier sources: check every `target:` name against `up` (and likely other direction words: `down`, `left`, `right`, `front`, `back`, `top`, `bottom`, not tested); T-171 FIN-009-R was the only source that used it.

## New grammar findings
1. Do not name a feature `up` (probably also direction words): `target: up` silently does not bind; the body is left standing as a second solid. Check `featureTree[].metadata.dependencies` of a cut contains its target.
2. A cut tool that crosses a `new` body only at one end can be limited by splitting the body: build the part clipped to the cut range, cut, then add the remaining pieces with `add` (used for the CGE-008 collar notch over x -54..-33 with a right_plane tool from the origin plane). Works, one solid.
3. A disc on `right_plane` at an offset centre `circle(0, -2.0, R)` maps to world (y, z) = (0, -2.0) (volume matches the numeric reference to 0.02 %).
4. `polygon([...])` with 48 points works as a replacement for a circle in `top_plane` and `right_plane` sketches, including the ring plus inner polygon (ring = polygon outer + polygon inner in one sketch).
5. A cut with `direction: "symmetric"` through both tube walls works (pin holes).
6. The response flags `CAD_BODY_IN_PIECES` as a warning when a cut leaves two lumps (seen on the FIN-009 probe, where the notch leaves a connected body of two lumps).

## Not done (turn budget reached after the three required items; see README status)
HRN-004, AVN-008, FIN-004, WNG-012, CGE-006 not built in this run. WNG-006-R: the grammar does have `spline([[x,y],...])` and `{ closed: true }` (T-154 section 9.6) but no working loft (a sketch can only sit on the three origin planes, `loft` gives volume 0), so a loft of sections at different y cannot be built; a prism of one polyline does not match the STEP (T-171: z extent 9.831 vs 8.637). Not attempted again.
