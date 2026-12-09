# T-179: five remaining shapes, native preview builds (2026-12-09)

Method as T-175: preview builds only, nothing stored, no agent route, token read from `.env` by `run.py` only. **7 preview POSTs** of 40 (one of them, the second HRN-004 run, came back 401 Unauthorized with no body of use; no 429, no 5xx except one CAD compile error). `GET /usage` before and after every run: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13Z, identical (the asOf date is stale, so this shows no charge but cannot prove none). Pass rule: exact volume (`massProperties.volume`) within 0.1 % of the repo STEP volume, extents within 0.05 mm. Files: `T179_data/` (`mk179.py` AVN-008, `mk_hrn.py`, `mk_misc.py`, `native/*.cadl.txt`, `build_out_r1..r5.json`, `cmp.py`, `README.md`).

## Result
| Part | Version | Native exact V (mm3) | STEP V (mm3) | V diff | Extents diff (mm) | Result | Cause / note |
|---|---|---|---|---|---|---|---|
| AVN-008 bay cover | no circles in the part | 11762.747 | 11762.716 | +0.0003 % | 0.000 | PASS | one solid. Native frame x = repo x - 114.3 so that the aft-wall antenna slots can be cut from the origin plane |
| FIN-004-R fairing, tube slot + ring disc + rib groove only | true circle | 109209.720 | 109049.698 | +0.147 % | 0.014 | MISS | the GER-001 shoe-ring notches at both ends were not in this source |
| FIN-004-R fairing, plus shoe-ring end notches | true circle | 109028.907 | 109049.698 | -0.019 % | 0.014 | PASS | 48-gon not needed. Native reports 1 solid, the STEP has 2 bodies (groove split); volume agrees, the body count difference is not explained |
| CGE-006 centre node | true circle | 13645.239 | — (STEP is open sheets) | — | 0.012 | extents PASS, volume not checkable | repo drawn volume by voxel sum (`wing.py:360 cn_volume_m3`, pitch 0.2 mm) is 13460.7 mm3; native is +1.37 % against it, cause not found (not adjusted). Not a pass or miss against the STEP |
| HRN-004-UR hub conduit, as constructed (11 disjoint slabs) | n/a | 849.769 | 825.496 | +2.94 % | 0.000 | MISS | the native build matches the numeric as-constructed volume 849.781 to -0.001 %. The STEP is the conduit after three seat trims (CGE-001 hub, CGE-002 arm tube, CGE-009 doubler, electrical.py:591-597); trims remove 24.3 mm3 (UR) and 24.2 to 24.3 for the other three |
| HRN-004-UR, fused as one solid (22 steps) | n/a | — | 825.496 | — | — | NOT BUILT | HTTP 500 `CAD_OCCT_ERROR`: "the cut left a body that is not a valid solid ... tool surface running nearly parallel to a face of the body a small distance away" (cut-back of hollow slabs, 0.6 mm walls) |
| HRN-004-UL / LR / LL | | — | 607.050 / 779.415 / 997.894 | — | — | NOT BUILT | sources generated (`native/HRN-004-*.cadl.txt`), same method as UR, numeric as-constructed 631.381 / 803.701 / 1022.101 (diff to STEP 24.3 each); not posted (UR shows the same miss cause); a 401 stopped the one attempt |
| WNG-012 cove strip | | — | 84.718 | — | — | NOT BUILT | constructed 4-point prism is 2400 mm3 (3 mm2 x 800 mm); the STEP keeps 3.5 % of it, in 13 bodies, after seats with about 25 guest parts (`wing.py:1285-1295`, plies WNG-014); those guests are not in native form, so no honest reconstruction. The STEP shows no cut we can attribute to one part |

HRN-004 trims cannot be reproduced: the hub CGE-001 is an OCC mesh body with fillets (`hub_body.py`) and the arm tube lies at 34.4 degrees (a native circle cannot be extruded off the origin planes), so the hub-conduit pass line is out of reach with the current language.

## New language findings
1. Offset-in-y or offset-in-x slabs work with "add [0,b] then cut back [0,a] with the same polygon", provided slabs are processed in decreasing a and anything that overlaps the cut-back region is added afterwards (the thin roof band of AVN-008 last). Passed on AVN-008 (+0.0003 %) and the FIN-004 end slabs.
2. Moving the native origin makes a thin feature at an offset reachable by a symmetric extrude from an origin plane (AVN-008 antenna slots, 0.4 mm wall at x 114.3).
3. A chain of cut-backs on hollow 0.6 mm wall slabs fused into one body fails with `CAD_OCCT_ERROR` (invalid solid, near-parallel tool and body faces). Building each slab as its own "new" body (11 solids) works and the volumes add exactly.
4. A polygon with a hole built as outer plus inner polygon consts in one sketch works on right_plane too (HRN-004).
5. `shapely` is not installed by default; installed with pip for the 2-D decomposition (dev tool only).
6. Extents from the response are tessellated (0.012 to 0.014 mm short on circles), inside the 0.05 mm line.

## What remains
HRN-004 (four, fused and trimmed), WNG-012, and the CGE-006 voxel difference. CGE-006 reference volume needs the STEP converted to solid, or the repo model volume by a non-voxel route.
