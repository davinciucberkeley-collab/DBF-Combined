# T-126 hangar re-import at 31fb9fc6 (D-274): BLOCKED at step 3 (2026-12-05)

Local only. Nothing pushed, no PR, no commits made in dbf-hangar.

## Done
- Read dbf-hangar CLAUDE.md, designs/concept-a-reborn/{README absent, CHANGELOG.yaml}, `plane import dbf --help`, migration audit section 5.
- `plane` = `dbf-hangar/.venv/Scripts/plane.exe` (venv Python 3.14, already installed).
- `git switch -c design/concept-a-reborn/reimport-d274 origin/main` (exit 0; branch exists, tracks origin/main, no commits on it).
- Before-state snapshot (scratchpad): importer-computed mass 1674.68 g, 129 meshes, 491 claims-file id lines.

## Command and failure
`.venv/Scripts/plane.exe import dbf --dbf-root <DBF-Combined> --concept A --id concept-a-reborn` -> exit 1 after 12 s.

```
CGE-003-LL: rebuild failed (input is not manifold (Error.NotManifold)); GLB fallback
hangar.importers.dbf_geometry.GeometryError: input is not manifold (Error.NotManifold)   (dbf_geometry.py:177, _boolean union)
hangar.importers.dbf.GeometryError: CGE-003-LL: GLB mesh cannot be repaired to a watertight solid   (dbf.py:208)
```

Cause is in the source geometry of part CGE-003-LL (a part new or changed since the 12-01 import; importer previously rebuilt all parts exactly)
or in the importer's handling of it. Fixing needs either a change in DBF-Combined CAD or an importer change in dbf-hangar `core/`; both are outside this task's rules.

## State left
dbf-hangar designs/concept-a-reborn partially overwritten by the aborted run was reverted (git checkout + clean on that folder only); working tree clean.
Steps 3 (validate, baseline), 4, 5 not run. No PROVENANCE row.

## Needed decision
Fix CGE-003-LL in the DBF-Combined CAD (make its union inputs manifold, then refresh GLB), or give the importer a tolerance/repair for it (needs a `migration`-labelled PR touching core/).

## Retry started (HEAD 03dccaaf, T-134)

Retry result: BLOCKED again. Import exit 1 after 22 s, same part:
`CGE-003-LL: rebuild failed (input is not manifold (Error.NotManifold)); GLB fallback` then
`hangar.importers.dbf_geometry.GeometryError: CGE-003-LL: GLB mesh cannot be repaired to a watertight solid`.
So the importer still rejects CGE-003-LL at 03dccaaf (it is not one of the three known-open parts); its rebuild unions the part's placed bodies
(dbf_geometry.py `_boolean`) and finds a non-manifold input, and the published GLB fallback (redesign/site/assets/concept-a.glb) is not watertight either
(possibly the GLB was not regenerated after T-134). Partial writes reverted; dbf-hangar clean; no commits. Steps 3-6 not run.
