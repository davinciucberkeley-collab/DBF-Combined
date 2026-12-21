# T-267 report (T-218 / T-112 / T-129 follow-up), 2026-12-21

Status at this write: Job 1 DONE. Job 2 PARTLY done (refresh and counts done; screenshots NOT yet taken). Job 3 NOT yet done. Updated below as work finishes.

## Job 1, T-218 still pictures: DONE
- Found: `redesign/blender/specs/showcase-a.json` (the spec render_showcase.py reads) was stale: make_showcase_a.py had the F10 fix but the JSON had not been regenerated. First full render (15 figures, ~20 min) therefore still showed the old labels (seen on the contact sheet).
- Run: `python -I redesign/blender/specs/make_showcase_a.py` (JSON diff: 2 lines, E-HRN-04 "Phase leads, lower right motor"; detail-harness caption "printed conduits at the hub (HRN-004)"). Only detail-harness changed.
- Render: `blender.exe -b --factory-startup -P redesign/showcase/tools/render_showcase.py -- --root redesign/qp/A/cad/model --spec redesign/blender/specs/showcase-a.json --work redesign/showcase/concept-a/_work --renders redesign/showcase/concept-a/renders` exit 0, 15 pictures; then `--only detail-harness` re-render with the regenerated spec, exit 0.
- Publish: publish_assets.py also copies and rewrites the film mp4 files, so it was run through a wrapper that sets its `ANIM` path to a non-existent folder (stills only). `git status` shows 0 animation / mp4 paths changed. 15 webp + 15 thumbs written to `redesign/showcase/concept-a/renders/` and `redesign/site/assets/renders/` (a-*.webp, thumb/a-*.jpg).
- Looked at: contact sheet `redesign/qp/A/mechanism/out/T218_data/stills_sheet_2026-12-21.png` and the published detail-harness picture. Corrected labels confirmed: E-HRN-04 reads "Phase leads, lower right motor" (a_model / exposed_wire_table name "Phase leads, motor LR to ESC"); caption reads "printed conduits at the hub (HRN-004)" (part HRN-004-<station> "Hub conduit", amodel/electrical.py:1017). The detail-hub callout "Printed hub conduit (phase leads)" matches the HRN-004 part (unchanged, not flagged by F10). Other ids were checked by the reviewer (C5 PASS).
- Side effect: the tracked `_work/*` raw files (png, jpg, json, svg) for the 15 pictures changed in git (they are committed in this repo).
- Hangar reel: the two reel pictures are `a-hero-iso.webp` and `a-cutaway-xray.webp` (`../dbf-hangar/viewer/reel/assets/`, used in its index.html lines 36 and 165). They differ in content from the files here (md5 differ for both), so the hangar copies are NOT current. Here the reel (`redesign/site/reel/index.html`) points to `../assets/renders/a-hero-iso.webp` and `a-cutaway-xray.webp`, so the reel's copies here ARE the freshly published files. Neither picture carries the two corrected labels (those are detail-harness), so the hangar pair is stale only for the re-render, not for the label fix. Hangar repo not edited.
- Not done: no film touched or re-rendered.

## Job 2, T-112 Explorer
- `python -I tools/refresh.py --check` before: exit 1, 3 stale (status, bibliography, explorer), saved `T112_data/refresh_check_before.txt`. Film and sims not stale.
- Run: `python -I tools/refresh.py --only status bibliography explorer` (log `T112_data/refresh_run.txt`): rebuilt all three. After: exit 0, "everything is up to date (21 targets)", saved `T112_data/refresh_check_after.txt`.
- (a) Title check: run `python -I tools/make_bibliography.py` (output `T112_data/bibliography_run.txt`): "title check: PASS (364 titles ...)"; 349 usable sources + 15 not usable (747 files scanned). Historical: the X7X8X9.md dry run found 313 usable + 13 not usable = 326 sources (before the lead rule that titles unreviewed pages from site and URL path), so the ledger's 326 was the scan count at the time; the fix-record's "PASS 320" has no report under explorer-text-2026-12-02/ that shows a run printing 320 (grep for "320" there finds nothing), so which one was the PASS figure at the time cannot be shown from those reports; the number today is 364 titles (349 + 15). The source grew after 12-02.
- (b) Claims: graph.json (meta generated 2026-12-11 05:56 UTC) has 114 claim nodes: 81 UNVERIFIED, 29 CHECKED, 4 PROPOSED. The built page's "All N" filter text: NOT yet read (see left).
- Screenshots (light/dark, front page and proof chain, 1440x810): NOT yet taken.

## Job 3, T-129 demo index: NOT yet done
(Job 3 final state is below; the Job 2 text above that says "not yet" is superseded by this block.)

## Job 2 completed
- Explorer page today (Playwright, 1440x810, served `redesign/site` on port 8767, stopped after): Proof-chain Requirements view shows tiles 114 claims / 0 fail / 81 unverified, and the filter chips "All 114, Failing 0, Unverified 81, Checked 29, Proposed 4". So the page now agrees with graph.json (114); the old "All 110" is gone. The table line reads "Showing 0 of 114 claims" at first load (the Failing chip is preselected), which is by design.
- Screenshots in `redesign/qp/A/mechanism/out/T112_data/`: explorer-front-light.png, explorer-front-dark.png, explorer-proofchain-light.png, explorer-proofchain-dark.png (looked at the dark proof-chain one only).

## Job 3 completed (docs/DEMO-INDEX.md edited)
- Updated with sources: 0 of 114 claims VERIFIED; 114 claims / 94 calculations / 230 parameters; 81 UNVERIFIED, 29 CHECKED, 4 PROPOSED (graph.json); stale count 0 of 21 (refresh --check 2026-12-21, T112_data files).
- Topics 3, 4, 9 kept "No visual yet", each with the recheck date. Topic 9: the only Hangar picture, `redesign/site/reel/img/hangar-site-dark.webp`, shows the Cessna 172 example, not concept A, so not linked. Pictures needed: (3) a screenshot of the DaVinci "Concept A" project page showing the uploaded STEP and part list; (4) a bar chart of MEASURED re-run minutes per change kind (the existing times are predicted); (9) a Hangar viewer screenshot of `concept-a-reborn` after the re-import.
- Not changed: other older figures in the index (BOM $1,991.56, mass lines, sim masses, section 5 and 8 text) are still the 2026-12-05/06 values; the brief limited counts to claims, UNVERIFIED and stale. Section 9's "111 claims" is the hangar PR figure, left as is.

## Files written or changed
redesign/blender/specs/showcase-a.json; redesign/showcase/concept-a/_work/* (15 figures); redesign/showcase/concept-a/renders/*.webp and thumb/*.jpg; redesign/site/assets/renders/a-*.webp and thumb; the Explorer rebuild (status, bibliography, explorer outputs, tools/refresh_stamps.json, docs/BIBLIOGRAPHY.md as regenerated); docs/DEMO-INDEX.md; T218_data/stills_sheet_2026-12-21.png; T112_data/*; this report. Nothing staged or committed. Not run: film, simulations.
