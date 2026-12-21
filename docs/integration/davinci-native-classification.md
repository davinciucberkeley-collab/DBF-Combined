# Concept A parts in DaVinci's native CAD Language: classification (T-155)

Date 2026-12-08. Rule: build everything natively unless it cannot be. Read-only analysis: each verdict comes from reading the part's constructor in `redesign/qp/A/cad/amodel/` against the grammar limits in `docs/integration/davinci-native-rebuild.md` section 9 (T-154). No part was built natively for this table. "NATIVE" means every feature is inside the grammar proven by the T-154 builds, "NATIVE-EFFORT" means it should work but needs several steps or a workaround nobody has built yet, "STEP" means a blocker was found. Data and generator: `redesign/qp/A/mechanism/out/T155_data/`.

**Note (corrected 2026-12-09 after review T-185):** this table is the 2026-12-08 prediction and was not updated. Since T-171 to T-181: WNG-012 moves to keep-as-STEP (5 closed bodies and 8 open sheets, cut by about 25 non-native guest parts); HRN-004 (four) and CGE-006 are built natively (HRN-004 as 22 solids per station, the loop shapes were read in T-179 / T-181; CGE-006 against a sewn-sheet reference built in T-181). See `davinci-native-rebuild.md` section 9.15.

**Row-count check:** table rows = 137, STEP files in `redesign/qp/A/cad/step/parts/` = 137 (the folder also holds `step_check.csv`, which is not a part). Missing ids: none; extra ids: none.

## 1. Summary

| Class | Parts | Meaning |
|---|---|---|
| NATIVE (now) | 35 | every feature inside the proven grammar (tube, rod, prism, revolve, hole) |
| NATIVE-EFFORT | 44 | within the grammar but multi-step: several bodies at offsets built with extrude-then-cut-back, many cuts, or a revolve profile not yet written |
| STEP, made, cannot be native | 12 | blocked by a missing feature (reasons below) |
| STEP, bought vendor parts | 46 | stay STEP for fidelity (12 of them are plain primitives that could go native later) |
| Total | 137 | |

Reasons for the 12 made parts that stay STEP (a part may carry more than one): FILLET 7; LOFT 5; MANYCUTS 4; MESH 4; OBLIQUE 8; OFFSET 4. Tag key: OFFSET = starts or floors off a base plane, OBLIQUE = tilted axis or plane, MANYCUTS = many separate cuts, FILLET = fillets on chosen edges, LOFT, MESH = the source part is a mesh body.

Key assumption (not tested in T-154): a body that must sit off a base plane can be made by extruding past the target and cutting the near part back with a second extrude, or by choosing the part origin so the body starts on a plane. "Open below" cuts also need an extrude direction other than forward or symmetric, which was not tested. Parts that lean on this are NATIVE-EFFORT with "workaround" in the limit column.

The repo STEPs are faceted exports of the Python CAD (`redesign/qp/A/cad/step/README.md`); a native rebuild would be parametric, so tessellated volumes read about 0.1-0.2 % low on round parts against the exact volume (T-154 9.2: `resolvedValues.volume` is tessellated, `massProperties.volume` is exact; T-157). Whether the exported STEPs include the seat cuts (pockets in core, skin and strips) was not checked: unknown.

## 2. Parts table (one row per STEP file)

| Part id | Name | Made / bought | Shape class | Verdict | Blocking limit / note | Constructor (file:line) |
|---|---|---|---|---|---|---|
| AVN-002 | Flight controller Kakute H743-Wing | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP); PCB only | redesign/qp/A/cad/amodel/electrical.py:1334 |
| AVN-003 | Receiver RP3 V2 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/electrical.py:1351 |
| AVN-004 | GPS TBS M10Q | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/electrical.py:1361 |
| AVN-005 | Airspeed sensor MS4525 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/electrical.py:1368 |
| AVN-006 | Pitot probe | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) (size EST) | redesign/qp/A/cad/amodel/electrical.py:1406 |
| AVN-007 | Silicone 30A pads x4 | bought | vendor model | STEP | vendor part drawn as a tilted mesh prism | redesign/qp/A/cad/amodel/electrical.py:1304-1314 |
| AVN-008 | Bay cover (printed) | made | airfoil-following y-prisms (roof band, end walls, annex) + antenna slot cuts | NATIVE-EFFORT | polygons following the skin; walls at y offsets (workaround); about 8 prisms | redesign/qp/A/cad/amodel/electrical.py:1376-1405 |
| AVN-009-S | Pitot silicone tubing | bought | bought part | STEP | 3-D swept route (sweep works only along a straight line) | redesign/qp/A/cad/amodel/electrical.py:1485 |
| AVN-009-T | Pitot silicone tubing | bought | bought part | STEP | 3-D swept route (sweep works only along a straight line) | redesign/qp/A/cad/amodel/electrical.py:1485 |
| AVN-010 | Mounting bosses (printed) | made | about 16 small y-prisms (6 x 6 mm posts with airfoil-shaped feet) at different (x, y) | NATIVE-EFFORT | each post at its own y offset (workaround); many bodies | redesign/qp/A/cad/amodel/electrical.py:1281-1290 |
| AVN-011 | FC carrier (0.5 mm CF) | made | z-prisms: 37 x 37 plate, 4 arm caps and 4 on-edge webs, 4 holes | NATIVE-EFFORT | polygons; z offset (workaround); webs are on-edge strips along tilted arms (unknown angle) | redesign/qp/A/cad/amodel/electrical.py:1315-1322 |
| AVN-012 | M2 nylon spacers x4 | bought | bought part | STEP | bought; a plain ring primitive, could be native later | redesign/qp/A/cad/amodel/electrical.py:1323-1325 |
| AVN-013 | Pad wedges x8 (printed) | made | tilted trapezoid prisms built as a mesh (sz_prism_mesh) | STEP | polygon in a tilted (non-base) plane, mesh body in the source | redesign/qp/A/cad/amodel/electrical.py:1326-1331 |
| CGE-001 | Hub (machined 6061) | made | OpenCASCADE mesh body (centre block with 3 mm edge radii, two octagonal sleeves on tilted 34.4 deg axes, 1.5-2 mm junction fillets), bores, strut sockets by loft | STEP | fillets on chosen edges (edgeIndex not stable), loft of the strut socket boss, sleeves on a tilted axis (only sketch planes through the origin), the body is a mesh in the source | redesign/qp/A/cad/amodel/wing.py:1403-1404 ; redesign/qp/A/cad/amodel/hub_body.py |
| CGE-002-A | Arm tube 10x8 x 552.5 | made | tube with two 4.8 mm exit holes through one wall | NATIVE-EFFORT | tube proven in T-154; holes cut from the base plane (extrude direction sign untested); placed with rotate about x | redesign/qp/A/cad/amodel/wing.py:1420-1426 |
| CGE-002-B | Arm tube 10x8 x 552.5 | made | tube with two 4.8 mm exit holes through one wall | NATIVE-EFFORT | tube proven in T-154; holes cut from the base plane (extrude direction sign untested); placed with rotate about x | redesign/qp/A/cad/amodel/wing.py:1420-1426 |
| CGE-003-LL | Motor cup (printed) | made | plates + sleeve + collar + 2 mm fillets + loft transition + cone + 4 bolt holes | STEP | loft (sleeve to collar), fillets drawn as swept prisms, three coupled planes; STEP is open sheets | redesign/qp/A/cad/amodel/wing.py:1444-1470 |
| CGE-003-LR | Motor cup (printed) | made | plates + sleeve + collar + 2 mm fillets + loft transition + cone + 4 bolt holes | STEP | loft (sleeve to collar), fillets drawn as swept prisms, three coupled planes; STEP is open sheets | redesign/qp/A/cad/amodel/wing.py:1444-1470 |
| CGE-003-UL | Motor cup (printed) | made | plates + sleeve + collar + 2 mm fillets + loft transition + cone + 4 bolt holes | STEP | loft (sleeve to collar), fillets drawn as swept prisms, three coupled planes; STEP is open sheets | redesign/qp/A/cad/amodel/wing.py:1444-1470 |
| CGE-003-UR | Motor cup (printed) | made | plates + sleeve + collar + 2 mm fillets + loft transition + cone + 4 bolt holes | STEP | loft (sleeve to collar), fillets drawn as swept prisms, three coupled planes; STEP is open sheets | redesign/qp/A/cad/amodel/wing.py:1444-1470 |
| CGE-004 | Bridge tube 16x14 (chamfered end) | made | revolve with a 0.8 mm chamfer | NATIVE | one revolve profile | redesign/qp/A/cad/amodel/wing.py:1485-1486 |
| CGE-005-L | V strut 8x6 | made | tube | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1492-1494 |
| CGE-005-R | V strut 8x6 | made | tube | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1492-1494 |
| CGE-006 | Centre node (machined) | made | octagon prism, two end flanges, bridge boss cylinder on x, bore cut on y | NATIVE-EFFORT | polygon prism plus x-axis boss (two planes); flanges at offsets (workaround); STEP is open sheets | redesign/qp/A/cad/amodel/wing.py:1507-1514 |
| CGE-007-L | Strut clamp on spar | made | OCC mesh body (ring, tubular socket at the strut angle, R4 fillet) plus a clip slot | STEP | oblique socket axis, fillet on chosen edges, mesh body in the source | redesign/qp/A/cad/amodel/wing.py:1516-1520 ; redesign/qp/A/cad/amodel/occ_bodies.py |
| CGE-007-R | Strut clamp on spar | made | OCC mesh body (ring, tubular socket at the strut angle, R4 fillet) plus a clip slot | STEP | oblique socket axis, fillet on chosen edges, mesh body in the source | redesign/qp/A/cad/amodel/wing.py:1516-1520 ; redesign/qp/A/cad/amodel/occ_bodies.py |
| CGE-008 | Pack tray (printed) | made | about 5 disjoint boxes (plate, root pad, rib, end walls, tab) with about 36 window cuts, all z-stacked rectangles | NATIVE-EFFORT | only rectangles, but z levels are offsets (workaround) and about 36 window cuts | redesign/qp/A/cad/amodel/wing.py:1522-1526 ; redesign/qp/A/cad/amodel/wing.py:926-963 |
| CGE-009-LL | Doubler 12x10 x 36 (tapered end) | made | revolve with taper plus exit hole cut | NATIVE-EFFORT | taper in the revolve profile (not yet written); hole cut one wall | redesign/qp/A/cad/amodel/wing.py:1429-1436 |
| CGE-009-LR | Doubler 12x10 x 36 (tapered end) | made | revolve with taper plus exit hole cut | NATIVE-EFFORT | taper in the revolve profile (not yet written); hole cut one wall | redesign/qp/A/cad/amodel/wing.py:1429-1436 |
| CGE-009-UL | Doubler 12x10 x 36 (tapered end) | made | revolve with taper plus exit hole cut | NATIVE-EFFORT | taper in the revolve profile (not yet written); hole cut one wall | redesign/qp/A/cad/amodel/wing.py:1429-1436 |
| CGE-009-UR | Doubler 12x10 x 36 (tapered end) | made | revolve with taper plus exit hole cut | NATIVE-EFFORT | taper in the revolve profile (not yet written); hole cut one wall | redesign/qp/A/cad/amodel/wing.py:1429-1436 |
| CGE-010-C | Crossing pin 3 mm x 38 | made | cylinder | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1479-1480 |
| CGE-010-LL | Pin 3 mm carbon rod x 13 | made | cylinder | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1471-1473 |
| CGE-010-LR | Pin 3 mm carbon rod x 13 | made | cylinder | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1471-1473 |
| CGE-010-UL | Pin 3 mm carbon rod x 13 | made | cylinder | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1471-1473 |
| CGE-010-UR | Pin 3 mm carbon rod x 13 | made | cylinder | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1471-1473 |
| FIN-001-L | Fin tube 16x14 x 387 | made | tube | NATIVE | built in T-154 (9.3) | redesign/qp/A/cad/amodel/wing.py:1305 |
| FIN-001-R | Fin tube 16x14 x 387 | made | tube | NATIVE | built in T-154 (9.3) | redesign/qp/A/cad/amodel/wing.py:1305 |
| FIN-002-L | Fin rib tube 25x23 | made | tube | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1308 |
| FIN-002-R | Fin rib tube 25x23 | made | tube | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1308 |
| FIN-003-L | Fin root fitting (machined) | made | ring on z + plug tube on x + end plate + two bore cuts | NATIVE-EFFORT | axes z and x need two sketch planes with offsets (workaround); one revolve cut | redesign/qp/A/cad/amodel/wing.py:1311-1319 |
| FIN-003-R | Fin root fitting (machined) | made | ring on z + plug tube on x + end plate + two bore cuts | NATIVE-EFFORT | axes z and x need two sketch planes with offsets (workaround); one revolve cut | redesign/qp/A/cad/amodel/wing.py:1311-1319 |
| FIN-004-L | Fin fairing (XPS) | made | fairing outline prism along z (symmetric) with a rib groove | NATIVE-EFFORT | rib groove starts off the plane (workaround) | redesign/qp/A/cad/amodel/wing.py:1321-1322 |
| FIN-004-R | Fin fairing (XPS) | made | fairing outline prism along z (symmetric) with a rib groove | NATIVE-EFFORT | rib groove starts off the plane (workaround) | redesign/qp/A/cad/amodel/wing.py:1321-1322 |
| FIN-005-L | Fin node bulkheads (2 plates) | made | two airfoil-cell plates 0.5 mm at y offsets, spar holes | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) | redesign/qp/A/cad/amodel/wing.py:1339-1350 |
| FIN-005-R | Fin node bulkheads (2 plates) | made | two airfoil-cell plates 0.5 mm at y offsets, spar holes | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) | redesign/qp/A/cad/amodel/wing.py:1339-1350 |
| FIN-006-L | Upper rib fairing | made | half-round prism along x with a groove cylinder cut | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1324-1328 |
| FIN-006-R | Upper rib fairing | made | half-round prism along x with a groove cylinder cut | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1324-1328 |
| FIN-009-L | Fin node in-plane plates | made | two bent-to-airfoil polygon plates, notched by the rib | NATIVE-EFFORT | rib notch is a cylinder cut on a different axis (workaround) | redesign/qp/A/cad/amodel/wing.py:1335-1337 |
| FIN-009-R | Fin node in-plane plates | made | two bent-to-airfoil polygon plates, notched by the rib | NATIVE-EFFORT | rib notch is a cylinder cut on a different axis (workaround) | redesign/qp/A/cad/amodel/wing.py:1335-1337 |
| FIN-010-L | Lower rib fairing | made | half-round prism along x with a groove cylinder cut | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1330-1333 |
| FIN-010-R | Lower rib fairing | made | half-round prism along x with a groove cylinder cut | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1330-1333 |
| GER-001-LL | Foot shoe (Onyx) | made | z-ring + cap cylinder (one revolve) + plate box | NATIVE-EFFORT | revolve plus a box add at an offset; the four are mirrors, each built with its own signs | redesign/qp/A/cad/amodel/electrical.py:1559-1562 |
| GER-001-LR | Foot shoe (Onyx) | made | z-ring + cap cylinder (one revolve) + plate box | NATIVE-EFFORT | revolve plus a box add at an offset; the four are mirrors, each built with its own signs | redesign/qp/A/cad/amodel/electrical.py:1559-1562 |
| GER-001-UL | Foot shoe (Onyx) | made | z-ring + cap cylinder (one revolve) + plate box | NATIVE-EFFORT | revolve plus a box add at an offset; the four are mirrors, each built with its own signs | redesign/qp/A/cad/amodel/electrical.py:1559-1562 |
| GER-001-UR | Foot shoe (Onyx) | made | z-ring + cap cylinder (one revolve) + plate box | NATIVE-EFFORT | revolve plus a box add at an offset; the four are mirrors, each built with its own signs | redesign/qp/A/cad/amodel/electrical.py:1559-1562 |
| GER-002-LL | Foot pad EVA/PE 12x15x33 | made | box | NATIVE | - | redesign/qp/A/cad/amodel/electrical.py:1563-1564 |
| GER-002-LR | Foot pad EVA/PE 12x15x33 | made | box | NATIVE | - | redesign/qp/A/cad/amodel/electrical.py:1563-1564 |
| GER-002-UL | Foot pad EVA/PE 12x15x33 | made | box | NATIVE | - | redesign/qp/A/cad/amodel/electrical.py:1563-1564 |
| GER-002-UR | Foot pad EVA/PE 12x15x33 | made | box | NATIVE | - | redesign/qp/A/cad/amodel/electrical.py:1563-1564 |
| HRN-002 | XT90 female + tail | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/electrical.py:1803 |
| HRN-003-L | Phase-lead raceway (printed) | made | x-prism of two nested rectangles + front wall box + 2 window cuts | NATIVE-EFFORT | rectangles only; wall and windows at offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:574-579 |
| HRN-003-R | Phase-lead raceway (printed) | made | x-prism of two nested rectangles + front wall box + 2 window cuts | NATIVE-EFFORT | rectangles only; wall and windows at offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:574-579 |
| HRN-004-LL | Hub conduit (printed) | made | x-prism of a loop + corner boxes + interior cuts + relief cut (loop shapes in the CD table not inspected) | NATIVE-EFFORT | prisms and boxes only (unknown: the run loops are not inspected); offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:582-596 |
| HRN-004-LR | Hub conduit (printed) | made | x-prism of a loop + corner boxes + interior cuts + relief cut (loop shapes in the CD table not inspected) | NATIVE-EFFORT | prisms and boxes only (unknown: the run loops are not inspected); offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:582-596 |
| HRN-004-UL | Hub conduit (printed) | made | x-prism of a loop + corner boxes + interior cuts + relief cut (loop shapes in the CD table not inspected) | NATIVE-EFFORT | prisms and boxes only (unknown: the run loops are not inspected); offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:582-596 |
| HRN-004-UR | Hub conduit (printed) | made | x-prism of a loop + corner boxes + interior cuts + relief cut (loop shapes in the CD table not inspected) | NATIVE-EFFORT | prisms and boxes only (unknown: the run loops are not inspected); offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:582-596 |
| HWC-001 | M2 pan screws x4 | bought | bought part | STEP | bought hardware (k9.hw_screw); standard fastener, could be native later | redesign/qp/A/cad/amodel/electrical.py:1341 |
| HWC-002-L | Servo arm screw M2x8 | bought | bought part | STEP | bought hardware; standard fastener, could be native later | redesign/qp/A/cad/amodel/electrical.py:1525-1526 |
| HWC-002-R | Servo arm screw M2x8 | bought | bought part | STEP | bought hardware; standard fastener, could be native later | redesign/qp/A/cad/amodel/electrical.py:1525-1526 |
| HWC-003 | M2 thin nuts x4 | bought | bought part | STEP | bought hardware; standard fastener, could be native later | redesign/qp/A/cad/amodel/electrical.py:1345 |
| MEC-001-L | Servo EMAX ES3054HV | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/electrical.py:1511-1513 |
| MEC-001-R | Servo EMAX ES3054HV | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/electrical.py:1511-1513 |
| MEC-002-L | Servo arm | bought | bought part | STEP | bought; spline hub and hole row (could be a native prism later) | redesign/qp/A/cad/amodel/electrical.py:1516-1519 |
| MEC-002-R | Servo arm | bought | bought part | STEP | bought; spline hub and hole row (could be a native prism later) | redesign/qp/A/cad/amodel/electrical.py:1516-1519 |
| MEC-003-L | Pushrod DuBro 2-56 + clevis | bought | bought part | STEP | bought; rod and clevis cheeks (STEP is open sheets) | redesign/qp/A/cad/amodel/electrical.py:1545-1552 |
| MEC-003-R | Pushrod DuBro 2-56 + clevis | bought | bought part | STEP | bought; rod and clevis cheeks (STEP is open sheets) | redesign/qp/A/cad/amodel/electrical.py:1545-1552 |
| MEC-004-L | Control horn core (printed) | made | y-prism of a 10-point profile + hole, plus a 2 mm rib prism | NATIVE-EFFORT | two prisms at y offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:1530-1535 |
| MEC-004-R | Control horn core (printed) | made | y-prism of a 10-point profile + hole, plus a 2 mm rib prism | NATIVE-EFFORT | two prisms at y offsets (workaround) | redesign/qp/A/cad/amodel/electrical.py:1530-1535 |
| MEC-005-L | Clevis pin 1.0 x 4.4 | bought | bought part | STEP | bought; plain cylinder, could be native later | redesign/qp/A/cad/amodel/electrical.py:1553-1555 |
| MEC-005-R | Clevis pin 1.0 x 4.4 | bought | bought part | STEP | bought; plain cylinder, could be native later | redesign/qp/A/cad/amodel/electrical.py:1553-1555 |
| MEC-008-L | Z-bend keeper (printed) | made | two stacked z-prisms with a hole | NATIVE-EFFORT | stack offset (workaround) | redesign/qp/A/cad/amodel/electrical.py:1520-1523 |
| MEC-008-R | Z-bend keeper (printed) | made | two stacked z-prisms with a hole | NATIVE-EFFORT | stack offset (workaround) | redesign/qp/A/cad/amodel/electrical.py:1520-1523 |
| MEC-009-L | Horn CF cheeks x2 | made | two y-prisms of the horn profile on either side of the core | NATIVE-EFFORT | offset (workaround) | redesign/qp/A/cad/amodel/electrical.py:1536-1541 |
| MEC-009-R | Horn CF cheeks x2 | made | two y-prisms of the horn profile on either side of the core | NATIVE-EFFORT | offset (workaround) | redesign/qp/A/cad/amodel/electrical.py:1536-1541 |
| PRP-001-LL | Motor SunnySky X2216 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:262-272 |
| PRP-001-LR | Motor SunnySky X2216 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:262-272 |
| PRP-001-UL | Motor SunnySky X2216 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:262-272 |
| PRP-001-UR | Motor SunnySky X2216 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:262-272 |
| PRP-002-LL | Prop APC 9x4.5 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP): lofted blades | redesign/qp/A/cad/amodel/propulsion.py:306-308 |
| PRP-002-LR | Prop APC 9x4.5 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP): lofted blades | redesign/qp/A/cad/amodel/propulsion.py:306-308 |
| PRP-002-UL | Prop APC 9x4.5 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP): lofted blades | redesign/qp/A/cad/amodel/propulsion.py:306-308 |
| PRP-002-UR | Prop APC 9x4.5 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP): lofted blades | redesign/qp/A/cad/amodel/propulsion.py:306-308 |
| PRP-003 | ESC SpeedyBee BLS 35A | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:315-320 |
| PRP-004-LL | Prop adapter + washer | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:290-300 |
| PRP-004-LR | Prop adapter + washer | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:290-300 |
| PRP-004-UL | Prop adapter + washer | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:290-300 |
| PRP-004-UR | Prop adapter + washer | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/propulsion.py:290-300 |
| PRP-005-LL | M5 nyloc nut | bought | bought part | STEP | bought hardware; hex prism, could be native later | redesign/qp/A/cad/amodel/propulsion.py:301-305 |
| PRP-005-LR | M5 nyloc nut | bought | bought part | STEP | bought hardware; hex prism, could be native later | redesign/qp/A/cad/amodel/propulsion.py:301-305 |
| PRP-005-UL | M5 nyloc nut | bought | bought part | STEP | bought hardware; hex prism, could be native later | redesign/qp/A/cad/amodel/propulsion.py:301-305 |
| PRP-005-UR | M5 nyloc nut | bought | bought part | STEP | bought hardware; hex prism, could be native later | redesign/qp/A/cad/amodel/propulsion.py:301-305 |
| PRP-006-LL | X-mount 34 x 34 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) (plate with screws and nuts) | redesign/qp/A/cad/amodel/propulsion.py:274-289 |
| PRP-006-LR | X-mount 34 x 34 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) (plate with screws and nuts) | redesign/qp/A/cad/amodel/propulsion.py:274-289 |
| PRP-006-UL | X-mount 34 x 34 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) (plate with screws and nuts) | redesign/qp/A/cad/amodel/propulsion.py:274-289 |
| PRP-006-UR | X-mount 34 x 34 | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) (plate with screws and nuts) | redesign/qp/A/cad/amodel/propulsion.py:274-289 |
| PWR-001 | Pack 4S 2800 mAh | bought | vendor model | STEP | vendor geometry (fidelity rule: stays STEP) | redesign/qp/A/cad/amodel/electrical.py:1185 |
| PWR-002 | Pack straps x2 | bought | bought part | STEP | bought; webbing loop (could be a native sweep, unverified) | redesign/qp/A/cad/amodel/electrical.py:1199 |
| PWR-003 | Anti-slip pad 100 x 30 x 1 | bought | bought part | STEP | bought; plain slab, could be native later | redesign/qp/A/cad/amodel/electrical.py:1196 |
| WNG-001 | Wing core (XPS) | made | constant-chord S5010 prism along y (not tapered) plus about 30 box/prism pockets, slots, grooves | STEP | pockets and slots with floors or starts off the base planes, "open below" cuts (extrude direction other than forward/symmetric untested), round groove on an oblique axis (revolve cut about a rotated axis); the outer prism alone is native (closed spline/polygon airfoil built in T-154) | redesign/qp/A/cad/amodel/wing.py:1154-1262 |
| WNG-002 | Spar CF tube 12x10 x 950 | made | tube | NATIVE | built and mass-checked in T-154 (9.3) | redesign/qp/A/cad/amodel/wing.py:1167-1168 |
| WNG-003-C | Spar plug | made | short tube along y | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1169-1171 |
| WNG-004-L | Spar plug | made | short tube along y | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1169-1171 |
| WNG-004-R | Spar plug | made | short tube along y | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1169-1171 |
| WNG-005-L | Spar plug | made | short tube along y | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1169-1171 |
| WNG-005-R | Spar plug | made | short tube along y | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1169-1171 |
| WNG-006-L | Elevon | made | aft section prism along y (k9.elevon, same loop at both ends, so a prism not a loft) with a 2.2 mm horn rib slot cut | NATIVE-EFFORT | prism and slot are native; the slot starts off the base plane (workaround); glass skin is not drawn separately | redesign/qp/A/cad/amodel/wing.py:1172-1174 ; redesign/fusion/k09kit.py:416 |
| WNG-006-R | Elevon | made | aft section prism along y (k9.elevon, same loop at both ends, so a prism not a loft) with a 2.2 mm horn rib slot cut | NATIVE-EFFORT | prism and slot are native; the slot starts off the base plane (workaround); glass skin is not drawn separately | redesign/qp/A/cad/amodel/wing.py:1172-1174 ; redesign/fusion/k09kit.py:416 |
| WNG-007-L | Elevon balance (lead block + 2 tabs) | made | three y-prisms of polygon loops at y offsets | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) for the three bodies | redesign/qp/A/cad/amodel/wing.py:1175-1179 |
| WNG-007-R | Elevon balance (lead block + 2 tabs) | made | three y-prisms of polygon loops at y offsets | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) for the three bodies | redesign/qp/A/cad/amodel/wing.py:1175-1179 |
| WNG-008-LL | Lens cap with stop bosses | made | about 8 y-prisms of polygon loops (arch, end walls, bosses, flanges) added together | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) for each prism; many add steps | redesign/qp/A/cad/amodel/wing.py:1180-1189 |
| WNG-008-LU | Lens cap with stop bosses | made | about 8 y-prisms of polygon loops (arch, end walls, bosses, flanges) added together | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) for each prism; many add steps | redesign/qp/A/cad/amodel/wing.py:1180-1189 |
| WNG-008-RL | Lens cap with stop bosses | made | about 8 y-prisms of polygon loops (arch, end walls, bosses, flanges) added together | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) for each prism; many add steps | redesign/qp/A/cad/amodel/wing.py:1180-1189 |
| WNG-008-RU | Lens cap with stop bosses | made | about 8 y-prisms of polygon loops (arch, end walls, bosses, flanges) added together | NATIVE-EFFORT | offset-plane workaround (extrude then cut back) for each prism; many add steps | redesign/qp/A/cad/amodel/wing.py:1180-1189 |
| WNG-009-L | Hinge damper stator | made | coaxial revolve (housing, end disc, pin) about the y axis | NATIVE | one revolve profile, then placed | redesign/qp/A/cad/amodel/wing.py:1206-1209 |
| WNG-009-R | Hinge damper stator | made | coaxial revolve (housing, end disc, pin) about the y axis | NATIVE | one revolve profile, then placed | redesign/qp/A/cad/amodel/wing.py:1206-1209 |
| WNG-010-L | Hinge damper rotor | made | coaxial revolve (sleeve + flange) | NATIVE | one revolve profile | redesign/qp/A/cad/amodel/wing.py:1202-1204 |
| WNG-010-R | Hinge damper rotor | made | coaxial revolve (sleeve + flange) | NATIVE | one revolve profile | redesign/qp/A/cad/amodel/wing.py:1202-1204 |
| WNG-011 | Glass skin shell, ply 1 | made | airfoil shell prism (two nested loops, 0.054 mm wall) with the same openings as the core | STEP | same openings as the core (23 guest seats cut as pockets); 0.054 mm wall also near the tessellation limit; outer shell alone is native | redesign/qp/A/cad/amodel/wing.py:1266 |
| WNG-012 | Cove CF strip | made | extruded 6 x 0.5 mm profile, y +-400, interrupted for guests | NATIVE-EFFORT | native outline; the interruptions are box cuts at offsets (workaround) | redesign/qp/A/cad/amodel/wing.py:1268 |
| WNG-013-L | Centre bulkhead 0.5 mm CF | made | airfoil-cell polygon plate with 12 mm spar hole | NATIVE | polygon extrude plus a circle cut; slot and I2C hole as extra cuts | redesign/qp/A/cad/amodel/wing.py:1280-1281 |
| WNG-013-R | Centre bulkhead 0.5 mm CF | made | airfoil-cell polygon plate with 12 mm spar hole | NATIVE | polygon extrude plus a circle cut; slot and I2C hole as extra cuts | redesign/qp/A/cad/amodel/wing.py:1280-1281 |
| WNG-014-L | Glass skin plies 2-3 | made | airfoil shell prism /y/ 52..400 with the same openings | STEP | same openings as the core; outer shell alone is native | redesign/qp/A/cad/amodel/wing.py:1275 |
| WNG-014-R | Glass skin plies 2-3 | made | airfoil shell prism /y/ 52..400 with the same openings | STEP | same openings as the core; outer shell alone is native | redesign/qp/A/cad/amodel/wing.py:1275 |
| WNG-015-L | Fixed trailing-edge strip | made | constant section prism along y (polygon), tape skin not modelled | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1161-1163 |
| WNG-015-R | Fixed trailing-edge strip | made | constant section prism along y (polygon), tape skin not modelled | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1161-1163 |
| WNG-016 | Fixed trailing-edge strip, centre | made | constant section prism, symmetric about y = 0 | NATIVE | - | redesign/qp/A/cad/amodel/wing.py:1165-1166 |

## 3. Recommended build order

Model each part about its own origin (the planes pass through the origin). Build the right-hand part and write the left as its own geometry with negated coordinates (no mirror call). Then place in an assembly document with `importPart` and `place({ at, rotate })`. Batches of about 10, simplest first. NATIVE parts: 35; NATIVE-EFFORT parts: 44.

- NATIVE batch 1: WNG-002, FIN-001-R, FIN-001-L, FIN-002-R, FIN-002-L, CGE-005-R, CGE-005-L, WNG-003-C, WNG-004-L, WNG-004-R
- NATIVE batch 2: WNG-005-L, WNG-005-R, CGE-010-LL, CGE-010-LR, CGE-010-UL, CGE-010-UR, CGE-010-C, CGE-004, GER-002-LL, GER-002-LR
- NATIVE batch 3: GER-002-UL, GER-002-UR, WNG-010-L, WNG-010-R, WNG-009-L, WNG-009-R, FIN-006-L, FIN-006-R, FIN-010-L, FIN-010-R
- NATIVE batch 4: WNG-015-L, WNG-015-R, WNG-016, WNG-013-L, WNG-013-R

Then the NATIVE-EFFORT parts, simplest first. Test the offset workaround on the first part of batch 2 (the keepers) before the rest:

- NATIVE-EFFORT batch 1: CGE-002-A, CGE-002-B, CGE-009-LL, CGE-009-LR, CGE-009-UL, CGE-009-UR, MEC-008-L, MEC-008-R, MEC-004-L, MEC-004-R
- NATIVE-EFFORT batch 2: MEC-009-L, MEC-009-R, WNG-007-L, WNG-007-R, FIN-004-L, FIN-004-R, FIN-005-L, FIN-005-R, FIN-009-L, FIN-009-R
- NATIVE-EFFORT batch 3: FIN-003-L, FIN-003-R, GER-001-LL, GER-001-LR, GER-001-UL, GER-001-UR, WNG-012, WNG-006-L, WNG-006-R, CGE-006
- NATIVE-EFFORT batch 4: HRN-003-L, HRN-003-R, CGE-008, AVN-011, AVN-008, AVN-010, HRN-004-LL, HRN-004-LR, HRN-004-UL, HRN-004-UR
- NATIVE-EFFORT batch 5: WNG-008-LL, WNG-008-LU, WNG-008-RL, WNG-008-RU

Sub-assemblies that could be placed natively once the batches exist (anything still STEP is placed as an imported STEP):

- Spar group: WNG-002 plus 5 plugs (NATIVE now); placement proven in T-154 9.6.
- Arm group: 2 arm tubes, 4 doublers, 5 pins; the hub CGE-001 and cups CGE-003 stay STEP, so the cage is a mixed assembly.
- Fin group, each side: tube, rib tube, root fitting, fairing, 2 rib fairings, node bulkheads, node plates, foot shoes and pads (all native or effort). The fairing slots depend on the wing core, which stays STEP.
- Elevon group, each side: elevon, balance, 2 caps, damper rotor and stator, horn core and cheeks, keeper; servo, arm, pushrod, clevis are bought STEP.
- Not nativeable as a group: the wing (core, skin, plies stay STEP), propulsion (vendor parts), avionics bay (vendor boards, with native printed bosses, carrier and cover).

## 4. What DaVinci would need to add

Counts are made parts only (bought parts excluded). "Blocks" counts STEP parts blocked by the gap; "makes harder" counts NATIVE-EFFORT parts that rely on a workaround for the same gap.

| Missing feature | Blocks (STEP) | Makes harder (NATIVE-EFFORT) | What it would unlock |
|---|---|---|---|
| Offset / datum plane, or a start-offset option on extrude (also sketch on face) | 4 | 44 | removes the extrude-and-cut-back workaround; makes the wing core pockets reachable |
| Sketch on an arbitrary plane or revolve about a tilted axis | 8 | 0 | hub sleeves, strut sockets, pad wedges, strut groove in the core |
| Working loft between parallel sketches (needs offset planes) | 5 | 0 | cup and hub transitions |
| Reliable edge selection for fillet and chamfer (stable ids, or select by face) | 7 | 0 | hub, cups, clamps |
| Native route for source mesh bodies (none today) | 4 | 0 | hub, clamps, pad wedges |
| Pattern or multi-body sketch cuts (LinearPattern, Mirror); many separate cuts today | 4 | 11 | core pockets, tray windows, bosses |

The STEP counts sum to more than 12 because some parts have more than one cause. Other gaps from section 9.7 that touch this table: no translate/rotate/mirror inside a geometry (left and right parts are each built with negated coordinates), the `place` spelling is undocumented, SVG import is not available as a call, vendor parts have no source-level equivalent.

## Method limits

Verdicts are judgements from reading code, not builds. Unknown: whether seat cuts are in the exported STEPs; the shapes of the HRN-004 conduit loops and the AVN-011 carrier webs (marked in the table); whether the extrude-then-cut-back workaround and cuts in the negative direction work in DaVinci. Suggested next step: build WNG-007-R natively to test the workaround.
