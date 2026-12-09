# T-158 data: native batch 1 (started 2026-12-08)

Plan: preview builds only (run.py copied from T154_data), 12 parts: FIN-002-R/L, CGE-005-R/L, WNG-003-C, WNG-004-L/R,
WNG-005-L/R, CGE-010-C, CGE-010-LL, CGE-009-LL (tapered doubler via revolve). FIN-001 and WNG-002 already done in T-154.
Then workaround tests (offset by extrude-and-cut-back; cut with reverse / symmetric). Report: ../T158_report.md.
Progress: [ ] constants read  [ ] sources  [ ] builds  [ ] compare  [ ] workarounds  [ ] docs 9.8  [ ] token scan

Done 2026-12-08: 13/13 PASS, workarounds a and b work. See ../T158_report.md and docs/integration/davinci-native-rebuild.md 9.8. Files: mk_b1.py (sources), run.py, an_b1.py, cmp_b1.py, stepbb.py, mk_report.py, build_b1(.json, _out.json), an_b1.json, cmp_b1.json, table_b1.md.

Batch 2 started 2026-12-08: (1) doubler hole, (2) material/density route, (3) remaining NATIVE parts, (4) 9.9 + report. Progress notes below.

Batch 2 done 2026-12-08: 17/21 PASS (4 FIN-006/010 MISS vs seat-trimmed STEP), doubler hole built, material route not found, WNG-013 skipped. Files: mk_b2.py, cmp_b2.py, mk_report2.py, build_b2(.json,_out.json), exp_b2.json, cmp_b2.json.
