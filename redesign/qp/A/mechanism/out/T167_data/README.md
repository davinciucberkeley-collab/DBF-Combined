# T-167 plan (preview build of WNG-003-C with material link; density now 1129.4)
1. GET /usage before; open one data-plane session on branch native-probe-2026-12-04 (needed to get the preview route token; no object written), 2 s between calls.
2. POST 1 = hardware/build preview:true, source = importMaterial first line + WNG-003-C source (T158_data/native), includeMassProperties true, objectId = plug geometry id.
3. Save raw response to preview_with_material.json; extract appliedMaterial, density paths, massProperties, resolvedValues. POST 2 only if density 0 and response hints another import form.
4. GET /usage after; close session; grep outputs for the token.
5. Write ../T167_report.md. Script: run.py. Status: started.
Status: done, see ../T167_report.md
