# T-181 plan and status (A: reference volumes on our side with gmsh OCC in memory, no DaVinci calls; B/C only if A makes a native route plausible)
Preview POSTs used: 0 of 30 (count in posts.txt when any).
Tools: python with numpy, shapely, gmsh 4.15.2 already installed (the repo's hub_body.py uses the same gmsh/OCC). Nothing installed.
Plan
1. [..] a1_cge006.py: CGE-006 solid volume from the constructor geometry (OCC) and from sewing the STEP sheets
2. [..] a2_trims.py: HRN-004 x4 as-built volume and after each seat trim (CGE-001 shapes, CGE-002 tube, CGE-009 doubler); WNG-012 table; FIN-004 two bodies touch/overlap
3. [..] B: native HRN-004 routes only if A.2 shows the trims are simple
4. [..] report T181_report.md
a2_trims.py done: HRN-004 as-built minus hub outer body only = STEP volume (UR exact, others <=0.01 %); tube, doubler, pad remove 0 mm3. Next: a3_faces.py (which hub faces make the trim)
a2 result: trim = hub outer body only, all 8 faces of the removed piece planar; now a3_standin.py (octagon / square prism stand-ins residual)
a3 result: octagonal sleeve (sharp, apothem 7, s+-32) trim = hub trim exactly; square stand-in -1.5..-2.4 %. Plan B.1: slabs (disjoint 'new' bodies as T-179) with the octagon taken out of each slab's 2-D section, midpoint staircase on the 45 deg chamfer (mk181.py)
mk181 numeric (shapely) slab-trimmed V within 0.005 % of STEP at NSUB=8; posting 4 stations (r1)
r1 DONE: 4 POSTs, HRN-004 UR/UL/LR/LL all PASS (22 disjoint solids each). posts=4. Next: one fused attempt (F1, 1 POST), then A.1 CGE-006, FIN-004, WNG-012
r2 fused same-polygon cut-back: 500 OCCT cut error. r3 (big plain rect cut-back): cut error gone, 500 OCCT UNION failed (slab ending exactly on neighbour face; message says overrun the surface). Trying small overlap delta (r4)
B.2 verdict: fused fails (cut OK with plain-rect cut-back; union of face-touching slab fails; overlap delta gives +1 %/0.05 mm numeric error and blocks the bore) -> HRN-004 stays disjoint-slab native PASS. posts=6. Next a4: CGE-006, FIN-004, WNG-012
DONE: report T181_report.md written. posts=6 (posts.txt).
