# Concept A STEP files (current design, D-264)

**The final whole-aircraft STEP of the build:** [`concept-a-whole.step`](concept-a-whole.step) (25.5 MB, all 129 parts in place, aircraft frame, mm).

| File | What | Size |
|---|---|---|
| [`concept-a-whole.step`](concept-a-whole.step) | Whole aircraft, full detail: 129 parts, 177,628 triangles, 245 bodies | 25.5 MB |
| [`concept-a-whole-lite.step`](concept-a-whole-lite.step) | Whole aircraft, lighter (parts above 400 polygons decimated to 25 %): opens faster, renders in DaVinci | 12.7 MB |
| [`parts/`](parts/) | One STEP per part, named by CAD id (e.g. `CGE-001.step` = hub), 129 files; `step_check.csv` = per-part check | 23.6 MB in all |

**Source:** generated 2026-11-30 from the gated 3-D model `redesign/site/assets/concept-a.glb` of DBF-Combined main be7a25b5 (D-264; exported-model gate `collide_glb_a.py` PASS: 0 clashes, 0 unseated wire ends, all 15 wires).
Commands: `tools/davinci_export_meshes.py` (per-part meshes) -> `tools/davinci_step_build.py` (part STEPs, checked with gmsh: bounding box within 0.00002 mm of the model, volume within 0.5 %) -> `tools/blender_decimate_whole.py` + `tools/mesh_to_step.py` (whole aircraft). The same files are in the DaVinci project "Concept A", branch `concept-a-snapshot-be7a25b5`.

**Know before you use them:**
- These are **faceted** STEPs (flat faces from the mesh; curved surfaces are triangles), not the parametric solids. Good for viewing, fit checks, measuring and slicing; not for editing features. The parametric source is the Python CAD in `redesign/qp/A/cad/amodel/`.
- 6 thin parts are open sheets with no closed volume (CGE-006 centre node, MEC-003-L/R pushrods, WNG-008-LU/RU lens caps, WNG-012 cove strip), see `parts/step_check.csv`.
- Wires are not in the STEPs (they are in the GLB). Print files for the printed parts are in `redesign/qp/A/drawings/out/stl/`.
- The repository stores STEP files with Git LFS: install Git LFS before cloning, or download a file from its GitHub page (the "Download raw file" button).
- When the CAD changes, regenerate with the commands above; this folder is the D-264 state.
