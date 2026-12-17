# T-231 review: hangar visual style on the linked sections (uncommitted)

Reviewer: fresh, opus-tier role (Sonnet 5.5 session). Date 2026-12-16. Nothing was edited, committed or pushed.
Request served: "now the next step is to have the linked sections also match the same visual style while keeping the same data".
Reference look: `dbf-hangar/viewer/home.css`.
Scope: hangar `viewer/skin.css` (108 lines), `viewer/frame.js`, `viewer/index.html`, `viewer/reel/*`, `tests/test_tools_js.py`; DBF-Combined `redesign/site/hangar-skin.css` (59 lines), `app.html` head script and link, `site.js`.

## Validators (run first)

| Command | Result |
|---|---|
| hangar: `.venv/Scripts/python.exe -m pytest tests/test_viewer_static.py tests/test_viewer_model.py tests/test_tools_js.py tests/test_studio.py tests/test_bom_verified_js.py -q` | `32 passed, 86 deselected, 12 warnings in 19.57s` (warnings are trimesh divide warnings, not from this change) |
| hangar: files touched under designs/, core/, schema/, plans/, ledger/, reviews/ (`git status --short`) | none. Changed: tests/test_tools_js.py, viewer/frame.js, index.html, reel/index.html, reel.css, reel3d.js. Untracked: viewer/skin.css and viewer/mockups/ |
| DBF-Combined: `python -I tools/refresh.py --check` | `refresh: everything is up to date (21 targets)` |

Not run: the "86 deselected" tests (the five files' default selection); other suites; `ledger_audit.py`.

## Scorecard

| # | Criterion | Verdict |
|---|---|---|
| C1 | Same data | PASS with one note (brand hidden at 390 px too) |
| C2 | Match | FAIL (minor, several leftovers) |
| C3 | Legibility and access | FAIL (one major: viewer overflows at 390 px; minor contrast misses) |
| C4 | No regression without the skin | PASS (one minor) |
| C5 | Tests and rules | PASS |

## C1 Same data: PASS

Method: loaded the Explorer (`app.html`, routed to the local folder) with and without `?skin=hangar`, five pages (#aircraft, #sims, #proof, #decision, #limits), light and dark, 1440x900, 1280x620 and 390x844. Compared every visible text string (count per string) between the two loads.
- 1440 and 1280: the only strings that stopped being visible are "Concept A" and "DBF VTOL" (the Explorer brand, `.ds-brand`, hangar-skin.css:41-45). The theme button `#theme` is hidden too (same line). The whole `.app-bar` is hidden at 769 px and wider (hangar-skin.css:43-46); its other content was only the Menu button, which is already `display:none` at that width (measured: width 0 in both loads).
- 390 px: the app bar stays, the "Menu" button stays (89 x 44 px, measured), the side menu text is identical. Hidden: the brand ("Concept A" lost) and the `#theme` button (`display:none`, measured). So the brand and theme switch also disappear at narrow width, not only on wide screens. The framed page still has the hangar header with its own theme button (capture f390.png), so no control is lost when framed. Opened by itself with `?skin=hangar` at 390 px there would be no theme control.
- No page showed any other lost text, and no page had horizontal overflow in the Explorer (scrollWidth equals clientWidth in all 30 cases).
- Viewer: skin.css changes values only (colours, radius, font, text-transform). Not diffed string by string; see "Not checked".

## C2 Match: FAIL (minor)

Matches: Manrope everywhere in the skinned Explorer (computed font check found only one `BUTTON` on Arial), no Newsreader serif left, ink and coral accent, pill header chips and rounded white cards in the viewer (captures `after/model-*.png`, `f1440.png`).
Still old style:
1. Explorer side-nav group labels ("OVERVIEW", "THE CASE", "THE PLAN") are uppercase: `explorer.css:81` (`.ngh`) and `:90`, `:383`. `hangar-skin.css:38` only de-capitalises `.ds-label`. Computed check at 1440 still lists `ngh`, `lab` and `ds-label` as uppercase (`site.css:208`, `:302`, `:331`, `:391`, `:438`, `:665`, `app.css:276` set uppercase and are not overridden). Fix: add `.skin-hangar :is(.ngh, .rail h2, .rp-chip-h, .ds-table th, .ds-kit h3, .ds-kit h4, .ds-trade th, .ds-part h3, .ds-part h4, .ds-rowlabel, .morph-ctl .lab) { text-transform:none; letter-spacing:0 }`. Also check why `.ds-label` is still uppercase (a later site.css rule at `:474` may win on source order).
2. Explorer controls are still square: the Aircraft / Cruise / Realistic segmented buttons and "Fasteners", "Fit" (`f1440.png`). The skin sets `--radius-*` tokens but those controls evidently use fixed square borders. Fix: add `border-radius` rules for the segmented controls and `.ds-btn` under `.skin-hangar`.
3. Explorer "MODELLED" tag shows a violet label (`f1440.png`). Fix: map it to `--fg-2` or `--hg-mark` under the skin.
4. One `BUTTON` renders in Arial (computed). Fix: `.skin-hangar button { font-family: inherit }`.
5. Viewer: `--pass`, `--fail`, `--warn`, `--skip`, `--cg` are left at the old values (`style.css:4-6`). They are status colours, so this may be deliberate; say so in the file.
6. Reel: palette, font, case and the 3-D accent changed (`reel.css`, `reel3d.js:12`). Not opened in a browser by me; see "Not checked".

## C3 Legibility and access: FAIL

### Contrast (computed, WCAG relative luminance; script `scratchpad/c.py`)

Body text pairs, all at least 4.5 unless marked.
- Light: text on panel 18.50, on bg 15.90, on panel-2 16.37; muted on panel 6.31, on bg 5.43, on panel-2 5.59, on panel-3 5.05; fg-2 on panel 9.60; on-accent on accent 18.50; coral mark on panel 5.34, on bg 4.59.
- Dark: text on panel 15.41, on bg 17.17; muted on panel 5.91, on bg 6.58, on panel-2 5.15; fg-2 on panel 9.12; on-accent on accent 17.17; coral on panel 7.57. Selected row muted text (opacity .75, skin.css:49, 82) on accent: 10.59 light, 8.36 dark.
- Reel: coral on bg 8.43; fg-3 on panel 5.91.

Misses (minor, each with fix):
1. Dark: muted #8d97a5 on panel-3 #2a313b is 4.44. Measured live on the #decision page, 13 text items (the 11 px tags "L3", "T3", "X3", "W2" and others, 4.44). Fix: use `--fg-2` (#b4bcc8, passes) for text on `--panel-3` in dark, or lighten `--fg-3` in dark to #98a2b0.
2. Light: muted #56616d on `--wall-2` #c5c9ce is 3.79. This pair occurs only if muted text sits on the bottom of the body gradient (hangar-skin.css:33, skin.css:24). I did not find a live case. Fix: keep muted text off the gradient end, or use `--fg-2` there.
3. Viewer light: `--skip` #6b7280 on `--skip-bg` #e8eaee is 4.01, and on panel-2 4.28 (`style.css:5`). The skip badge sits on the new panel colours. Fix: set `--skip: #5b6474` in skin.css light.
4. Viewer light: coral #c8321f as text on `--accent-soft` #e4e6e9 is 4.27 (used for `--moved`). Fix: darken `--moved` to #b02a18 in light.
5. Reel: `--unlit` #6B717B on #0b0d10 is 3.96 (`reel.css`, value unchanged by this work; pre-existing).
Status badge pairs on their own badge colours pass: light 4.72 to 4.91 (pass, fail, warn), dark 6.27 to 7.30.
A live scan flagged "Inside & wiring", "Structure", "Exploded", "Hover" at 2.16 in the light Explorer. The screenshot (`f1440.png`) shows them readable; the scan stopped at a transparent background, so I treat it as a tool artefact, not a finding.

### Keyboard focus
Viewer: Tab to a button shows a solid 2 px coral outline (computed `solid 2px rgb(255,138,107)`, skin.css:27-28). Coral on dark panel passes. Explorer: `--focus-ring` is set to a 2 px coral ring (hangar-skin.css:21, 30). I did not tab through the Explorer; see "Not checked".

### Overlap and clipping
- 1280x620: viewer no horizontal overflow (1280 / 1280). Explorer no overflow on any of five pages.
- 1440x900: Explorer no overflow; framed Explorer (`f1440.png`) shows no overlap.
- **Major, 390x844 viewer:** `document.scrollWidth` is 424 against 390 with the skin and 390 against 390 with `skin.css` blocked (test with route abort). The offender is `#modes` (the mode tabs): the last tab "Ledger" is cut off at the right edge in `v390.png`, and the page scrolls sideways by 34 px. Cause: `skin.css:39` sets `#modes.seg { overflow: visible; … padding: 3px; gap: 2px }` and `:40` raises button padding to 14 px. Fix: at max-width 480 px set `#modes.seg { max-width:100%; overflow-x:auto }` and button padding 0 10px, or let the row wrap.
- 390x844 framed Explorer: no overflow, nothing overlapping (`f390.png`).

## C4 No regression without the skin: PASS

- Explorer: the head script (`app.html:3`) adds the class only when the query has `skin=hangar`; otherwise it runs the old lines (saved `k09l.theme`, default dark). Measured without the query: `.ds-brand`, `#theme`, side nav and fonts are the old ones (IBM Plex, Newsreader present), app bar visible at 1440 and 390. `hangar-skin.css` rules are all under `:root.skin-hangar` / `.skin-hangar`, except the `@import` of the font at line 5, which loads the Manrope file for every visitor even without the skin (minor: one extra request, no visual change). `site.js`: theme restore skipped only when the class is present; message listener registered only then.
- Viewer without the skin: with `skin.css` blocked the page is the old layout (390 px overflow gone, tested). Note that `index.html` also adds a font stylesheet from jsDelivr that is not removed with skin.css (minor, no visual change).
- `frame.js`: the address is `skinned(t.frame, …)` where `t` comes from `framed()`, which still only returns entries of `TOOLS` (`frame.js` diff; test `test_framed_pages_come_only_from_the_tool_list` passed). `skinned` only appends a query before the fragment; test added covers three cases and passed.
- Listener (`site.js` diff): `t !== 'light' && t !== 'dark'` returns; only those two strings reach `setAttribute`. Minor: it does not check `e.origin`, so any page that embeds the Explorer can flip its theme. Harmless (display only), but a one-line `e.source === parent` check removes it.

## C5 Tests and rules: PASS

See Validators. No protected hangar folder is touched. Two new tests exist in `tests/test_tools_js.py` and passed. Minor: untracked `viewer/mockups/` is not in the brief; confirm it is not to be committed with this change.

## Findings list

| # | Severity | Finding | Fix |
|---|---|---|---|
| 1 | Major | Viewer mode tabs overflow at 390 px; "Ledger" tab clipped, page scrolls sideways (skin.css:39-40, `v390.png`) | Scroll or wrap the tab row at narrow width |
| 2 | Minor | Explorer: uppercase labels remain (`explorer.css:81,90,383`, `site.css` several) | Add the rule listed under C2.1 |
| 3 | Minor | Explorer: segmented buttons and "Fasteners", "Fit" stay square; violet "MODELLED"; one Arial button | C2.2 to C2.4 |
| 4 | Minor | Contrast: dark muted on panel-3 4.44; viewer skip badge 4.01 to 4.28; light coral on accent-soft 4.27; light muted on wall 3.79 | C3 fixes 1 to 4 |
| 5 | Minor | At 390 px the Explorer brand and theme button are hidden as well as on wide screens; standalone `?skin=hangar` has no theme control | Show `#theme` at 768 px and below, or state that the skin is for framed use only |
| 6 | Minor | Message listener has no origin or source check | `e.source === parent` |
| 7 | Minor | `@import` of Manrope in `hangar-skin.css:5` loads for all visitors | Load it from `app.html` only when the skin class is set, or accept the extra request |

## Process

Fresh reviewer; no agent log was supplied in the brief and I did not read `plans/agent-log.jsonl` (that file is not part of this repo's mapping in LOCAL.md). Process miss check under the standard: not assessed. Role rule wrote output "under reviews/"; LOCAL.md maps that to `docs/audits/`, which is where this file is.

## Non-blocking suggestions (simpler or removable)

- Remove the two lines in `hangar-skin.css` that set `--font-head` and `--font-display` separately if they are the same face as `--font-sans`; one token list is enough.
- `skin.css:107-108` (`#mode-hint`, `#tools-menu`) sit after the media rules; move them up so each rule has one home.
- The reel could drop the repeated `.chip, .nav button` rules (`reel.css` last block) by merging with the first selector list.
- Remove `viewer/mockups/` from the working tree if it is scratch.

## Not checked

- The reel in a browser (only the diff and token contrast; the T-229 skin captures were not opened).
- Viewer text and number identity with and without skin.css (CSS read only: no content rules, but not diffed in a browser); the Build, Budget and Analysis modes at 1440, 1280 and 390.
- Tab order and focus rings inside the Explorer; the Explorer's narrow-screen menu opened (only its button and the closed state).
- Per-element contrast over the whole viewer; my live scan covered the Explorer only and used a simple background walk.
- The other 86 deselected tests, light mode of the dark-only reel, real GPU rendering, and the public site (it does not have the skin yet; all Explorer tests used the local route).
- Print styles, browsers other than Edge, and whether jsDelivr is reachable on the team network (the font falls back to Segoe UI if not).

## Fixes applied (conductor, 2026-12-16, after this review)
- Major, viewer at 390 px: the mode tabs now scroll inside their pill (`skin.css`, last rule). Re-measured: page width 390 of 390, and 1280 of 1280.
- Explorer: labels in sentence case, segmented controls and buttons rounded, buttons inherit the face, dark muted text lightened to #98a2b0 (`hangar-skin.css`, "review T-231" block).
- Viewer light: `--skip` #5b6474 and `--moved` #b02a18.
- Message listener accepts only the parent window (`site.js`).
- Not changed: the violet "MODELLED" tag (it is a status colour, part of the data's meaning); light muted text on the gradient end (no live case found); the Explorer brand and theme button stay hidden when framed at 390 px (the hangar header carries both); the font link in `index.html` stays when `skin.css` is removed.
- Viewer tests after the fixes: 32 passed. These fixes were not reviewed again.
