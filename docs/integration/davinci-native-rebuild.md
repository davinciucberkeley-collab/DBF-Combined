# DaVinci native code geometry probe (T-124 phase 1), 2026-12-04

Question: can concept A parts be authored in DaVinci as native code geometry (no STEP upload)?
Script: `python -I tools/davinci_native_probe.py --phase read|compile|build|all [--build-file <json>]`.
Record: `docs/integration/davinci-native-probe.json` (read-back JSON, every preview-build result).
Project "Concept A" (bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9). Snapshot branch read: `concept-a-snapshot-fc08af93` (read only).
Scratch branch written: **`native-probe-2026-12-04`**, created from main (HTTP 201, base commit b3ef3735).
No agent message route was called; tools were run directly with `invokeTool`; the token and grants were never printed.

## 1. Verdict so far

**Not yet proven.** No native solid has compiled, so no volume or bbox has been measured (superseded 2026-12-08, see section 9).
- The DSL is real and server-side: DaVinci's own "CAD Language", compiled by OCCT on the project replica.
- The compiler returns precise error messages (section 3).
- The blocker is that the sketch-plane value is undocumented: 40 spellings were refused (r3-r7 and 29 preview builds).
- Steps 3 and 4 (limits, parametric link, concept A part set, comparison table) were **not run** (superseded 2026-12-08, see section 9).

## 2. Existing geometry objects (step 1)

GET `/projects/{pid}/objects/{id}?branch=concept-a-snapshot-fc08af93`, HTTP 200, for both objects:
- CGE-001: 948cd448-26b8-4c74-b69d-98e9e61fb2b0.
- concept-a-whole-lite: e137e088-e905-4197-acae-58cd7c177378.

Full JSON is in the record under `read`; the anchor lists are shortened to counts.

| Field | CGE-001 | Whole lite |
|---|---|---|
| `type`, `kind` | geometry, `code` | geometry, `code` |
| `data` (exact) | `const base = importShape(external("948cd448-26b8-4c74-b69d-98e9e61fb2b0"));\n` | `const base = importShape(external("e137e088-e905-4197-acae-58cd7c177378"));\n` |
| `metadata.cadSystem` | `language` | `language` |
| `metadata.importedShape` | format step, 36,421 anchors, shapeCount 1, fused false, selection null, scaleWarning null, sha256 b1e9ae86… | format step, 124,117 anchors, shapeCount 1 |
| `inputs`, `outputs` | `{}`, `{}` | `{}`, `{}` |
| `needsRecompile` | false | false |
| `resolvedValues` (SI, m) | volume 1.60134e-5 m3; surfaceArea; centroid; centerOfMass; boundingBox x -0.0925 to -0.033 | volume 3.6503e-3 m3; bbox y ±0.45, x -0.1517 to 0.3375 |
| Other fields | `children`, `relationship.out.uses`, `createdAt/By`, `modifiedAt/By`, `approval.status` unreviewed, `pos`, `references` | same |

`inputs` / `outputs` are the likely hooks for parameters. They are empty here, so this is **UNKNOWN, not tested**.

## 3. DSL identification (evidence)

**The language is not CadQuery, replicad or OpenSCAD.** It is DaVinci's own TypeScript-syntax "CAD Language".

Sources:
- The release notes for v5.0.0 (2026-08-27, https://docs.davinci-app.com/pages/release-notes/v5.0.0.md, read 2026-12-04) say "Added an object-oriented CAD language with sketches, extrudes, revolves, holes, fillets, and chamfers". They also list spline sketches, model parameters, SVG profile import and STEP export.
- The Geometry object page (https://docs.davinci-app.com/pages/modeling/objects/geometry.md, read 2026-12-04) still says "CadQuery code". The compiler contradicts this (`CAD_INVALID_CALLEE` on a CadQuery `Workplane`).
- No public language reference was found. The docs index (llms.txt) has no CAD language page, and "Geometry View" reads "Nothing to see here yet".

Compile routes found:
- (a) Direct tool `Geometries` / `CompileGeometry {geometryId}` (no LLM). Its sibling `MeasureModel {modelId, measurement: distance|bounding-box|volume}` names its target "live OCCT geometry".
- (b) Data-plane `POST {dataPlane.url}/api/v1/hardware/build` with `{objectId, source, preview: true, includeMassProperties: true, projectId, ownerLicenseKey}`. This comes from the `@celedon/davinci-sdk` 0.2.0 `session.buildCad` source (npm, read 2026-12-04). It compiles a source string without storing anything.
  - A compile error comes back as HTTP 500 `CAD_COMPILE_FAILED` with the compiler message, so the script does not count it as a server fault.

**Committed code objects are not compiled on their own.** The 6 committed r1 objects read back with no `resolvedValues`, `metadata` or `needsRecompile`, 5 s and 35 s after the commit (round r1).

Grammar established from the compiler messages:

| Rule | Message that shows it |
|---|---|
| A top-level statement is `const name = <operation call>` or `const name = new <FeatureClass>(...)`; `importShape`, `external` are valid | `CAD_UNKNOWN_OP: base: unknown operation "Box"`; `CAD_UNKNOWN_FEATURE_CLASS ... Use sketch name(plane) { ... } or new Extrude(...)` |
| Sketch block: `sketch name(plane) { ... }` | as above |
| Sketch body statements: `const name = call(...)` or `const name = new OnAnchorMate(...)` | `CAD_NON_CANONICAL_STATEMENT` |
| `new Extrude(profile, distance, options)` needs exactly 3 arguments | `Extrude requires 3 arguments, including an explicit options object` |
| `options.operation` is one of `"new"`, `"add"`, `"cut"`, `"intersect"` (booleans exist as Extrude operations) | `Extrude operation must be ...` |
| `options.direction` is one of `"forward"`, `"reverse"`, `"symmetric"` | `Extrude direction must be ...` |
| The plane must be a plane value; a string is rejected (`Expected a plane for sketch plane, got string`) | r6 |
| Property access (`a.b`) is not allowed in arguments | `CAD_UNSUPPORTED_EXPRESSION: PropertyAccessExpression` |
| A primitive `box(...)` is refused | `"box(...)" is not a CAD Language callable. Create a rectangle sketch and use new Extrude(...)` |

## 4. Operations tried

All of these were posted to the scratch branch as geometry objects (`kind: "code"`), POST HTTP 201, then committed:
- Round r1: commit 1e7d7ec5, HTTP 201.
- Rounds r2-r7: posted HTTP 201 each, **not committed** (they stay in the branch working copy).

They were compiled with `CompileGeometry` (HTTP 200). The rows marked "build" were sent only to the preview route (nothing stored).

| Round | Code (shortened) | Compile result | Measured vs analytic |
|---|---|---|---|
| r1 | `box(10,20,30)` | CAD_UNSUPPORTED_SOURCE_CALL | none |
| r1 | `Box(...)`, `makeBaseBox(...)`, `cube(...)` | CAD_UNKNOWN_OP | none |
| r1 | `new Box(...)` | CAD_UNKNOWN_FEATURE_CLASS | none |
| r1 | `new Workplane("XY").box(...)` | CAD_INVALID_CALLEE | none |
| r2 | sketch bodies `rect(..)`, `rectangle(..)`, `new Rectangle(..)` | CAD_NON_CANONICAL_STATEMENT | none |
| r2 | `new Extrude()` | needs 3 arguments | none |
| r3 | `sketch s(XY){const r = rect(10,20);}` | undefined "XY" (sketch body accepted for parsing) | none |
| r4 | plane `Top`, `Plane.XY`, `XYPlane`, `xy` | undefined reference | none |
| r4 | plane `"XY"`, options `{}` | operation must be new/add/cut/intersect | none |
| r5 | `{operation:"new"}`, rect and circle | direction must be forward/reverse/symmetric | none |
| r6 | `{operation:"new", direction:"forward"}` | **"Expected a plane for sketch plane, got string"** | none |
| r7 | `plane("XY")`, `new Plane(..)`, `const p = plane(..)`, `world.XY`, `origin.XY` | unknown function / class / op / reference | none |
| build | `XY_PLANE`, `planes.XY`, `Planes.XY` | undefined reference (stopped there by the 3x5xx rule before it was refined) | none |
| build | `const p = datum/workplane/Workplane/offsetPlane/planeXY/XY/plane3/construct/datumPlane/refPlane("XY")` | CAD_UNKNOWN_OP | none |
| build | `XY()`, `xyPlane()`, `planeXY()`, `Plane()`, `makePlane()`, `plane3d()`, `planeFrom()` | Unknown function | none |
| build | `this.XY` | PropertyAccessExpression unsupported | none |
| build | `new DatumPlane/OffsetPlane/Workplane/ReferencePlane/ConstructionPlane/PlaneFeature/Datum/Frame(...)` | CAD_UNKNOWN_FEATURE_CLASS | none |

Whether `rect(10, 20)` and `circle(5)` are valid sketch calls is **unknown**: the compiler stops at the plane first (superseded 2026-12-08, see section 9).

## 5. Capability table

| Capability | Status |
|---|---|
| Post code geometry over REST (no file) | VERIFIED: POST 201 and commit 201; the object exists, but this alone is not success |
| Server compile on demand (tool and preview route) | VERIFIED: the routes answer with compiler diagnostics |
| A solid compiled and measured within 1 % | **NOT achieved** (plane syntax unknown) (superseded 2026-12-08, see section 9) |
| Extrude with booleans new / add / cut / intersect | DOCUMENTED by compiler messages; not run to a solid |
| Spline profile (airfoil), revolve, holes, fillet, chamfer, SVG profile | DOCUMENTED (v5.0.0 notes); **not run** |
| Loft, sweep, shell | UNKNOWN; not named in any source found; **not run** |
| Translate / rotate placement; multiple solids in one object | UNKNOWN; **not run** (`OnAnchorMate` suggests anchor-based placement) |
| Parametric link to DaVinci attributes (`[uuid]`, `external(...)`, `inputs`) | **Not run**. Hints: `external("<id>")` resolves an object id; `buildCad.paramOverrides`; "model parameters" (v5.0.0) |
| STEP export of compiled code geometry | DOCUMENTED (SDK `exportGeometry`, data-plane `/api/v1/hardware/export`); **not run** |

## 6. Concept A part set and comparison (step 4)

**Not run** (superseded 2026-12-08, see section 9). It depends on a first compiled solid. The design sources (`redesign/qp/A/cad/amodel/common.py`, `wing.py`) were not read, and no comparison table exists.

## 7. Which of the 129 parts could be native (judgement; nothing here is verified)

| Class | Native code realistic? | Reason |
|---|---|---|
| Wing core and skin | Possible, if spline sketch plus loft (or a section-wise extrude) work | An airfoil needs a spline profile (documented) and taper or sweep needs loft (unknown). Strap channels and cut-outs would use cut extrudes. |
| Arm tubes, rods | Likely | Two-circle sketch plus extrude, if placement works. |
| Flat plates, fins, ribs | Likely | Polyline or SVG profile plus extrude, plus holes. |
| Printed fittings (hub CGE-*, cups, mounts) | Hard | Complex fillets and blends; the existing mesh-derived STEP is closer to the repo CAD. |
| Bought parts (motors, props with real blades, servos, FC, ESC, connectors) | Should stay STEP | CAD fidelity rule: vendor geometry. Prop blades need lofted twisted sections, which are unknown. |
| Wiring / harness | Should stay STEP (or be omitted) | Swept splines along 3-D paths; sweep is unknown. |

## 8. Next step (highest value)

Find the plane spelling (superseded 2026-12-08, see section 9). Any of these would settle it in one call:
- open one geometry in the web app editor (auto-complete shows the plane names); or
- read the editor's language reference in the app; or
- ask the DaVinci team (Douglas).

Then re-run `--phase build` with a `--build-file`. Steps 3 and 4 follow.

Objects on `native-probe-2026-12-04`: package "Native geometry probe (T-124)" (`uuid5(NS, "native-probe/pkg")`) holding 28 probe geometries (r1 6, r2 4, r3 4, r4 5, r5 2, r6 2, r7 5), with ids `uuid5(NS, "native-probe/<round>/<key>")` (listed under `scratch_rounds` in the record). Examples: r1 box_lower 9f3b0c7c-fe02-54ce-9741-700792d92127; r6 rect 73b3d534-4030-598f-907e-12747c0e44f3. Nothing was deleted.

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

Two volume fields are returned (T-157 correction of this paragraph, review M-2, read from `T154_data/build_r6_out.json`). `resolvedValues.volume` is the TESSELLATED value (the mesh volume from the divergence theorem over the face triangles), so round parts read about 0.1 to 0.2 % under the exact value. `massProperties.volume` is the EXACT value: spar 32829.64 mm3 = pi/4 (12^2 - 10^2) x 950; circle r5 x 5 gives 392.70; the revolve gives 2356.19. The 'API / mesh' column below is the tessellated field; the exact field matches the analytic column.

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

Exact field (`massProperties.volume`, `build_r6_out.json`), T-157: the Native V column above is `resolvedValues.volume` (tessellated).

| Part | Exact V (mm3) | x 1.6 g/cm3 | Repo mass | Difference |
|---|---|---|---|---|
| WNG-002 spar | 32829.64 | 52.53 g | 52.5 g | +0.05 % |
| CGE-002 arm tube | 15622.13 | 25.00 g | 25.0 g | -0.02 % |
| CGE-009 doubler (straight) | 1129.84 | 1.81 g | 1.7 g (tapered) | +6.3 % vs tapered |
| FIN-001 fin tube | 18255.79 | 29.21 g | 29.2 g | +0.03 % |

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

### 9.6 Round 2 (2026-12-08, later): placement, faces, arcs, splines, SVG

Same method (preview builds; builds r7 to r15 in `redesign/qp/A/mechanism/out/T154_data/`). To test placement, five small objects were posted to the scratch branch (not committed): geometry objects "T154 spar tube", "T154 arm tube" and their symmetric variants, and one object of type `assembly`, kind `code` (ids in `t154_ids.json`). `GET /usage` before and after round 2: identical (49.060351 USD, 1093 events, same stale asOf).

**Interface observations (editor screenshots, Dillon, 2026-12-08).** Tools menu outside a sketch: Sketch, SVG, Extrude, Revolve, Fillet, Chamfer, Hole, Mate. There is no Loft, plane, move or pattern entry. Inside a sketch: Select, Line, Rect, Circle, Arc, Spline, Point, Use; sketch toolbar: Mate, Constrain, Dim, Mirror, Delete, Construct, Detach, Values. The FEATURES tree lists a "References" folder and the sketch. The REST API key cannot list objects (`GET /objects`: `403 CREDENTIAL_NOT_PERMITTED, allowed: ["jwt"]`; this response was read in the session and is not among the stored responses in `T154_data/`, review m-8), so no existing assembly object could be read back.

| Item | Result | Quoted response |
|---|---|---|
| Sketch on a face | NOT FOUND | `sketch s2(topology.face(body, "body.face.1ylrhg4", {...}))` (the `canonicalSource` the response gives for the face): `Expected a plane for sketch plane, got topologyReference.` Also refused: string `"body_face6"` (`got string`), `body.face6` (`Expected a sketch for body.face6.`), `body_face6` (`references undefined`), `planeOf(...)` (`unknown operation`) |
| Face and edge ids | returned | every face and edge in the response has `label` (`body_face6`), `topologyId` and `canonicalSource` (`topology.face(body, "<id>", { point, normal })`); ids were identical on two identical builds |
| Fillet / chamfer on chosen edges | WORKS | `fillet(body, 2, { edges: ["edgeIndex:0"] })` removed 4.317 mm3 (analytic for one 5 mm edge, r 2: 4.29). A single edge as `topology.edge(...)`: `edges must be edge selector strings`; several edges as `"+x-z"`, a label or a topologyId: `Multiple fillet/chamfer edges must be exact viewport picks such as "edgeIndex:3".` |
| `arc` | WORKS | `arc(cx, cy, r, startDeg, endDeg)`: `arc(0,0,10,0,180)` plus `line(-10,0,10,0)` in `wire([a1, l1])` extrudes to 784.21 mm3 (analytic half disc 5 mm thick: 785.40); the 3-point guess `arc(10,0,0,10,-10,0)` gave `Profile arc radius must be positive.` |
| `wire([...])` | WORKS | joins curves head to tail; they must meet end to start in order, otherwise `segment 2 does not connect to segment 3`. Without a wire or `Coincident` on `.start`/`.end`: `drew 2 curve(s) but they do not close a region` |
| `spline` | WORKS | `spline([[x,y],...])` open curve; `{ closed: true }` closed profile (4 points: 761.36 mm3, bbox x 0..20, z -5..5). Airfoil-like closed profile built: upper spline LE to TE, `line` TE, lower spline TE back to LE, in `wire([up, te, lo])`: HTTP 200, 736.54 mm3, bbox z -3..4 (no analytic value) |
| `point` | WORKS as a sketch entity | `point(1, 2)` compiles beside a circle; no effect on the solid |
| SVG profile | NOT FOUND | `svg(...)`, `importSvg(...)`, `new SVG(...)`: `unknown operation` / `Unknown feature class "SVG"`; inside a sketch `unsupported callee "svg"`. The editor's SVG tool probably takes a file, not a source call |
| `Use` | NOT FOUND | `use(r)`: `Expected a solid for u solid, got sketchEntity.` |
| Placement, where legal | WORKS in an assembly document | a source whose top level has `place` is read as an assembly document: sketches and `external` are then refused (`operation "sketch" is not allowed in assembly documents`). `instance.place(...)` as written: `references undefined binding "instance"`; `place(a, {...})`: `CAD_NON_CANONICAL_STATEMENT: Only colorOverride({...}); instance.fix(); and instance.place({...}); expression statements are allowed at the top level.` |
| Placement, spelling | FOUND | `const a = importPart(external("<geometry uuid>"));` then `a.place({ at: [x, y, z], rotate: [rx, ry, rz] });` (mm, degrees). `a.fix();` accepted. Refused pose options: `position`, `x`, `translate`, `translation`, `origin`, `pos`, `offset`, `location`, `rotation`, `axis`, `frame`, plus 30 other names (build_r11, build_r12). `importPart` with a string or bare uuid: `importPart first argument must be external("uuid").` Importing the object into itself: `cannot import itself`. The graph shows rotation in radians (90 gave z 1.5708) and the `place` matrix is applied after rotation about the part's own origin (a symmetric tube at `at: [0,100,0]`, `rotate: [90,0,0]` gave y 95..105, z +-276.2) |
| Instancing the same part twice | WORKS | two `importPart` of the same geometry id placed apart (armA, armB) |
| `colorOverride({...})` | ACCEPTED | `colorOverride({ color: "#ff0000" })` at the top level of a geometry source built (effect not inspected) |

**Sub-assembly check (spar + two arm tubes), bounding boxes from the returned meshes (instance matrices applied) vs the CAD.** CAD values: STEP vertices of `redesign/qp/A/cad/step/parts/WNG-002.step`, `CGE-002-A.step`, `CGE-002-B.step` (stray origin points removed); the placement numbers are from common.py:39 (spar x 60), common.py:43-46 and 85-88 (HUB x = -0.069 + CAGE_DX = -78 mm, tubes at HUB_x -/+ 6.5 = -84.5 / -71.5 mm, phi = atan2(ZM, YM) = 34.3803 deg, YM 0.228, ZM 0.156). Source: `native/T154_subassembly_spar_arms.asm.txt`.

| Instance | Native bbox (mm) | CAD STEP bbox (mm) | Difference |
|---|---|---|---|
| spar | x 54.0..66.0, y -475..475, z -6.0..5.99 | x 54..66, y -475..475, z -6..6 | <= 0.01 |
| arm A | x -89.5..-79.5, y -230.8..230.81, z -160.11..160.11 | x -89.5..-79.5, y -230.82..230.82, z -160.13..160.13 | <= 0.02 |
| arm B | x -76.5..-66.5, y -230.81..230.8, z -160.11..160.11 | x -76.5..-66.5, y -230.82..230.82, z -160.13..160.13 | <= 0.02 |

The tilt direction also matches: the max-y point of arm A is at z +151.86 (native) and +151.87 (STEP). Whole group bbox: x -89.5..66.0, y +-475, z +-160.11.

### 9.7 DaVinci CAD limits found (worded for the DaVinci team)

1. No loft that works with the available planes: `loft([s1, s2])` builds with volume 0 because a sketch can only sit on `front_plane`, `top_plane` or `right_plane` through the origin.
2. No offset or datum plane: `offsetPlane`, `OffsetPlane`, `plane(...)`, `path.plane`, `front_plane.offset(...)`, `front_plane + 10` are all refused, and extra arguments in `sketch s(front_plane, 10)` or `{ offset: 10 }` are silently ignored (the sketch stays at the origin plane). The Tools menu has no plane or loft entry either.
3. No sketch on a face: the face reference the build response itself returns (`topology.face(...)`) is rejected as a sketch plane (`got topologyReference`).
4. No placement inside a geometry document. A body can only be placed by an assembly document through `importPart(external(id))` and `a.place({ at, rotate })`; the option names are undocumented, and the compiler message for `place` lists only `colorOverride`, `instance.fix()` and `instance.place` as legal top-level statements while the working form is `a.place(...)`.
5. No translate, rotate, move, mirror or pattern call on a solid (`"translate(...)" is not a CAD Language callable. Author placement with sketch planes, assembly mates/joints, or a pattern feature.`), and no `Shell`, `LinearPattern` or `Mirror` feature classes.
6. No union call: only `operation: "add"` with an explicit `target`.
7. Fillet and chamfer: whole-body form works; per-edge selection accepts only `edgeIndex:N` strings (one edge may be written other ways, several may not); the `topology.edge(...)` text the response returns for each edge is not accepted. Edge indices are not stable across edits (not tested).
8. Hole: `at` without `axis` removed less material than the stated depth (58.8 of 98.2 mm3); the default axis and depth are undocumented.
9. SVG profile: no source-level call found.
10. Unit of sketch numbers (mm) and the `place` rotation unit (degrees) are not stated anywhere in the errors; they were read from the response.
11. The preview response has no `resolvedValues.boundingBox` for assembly documents (only meshes and instance matrices); volume and bounding box for a placed group had to be computed from the mesh.
12. The REST API key cannot list or read back existing assembly objects (`CREDENTIAL_NOT_PERMITTED`), and an `assembly` object accepts only `kind` and `data` through the API, so the placement source of an existing assembly was not seen.
13. Volumes in `massProperties` are of the tessellated solid (0.1 to 0.2 % under exact for round parts).

### 9.8 Batch 1 (T-158, 2026-12-08)

Preview builds only, no agent route, nothing stored. Full report `redesign/qp/A/mechanism/out/T158_report.md`; sources `redesign/qp/A/mechanism/out/T158_data/native/`. Conventions: own-origin parts, tube axis along native -y (front_plane forward); STEP bounding boxes compared by axis role (after the inverse of the CAD pose for the tilted struts and doublers); repo volume is the analytic volume of the same CAD dimensions the native source was written from (not independent; the STEP bounding box is the independent check); CF 1600 kg/m3 (common.py:217-218), plugs PETG with the repo print-basis mass.

| Part | Native exact V (mm3) | Repo V (mm3, analytic from the CAD dimensions) | V diff | Native mass vs repo mass (g) | Max bbox diff vs STEP (mm) | Result | Source |
|---|---|---|---|---|---|---|---|
| WNG-003-C | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-003-C.cadl.txt` |
| WNG-004-R | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-004-R.cadl.txt` |
| WNG-004-L | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-004-L.cadl.txt` |
| WNG-005-R | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-005-R.cadl.txt` |
| WNG-005-L | 1257.27 (tess 1255.18) | 1257.27 | -0.000 % | 1.597 vs 1.42 | 0.006 | PASS | `native/WNG-005-L.cadl.txt` |
| FIN-002-R | 16248.32 (tess 16221.39) | 16248.32 | -0.000 % | 25.997 vs 26.0 | 0.016 | PASS | `native/FIN-002-R.cadl.txt` |
| FIN-002-L | 16248.32 (tess 16221.39) | 16248.32 | -0.000 % | 25.997 vs 26.0 | 0.016 | PASS | `native/FIN-002-L.cadl.txt` |
| CGE-010-C | 265.07 (tess 264.63) | 265.07 | +0.000 % | 0.424 vs 0.42 | 0.002 | PASS | `native/CGE-010-C.cadl.txt` |
| CGE-010-LL | 91.89 (tess 91.74) | 91.89 | +0.000 % | 0.147 vs 0.15 | 0.002 | PASS | `native/CGE-010-LL.cadl.txt` |
| CGE-005-R | 6376.38 (tess 6365.81) | 6376.38 | +0.000 % | 10.202 vs 10.2 | 0.005 | PASS | `native/CGE-005-R.cadl.txt` |
| CGE-005-L | 6376.38 (tess 6365.81) | 6376.38 | +0.000 % | 10.202 vs 10.2 | 0.005 | PASS | `native/CGE-005-L.cadl.txt` |
| CGE-009-LL | 1066.43 (tess 1063.30) | 1066.43 | +0.000 % | 1.706 vs 1.7 | 0.007 | PASS | `native/CGE-009-LL.cadl.txt` |
| CGE-009-UR | 1066.43 (tess 1063.30) | 1066.43 | +0.000 % | 1.706 vs 1.7 | 0.007 | PASS | `native/CGE-009-UR.cadl.txt` |

13 of 13 PASS (bbox <= 0.016 mm, volume 0.000 % on the exact field). The plug mass differs (1.597 vs 1.42 g) because the repo value is the print basis; the doubler taper was built with a Revolve profile, its exit hole was not modelled.

Workaround results (responses in `T158_data/build_b1_out.json`):

| Test | Source (all `native/WORKAROUND_*.cadl.txt`) | Result (response) | Analytic | Verdict |
|---|---|---|---|---|
| a1 offset feature by extrude past + cut back | circle r5 extruded 20 forward (new), then rect 30x30 cut 15 forward, `target: boss` | 1 solid, bbox y -20..-15, exact V 392.699 (HTTP 200) | pi 25 x 5 = 392.699 | WORKS |
| a2 same, with a plate in the same document | plate rect 40 x 5 `new`, boss as a1 | 2 solids, V 8392.699, plate untouched (8000 + 392.699), bbox y -20..0 | 8392.699 | WORKS (the cut hits only its `target`) |
| b0 new extrude `reverse` | rect 20x20, 10, `reverse` | bbox y 0..10, V 4000 | 4000 | WORKS: reverse goes toward +y (forward is -y) |
| b1 cut `reverse` | b0 body, circle r3 cut 4 `reverse` | V 3886.903, bbox y 0..10 | 4000 - 113.097 = 3886.903 | WORKS |
| b2 cut `symmetric` | forward body (y -10..0), circle r3 cut 6 `symmetric` | V 3915.177 | 4000 - pi 9 x 3 = 3915.177 (distance 6 = total, +-3; per-side 6 would give 3830.4) | WORKS, distance is the total |
| b3 cut `reverse` on a forward body | tool y 0..4, body y -10..0 | HTTP 500 `CAD_OCCT_ERROR: OCCT difference failed: the cut removed no material: the tool sits clear of the body ... tool spans ... y -0.0 to 4.0` | tool clear of the body | Expected failure, confirms direction; a cut that removes nothing is an error, not silent |

- Extrude direction on `right_plane` (probe `CGE-010-C_rightplane`, V 265.07): bbox x 0..37.5, y +-1.5, z +-1.5, so forward on `right_plane` runs +x and the sketch (x, y) maps to world (y, z). On `front_plane` forward is -y; reverse is +y.
- Revolve (CGE-009): sketch on `front_plane` with x = radius and y = axial, `new Revolve(s, [0,0,1], 360, {...})` revolves about world z; polygon profiles with parameter expressions build (HTTP 200).

`GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical both times (stale asOf, cannot prove no charge). No classification verdict was found wrong.

### 9.9 Batch 2 (T-158)

Preview builds only, no agent route, nothing stored; full text in `redesign/qp/A/mechanism/out/T158_report.md` (Batch 2) and sources in `redesign/qp/A/mechanism/out/T158_data/native/`. `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical.

Doubler exit hole (fix 1). Repo: radius HOLE_R 2.4 mm at s = +-HOLE_S 18 mm (wing.py:714), cylinder along the tube-frame Z from 4.0 to 7.5 mm on side SIG (wing.py:1434-1435, common.py:90). Native: a revolve (taper) then a cut Extrude of a circle on `right_plane` at axial 29.0 mm (LL) or 7.0 mm (UR), distance 7.5, direction `reverse` (LL, sig -1) or `forward` (UR), `target: body`; it starts at the axis plane because the bore is empty there. Native exact volume 1049.73 mm3 (both) = 1066.43 - 16.70, the removed volume from a quadrature of the repo hole geometry (the STEP volume itself cannot be read without a CAD kernel; T-163 read the STEP: 72 CARTESIAN_POINTs on the hole per doubler, centre s = +-18.000 mm, x = 0, distance from the centre 2.382 to 2.400 mm, on the SIG side, `T163_data/doubler_hole_step_check.py`; the "0 STEP points" note in `cmp_b2.json` was wrong). The volume check is against the constructor volume minus a quadrature of the same hole (not independent); the STEP bounding box is the independent check, and it cannot see a 4.8 mm hole, so the hole position rests on the STEP point count above and on the removed volume. `reverse` on a cut works here as in b1.

Material / density: no source-level route found. | Spelling tried on the plug source | Response (HTTP 500 compile errors, not server faults) |
|---|---|
| `{ ..., material: "PETG" }` in Extrude options | `CAD_INVALID_FEATURE_CONTRACT: Extrude option "material" is not supported; use operation, target, direction, and optionally suppressed/tags.` |
| `{ ..., density: 1129.4 }` in Extrude options | same message for "density" |
| `const m = material("PETG", { density: 1129.4 });` | `CAD_BUILD_ERROR: m: Expected a solid for material solid, got string.` (`material` exists as a callable that expects a solid, meaning unclear) |
| `setMaterial(body, {...});` and `body.material = "PETG";` | `CAD_NON_CANONICAL_STATEMENT: Only colorOverride({...});, instance.fix();, and instance.place({...}); expression statements are allowed at the top level.` |
| `colorOverride({ color: "#00ff00", density: 1129.4 });` | `CAD_BUILD_ERROR: colorOverride: unknown appearance option "density".` |
| `new Material({...})` | `CAD_UNKNOWN_FEATURE_CLASS: Unknown feature class "Material".` |
| `const density = parameter(1129.4, 1, 20000, 1);` | builds (HTTP 200) but nothing reads it; the response `massProperties` holds volume, surfaceArea, centerOfMass, unitInertia per part, no mass or density field |

Docs: `docs.davinci-app.com/llms.txt` has no Material page. The v5.0.0 release note says "Added Material objects with a dedicated materials editor, PBR properties, and nested material libraries" (separate objects, not a source-level option), and the Geometry page says mass is stored in grams only for Onshape-linked geometry. The preview route has no way to set a material or density, so a printed part cannot report its printed mass natively; the effective density is recorded in each plug source header and here: plugs 1.42 g / 1257.27 mm3 = 1.1294 g/cm3 (effective density, print with infill; repo mass `redesign/qp/A/cad/amodel/printed_mass.json`, loaded at `common.py:202-208`). Native mass would then be volume x 1.1294 g/cm3 = 1.42 g. Stator/rotor repo masses are PETG 1.27 g/cm3 x volume (wing.py:640, 642), so their effective density is 1.27.

| Part | Native exact V (mm3) | Repo V (mm3, from the constructor dimensions) | V diff | Extents native vs STEP (mm, sorted by role) | Max extent diff vs STEP (mm) | Result | Source |
|---|---|---|---|---|---|---|---|
| CGE-009-LL (with exit hole) | 1049.73 | 1049.73 | -0.001 % | [12.0, 11.996, 36.0] vs STEP [12.0, 36.0, 12.0] | 0.004 | PASS | `native/CGE-009-LL_with_hole.cadl.txt` |
| CGE-009-UR (with exit hole) | 1049.73 | 1049.73 | -0.000 % | [11.993, 11.996, 36.0] vs STEP [12.0, 36.0, 12.0] | 0.007 | PASS | `native/CGE-009-UR_with_hole.cadl.txt` |
| CGE-010-LR | 88.36 | 88.36 | +0.000 % | [3.0, 12.5, 2.998] vs STEP [12.5, 3.0, 3.0] | 0.002 | PASS | `native/CGE-010-LR.cadl.txt` |
| CGE-010-UL | 88.36 | 88.36 | +0.000 % | [3.0, 12.5, 2.998] vs STEP [12.5, 3.0, 3.0] | 0.002 | PASS | `native/CGE-010-UL.cadl.txt` |
| CGE-010-UR | 91.89 | 91.89 | +0.000 % | [3.0, 13.0, 2.998] vs STEP [13.0, 3.0, 3.0] | 0.002 | PASS | `native/CGE-010-UR.cadl.txt` |
| CGE-004 | 5380.14 | 5380.14 | -0.000 % | [15.99, 15.996, 114.5] vs STEP [114.5, 16.0, 16.0] | 0.010 | PASS | `native/CGE-004.cadl.txt` |
| GER-002-UR | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-UR.cadl.txt` |
| GER-002-UL | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-UL.cadl.txt` |
| GER-002-LR | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-LR.cadl.txt` |
| GER-002-LL | 5940.00 | 5940.00 | -0.000 % | [15.0, 33.0, 12.0] vs STEP [33.0, 15.0, 12.0] | 0.000 | PASS | `native/GER-002-LL.cadl.txt` |
| WNG-009-R | 1120.42 | 1120.42 | -0.000 % | [12.692, 12.696, 18.3] vs STEP [12.7, 18.3, 12.7] | 0.008 | PASS | `native/WNG-009-R.cadl.txt` |
| WNG-009-L | 1120.42 | 1120.42 | -0.000 % | [12.692, 12.696, 18.3] vs STEP [12.7, 18.3, 12.7] | 0.008 | PASS | `native/WNG-009-L.cadl.txt` |
| WNG-010-R | 365.56 | 365.56 | +0.000 % | [11.193, 11.196, 18.0] vs STEP [11.2, 18.0, 11.2] | 0.007 | PASS | `native/WNG-010-R.cadl.txt` |
| WNG-010-L | 365.56 | 365.56 | +0.000 % | [11.193, 11.196, 18.0] vs STEP [11.2, 18.0, 11.2] | 0.007 | PASS | `native/WNG-010-L.cadl.txt` |
| FIN-006-R | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 27.608, 12.534] | 0.866 | MISS | `native/FIN-006-R.cadl.txt` |
| FIN-006-L | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 27.608, 12.534] | 0.866 | MISS | `native/FIN-006-L.cadl.txt` |
| FIN-010-R | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 21.734, 5.236] | 8.164 | MISS | `native/FIN-010-R.cadl.txt` |
| FIN-010-L | 5089.94 | 5089.93 | +0.000 % | [105.75, 27.782, 13.4] vs STEP [105.75, 21.738, 5.239] | 8.161 | MISS | `native/FIN-010-L.cadl.txt` |
| WNG-015-R | 19143.23 | 19143.28 | -0.000 % | [65.75, 72.0, 8.832] vs STEP [65.75, 72.0, 8.831] | 0.001 | PASS | `native/WNG-015-R.cadl.txt` |
| WNG-015-L | 19143.23 | 19143.28 | -0.000 % | [65.75, 72.0, 8.832] vs STEP [65.75, 72.0, 8.831] | 0.001 | PASS | `native/WNG-015-L.cadl.txt` |
| WNG-016 | 21004.43 | 21004.44 | -0.000 % | [65.75, 79.0, 8.832] vs STEP [65.75, 79.0, 8.831] | 0.001 | PASS | `native/WNG-016.cadl.txt` |

17 of 21 PASS; the 4 misses are FIN-006/010 (STEP trimmed by seat cuts). Running total of validated native parts (T-163 recount): 16 before this batch (3 T-154 shapes, 11 batch 1 ids, 2 doublers) + 15 = 31 distinct; the first-written 17 + 15 = 32 counted the T-154 straight doubler twice (`T163_data/native_count.md`). Volume column: constructor dimensions (not independent); STEP bounding box is the independent check.

Classification verdicts found wrong or incomplete: (1) FIN-006 and FIN-010 are NATIVE as constructed (native extents equal the constructor, 0.000 mm), but their STEP files are trimmed by `ctx.seat` cuts against other parts (STEP extents 27.61 x 12.53 mm for FIN-006 and 21.73 x 5.24 mm for FIN-010 against 27.78 x 13.40 from the constructor), so they MISS the STEP pass line; they are NATIVE-EFFORT in practice (the seat cuts come from the wing core and clamshell, which stay STEP). (2) WNG-013-L/R were not built: the STEP is cut by the seat to the spar (12 mm hole), the servo-lead slot (R only, electrical.py:1866) and an I2C hole whose position was not read; whether the STEP carries them is not known, so the plate was skipped, not guessed. (3) The `material` callable exists but its meaning is undocumented.

New grammar facts: `right_plane` sketch (x, y) maps to world (y, z) with forward = +x; a cut `reverse`/`forward` on `right_plane` works with `target`; a revolve profile about native z built stators and rotors as one polygon; polygons of 25 to 37 points and a revolve with 10 points build; `parameter()` named density is accepted but unused.

### 9.10 Material assignment (T-159)

Scratch branch `native-probe-2026-12-04` only, no agent route, nothing committed. Request bodies and full responses: `redesign/qp/A/mechanism/out/T159_data/step2.json` to `step6_readback_usage.json`; report `redesign/qp/A/mechanism/out/T159_report.md`. Objects created: 2 (material `4395d28c-be50-5fbf-aeec-9d76eb608e0f`, geometry `440ec1d6-db49-5431-9893-4a0298ebad2b`, both uuid5 of `t159/probe` and `t159/geom`; the first POST of the material was an empty one, later posts to the same id overwrote it, so one object). `GET /usage` before and after: 49.060351 USD, 1093 events, asOf 2026-11-09T07:22:13.141Z (stale, identical).

- Material is type `material` (writable: `category`, `description`, and an object field `properties`). `properties: null` gave `properties: Invalid input: expected object, received null`; `properties: {"density": {"value":1129.4,"unit":"kg/m3"}}` gave `properties.density: Invalid input: expected number, received object`. `properties: {"density": 1129.4}` was accepted and read back. The unit is not stated anywhere (kg/m3 assumed). `properties: {"zzz": 1}` was also accepted, so other keys are not validated.
- Geometry: `material`, `materialId`, `materials`, `relationships`, `density`, `mass` each gave `<f>: not a field of type "geometry"`. `references` (accepts null and objects) and `relationship` (object, null refused) are the generic fields on every object.
- Link: posting the geometry with `references: {"<material id>": "Reference"}` was accepted, and the read-back material showed `relationship: {"in": {"reference": {"<geometry id>": ""}}}`, so a Reference relationship geometry to material exists. NOT confirmed to be the editor's "Assign Material" link; I did not see the geometry's own side, because the final geometry POST (`references: {"material": <id>}`, accepted) overwrote it and the read-back showed `references: {}`, `relationship: {"out": {"uses": {}}}`.
- Writing the link through `relationship` (`{"material": id}`, `{id: "Uses"}`, `{"Uses": [id]}`) gave three HTTP 500 `INTERNAL_ERROR: DesignEngine POST /internal/v1/programmatic/addObjects failed: 500` in a row (stop rule). The script ran two more POSTs after the third (both HTTP 201), my overrun.
- Mass readout: not tested (stopped). No mass or density field appears on the geometry read-back. Mass on the preview build route is still volume only.

#### 9.10 part 2 (read-back after the editor assignment)

Read-only (2 GETs, no POST, no new objects; `T159_data/part2_step1.json`). Usage at start 49.060351 USD, 1093 events (unchanged). Compared with the step 6 read-backs: the material is byte-identical (same `modifiedAt` 1796798505539, `relationship.in.reference` still only the geometry id, `properties.density` 1129.4, no mass). The geometry changed only because it was compiled: `modifiedAt` 1796798602604, `children` now the three parameter attributes (OD, ID, L), `needsRecompile: false`, `resolvedValues` present (volume 1.2551821445408374e-06 m3 = 1255.18 mm3, the tessellated value; unit is metres), `metadata.cadParameters`. No material field, no mass, no density on the geometry; `references: {}` and `relationship: {"out": {"uses": {}}}` as before. So no assignment was saved on this branch (it may not have been added, may sit in uncommitted editor state, or be on another branch). Steps 2 and 3 not run. Rebuild with `includeMassProperties` gives volume only (section 9.8).

#### 9.10 part 3 (importMaterial, preview builds)

`T159_data/part3_builds.json`, `part3_density_tries.json`. Usage before and after identical (49.060351 USD, 1093 events, stale asOf). No new objects.

- WORKING spelling (HTTP 200 preview build): first line `const material = importMaterial(external("4395d28c-be50-5fbf-aeec-9d76eb608e0f"));` then the WNG-003-C source unchanged. Binding name does not matter (`const mat = ...` also 200). Refused: `importMaterial("<uuid>")` gave `CAD_INVALID_MATERIAL_IMPORT: material: importMaterial(...) requires exactly one external("uuid") argument.`; a bare statement `material(body, material);` gave `CAD_NON_CANONICAL_STATEMENT` (top-level expression statements). `const b2 = material(body, m);` built (HTTP 200) with the same result, so the binding need not be passed to anything: the import alone applies the material.
- Response fields (`tjsData`): `appliedMaterial` = `{"id":"4395d28c-...","name":"T159 PETG print, effective","appearance":{"color":"#9aa0a6","metalness":0.1,"roughness":0.6,"opacity":1},"physicalProperties":{"density":0,"youngsModulus":0,"poissonsRatio":0,"thermalConductivity":0,"specificHeat":0,"thermalExpansion":0,"yieldStrength":0}}`; `tjs.materials[0].userData.materialId` = the material id. `massProperties` = volume 1.2572653799666354e-06 (m3), surfaceArea, centerOfMass, parts[].unitInertia; NO mass field.
- Result: the link works and is read, but density is 0, so no mass. The `properties.density: 1129.4` I stored is not what the engine reads. The physical field is named `physicalProperties.density`, location in the stored material object unknown. Overwrite attempts of the material (`physicalProperties`, `properties.physicalProperties`, `properties.physical`) returned HTTP 500 (`INTERNAL_ERROR`, then `code 23 "Failed to add objects"`) three in a row, stop rule; overwriting an existing id had worked before. Unknown: the stored key and unit of density (set it once by hand in the materials editor and GET the object to read it); whether mass then appears in `massProperties` or `appliedMaterial`.

### 9.11 Fin fittings and tip ribs (T-161)

Preview builds only, no agent route, nothing stored; full text `redesign/qp/A/mechanism/out/T161_report.md`, sources `redesign/qp/A/mechanism/out/T161_data/native/`. `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical. 12 builds, all HTTP 200.

- FIN-006-R/L and FIN-010-R/L: the seat trim is `ctx.seat(..., 'WNG-011')` (wing.py:1376, 1370) with `filled()` (fusionkit.py:773, 632), i.e. the solid of `core_loop()` (wing.py:176-179), the airfoil polyline through the 33 stations XS (common.py:165). Reproduced exactly as a polygon cut on `front_plane` (x, z), symmetric in y, after the blister and groove. Bounds vs STEP on 3 axes: 0.000 to 0.003 mm; volume 2868.79 (FIN-006) and 2178.94 mm3 (FIN-010) against an independent integration of the repo dimensions 2868.54 / 2179.20 (+0.01 % / -0.01 %; no STEP volume or geometric repo volume exists). PASS x 4.
- WNG-013-R/L: all dimensions found: outline `bulkhead_loop()` (wing.py:317-320), 0.5 mm, spar hole r 6 at x 60 (wing.py:1284), servo slot x 61..67, z 7.75..10.95 on R only (electrical.py:1866), I2C hole 4 mm at x 109.5, z 3.78 on L only (electrical.py:1891-1892; the earlier "I2C position not read" note is resolved). Bounds 0.000 mm, volume 1584.43 / 1587.75 mm3 = reference. PASS x 2.
- Grammar: two cuts with `target: body` do not chain, each makes its own solid; chain with `target: cut1` (round 1 of this task showed 2 solids and doubled volume).

Running total of native parts validated (T-163 recount): 31 before this task + 6 = 37 distinct (the first-written 32 + 6 = 38 counted the T-154 straight doubler twice; `T163_data/native_count.md`). Volume reference here is an integration of the same repo dimensions (not independent); the STEP bounding box is the independent check. The classification verdicts change: FIN-006/010 NATIVE-EFFORT (T-158) -> NATIVE (the trim is a polygon cut of the repo airfoil polyline); WNG-013 NATIVE confirmed. The classification file was not edited.

### 9.12 Stored native parts (T-164)

Approved by Dillon (AM-144): new branch only. Branch `native-parts-2026-12-09` created from main (HTTP 201) in project "Concept A"; folder = `package` object `92d3e469-f4d9-545b-b7be-bcf67ebac985`; 39 `geometry` objects (kind code), all POST HTTP 201, no 5xx. Read-back of all 39: HTTP 200, name / type / parent match; absent on main (404). The read-back of a stored but never compiled object has NO `needsRecompile` and NO `resolvedValues`, so nothing could be volume-checked: "stored, not compiled". Committed (HTTP 201, hash f61f9eaf7ecf867c1fc1ae2e781dc4363ad5c163). Rate limit: HTTP 429 `RATE_LIMITED` after about 70 rapid calls from one key (first run), cleared after a 45 s pause; not a 5xx. Usage before and after identical (49.060351 USD, 1093 events, stale asOf). Report `redesign/qp/A/mechanism/out/T164_report.md`, runner `T164_data/store.py`.

### 9.13 Density entered in the editor, compiled parts read back, mass returned (T-166, T-167, 2026-12-09)

- Density key: after Dillon typed 1129.4 in the materials editor, the material object carries top-level `physicalProperties.density` = 1129.4 (no unit string; kg/m3 inferred from the mass below). The earlier API-written `properties.density` is a different key and is not read by the build. Source: `redesign/qp/A/mechanism/out/T166_data/material.json`.
- Mass: a preview build of the plug WNG-003-C with `const material = importMaterial(external("<material id>"));` as the first line returns `appliedMaterial.physicalProperties.density` 1129.4, `massProperties.mass` 0.0014199555 kg (1.4200 g = exact volume 1.2572654e-6 m3 x 1129.4) and `resolvedValues.mass` 1.4176 g (tessellated volume). The repo printed mass of the plug is 1.42 g; the agreement is by construction (1129.4 kg/m3 was derived as 1.42 g over this plug's exact volume), so this proves the pipeline, not the printed mass, and the kg unit is inferred. Source: `redesign/qp/A/mechanism/out/T167_report.md`, `T167_data/preview_with_material.json`. One data-plane session open (POST) and close (DELETE) were needed for the build token; nothing was stored.
- Compiled stored parts: 4 of the 39 objects on `native-parts-2026-12-09` are compiled (WNG-002, CGE-002-A, WNG-003-C, FIN-010-L). A stored object returns only the tessellated `resolvedValues.volume`. WNG-003-C (1255.18 mm3) and FIN-010-L (2191.84 mm3) equal the tessellated volume of their validated preview builds; the two tubes are consistent (same -0.1657 % against the exact formula as the plug), not confirmed. Source: `redesign/qp/A/mechanism/out/T166_report.md` and its conductor note.
- Omitted from the line above (corrected 2026-12-09 after review T-185): T-166's table marks all 4 compiled stored parts FAIL against the 0.1 % line (the stored field is tessellated), and FIN-010-L stored is +0.59 % against its reference, cause not investigated (`T166_data/table.md:37`).
- Not checked: whether a stored (compiled) geometry keeps the mass; the editor "Assign Material" route against `importMaterial`; any other material; the 35 uncompiled objects.

## 9.14 Branch names (2026-12-09, T-180, AM-180 / AM-181)

DaVinci's public API has no branch rename (API reference read 2026-12-09: https://docs.davinci-app.com/llms.txt lists only create, delete, commit, read changes and object history under Branches). So the three branches in use were copied under clear names, and the old ones are left for Dillon to delete in the web app (deletion has no undo and needs `projects:manage`).

| Old name | New name | Holds | Commit copied |
|---|---|---|---|
| `concept-a-snapshot-fc08af93` | `concept-a-current` | design data and part geometry, 992 tree objects (the 129-part state; not yet the 137-part design) | 3fca0206 |
| `native-parts-2026-12-09` | `concept-a-native-parts` | the 39 stored native parts, 4 compiled, 51 tree objects | aa13df13 |
| `native-probe-2026-12-04` | `concept-a-materials` | the material with density 1129.4 and the probe objects, 42 tree objects | b04a732a |

- Before the copy, the open work on the two native branches was committed (13 and 33 objects; HTTP 201 both).
- Check, read-only: the tree of each copy has the same object ids, types and names as its source (992 / 51 / 42); for the two native branches every object was read on source and copy and compared as JSON: 0 differences; the density 1129.4 reads back on `concept-a-materials`; no copy has uncommitted changes. Evidence: `redesign/qp/A/mechanism/out/T180_data/` (before.json, commit.json, copy.json, check.json, content.json).
- Not checked: the 992 objects of `concept-a-current` were compared by id, type and name only (same commit hash as the source), not object by object; a preview build against the copy; what the web app shows.
- Observed: right after the commit, the changes endpoint of `native-parts-2026-12-09` still reported the old commit hash and 13 open changes, although the commit returned 201 and the copy was made from the new commit. Cause unknown (a stale status is likely).
- Superseded, for deletion by Dillon: `concept-a-snapshot-2aba012d`, `concept-a-snapshot-be7a25b5`, `concept-a-snapshot-559a54f8`, `concept-a-snapshot-990bce6e`, `verify-a-78ecff17-8`, and, once the copies are accepted, the three old names in the table. Earlier sections and reports cite the old names: they are the same content.
- Scripts: `tools/davinci_native_probe.py` now points at the new names; `tools/davinci_verify_a.py` accepts `concept-a-current`.
- Usage: /usage identical before and after (49.060351 USD, 1093 events, stale asOf). One burst of object reads hit HTTP 429; the re-run was paced at 1.2 s and had none. (corrected 2026-12-09 after review T-185): the 429 burst is not on disk (content_stdout.txt shows 186 x HTTP 200).

### Ready-to-delete check (2026-12-09, AM-182; read-only, `T180_data/ready.py`, `ready.json`)

| Old branch | Tree objects | Open changes reported | Compared with the kept branches | Reading |
|---|---|---|---|---|
| `concept-a-snapshot-fc08af93` | 992 | 0 | identical to `concept-a-current` (id, type, name) | ready |
| `native-parts-2026-12-09` | 51 | 13 (status still shows the commit before aa13df13) | identical to `concept-a-native-parts`; content compared object by object, 0 differences | ready; the open-changes figure is taken as a stale status, not confirmed |
| `native-probe-2026-12-04` | 42 | 0 | identical to `concept-a-materials` | ready |
| `concept-a-snapshot-990bce6e` | 519 | 0 | 517 ids not in a kept branch (own ids per snapshot): the D-267 data and 130 geometries | superseded state, regenerable from the repo at 990bce6e (corrected 2026-12-09 after review T-185): "regenerable from the repo" was not tested; the labels D-264 / D-266 / D-267 are not in ready.json, whose names only say "Concept A (snapshot ...)" |
| `concept-a-snapshot-559a54f8` | 519 | 0 | 517 ids not in a kept branch: the D-266 data and 130 geometries | superseded state, regenerable |
| `concept-a-snapshot-be7a25b5` | 519 | 517 (all of it reported as uncommitted) | 517 ids not in a kept branch: the D-264 data and 130 geometries | superseded state, regenerable; the uncommitted report is not explained (the import log recorded commit 201) (corrected 2026-12-09 after review T-185): it shares committedHash b3ef3735 with `verify-a-78ecff17-8` in ready.json |
| `concept-a-snapshot-2aba012d` | 651 | 0 | 649 ids not in a kept branch: the first import, 261 geometries, 11 assemblies | superseded state, regenerable |
| `verify-a-78ecff17-8` | 864 | 0 | 13 objects not in a kept branch: attributes and constraints of older claims (CL-A-SM, CL-A-WINDOW-PRED, CL-A-VIB-LOW-LIMIT, CL-A-CNBETA limit) | superseded; the rest is in `concept-a-current` (corrected 2026-12-09 after review T-185): only 8 example names per branch are stored in ready.json, so the 13-object list, including the CL-A-CNBETA limit, cannot be confirmed from disk |

- `main` holds 2 tree objects; nothing was written to it.
- "Not in a kept branch" means older design states in the older layout, not work that exists nowhere else: every object was generated by our import scripts from the repo at the named commit. Not checked: whether anyone added objects by hand in the web app (the API key cannot read branch history; an object added by hand would count among the ids above without being told apart), comments or chats attached to a branch, and attached files.

**Deleted (2026-12-09, AM-184):** Dillon deleted the eight old branches in the web app. Branch list read afterwards (HTTP 200): `concept-a-current`, `concept-a-materials`, `concept-a-native-parts`, `main`. The old names in the earlier sections and in older reports are records of branches that no longer exist; the table above maps the three that were copied.

## 9.15 Results T-171 to T-181 and tally (added 2026-12-09 after review T-185)

Reports: `redesign/qp/A/mechanism/out/T171_report.md`, `T175_report.md`, `T179_report.md`, `T181_report.md`, `knowledge/davinci-loft-2026-12-09.md`; review `docs/audits/2026-12-09-T171-T181-davinci-review.md`. The tally below was derived by the review (T-185), not by the reports, using T-163's one-count-per-id rule (`T163_data/native_count.md`). Not re-derived by the author of this section.

- 16 ids built natively in T-171 to T-181: FIN-005-R, AVN-010, WNG-008-RL, WNG-008-RU, FIN-003-R, FIN-009-R, WNG-006-R, CGE-008, CGE-002-A, AVN-008, FIN-004-R, CGE-006, HRN-004-UR / UL / LR / LL. WNG-012 not built (keep STEP).
- PASS on the pass rule without a facet match: 11 (FIN-005-R, AVN-010, WNG-008-RL, CGE-008, AVN-008, FIN-004-R, CGE-006, HRN-004 x 4). Caveats: HRN-004 passes as 22 solids per station; CGE-006 against a sewn-sheet reference built in T-181; FIN-005-R and WNG-008-RL carry `CAD_MESH_NON_MANIFOLD` warnings and were not export-tested.
- PASS only when circles are built as the STEP's 48-gons: 3 (FIN-003-R, FIN-009-R, CGE-002-A; true-circle builds miss at +0.183 / -0.169 / +0.279 %). CGE-002-A is already inside T-163's 37, so 2 new ids.
- MISS: WNG-006-R (-0.874 %). Extents only: WNG-008-RU. Keep as STEP: WNG-012.
- New ids on top of T-163's 37: 11 + 2 = 13, so 50 ids with a native build that meets the rule (T-169 and T-164 results not recounted by the review).
- Not built, none claimed: FIN-005-L, FIN-003-L, FIN-009-L, FIN-004-L, WNG-006-L, WNG-008-LL, WNG-008-LU.
- Limits: `cmp.py` compares bounding-box sizes only, not positions; every PASS is volume and extents; no STEP export of any native part was run.
- The 137-part classification (35 / 44 / 12 / 46) is a prediction and was not updated; see the note in `davinci-native-classification.md`.
