# T-182 plan and status (hangar branch design/concept-a-reborn/build-sequence-mode)

Review: docs/audits/2026-12-09-T170-T177-hangar-review.md. M1 is the conductor's, not mine. Tests first, then the fix.

| Id | Plan | Status |
|---|---|---|
| M2 | build_steps.js: keep the pre-Build view (hidden parts, selection) across a re-render of the open tab; restore on leave; clear on design switch | done, see T182_report.md |
| M3 | bom_lines.js: non-numeric qty / price shown "-", unpriced, out of total; guard other number formatting | done, see T182_report.md |
| M4 | index.py: utf-8 + newline "\n" for the lines this branch added | done, see T182_report.md |
| m1 | index.py: wrap bom / build like mechanisms / fea | done, see T182_report.md |
| m2 | build_steps.js: type guards (electrical_edges, travel_mm, worst_mm) | done, see T182_report.md |
| m3 | bom_lines.js: drop dead url | done, see T182_report.md |
| m4 | viewer/README.md data contract | done, see T182_report.md |
| m5 | build_steps.js: caption for travel 0 | done, see T182_report.md |
| m6 | index.html / app.js role=tab, aria-selected; scrubber aria-label | done, see T182_report.md |
| m7 | not mine (DBF-Combined exporter) |
| m8 | not mine (T170_report.md) |
| m9 | dead CSS, stale comments, selection on leave (with M2), store clear on early return | done, see T182_report.md |
| Sugg 1-4 | 1 done with m9; 2-4 not done (optional) |
