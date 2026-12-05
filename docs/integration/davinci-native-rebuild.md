# DaVinci native code geometry probe (T-124 phase 1), 2026-12-04

Question: can concept A parts be authored in DaVinci as native code geometry (no STEP upload)?
Script: `python -I tools/davinci_native_probe.py --phase read|compile|build|all [--build-file <json>]`.
Record: `docs/integration/davinci-native-probe.json` (read-back JSON, every preview-build result).
Project "Concept A" (bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9). Snapshot branch read: `concept-a-snapshot-fc08af93` (read only).
Scratch branch written: **`native-probe-2026-12-04`**, created from main (HTTP 201, base commit b3ef3735).
No agent message route was called; tools were run directly with `invokeTool`; the token and grants were never printed.

## 1. Verdict so far

**Not yet proven.** No native solid has compiled, so no volume or bbox has been measured.
- The DSL is real and server-side: DaVinci's own "CAD Language", compiled by OCCT on the project replica.
- The compiler returns precise error messages (section 3).
- The blocker is that the sketch-plane value is undocumented: 40 spellings were refused (r3-r7 and 29 preview builds).
- Steps 3 and 4 (limits, parametric link, concept A part set, comparison table) were **not run**.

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

Whether `rect(10, 20)` and `circle(5)` are valid sketch calls is **unknown**: the compiler stops at the plane first.

## 5. Capability table

| Capability | Status |
|---|---|
| Post code geometry over REST (no file) | VERIFIED: POST 201 and commit 201; the object exists, but this alone is not success |
| Server compile on demand (tool and preview route) | VERIFIED: the routes answer with compiler diagnostics |
| A solid compiled and measured within 1 % | **NOT achieved** (plane syntax unknown) |
| Extrude with booleans new / add / cut / intersect | DOCUMENTED by compiler messages; not run to a solid |
| Spline profile (airfoil), revolve, holes, fillet, chamfer, SVG profile | DOCUMENTED (v5.0.0 notes); **not run** |
| Loft, sweep, shell | UNKNOWN; not named in any source found; **not run** |
| Translate / rotate placement; multiple solids in one object | UNKNOWN; **not run** (`OnAnchorMate` suggests anchor-based placement) |
| Parametric link to DaVinci attributes (`[uuid]`, `external(...)`, `inputs`) | **Not run**. Hints: `external("<id>")` resolves an object id; `buildCad.paramOverrides`; "model parameters" (v5.0.0) |
| STEP export of compiled code geometry | DOCUMENTED (SDK `exportGeometry`, data-plane `/api/v1/hardware/export`); **not run** |

## 6. Concept A part set and comparison (step 4)

**Not run.** It depends on a first compiled solid. The design sources (`redesign/qp/A/cad/amodel/common.py`, `wing.py`) were not read, and no comparison table exists.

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

Find the plane spelling. Any of these would settle it in one call:
- open one geometry in the web app editor (auto-complete shows the plane names); or
- read the editor's language reference in the app; or
- ask the DaVinci team (Douglas).

Then re-run `--phase build` with a `--build-file`. Steps 3 and 4 follow.

Objects on `native-probe-2026-12-04`: package "Native geometry probe (T-124)" (`uuid5(NS, "native-probe/pkg")`) holding 28 probe geometries (r1 6, r2 4, r3 4, r4 5, r5 2, r6 2, r7 5), with ids `uuid5(NS, "native-probe/<round>/<key>")` (listed under `scratch_rounds` in the record). Examples: r1 box_lower 9f3b0c7c-fe02-54ce-9741-700792d92127; r6 rect 73b3d534-4030-598f-907e-12747c0e44f3. Nothing was deleted.
