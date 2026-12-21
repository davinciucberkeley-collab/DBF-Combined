# T-164 report: native parts stored in DaVinci "Concept A" (AM-144)

- Project bbb1b6e0-63d1-4a95-8e6d-0e300beed2c9, NEW branch `native-parts-2026-12-09` created from main (POST /branches, HTTP 201, branch commit b3ef3735...). main untouched, no merge.
- Folder: a `package` object "Native parts (concept A, validated 2026-12-08)", id `92d3e469-f4d9-545b-b7be-bcf67ebac985`, HTTP 201.
- 39 geometry objects (kind code), one per part id, all HTTP 201: 37 distinct builds plus the second id of the two shared T-154 shapes (CGE-002-A/B, FIN-001-L/R stored once per id from the same source). No material, assembly or relationship writes. No 5xx at any point.
- Read-back (GET with ?branch): 39 of 39 HTTP 200, name, type geometry, id and parent (folder) match. The same id read with ?branch=main gives HTTP 404 OBJECT_NOT_FOUND, so the objects are on the new branch only (the 404 responses were read in the session and not stored: review 2026-12-09 m-2).
- Compile state: the read-back has only approval, children, createdAt/By, data, id, kind, modifiedAt/By, name, parent, pos, references, relationship, tags, type. No needsRecompile, no resolvedValues, no volume or bounding box, so every object is "stored, not compiled", NOT verified in DaVinci. A volume comparison was therefore not possible (the earlier 9.10 part 2 showed the fields appear only after the editor compiles the object). Build volumes from the preview builds are listed for the later check (tessellated field resolvedValues.volume in m3 is about 0.1 to 0.2 % under the exact build volume).
- Commit: POST /branches/native-parts-2026-12-09/commits, HTTP 201, hash f61f9eaf7ecf867c1fc1ae2e781dc4363ad5c163, message "Native CAD Language parts, validated against the repo CAD (T-158, T-161)".
- Only trouble: the first run hit HTTP 429 RATE_LIMITED (not 5xx) on the last two read-backs, the commit and the usage read; `finish.py` retried them after a pause and all succeeded. Nothing posted twice.
- Usage (GET /usage): before {'usd': 49.060351, 'events': 1093, 'asOf': '2026-11-09T07:22:13.141Z'}, after {'usd': 49.060351, 'events': 1093, 'asOf': '2026-11-09T07:22:13.141Z'}. Identical (stale asOf, cannot prove no charge). No agent route called.
- Token scan of T164_data and this report for the key prefix: 0 matches.

| Part | Object id | POST HTTP | GET HTTP | Read-back | Compile state | Volume check |
|---|---|---|---|---|---|---|
| WNG-002 | 2e96df32-04a8-5069-a101-b0ebf785b25e | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 32829.64 mm3 |
| CGE-002-A | 71a8c502-1e23-5a3e-8580-4df185ce7290 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 15622.13 mm3 |
| CGE-002-B | 9afe496e-35c2-51d8-83ee-7870f4456555 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 15622.13 mm3 |
| FIN-001-L | 31805633-6d19-52c4-8970-e411fea54460 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 18255.79 mm3 |
| FIN-001-R | 29963600-3fa2-5ea8-b62f-7ff6be7daad7 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 18255.79 mm3 |
| WNG-003-C | efcff0a4-76bf-5529-915e-8c9dd8defafc | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1257.27 mm3 |
| WNG-004-R | 94236b06-5dac-5357-8187-3920420eb28b | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1257.27 mm3 |
| WNG-004-L | 4fb84901-d749-5af5-a1e8-de7d58615b0f | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1257.27 mm3 |
| WNG-005-R | c83643dd-7425-54b1-a175-bf0fd0e11869 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1257.27 mm3 |
| WNG-005-L | f1bff524-39ef-56c8-9187-5917cb853979 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1257.27 mm3 |
| FIN-002-R | 0fbf5366-0ad4-5b94-8916-d7619e2d9808 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 16248.32 mm3 |
| FIN-002-L | c07c8e3b-f58e-5850-9b60-cd7a04060d04 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 16248.32 mm3 |
| CGE-010-C | ec8fa821-b66b-542a-98a7-405532988b24 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 265.07 mm3 |
| CGE-010-LL | 62a404b8-250f-5b95-97e5-861ce30c7383 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 91.89 mm3 |
| CGE-005-R | 4dd0733f-4794-5ded-8ac1-f8aac4952e64 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 6376.38 mm3 |
| CGE-005-L | 73bf0a6b-6e05-5fc5-b5e3-632dcda2c732 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 6376.38 mm3 |
| CGE-009-LL | c16ed8a8-d0ad-593c-b24d-70412aedc0c1 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1049.73 mm3 |
| CGE-009-UR | 0dcabd9d-2a6a-5f26-863c-dec4148d3f4e | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1049.73 mm3 |
| CGE-010-LR | 3706b2ba-4c03-5ec4-a2a3-7573826e106d | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 88.36 mm3 |
| CGE-010-UL | 1fd36b9e-686a-59a3-bda2-d0632f7a3a54 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 88.36 mm3 |
| CGE-010-UR | 8bc33509-bcd7-53ad-9e27-2e7847c8d680 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 91.89 mm3 |
| CGE-004 | 86f9d945-7335-55e9-a9de-f55981a779da | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 5380.14 mm3 |
| GER-002-UR | ac5f7cdd-780e-5a94-bdfe-d36e651b36b6 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 5940.00 mm3 |
| GER-002-UL | a4440487-2e0d-5117-82b6-2066589b11af | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 5940.00 mm3 |
| GER-002-LR | 4884dc19-a26e-5201-ae16-c53dcfb7a318 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 5940.00 mm3 |
| GER-002-LL | d1b08278-fd06-5a5e-bb42-61ba85207c12 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 5940.00 mm3 |
| WNG-009-R | 05670b5f-4805-5efb-b6cf-0ebad559a4b4 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1120.42 mm3 |
| WNG-009-L | 18b73bb8-c2d0-5f94-afae-db023229bf81 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1120.42 mm3 |
| WNG-010-R | 871e5b0c-9394-510d-a539-67e23ae53b62 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 365.56 mm3 |
| WNG-010-L | 6494e33d-9ef6-5a23-bbd6-fbb89b0c78d1 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 365.56 mm3 |
| WNG-015-R | 2d0f344f-e514-5829-a2cd-3d30fbd2b926 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 19143.23 mm3 |
| WNG-015-L | 75a555ff-4625-59ea-b9f0-313d2fc27f52 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 19143.23 mm3 |
| WNG-016 | e855f9ef-a395-532f-b894-d09fc27fb653 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 21004.43 mm3 |
| FIN-006-R | b9d0dc17-fd68-5afd-aafb-1ba97e8a8351 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 2868.79 mm3 |
| FIN-006-L | d20da6fc-948e-5cc8-9d9e-b6b8b251eb6c | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 2868.79 mm3 |
| FIN-010-R | 6a05aa0c-81f7-55bc-b525-52c97423f89e | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 2178.94 mm3 |
| FIN-010-L | a3fbd211-375e-5804-ac81-416ef0c08488 | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 2178.94 mm3 |
| WNG-013-R | c8a8f91e-16f9-5768-ab70-a62fc8738a6e | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1584.43 mm3 |
| WNG-013-L | 552bf641-2246-5a9d-8f77-4ac43602271b | 201 | 200 | name, type, id, parent match | stored, not compiled (no resolvedValues / needsRecompile in read-back) | not checked; build V 1587.75 mm3 |

Files: `T164_data/store.py` (resumable runner), `finish.py`, `t164_results.json`, `t164_readback.json`, `t164_summary.json`, `t164_ids.json`.
