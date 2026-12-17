# T-154 report: DaVinci native rebuild, 2026-12-08

Full tables: docs/integration/davinci-native-rebuild.md section 9. Data: redesign/qp/A/mechanism/out/T154_data/ (build_r1..r6 and _out files, run.py, analyze.py, parts_expected.json); part sources in T154_data/native/.

Works (quoted compiler/API output): planes front/top/right_plane; rect, circle, polygon, line loops with Coincident; extrude new/symmetric; cut, add, intersect with `target:`; hole(body, {diameter, at, axis, depth}); fillet(body, r); chamfer(body, d); Revolve(s, [0,0,1], 360, opts); sweep(s, path.line(..)); parameter(v, min, max, step); two solids in one object.
Does not: offset plane (not found), translate / rotate / union calls (refused), Shell / Mirror / Pattern classes, loft with usable planes (volume 0), closed spline profile (not achieved).
Numbers: sketch units mm, response in SI; volumes are of the tessellated solid, 0 to -0.2 % vs analytic. Spar 52.44 g vs 52.5 g repo, arm tube 24.95 vs 25.0, fin tube 29.16 vs 29.2, doubler (straight) 1.80 vs 1.7 g (taper not modelled).
No simple flat plate with holes exists in the repo; not written. Usage unchanged at 49.060351 USD / 1093 events (asOf stale 2026-11-09). No commit, no agent route.

## Round 2 (placement, faces, arcs, splines)
Found: assembly documents place bodies: `const a = importPart(external("<geometry uuid>")); a.place({ at: [x,y,z], rotate: [rx,ry,rz] });` (mm, degrees). Spar + two arm tubes placed at CAD positions (common.py:39, 43-46, 85-88) match the STEP bounding boxes within 0.02 mm (spar x 54..66, y +-475, z +-6; arms y +-230.8, z +-160.11 vs 160.13; tilt direction also matches).
Also found: `arc(cx,cy,r,a0deg,a1deg)`, `wire([...])` for head-to-tail chains, `spline(..., {closed:true})`, a closed airfoil-like spline+line profile extrudes, fillet/chamfer on chosen edges via `edges: ["edgeIndex:N"]`, `point(x,y)`.
Not found: sketch on a face, offset plane, SVG call, `Use` as call, usable loft, translate/rotate/union calls. Full "DaVinci CAD limits found" list: docs/integration/davinci-native-rebuild.md section 9.7.
Usage before and after round 2 unchanged (49.060351 USD, 1093 events). Scratch branch only: 5 uncommitted objects posted (ids in T154_data/t154_ids.json). No agent route, no commit.
