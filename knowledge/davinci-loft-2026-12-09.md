# Loft in DaVinci's native CAD language: what works, what does not (T-176 scout)

Scout, 2026-12-09. Options study only: nothing is picked. Layout follows the other 2026-12-09 knowledge files (knowledge/TEMPLATE-approaches.md does not exist in this repo, so none was used; blocked field: none, the layout is the same as its neighbours). "not found" = not found or not checked. All trials were preview builds (data-plane session, POST preview, DELETE close); nothing stored, no branch written, no agent route. Evidence: `redesign/qp/A/mechanism/out/T176_data/` (inputs `in1..in6.json`, full responses `out1..out6.json`, runner `run.py`, status `README.md`).

## Bottom line (plain)
1. A loft between two PARALLEL sections was not found in 27 trials; no way found, not documented, questions to DaVinci open (corrected 2026-12-09 after review T-185): was 'cannot be made today'). Untested routes (section 7): editor-side (browser) construct tools, `importPart` of a rotated sketch geometry, non-degenerate 3-section lofts, loft option names, the 4.x and about 20 other release notes, the API reference; trial 20 (`front_plane.origin`) compiles and was not followed up. Single-trial claims: perpendicular loft (trial 15), intersect frustum (22), revolve (23), airfoil stack (26, 27); 'second argument ignored' rests on 4 trials of one source form. A sketch can sit only on `front_plane`, `top_plane` or `right_plane` (all through the origin) and every way I tried to move a plane was ignored or refused. Two sections on parallel planes therefore land on the same plane and the loft has volume 0.
2. A loft between sections on NON-PARALLEL origin planes does work and gives a correct solid. `loft([s, s2])` with s on `front_plane` and s2 on `top_plane` (20 x 20 square at z 20..40, 20 x 20 square at y 20..40) gave volume 12000 mm3; my hand calculation (quadrilateral area 600 x 20 mm) is 12000. This does not give parallel sections, so it does not make airfoil lofts, tapers or WNG-006-R.
3. Workarounds measured on the 20 mm to 10 mm square frustum, 30 mm high (exact 7000 mm3): intersect of two trapezoid prisms 7000.0 (0 error, exact); stacked extrudes with 10 steps -0.036 %, 30 steps -0.004 %. A circular frustum by revolve is 5497.787 (exact 5497.787). A closed-spline airfoil tapered 100 to 50 mm chord over 200 mm by 20 stacked extrudes: -0.096 % volume, tip extents short by the step size.
4. No public page documents the CAD language, planes or loft. The docs site describes geometry as "CadQuery code" while the compiler is a different language. The only way to settle it is to ask DaVinci's developers (questions in section 5).

## 1. What the documentation says (read 2026-12-09)
Index read: https://docs.davinci-app.com/llms.txt (about 330 entries; no entry titled sketch, plane, loft, sweep, shell, or CAD language).
- https://docs.davinci-app.com/pages/modeling/objects/geometry.md: "Geometry objects define 3D geometric shapes using CadQuery code." and "The CadQuery code that defines the geometry." No code blocks, no sketch, plane, loft, extrude text.
- https://docs.davinci-app.com/pages/modeling/objects/assembly.md: "Assembly objects combine multiple geometry objects together with positional and rotational transformations." Nothing on code, importPart or place.
- https://docs.davinci-app.com/pages/modeling/objects/code.md: Python code objects (physics_utils, beam examples); nothing on CAD or loft.
- https://docs.davinci-app.com/pages/release-notes/v5.0.0.md: "Added an object-oriented CAD language with sketches, extrudes, revolves, holes, fillets, and chamfers"; "Added a rebuilt sketch system with spline editing, mirroring, constraint handling, and selection from the feature tree"; "Added SVG import for sketch profiles, including self-intersection resolution and fill contour classification"; "Added assembly modeling with mates ..."; "Added model parameters ...". No loft, sweep, plane or offset line.
- Release notes v5.1.0, 5.1.1, 5.2.0, 5.2.1, 5.3.0, 5.3.4, 5.3.5, 5.4.0 to 5.4.7: no loft, plane or offset feature. CAD lines found: v5.2.0 "Improved joint control, motion-study validation, compile error reporting, and CAD authoring feedback"; v5.4.4 "Double-clicking a reference plane rotates around the world origin." and "CAD views now frame parts placed far from the origin."; v5.4.6 "The agent's page and CAD renders prefer a transparent background ..."; v5.4.0 "Faster CAD previews and model-wide checks on large projects". None is about loft or planes.
- Also read, nothing on CAD language: modeling-basics.md, model-area.md, editor/agent/agent-tools.md ("Geometries: Tools for working with 3D geometry, CAD models, and spatial relationships." only).
- Not read: release notes 5.1.2 to 5.1.7, 5.2.2 to 5.2.8, 5.3.1 to 5.3.3 (titles in the index show no CAD item), the 4.x notes, the API reference pages, the example pages.
- Web search ("CAD language loft sketch plane offset"): no result from this vendor; hits were other products (Onshape, SolidWorks, KittyCAD) and are not evidence about this one. The public site JavaScript (davinci-app.com, /js/*.js, 27 files) holds no CAD grammar (grep for `front_plane` and `offsetPlane`: 0 hits); the editor code is not in the public bundles I could reach.

## 2. Trials (27 preview POSTs; each row = one POST; source in `in*.json`, response in `out*.json`)
| # | Source (short) | Returned |
|---|---|---|
| 1 | two extruded boxes A (20 sq) and B (10 sq), 30 mm, front_plane | HTTP 200; face ids returned (`topology.face(A, "A.face.iad5bu", ...)`) |
| 2-4 | `new Extrude(..., { draft: 10 })`, `taper: 10`, `scale: 0.5` | each refused: `Extrude option "draft" is not supported; use operation, target, direction, and optionally suppressed/tags.` |
| 5 | `sweep(s, path.line(...), { scale: 0.5 })` | `sweep: unsupported option "scale".` |
| 6 | `loft([s, s2], { bogus: 1 })` | `loft: unsupported option "bogus".` |
| 7 | `loft([s])` | `loft requires at least two sections.` |
| 8-9 | `loft([face of A, face of B])`; `loft([sketch, face])` | `Expected a sketch for loft section, got topologyReference.` |
| 10 | `sketch sd(topology.face(B, ...)) {...}` | `Expected a plane for sketch plane, got topologyReference.` |
| 11-14 | second sketch `s2(front_plane, X)` with X = `{ bogus: 1 }`, `{ offset: 30 }`, `{ offset: 30mm }`, `30`; loft of 20 sq and 10 sq | all HTTP 200, volume 0, bbox y = 0: the second argument is ignored whatever it holds (even `bogus`), so it is not an offset |
| 15 | front_plane square (x -10..10, z 20..40) and top_plane square (x -10..10, y 20..40), `loft([s, s2])` | HTTP 200, volume 1.2e-5 m3 = 12000 mm3, bbox 20 x 40 x 40 mm, 1 solid: a TRUE LOFT |
| 16 | `const m = mate("m1", {...})` | `CAD_UNKNOWN_OP: unknown operation "mate".` |
| 17 | `new Mate(...)` | `Unknown feature class "Mate". Use `sketch name(plane) { ... }` or `new Extrude(...)`.` |
| 18 | `axis([0,0,0],[0,1,0])` | `unknown operation "axis".` |
| 19 | `path.bogus(...)` | `unknown operation "path.bogus".` |
| 20 | `const p = front_plane.origin;` | HTTP 200, but only a binding (no solid, no value checked); not a usable plane |
| 21 | `loft([s front_plane, s2 top_plane, s3 right_plane])` (squares at the origin) | HTTP 200, volume 0, warning CAD_MESH_NON_MANIFOLD (a 3-section loft builds; this one is degenerate) |
| 22 | W1: trapezoid on front_plane extruded 40 symmetric, same trapezoid on right_plane extruded 40 symmetric, `operation: "intersect"` | volume 7000.0 mm3, bbox 20 x 20 x 30 mm: exact frustum |
| 23 | W3: revolve of polygon (0,0),(10,0),(5,30),(0,30) about [0,0,1] | 5497.787 mm3 (exact value pi x 30 / 3 x (100 + 50 + 25) = 5497.787); bbox 19.99 x 19.99 x 30 (tessellated extents) |
| 24 | W2: 10 stacked "add" extrudes of squares, midpoint sizes, top_plane | 6997.5 mm3, -0.036 %; bbox 19.5 x 19.5 x 30 |
| 25 | W2: 30 stacked extrudes | 6999.72 mm3, -0.004 %; bbox 19.83 x 19.83 x 30 |
| 26 | airfoil reference: closed spline NACA-0012-like (20 points), chord 100, extruded 200 mm | 162856.44 mm3 (reference area x length) |
| 27 | airfoil stack: 20 slabs, chord 100 -> 50 by linear taper, midpoint scale, spline each | 94908.22 mm3 against 162856.44 x (1 + 0.5 + 0.25) / 3 = 94999.59: -0.096 %; chord extent 98.75 (slab 1 is chord 97.5 mm) vs 100 |

Earlier results this builds on (T-154, docs/integration/davinci-native-rebuild.md section 9): `loft([s, s2])` on the same plane: volume 0; plane names `offsetPlane`, `plane(...)`, `path.plane`, `front_plane.offset`, `front_plane + 10` refused; `translate(...)`: `"translate(...)" is not a CAD Language callable. Author placement with sketch planes, assembly mates/joints, or a pattern feature.`

Why the same-plane loft is zero: 20 sq and 10 sq on front_plane both lie at y = 0, so the loft has no height (bbox y 0 to 0 in trial 11-14).

## 3. Does a loft work, and exactly how
- Parallel-section loft: no (reason above). No source builds a frustum with `loft`.
- Minimal source that builds a real loft (non-parallel sections), trial 15:
```
sketch s(front_plane) { const r = rect(-10,20,20,20); }
sketch s2(top_plane) { const r = rect(-10,20,20,20); }
const L = loft([s, s2]);
```
`loft` takes an array of sketches (`Expected an array for loft sections, got sketch.`), at least two, and accepts only `operation` (and no `ruled`, `guide`, etc.: `unsupported option "bogus"`; the accepted list was not printed, so ruled / guide / path were not tested by name). Ideas that stay open: a section array of 3 builds (trial 21) but the degenerate case gave a non-manifold warning; a non-degenerate 3-section loft was not tried.
- Where this helps: shapes whose two end sections are perpendicular, plus a placement step in an assembly (`importPart` + `place({ rotate })`). Where it does not: elevons, wing panels, tapers, props (all need parallel sections).

## 4. Workarounds and their cost (measured on the frustum unless stated)
| Option | Result | Cost to us | Limits |
|---|---|---|---|
| A. Intersect of two orthogonal swept profiles | frustum 7000.0 mm3, error 0, extents exact | 2 sketches, 2 extrudes (4 lines per part) | Only shapes whose silhouette in two views defines them (rectangular sections with linear taper). Not an airfoil taper |
| B. Stacked "add" extrudes, N steps, midpoint sizes | frustum -0.036 % (N=10), -0.004 % (N=30); airfoil taper -0.096 % (N=20) | 2N lines, N sketches; surface is a staircase of height span / N (visible, will not print smooth) | Staircase surface; extents short by half a step; spline airfoil case needs the profile scaled in source, fine in a generator |
| C. Revolve of the profile | circular frustum 5497.787 mm3, error 0 (exact field) | 1 sketch, 1 revolve | Round parts only |
| D. Extrude draft / taper / scale | not available (refused, trials 2-4) | - | - |
| E. Sweep with scale | not available (trial 5); straight sweep works (T-154) | - | - |
| F. Perpendicular-plane loft | exact 12000 mm3 | 2 sketches, 1 loft | Sections must be on different origin planes |
| G. Keep the part as STEP | exact shape from repo CAD | no native source | already the plan for these parts (davinci-native-rebuild.md 9.4) |
| H. Ask DaVinci for an offset plane / loft support | unknown | email | see section 5 |

WNG-006-R: not rebuilt. The repo builds it as a loft between two EQUAL sections (a prism), so the straight prism T-171 already built is the same topology; its miss (-0.874 % volume, z extent 9.831 vs 8.637, T-171) comes from the STEP's smoothing, which none of the options above reproduces. A report only; nothing was adjusted. The pass rule (0.1 % volume, 0.05 mm extents) is therefore not met and no loft trial for it was possible.

## 5. What to ask DaVinci's developers
1. Is there an offset or datum plane that a sketch can sit on? What is its spelling (the compiler ignores the second argument of `sketch name(plane, X)`, even `{ bogus: 1 }`)?
2. Can a sketch go on a face? `topology.face(...)` is refused as a plane and as a loft section.
3. Which options does `loft` accept (ruled, guides, path, closed)? The compiler lists only "unsupported option".
4. Is there a language reference? The docs say geometry uses "CadQuery code", but the compiler's language (`sketch`, `new Extrude`, `place`) is different.
5. Will a draft or taper option be added to `Extrude` (today: operation, target, direction, suppressed, tags only) or a scale on `sweep`?

## 6. Usage and counts
- Preview POSTs: 27 (limit 40; counted in `T176_data/posts.txt`). Session opens: 6, each closed (DELETE 200; (corrected 2026-12-09 after review T-185): run.py does not store the DELETE result, so this is not confirmed on disk). No 429, no 5xx. 13 returned HTTP 500 CAD compile errors (`CAD_BUILD_ERROR`, `CAD_UNKNOWN_OP`, `CAD_INVALID_FEATURE_CONTRACT`, `CAD_UNKNOWN_FEATURE_CLASS`); these are expected diagnostics, not server faults.
- `GET /usage` before (first run) and after (last run): usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z; identical at every read of the six runs. The asOf date did not move, so this shows no charge but cannot prove none.
- Token: read from `.env` by the runner only; grep for the token and for `Bearer <token>` patterns over `T176_data/` and this file: 0 hits.

## 7. Not checked
- Any editor-side (browser) feature: Tools menu was not re-inspected; a sketch "Construct" tool, a References folder or mates might produce an offset plane in the UI that has no source spelling known.
- `importPart` of a rotated sketch-carrying geometry as a loft section: refused in assembly documents (T-154: sketches are not allowed there), not retried.
- Non-degenerate 3 or more section lofts; spline-profile lofts between perpendicular planes; loft `ruled` / guide / path options by name.
- Whether stacked or intersected bodies export to STEP cleanly (STEP export of compiled geometry has not been run; the CAD_MESH_NON_MANIFOLD warning on trial 21 says that shape would not export).
- The 4.x release notes, release notes 5.1.2-5.1.7, 5.2.2-5.2.8, 5.3.1-5.3.3, API reference and example pages.
- The comparison of the stacked airfoil against a true loft: the reference is an analytic scaling of the measured prism, not a DaVinci or repo loft.

## Sources opened (this run)
- https://docs.davinci-app.com/llms.txt (index, twice)
- https://docs.davinci-app.com/pages/modeling/objects/geometry.md, assembly.md, code.md
- https://docs.davinci-app.com/pages/editor/modeling-basics.md, model-area.md, agent/agent-tools.md
- https://docs.davinci-app.com/pages/release-notes/v5.0.0.md, v5.1.0, v5.1.1, v5.2.0, v5.2.1, v5.3.0, v5.3.4, v5.3.5, v5.4.0 to v5.4.7 (same path pattern)
- https://davinci-app.com (landing page HTML and its 27 listed script files)
- Web search results (Onshape, SolidWorks, KittyCAD): not opened, not used as evidence.
- Repo files: docs/integration/davinci-native-rebuild.md (lines 90-270), redesign/qp/A/mechanism/out/T171_report.md, T175_report.md and T175_data/run.py, T171_data/native/WNG-006-R.cadl.txt, T154_data/build_r6_out.json.
