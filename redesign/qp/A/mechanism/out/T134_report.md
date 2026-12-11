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

## Follow-up (importer rejects the part: fixed)

### What the importer consumes
`dbf-hangar/core/hangar/importers/_dbf_dump.py` runs OUR headless build (stub backend, `build_all.build`) and dumps every component's body list (prism / revolve / loft, metres) plus cuts as JSON. `dbf_geometry.part_mesh` rebuilds each BODY itself (`_prism` via manifold3d extrude; `_revolve` and `_loft` as trimesh meshes with its own cap triangulation, SEG 48), checks each body with manifold3d (`_boolean`, line 177: "input is not manifold" when any body's `Manifold.status()` is not NoError), unions the bodies, subtracts the cuts. It does NOT read the GLB for this; the GLB (`_glb_fallback`, dbf.py:194, merge_vertices + fill_holes) is only used after a rebuild failure and is fragile: it also fails for CGE-008 (a closed part in the GLB) and for the cups with the GLB closed under a 1e-4 mm weld, because glTF float32 vertices do not merge at trimesh's default tolerance. Not a defect of ours; once the rebuild works it is never used.
Reproduced read-only with the hangar venv, outputs in a temp dir outside both repos: `T134_data/hangar_check.py` on a dump made by `_dbf_dump.py`.

### Cause
Body 10 of every cup, the loft `sleeve-to-collar transition 1.5 mm` (D-272 review M1), is not a manifold input: its start cap has 3 open edges at (x -7.85, y 3.5, z 0 / +-4.012). Section a, `cup_web_loop(xf=CUP_WEB_X, rc=CUP_RO)`, has a circle of radius rc - e = 7.85 mm and a closing line at x = xf - e = -7.85 mm: the circle touches the line at one point (-7.85, 0), so the outline is self-touching, and the importer's cap triangulation of it leaves open edges. All four cups fail identically (LL is only the first the importer reports; LR / UL / UR fail the same way; the face-count difference in step_check is the mirror / merge order, not a different defect). The Blender backend passed because its cap is a single n-gon tessellated by Blender, and `_unite` tests parity (odd-face edges) only, and the self-touch is hidden by the union. The 3.45 -> 3.5 change of the first follow-up was a separate real defect (coincident fillet faces, 2-2 edges) and stays; this one was present since 3310868a and is the importer-only failure. No sliver, no mirror winding issue (LL/UR and LR/UL differ only by 2 mm3 from placement of the cuts).

### Fix
`redesign/qp/A/cad/amodel/wing.py`: `cup_web_loop` gains an optional `e_circ` (default = e, so every other caller, incl. the FEA, is unchanged; ~line 87-100); `cup_step_loft_sections` (line ~51) calls it with `e_circ=0.0001` for section a, so the circle is inset 0.1 mm (r 7.80, was 7.85) and the outline is simple. Shape effect: the loft's start section circle moves 0.05 mm inward inside the sleeve / cone ring (cone r 7.82-7.85 at y 3.5 already covers it); volume change < 0.05 mm3; bounding box unchanged; no constant changed. `structures/fea_arm.py` reads the same loft sections (0.05 mm inward, negligible; FEA not re-run).

### Verification, both paths (no gates, no refresh)
| Part | Importer path: `part_mesh` (hangar venv, fresh `_dbf_dump`) | vol mm3 | Blender-backend path (`cup_build.py`, after2) |
|---|---|---|---|
| CGE-003-LL | OK, watertight, all 12 bodies manifold | 11782.29 | 0 open, 0 non-manifold, bbox (-12,-25,-16.5)..(7.9,23.3,16.5), vol 11782.28 |
| CGE-003-LR | OK | 11780.37 | 0 / 0, same bbox, 11782.28 |
| CGE-003-UL | OK | 11780.37 | 0 / 0, same bbox, 11782.29 |
| CGE-003-UR | OK | 11782.29 | 0 / 0, same bbox, 11782.28 |
Importer volumes differ from the Blender ones by 2 mm3 (SEG / cut tessellation); both are the D-272 solid (before: importer could not build it). Importer bounding boxes: LL (-100.8,-252.04,-182.295)..(-76.605,-198.759,-133.071), LR (-87.8,202.03,-177.71)..(-63.605,255.18,-128.293), UL, UR mirrored. Cup local bbox from the Blender path is identical to before the follow-up (0.001 mm).
Other known-open parts through the importer function as they are: WNG-008-LU OK (vol 2913.31), WNG-008-RU OK (2913.31), CGE-006 OK (13660.53). All three are accepted; not changed.
GLB timestamp: `concept-a.glb` is 2026-12-05 06:56, after the first fix (06:10) and closed for the cups in a numpy check, so the failing path was never the GLB, only the fallback after the rebuild error.
dbf-hangar: untouched (git status clean there); `plane import dbf` not run; the dump went to a temp folder.

### Refresh targets
Source changed again (wing.py). Conductor: `fingerprint`, `glb`, `viewer_data`, `step`, `drawings`, the 3-D gates (`gate_cad`, `gate_build`, `gate_glb`, same policy), `cad_mass`/`proofs` as downstream; then retry `plane import dbf`. Quick pre-check without refresh: `T134_data/hangar_check.py` on a fresh dump.
