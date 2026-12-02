# Concept A STEP files (current design, D-267)

**The final whole-aircraft STEP of the build:** [`concept-a-whole.step`](concept-a-whole.step) (27.3 MB, all 129 parts in place, aircraft frame, mm).

| File | What | Size |
|---|---|---|
| [`concept-a-whole.step`](concept-a-whole.step) | Whole aircraft, full detail: 129 parts, 192,615 triangles, 253 bodies | 27.3 MB |
| [`concept-a-whole-lite.step`](concept-a-whole-lite.step) | Whole aircraft, lighter (parts above 400 polygons decimated to 25 %): opens faster, renders in DaVinci | 13.6 MB |
| [`parts/`](parts/) | One STEP per part, named by CAD id (e.g. `CGE-001.step` = hub), 129 files; `step_check.csv` = per-part check | 29.8 MB in all |

**Source:** generated 2026-12-01 from the gated 3-D model `redesign/site/assets/concept-a.glb` of DBF-Combined main 990bce6e (D-267: battery tray 29 mm aft travel, strap channels in the wing core; collide_a, a_assembly and collide_glb_a PASS). Replaces the D-266 files of the same day (10 mm tray, no strap channels); the 2026-11-30 files before those had the wing core missing inside |y| 400 mm (D-266).
Commands: `tools/davinci_export_meshes.py` (per-part meshes) -> `tools/davinci_step_build.py` (part STEPs, checked with gmsh: bounding box within 0.00002 mm of the model, volume within 0.5 %) -> `tools/blender_decimate_whole.py` + `tools/mesh_to_step.py` (whole aircraft). The same files are in the DaVinci project "Concept A", branch `concept-a-snapshot-990bce6e`.

**Know before you use them:**
- These are **faceted** STEPs (flat faces from the mesh; curved surfaces are triangles), not the parametric solids. Good for viewing, fit checks, measuring and slicing; not for editing features. The parametric source is the Python CAD in `redesign/qp/A/cad/amodel/`.
- 9 parts are not fully closed solids: 5 are open sheets with no closed volume (CGE-006 centre node, MEC-003-L/R pushrods, WNG-008-LU/RU lens caps) and 4 have some open bodies among closed ones (FIN-005-L/R 22 of 24, PRP-004-UL 5 of 8, WNG-012 5 of 13); see `parts/step_check.csv` (bodies vs closed_bodies). The wing core WNG-001 is 6 closed solids (core segments inside the skin), volume 2,556.7 cm3.
- Wires are not in the STEPs (they are in the GLB). Print files for the printed parts are in `redesign/qp/A/drawings/out/stl/`.
- The repository stores STEP files with Git LFS: install Git LFS before cloning, or download a file from its GitHub page (the "Download raw file" button).
- When the CAD changes, regenerate with the commands above; this folder is the D-267 state.
