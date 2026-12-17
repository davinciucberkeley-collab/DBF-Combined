# T-179 plan and status (preview builds only; <=40 POSTs, count in posts.txt)
Order: AVN-008, HRN-004, FIN-004, WNG-012, CGE-006. Scripts copied from T175_data (run.py, cmp.py, xcheck.py, mk175.py); mk179.py generates sources.
Status
0. [done] mk179.py written; AVN-008 source built (slab trick, native x = repo x - 114.3)
1. [..] r1 AVN-008 POST
1. [done] AVN-008 PASS +0.0003 % (1 POST), extents 0.000, 1 solid. Next HRN-004-UR
2. [..] HRN-004: untrimmed numeric vs STEP differs 24.3 mm3 (2.9-4 %): trims by hub CGE-001 (OCC mesh, fillets), tilted arm tube, doubler; building UR as constructed only to measure language fit
2. [done] r2 HRN-004-UR as constructed: HTTP 500 CAD_OCCT_ERROR (invalid solid after a cut); LL POST 401 Unauthorized (counted). posts=3
3. [..] HRN-004 stopped (OCCT invalid solid; hub trim not reproducible). Next FIN-004, WNG-012, CGE-006 probes (hrn2_probe.py)
4. [done] r3 (posts 4-5, 5 used): FIN-004-R (no GER shoe notches) V +0.147 % MISS, extents dext 0.014; CGE-006 built 1 solid V 13645.2 (voxel drawn volume 13460.7 mm3, +1.4 %), extents dext 0.012. HRN-004-UR r2: 500 OCCT invalid solid.
5. [..] next: HRN-004 retry as disjoint slabs; FIN-004 + GER shoe notch; WNG-012 judge; report
6. [done] r4 (6 posts): HRN-004-UR disjoint slabs (11 solids) 849.769 vs numeric untrimmed 849.781 (-0.001 %); vs STEP 825.496 +2.94 % MISS (seat trims)
7. [done] r5 (post 7): FIN-004-R+shoe (true circles, shoe-ring end notches via end slabs) PASS -0.019 %, extents 0.014. WNG-012: NOT BUILT (STEP 84.7 mm3 of 2400 mm3 untrimmed, 13 bodies, cut by ~25 guest parts). Report written. 7 POSTs total.
