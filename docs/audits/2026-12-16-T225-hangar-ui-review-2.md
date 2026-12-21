# T-225 review: dbf-hangar std/dillon-ui, commits 2e799a0..22ac20f (b448c12, 99098d2, 22ac20f)

Reviewer: fresh reviewer (Sonnet 5.5), 2026-12-16. Repo `C:\Users\dillo\Downloads\Berkeley\Fall\Capstone\dbf-hangar`, read-only; no pytest run (a run was in progress). Line numbers are from HEAD (22ac20f).
Validators: none exist for viewer/ code; none run. Checks are by reading `git diff 2e799a0..HEAD` and by headless Edge runs against `http://localhost:8770/` (script `C:\Users\dillo\AppData\Local\Temp\claude\s\138491285484\scratchpad\review225\r.py`, screenshots in the same folder). The earlier review is `docs/audits/2026-12-16-T223-hangar-ui-review.md`.

## Criteria

| Id | Criterion | Result | Evidence |
|---|---|---|---|
| C1 | Fixes claimed for F1-F7, F9, F10 are present and work | PASS except F9 (partial) | F1 below; F9 is finding 1 |
| C2 | frame.html / frame.js only frames addresses from tools.js; usable at 1440 and 390; a way out | PASS (with notes) | findings 5, 6 |
| C3 | No new regressions from 22ac20f | FAIL (minor items only) | findings 2, 4, 7 |
| C4 | Wording plain and true to claims.json / bom.json | PASS with two wording notes | findings 3, 8 |
| C5 | Commit rules | PASS | section "C5 detail" |

## C1 detail: what I did and saw (design ids concept-a-reborn and c172-rc)

- F1: on `index.html`, opened Tools, clicked Budget: URL `#m=bom&d=concept-a-reborn`, `body.dataset.mode` = `bom`, menu closed. Clicked Build stages: mode `build`. Clicked Home: went to `home.html#d=concept-a-reborn`. Code: `viewer/app.js:158`. PASS.
- F2: `limits.html#d=concept-a-reborn`: clicked "Under 5 %": 7 rows with non-zero height; "To re-check or run": 15; "All": 88 (counted by `getBoundingClientRect().height > 0`, not by the property). Rule `viewer/home.css:7`. PASS.
- F3: `home.html#d=c172-rc`: `#claims` computed display `none`. PASS.
- F4: c172-rc title "Cessna 172 Skyhawk" has class `long`, h1 bottom 134 px, lede top 146 px, dock top 252 px: no overlap (`viewer/home.css:36-38`, `viewer/home.js:77`; screenshot `homec172.png`). PASS.
- F5: concept-a-reborn chip reads "0 of 88 claims failing, 15 to re-check", class `ok open` (amber dot), links to `limits.html#d=concept-a-reborn`. claims.json has 73 PASS, 10 STALE, 5 PROPOSED, so 15 matches (`viewer/home.js:96-98`). PASS.
- F6: cards for stall speed (17.95 m/s) and cruise time (203.4 s) carry the tag "inputs changed, re-check"; the other three cards carry no tag; predicted take-off reads "1,979 g predicted take-off, to re-check" (`viewer/home.js:25, 33-34, 93`). PASS.
- F7: c172-rc shows no budget cell (spec has only "627 g modelled parts", "53 parts"); concept-a-reborn shows "$1,408 priced lines, cap $2,000" (`viewer/home.js:96`). PASS.
- F9: partly. See finding 1.
- F10 (the part claimed): `home.html#d=zzz` shows "No design "zzz" here. Showing concept-a-reborn." (`viewer/home.js:71`); `limits.html#d=c172-rc` shows only "Limits" and "Cessna 172 Skyhawk records no claims.", filter bar display `none` (`viewer/limits.js:22`). PASS. Film and pictures fallbacks were declared open and are out of scope.

## Findings

**1 (minor, C1) `viewer/pictures.js:30`: the wide-tile fix leaves a hole in the second group.** The code widens the last two tiles only when `(rest - 4) % 4 === 2`. Group 1 (7 tiles) is filled. Group "Close up" has 8 tiles (rest 7, remainder 3), so the last row has three tiles and one empty cell at the right (screenshot `pics.png`, bottom right). The F9 fix "last two pictures of a group go wide when the grid would leave a hole" holds for one remainder of four. Correction: handle remainder 3 (make the last tile `wide`, giving 1+1+2) and remainder 1 (make the last tile span all four).

**2 (minor, C3) `viewer/home.css:64` (the `min-width: 721px` dock rule), seen on c172-rc at 1440x900:** in the two-column dock the "Watch" heading sits alone at the bottom of column 1 and its only entry "Team reel" starts column 2 with no heading (screenshot `homec172.png`). `break-after: avoid` on `.grp` did not hold. concept-a-reborn does not show this (dock scrollHeight = clientHeight = 292, bottom 544 px, cards top 732 px). Correction: wrap each group (heading and its links) in one element with `break-inside: avoid`.

**3 (minor, C4) `viewer/tools.js:19`: the hint "Why this design, 43 concepts" still carries a count,** while the commit message and the "Fixes applied" section say tool hints carry no counts. I did not open a source for "43", so I cannot say whether it is true. Correction: drop the number or cite where it comes from.

**4 (minor, C3) `viewer/home.css:70` (narrow rule `.ok span { display: none }`), 390x844 dark, concept-a-reborn:** the claims chip shows only a yellow dot on the light pill (screenshot `d390_homeborn.png`). The aria-label is present (`home.js:98`) but sighted users get a colour with no words, and amber on the near-white pill is low contrast. Correction: keep a short text ("15 to re-check") or a count at 390 px.

**5 (minor, C2) `viewer/frame.js:7, 10` and `viewer/frame.html:28`:** what I checked and what remains.
- Safe: with `frame.html#https://evil.example/`, `#sims?x=1`, `#javascript:alert(1)`, empty hash, and `frame.html?src=https://evil.example#aircraft`, the iframe `src` and the `#pop` href were always one of the four addresses written in tools.js (`...redesign/site/#sims|#proof|#decision|#aircraft`). `framed()` only compares the hash with `t.href` of entries that have `frame` (`frame.js:7`). A `hashchange` to `#decision` updated both. PASS.
- An unknown hash silently shows Simulations, with no note (`frame.js:7`).
- `frame.js:10` hard-codes the design `concept-a-reborn` for the Tools list; harmless today since every framed entry is `only: A`.
- The iframe has no `sandbox` attribute (`frame.html:28`); it frames the team's own GitHub Pages site and `referrerpolicy="no-referrer"` is set. A `sandbox="allow-scripts allow-same-origin allow-popups"` would be tighter; judgment, not a criterion failure.

**6 (minor, C2) no message when the framed page fails.** With requests to `davinciucberkeley-collab.github.io` aborted, the panel shows the browser's blank placeholder (screenshot `frameblocked.png`). The way out exists: "Open in its own tab" stays visible and linked, Tools and Home stay in the header. No fallback text such as "This page did not load. Open it in its own tab." I could not test a real X-Frame-Options refusal (see below). Layout: at 1440x900 header 68 px, iframe 820 px tall, `scrollHeight` = `innerHeight` = 900, no page scrollbar; at 390x844 header wraps to 97 px, iframe 735 px, page height 844, `scrollWidth` 390; no overlap (screenshots `frame1440.png`, `frame390.png`). The framed Explorer has its own header and theme button under the hangar header, so two theme buttons show (visual only). The Tools menu at 390 opens over the iframe and lists all 13 entries with Explorer marked current (`frame390menu.png`).

**7 (minor, C3) `viewer/app.js:158`: the in-place mode switch swallows modified clicks.** The `onclick` always calls `preventDefault`, so Ctrl/Cmd-click or middle-click on Build stages or Budget no longer opens a new tab as the plain link did. I read this from the code; I did not exercise a Ctrl-click. Correction: return early when `e.metaKey || e.ctrlKey || e.shiftKey || e.button`.

**8 (minor, C4) wording.**
- `viewer/home.js:98` counts every claim whose status is not PASS or FAIL as "to re-check": 10 STALE (inputs changed) plus 5 PROPOSED (never run). "To re-check" is true for the first group only; the limits page says "to re-check or run" (`limits.js:25`) and the card tag says "proposed, not run". Use one phrase on the chip, for example "15 not current".
- "priced lines, cap $2,000" with $1,408: bom.json has `total_usd` 1408.3, `unpriced` [], `cap_usd` 2000, so the words are true to the file. The file also has `unverified_count` 11 of 57 lines; the cell does not say so. `DBF-Combined/CLAUDE.md` states a different BOM ($1,982.94 of $2,000; one aircraft $1,634.47); I did not open `bom_a.py` or the other source, so I do not know which is current. Not a defect of this commit, but the home page's $1,408 and the project's own figure disagree on screen.
- "inputs changed, re-check" for STALE, "proposed, not run" for PROPOSED, "to re-check" on predicted take-off (STALE in claims.json): true to the data.

## C5 detail (PASS)
- b448c12: files are `viewer/` only (film.css, frame.html, frame.js, home.css, home.js, tools.js). 99098d2: `tests/test_tools_js.py` only. 22ac20f: `viewer/` only (`git show --stat` per commit).
- All three messages end with `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>` and `Co-authored-by: Tristan Hottier <185231225+TristanHottier@users.noreply.github.com>` (`git log --format=%B 2e799a0..HEAD`).
- Existing test ids: the removed lines that carry one are re-added in the same diff (`home-name` moved into `.title` in `home.html`; `tool-` + id in `app.js:158`; `home-film` in `home.js`). New ids only: `frame`, `frame-pop`, `frame-tools`. None changed or dropped.

## What I could not verify
- A real refusal of framing (X-Frame-Options / CSP frame-ancestors) by the Pages site: in the run the framed Explorer loaded and rendered (it is not refused today), and the failure case was simulated by aborting requests.
- Whether "43 concepts" or the $1,408 total is the current figure.
- Playback or seek on film pages, and the film and pictures fallback for c172-rc (declared open).
- `tests/test_tools_js.py` (not run). I read the new test: it asserts `#sims` resolves to `sims` and that an unknown or empty hash resolves to the first framed entry, which matches what I saw in the browser.
- Ctrl-click behaviour (finding 7) and the dark-theme appearance of the c172-rc home page and frame page were not screenshotted; dark 390 px was checked only for home (concept-a-reborn), with no horizontal overflow on home, home c172-rc, limits, pictures (`scrollWidth` 390).

## Non-blocking suggestions
- Simpler: findings 1 and 2 would both go away if the grid used `grid-auto-flow: dense` with fixed spans per tile count, and if the dock groups were wrapped; no new logic needed.
- Remove: `loading="lazy"` was dropped from the home film poster in 22ac20f (`home.js:106`); fine for an above-the-fold card on wide screens, but at 390 px it is below the fold and now loads eagerly. Restore it only in the narrow layout if that matters.
- Process section: `plans/agent-log.jsonl` is not in this repo; no process miss claimed.

## Fixes applied 2026-12-16 (conductor, hangar commit after 22ac20f, local only)

Fixed and seen in headless captures (`redesign/qp/A/mechanism/out/T220_data/home/sheet3.png`, `pictures-light.png`): pictures grid hole, dock group split across columns, "43 concepts" hint removed, claims chip text at 390 px, Ctrl-click on Tools mode entries (read from code, not exercised), wording "not confirmed" for stale and proposed claims together. A class-name clash introduced by the dock fix (`.g` is the gauge) collapsed the dock in the first capture and was corrected before the commit. Open: no message when a framed page fails to load. Not re-reviewed.

