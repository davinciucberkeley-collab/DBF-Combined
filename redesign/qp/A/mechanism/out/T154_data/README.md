# T-154 DaVinci native rebuild (2026-12-08)
Plan: (1) preview-build capability probes (build_r2.json ...), (2) validate bbox/volume from tjsData mesh,
(3) native concept A parts in native/*.cadl.txt, (4) doc section 9, (5) T154_report.md.
Preview route only (nothing stored). Token never printed. Usage before/after recorded in each out JSON (tool).
Progress log:
- 2026-12-08: planes front_plane/top_plane/right_plane proven (build_r1*.json). Starting capability probe r2.
- Done: r2-r6 probes, native parts, doc section 9, T154_report.md. Usage unchanged before/after.
- Round 2 (r7+): face sketches, arc/spline/point, SVG, instance.place / assembly; results appended below.
- Round 2 done: placement found (importPart + a.place({at,rotate})), sub-assembly matches STEP bbox; doc 9.6/9.7 and report updated.
