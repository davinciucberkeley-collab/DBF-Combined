# T-171 plan (preview builds only; keep current)
Task: second batch of "native with effort" concept A parts (continues T-169; scripts copied from T169_data).
Rules: preview route only, nothing stored, no agent routes, <=40 preview POSTs (count in posts.txt), 2 s between calls, 429 -> 60 s retry once, non-CAD 5xx -> stop; token never written.
Plan: A remaining.md; B 8 shapes (candidates FIN-003, FIN-009, AVN-010, HRN-004 x3 variants, AVN-008, CGE-008; FIN-005 backup); C CGE-002-A 0.27 % volume gap (no API).
Status log
1. [done] read T169 report/scripts, classification, grammar sec 9.
2. [..] read repo constructors, write mk.py
3. [done] probe (2 POSTs: top_plane maps (x,y)->world (x,y), extrude along z; disjoint add OK). mk.py written (7 shapes + WNG-008-RU extents-only). Next: run.py build_in.json build_out_r1.json
4. [done] builds r1-r3 (13 POSTs), cmp_table.txt, remaining.md, ../T171_report.md written; CGE-002-A residual = pin seats wing.py:1476. Token grep 0. Nothing open.
