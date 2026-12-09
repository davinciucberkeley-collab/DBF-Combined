# T-196 data (2026-12-10 session, kept current)
Hangar branch: design/concept-a-reborn/reimport-d284 (from origin/main ff6af0f), local only.
Status log (newest last):
- start: hangar tree clean, fetched, branch created at ff6af0f. DBF-Combined HEAD 62b7f29a.
Files are added below as they are produced.
- importer run: `plane import dbf --dbf-root ../DBF-Combined --concept A --id concept-a-reborn` exit 0, 12m48s (import.txt); fresh_import_plane.yaml = its plane.yaml before any edit; main_plane.yaml / pr16_plane.yaml = origin/main (ff6af0f) and 87f188d copies.
- claim import-dbf run (claims_import.txt).
- 2026-12-10 checkpoint: hangar branch design/concept-a-reborn/reimport-d284 at origin/main ff6af0f, NO commit yet. Working tree holds the fresh import (plane.yaml, import-report.json, claims.yaml, 64 meshes) uncommitted.
  Reconcile step: make_edits.py writes edits.yaml (147 edits: r09 remove, description, main verified records kept, assembly bench steps A2b/A3/A4/A5 folded into A2, step text from a_build_steps.py). `plane design apply` failed at edit 3 ("set takes a scalar or a list"): verified dicts must be set per sub-key. Fixing next. Then: validate/gates, tests, build-index, comparison, report.
  Decisions so far: max_thrust_n left as importer gives (8.81) per brief; importer's own sequence duplicates 6 parts (wng-002 + 5 plugs) so it fails T7.assembly.once.
- apply attempts: remove-by-index and set-list of sequence refused by plane; sequence keeps importer's 49 steps with 6 duplicate placements (T7.assembly.once expected FAIL); now applying notes/tool/verified/description/r09 only.
- COMMIT 1 made on reimport-d284 (data). Next: tests, gates, build-index, comparison, report.
- 12:3x: xdist run hung at 97% after 4 F; killed (fast_suite_xdist_hung.txt); serial rerun writing fast_suite.txt. build-index exit 0 (build_index.txt). Remaining: table, report.
- FINAL: report written (T196_report.md). Serial fast suite still running into fast_suite.txt (3% at stop). Hangar tree clean at 434c9c1 on reimport-d284.
- FINAL2: thrust 11.7 committed 38bd5b4; validate_final.txt 45 FAIL.
