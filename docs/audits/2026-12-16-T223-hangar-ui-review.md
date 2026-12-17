# T-223 review: dbf-hangar std/dillon-ui, commits 657bfb5..2e799a0

Reviewer: fresh reviewer (Sonnet 5.5), 2026-12-16. Repo `C:\Users\dillo\Downloads\Berkeley\Fall\Capstone\dbf-hangar`, read-only.
Scope: the five commits named in the brief (c150400, 0f136f8, 2591bcd, f5a4899, 2e799a0). The branch moved to 99098d2 while this review ran (two later commits: b448c12 "Explorer sections open inside the hangar; two-column tool dock", 99098d2 tests; they add frame.html/frame.js and edit tools.js, home.css, home.js, film.css). Line numbers below are from the 2e799a0 content; the preview server served the newer tree for the behaviour runs (noted per finding). `app.js` is identical in 2e799a0 and HEAD (`git diff --stat 2e799a0..HEAD` lists no app.js).
Validators: the project has no validator for these pages. I ran none of `ledger_audit.py` / `run_all.py` (not applicable to viewer/ code); I did not run `tests/test_tools_js.py` either. Checks below are by reading the diff, `curl`/headless Edge runs (scripts and screenshots in `C:\Users\dillo\AppData\Local\Temp\claude\s\138491285484\scratchpad\review223\`), and a contrast computation.

## Criteria

| Id | Criterion | Result | Evidence |
|---|---|---|---|
| C1 | Correctness | FAIL | F1, F2, F3, F4, F10 |
| C2 | Truthfulness of what is shown | FAIL | F5, F6, F7, F8 |
| C3 | Web Interface Guidelines (new files) | FAIL (minor items) | F11 |
| C4 | Design craft | FAIL | F3, F4, F9, F12 |
| C5 | Repo rules | PASS | section "C5 detail" |
| C6 | Regressions to Tristan's viewer | FAIL (one) | F1; the rest PASS, section "C6 detail" |

## Findings

**F1 (major, C1/C6) `viewer/app.js:158`, `viewer/index.html:39`: Tools menu entries "Build stages" and "Budget" do nothing when chosen inside the viewer.** Their hrefs are `index.html#m=build&d=...`; on `index.html` that is a hash-only navigation and `app.js` has no `hashchange` listener (`grep hashchange viewer/app.js` returns nothing; mode is read once at `app.js:285-290`). Observed: clicking `tool-build` left the URL at `#m=build...` while `document.body.dataset.mode` stayed `designs`; same for `tool-bom`; the menu also stays open (`details.open` true). A reload then shows the right mode. Correction: in the Tools menu, for same-page entries call `setMode(id)` (and close the details) instead of an anchor, or add a `hashchange` handler that re-runs the mode/design read.

**F2 (major, C1) `viewer/limits.js:237`, `viewer/film.css:57` (`.chart li { display: grid }`): the three filters on limits.html have no visible effect.** `li.hidden = true` is overridden by the author rule `display: grid`. Screenshot `limits-open.png` with "Not yet checked" active still lists all rows (PASS rows included, first row +0.3 % ... +17.4 % and beyond); my counter that read the `hidden` property reported 7 and 15 and so hid the defect. Correction: add `.chart li[hidden] { display: none }` (or toggle a class), and test with `getBoundingClientRect`/visibility, not the property.

**F3 (major, C1/C4) `viewer/home.css:30` (`.ok { display: inline-flex }`) with `viewer/home.html:77` (`<a id="claims" hidden>`): an empty green-dot pill shows on designs with no claims.** On `home.html#d=c172-rc` the script keeps `hidden` (`home.js:189`, no claims) but the `display` rule defeats it; screenshot `home-c172b.png` shows a dark pill with a green dot and no text at top right. Correction: `.ok[hidden] { display: none }`.

**F4 (major, C4) `viewer/home.css:34-35`: long design names overlap the lede and the dock.** `h1` is absolutely placed, and `.lede` and `.dock` sit at fixed offsets computed for a one-line title. `home.html#d=c172-rc` ("Cessna 172 Skyhawk") wraps to two lines; the second line covers the lede "1:10 RC scale model" and runs into the dock (screenshot `home-c172b.png`). Correction: put h1, lede and dock in one flow container, or clamp the title to one line with ellipsis and set the full name in `title`.

**F5 (major, C2) `viewer/home.js:188-189`, `viewer/home.html:77`: "0 of 88 claims failing" with a green dot overstates the data.** `concept-a-reborn.claims.json` has 73 PASS, 10 STALE and 5 PROPOSED (field `computed_status`; `status` is null on all 88). The chip counts FAIL only and shows green, while `limits.js:222` on the next page says "15 not yet checked". Correction: derive the chip from the same counts (for example "0 failing, 15 not current") and use a neutral colour when any claim is not PASS.

**F6 (major, C2) `viewer/home.js:183-184, 190-191`, `viewer/tools.js:36-41`: stale values appear as current facts on the home page.** `tightest()` does not read `computed_status`. The "Closest to the limit" cards show 17.95 m/s ("1.3 x clean stall speed", claim at the 1.47 kg reference mass, STALE) and 203.4 s cruise time (STALE) without a marker; "1,979 g predicted take-off" comes from `CL-A-MASS-PRED`, whose `computed_status` is STALE. Correction: skip or flag claims whose `computed_status` is not PASS (limits.js already tags them "inputs changed"; reuse that).

**F7 (major, C2) `viewer/home.js:187`: "$0 one build, cap $2,000" for Cessna 172.** `c172-rc.bom.json` has `total_usd: 0.0`, `unpriced` with 17 ids, `verified_count: 0`. A zero total with 17 unpriced lines is "not priced", not "$0". Correction: show the cell only when `unpriced` is empty, otherwise "not priced".

**F8 (minor, C2) hard-coded facts and labels.**
- `viewer/home.js:187`: the label "one build" is fixed text; the data fields are `total_usd`, `mvp_usd`, `attempts: 2`, `reusable_usd`, `consumable_usd` and I could not find a field that says total_usd is one attempt (`reusable + consumable = 1408.3 = total_usd` is consistent with one attempt, by my arithmetic). Also 11 unverified lines (`unverified_count`) are not mentioned. Cite the field or reword to "budget total".
- `viewer/home.js:110`: `LEDE` fixed string "Takes off on its fins. Flies on its wing." keyed on `morphology.vtol_method === 'tailsitter'`.
- `viewer/tools.js:9-12`: hints "15 renders", "10 stages", "13 slides" are literals. They match today (pictures list 15; film list 10 stages; `viewer/reel/index.html` has 13 `<section>`) but will drift. Count from the lists.
- `viewer/tools.js:11`: hint "Take-off, cruise, landing"; `film/concept-a.json` flight note says "Phase timing is illustrative." The hint does not say it is an illustration.
- `viewer/limits.js:222`: "not yet checked" covers STALE (inputs changed) as well as PROPOSED; the row tags say "inputs changed". Use one vocabulary.
- `viewer/film/concept-a.json` build `seconds` 1026.2 against the stage sum 1020.0 (checked with python); the track widths use the larger figure (`film.js:24`), so the segment widths are 0.6 % off. Cosmetic.
- `viewer/home.js:185-186`: "modelled parts 1,714 g" (`mass.mass_g`) and "139 parts" (`parts.parts.length`, which includes every type) read correctly against the files; no finding, listed because I checked them.

**F9 (minor, C4) `viewer/film.css:34-35`: pictures grid leaves a hole.** The first group has 6 pictures: a 2x2 lead plus 3 small plus 2 small gives an empty 2-cell slot right of the third row (screenshot `pictures-d-dark.png`). Correction: make the lead span 2 columns and 2 rows only when the count fills the grid, or use a masonry-free 3-up layout.

**F10 (minor, C1) design fallbacks hide the mismatch.** `film.js:15` and `pictures.js:12` map any unknown `?d=` (including `c172-rc`) to Concept A's film and pictures with no note; `home.js:162` and `limits.js:214` silently fall back from an unknown `#d=zzz` to the default design (observed: `home.html#d=zzz` shows Concept A). `limits.html#d=c172-rc` shows an empty card, the filters and the key above the line "Cessna 172 Skyhawk records no claims." (`limits.js:219`, screenshot `limits_dc172-rc-d-light.png`) and does not set `data-ready`. Also `limits.js:216` and `film.js:16`/`pictures.js:13` build `home.html#d=` + id without `encodeURIComponent` (ids today are safe). Correction: say "no film for this design" / "unknown design" in the page, and hide the filter row when there are no claims.

**F11 (minor, C3) file:line, terse.**
- All new HTML: no `<meta name="theme-color">`.
- `pictures.html:26-28`: no `<h1>` (h2 groups only, `pictures.js:26`); heading order broken.
- `home.css:64` (`.ok span {display:none}` on narrow) removes the only text of `#claims`; link has no `aria-label` (name is empty at 390 px; width measured 36 px).
- `home.html:69`, `home.js:135-137`: 3-D stage has no keyboard or visible orbit alternative; auto-rotate has no pause control (stops only on pointerdown; only reduced-motion disables it).
- `film.html:31`: `<video>` has no `<track>`/transcript; the captions are baked into the picture.
- `home.html:73-76`, `film.html:21-24`, `limits.html:259-262`, `pictures.html:18-21`: `<details>` menus do not close on Escape or outside click; no `aria-haspopup`.
- `limits.js:228,232`: 88 row links share one destination (`index.html#m=designs&d=...`) and none goes to the claim; distinguishing text is only in `title`.
- Hard-coded `' %'` and `' m/s'` use normal spaces (`home.js:124`, `limits.js:232`): "+0.3 %" can wrap; use `&nbsp;`.
- `home.js:106`, `limits.js:203`: `toLocaleString('en-US')` fixed locale.
- Headings/buttons "Under 5 %", "Not yet checked", "Closest to the limit" are sentence case (guideline asks Title Case; the existing viewer is sentence case, so low value).
- `home.css:38`, `film.css` lists with `overflow-y: auto` lack `overscroll-behavior: contain`; buttons lack `touch-action: manipulation`.
- No loading text on any page before data arrives (empty page until fetch ends).
- Pass on: icon buttons named (`aria-label`), decorative SVG `aria-hidden`, `:focus-visible` outline (`home.css:12`), `img` width/height and lazy, preconnect (`home.html:57`), reduced-motion (`home.css:70`), no `transition: all`, tabular-nums.

**F12 (minor, C4) design observations from screenshots.**
- Limits chart (`film.css:57-67`): the 0-50 % scale makes the thin rows, which the page is about, 2-10 px marks (screenshot `limits-d-light.png`); all 88 rows are drawn the same height, and the empty middle of each row wastes the width. A larger scale for the thin set, or a dot plot of the 15 closest, would show the point.
- Contrast computed from the `home.css` tokens (WCAG formula): light `--ink-3` on `--wall-2` 3.79 (FAIL); `--ink-3` on `--wall-1` 5.43, on `--chip` 6.31; `--mark` on `--wall-1` 4.59, on `--chip` 5.34; `--ink-2` on `--wall-2` 5.77 (all PASS). Dark: `--ink-3` on `--track` 4.44 (FAIL), on `--chip` 5.91, on `--wall-1` 6.58; `--mark` on `--chip` 7.57; `--ink-2` on `--track` 6.85. Where the failures occur: `--ink-3` text sits on `--wall-2` only if a `.spec` or `.lim` label is drawn over the lower gradient (`.spec` is at the top, where the gradient is `--wall-1`, so I found no rendered instance); `--ink-3` on `--track` is not used for text in the files read. Treat as latent, not as observed failures. `--mark` text only appears on `--chip`.
- Home page at 1440x900, light and dark: title, tools and the five cards read clearly; the build-film thumbnail contains unreadable baked-in text (screenshots `home-d-light.png`, `home-d-dark.png`), no worse than the source. At the earlier render of the dock (single column) the "Tools" group heading showed alone at the bottom with its two entries scrolled out; the two-column dock in b448c12 measured `scrollHeight == clientHeight` (292) and dock bottom 544 px against the cards at 731 px, so that is fixed at HEAD. I did not take a fresh 390 px screenshot at HEAD.
- Consistency: the four pages share header, chips and tokens, and the new pages use Manrope while the existing viewer (`style.css`) is a different system look; the "Tools" menu in the viewer (`index.html:39`) uses the viewer's own style. The jump between the two looks is visible (`index-menu.png` against `home-d-light.png`); no fault, a decision for Tristan/Dillon.
- Few words / pictures over text: met on home and pictures; limits is a text table with a thin bar (F12 first bullet).

## C5 detail (PASS)
- Commits and files: c150400 viewer only; 0f136f8 tests only; 2591bcd viewer only; f5a4899 viewer only; 2e799a0 tests only (`git show --name-only` per commit).
- Trailers: all five end with `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>` and `Co-authored-by: Tristan Hottier <185231225+TristanHottier@users.noreply.github.com>` (`git log --format='%h %s%n%b'`).
- `git diff --stat 657bfb5..HEAD -- plans ledger reviews PROGRESS.md designs core schema` is empty.
- Removed `data-testid` values (`build-stage`, `eye-`, `ghost-`, `tl-scrub`, `part-checks`) all reappear in added lines; none dropped (python scan of the diff). New testids are additions.

## C6 detail
- FAIL: F1 (Tools menu same-page links).
- PASS (read line by line): `app.js:132` (`role="button"`, Enter and Space, `e.target !== e.currentTarget` guard, `preventDefault`); `app.js:187` (`aria-selected`); `app.js:217` (tab initial `aria-selected`); `app.js:286` (default design: only the fallback branch changed; a `#d=` in the URL still wins; the first-visit change to `concept-a-reborn` is the stated intent and is hard-coded as `PREFERRED_DESIGN`, `tools.js:26`); `modes/bom.js:30`, `modes/build.js:15`, `modes/designs.js:61,68`, `ui/inspector.js:20-28`, `ui/timeline.js:21`, `ui/tree.js:25-45` (Enter and Space with `preventDefault` only when the row itself is the target; caret `aria-expanded` kept in step; eye/ghost labels; `.pid` ellipsis with `title`); `style.css:374-384` (`color-scheme` follows `[data-theme]`; not conflicting with lines 12-28). Observed in the browser: the viewer loads `concept-a-reborn` first, the Tools menu lists 13 entries at HEAD, and the design picker, theme and mode tabs still work (not exhaustively exercised).
- Note (minor): the app-name link to `home.html` (`index.html:19`) leaves the page with no unsaved-edit guard; `app.js` has no `beforeunload`, so this is the same as any other link out, but the previous page had no link out.
- One pre-existing 404 on `data/branches.json` is requested by `app.js:95` at 657bfb5 too (not caused by this work).

## What I could not verify
- Film and picture media: the clips and renders come from `davinciucberkeley-collab.github.io`; in the headless run the MP4 requests ended as failed requests (`REQFAIL` on `build...` and `a-h...` URLs) and the posters loaded. I did not confirm playback or the stage seek behaviour in a browser.
- Stage seek (`film.js:25`), the track fill (`film.js:36`) and flight-film switching were not exercised beyond the tab click showing "Build film" after "Flight film".
- Screenshots viewed: home (1440 light, 1440 dark, 390 light), limits (1440 light, 390 dark, c172), film (build 1440 light, c172 1440 dark), pictures (1440 dark, 390 light), the viewer with the Tools menu open, home for c172 at HEAD. The other combinations were generated (`*-d-*.png`, `*-m-*.png` in the scratchpad) but not opened; no horizontal overflow at 390 px or 1440 px was reported by `scrollWidth` on any of the ten URLs.
- The two commits after 2e799a0 (b448c12, 99098d2: `frame.html`, `frame.js`, two-column dock, tools.js edits) are out of scope and not reviewed; the Tools-menu data and dock observations were made on the working tree that includes them.
- `tests/test_tools_js.py` was not run.
- Keyboard-only walk of the viewer (Space/Enter on rows) was read in code, not driven.
- Process section from `plans/agent-log.jsonl`: not available in this repo (`DBF-Combined` has no `plans/agent-log.jsonl`; LOCAL.md maps it to the ledger and `docs/session-state.md`, which I did not open for this brief). No process miss is claimed.

## Non-blocking suggestions
- Simplify: `home.js`, `film.js`, `pictures.js`, `limits.js` each repeat the `el`, theme-toggle and tools-list code (about 8 lines each); one shared `chrome.js` would remove it. `tools.js` `shortTitle` plus `tightest` could drop the "one row per title" dedupe if stale rows are filtered (F6).
- Remove: `HERO` and `POSTER` maps in `home.js:109,111` have the same two keys with the same file; a design field is simpler.

## Fixes applied 2026-12-16 (conductor, hangar commit 22ac20f, local only)

Checked in a headless browser after the change (script output in the session; captures `redesign/qp/A/mechanism/out/T220_data/home/home3-a.png`, `home3-c172.png`, `pictures2.png`). Not re-reviewed by a fresh reviewer.

- F1 fixed: Tools menu entries that are viewer modes call `setMode` in place (clicking Budget gave `#m=bom`, BOM tab active).
- F2, F3 fixed: `[hidden] { display: none !important; }` in `home.css`; "Under 5 %" shows 7 rows, "To re-check or run" shows 15; no chip on the Cessna page.
- F4 fixed: title and lede flow in one block; names over 14 characters use a smaller size.
- F5, F6 fixed: the chip reads "0 of 88 claims failing, 15 to re-check" with an amber dot; fact cards carry "inputs changed, re-check" or "proposed, not run"; the predicted mass is labelled "to re-check" while its claim is not PASS.
- F7 fixed: the budget figure shows only when the total is above 0 and no line is unpriced; label "priced lines, cap $2,000".
- F8 part fixed: counts removed from tool hints; flight film hint says "Illustration of a flight"; one wording for unchecked claims. Open: the fixed lede text for tailsitters, the 0.6 % stage-width difference.
- F9 fixed: the last two pictures of a group go wide when the grid would leave a hole.
- F10 part fixed: home says when the asked design is missing; limits hides the filters and key when a design has no claims. Open: film and pictures pages still show Concept A for any design id.
- F11, F12 open except: claims chip has an aria-label; dock list has overscroll containment.
- The review's out-of-scope commits b448c12 and 99098d2 (framed Explorer pages, two-column dock) have not been reviewed.

