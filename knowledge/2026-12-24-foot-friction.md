# Foot friction for a 12 x 15 mm foam landing foot (T-352a)

All sources read 2026-12-24. No TEMPLATE-approaches.md exists in `knowledge/`, so the layout follows the task brief.

## Answer

**No source was found that measures EVA or XPS foam, or any of the cure faces as a small pad, on grass, dirt, asphalt, concrete or plywood at our load.** The numbers below are stand-in materials (rubber for EVA, wood for birch ply, glass fibre for glass-epoxy) or different test rigs. The design values are judgement (EST), not measurements. Confirm them with the pull test.

Contact pressure for our foot (formula: load / (0.012 x 0.015 m2)): 28 kPa at 5 N, 333 kPa at 60 N.

Cells read "low / typical / upper [source]". A single number is all the source gave. "-" means nothing found. Static and sliding are marked s and k; "?" means the source did not say which.

| Surface | EVA (rubber used as stand-in) | XPS (EPS or PS used as stand-in) | UHMW-PE, PTFE, HDPE, PP faces | Birch ply disc (wood stand-in) | Glass-epoxy disc (glass fibre stand-in) |
|---|---|---|---|---|---|
| Grass, dry | 0.35 s/? (tyre, rubber) [1][2] | - | - | - | 0.15 ? [2] |
| Grass, wet | - | - | - | - | - |
| Packed dirt | - | - | - (steel skid 0.5 on dry sandy clay [5]) | - | - |
| Asphalt, dry | 0.5 k / - / 0.9 s [1] | - | - | - | - |
| Asphalt, wet | 0.25 / - / 0.75 s [1] | - | - | - | - |
| Concrete, dry | 0.6 / 0.7 / 0.85 s [1][2] | - | PTFE-coated Kevlar 0.48 k; Teflon-impregnated glass 0.59 k [5] | 0.6 to 0.62 s/? [1][2] | 0.2 ? [2] |
| Concrete, wet | 0.45 / - / 0.75 s [1] | - | - | - | - |
| Plywood, bare or varnished | - | - | - | wood on wood 0.25 to 0.5 s; wet wood 0.2 s [1] | - |
| Smooth PE sheet or tarp | - | EPS on smooth HDPE: 0.23 k (residual) / 0.25 / 0.29 peak [3] | - | - | - |

Low-friction faces on other counterfaces (not our surfaces): PTFE on PTFE 0.04 s and k, PTFE on steel 0.05 to 0.2 s, polyethylene on steel 0.2 s [1]; PTFE grades 0.06 to 0.13 and PE 0.20, normally against steel [6]. **Do not use these as ground values.** On concrete the only measured low-friction covers gave 0.48 to 0.59 [5], not 0.05 to 0.2.

### Upper value to design for (all EST)

| Surface | Bare foam (EVA or XPS) | With a low-friction face | Basis |
|---|---|---|---|
| Asphalt | 0.9 | 0.6 | rubber upper [1]; face: 0.48 to 0.59 measured on concrete [5] |
| Concrete | 0.85 | 0.6 | [1], [5] |
| Plywood, bare or varnished | 0.9 | 0.5 | judgement only |
| PE sheet or tarp | 0.6 | 0.4 | judgement only; EPS on smooth HDPE was 0.29 [3] |
| Grass, dry or wet, sliding | 0.7 | 0.5 | judgement only; measured values are 0.15 to 0.35 for other materials [1][2] |
| Packed dirt, sliding | 0.8 | 0.6 | judgement only; steel skid 0.5 [5] |
| Grass or dirt, foot digs in | no friction limit: treat as a trip | same | see below |

XPS may crush or wear on asphalt and concrete, so its effective coefficient there could differ from any table value (EST, not sourced).

### Dig-in on grass and dirt

- This is not friction. No source was opened that gives an obstruction or trip coefficient for helicopter dynamic rollover. It is **not found**.
- Nearest measured analogue: cleated sports shoes on dry natural grass gave traction coefficients of 1.61 to 1.81 under 90.67 kg vertical load [7]. Our foot has no cleats and far less load, so this shows only that values above 1 are possible on turf.
- EST design rule: on grass and dirt, check a second case where the foot cannot move sideways at all, with the load limited by leg and foot strength and by the aircraft tipping. A face with lower friction does not cure this case.

## Sources

| # | URL | What was read there | Load and method | Match to our case |
|---|---|---|---|---|
| 1 | https://www.engineeringtoolbox.com/friction-coefficients-d_778.html | Table: rubber on concrete 0.6 to 0.85 dry, 0.45 to 0.75 wet; rubber on asphalt 0.9 s, 0.5 to 0.8 k dry, 0.25 to 0.75 wet; car tyre on grass 0.35; wood on concrete 0.62; wood on wood 0.25 to 0.5, wet 0.2; PTFE, polyethylene, polystyrene rows (PS on PS 0.5, PS on steel 0.3 to 0.35) | Not stated | Poor: handbook values, solid rubber, not EVA foam |
| 2 | https://casex.readthedocs.io/en/latest/_modules/casex/friction_coefficient.html | Concrete: rubber 0.7, wood 0.6, glass fibre 0.2, aluminium 0.4, steel 0.45. Grass: rubber 0.35, glass fibre 0.15. Soil: steel 0.4 | None; the authors call these best guesses of unconfirmed reliability, with no s or k | Poor |
| 3 | https://geofoam.syr.edu/members/friction.html | Geofoam on smooth HDPE: peak 0.29, residual 0.23, "about 0.25" at any stress; textured HDPE about 1.0; foam on foam peak 0.75 to 0.85 | Direct shear, about 25 to 45 kPa | Fair for XPS on smooth plastic sheet: EPS, not XPS; our pressure reaches 333 kPa |
| 4 | https://cello-foam.files.svdcdn.com/production/documents/TN100-Geofoam-Coefficient-of-Friction-January-10-2022.pdf | EPS on EPS: 0.5 to 0.7 in literature; above 0.7 residual and 0.9 peak in one study; 0.6 often assumed. Text extracted locally from the PDF | ASTM D5321 direct shear | Poor: foam on foam only |
| 5 | https://ntrs.nasa.gov/api/citations/20100019313/downloads/20100019313.pdf (redirects to NASA file storage) | MD-500 helicopter skids towed on a load cell: 0.38 concrete, 0.5 dry sandy clay. Energy absorber covers on concrete: 0.48 PTFE-coated Kevlar, 0.59 Teflon-impregnated glass. Text extracted locally | 2808 lb test mass for skids; average drag force | Fair for method and for "low-friction face on rough concrete"; very different load and size |
| 6 | https://www.azom.com/article.aspx?ArticleID=4094 | PTFE grades 0.06 to 0.13; PE 0.20; polypropylene not listed with a value | Method not stated; counterface normally steel | Poor |
| 7 | https://d.lib.msu.edu/etd/26499/FULL_TEXT/view | 1996 thesis, shoe traction on natural grass and artificial turf: dry grass 1.61 to 1.81. First 100,000 of 111,986 characters read; wet grass numbers were not in that part | PENNFOOT rig, 90.67 kg vertical load, cleated shoes | Dig-in analogue only |

## Pull test (proposed)

1. Faces: EVA, XPS, and each cure face bonded to foam, all 12 x 15 mm. Mount three on one rigid board in a triangle so it cannot tip; pull string within 3 mm of the ground, level.
2. Load per foot: 5, 20 and 60 N (dead weight plus board, divided by 3; weigh the whole sled).
3. Surfaces: dry grass, wet grass (soaked), packed dirt, asphalt, concrete, bare ply, varnished ply, tarp.
4. Pull speed about 50 mm/s by hand for 0.5 m; video the scale. Record the breakaway peak (static) and the steady mean (sliding); mu = pull / weight.
5. Repeats: 5 per case on fresh ground, two directions; drop to 20 and 60 N first if time is short.
6. Record also: any dig-in, snag or stop (mark as trip, not a mu), face wear, foam crush, peel, surface wetness, temperature, grass height.
7. Use a 1 to 5 kg scale for the 15 N sled if possible; a 10 kg load cell is coarse at low load (EST). Design from the highest of the 5 runs.

## What was not found

- EVA foam on any of our surfaces. One likely study (academia.edu, shoe sole materials on floors) returned HTTP 403 and was not retried.
- XPS on anything. Only EPS or solid polystyrene.
- UHMW-PE tape, PTFE tape, HDPE sheet or polypropylene tape on grass, dirt, asphalt, concrete or plywood. A search of 3M UHMW tape pages showed no coefficient in the result text (pages not opened).
- Anything on varnished plywood; anything on wet grass or wet dirt.
- Polyethylene tarp as a surface for any face except the HDPE membrane stand-in.
- A rollover obstruction or trip coefficient, and any design standard value for soft ground.
- Leads seen only in search results, not opened, so no numbers are taken from them: NASA skid reports 19800004772 (flat and keeled skids), 19660008883 (X-15 lakebed skids), 19980227749 (TN D-448, skids on runways).
