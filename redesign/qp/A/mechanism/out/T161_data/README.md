# T-161 plan (preview builds only; keep current)

Task: finish the six native parts left open by T-158 batch 2: FIN-006-R/L, FIN-010-R/L (trimmed by ctx.seat against WNG-011, wing.py:1370/1376), WNG-013-L/R (spar hole, servo slot R only, I2C hole L).
Rules: preview build route only, nothing stored, no agent routes, usage read before/after, stop in code on the third genuine HTTP 5xx in a row, no git writes, token never written.

Status log
1. [done] Read T158 report, doc 9.1/9.6/9.8/9.9, FIN-006-R source, runner; found seat code (fusionkit.py:773 seat/filled), wing.py:1324-1376 (fairing), wing.py:1280-1284 + electrical.py:1866,1891 (WNG-013).
2. [done] Dump dimensions from the repo CAD source (read-only import, no bytecode writes): zu/zl at XS, bulkhead_loop, servo and I2C hole positions -> T161_data/dims.json
3. [done, 6/6 PASS] Generate native sources (native/*.cadl.txt), build as preview, compare with STEP extents.
4. [done] T161_report.md and section 9.11 of docs/integration/davinci-native-rebuild.md.
