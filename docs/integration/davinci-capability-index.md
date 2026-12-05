# DaVinci capability index (T-117)

Checked 2026-12-04 from repo docs and tool headers only. No DaVinci API call. `.env` not read.
Labels: **VERIFIED** = we ran it and read it back (incl. the user's web-app view where recorded). **DOCUMENTED** = DaVinci docs only, as quoted in our notes. **UNKNOWN** = not found; "—" where no value.
Short names (in `docs/integration/`): S = DAVINCI.md, F = davinci-findings.md, R = davinci-research.md, M = davinci-mapping.md, VP = davinci-verification-plan.md, VR = davinci-verification-run.md, I23 = davinci-import-2026-11-23.md. Numbers are line numbers.

## Answer: native geometry creation?
**No.** No endpoint creates solids, sketches, extrudes or lofts, by API or by the DaVinci agent. Geometry comes only from file upload (STEP). GLB is stored as a reference, not geometry.
- M:31: "geometry | `kind` string (docs: code CadQuery, step, onshape); data field name not found".
- I23:85: "a STEP upload creates a real `geometry` object over REST", with `kind: "code"`, `data: const base = importShape(external(...))`.
- I23:106: assembly `geometries` returns 400 "not a field of type assembly"; assembly takes only common fields plus `kind`.
- S:8: "There is no agent:message scope, so DaVinci's AI agent cannot be run." R:16: Geometries toolbox is `MeasureModel` only (distances, bounding boxes, volumes); no sketch or extrude tool named.
- Upload route: data-plane POST `.../api/v1/file/upload/...` with a session grant (I23:41).

## 1. Native creation
| Item | Status | Evidence |
|---|---|---|
| Packages | VERIFIED | VR:26 (23 of 23 in tree); I23:8-17 |
| Parts with attributes (mass, CG, cost) | VERIFIED | I23:12, I23:43 (131 parts) |
| Attributes: value, unit (USD, g, mm, kg*m^2) | VERIFIED | I23:19-21; VR:20 |
| Live equations over `[uuid]` refs | VERIFIED | VR:13 (resolvedValue 6); VR:33 (20 live calcs) |
| Requirements | VERIFIED | I23:14 (45); VR:31 (23) |
| Constraints (equation, true/false) | VERIFIED | VR:74, VR:86 |
| Tests (object only, no results) | VERIFIED | VR:32 (16); I23:15 (11) |
| Reference objects (URL, documentation) | VERIFIED | VR:17, VR:29-30 |
| BOM-like parts plus "BOM total" | VERIFIED | I23:13 (53 items) |
| Resource, risk, requirement "satisfied", simulation object | DOCUMENTED, never created | M:23, M:24, M:27, M:33 |
| Code object (Python `language`, `code`) | DOCUMENTED, never executed | R:35-39; M:29 |
| Document or decision body | UNKNOWN | M:88 ("shape of `body` not found") |
| Relationships (verifies, connect) | UNKNOWN, no REST route | I23:27; M:46; VP:17 |
| Pages / dashboards (HTML, script) | VERIFIED NOT possible | I23:49 |
| Sketch, extrude, loft, solid primitives | UNKNOWN, not found | R:16; M:9-44 |

## 2. Import
| Item | Status | Evidence |
|---|---|---|
| STEP, faceted AP214, multi-body | VERIFIED | I23:85; I23:101 (129 parts, 245 bodies) |
| STEP with open or non-manifold shells | VERIFIED accepted | I23:101 (9 parts) |
| STEP with zero-area faces | VERIFIED failure, fixed | I23:97 ("Bnd_Box is void") |
| GLB | VERIFIED as reference, not geometry | I23:40-41 (HTTP 200) |
| Triangle mesh directly | UNKNOWN; converted to STEP | I23:97 (`tools/mesh_to_step.py`) |
| 25.4 MB whole-aircraft STEP upload | VERIFIED | F:203 (HTTP 200) |
| 25.4 MB STEP Compile | VERIFIED failure | F:209 `CAD_OCCT_ERROR: socket hang up`; S:70 |
| 12.7 MB lite STEP | VERIFIED renders (user view) | F:209; S:45 |
| Per-file size limit | UNKNOWN | "limit 100 MB" (I23:101) is Free plan storage (R:54) |
| Triangle limit "20k" | UNKNOWN | I23:83, no source cited |
| Account storage | VERIFIED: 1.0 GB hit (413), raised to 50 GB; 23.6 MB of small STEP used 396 MB | S:68; F:60, F:198-201 |

## 3. Parametric edit
| Item | Status | Evidence |
|---|---|---|
| Equation recomputes on input change | VERIFIED, by delete and re-add | VR:14 (pD = 15) |
| Object update (PATCH) | VERIFIED NOT available (403, JWT only) | I23:106 |
| Re-parent or move object | VERIFIED NOT possible; POST with existing id makes a new object | I23:106 |
| `@name` equation references | VERIFIED failure (syntax error) | VR:12; use `[uuid]` (VR:13) |
| Geometry feature edit | UNKNOWN | M:31 |

## 4. Simulations and analyses
| Item | Status | Evidence |
|---|---|---|
| Math.js equations as analyses | VERIFIED | VR:47-49 (298 rows; 14 UNREAD, see 5) |
| Geometry measures: volume, bbox, centroid | VERIFIED | I23:86; I23:111 (max 0.0118 %) |
| Statics, modal, thermal, multibody, controls | DOCUMENTED, not run | R:22-26 |
| Simulation toolbox, RunSimulation | UNKNOWN, not run | R:20; R:38 |
| Aerodynamics, flight dynamics, landing gear | DOCUMENTED absent | R:29-32 |
| Iterative solves, array min/max, table lookups | DOCUMENTED limit | VR:352-445 (SKIPPED list) |

## 5. Unreliable or unsupported
| What | Status | Evidence |
|---|---|---|
| `childrenCount` shows only the last commit's children | VERIFIED | VR:488; `redesign/qp/A/mechanism/out/AM099_data/davinci_cad_rebuild_fc08af93.log` (count check after commit 201) |
| Assembly renders nothing; Compile "source is required" | VERIFIED | F:203; S:69 |
| Branch create HTTP 500 but branch created | VERIFIED | VR:10; F:228 |
| Commit 500, 409 lease, 503 PROJECT_NOT_READY | VERIFIED | VR:490 |
| Upload 500 mid-batch; 401 grant expiry mid-run | VERIFIED | S:71; F:201, F:216 |
| 14 GET reads UNREAD after run 9; fix not verified | VERIFIED | VR:337-350, VR:487 |
| 5 superseded objects not deletable (500) | VERIFIED | VR:486 |
| Branch delete with token: 403 | VERIFIED | F:189-190; S:67 |
| Project delete did not free storage | VERIFIED | F:198 |
| Upload object names not applied | VERIFIED | S:72; I23:41 |
| Usage endpoint misses indexing charges (asOf 2026-11-09) | VERIFIED | S:59; F:168, F:208 |
| Token expiry (401) | VERIFIED; 90-day max DOCUMENTED | F:27, F:214 |
| Scripts default to deleted project "API Test" | VERIFIED by code | `tools/davinci_import_a.py` l.13; S:11; F:196 |

## 6. Export paths
| Item | Status | Evidence |
|---|---|---|
| Read tree; read resolved values by GET | VERIFIED | F:121-126; I23:86 |
| Export object to file (PDF, docx) | DOCUMENTED | F:36 |
| Simulation plot export (JSON, CSV, PNG) | DOCUMENTED | F:53 (`ExportSimulationPlot`) |
| Geometry export back to STEP or GLB | UNKNOWN, no route found | — |
| Our result records (JSON, logs) | VERIFIED | VR:3; AM099_data logs |

## 7. dbf-hangar hook
| Item | Status | Evidence |
|---|---|---|
| `core/hangar/adapters/davinci.py` (stub, SKIP) | DOCUMENTED (external repo, not opened) | F:11 |
| `plane davinci push` / `pull` | DOCUMENTED, planned v1.1 | F:14; S:85 |

## 8. Which doc for which task
| Task | Read |
|---|---|
| Token, auth, scopes; token expired | S §1 (l.5-9); F:25-29; F:214 |
| What the API does; tools, physics, pricing, MCP | S §2 (l.15-22); R §3-5 (l.14-64) |
| Cost, spend, storage | S §4 (l.52-59); F:205-210; S:68; F:198-201 |
| Import design data | S §6 (l.78-84); I23 l.8-17 |
| Upload geometry (GLB, STEP) | I23 Part 2 (l.34-47), Part 3 (l.79-90), Part 4 (l.92-117) |
| Writable types, fields, mapping | M §1-5 (l.7-98) |
| Verification layer, cross-check, calcs | VP; VR §1-5 (l.6-445); VR:47-49; VR:337-350 |
| Open failures, current state | S §5 (l.63-74); VR:480-494 |
| childrenCount, whole aircraft visible | VR:488; `tools/davinci_cad_rebuild_a.py` l.1-9 |
| Pages, relationships, hangar hook | I23:27, I23:48-78; M:46; F §1 (l.9-16); S:85 |

## 9. Tool scripts (`tools/davinci_*.py`)
| Script | What it does | Status and overlap |
|---|---|---|
| `davinci_import_a.py` | Design data import; shared library (`call`, `post`, `oid`, `usage`, `load_key`) | Live core; default project deleted |
| `davinci_import_a_3d.py` | GLB reference; 131 CAD parts; failed Page probe | Parts overlap `import_a`; Page step dead end |
| `davinci_step_build.py` | Mesh JSON to per-part STEP, gmsh check | Live core |
| `davinci_export_meshes.py` | Blender: GLB to per-part mesh JSON | Live input (no DaVinci call) |
| `davinci_step_upload.py` | Part STEPs into CAD geometry; resumes on 401 | Live core |
| `davinci_geometry_a.py` | Part STEPs, lite whole aircraft, one commit | Current entry (AM-080); overlaps `cad_rebuild` |
| `davinci_cad_rebuild_a.py` | AM-101 rebuild: new ids, delete old, one commit | Count still wrong (see 5); redundant until fixed |
| `davinci_step_assemble.py` | Assembly copy of all parts | Redundant: does not render (F:218) |
| `davinci_step_test.py` | One-off CGE-001 test; own `upload_step` copy | Redundant with `step_upload` |
| `davinci_verify_a.py` | Verification layer (862 objects), cross-check | Live core |
| `davinci_verify_patch.py` | Run-9 re-post of changed claims | Redundant after run 9 (VR:485) |
| `davinci_probe.py` | Read-only $0 probe | Overlaps `davinci_status.py` |
| `davinci_status.py` | Read-only status (usage, storage, branches) | Overlaps `probe.py`; imports `probe2` |
| `davinci_probe2.py` | Write probe (scratch branch, session) | One-off; still supplies `load_key` |
