
## 9. 2026-12-08 update (T-154)

Method: preview builds only (`POST {dataPlane}/api/v1/hardware/build`, `preview: true`, nothing stored), scratch branch native-probe-2026-12-04, no agent route. Runner `redesign/qp/A/mechanism/out/T154_data/run.py` (saves full responses; the older tool truncated them to 4000 chars), analysis `analyze.py`. Sources and full responses: `redesign/qp/A/mechanism/out/T154_data/build_r1..r6(.json, _out.json)`. Report: `redesign/qp/A/mechanism/out/T154_report.md`.

**Units and frame (from the responses).** Sketch numbers are millimetres (`canonicalSource ... point: [5mm, 0mm, -10mm]`, `sceneLengthUnit: "mm"`); `resolvedValues` and `massProperties` come back in SI (m, m3). On `front_plane` a sketch (x, y) maps to world (x, z) and `direction: "forward"` extrudes toward world -y (bbox y from -d to 0). The preview response carries `massProperties.volume`, `resolvedValues.boundingBox`, `centerOfMass`, `summary.solidCount` and the mesh in `tjsData.tjs`.

**Planes and sketch entities.** Planes `front_plane`, `top_plane`, `right_plane` (web editor; build_r1). `rect(w, h)` is centred on the origin; `rect(x, y, w, h)` is corner (x, y) plus size (measured: `rect(10,20,5,5)` gives bbox x 10..15, z 20..25); `circle(r)`; `circle(cx, cy, r)` (editor form `circle(-0.047, 0.016, 0.023)`; measured: `circle(10,20,5)` gives x 5..15, z 15..25); `polygon([[x,y],...])` (an array of points is required, `polygon(0,0,10,0,0,10)` is refused); `line(x1,y1,x2,y2)` loops closed with `new Coincident(a.end, b.start)`, `Horizontal`, `Vertical` (editor-generated form; built to a solid). Other constraint classes named by the compiler: Parallel, Perpendicular, Tangent, Equal, Concentric, Midpoint, Fix. `polyline(...)` is refused (`unsupported callee "polyline"`). Nested closed curves in one sketch extrude as a face with a hole (rect 40 plus circle r5: volume 7607.95).

### 9.1 Capability table (each row from a response in the build_r*_out.json files)

| Capability | Status | Source / quoted message |
|---|---|---|
| Extrude new, forward / symmetric | WORKS | `new Extrude(s, 5, { operation: "new", direction: "forward" })`; `symmetric` with distance 10 gives y -5..5 |
| Cut | WORKS with `target` | `new Extrude(h, 5, { operation: "cut", direction: "forward", target: body })`. Without it: `Extrude with operation "cut" requires a prior solid target.` Re-using the name `body`: `CAD_DUPLICATE_BINDING` |
| Add / intersect | WORKS with `target` | `operation: "add"` / `"intersect"` with `target: body` (volumes 8784.10 and 392.05) |
| Several holes in one cut | WORKS | one sketch with two circles, one cut (7874.55) |
| Hole | WORKS | `hole(body, { diameter: 5, at: [0, 0, 0], axis: [0,-1,0], depth: 5 })` removed 98.0 mm3 (analytic 98.2). With `at: [0, 0]` and no axis it removed 58.8 (default axis/depth: unknown) |
| Fillet | WORKS (function form) | `fillet(body, 2)` builds (volume 7717.18 from 8000); `new Fillet` refused (`Unknown feature class "Fillet"`); `{ edges: [] }` refused: `fillet/chamfer edges must include at least one viewport edge.` Which edges it rounds: not checked, not claimed |
| Chamfer | WORKS (function form) | `chamfer(body, 2)` builds (7362.67 from 8000), same edge caveat |
| Revolve | WORKS | `new Revolve(s, [0,0,1], 360, { operation: "new", direction: "forward" })` (axis vector, angle, options). Other orders: `Expected a 3D point/vector for revolve axis.` Volume 2352.29 vs analytic 2356.19 |
| Sweep | WORKS | `sweep(s, path.line([0,0,0],[0,-50,0]))`; `direction` refused (`sweep: unsupported option "direction"`), `{ operation: "new" }` accepted |
| Loft | BUILDS, volume 0 | form `loft([s, s2])` (`Expected an array for loft sections, got sketch.`). Sketches on `front_plane` twice, or `front_plane` and `top_plane`, give volume 0.0. A real loft needs parallel offset planes |
| Offset sketch plane | NOT FOUND | `offsetPlane`, `OffsetPlane`, `plane(...)`, `path.plane`, `front_plane.offset`, `front_plane + 10` all refused. `sketch s(front_plane, 10)` and `{ offset: 10 }` compile but the solid does not move (bbox unchanged), so not an offset. Mates / `OnAnchorMate` untested |
| Translate / rotate a body | REFUSED | `"translate(...)" is not a CAD Language callable. Author placement with sketch planes, assembly mates/joints, or a pattern feature.` |
| Union of two solids | REFUSED as a call | `"union(...)" is not a CAD Language callable. Use operation: "add" with an explicit target on Extrude or Revolve.` |
| Two separate solids | WORKS | `summary.solidCount: 2`, volume 892.05 |
| Model parameters | WORKS | `const w = parameter(10, 1, 100, 1);` (value, min, max, step), used in `rect(w, 2*w)` and `new Extrude(s, w / 2, ...)`; volume 1050 at w = 10. `param(...)`, `number(...)`, `param w = 10;` refused. Whether params reach the object UI: not checked |
| Shell, LinearPattern, feature Mirror | REFUSED | `Unknown feature class "Shell"` / `"LinearPattern"` / `"Mirror"`; sketch bindings `Mirror`, `Dimension`: `Unknown sketch binding class` |
| Spline profile | UNKNOWN | `spline([[..]])` compiles as a curve, my closed loops did not close (`drew 2 curve(s) but they do not close a region`); options `{ through?, degree?, weights?, closed? }` untested |
| STEP export of a compiled object | UNKNOWN | not run |

### 9.2 Validation (analytic vs response)

Mesh volume (divergence theorem over the face triangles) equals the API `massProperties.volume` to 3 decimals in every case. Both are for the tessellated solid, so round parts read about 0.1 to 0.2 % under the exact value.

| Shape | Analytic | API / mesh | Difference |
|---|---|---|---|
| rect(10,20) x 5 | bbox 10 x 5 x 20, V 1000 | same | 0 |
| rect(5,5,15,25) x 5 | bbox x 5..20, z 5..30, V 1875 | same | 0 |
| triangle (0,0),(10,0),(0,10) x 5 | V 250 | 250 | 0 |
| rect 40 x 40 x 5 minus circle r5 | 7607.30 | 7607.95 | +0.009 % |
| circle r5 x 5 | 392.70 | 392.05 | -0.17 % |
| ring r6 / r5 x 5 | 172.79 | 172.50 | -0.17 % |
| revolve rect (r 5..10, h 10) | 2356.19 | 2352.29 | -0.17 % |
| sweep circle r5 along 50 | 3926.99 | 3920.69 | -0.16 % |
| hole d5 depth 5 | 98.17 removed | 98.0 removed | -0.2 % |

### 9.3 Concept A parts, native (preview built; sources in `redesign/qp/A/mechanism/out/T154_data/native/*.cadl.txt`)

Repo mass: `redesign/qp/A/BUILD-GUIDE-A.md` lines 60, 61, 67, 368; density 1600 kg/m3 (common.py:217-218 `tube_g`).

| Part | Dimensions (repo source) | Native bbox (mm) | Native V (mm3) | x 1.6 g/cm3 | Repo mass | Difference |
|---|---|---|---|---|---|---|
| WNG-002 spar | 12 x 10 x 950 (wing.py:1007; common.py:33, 39) | 12.0 x 950.0 x 12.0 | 32775 | 52.44 g | 52.5 g | -0.1 % |
| CGE-002 arm tube | 10 x 8 x 552.52 (wing.py:108, 692; common.py:47; cad_mass.json motor_station_y/z) | 10.0 x 552.5 x 10.0 | 15596 | 24.95 g | 25.0 g | -0.2 % |
| CGE-009 doubler (straight) | OD 12, bore 10.2, length 36 (wing.py:695-697; 5 mm taper not modelled) | 12.0 x 36.0 x 12.0 | 1128 | 1.80 g | 1.7 g (tapered; wing.py:737 gives 1066 mm3) | +5.8 % vs tapered |
| FIN-001 fin tube | 16 x 14 x 387.4 (wing.py:1029; common.py:49-50) | 16.0 x 387.4 x 16.0 | 18226 | 29.16 g | 29.2 g | -0.1 % |

A flat plate with holes: no repo part is a simple plate. Nearest are the windowed pack tray CGE-008 (ribs, windows, tabs) and the airfoil-outlined centre bulkhead WNG-013; neither was written. The plate grammar (rect or polygon, cut, hole) is validated in 9.2.

### 9.4 Parts that must stay STEP

- Wing core, skin, elevons: airfoil spline closed loop not achieved, no offset plane so no loft taper.
- Hub CGE-001, motor cups CGE-003, clamps CGE-007, tray CGE-008, node CGE-006: lofted transitions, fillets on chosen edges (edge selection unknown), multi-plane features.
- Bought parts (motors, props, servos, FC, ESC, connectors): vendor shapes and the CAD fidelity rule.
- Harness: sweep works for a straight `path.line`; curved paths untested.
- Tapered doubler: a Revolve profile would do it (Revolve works) but was not written.
- Placement: no translate / rotate / offset plane found, so the assembly and any part offset along its own extrusion axis stay STEP.

### 9.5 Usage

`GET /usage` before and after the whole T-154 session: totals usd 49.060351, 1093 events, `asOf` 2026-11-09T07:22:13.141Z, identical at both reads. The asOf date did not move, so this shows no charge but cannot prove none. No agent route was called. Compile errors return HTTP 500 `CAD_COMPILE_FAILED`; no genuine 5xx.
