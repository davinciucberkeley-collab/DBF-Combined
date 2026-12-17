# T-169 plan (preview builds only; keep current)
Task: first batch of "native with effort" concept A parts as DaVinci CAD Language preview builds, validated against the repo STEP (volume from parts/step_check.csv, extents from the STEP points).
Rules: preview route only, nothing stored, no agent routes, <=40 preview POSTs (count in posts.txt), 2 s between calls, 429 -> 60 s retry once, non-CAD 5xx -> stop; token never written.

Status log
1. [done] Read docs, T161/T158 scripts, step_check.csv.
2. [done] mk.py generates native/*.cadl.txt + build_in.json from repo constants (8 shapes).
3. [done] run.py -> build_out_r1.json (8 POSTs, all HTTP 200); cmp.py -> cmp.json: 6 PASS, 2 MISS (GER-001-UR +0.112 %, CGE-002-A +0.557 %; STEP facet error, xcheck.py shows native = analytic repo volume).
4. [done] ../T169_report.md written; token grep 0.
Resume: nothing open. To rebuild: python -I mk.py; python -I run.py build_in.json out.json; python -I cmp.py out.json.
