# T-164 plan: store validated native CAD Language parts in DaVinci "Concept A" (AM-144)

Status: written before running; updated at the end of the run (see T164_report.md).

- Project bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9 ("Concept A"). NEW branch `native-parts-2026-12-09` from main. Never main, no merge.
- Runner: `store.py` (one scripted loop, resumable, results in `t164_results.json`, updated after every part).
- One folder (a `package` object under the model root, as the earlier runs did): "Native parts (concept A, validated 2026-12-08)".
- One `geometry` object (kind code) per part id, name "<id> <short name>", source = the validated .cadl.txt (header comments kept).
  Final sources: doublers CGE-009-LL/UR with exit hole (T158 *_with_hole); FIN-006/010 R/L and WNG-013 R/L from T161;
  shared-shape ids (CGE-002-A/B, FIN-001-L/R) get one object per id from the T154 shared source; the rest from T158.
  39 objects (the 37 distinct builds plus the second id of each of the two shared T154 shapes).
- Stop rule in code: third consecutive genuine HTTP 5xx stops the run (CAD_* errors do not count); no relationship, material or assembly writes.
- Then GET read-back of each object (name, type, branch, needsRecompile, resolvedValues volume vs the build volume), commit with
  "Native CAD Language parts, validated against the repo CAD (T-158, T-161)", /usage before and after.
- No token is printed or written; the output folder is scanned for the token prefix at the end.
