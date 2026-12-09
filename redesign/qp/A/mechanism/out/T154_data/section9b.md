
### 9.6 Round 2 (2026-12-08, later): placement, faces, arcs, splines, SVG

Same method (preview builds; builds r7 to r15 in `redesign/qp/A/mechanism/out/T154_data/`). To test placement, five small objects were posted to the scratch branch (not committed): geometry objects "T154 spar tube", "T154 arm tube" and their symmetric variants, and one object of type `assembly`, kind `code` (ids in `t154_ids.json`). `GET /usage` before and after round 2: identical (49.060351 USD, 1093 events, same stale asOf).

**Interface observations (editor screenshots, Dillon, 2026-12-08).** Tools menu outside a sketch: Sketch, SVG, Extrude, Revolve, Fillet, Chamfer, Hole, Mate. There is no Loft, plane, move or pattern entry. Inside a sketch: Select, Line, Rect, Circle, Arc, Spline, Point, Use; sketch toolbar: Mate, Constrain, Dim, Mirror, Delete, Construct, Detach, Values. The FEATURES tree lists a "References" folder and the sketch. The REST API key cannot list objects (`GET /objects`: `403 CREDENTIAL_NOT_PERMITTED, allowed: ["jwt"]`), so no existing assembly object could be read back.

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
