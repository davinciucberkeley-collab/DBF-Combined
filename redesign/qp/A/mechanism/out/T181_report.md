# T-181: second attempt at the five open shapes (2026-12-09)

Method as T-179: preview builds only (session POST to open, DELETE to close), nothing stored, no agent route, token read from `.env` by `run.py` only. **6 preview POSTs of 30** (no 429, no 401; two HTTP 500 `CAD_OCCT_ERROR`, both from the fused-build attempts). `GET /usage` before and after each run: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13Z, identical every time (the asOf date is stale, so this shows no charge but cannot prove none). Part A used no DaVinci calls: it ran in memory in gmsh/OpenCASCADE (the kernel `hub_body.py` already uses; already installed, nothing installed), calling the repo's own `hub_body._build` and the constructor numbers in `electrical.py`, `wing.py`, `common.py`, read-only. Pass rule as before: exact volume within 0.1 %, extents within 0.05 mm against the repo STEP. Files: `T181_data/` (`README.md`, `occ_common.py`, `a2_trims.py`, `a3_standin.py`, `a4_step.py`, `mk181.py`, `run.py`, `cmp.py`, `native/*.cadl.txt`, `build_in*.json`, `build_out_r1..r3.json`, `a2_trims.json`, `a3_standin.json`).

## Result
| Part | Version | Native exact V (mm3) | Reference V (mm3) | V diff | Extents diff (mm) | Result | Note |
|---|---|---|---|---|---|---|---|
| HRN-004-UR | slabs as disjoint bodies, octagon sleeve taken out of every slab | 825.507 | 825.496 (STEP) | +0.0014 % | 0.000 | PASS | 22 solids (STEP: 1) |
| HRN-004-UL | same | 607.114 | 607.050 | +0.0105 % | 0.000 | PASS | 22 solids |
| HRN-004-LR | same | 779.434 | 779.415 | +0.0024 % | 0.000 | PASS | 22 solids |
| HRN-004-LL | same | 997.827 | 997.894 | -0.0067 % | 0.000 | PASS | 22 solids |
| HRN-004-UR fused (r2 same-polygon cut-back; r3 plain-rectangle cut-back) | one body | - | 825.496 | - | - | NOT BUILT | r2: 500 `CAD_OCCT_ERROR` cut torn. r3: cut error gone, 500 union failed (B.2) |
| CGE-006 centre node | true circles (T-179 build) | 13645.239 | 13646.923 (STEP facets sewn to a solid, A.1) | -0.012 % | 0.012 | PASS | the voxel number 13460.7 was the outlier (+1.37 %), not the native build |
| FIN-004-R | T-179 build with shoe notches | 109028.907 | 109049.698 | -0.019 % | 0.014 | PASS on volume and extents | 1 native solid against 2 STEP bodies: see A.2, cause not found |
| WNG-012 | - | - | 84.718 (STEP) | - | - | KEEP AS STEP | A.2 / C |

## A.1 CGE-006 reference volume
The STEP is 350 separate planar faces, not sewn, so no closed volume is stored. Reading the faces in gmsh and joining vertices within 0.0001 mm gives a triangle surface in which every directed edge has an opposite (0 open edges; 4 edges used twice in the same direction, so a few non-manifold edges remain). Signed volume 13646.923 mm3 (the same at tolerances 0.001 and 0.01 mm). The sheets do close. This is a faceted solid of the repo mesh, not an exact one. Native 13645.239 is -0.012 % from it. Not run: the constructor's own OCC solid (the node is drawn from several shapes and cut features; the faceted STEP is the shape the pass rule uses).

## A.2 HRN-004 trim attribution (hub frame, mm3; OCC; electrical.py order: seat CGE-001, then CGE-002, then CGE-009)
| Station | As constructed | After CGE-001 hub outer body | After CGE-001 tray pad flange box | After CGE-002 tube (solid r 5.0) | After CGE-009 doubler (solid r 6.0) | STEP | Final vs STEP |
|---|---|---|---|---|---|---|---|
| UR | 849.781 | 825.496 (-24.285) | 825.496 (0) | 825.496 (0) | 825.496 (0) | 825.496 | -0.000 |
| UL | 631.381 | 607.096 (-24.285) | 607.096 (0) | 607.096 (0) | 607.096 (0) | 607.050 | +0.046 (0.008 %) |
| LR | 803.701 | 779.416 (-24.285) | 779.416 (0) | 779.416 (0) | 779.416 (0) | 779.415 | +0.001 |
| LL | 1022.101 | 997.816 (-24.285) | 997.816 (0) | 997.816 (0) | 997.816 (0) | 997.894 | -0.078 (0.008 %) |

Reading: the whole 24.285 mm3 is taken by the hub outer body; after it the tube, doubler and pad flange remove nothing (their own overlap with the bare conduit was not measured separately). Seats were applied as the model does (each guest shape as its solid envelope; the doubler fills to a plain cylinder). The removed piece is bounded by 8 plane faces only (OCC type Plane), so no fillet is involved: the hub surface at the conduit is the octagonal sleeve (apothem 7.0 mm, `SLV_R`; flats plus 45 degree faces; tilted 34.38 degrees), one body, UR bbox in hub frame x -9.7..-3.0, y 8.26..13.88, z 13.64..17.75. The sharp octagonal sleeve alone gives the same 24.285; a square sleeve (no 45 degree faces) removes 39.168 and misses the STEP by -1.5 to -2.4 %. OCC smooth surfaces against the faceted STEP explain the 0.008 % residuals.

FIN-004-R: the two STEP bodies are mirror halves at z -193.701..-13.225 and +13.225..+193.701, 54524.853 and 54524.845 mm3 (sum 109049.698 = the STEP volume). They do not touch (26.45 mm gap in z, common volume 0). So the native "1 solid" with the same extents and volume has different connectivity (something thin joins the halves); the cause was not found.

## B. HRN-004 native routes
1. Trim tools as stand-ins: done, passes (`mk181.py`, `native/HRN-004-*.trim8.cadl.txt`). The octagon needs no tilted prism: at fixed x its section is the rectangle |t| <= min(7, 7 sqrt2 - |x - xa|), |s| <= 32, a rotated rectangle in y-z. Each slab of the T-179 slab list is cut at its mid x by that rectangle in 2-D (shapely) before posting, and the chamfer zone is split into 8 sub-slabs per side. Tube and doubler need no stand-in (they remove 0). Residual of the stand-in against the true octagon: 24.261 against 24.285 mm3 (0.003 % of the part); the 45 degree faces are a staircase of about 0.4 mm steps. The hub fillets are not involved.
2. Fused solid: not achieved. Tried on UR: (a) r2, T-179's same-polygon cut-back plus the trims: 500 `CAD_OCCT_ERROR` cut torn (tool faces coincide with the 0.6 mm wall faces). (b) r3, cut-back tool replaced by one plain rectangle covering the whole section (safe because nothing else exists at smaller |x| at that step): this change removed the cut error. The next step then failed, `CAD_OCCT_ERROR` union: a slab ending exactly on its neighbour's face will not weld (message: size the feature to overrun the surface). (c) overrun of 0.05 / 0.1 / 0.2 mm, numerically only (no POST): +8 / +16 / +32 mm3 (+1 %, +2 %, +4 %) because neighbour sections differ, and it fills the bore, so it cannot pass. Outer-first with one bore cut was not built: the bore is not one section along one axis, so it needs the same range cuts.
3. Result: HRN-004 passes as 22 disjoint touching solids per station, not as the STEP's single solid.

## C. WNG-012
Not rebuilt. The STEP has 5 closed bodies and 8 open sheets (gmsh). The closed ones are four end pieces at y -400..-393.515, -372.485..-339, +339..+372.486, +393.515..+400 (12.398, 29.957, 29.965, 12.398 mm3, sum 84.718 = the STEP volume; 10 to 14 faces each; mean section 1.9 / 0.89 mm2 against the nominal 3 mm2) plus one sliver of 0.0002 mm3. The inboard 678 mm (y -339..+339) is cut away entirely and the pieces are not constant-section prisms. The constructor strip (3 mm2 x 800 mm = 2400 mm3) is cut by about 25 guests (`wing.py:1285-1295`: HWC, spar WNG-002, CGE-004/005/006/007, FIN-002/005/009, AVN-006, MEC-001, CGE-008, HRN-003, WNG-013, plies WNG-014); those guests were not built, so there is no per-guest table and nothing was attributed.

## D. Classification
| Shape | Final word |
|---|---|
| HRN-004 (all four) | native PASS as 22 disjoint solids each (volume within 0.011 %, extents 0.000); stated gaps: not one fused solid, staircase on the 45 degree sleeve faces |
| CGE-006 | native PASS (-0.012 % against the sewn STEP, extents 0.012); the old voxel reference was off by 1.4 % |
| FIN-004-R | native PASS on volume and extents; stated gap: 1 solid against 2 STEP bodies, cause not found |
| WNG-012 | keep as STEP: 8 of 13 bodies are open sheets and the closed pieces are cut by guests that are not native |

## Not done
WNG-012 per-guest attribution; the constructor's own OCC solid for CGE-006; the cause of FIN-004 1 against 2 bodies; a fused HRN-004; 24 of the 30 POSTs unused. No dimension or pass line was adjusted.
