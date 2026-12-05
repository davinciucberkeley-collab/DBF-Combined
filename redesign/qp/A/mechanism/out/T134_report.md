# T-134 report: motor cups CGE-003-LL/LR/UL/UR were not manifold solids (fixed)

Status: FIXED in source (one edit, `redesign/qp/A/cad/amodel/wing.py` line 51). Nothing committed; gates, renders, sims, refresh not run.
Tools: no trimesh in this Python; checks use numpy only (`T134_data/stlcheck.py`, `glbcheck.py`) and Blender 4.5.14 with the repo's own `blender_backend.py` (`T134_data/cup_build.py`). Vertices are welded by position (1e-4 mm) the way the GLB / STL readers do.

## 1. Reproduction (before the fix)
The cup builds as ONE shell (1 component) with 0 open edges, but each cup has 2 to 6 non-manifold edges: an edge shared by 4 faces (2 forward + 2 reverse), i.e. two lobes of the solid touching along an edge. The exporter's closedness test counts odd-face edges only, so `_unite` passed it (UNION_FAILURES empty). A manifold check (as dbf-hangar and step_check do) rejects it.

| Source | Cup | open edges | non-manifold edges |
|---|---|---|---|
| concept-a.glb (current) | UR / UL / LR / LL | 0 / 0 / 0 / 0 | 4 / 6 / 4 / 2 |
| rebuild through blender_backend (T134_data/before/cup_result.json) | UR / UL / LR / LL | 0 | 4 / 6 / 4 / 2 |
| drawings/out/stl (shop STLs, older build) | LL / LR / UL / UR | 0 | 4 / 5 / 0 / 5 |

Location: every bad edge lies in the plane y = +3.45 mm of the cup frame (cup frame x, y, z in mm), on the fillet arcs between the sleeve (r 7.9) and the web face, at x -4.8 .. -6.4, |z| 6.03 .. 6.31 (e.g. (-4.943, 3.45, +6.216), (-5.286, 3.45, +6.090), (-6.370, 3.45, -6.106)). In GLB axes (x, z_cup, -y_cup) the same points read y_glb = 3.45 -> third axis -3.45.

## 2. Cause
`redesign/qp/A/cad/amodel/wing.py:51` (`cup_step_loft_sections`, added in 3310868a, D-272 review M1): the sleeve-to-collar loft started at y = 3.5 - 0.05 = 3.45 mm with the section built by `cup_web_loop(xf=CUP_WEB_X, rc=CUP_RO)`. Its two fillet-arc side faces are the same arcs (same centre, radius CUP_FIL = 2 mm, same points) as the two fillet prisms `f_up` / `f_dn` from `cup_fillet_loops(xf=CUP_WEB_X, ro=CUP_RO)` (wing.py:1378-1381), which end at y = 3.5. Over y 3.45..3.5 the loft and the prisms have coincident side faces; the Manifold union welds them into 4-face pinch edges at the y = 3.45 end of the overlap. Not a stub-backend limitation, and not the cut/hole code.

## 3. Fix
One line: first loft section at y = 0.0035 (was 0.0035 - 0.00005). The loft now abuts the fillet prisms end to end at y = 3.5; the dropped 0.05 mm slice was already inside the fillet prisms, the sleeve tube and the web prism (web to y 3.55), so the shape is unchanged. No dimension constant changed, no feature removed, no mesh repair. Diff: `git diff redesign/qp/A/cad/amodel/wing.py` (+5 / -1, comment explains).
Side effect to note: `structures/fea_arm.py:291` reads the same sections for its OCC wires, so the FEA loft now starts 0.05 mm later (inside the fillet-prism region). The cup FEA (T115) was not re-run; the change is negligible but the conductor may want a note.

## 4. Verification (rebuild of the 4 cups through blender_backend, T134_data/after/cup_result.json, STLs in T134_data/after/)
| Cup | watertight (0 open) | non-manifold | components | bbox lo (mm) | bbox hi (mm) | volume mm3 (before -> after) |
|---|---|---|---|---|---|---|
| CGE-003-UR | True | 0 (was 4) | 1 | -12.0, -25.0, -16.5 | 7.9, 23.3, 16.5 | 11782.23 -> 11782.25 |
| CGE-003-UL | True | 0 (was 6) | 1 | same | same | 11782.24 -> 11782.26 |
| CGE-003-LR | True | 0 (was 4) | 1 | same | same | 11782.23 -> 11782.25 |
| CGE-003-LL | True | 0 (was 2) | 1 | same | same | 11782.24 -> 11782.26 |

Bounding boxes before and after are identical to 0.001 mm; signed volume positive (outward winding); `UNION_FAILURES` empty.
Volume: 11,782 mm3 vs 8,660 mm3 at 0281193b. The +3,122 mm3 is the D-272 geometry (web extended to the sleeve mouth y -25, 2 mm fillets for 1 mm, collar OD 14 mm for 11 mm with 10.2 mm bore, transition loft and cone), not an artefact. The shop STLs in drawings/out/stl show 11,801 / 12,093 mm3: they are from a different (older) build than this model, regenerate them.
Mass in the model is unchanged (`wing.py:990` still 4.3 g EST; the build step text says 11.6 g). At PETG 1.27 g/cm3 the drawn volume is 14.96 g. Reported only; not changed. The mass discrepancy (4.3 vs 11.6 vs 14.96 g) deserves a conductor decision (printed_mass.json holds the printed-mass value used elsewhere).

## 5. Other printed parts not closed (report only; GLB check, `T134_data/glb_printed.txt`)
- WNG-008-RU and WNG-008-LU (lens caps, PETG): 0 open, 1 non-manifold edge each in concept-a.glb. Same class as the cups; not fixed (outside the named outputs).
- All other printed parts in the GLB (WNG-003/004/005, WNG-007, WNG-008-RL/LL, WNG-009/010, CGE-007, CGE-008, AVN-008/010/013, MEC-004/008, GER-001, HRN-003/004) are closed and manifold. CGE-006 (listed by my name filter; its material is Al 6061 machined, not printed) also has 1 non-manifold edge.
- Shop STLs in drawings/out/stl (older build, so only indicative): open edges CGE-007-L (6), CGE-007-R (3), WNG-008-LL (2); non-manifold WNG-008-LL (1), WNG-009-L (2), WNG-010-L (1), WNG-010-R (4). These disappear or change with a regenerate; re-check after `drawings`.

## 6. Refresh targets for the conductor
Source changed: `redesign/qp/A/cad/amodel/wing.py`. Per `python -I tools/refresh.py --check` everything downstream is STALE. Needed for this defect: `fingerprint`, `glb` (new concept-a.glb), `viewer_data`, `step` (new step_check.csv, expect `CGE-003-* ... 1,1,1` closed), `drawings` (new print STLs); the 3-D gates (`gate_cad`, `gate_build`, `gate_glb`) re-run on the same sources by policy (geometry is volume-identical so no new interference is expected, but the D-272 pass must be re-confirmed by the conductor); `cad_mass` / `proofs` only because the fingerprint changes. `sims` and `film` are not needed for this fix. Then re-run `python -I redesign/qp/A/mechanism/out/T134_data/glb_printed.py` to confirm the cups read closed in the new GLB, and re-import in dbf-hangar.
