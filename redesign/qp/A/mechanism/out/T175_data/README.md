# T-175 plan and status (preview builds only; <=30 POSTs, count in posts.txt)
Order: 1 FIN-003-R and CGE-008 seat trims native; 2 CGE-002-A pin holes (third pin seat line); 3 FIN-009-R stale solid cause; 4 HRN-004, AVN-008, FIN-004, WNG-012, CGE-006; WNG-006-R only if grammar has loft/spline.
Status
1. [..] reading wing.py seats (1366, 1476, 1482), mk.py
1. [done] read wing.py; mk175.py written (CGE-008+seat collar disc R9.25 z-2 x<=-33; FIN-003-R+seat48 48-gon variant). Next: POST both
2. [done] r1: CGE-008+seat PASS -0.020 %; FIN-003-R+seat48 (48-gon) PASS +0.028 % (2 POSTs). CGE-002-A third pin CONFIRMED: wing.py:1483 `for T in 'AB': ctx.seat('CGE-002-'+T,'CGE-010-C',...)`.
3. [..] r2: CGE-002-A+pins, +pins48 (build_in2.json)
4. [done] r2: CGE-002-A+pins circles V +0.279 % (facets MISS, extents 0.000 in tube frame); CGE-002-A+pins48 -0.008 % PASS, extents (10, 552.521, 10) = STEP in tube frame. 4 POSTs so far.
5. [..] FIN-009-R stale solid: experiments
6. [done] FIN-009-R stale solid CAUSE FOUND: identifier 'up' as target= is not bound (featureTree dependencies of cut lack the target; output flag stays true). E1-E4 (4 POSTs) reproduce with a plain rect; renamed (r4, 2 POSTs) gives 1 solid 2882.48, -0.169 % facets. 10 POSTs. Next: FIN-009-R48 (48-gon notch)
7. [done] FIN-009-R48 PASS +0.045 %; T175_report.md written (11 POSTs). Next: optional AVN-008 attempt
8. [done] AVN-008 inspected: follows skin profile, many loops, conditionals: not attempted. Token grep 0. Final: 11 POSTs. STOP.
