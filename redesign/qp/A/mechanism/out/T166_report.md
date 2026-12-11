> READ FIRST (conductor, 2026-12-09, review m-1): the volume table below and two sentences in this body are WRONG (they compare the tessellated stored volume with exact volumes; 1.2572654e-06 m3 is the exact volume, and the stored compile equals the preview's tessellated volume, it is not coarser). They are kept as the builder wrote them; the corrected comparison is in the conductor note at the end.

# T-166 read-back after the density entry and editor compiles

GET only, 41 calls plus 2 usage calls, all HTTP 200, no 429, no 5xx. Script `T166_data/run.py`; raw responses `T166_data/material.json`, `plug.json`, `parts_raw.json`, `usage.json`; table `T166_data/table.md`. Token not printed or written (grep of all outputs: 0 hits).

## Usage
Before and after identical: 49.060351 USD, 1093 events.

## Material 4395d28c (branch native-probe-2026-12-04)
`modifiedAt` 1796807571333 (was 1796798505539, so it was edited). Density-like values:
- `properties.density` = 1129.4 (the earlier API-written value; no unit string).
- `physicalProperties.density` = 1129.4 (NEW top-level object, the field the editor wrote; no unit string).
- `description` text still says "(unit of properties.density assumed kg/m3)", my earlier text, not an API unit.
No unit field anywhere in the material, so kg/m3 is still inferred, not read. Both keys hold the same 1129.4, so they cannot be told apart by value; `physicalProperties` is the new one (the API write only ever created `properties`). The editor also left `properties.density` in place.

## Plug WNG-003-C (geometry 440ec1d6, same branch)
The object GET returns NO `appliedMaterial` and NO `massProperties`; those only came from the preview build response. Stored object unchanged since the earlier compile (`modifiedAt` 1796798602604): `resolvedValues.volume` = 1.2551821445408374e-06 m3 (1255.18 mm3), `needsRecompile` false, no mass or density field. So the 1.42 g check cannot be done from the stored object. Arithmetic only, not an API value: 1.2551821e-06 m3 x 1129.4 kg/m3 = 1.4177e-03 kg = 1.418 g (with the preview tessellation 1.2572654e-06 m3: 1.420 g). Both are about 1.42 g, but the API did not return a mass. Not checked: a fresh preview build of the plug now that density is set (not allowed, no builds).

## 39 stored parts (branch native-parts-2026-12-09)
All 39 GET HTTP 200. Compiled (have `needsRecompile` false and `resolvedValues` with volume and boundingBox; no `massProperties` key on any): 4 of 39 (WNG-002, CGE-002-A, WNG-003-C, FIN-010-L). The other 35 have neither field (stored, not compiled). Stored volume is in m3 in the API, converted to mm3 here.

Preview volume source: the `expected_V_mm3` field in `T164_data/t164_results.json`, which `T164_data/store.py` takes from the T-154 tube formulas (analytic, not a build result: WNG-002, CGE-002, FIN-001), `T158_data/cmp_b1.json` / `cmp_b2.json` and `T161_data/cmp.json`. WNG-003-C etc. (1257.265) is a T-158 preview build volume; FIN-010 (2178.94) is the T-161 integration of repo dimensions (not a build).

| part id | compiled | stored vol mm3 | preview/ref vol mm3 | diff % | pass (0.1 %) |
|---|---|---|---|---|---|
| WNG-002 | y | 32775.25 | 32829.64 | -0.1657 | FAIL |
| CGE-002-A | y | 15596.25 | 15622.13 | -0.1657 | FAIL |
| CGE-002-B | n | absent | 15622.13 | n/a | n/a |
| FIN-001-L | n | absent | 18255.79 | n/a | n/a |
| FIN-001-R | n | absent | 18255.79 | n/a | n/a |
| WNG-003-C | y | 1255.18 | 1257.27 | -0.1657 | FAIL |
| WNG-004-R | n | absent | 1257.27 | n/a | n/a |
| WNG-004-L | n | absent | 1257.27 | n/a | n/a |
| WNG-005-R | n | absent | 1257.27 | n/a | n/a |
| WNG-005-L | n | absent | 1257.27 | n/a | n/a |
| FIN-002-R | n | absent | 16248.32 | n/a | n/a |
| FIN-002-L | n | absent | 16248.32 | n/a | n/a |
| CGE-010-C | n | absent | 265.07 | n/a | n/a |
| CGE-010-LL | n | absent | 91.89 | n/a | n/a |
| CGE-005-R | n | absent | 6376.38 | n/a | n/a |
| CGE-005-L | n | absent | 6376.38 | n/a | n/a |
| CGE-009-LL | n | absent | 1049.73 | n/a | n/a |
| CGE-009-UR | n | absent | 1049.73 | n/a | n/a |
| CGE-010-LR | n | absent | 88.36 | n/a | n/a |
| CGE-010-UL | n | absent | 88.36 | n/a | n/a |
| CGE-010-UR | n | absent | 91.89 | n/a | n/a |
| CGE-004 | n | absent | 5380.14 | n/a | n/a |
| GER-002-UR | n | absent | 5940.00 | n/a | n/a |
| GER-002-UL | n | absent | 5940.00 | n/a | n/a |
| GER-002-LR | n | absent | 5940.00 | n/a | n/a |
| GER-002-LL | n | absent | 5940.00 | n/a | n/a |
| WNG-009-R | n | absent | 1120.42 | n/a | n/a |
| WNG-009-L | n | absent | 1120.42 | n/a | n/a |
| WNG-010-R | n | absent | 365.56 | n/a | n/a |
| WNG-010-L | n | absent | 365.56 | n/a | n/a |
| WNG-015-R | n | absent | 19143.23 | n/a | n/a |
| WNG-015-L | n | absent | 19143.23 | n/a | n/a |
| WNG-016 | n | absent | 21004.43 | n/a | n/a |
| FIN-006-R | n | absent | 2868.79 | n/a | n/a |
| FIN-006-L | n | absent | 2868.79 | n/a | n/a |
| FIN-010-R | n | absent | 2178.94 | n/a | n/a |
| FIN-010-L | y | 2191.84 | 2178.94 | +0.5922 | FAIL |
| WNG-013-R | n | absent | 1584.43 | n/a | n/a |
| WNG-013-L | n | absent | 1587.75 | n/a | n/a |

Compiled parts: bounding boxes WNG-002 11.996 x 950.000 x 11.993 mm; CGE-002-A 9.997 x 552.520 x 9.994 mm; WNG-003-C 9.797 x 20.000 x 9.794 mm; FIN-010-L 105.750 x 21.738 x 5.239 mm.

Result: 0 of 39 pass; 4 compiled, 35 not compiled. Three tube parts are 0.1657 % low against the reference (identical ratio, consistent with the engine's tessellated circle against the exact tube area; the plug preview build 1257.265 was also an exact-formula-like value, so the stored compile uses coarser tessellation than the preview). FIN-010-L stored is +0.59 % high against the T-161 integration (that reference is not independent; cause not investigated). I did not decide whether 0.1 % should be loosened for tessellation.

## Not checked
Mass anywhere (no mass field returned); the 35 uncompiled parts; whether parts import the material (only the plug source does); a rebuild with the new density; unit of density.

## Conductor note, 2026-12-09: the volume comparison above used the wrong reference

The stored objects return only `resolvedValues.volume`, which is the tessellated (mesh) volume (docs/integration/davinci-native-rebuild.md, the paragraph on the two volume fields). The table above compares it with exact volumes, so every row reads FAIL. Compared like for like, against the tessellated volume of the validated preview builds:

| Part | Stored, compiled (mm3) | Preview build, tessellated (mm3) | Source of the preview value |
|---|---|---|---|
| WNG-003-C | 1255.18 | 1255.1821 | `T158_data/build_b1_out.json`, `resolvedValues.volume` |
| FIN-010-L | 2191.84 | 2191.8423 | `T161_data/build_out.json`, `resolvedValues.volume` |

Both stored copies equal their preview builds to the digits returned. The preview builds' exact volumes (`massProperties.volume`, 1257.27 and 2178.94 mm3) are the ones T-158 / T-161 validated against the repo CAD. WNG-002 and CGE-002-A show the same -0.1657 % as the plug against the exact tube formula (same circle tessellation); their preview tessellated values were not looked up here, so they are consistent, not confirmed. 35 of 39 objects are not compiled yet.

Material: the editor stores the density at top-level `physicalProperties.density` (1129.4, no unit string returned); the earlier API-written `properties.density` is a different key and is not what the build reads. Whether a build now returns a mass is T-167.
