# T-158 report: native batch 1 (2026-12-08)

**Independence of the checks (T-163, review M-4): the volume comparison is against a volume computed from the same constructor dimensions (not independent); the STEP bounding box is the independent check. Doubler exit hole (T-163, M-3): the STEP does carry the hole, see Fix 1 below. Part count (T-163 recount): 31 distinct native parts PASS after this task (T-154 shapes 3, batch 1 11, doublers CGE-009-LL / UR 2, batch 2 15); the earlier "32" and "36" counted the T-154 straight doubler twice; list in `T163_data/native_count.md`.**

Method: preview builds only (`preview: true`, nothing stored, no post, no agent route), runner `redesign/qp/A/mechanism/out/T158_data/run.py` (copy of the T-154 runner), sources `redesign/qp/A/mechanism/out/T158_data/native/`, full responses `redesign/qp/A/mechanism/out/T158_data/build_b1_out.json`, analysis `an_b1.py`, `cmp_b1.py`, STEP-vertex script `stepbb.py`. 14 part builds (12 parts, the doubler UR and a right_plane probe) and 6 workaround builds: 20 HTTP 200 and one expected CAD_OCCT_ERROR 500 (b3); never 3 server errors in a row. `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical both times (stale asOf, cannot prove no charge).

Conventions. Each native part is about its own origin: tubes and rods have one end face centred on the origin and the axis along native -y (`front_plane`, forward); the doublers are revolves about native z, axial 0..36. The repo STEP parts are in world coordinates (the CAD places them with `at` / `rotate`). So the comparison is made on extents with the axes mapped by role (axial, radial, radial); for the tilted struts and doublers the STEP points were first transformed to the part frame by the inverse of the CAD pose (strut: at STRUT_S, rotate Z +-64.68 deg, wing.py:1493; doubler: at TUBE_X[A], rotate X TUBE_PHI[A] = 34.38 deg, wing.py:1430). STEP extents use the CARTESIAN_POINTs of the file (rim seam points, so radial extents of tilted parts are only as good as the seam points; the tapered doubler end radii 5.3 and 6.0 were read from the points). Native bounding boxes are from the mesh (tessellated, 0.004 to 0.016 mm under on round parts). Repo volume is the analytic volume of the CAD dimensions (a formula, not a STEP solid volume), so the volume column checks the dimensions were carried over exactly; the bounding box column is the independent check. Repo mass: CF 1600 kg/m3 (`common.py:217-218` `tube_g`; BUILD-GUIDE-A.md:63-66, 285, 343, 368); plugs PETG 1.27 g/cm3 (wing.py:502) with the repo mass from `printed_mass.json` (1.42 g, print basis).

| Part | Native exact V (mm3) | Repo V (mm3, analytic from the CAD dimensions) | V diff | Native mass vs repo mass (g) | Max bbox diff vs STEP (mm) | Result | Source |
|---|---|---|---|---|---|---|---|
| WNG-003-C | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-003-C.cadl.txt` |
| WNG-004-R | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-004-R.cadl.txt` |
| WNG-004-L | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-004-L.cadl.txt` |
| WNG-005-R | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-005-R.cadl.txt` |
| WNG-005-L | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-005-L.cadl.txt` |
| FIN-002-R | 16248.32 (tess 16221.39) | 16248.32 | -0.000 % | 25.997 vs 26.0 | 0.016 | PASS | `native/FIN-002-R.cadl.txt` |
| FIN-002-L | 16248.32 (tess 16221.39) | 16248.32 | -0.000 % | 25.997 vs 26.0 | 0.016 | PASS | `native/FIN-002-L.cadl.txt` |
| CGE-010-C | 265.07 (tess 264.63) | 265.07 | +0.000 % | 0.424 vs 0.42 | 0.002 | PASS | `native/CGE-010-C.cadl.txt` |
| CGE-010-LL | 91.89 (tess 91.74) | 91.89 | +0.000 % | 0.147 vs 0.15 | 0.002 | PASS | `native/CGE-010-LL.cadl.txt` |
| CGE-005-R | 6376.38 (tess 6365.81) | 6376.38 | +0.000 % | 10.202 vs 10.2 | 0.005 | PASS | `native/CGE-005-R.cadl.txt` |
| CGE-005-L | 6376.38 (tess 6365.81) | 6376.38 | +0.000 % | 10.202 vs 10.2 | 0.005 | PASS | `native/CGE-005-L.cadl.txt` |
| CGE-009-LL | 1066.43 (tess 1063.30) | 1066.43 | +0.000 % | 1.706 vs 1.7 | 0.007 | PASS | `native/CGE-009-LL.cadl.txt` |
| CGE-009-UR | 1066.43 (tess 1063.30) | 1066.43 | +0.000 % | 1.706 vs 1.7 | 0.007 | PASS | `native/CGE-009-UR.cadl.txt` |

Pass line: bbox within 0.1 mm per axis and volume within 1 %. 13 of 13 PASS; no misses. Notes: (1) the plug mass 1.597 g (density x volume) differs from the repo 1.42 g because the repo value is the print basis (ratio 0.889, `printed_mass.json`), not a geometry difference; volume and bounding box match. (2) CGE-009 taper: built with a Revolve profile (wing.py:728-733), volume 1066.43 equals `dbl_volume_m3()` (1066.43); the 4.8 mm exit hole (wing.py:1432-1436) is NOT modelled, so the native doubler is the uncut tapered sleeve. STEP taper orientation checked: the end with radius 5.3 mm is at part axial -47 for LL and +47 for UR; the native source puts the taper at axial 0 (LL form) or 36 (UR form). (3) FIN-002-L, CGE-005-L, WNG-004-L, WNG-005-L are identical to the R parts about their own origin; the pose differs (mirror), not the body. (4) CGE-005 tilt, FIN-002 axis |y| 383 and the pin positions are placements, not modelled here.

## Workaround tests

| Test | Source (all `native/WORKAROUND_*.cadl.txt`) | Result (response) | Analytic | Verdict |
|---|---|---|---|---|
| a1 offset feature by extrude past + cut back | circle r5 extruded 20 forward (new), then rect 30x30 cut 15 forward, `target: boss` | 1 solid, bbox y -20..-15, exact V 392.699 (HTTP 200) | pi 25 x 5 = 392.699 | WORKS |
| a2 same, with a plate in the same document | plate rect 40 x 5 `new`, boss as a1 | 2 solids, V 8392.699, plate untouched (8000 + 392.699), bbox y -20..0 | 8392.699 | WORKS (the cut hits only its `target`) |
| b0 new extrude `reverse` | rect 20x20, 10, `reverse` | bbox y 0..10, V 4000 | 4000 | WORKS: reverse goes toward +y (forward is -y) |
| b1 cut `reverse` | b0 body, circle r3 cut 4 `reverse` | V 3886.903, bbox y 0..10 | 4000 - 113.097 = 3886.903 | WORKS |
| b2 cut `symmetric` | forward body (y -10..0), circle r3 cut 6 `symmetric` | V 3915.177 | 4000 - pi 9 x 3 = 3915.177 (distance 6 = total, +-3; per-side 6 would give 3830.4) | WORKS, distance is the total |
| b3 cut `reverse` on a forward body | tool y 0..4, body y -10..0 | HTTP 500 `CAD_OCCT_ERROR: OCCT difference failed: the cut removed no material: the tool sits clear of the body ... tool spans ... y -0.0 to 4.0` | tool clear of the body | Expected failure, confirms direction; a cut that removes nothing is an error, not silent |

- Extrude direction on `right_plane` (probe `CGE-010-C_rightplane`, V 265.07): bbox x 0..37.5, y +-1.5, z +-1.5, so forward on `right_plane` runs +x and the sketch (x, y) maps to world (y, z). On `front_plane` forward is -y; reverse is +y.
- Revolve (CGE-009): sketch on `front_plane` with x = radius and y = axial, `new Revolve(s, [0,0,1], 360, {...})` revolves about world z; polygon profiles with parameter expressions build (HTTP 200).

## Classification verdicts

No NATIVE verdict was wrong: every NATIVE part tried built and passed. The NATIVE-EFFORT verdict for CGE-009 (taper in a revolve) is confirmed except for the exit hole, which was not tried. The two untested assumptions of the classification (offset by extrude and cut back; negative-direction cuts) hold.

## Not done

CGE-010-LR/UL/UR (same rod, lengths 12.5 / 12.5 / 13.0 mm from PIN_L, wing.py:720), the remainder of batches 2 and 3, any assembly placement.


# Batch 2 (T-158, 2026-12-08, later)

Same method: preview builds only, nothing stored, no agent route, sources `redesign/qp/A/mechanism/out/T158_data/native/`, responses `redesign/qp/A/mechanism/out/T158_data/build_b2_out.json`, scripts `mk_b2.py`, `cmp_b2.py`, `mk_report2.py`. 21 part builds (HTTP 200) and 8 material probes (7 compile errors, HTTP 500 `CAD_*`, the 8th built). `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical. Extents for axis-aligned parts are compared sorted by size (the native axis order differs from the world axes); the doublers in the tube frame (inverse CAD pose, as batch 1).

## Fix 1: doubler exit hole

Doubler exit hole (fix 1). Repo: radius HOLE_R 2.4 mm at s = +-HOLE_S 18 mm (wing.py:714), cylinder along the tube-frame Z from 4.0 to 7.5 mm on side SIG (wing.py:1434-1435, common.py:90). Native: a revolve (taper) then a cut Extrude of a circle on `right_plane` at axial 29.0 mm (LL) or 7.0 mm (UR), distance 7.5, direction `reverse` (LL, sig -1) or `forward` (UR), `target: body`; it starts at the axis plane because the bore is empty there. Volume reference is the constructor volume minus a quadrature of the same hole (not independent). Native exact volume 1049.73 mm3 (both) = 1066.43 - 16.70, the removed volume from a quadrature of the repo hole geometry (the STEP volume itself cannot be read without a CAD kernel; `T163_data/doubler_hole_step_check.py` (T-163) puts the 72 STEP CARTESIAN_POINTs on the hole in the tube frame: centre s = +-18.000 mm, x = 0.000, distance from the centre 2.382 to 2.400 mm, 4.8 mm wide in both x and s, on the SIG side (z 4.49 to 6.0 mm), for CGE-009-LL and -UR; the "0 STEP points on the hole" text in the `cmp_b2.json` notes is wrong and is not backed by any stored computation. Position and size of the hole in the STEP are therefore confirmed equal to the source numbers (29.0 / 7.0 mm axial, radius 2.4 mm); the built hole was checked only through the removed volume, not by reading its position from the native mesh). `reverse` on a cut works here as in b1.

## Fix 2: printed-part mass (material route)

| Spelling tried on the plug source | Response (HTTP 500 compile errors, not server faults) |
|---|---|
| `{ ..., material: "PETG" }` in Extrude options | `CAD_INVALID_FEATURE_CONTRACT: Extrude option "material" is not supported; use operation, target, direction, and optionally suppressed/tags.` |
| `{ ..., density: 1129.4 }` in Extrude options | same message for "density" |
| `const m = material("PETG", { density: 1129.4 });` | `CAD_BUILD_ERROR: m: Expected a solid for material solid, got string.` (`material` exists as a callable that expects a solid, meaning unclear) |
| `setMaterial(body, {...});` and `body.material = "PETG";` | `CAD_NON_CANONICAL_STATEMENT: Only colorOverride({...});, instance.fix();, and instance.place({...}); expression statements are allowed at the top level.` |
| `colorOverride({ color: "#00ff00", density: 1129.4 });` | `CAD_BUILD_ERROR: colorOverride: unknown appearance option "density".` |
| `new Material({...})` | `CAD_UNKNOWN_FEATURE_CLASS: Unknown feature class "Material".` |
| `const density = parameter(1129.4, 1, 20000, 1);` | builds (HTTP 200) but nothing reads it; the response `massProperties` holds volume, surfaceArea, centerOfMass, unitInertia per part, no mass or density field |

Docs: `docs.davinci-app.com/llms.txt` has no Material page. The v5.0.0 release note says "Added Material objects with a dedicated materials editor, PBR properties, and nested material libraries" (separate objects, not a source-level option), and the Geometry page says mass is stored in grams only for Onshape-linked geometry. The preview route has no way to set a material or density, so a printed part cannot report its printed mass natively; the effective density is recorded in each plug source header and here: plugs 1.42 g / 1257.27 mm3 = 1.1294 g/cm3 (effective density, print with infill; repo mass `redesign/qp/A/cad/amodel/printed_mass.json`, loaded at `common.py:202-208`). Native mass would then be volume x 1.1294 g/cm3 = 1.42 g. Stator/rotor repo masses are PETG 1.27 g/cm3 x volume (wing.py:640, 642), so their effective density is 1.27.

## Parts

| Part | Native exact V (mm3) | Repo V (mm3, from the constructor dimensions) | V diff | Extents native vs STEP (mm, sorted by role) | Max extent diff vs STEP (mm) | Result | Source |
|---|---|---|---|---|---|---|---|
| CGE-009-LL (with exit hole) | 1049.73 | 1049.73 | -0.001 % | [12.0, 11.996, 36.0] vs STEP [12.0, 36.0, 12.0] | 0.004 | PASS | `native/CGE-009-LL_with_hole.cadl.txt` |
| CGE-009-UR (with exit hole) | 1049.73 | 1049.73 | -0.000 % | [11.993, 11.996, 36.0] vs STEP [12.0, 36.0, 12.0] | 0.007 | PASS | `native/CGE-009-UR_with_hole.cadl.txt` |
| CGE-010-LR | 88.36 | 88.36 | +0.000 % | [3.0, 12.5, 2.998] vs STEP [12.5, 3.0, 3.0] | 0.002 | PASS | `native/CGE-010-LR.cadl.txt` |
| CGE-010-UL | 88.36 | 88.36 | +0.000 % | [3.0, 12.5, 2.998] vs STEP [12.5, 3.0, 3.0] | 0.002 | PASS | `native/CGE-010-UL.cadl.txt` |
| CGE-010-UR | 91.89 | 91.89 | +0.000 % | [3.0, 13.0, 2.998] vs STEP [13.0, 3.0, 3.0] | 0.002 | PASS | `native/CGE-010-UR.cadl.txt` |
| CGE-004 | 5380.14 | 5380.14 | -0.000 % | [15.99, 15.996, 114.5] vs STEP [114.5, 16.0, 16.0] | 0.010 | PASS | `native/CGE-004.cadl.txt` |
| GER-002-UR | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-UR.cadl.txt` |
| GER-002-UL | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-UL.cadl.txt` |
| GER-002-LR | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-LR.cadl.txt` |
| GER-002-LL | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-LL.cadl.txt` |
| WNG-009-R | 1120.42 | 1120.42 | -0.000 % | [12.692, 12.696, 18.3] vs STEP [12.7, 18.3, 12.7] | 0.008 | PASS | `native/WNG-009-R.cadl.txt` |
| WNG-009-L | 1120.42 | 1120.42 | -0.000 % | [12.692, 12.696, 18.3] vs STEP [12.7, 18.3, 12.7] | 0.008 | PASS | `native/WNG-009-L.cadl.txt` |
| WNG-010-R | 365.56 | 365.56 | +0.000 % | [11.193, 11.196, 18.0] vs STEP [11.2, 18.0, 11.2] | 0.007 | PASS | `native/WNG-010-R.cadl.txt` |
| WNG-010-L | 365.56 | 365.56 | +0.000 % | [11.193, 11.196, 18.0] vs STEP [11.2, 18.0, 11.2] | 0.007 | PASS | `native/WNG-010-L.cadl.txt` |
| FIN-006-R | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 27.608, 12.534] | 0.866 | MISS | `native/FIN-006-R.cadl.txt` |
| FIN-006-L | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 27.608, 12.534] | 0.866 | MISS | `native/FIN-006-L.cadl.txt` |
| FIN-010-R | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 21.734, 5.236] | 8.164 | MISS | `native/FIN-010-R.cadl.txt` |
| FIN-010-L | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 21.738, 5.239] | 8.161 | MISS | `native/FIN-010-L.cadl.txt` |
| WNG-015-R | 19143.23 | 19143.28 | -0.000 % | [65.75, 72.0, 8.832] vs STEP [65.75, 72.0, 8.831] | 0.001 | PASS | `native/WNG-015-R.cadl.txt` |
| WNG-015-L | 19143.23 | 19143.28 | -0.000 % | [65.75, 72.0, 8.832] vs STEP [65.75, 72.0, 8.831] | 0.001 | PASS | `native/WNG-015-L.cadl.txt` |
| WNG-016 | 21004.43 | 21004.44 | -0.000 % | [65.75, 79.0, 8.832] vs STEP [65.75, 79.0, 8.831] | 0.001 | PASS | `native/WNG-016.cadl.txt` |

Result: 17 of 21 builds PASS (the doublers with hole, CGE-010-LR/UL/UR, CGE-004, GER-002 x4, WNG-009 L/R, WNG-010 L/R, WNG-015 L/R, WNG-016), 4 MISS (FIN-006-R/L, FIN-010-R/L, native equals the constructor but not the seat-trimmed STEP). Volumes equal the constructor volumes (0.000 %); the volume reference is the constructor geometry, not a STEP solid volume. Skipped: WNG-013-L/R (see below). FIN-001-L/R are the T-154 tube (identical about its own origin) and were not rebuilt.

Classification verdicts found wrong or incomplete: (1) FIN-006 and FIN-010 are NATIVE as constructed (native extents equal the constructor, 0.000 mm), but their STEP files are trimmed by `ctx.seat` cuts against other parts (STEP extents 27.61 x 12.53 mm for FIN-006 and 21.73 x 5.24 mm for FIN-010 against 27.78 x 13.40 from the constructor), so they MISS the STEP pass line; they are NATIVE-EFFORT in practice (the seat cuts come from the wing core and clamshell, which stay STEP). (2) WNG-013-L/R were not built: the STEP is cut by the seat to the spar (12 mm hole), the servo-lead slot (R only, electrical.py:1866) and an I2C hole whose position was not read; whether the STEP carries them is not known, so the plate was skipped, not guessed. (3) The `material` callable exists but its meaning is undocumented.

Running total of native parts validated (bbox <= 0.1 mm to STEP, volume <= 1 %): 17 before this batch (4 in T-154, 13 in batch 1) + 15 new in this batch (CGE-010-LR/UL/UR, CGE-004, GER-002 x4, WNG-009 L/R, WNG-010 L/R, WNG-015 L/R, WNG-016) = 32 as first written; corrected by T-163 to 31 distinct parts: the T-154 straight doubler is the same part as CGE-009-LL / UR, so it is dropped (3 T-154 shapes + 11 + 2 doublers + 15 = 31; `T163_data/native_count.md`). The two doublers (LL, UR) are now also validated with the hole. Not validated: FIN-006/010 (4 parts, built, MISS vs STEP) and WNG-013 (2 parts, skipped).
