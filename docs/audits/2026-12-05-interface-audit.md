# Interface audit: concept A Explorer (T-131c, AM-111 section 14)

2026-12-05 · reviewer (opus 5.5) · read-only · complete

**Verdict: 12 / 20, Acceptable (Impeccable audit bands).** The Explorer has a working token system, both themes, a skip link,
landmarks, visible focus, 44 px touch targets on coarse pointers, and text contrast at or above 5.2:1. A new reader still cannot
trust what it says about the current design status. The pages disagree on the headline numbers (13 FAIL vs the current 1 FAIL,
three budget totals, four predicted masses). Some status chips show one word over another status's colour. The build film and the
headline sim verdict are dated to D-267 while the replays are D-272. Three stacked stylesheets override each other's tokens.
For moving to dbf-hangar: no Explorer page moves over as-is. Six pages can move with changes into the hangar data contract
(scorecard, mass, fea, mechanisms, ledger, bom), and five have no hangar home (Decision narrative, proof chain graph, FEA
utilisation map, sim replays, build film / docs). Fix only the truth and labelling items now; leave all visual work to the
migration.

Target: `redesign/site/` (`app.html` source, `index.html` generated, `site.js`, `viewer.js`, `replay.js`, `model.js`,
`fea-view.js`, `site.css`, `app.css`, `explorer.css`, `proofs/`). A refresh was rewriting files in `data/` and `app.html` during
the audit (app.html mtime 06:10, data/ 05:54). Values quoted below are from those files as read, so some may be mid-update.
Each value finding says whether the refresh could clear it. Nothing was rendered (no browser). Layout, gesture and visual checks
are marked "not rendered".

## Validators run

| Check | Command | Result |
|---|---|---|
| Impeccable detector (launcher 4.6.0) | `impeccable detect app.html site.css explorer.css app.css site.js viewer.js replay.js proofs/index.html proofs/embed.css` (cwd repo root) | exit 2: 336 findings + 69 advisory. tiny-text 295, cramped-padding 33, design-system-font-size 30, design-system-radius 29, design-system-color 10, design-system-font 5, side-tab 2, broken-image 1. The detector warns: "7 files scanned with regex matching only (.css, .js) ... findings are an undercount" |
| Repo writes by the tooling | `git status --short` before / after | no new files (no PRODUCT.md / DESIGN.md / .impeccable written) |
| Contrast (WCAG 2.x formula, computed from token hex) | python, scratchpad only | light: fg-3 / bg 5.63, st-unverified / bg 5.45, st-checked / bg 5.25, st-fail / bg 5.80, accent / bg 6.54, line-2 control border / bg 3.23. dark: fg-3 / bg 6.64, fg-3 / panel-2 5.56. All pass AA. |
| Project validators (LOCAL.md: ledger_audit, run_all, gates) | not run | brief: refresh in progress, no gates or builds |

Detector caveats, checked in context:
- **design-system-\* (74 findings) are not valid drift evidence.** The detector loaded the repo-root `DESIGN.md`, which describes
  the C0 "Design-Build-Fly Review Platform ... lift + cruise VTOL ... dark graphite ... one blue signal accent"
  (DESIGN.md lines 2-3). It does not describe the concept A Explorer (warm paper, Newsreader + IBM Plex, square corners;
  explorer.css lines 1-6). These findings show that **DESIGN.md is stale**, as PRODUCT.md is (known context). They are not
  defects in the Explorer.
- **broken-image is a false positive**: `<img id="lb-img" alt="">` (app.html:3229) is the lightbox image, filled by site.js
  at open time.
- **tiny-text is partly real**: 11 px body text and 9 to 12 px SVG labels exist (app.html:226 `font-size: 10px`, :229 9px,
  :230 11px; proofs/embed.css 11.5 / 12 / 12.5 px). The count of 295 is inflated by repeated SVG text nodes.
- **side-tab** (`border-left: 3px solid var(--st-unverified)`, app.html:262 / :266, and the `.ds-callout` rules at
  explorer.css:148-150): this is a coloured left rule on callouts. It is acceptable in the Operate / Read mode as a status cue,
  because a word goes with it. P3 at most.

## Audit health score

| # | Dimension | Score | Key finding |
|---|---|---|---|
| 1 | Accessibility | 3 | Route changes do not move focus or announce the new page (site.js:76-103). The canvas focus outline is removed (app.css:82). The looping autoplay video ignores reduced motion (app.html:356). |
| 2 | Performance | 2 | One 1.16 MB HTML holds all 11 pages, including a 0.5 MB bibliography. The GLB is shipped twice (2.6 MB binary + 3.5 MB base64 JS fallback). viewer-data is shipped as both .json and .js (332 KB each). |
| 3 | Theming | 2 | Three token layers (site.css → app.css/embed.css → explorer.css) redefine the same tokens. site.css repeats whole blocks. data-status="PASS" has no token. |
| 4 | Responsive design | 3 | Breakpoints at 480-1360 px, a nav drawer, safe-area insets, 44 px targets under `pointer: coarse`, `touch-action` set on both drag surfaces. Not rendered. |
| 5 | Implementation integrity | 2 | Status vocabulary drift (chip word ≠ chip status). Headline values conflict across pages. Legacy K09-L names in the code. |
| **Total** | | **12 / 20** | **Acceptable (significant work needed)** |

## Implementation integrity verdict

**FAIL for a record-of-truth surface (Operate / Read).** The visual system is coherent and product-specific: paper and ink,
serif display headings, hairline rules, square corners, a status ladder whose words go with its colours (explorer.css:1-6;
site.css:119-126). The data layer is not coherent:
1. The status chip attribute and its visible word disagree (Critical 2).
2. The same headline quantity has different values on different pages (Critical 1).
3. A stylesheet loaded later silently overrides the base system's tokens (Major 4).

The design does not read as LLM-generated in its styling. What does read that way is the **copy**: table cells hold a paragraph
each, with chains of D-, T-, AM- and CL- ids in parentheses (Status table row 6, app.html:1266). That hurts scanability more
than any visual issue. It is the main remaining gap against the user's 2026-11-13 "professional, not LLM-looking" request.

## Findings

Severity: Critical = misleads a reader about the design state (P0/P1); Major = significant difficulty or a standard missed (P1/P2);
Minor = workaround exists (P2/P3).

### Critical

**C1 [P1] Headline status values conflict across pages.** Implementation Integrity / clarity.
- Status page: "13 strict proof claims FAIL (run_all 2026-12-01, D-267)" (app.html:1250, :1254, :1260, :1266 row 5, :1272).
  Decision baseline: same (app.html:464).
- CLAUDE.md (current state): 1 claim fails at run_all 2026-12-04 (CL-A-VIB-FC). Commit 31fb9fc6 says T-133 / D-274 fixed it.
- Budget appears as $1,997.94 (app.html:427, 463, 472, 482, 1302, 1307) and $1,992.19 (app.html:1266 row 10). CLAUDE.md has
  $1,997.65.
- Predicted mass appears as 1,920 g / 1.920 kg (8×), 1.918 kg (6×), 1.913 kg (1×) and 1.934 kg (2×). 1.934 kg is the D-272 value
  in CLAUDE.md.
- Simulations page summary: "Latest (D-267, 2026-12-01): all simulations pass" (app.html:2782). The replay selector there
  defaults to "current D-272" runs (app.html, `#rp-f-case`; assets/sims3d/manifest.json `version 20261202a`, D272_* entries).
- D-267 appears 43 times in app.html, D-272 19 times, D-274 3 times.
- Impact: a new reader sees "13 FAIL" on the Status page, which is the page meant to answer "where are we". That contradicts
  the record.
- Refresh: the Status block is "regenerated by site/sync_status_a.py" (app.html:1276), so the running refresh may clear part
  of this. The Decision baseline row and the Sims summary are hand-written HTML. Re-check after the refresh.
- Recommendation: one source per headline value, the same "as of D-xxx, date" stamp on every page, and stale rows labelled.
  `/impeccable clarify`.

**C2 [P1] Status chip word and status colour disagree.** Implementation Integrity / Accessibility (WCAG 1.4.1, colour must not
contradict text).
- Status "Top open issues" table (app.html:1266):
  - Row 6 `data-status="PASS"` shows "OPEN". PASS is not in the status ladder (site.css:262-267 define UNVERIFIED, PROPOSED,
    MODELLED, CHECKED, VERIFIED and FAIL). `--st-c` is therefore unset, and the chip renders as uncoloured text with an empty
    marker.
  - Row 7 `data-status="FAIL"` shows "OPEN", although its text says "PASS by 0.07 m/s".
  - Rows 1, 2 and 5 use `FAIL` with "OPEN". Row 9 uses `UNVERIFIED` with "MARGINAL", and row 11 `UNVERIFIED` with "EST".
- The Status key (app.html:1278-1283) promises "A word always accompanies its colour". Here the word and the colour say
  different things.
- Impact: a reader scanning colour sees a pass as a failure (row 7) and cannot read row 6 at all.
- Recommendation: limit chips to the six ladder words. Put OPEN / MARGINAL / EST in a separate column. `/impeccable clarify`.

**C3 [P1] Stale media is not dated against the current design.**
- The build film: "re-rendered 2026-12-02 at D-267" (app.html:365). The current design is D-272 / D-274.
- The Build guide header says "67 steps in 10 stages" (app.html:1328). The generated guide body below it says "the 77 steps of
  qp/A/cad/a_assembly_plan.py" (app.html:1342).
- The nav tooltip for Build guide reads "Step-by-step build manual ... (K09-L, previous design)" (app.html:132), but the page is
  concept A.
- Impact: a reader cannot tell whether the film and clips show the design that will be built.
- Recommendation: put a "shows design D-267; current D-27x; changes since: ..." line on the film, the stage clips and every sim
  table. Fix the tooltip and the step count. `/impeccable clarify`.

### Major

**M1 [P1] A single-page route change does not move focus or announce the page.** Accessibility (WCAG 2.4.3, 4.1.3).
- `route()` (site.js:76-103) toggles `hidden` on `.view` sections, sets `aria-current` and `document.title`, and scrolls. It
  does not focus the new `<h1>` and has no live region.
- Screen-reader and keyboard users stay on the nav link with no cue that the content changed.
- `/impeccable harden`.

**M2 [P2] The 3-D canvas has no visible focus.** Accessibility (WCAG 2.4.7).
- `#canvas { outline: none }` (app.css:82) overrides the global `:focus-visible` outline (explorer.css:60), and the canvas is
  `tabindex="0"` (app.html:162).
- Keyboard users who tab into the model cannot see where they are. The keyboard shortcuts in viewer.js:740-748 work, but they
  are only listed in title tooltips.
- `/impeccable harden`.

**M3 [P2] The looping autoplay video ignores reduced motion.** Accessibility (WCAG 2.2.2, 2.3.3).
- "How it flies" `<video ... autoplay muted loop>` on the default page (app.html:356). The reduced-motion rules only stop CSS
  transitions and animations (app.css:23, site.css:195). They do not stop video.
- Controls are present, which mitigates this.
- These rules are also the global `!important` kill that the playbook flags: they remove useful state feedback such as the
  explode and loading bar transitions.
- `/impeccable animate`.

**M4 [P2] Three token layers override each other.** Theming.
- Load order is site.css → app.css → proofs/embed.css → explorer.css (app.html:7-10).
- explorer.css says it "overrides their tokens and layout" (explorer.css:3-4). It redefines the type scale (`--text-xl` 26 →
  28 px, `--text-2xl` 32 → 40 px), sets every radius to 0, and replaces all surface and ink colours (explorer.css:10-40, over
  site.css:22-28 and 97-160).
- site.css repeats whole blocks verbatim: the status ladder (lines 262-267 = 502-507), `.ds-badge` (257-258 = 498-499), and the
  metric media query (297 = 527).
- Hex literals: site.css 145, explorer.css 58, app.css 16.
- proofs/embed.css hard-codes 11.5, 12, 12.5, 13, 13.5, 15, 18, 20 and 22 px (embed.css:13, 107, 112, 187). These are off
  explorer.css's stated 12 / 14 / 16 / 20 / 28 / 40 scale.
- Impact: every visual change needs three files read in order. This is also the main obstacle to mapping the Explorer onto
  hangar tokens.
- `/impeccable distill`, then `/impeccable typeset`.

**M5 [P2] Payload: everything ships on the first page load.** Performance.
- index.html is 1,159,470 bytes with all 11 views inline. That includes the generated bibliography (data/bibliography.html is
  507,857 bytes) and a long series of inline SVG concept sheets.
- The GLB is shipped twice: assets/concept-a.opt.glb is 2.63 MB, and data/assembly.opt.glb.part1.js is 3.51 MB of base64 used
  as a fallback when .glb fetches fail (viewer.js:781-805, replay.js:13, 51).
- viewer-data is shipped as .json and .js (332 KB each). assets/concept-a.glb is 12.5 MB and sits unused beside the
  optimised copy.
- Good: replay.js and fea-view.js are lazy-imported on first visit (site.js:98-99). Drawing thumbnails use `loading="lazy"`
  (9 of 10 `<img>`). The build clips use `preload="none"`.
- `/impeccable optimize`.

**M6 [P2] Table cells hold whole paragraphs.** Clarity / scanability (Operate / Read).
- The Status issues table packs a 90-to-150-word paragraph into each "Issue" cell (app.html:1266). The "Next steps" table does
  the same (app.html:1275).
- Units, thresholds and verdicts are buried in prose instead of numeric columns (for example "Value | Limit | Margin |
  Verdict").
- This conflicts with REVIEW-STYLE.md ("KPI strip ... value colored", "Tables: ... right-aligned numbers, cells colored ok /
  warn / bad"), and it is the main "LLM-looking" tell.
- `/impeccable distill`.

### Minor

- **m1 [P3] Legacy K09-L names in the code.** The localStorage prefix is `k09l.` (app.html:3, site.js:10-11) and the ready flag
  is `window.__k09lReady` (viewer.js:815). Invisible to readers, but it confuses maintainers.
- **m2 [P3] Small SVG label text.** The GA sheet uses 9 to 11 px labels (app.html:226-230). Proof tables use 11.5 to 12.5 px
  mono. This is below the 12 px floor of the stated scale. The impact is small at drawing zoom.
- **m3 [P3] The theme button is a toggle without a state.** `aria-label="Switch theme"` and no `aria-pressed` (app.html:117).
- **m4 [P3] The plot scrubbers are pointer-only.** `pointerdown/move` on the plot SVG (replay.js:217-218). The range slider
  next to them is the keyboard path, so there is a workaround. `touch-action: pan-y` is set (explorer.css:405). Not rendered:
  gesture not exercised.
- **m5 [P3] Two external hosts are needed to render.** Google Fonts (app.html:5-6) and jsDelivr three@0.170.0
  (app.html:11-13). Offline or file:// opens fall back to Georgia / system fonts and fail to load the 3-D view. The hangar uses
  three@0.160.0 from the same CDN (viewer/README.md).

## Patterns and systemic issues

- Truth is copied into hand-written HTML in several places instead of read from one generated source, so the copies drift
  (C1, C3). Generated blocks (`<!-- ...:begin (generated by ...) -->`) stay current; hand-written summaries do not.
- Status words come in five unrelated families with no mapping between them:
  - `data-status` ladder: PROPOSED, MODELLED, CHECKED, VERIFIED, UNVERIFIED, FAIL.
  - phase: DONE, PARTIAL, NOT STARTED (explorer.css:232).
  - free labels: OPEN, MARGINAL, EST.
  - claim verdicts: PASS, FAIL.
  - bibliography "Status" columns.
- Layered overrides instead of edits (M4). The 2026-11-16 redesign was added on top of the old system and never folded back
  into it.

## Positive findings

- Text and status colours meet AA in both themes (computed above). Control borders reach 3.23:1. A `forced-colors` rule exists
  (explorer.css:64).
- Semantic structure:
  - a skip link (app.html:112)
  - `<header>`, `<nav aria-label="Pages">`, `<main>`, `aria-current="page"` on nav
  - labelled `role="group"` segmented controls with `aria-pressed` (app.html:165-184)
  - a focus trap and Esc on the mobile drawer (site.js:29-42)
  - `aria-live` on the inspector (app.html:202)
- Touch: one 44 px rule for coarse pointers covers every control family (explorer.css:304-312). The drag surfaces set
  `touch-action` (app.css:82, 499; explorer.css:405).
- Honest labelling where it exists: "Playback of recorded simulation output (not a new simulation)" (app.html:2790); "Nothing
  is VERIFIED: no part has been bought, weighed or flown" (app.html:1271); a Status key page; `ds-source` citation lines under
  the tables.
- Lazy loading of the heavy views (FEA, replays) and of the clips.

## Consistency table (across Explorer pages)

| Aspect | What is used | Where | Consistent? |
|---|---|---|---|
| Display font | Newsreader (serif) for `.ds-display` / `.sh-t` | explorer.css:10; all page h1/h2 | Yes. Differs from REVIEW-STYLE's Barlow set, an exception recorded in REVIEW-STYLE.md line 33 |
| Body / UI font | IBM Plex Sans | site.css:18-19 | Yes |
| Mono | IBM Plex Mono for numbers / ids | site.css:20 | Mostly. SVG sheets set `font-family="var(--font-mono)"` as an attribute (app.html:605 ff.), where var() is not valid, so the browser falls back to the inherited sans. Not rendered. |
| Type scale | Stated 12 / 14 / 16 / 20 / 28 / 40 (explorer.css:5) | site.css 12/14/16/18/26/32/22 overridden; proofs/embed.css 11.5-22 px literals; app.css 1.0625 / 1.1875 / 1.625 rem literals | No (M4) |
| Colour | Warm paper / ink, one blue accent, six-step status ladder | explorer.css:17-40 over site.css:97-160 | Tokens yes; 219 hex literals across 3 files |
| Corners | 0 everywhere (explorer.css:12) | site.css / app.css still write 2px, 3px, 50% literals (site.css 11× 2px, 9× 3px) | Mostly square; round dots are intended markers |
| Spacing | 4-64 px `--space-1..8` | site.css:42-49 | Yes |
| Status chips | `.ds-badge` square marker + word | site.css:257 → explorer.css:179-182 | No: word ≠ status (C2); PASS has no style; phase chips are a separate family |
| Tables | `.ds-table` in `.scroll` wrappers; `ds-source` line after | Status, BOM, Decision, bibliography | Structure yes; numbers sit in prose cells (M6); no sortable headers or right-aligned numeric columns as REVIEW-STYLE asks |
| Page head | crumb + h1 + summary (Aircraft) vs `section.c > header > h1.sh-t` + sh-meta (Status, Build, Sims) | app.html:142-146 vs 1247-1250 | Two patterns |
| Dates / design stamps | sh-meta dates: 2026-11-15, 2026-11-23, 2026-12-01 | app.html:453, 2781, 1249 | No common "as of" stamp (C1, C3) |

## Usability and clarity (Operate / Read)

| Question | Answer from the interface | Grade |
|---|---|---|
| Can a new reader find the current design status? | Yes, Status is in the nav under "The plan" (app.html:133). The summary is the first line, but it reports D-267 (13 FAIL) rather than the 2026-12-04 state (C1). The Aircraft status bar shows mass, CG, claims and "Data built" from generated data (app.html:147-153), which is the most reliable place. | Partial |
| Verified vs estimate? | Good intent: the Status key defines the ladder, "Nothing is VERIFIED" is stated, and EST is written inline. Undermined by chip / word mismatches (C2) and EST used as a chip word. | Partial |
| What is stale (film, sim replays)? | Replays are labelled "current D-272" vs "D-267 (record)" per run, which is good. The film and stage clips carry only their render note (D-267), with no current-design comparison. The Sims summary still says D-267 "all pass". The Build tooltip says K09-L. | Poor |
| Record vs current | "(record)" and "earlier design (record)" are repeated inline in most rows (for example app.html:1266 rows 3, 13; 1275). A collapsed "History" disclosure exists (app.html:1257) but is used once. | Noisy |

## DBF Hangar compatibility

Sources: `../dbf-hangar/viewer/README.md` (data contract, modes), `viewer/style.css:1-90, 97-130, 198, 268-316`,
`viewer/lib.js:3`, `viewer/ui/scorecard_rows.js:44-48`, `viewer/vp/status.js:47-53`, and
`docs/audits/2026-12-04-hangar-migration.md` §2-3. Read-only, with no git commands in dbf-hangar.

Hangar model: one app ("Plane Studio") with a sidebar listing designs and five modes as tabs: Designs, Compare, Stress, Updates,
Ledger. Deep links use `#m=<mode>&d=<id>`. It reads only generated `viewer/data/`: `index.json` v2, `<id>.glb` (metres, y-up,
node name = component id), `.scorecard.json` (tiers → results `{check_id, status, message, criterion, data}`), `.mass.json`
(`mass_g, cg_mm`), `.mechanisms.json`, `.fea.json`. It has no per-design HTML.

| Explorer page / capability | Moves to hangar | Changes needed |
|---|---|---|
| Aircraft: 3-D viewer, part tree, inspector, explode | **With changes** → Designs mode | The GLB must have one node per component id, metres, y-up. The Explorer uses an aircraft-axis frame converted in code (model.js `ac2gl`/`gl2ac`), and the node naming of concept-a.opt.glb (gltf-transform) was not checked. Part CG `cg_xyz_m` (metres) → `cg_mm`. Interfaces / edges (`edges`, `connection_types` in viewer-data.json) and the wiring view have no hangar field. Drop the base64 fallback. |
| Aircraft: status bar (mass, CG, claims) | **With changes** → Designs overlay + `index.json` `mass_g`, `cg_mm`, `tiers` | Claims count → tier PASS/FAIL counts |
| Aircraft: GA sheet, "how it flies" video, build film | **No** | The hangar has no media or drawing view (migration audit §3 "Build film: Nothing found"). Link out. |
| Decision (narrative, morph chart, concept sheets, trade matrix) | **No** | No narrative page. Move to docs and link from `plane.yaml` notes. |
| Proofs (requirement → claim → calc → parameter chain, graph.js / readable.js 1.4 MB) | **With changes (results only)** → `.scorecard.json` | Claim verdicts map to `results[].status` with `criterion` and `message`. The chain graph and its drill-down have no hangar view. Vocabulary: see below. |
| Structures (hub / arm FEA 3-D utilisation map, fea-hub.js 3.7 MB, fea-arm.js 2.7 MB) | **With changes (summary only)** → Stress mode `.fea.json` `{status, up_to_date, worst}` per part | The 3-D utilisation field cannot move. Link out. |
| Simulations (tables + flight / landing replays) | **Partial** | The linkage sweep can map to `.mechanisms.json` (input_deg → transforms) for the hangar timeline. Flight and landing replays (assets/sims3d/*.json, a time series of rigid-body poses and plots) have no player. Sim pass / fail rows go to the scorecard. |
| Subsystems (mass by subsystem) | **With changes** → `.mass.json` `per_component` + grouping | The hangar has no subsystem grouping field in the contract. |
| Team | **No** | Closest is Updates mode (`updates: [{week, entries:[{person, link, changed}]}]`). |
| Build guide (77 steps, stage clips, drawings) | **With changes (steps only)** → `plane.yaml assembly.sequence` | Clips and drawings have no slot. Step count must be reconciled first (C3). |
| Status (phases, open issues, tests, decisions) | **With changes** → Ledger mode (`id, kind, status, owner, summary, due, decided_in`) | Paragraph cells must become one-line summaries (M6). Status words must be mapped. |
| BOM ($ vs $2,000) | **With changes** → `plane.yaml bom.items` + BOM tab | The hangar BOM tab shows parts and mass, not prices (migration audit §3). The budget total and margin need a hangar field or a scorecard check. |
| Docs + bibliography | **No** | Link out. |

Concrete mismatches:

| Area | Explorer | Hangar | Note |
|---|---|---|---|
| Status vocabulary | PROPOSED / MODELLED / CHECKED / VERIFIED / UNVERIFIED / FAIL + DONE / PARTIAL / NOT STARTED + OPEN / MARGINAL / EST | PASS / FAIL / WARN / SKIP / "NOT CHECKED" (lib.js:3; groups "Needs fixing / Warnings / Not checked / Not applicable / Passing", scorecard_rows.js:44-48) | Needs a written mapping, for example MODELLED / CHECKED → PASS with `data.evidence_level`, UNVERIFIED → WARN, PROPOSED → SKIP. The hangar has no "verified on hardware" level. |
| Claim / requirement terms | claim (CL-A-*), requirement (R-*, A-P*), test (TP-*, T-A-*) | check_id, criterion, tier | Claim id → check_id; requirement → criterion |
| Theme default | Dark unless the stored choice is light (app.html:3) | Follows the OS (style.css:10) | |
| Surfaces | Warm paper #F4F1E8 / ink #1B2230 | Cool #f6f7f9 / #1b1f27 | |
| Accent | #1F5A82 light, #86BCE3 dark | #1f6feb, #5b9dff | |
| Status colours | six-step ladder `--st-*` | `--pass/--fail/--warn/--skip` (+ -bg) | |
| Fonts | Newsreader + IBM Plex Sans / Mono (Google Fonts) | Inter / system-ui + ui-monospace (no web fonts) | |
| Body size | 16 px, 12-40 scale | 13 px, small 11.5, pills 10.5 | Hangar body is below the REVIEW-STYLE 16 px; the hangar is dense by design |
| Corners | 0 | 4-8 px, pills 99 px | |
| Units | `cg_xyz_m` (m, aircraft axes); masses g / kg via `fmtMass` (model.js:25, kg above 10 kg) | `mass_g`, `cg_mm`, glb metres y-up | |
| Navigation | Grouped left nav of 11 pages per design | Design list sidebar + 5 modes | The Explorer is single-design. Its pages become one design's data plus external links. |
| Interaction | Segmented `aria-pressed` buttons, inspector panel, explode slider, `/` search, number-key modes | Segmented `.seg button.active`, inspector, explode slider, timeline | Close match |
| Assets | GLB 2.6 MB + base64 JS 3.5 MB; FEA fields 6.4 MB JS; mp4 clips; webp drawings; sims JSON | `.glb` + JSON only | Media and FEA fields have no slot |
| External loads | Google Fonts, jsDelivr three 0.170.0 | jsDelivr three 0.160.0 | Version drift |

## Fixes worth making now vs after the hangar migration

Now (truth and labelling only; cheap, and they matter while the Explorer is still the reference):
1. C1: put one "as of D-xxx, date" stamp on every page. Drive the Status, Decision-baseline and Sims summaries from the same
   generated values after the running refresh, then re-check (13 FAIL → current count, one budget, one mass).
2. C2: limit chips to the ladder words, move OPEN / MARGINAL / EST to text, remove `data-status="PASS"`.
3. C3: date the film, clips and sim tables against the current design. Fix the Build nav tooltip (app.html:132) and 67 vs 77 steps.
4. Mark the repo-root `DESIGN.md` (C0 review platform) stale, as PRODUCT.md already is known to be, so Impeccable stops scoring
   against it. This is a doc note; do not run Impeccable's PRODUCT / DESIGN writers.

Wait for the hangar migration (do not invest in the Explorer's own system):
- M4 token consolidation and the type scale, M5 payload splitting, M6 table restructuring (do this as the ledger / scorecard data
  mapping instead).
- M1 / M2 / M3 accessibility fixes, unless the Explorer stays live past the go / no-go (2027-01-29). They are small (focus h1 on
  route, canvas focus ring, reduced-motion pause), so move them to "now" if the migration slips.
- m1-m5.
- Migration prerequisites: the status-vocabulary mapping table, units (m → mm, aircraft axes → glb y-up), and a decision on
  where media, FEA fields and replays live (links from `plane.yaml` notes, per migration audit §5).

Recommended Impeccable commands, in priority order: `/impeccable clarify` (C1-C3, M6); `/impeccable harden` (M1, M2);
`/impeccable animate` (M3); `/impeccable distill` (M4, M6); `/impeccable optimize` (M5); `/impeccable typeset` (scale);
`/impeccable polish`. None were run.

## Non-blocking suggestions (could it be simpler, could anything be removed)

- Check whether `assets/concept-a.glb` (12.5 MB) is used by anything outside the site. viewer.js and replay.js load only
  `concept-a.opt.glb`, although the viewer.js:3 comment still names the 12.5 MB file. If nothing else uses it, take it out of
  the served site. Do the same for one of `viewer-data.js` / `.json`.
- Fold explorer.css back into one stylesheet and delete the duplicated blocks in site.css (lines 498-527, 613 repeat 257-297, 407).
- Drop the inline "(record)" asides in table cells. The existing `details.hist` disclosure already holds history.

## Process

- Agents: this reviewer only (opus 5.5, fresh instance), brief T-131c from the conductor. No agents launched.
- Steps: read LOCAL.md and the Impeccable audit.md playbook, ran the Impeccable detector, read the Explorer code and the hangar
  viewer code, computed contrast, wrote this file.
- Skill: Impeccable `audit` playbook (as the brief requires), inside the reviewer role. Superpowers
  `requesting-code-review` (LOCAL.md mapping) was not invoked; the brief named Impeccable as the method.
- Process misses: none found in this run. The project validators (LOCAL.md mapping) were not run, as the brief directed (refresh
  in progress). `plans/agent-log.jsonl` does not apply here (LOCAL.md maps agent logs to ledger T-ids); the T-131c ledger row was
  not read.

## Sources opened this run

- `redesign/site/app.html` (lines 1-20, 100-210, 1244-1283, 1322-1335, 2777-2800; greps), `site.js` (10-11, 29-42, 76-104, greps),
  `viewer.js` (greps 155-815), `replay.js` (13, 205-232), `model.js` (21-25), `site.css` (18-59, 97-170, 257-267, greps),
  `app.css` (greps), `explorer.css` (1-64, 148-182, 232, 257-312, 405), `proofs/embed.css` (greps), `proofs/index.html` (greps),
  `data/viewer-data.json` (keys), `assets/sims3d/manifest.json` (head), `data/` and `assets/` sizes.
- Repo-root `DESIGN.md` (lines 1-40).
- `docs/reference/REVIEW-STYLE.md`, `docs/reference/agent-standard/LOCAL.md`, `docs/audits/2026-12-04-hangar-migration.md` (outline greps).
- `../dbf-hangar/viewer/README.md`, `style.css` (1-90, greps), `lib.js:3`, `ui/scorecard_rows.js` (greps), `vp/status.js` (greps).
- Impeccable 4.6.0 `skills/impeccable/reference/audit.md`; detector output in the scratchpad (not in the repo).
