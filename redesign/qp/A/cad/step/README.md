# Concept A STEP files (current design, D-272)

**The final whole-aircraft STEP of the build:** [`concept-a-whole.step`](concept-a-whole.step) (27.7 MB, all 134 parts in place, aircraft frame, mm).

| File | What | Size |
|---|---|---|
| [`concept-a-whole.step`](concept-a-whole.step) | Whole aircraft, full detail: 134 parts, 194,585 triangles, 270 bodies | 27.7 MB |
| [`concept-a-whole-lite.step`](concept-a-whole-lite.step) | Whole aircraft, lighter (parts above 400 polygons decimated to 25 %): opens faster, renders in DaVinci | 13.9 MB |
| [`parts/`](parts/) | One STEP per part, named by CAD id (e.g. `CGE-001.step` = hub), 134 files; `step_check.csv` = per-part check | 31.9 MB in all |

**Source:** generated 2026-12-03 from the gated 3-D model `redesign/site/assets/concept-a.glb` at the D-272 design (FC on Sorbothane strips, 134 parts; collide_a, a_assembly and collide_glb_a PASS) and confirmed unchanged by `python -I tools/refresh.py --only step` on 2026-12-05. Replaces the D-267 files of 2026-12-01 (129 parts).
Commands: `tools/davinci_export_meshes.py` (per-part meshes) -> `tools/davinci_step_build.py` (part STEPs, checked with gmsh: bounding box within 0.00002 mm of the model, volume within 0.5 %) -> `tools/blender_decimate_whole.py` + `tools/mesh_to_step.py` (whole aircraft). The DaVinci project "Concept A", branch `concept-a-snapshot-990bce6e`, holds the older D-267 files (129 parts).

**Know before you use them:**
- These are **faceted** STEPs (flat faces from the mesh; curved surfaces are triangles), not the parametric solids. Good for viewing, fit checks, measuring and slicing; not for editing features. The parametric source is the Python CAD in `redesign/qp/A/cad/amodel/`.
- 13 parts are not fully closed solids: 9 are open sheets with no closed volume (CGE-003-LL/LR/UL/UR motor cups, CGE-006 centre node, MEC-003-L/R pushrods, WNG-008-LU/RU lens caps) and 4 have some open bodies among closed ones (FIN-005-L/R 22 of 24, PRP-004-UL 5 of 8, WNG-012 5 of 13); see `parts/step_check.csv` (bodies vs closed_bodies). The wing core WNG-001 is 6 closed solids (core segments inside the skin), volume 2,556.0 cm3.
- Wires are not in the STEPs (they are in the GLB). Print files for the printed parts are in `redesign/qp/A/drawings/out/stl/`.
- The repository stores STEP files with Git LFS: install Git LFS before cloning, or download a file from its GitHub page (the "Download raw file" button).
- When the CAD changes, regenerate with the commands above; this folder is the D-272 state.
