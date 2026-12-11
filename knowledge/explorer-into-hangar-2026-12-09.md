# Concept A Explorer into the dbf-hangar repo: options and costs (T-160 scout)

Scout, 2026-12-09. Options study only: nothing is picked. Layout follows knowledge/span-plus-50-2026-12-06.md. "—" = not found or not checked. EST = estimate. dbf-hangar (Tristan's repo) was read only; no command that writes was run there. No gate, refresh, build or sim was run here. Source of the ask: docs/spec-amendments.md:1821-1827 (AM-139, Douglas via Dillon, "eventually", no push or PR without Dillon). Task row: docs/task-ledger.md:176 (T-160, done when "Explorer pages served from the hangar repo with the same content checks passing; Tristan and Dillon agree the layout").

## Bottom line (plain)
1. The hangar viewer cannot take an Explorer page as-is. It has one app and no per-design HTML. It reads only generated JSON and a GLB (../dbf-hangar/viewer/README.md:5-8, :14-22). The Explorer is a 1.2 MB single-file page per view plus 153 MB of assets (redesign/site/app.html, du).
2. Four ways exist. (a) full native rebuild: biggest, and about half the Explorer has no hangar home. (b) copy the built site into the hangar Pages artifact: small code change, large size change. (c) keep it here and link: near zero, not a merge. (d) staged mix: native for the six pages that fit, the rest copied or linked.
3. The size is the main cost lever. The site is 153 MB; 88 MB of that is 12 mp4 clips (du, find). The hangar whole .git is 36 MB now (du). The hangar Pages job publishes only `viewer/` (../dbf-hangar/.github/workflows/pages.yml:30-31).
4. A better hybrid found: option (e), publish the Explorer to its own Pages site or release asset from DBF-Combined CI and link from the hangar. No hangar repo growth. See below.
5. Tristan's rules touch every option that edits his repo: a commit changes `designs/` or `core/`, not both; thresholds only in standards/*.yaml; teammates do not edit plans/, ledger/, reviews/, PROGRESS.md (../dbf-hangar/README.md "Rules", ../dbf-hangar/CLAUDE.md:5-8).

## 1. Facts: the Explorer (this repo)
- Location redesign/site/. Size 153 MB: assets 128 MB (animation 88 MB, concept-a.glb 12 MB, renders 9.1 MB, drawings 7.0 MB, sims3d 5.7 MB, concept-a.opt.glb 2.6 MB, fea 1.7 MB), data 11 MB, ui-review 8.6 MB, proofs 3.3 MB (du, 2026-12-09).
- By type: mp4 12 files 88 MB; png 73 files 19 MB; js 16 files 14 MB; glb 15 MB; webp 100 files 7.6 MB; json 6.2 MB; html 8 files 3.0 MB (find, du).
- Pages: app.html and index.html are the same 1.2 MB file (wc -c: 1,199,077 and 1,199,461). It loads data/viewer-data.json by fetch (viewer.js:774) and videos by fetch to blob (site.js:185). three.js 0.170.0 comes from jsDelivr (docs/audits/2026-12-05-interface-audit.md "External loads"). Hangar uses 0.160.0 (same table; viewer/README.md last line).
- Git LFS: `git lfs ls-files | grep redesign/site | wc -l` = 0 (repo total 700). The site files are plain Git blobs, including the mp4s (git ls-files -s shows a blob mode 100644). Why the root .gitattributes rule `*.mp4` does not apply to them: — (not checked).
- Generation (tools/refresh.py): target `glb` (line 110) writes site/assets/concept-a.glb via Blender, then compresses site/data; `viewer_data` (line 123) writes site/data/viewer-data.json from the GLB, mass_budget.json, proofs graph.json, parts_links_a.py, viewer_data_a.py and redesign/interfaces/*.py; `explorer` (line 196) rebuilds app.html from the page generators (proofs, build_guide, replays, status, bom, bibliography, drawings, ga_sheet, film). `film` is manual (line 168-176: no re-render until Dillon says go). In the quick group: explorer, viewer_data (line 204). Blender targets: glb, ga_sheet, film, step (line 212).
- No CI workflow builds or publishes the site: .github/workflows has only regenerate-check.yml (ls). Where it is served today: —.

## 2. Facts: the hangar (../dbf-hangar, branch design/concept-a-reborn/reimport-d283 checked out)
- One app "Plane Studio", five modes (Designs, Compare, Stress, Updates, Ledger), each `viewer/modes/<id>.js`; shared `viewer/lib.js`; helpers in viewer/ui/ (bom.js, inspector.js, timeline.js, tree.js) and viewer/vp/ (loader, scene, pick, status). Vanilla ES modules, no bundler (viewer/ listing, viewer/README.md:36-37).
- Data contract: index.json v2, `<id>.glb` (metres, y-up, node name = component id), `.scorecard.json`, `.mass.json`, `.mechanisms.json`, `.fea.json` (viewer/README.md:14-22). `viewer/data/` is a gitignored build output (README.md:11; .gitignore:11).
- Build: `plane build-index --out viewer/data` (took about 5 min for 11 designs, docs/team-guide.md:224).
- Deploy: GitHub Pages, workflow .github/workflows/pages.yml, on push to main; checkout with `lfs: true`; builds the index, publishes weekly updates, uploads path `viewer`. Other workflows: validate.yml (lfs: true), progress.yml.
- LFS in hangar: .gitattributes lists stp, stl, glb, step, f3d, SLDPRT. Not mp4, webp, png, js, json. So an Explorer copied in would be ordinary blobs unless Tristan adds rules.
- Repo size today: .git 36 MB; designs/concept-a-reborn 11 MB (137 stl meshes, plane.yaml 264 KB / 3,837 lines, claims.yaml 304 KB / 7,685 lines, import-report.json 86 KB, baseline.json 33 KB). viewer/ is 502 KB (du).
- What the importer already carries: parts and meshes (137), 115 claims, 209 parameters, 519 nodes, BOM lines (57 costed, 11 unverified, $1,408.12 hangar roll-up, not the team $1,982.74) (docs/audits/2026-12-08-hangar-reimport.md lines on commands and BOM). Hangar claim check: 10 FAIL (TypeError, core lacks D-277 inputs), 6 SKIP (same file). Fix needs a Tristan core change (same file).
- Docs on adding a viewer page: none found. docs/ has cad-overlay.md, mechanisms.md, team-guide.md, pdl/, deck/; the viewer README says adding a design needs only plane.yaml + build-index. Adding a mode or page: — (no standard).
- A free-form external link field: `updates[].entries[].link` accepts a URL (viewer/modes/updates.js:8). A design-level "links" field in plane.yaml: — (grep found no such field; not checked in the schema/).

## 3. What maps where (from docs/audits/2026-12-05-interface-audit.md:242-286)
| Explorer capability | Hangar home | Status |
|---|---|---|
| 3-D viewer, part tree, inspector, explode | Designs mode | With changes: GLB node name = component id, metres, y-up; Explorer uses aircraft axes (model.js ac2gl) and node naming of concept-a.opt.glb was not checked (audit :255) |
| Status bar (mass, CG, claim counts) | index.json mass_g, cg_mm, tiers | With changes |
| Proofs verdicts | .scorecard.json results | With changes, results only; status words need a mapping (audit :273) |
| Proof chain graph (readable.js 1.4 MB) | none | No home |
| Structures FEA field (fea-hub.js 3.7 MB, fea-arm.js 2.7 MB) | Stress mode .fea.json summary | Summary only; the 3-D field has no home |
| Sims: linkage sweep | .mechanisms.json timeline | With changes |
| Sims: flight and landing replays (assets/sims3d, 5.7 MB) | none | No home (no player) |
| Subsystem mass | .mass.json per_component | With changes; no grouping field |
| BOM and $ vs $2,000 | plane.yaml bom.items, BOM tab | With changes; the tab shows parts and mass, not prices (audit :266) |
| Build guide (77 steps) | plane.yaml assembly.sequence | Steps only; clips and drawings have no slot; step count 67 vs 77 to reconcile first (audit :264) |
| Status / ledger | Ledger mode | With changes; one-line summaries |
| Team | Updates mode | Closest only |
| GA sheet, drawings, how-it-flies video, build film | none | No home |
| Decision narrative, morph chart, trade matrix | none | No home |
| Docs, bibliography | none | No home |
Audit summary line: "Six pages can move with changes (scorecard, mass, fea, mechanisms, ledger, bom), and five have no hangar home" (audit :10-11).

## 4. Options

### (a) Native rebuild: every Explorer page as a hangar viewer page reading hangar design data
- **What moves:** all content, as data in `designs/concept-a-reborn/` plus new viewer modes or panels in `viewer/`.
- **Code and data changes:** in dbf-hangar (Tristan's): new modes in viewer/modes/ for the no-home items (proof graph, replay player, build guide with clips, drawings, narrative, bibliography); new contract files and `plane build-index` changes in core/hangar (the CLI emits the files, core/hangar/cli.py); new schema fields for subsystem grouping, prices, interfaces/edges, media. In DBF-Combined (ours): exporters that write those files (a new viewer_data-style generator, the T-125/T-162 importer path), status-word mapping.
- **Size / LFS:** the heavy assets still need a home. GLB already LFS. 88 MB of mp4, 19 MB png, 7.6 MB webp would be plain blobs unless Tristan adds LFS rules; Pages artifact size includes them. EST +100 to 150 MB to the hangar repo if media come along; +10 MB if media are dropped (link out).
- **Staying current:** the hangar importer (`plane import dbf` took 5 m 23 s, hangar-reimport record) then `plane claim import-dbf`, then commit under Tristan's one-commit-one-area rule, then CI build-index. Who runs it: Dillon's session so far (T-147, T-162 were local-only). Every design change needs a re-import round, as the 12-05, 12-06 and 12-08 records show (3 so far).
- **Effort EST:** large. 4-8 builder-weeks EST for the no-home pages plus Tristan review; the contract and core changes are his. Not measured.
- **Risks:** two parallel truths during the move (the audit's C1 problem, same stamp on every page, audit "Fixes now" 1); hangar claim FAILs (10) would show beside the Explorer's 0 FAIL until core is fixed (hangar-reimport record); loses features that have no home; three.js 0.170 vs 0.160 drift; vocabulary mismatch (audit :273: hangar has no "verified on hardware" level).
- **Tristan:** approve new contract fields and modes, core changes, schema, LFS rules, review a large PR. Dillon approves any push or PR (AM-139).

### (b) Copy or build the static Explorer into a sub-folder of the hangar Pages site, link from the design page
- **What moves:** the whole redesign/site tree (or a trimmed copy) to e.g. `viewer/explorer/concept-a/` or a CI step that copies it into the artifact.
- **Code changes:** in dbf-hangar: pages.yml artifact path is `viewer` (line 30-31), so a folder under `viewer/` ships as is; a link from the design page needs a design-level link field or a note in `plane.yaml` (no field found, see section 2), or a link in the sidebar code in viewer/ (his code). In DBF-Combined: none, except a publish script that copies site/ (or builds it into a hangar checkout). Explorer paths are relative (fetch `data/viewer-data.json`, viewer.js:774), so it should run from a sub-folder; not tested here.
- **Size / LFS:** two sub-choices. (b1) commit the 153 MB: hangar .git goes 36 MB to about 190 MB EST and grows by the changed bytes on every refresh (the 1.2 MB app.html and 11 MB data change on every design change; mp4/glb change rarely). (b2) leave media out or fetch them at CI time from a DBF-Combined release or Pages URL: repo growth about 15-25 MB EST (html, js, data, proofs, minus assets). GitHub Pages published-site limit and source limits: — (not looked up this run).
- **Staying current:** `python -I tools/refresh.py` here (quick group rebuilds explorer; film and sims manual), then copy into the hangar and commit (b1), or a hangar CI step pulls a built zip (b2). Who: Dillon's session for copy; Tristan for a CI step.
- **Effort EST:** 0.5-1 day for a copy script and link; 1-2 days for the CI variant.
- **Risks:** a 1.2 MB single-file page committed on every change bloats history; Explorer keeps its own theme, fonts (Google Fonts) and three.js 0.170 next to the hangar's 0.160 (audit "Concrete mismatches"); the content checks of T-160 need the same refresh tools, which live in DBF-Combined, so the copy can go stale; offline or file:// opens fail to load fonts and 3-D (audit :184).
- **Tristan:** approve a large vendored folder in his repo, a .gitattributes change if LFS is wanted for mp4/png, pages.yml edit if the CI variant, and the link location.

### (c) Explorer stays in DBF-Combined; the hangar links to it (or embeds it)
- **What moves:** nothing. Where the Explorer is served from: — (no workflow here; local files or another host, not found). So (c) needs a public URL first.
- **Code changes:** hangar: one link (Updates entry link field works today, viewer/modes/updates.js:8; or a design-level link: no field found) or an iframe in a new small mode in viewer/. Ours: a publish route (GitHub Pages from DBF-Combined: that repo's Pages state — not checked; a repo containing 2.80 GiB pack, git count-objects, would need a Pages-only branch or an artifact).
- **Size / LFS:** none in the hangar. DBF-Combined Pages artifact 153 MB EST fits typical limits (limit not looked up).
- **Staying current:** here only: `tools/refresh.py` then publish. Nothing for Tristan to run.
- **Effort EST:** 0.5 day for a link; 1-2 days with a Pages workflow here.
- **Risks:** not a merge, so may not satisfy "merge into the hangar repo" (AM-139); an iframe needs both sites on https and the embedded page is 1.2 MB; if DBF-Combined is private, a public Pages link may be unwanted: — (visibility not checked). The hangar repo is public (viewer/README.md: "the repo is public").
- **Tristan:** approve one link or one small mode. Almost nothing.

### (d) Staged mix
- **Stage 1 (data that already fits):** use the importer plus `plane build-index`. Scorecard, mass, mechanisms, fea summary, BOM, ledger, tree/inspector are already supported or "with changes" (section 3). Cost: fix the 10 core claim FAILs (Tristan's core), keep re-importing, write the status-word map. Done mostly: designs/concept-a-reborn is on a local branch d93185f then 87f188d, not pushed (hangar-reimport record).
- **Stage 2 (small viewer additions):** price/budget field in the BOM tab, subsystem grouping, a design-level links list. Hangar code and schema, Tristan's. EST 2-4 days plus his review.
- **Stage 3 (no home):** build film, how-it-flies, drawings, GA sheet, replays, proof graph, FEA field, narrative, docs, bibliography: either copy as in (b2) under a `explorer/` sub-folder or link as in (c). Replays and proof graph could become new modes later; EST large each, no one asked.
- **Size / LFS:** stage 1 near zero new (11 MB design folder exists). Stage 3 per (b) or (c).
- **Staying current:** stage 1 and 2 by re-import (same cost as (a)); stage 3 by refresh here plus publish.
- **Risks:** two homes for one design during the staging; the user sees both. Needs a written rule for which one is the reference (audit "Fixes now" 1).
- **Tristan:** approve per stage; stage 1 needs his core fix to clear the 10 FAILs; stage 2 his schema and viewer decisions.

### (e) Found: publish the Explorer from DBF-Combined as its own Pages artifact (or release asset) and make the hangar link point to it
- This is (c) with the missing piece named (the publish route). Hangar change: one link. Ours: a Pages workflow (the repo has none, only regenerate-check.yml). Size impact on the hangar: zero. Same limits as (c): not a merge.
- If a true merge is still wanted later, (e) first then (d) stage 1 loses nothing.

## 5. Costs side by side (EST unless a file is cited)
| | (a) native | (b1) copy all | (b2) copy slim | (c)/(e) link | (d) staged |
|---|---|---|---|---|---|
| Hangar repo growth | +10 to +150 MB | +153 MB first, then churn | +15 to +25 MB | 0 | stage 1: 0; stage 3 per (b) or (c) |
| Hangar code change | large | small (link) | small plus CI step | one link | per stage |
| Our code change | exporters | copy script | copy script | publish workflow | exporters + script |
| Tristan work | review large PR, core, schema | approve vendoring | approve CI | approve link | per stage |
| Effort | 4-8 builder-weeks | 0.5-1 day | 1-2 days | 0.5-2 days | 1-2 weeks stage 1-2 |
| Keeps Explorer features | no (half lost) | yes | mostly | yes | most |
| A true merge | yes | partial | partial | no | yes for stage 1-2 |

## 6. Open questions only Tristan or Douglas can answer
Tristan:
1. Does he accept a vendored static site (or a CI-built sub-folder) under `viewer/` in his repo, and what size ceiling? (his repo, 36 MB .git now)
2. Would he add LFS rules for mp4, webp, png or keep media out?
3. Will he take new contract fields (price, subsystem group, interfaces, links, media) and modes, or only the existing five?
4. Is there a hangar convention for adding a viewer mode or page? (none found in docs/ or standards/)
5. When will core get the D-277 inputs (`v_limit`, `window_mass_static`, `stall_pred`) so the 10 FAILs and 2 SKIPs clear? (hangar-reimport record)
6. Is a design-level external-link field acceptable in PDL? (not found)
7. Who runs the re-import after each design change, and is a branch per refresh fine under his one-commit-one-area rule?
Douglas (via Dillon):
8. What does "merge" mean: one URL, one repo, or only that the team uses one interface? (AM-139 gives no detail; "eventually")
9. Must the build film, sim replays and FEA 3-D field live inside the hangar, or may they be linked?
10. Is the Explorer allowed to be public (the hangar Pages is public, viewer/README.md)? Where is it served today: —.
11. Deadline: "eventually" with no date; before or after the 2027-01-29 go / no-go (CLAUDE.md)?

## Not checked
Whether the Explorer runs unchanged from a sub-folder (no test run); the hangar schema/ for a links field; GitHub Pages size limits; DBF-Combined repo visibility and Pages state; why the site mp4s are not LFS despite the root `*.mp4` rule; the hangar tests/ and harness/ for rules that would reject a vendored folder.

## Sources opened (all local files, 2026-12-09)
docs/audits/2026-12-05-interface-audit.md (lines 1-12 via grep, 242-300); docs/task-ledger.md (T-160 row, line 176); docs/spec-amendments.md:1821-1827; docs/audits/2026-12-08-hangar-reimport.md (1-40); knowledge/span-plus-50-2026-12-06.md (format); tools/refresh.py (greps and lines 1-46, 81-212); .gitattributes (head); redesign/site (ls, du, find, greps in app.html, site.js, viewer.js); ../dbf-hangar/README.md (1-80); CLAUDE.md; viewer/README.md; viewer/modes/designs.js (1-60) and updates.js (grep); .github/workflows/pages.yml; .gitattributes; .gitignore (grep); docs/team-guide.md (grep lines 224, 481); designs/concept-a-reborn (ls, sizes, grep). docs/integration/hangar-migration-map.md does not exist (docs/integration/ has only DaVinci files and team-handoffs.md); docs/audits/2026-12-04-hangar-migration.md was cited through the audit, not opened.

## Conductor correction, 2026-12-09

The statement above that the Explorer has no public URL is wrong. GitHub Pages is on for DBF-Combined in branch mode (no workflow file needed): `gh api repos/davinciucberkeley-collab/DBF-Combined/pages` on 2026-12-09 returned build type "legacy", source branch `redesign/v1`, path `/`, status "built", and https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/ answered HTTP 200. So options (c) and (e) need no new publish step: the Explorer is already public and updates on each push of `redesign/v1`. Their cost lines that count a Pages workflow should be read without it. The count "0 Git LFS files under redesign/site" was re-checked and holds (`git lfs ls-files | grep -c redesign/site` = 0).

## Conductor recommendation after reading the 2026-12-02 meeting transcript (AM-163)

Source: "2026-12-02 DBF Weekly Check-in (transcript).pdf" (Dillon's Downloads folder, read in full 2026-12-09; timestamps are the transcript's; speaker names are inferred from context, the file labels them Speaker 1 to 5).

What was said:
- [34:47] Douglas: there are now several ways to view the same design; the goal is one interface where each person has their own copy or version that can be pulled up and compared. The design status and the API guide should become sections of the existing plane viewer.
- [36:41] to [38:35] Douglas: a budget breakdown as a filter of the plane viewer, the BOM connected to each part. Tristan: the viewer already has a basic BOM.
- [46:19] Douglas: the next main goal is one studio with different modes, "from a couple to one"; a version deployed online that someone can explore; fewer digital things to juggle. Priority order: demonstrations (highlight reel) and consolidation first, then simplifying the plane and getting closer to building.
- [24:16] Douglas: delete almost as much as you generate, in numbers of interfaces.
- [28:39] Douglas: one thing does one job and is called in different ways; requirements, updates and simulation should come from the same source, not only sit in the same repo.
- [55:23] to [57:24] Dillon asked whether everything goes into the hangar or a new tool; Tristan: the hangar is the one, each person on their own branch with their own role (Dillon: the design itself). Douglas: which tool does not matter as long as it is consolidated; modes such as simulation and CAE.

Reading: "merge" means one viewer, not one repository. Copying the static Explorer into the hangar site (option b) would leave two interfaces behind one address and add 153 MB; it does not meet what was asked. Linking only (options c, e) is not a merge either.

Recommended route: option (d), staged, ending in (a), with the Explorer retired page by page.
1. Now, no code: the design data is already in the hangar (pull request 16). One link from the hangar to the public Explorer as a stopgap while modes are built (Tristan adds it).
2. First mode: BOM and budget in the hangar viewer, tied to the parts (asked for by name at [37:59]; the hangar already carries the BOM data and a basic BOM view). Smallest step that shows the direction.
3. Next modes, in order of how well the data already fits: build sequence (the 77 steps, step by step in the 3-D viewer; the film stays a linked video, not in git: 88 MB), claims / proof graph (same source as the requirements tracker), simulation replays (with Vaibhav's simulation mode), drawings, build guide, bibliography.
4. Each Explorer page is removed when its mode lands; `tools/refresh.py` keeps producing the data and the hangar import carries it.
Not recommended: a full native rebuild in one go (4 to 8 builder-weeks EST, not before 2026-12-16) or the full copy.

Needs Tristan (his viewer code): agreement that concept A modes are built on our own branch of the hangar and reviewed by him; where per-design data and large media live; whether the viewer can host per-design pages. Needs Douglas: confirm that "one viewer, modes added in stages, Explorer retired as they land" is what he means, and whether the public Explorer may stay up until then.
