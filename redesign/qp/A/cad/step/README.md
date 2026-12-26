# Concept A STEP files (current design, D-289 CAD)

**The final whole-aircraft STEP of the build:** [`concept-a-whole.step`](concept-a-whole.step) (27.9 MB, all 137 parts in place, aircraft frame, mm).

| File | What | Size |
|---|---|---|
| [`concept-a-whole.step`](concept-a-whole.step) | Whole aircraft, full detail: 137 parts, 196,504 triangles, 266 bodies | 27.9 MB |
| [`concept-a-whole-lite.step`](concept-a-whole-lite.step) | Whole aircraft, lighter (parts above 400 polygons decimated to 25 %): opens faster, renders in DaVinci | 14.1 MB |
| [`parts/`](parts/) | One STEP per part, named by CAD id (e.g. `CGE-001.step` = hub), 137 files; `step_check.csv` = per-part check | 30.3 MB in all |

**Source:** generated 2026-12-23 from the 3-D model `redesign/site/assets/concept-a.glb` of the D-289 CAD (137 parts). `parts/CGE-006-solid.step` is the one true solid (centre node, for quotes and machining; made by `redesign/qp/A/drawings/make_cut_files_a.py`).
Commands: `tools/davinci_export_meshes.py` (per-part meshes) -> `tools/davinci_step_build.py` (part STEPs, checked with gmsh: bounding box within 0.00002 mm of the model, volume within 0.02 % on the 129 closed parts) -> `tools/blender_decimate_whole.py` + `tools/mesh_to_step.py` (whole aircraft). The DaVinci project "Concept A", branch `concept-a-snapshot-990bce6e`, holds the older D-267 files (129 parts).

**True solids for shop parts (T-339):** `parts/FIN-003-R-solid.step`, `FIN-003-L-solid.step` (root fittings), `FIN-005-R-solid.step`, `FIN-005-L-solid.step` (two 0.5 mm plates each), as well as `CGE-006-solid.step`. Use these, not the faceted files, to quote or cut. Remake with `python -I redesign/qp/A/drawings/make_cut_files_a.py --solids` (checks volume within 0.5 % and box within 0.05 mm of the CAD solid). Bores are drawn at CAD size: the fit rule is on the drawing.

**Open parts that need no true solid:**

| Part | How it is made | Source |
|---|---|---|
| WNG-008 lens caps | Printed from `drawings/out/stl/` | CAD print family |
| MEC-003 pushrods | Bought DuBro 2-56 rod and clevis, Z-bent by hand | D-269 |
| PRP-004 prop adapters | Bought: supplied with the motors | CAD part note |
| WNG-012 cove strip | Bought CF strip, laid up under the skin | BOM T5 |

**Know before you use them:**
- These are **faceted** STEPs (flat faces from the mesh; curved surfaces are triangles), not the parametric solids. Good for viewing, fit checks, measuring and slicing; not for editing features. The parametric source is the Python CAD in `redesign/qp/A/cad/amodel/`.
- 10 parts are not fully closed solids: 7 are open sheets with no closed volume (CGE-003-LL/UR motor cups, CGE-006 centre node, MEC-003-L/R pushrods, WNG-008-LU/RU lens caps) and 3 have some open bodies among closed ones (FIN-005-L/R 22 of 24, PRP-004-UL 5 of 8); see `parts/step_check.csv` (bodies vs closed_bodies). The wing core WNG-001 is 6 closed solids (core segments inside the skin), volume 2,722.9 cm3.
- Wires are not in the STEPs (they are in the GLB). Print files for the printed parts are in `redesign/qp/A/drawings/out/stl/`.
- The repository stores STEP files with Git LFS: install Git LFS before cloning, or download a file from its GitHub page (the "Download raw file" button).
- When the CAD changes, regenerate with the commands above; this folder is the D-289 state.
