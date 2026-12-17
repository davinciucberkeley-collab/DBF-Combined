# dbf-hangar viewer UI code audit (reviewer, read-only, 2026-12-16)

Scope: `dbf-hangar/viewer/` on branch std/dillon-ui, working tree: index.html (79 lines), style.css (373), app.js (308), lib.js (85), ui/*.js (6 files), modes/*.js (8 files). Not touched: reel/, data/, docs/, mockups/, vp/ (out of scope, so canvas picking, orbit and drag gestures are not judged). Nothing was edited, run or served.

Rule sets: (1) Web Interface Guidelines, `~/.claude/skills/web-design-guidelines/references/command.md`, read in full, no network rules. (2) `impeccable detect viewer` (v4.6.0), run once from dbf-hangar. Benchmark gaps are cited as `#n` from `knowledge/hangar-ui-benchmark-2026-12-16.md` and not repeated. Line numbers are the working tree; the benchmark's style.css line numbers are from the committed file and are about +15 to +18 lower after UI pass 1.

## Summary

| Severity | Count |
|---|---|
| Critical | 2 |
| Major | 12 |
| Minor | 38 |
| Total new findings | 52 |

Critical = a core action cannot be done by keyboard. Major = unlabeled control, wrong semantics, or broken layout/theming. Minor = polish, copy, perf.
"Introduced" = caused by the uncommitted UI pass 1 diff in style.css (47 insertions, 32 deletions). "Fixed" = closed by it. Unmarked = exists on the committed file and the diff does not touch it.

## Validator output (rule set 2)

Command: `impeccable detect viewer` (launcher ran; no sh needed).

```
28 files scanned with regex matching only (.css, .js).
Rules that need a parsed page (tiny-text, low-contrast and other element rules) did not run on them; findings are an undercount, not a clean bill of health.
viewer\style.css
  line 110: [side-tab] border-left: 4px solid var(--skip)
  line 343: [side-tab] border-left: 2px solid var(--border)
2 anti-patterns found.
```

Limit: the page-level rules did not run (no server allowed). Contrast below was computed by hand with the WCAG formula, not by the tool. Both hits are pre-existing; line 110 is benchmark #14, line 343 is IM2 below.

## UI pass 1 effect on the benchmark's 23 gaps (style.css diff read)

- Fixed: #3 (Inter dropped from `--sans`, style.css:12), #5 (`--on-accent` per theme, style.css:5/17/25/32 and every `color: var(--on-accent)`), #6 (orange now `--moved`, style.css:5), #16 (`:is(a, summary, [tabindex], ...):focus-visible`, style.css:364), #22 (reduced-motion and forced-colors, style.css:372-373). Contrast recomputed here: muted on panel-2 5.23, muted on viewport 5.04, accent on accent-soft 4.67, pass on pass-bg 4.72, warn on warn-bg 4.91, white on light accent 5.47, dark `--on-accent` on #5b9dff 6.88; all pass 4.5.
- Part fixed: #2 (11.5/12.5 merged to 12, 10.5 to 11; still 10, 11, 12, 13, 14, 15: style.css:322, 38, 129, 37), #10 (tabular-nums only, style.css:363), #11 (`--control-h` on `.view-bar button` and `.row-main`, style.css:367, 370), #12 (soft fill plus 2px bar, style.css:220; glyphs remain), #17 (hover added to view-bar/group-by/ab, style.css:368; accent outline still shared by `.result:hover`, `.active`, style.css:115, 242, 305, 306), #21 (view-bar buttons 24px; tree caret/eye/ghost still 20 x 22, style.css:369).
- Untouched: #1 (token block still written 3 times, style.css:1-34, now with 2 more tokens in each), #4, #7, #8, #9, #13, #14, #15, #18, #19, #20 (duplicates still present: `#theme-toggle` 78/280, `.row` 144/185, `.hint` 184/343, `#apply-bar` 254/293, `.vp-legend2` 265/295), #23.

## Findings by rule category

Format: ID, severity, `file:line` quote. Rule. Fix.

### Accessibility

- A1 CRITICAL `ui/tree.js:31` `const main = h('div', { class: 'row-main', tabindex: 0, onclick: (e) => {...}, ondblclick: ...` has no keydown. Rule: interactive elements need keyboard handlers; focusable div with click. Focus lands on the row but Enter/Space do nothing, so the part tree cannot select by keyboard. Fix: add `onkeydown` (Enter or Space calls the same selection code; Enter with Shift for fit), or make the label a `<button>`.
- A2 CRITICAL `ui/inspector.js:20` `h('li', { class: 'pc', tabindex: 0, 'data-for': r.check_id, title: r.check_id, onclick: () => {` no key handler. Rule: same. Check rows in the inspector cannot jump to the scorecard row by keyboard. Fix: add `onkeydown` for Enter/Space, `role: 'button'`.
- A3 MAJOR `app.js:131` `h('li', { class: 'design-item', tabindex: 0, ..., onclick: () => choose(d.id), onkeydown: (e) => { if (e.key === 'Enter') choose(d.id); } }`. Same Enter-only pattern at `modes/designs.js:61`, `modes/bom.js:30`, `modes/build.js:15`. Rule: `<button>` for actions, not `li`/`tr` with onClick; keyboard handlers (Space is the button key). Fix: add `e.key === ' '` (with preventDefault) and `role: 'button'` (designs.js:60 already has it), or use real buttons.
- A4 MAJOR `modes/designs.js:68` `h('span', { class: 'chip', onclick: has ? (ev) => {...} : null }, p.label)`. Rule: `<span>` with click handler; gesture without keyboard alternative. No tabindex, no role. Fix: render as `<button type="button" class="chip">`.
- A5 MAJOR `index.html:57` `<select id="sel-a"></select>` and `:58` `<select id="sel-b">`. Rule: form controls need label or aria-label. The visible "A"/"B" is a `<span class="slot">`, not a label. Fix: `aria-label="Design in slot A"` / `"... slot B"`.
- A6 MAJOR `modes/edit.js:127` `const px = pos.map((v) => input(v, { class: 'cell xs' }))` (x/y/z position cells), `:134` mass `input(c.mass_g, { class: 'cell sm' })`, `:150` rated load, `:226` `h('input', { type: 'checkbox', checked: ... })`, and `:116`/`:117`/`:120` use `field()` correctly. Rule: form controls need label or aria-label. Table cells rely on the column header only. Fix: pass `'aria-label': \`${c.id} position x\``, etc.; the checkbox `'aria-label': 'Run ' + r.part`.
- A7 MAJOR `ui/timeline.js:21` `h('input', { type: 'range', 'data-testid': 'tl-scrub', min: 0, max: 0, value: 0, ...})` has no label (the explode, section and build sliders do: app.js:224, 251, build.js:12). Rule: form controls need aria-label. Fix: `'aria-label': 'Mechanism step'`.
- A8 MAJOR `ui/tree.js:27` eye `h('button', { class: 'eye', ..., title: 'Hide or show', ... }, '◉')` and `:29` ghost `... title: 'Ghost or solid' ..., '\u25cc')`; caret `:25` has `aria-label: 'Expand or collapse'` but no `aria-expanded`. Rule: icon-only buttons need aria-label; decorative icons `aria-hidden`; state exposed. `title` alone is not a reliable name and the glyph is read aloud. Fix: `aria-label`, `aria-pressed` (eye/ghost), `aria-expanded` (caret), glyph in `<span aria-hidden="true">`. Glyph look itself is #12.
- A9 MAJOR `app.js:215` `h('button', { 'data-mode': m, role: 'tab', onclick: ... })` inside `index.html:36` `<nav id="modes" class="seg" role="tablist">`; `app.js:185` toggles only the `.active` class. Rule: semantic HTML before ARIA; ARIA tabs need `aria-selected`, `tabpanel`, arrow keys. Tabs without `aria-selected` announce no current tab; `role=tablist` replaces the nav landmark. Fix: drop the tab roles and use `aria-current="page"` on the active button, or implement the full tabs pattern. `edit.js:159` (`h('div', { class: 'seg tabs' }` buttons) has no roles and no state at all.
- A10 minor `index.html:21` `aria-haspopup="listbox"` but `:22` `<aside id="sidebar" class="popover">` holds a filter, selects and `<ul>` of `li` buttons (app.js:131), not a listbox. Rule: use semantic HTML before ARIA. Fix: `aria-haspopup="dialog"` or omit. `app.js:144` also closes the popover on choose without returning focus to the button (the Escape path does, app.js:260).
- A11 minor `index.html:17-19` `<div id="app"><header id="topbar"><h1 class="appname">` has no skip link. Rule: include skip link for main content. Fix: `<a class="skip" href="#stage">Skip to content</a>` visible on focus; add `tabindex="-1"` to `#stage`.
- A12 minor `ui/applybar.js:19` `count.textContent = \`${n} part${n === 1 ? '' : 's'} moved, not saved\`` updates a bar that appears and disappears with no live region (`#jobs` and toasts do have one: edit.js:373, 16). Rule: async updates need aria-live=polite. Fix: `role="status"` on `#apply-bar` (index.html:47).
- A13 minor `app.js:156` `btn.replaceChildren(d ? (d.name || d.id) : 'Pick a design', ' ▾')` and `modes/edit.js:309` `'Download ▾'`. Rule: decorative icons aria-hidden. Fix: wrap the caret in `<span aria-hidden="true">`.

### Focus states

- F1 minor `style.css:48` `input:focus, select:focus, button:focus-visible { outline: ... }`. Rule: use `:focus-visible` over `:focus`. Fix: `input:focus-visible, select:focus-visible`. Textareas (`style.css:186`, `:191`) rely on the browser default ring, which is acceptable but inconsistent.
- F2 minor INTRODUCED `style.css:364` `:is(a, summary, [tabindex], [role="tab"], [role="treeitem"]):focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; border-radius: var(--radius-sm); }`. The `border-radius` overrides the element's own radius on focus (`.design-item` 8px at :52, `.result` 6px at :110 become 4px), so corners jump when focus arrives; `[role="treeitem"]` matches nothing (`ui/tree.js:22` sets no role). Rule: focus must be visible without altering the element. Fix: delete the `border-radius` declaration and the dead `[role="treeitem"]`.
- Fixed by pass 1: tabindex rows now have an explicit ring (#16). Focus and hover/active still share one outline (#17).

### Forms

- FM1 minor `modes/edit.js:71` `h('input', { type: 'text', value: ..., placeholder: 'C:\\Users\\you\\...' })`; same at `:57`, `:72-73`, `:164`, `:205-206`, `:294`, `modes/move-apply.js:29`, and the search boxes `index.html:28`, `ui/tree.js:62`. Rule: inputs need `name` and `autocomplete`; `autocomplete="off"` on non-auth fields; spellcheck off for paths, ids, codes. None are set (grep of the viewer finds no `autocomplete` or `spellcheck`). Fix: central helper in `input()` (edit.js:89) adding `autocomplete: 'off', spellcheck: 'false', name`.
- FM2 minor `index.html:28` `placeholder="Filter by name, id, tag"`, `ui/tree.js:62` `placeholder: 'Filter parts'`, `edit.js:164` `'One line: why this change'`, `move-apply.js:29` `'One line: why this move'`. Rule: placeholders end with `…` and show an example pattern. Fix: `Filter by name, id or tag…`, `e.g. moved the battery 5 mm aft…`.
- FM3 MAJOR `modes/edit.js:30` `const err = h('div', { class: 'dlg-err', hidden: true });` and `:36` `dlg.showError = (m) => { err.textContent = m; err.hidden = !m; }`. Rule: async validation errors need `aria-live=polite`; errors inline next to the field, focus first error. The error appears at the dialog bottom (style.css:182) with no role, so a screen-reader user hears nothing after Save. Fix: `role: 'alert'` on `err`; return focus to the offending field where the message names one (edit.js:177, 183).
- FM4 minor `modes/edit.js:48` `b.disabled = true; dlg.showError('');` Rule: submit stays enabled until the request starts, then a spinner. The button is disabled but its label never changes. Fix: set `b.textContent = 'Saving…'` and restore in `finally` (edit.js:283-291 already does this for Validate).
- FM5 minor `modes/edit.js:37` `dlg.addEventListener('close', () => dlg.remove())` (Esc or the × drops edited values silently); `app.js:35-41` `confirmDiscard` guards design and mode switches only; no `beforeunload` for pending moves. Rule: warn before navigation with unsaved changes. Fix: `beforeunload` when `vps.main?.pending().length`; `cancel` handler on the edit dialog when any `.cell.dirty` exists.

### Animation

- No findings. No `transition` or `transition: all` anywhere in style.css; the only animation (`.spin`, style.css:167) now has a reduced-motion rule (style.css:372, fixed, #22; it slows rather than stops, acceptable for a progress cue). `user-scalable=no` absent (`index.html:5`).

### Typography

- T1 minor `app.js:157` `'checking...'` while `app.js:127` uses `'checking…'`; `modes/bom.js:31` `pn.slice(0, 70) + '...'`. Rule: `…` not `...`. Fix: replace both.
- T2 minor `modes/move-apply.js:39` `'Old -> new (mm)'` and `:40` `` `${list(p.from_mm)} -> ${list(p.to_mm)}` ``. Rule: typographic characters (edit.js:148 already uses `→`). Fix: `→`.
- T3 minor `modes/designs.js:41` `` `${fmt(d.mass_g, 0)} g` ``, `ui/inspector.js:53` `` `${fmt(m.mass_g, 1)} g` ``, `modes/bom.js:22` `fmt(...) + ' %'`, `lib.js:28` `` ` ${c.unit}` ``. Rule: non-breaking space between number and unit. Fix: `\u00a0`.
- T4 minor `style.css:363` tabular-nums list omits `table.edit td`/`.cell` (style.css:191-196), `.pill`, `.badge`, `.timeline` text, `.bom-summary`. Rule: tabular-nums for number columns. Fix: add `table.edit, .cell, .bom-summary { font-variant-numeric: tabular-nums }`. The rest of #10 is fixed.
- T5 minor `style.css:39` `h1, h2, h3 { margin: 0; font-weight: 600; }`. Rule: `text-wrap: balance` on headings. The scorecard `h2` (`modes/designs.js:31`) shows long design names in a 340px column. Fix: add `text-wrap: balance`.
- T6 minor Title Case rule vs the code: `ui/tree.js:63` `'Show all'`, `edit.js:314-319` `'Check again'`, `'Edit design'`, `'Make a copy'`, `'Stress check'`, `'Propose change'`, `edit.js:369` `'+ New design'`. Rule: Title Case for headings and buttons. Note conflict: benchmark P3 (GitLab, Carbon) recommends sentence case. Owner call; do not change one file piecemeal.

### Content handling

- C1 MAJOR `style.css:55` `.design-item .row1 { display: flex; justify-content: space-between; gap: 8px; align-items: start; }` over `app.js:132` `h('div', {}, h('div', { class: 'name' }, d.name || d.id), h('div', { class: 'id' }, d.id))`. Branch designs get ids like `<slug>:<id>` (app.js:101). Rule: flex children need `min-w-0`; handle long content. The text block has no `min-width: 0` or wrap, so a long name pushes the badge out of the 420px popover (style.css:283). Fix: `.design-item .row1 > div:first-child { min-width: 0; overflow-wrap: anywhere }`.
- C2 MAJOR `style.css:218` `.part-row > .row-main { display: flex; align-items: center; gap: 4px; ... }` with `ui/tree.js:38` `h('span', { class: 'pid' }, p.id), h('span', { class: 'ptype muted small' }, ...)`. `.pid` has no `min-width: 0`, ellipsis or `title`; the panel is 260px (style.css:205) with `overflow-y: auto` (style.css:95), so a long id (wire or fastener ids) adds a horizontal scrollbar and hides `.ptype` and the "moved" tag. Fix: `.part-row .pid { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap }` plus `title: p.id`.
- C3 minor `style.css:213` `#inspector dt { color: var(--muted); } #inspector dd { margin: 0; font-family: var(--mono); }`. No `overflow-wrap`; parent id, vendor name and `attachment` values (inspector.js:55-59) can overflow the 340px column. Fix: `#inspector dd { overflow-wrap: anywhere; min-width: 0 }`.
- C4 minor `modes/ledger.js:14` `h('td', {}, i[k] ?? '')` writes empty cells; `modes/compare.js:30` and `stress.js:18` use `'–'`. Rule: handle empty values consistently. Fix: `?? '–'`. (Empty states at design level are #15.)

### Performance

- P1 minor `ui/tree.js:13-60` builds one `li` with three buttons and four spans for every part (no cap, no `content-visibility: auto`), and `tree.js:82` `for (const li of root.querySelectorAll('li.part-row'))` plus `:90` `li.querySelector(':scope > .row-main > .status-dot')` runs on every viewport change (app.js:30 `v.subscribe(() => { syncTree(); ... })`). Rule: lists over 50 items virtualize or use `content-visibility: auto`. Fix: `.part-row { content-visibility: auto; contain-intrinsic-size: auto 24px }`; update only rows whose state changed.
- P2 minor `index.html:9-14` importmap loads three.js from `https://cdn.jsdelivr.net/...` with no `<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>`. Rule: preconnect for CDN domains. Fix: add one line in `<head>`.
- P3 minor `app.js:262` `$('filter-text').oninput = (e) => { state.text = ...; renderSidebar(); }` rebuilds the whole list (app.js:114 `list.replaceChildren()`) on every keystroke. Rule: controlled inputs must be cheap per keystroke. Fix: `requestAnimationFrame` or 100 ms debounce.

### Navigation and state

- N1 MAJOR `app.js:131` design choice is `li ... onclick: () => choose(d.id)`, not a link, although the app already has a hash URL for the design (`app.js:199` `p.set('d', state.selected)`). Rule: links use `<a>` (Cmd/Ctrl-click, middle-click); URL reflects state. A design cannot be opened in a new tab or copied. Fix: wrap the name in `<a href="#m=designs&d=${id}">` and intercept plain clicks.
- N2 minor `app.js:200` `history.replaceState(null, '', '#' + p.toString())` and `:15` `state = { ref, ..., text: '', vtol: '' }`; `modes/designs.js:9` `view.mode`. Rule: deep-link stateful UI. Back does not step through designs or modes; filters, group-by, colour-by, selected part and tool are not in the URL. Fix: `pushState` on mode and design change; add `g=`, `c=` params.
- N3 minor `ui/applybar.js:11` `onclick: () => cur.vp?.revertMoves()` (button "Revert", title "Put every moved part back"). Rule: destructive actions need confirmation or undo. `confirmDiscard` (app.js:35) exists for navigation but not for this button. Fix: reuse `confirmDiscard`-style prompt or a 5 s "Undo" toast.
- N4 minor `ui/inspector.js:48` `h('a', { href: '#', class: 'plink', ..., onclick: (e) => { e.preventDefault(); ctx.setHighlight([p.parent]); } }, p.parent)`. Rule: `<a>` for navigation, `<button>` for actions. A middle-click on `href="#"` rewrites the hash and drops `m=` and `d=`. Fix: `<button class="plink">`.

### Touch and interaction

- TI1 minor No `touch-action: manipulation` and no `-webkit-tap-highlight-color` anywhere in style.css (grep, no match). Rule: both set intentionally. Fix: `button, summary, [tabindex], .btn { touch-action: manipulation; -webkit-tap-highlight-color: transparent }`.
- TI2 minor `style.css:283` `#sidebar.popover { ... max-height: 70vh; overflow-y: auto; ... }`, `:188` `.tabpane { ... max-height: 62vh; overflow: auto; ... }`, `:160` `.menu-list`: no `overscroll-behavior: contain`. Rule: contain overscroll in popovers, dialogs and sheets. Fix: add to those three selectors.
- TI3 minor `style.css:369` `.part-row .caret, .part-row .eye, .part-row .ghost { width: 20px; min-height: 22px; }`. Rule/standard: WCAG 2.5.8 24 x 24. Residual of #21 after pass 1 (view-bar buttons now 24). Fix: `min-height: 24px; width: 24px`.

### Safe areas and layout

- SA1 minor `style.css:42` `#app { display: flex; flex-direction: column; height: 100vh; }` and `:169` `.toasts { position: fixed; right: 16px; bottom: 16px; ... }`. Rule: full-bleed layouts use `env(safe-area-inset-*)`; mobile address bar overlaps `100vh`. Fix: `height: 100dvh`; `bottom: max(16px, env(safe-area-inset-bottom))`. (Stacked tall layout is #18.)

### Dark mode and theming

- D1 MAJOR No `color-scheme` anywhere: `index.html:3-8` has no meta, style.css has only the `prefers-color-scheme` media query (`:15`) and `[data-theme]` token blocks (`:21`, `:29`). `app.js:211` sets `root.dataset.theme` from the toggle. Rule: `color-scheme: dark` on `<html>` for dark themes. With the toggle opposite to the OS setting, scrollbars (`.design-list`, `#parts-tree`, `.tabpane`), `<option>` popups, range tracks and the native `<dialog>` chrome stay in the OS scheme. Fix: `:root { color-scheme: light dark } :root[data-theme="dark"] { color-scheme: dark } :root[data-theme="light"] { color-scheme: light }`.
- D2 minor `index.html:3-8` has no `<meta name="theme-color">`. Rule: match the page background. Fix: two metas with `media="(prefers-color-scheme: ...)"` using #f6f7f9 and #0f1218; update in the toggle (app.js:207-214).
- D3 minor INTRODUCED `style.css:8-9` `--text-xs: 11px; --text-sm: 12px; --text-md: 13px; --text-lg: 15px; --radius-sm: 4px; --radius: 6px; --radius-lg: 8px;` Grep finds no `var(--text-*)` and no `var(--radius-lg)` use, so five new tokens are dead; the intended type scale is not applied (#2 stays open at `style.css:37`, `:129`, `:322`). Fix: use them or delete them; `.toast.err { background: var(--fail); color: #fff; }` (style.css:171) is now overridden by :371 and can lose `color: #fff`.

### Locale

- L1 minor `modes/bom.js:11` `'$' + Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })`; `lib.js:49` `fmt` uses `toFixed`; `app.js:280` `'Data generated ' + state.index.generated_at` prints the raw string. Rule: `Intl.NumberFormat` / `Intl.DateTimeFormat`, not hardcoded formats. Fix: `new Intl.NumberFormat(undefined, { style: 'currency', currency: 'USD' })`; `Intl.DateTimeFormat` for the stamp.
- L2 minor `ui/tree.js:38` `h('span', { class: 'pid' }, p.id)`, `app.js:132` `{ class: 'id' }`, `modes/designs.js:73` `{ class: 'cid' }`, `modes/edit.js` `h('code', {}, c.id)`. Rule: identifiers and code tokens get `translate="no"`. Fix: `translate: 'no'` on those elements (not on `<html>`, which also holds prose).

### Hover and interactive states, contrast

- H1 minor `style.css:80` `.seg button` (inactive tabs), `:340` `.chip`, `:223` `.part-row .caret/.eye`, `:234` `.ghost`, `.toast .icon` (:172), `.dlg .icon` (:179) have no `:hover`. Rule: buttons need a hover state. Pass 1 added hover to view-bar, group-by and ab only (style.css:368). Fix: `.seg button:hover:not(.active), .chip:hover, .part-row button:hover:not(:disabled) { background: var(--panel-2) }`.
- H2 minor INTRODUCED `style.css:220` `.part-row[aria-selected="true"] > .row-main { background: var(--accent-soft); color: var(--text); box-shadow: inset 2px 0 0 var(--accent); font-weight: 600; }`. Weight 600 widens the id text on select, so the row reflows (and with C2 can wrap or scroll). Fix: drop `font-weight: 600` (and the `font-weight: 400` reset at :221); the bar and fill already mark selection.
- H3 minor `style.css:70` `.SKIP, .NONE { background: var(--skip-bg); color: var(--skip); }` with `--skip: #6b7280` on `#e8eaee` (style.css:5): 4.01:1 computed, 11px text, light theme; unchanged by pass 1. Rule: AA 4.5 for small text. Fix: `--skip: #5b6474` (5.2 on panel-2).

### Content and copy

- CP1 minor `modes/edit.js:255` `'For a PR, a review or Douglas'` and `:78` `'Rebuilds a concept from Dillon’s CAD scripts as exact solids.'` Rule: second person, no first-party names in UI copy; names are stale if the team changes. Fix: `'For a PR or a review'`; `'from your DBF-Combined CAD scripts'`.
- CP2 minor `modes/designs.js:44` `'Scorecard unavailable: ' + e.message` (also `modes/edit.js:288`). Rule: error messages include fix or next step. Fix: append `Run: plane build-index --out viewer/data` as `app.js:273` already does.

### Impeccable (rule set 2) mapped

- IM1 `style.css:110` `.result { border: 1px solid var(--border); border-left: 4px solid var(--skip); ... }` plus the status variants `:111-113`. Same as #14 (scorecard nesting). Fix there.
- IM2 minor `style.css:343` `.hint { margin-top: 2px; color: var(--muted); border-left: 2px solid var(--border); padding-left: 6px; }`. A neutral 2px quote bar, low risk, flagged only by the regex. Not in the benchmark. Fix: remove the border and keep `padding-left`, or leave and accept the finding.

### Rules checked with no finding

Images (none in viewer); `onPaste` blocking (none); `transition: all` (none); `outline: none` (none); `<select>` colours for Windows dark mode (style.css:47 sets background and :40 inherits colour: pass); zoom disabled (no); `user-scalable` (no); large-array `.map()` outside the tree (design list and tables are small, not judged without counts); hydration rules (N/A, no framework); SVG transform-origin (N/A); captions (N/A, no media in scope).

## Top 10 to fix first

1. A1 and A2 (critical): add Enter/Space handlers to `tree.js:31` and `inspector.js:20`; keyboard users cannot select parts or follow checks.
2. D1: add `color-scheme` (3 lines of CSS); fixes native scrollbars, selects and dialog chrome when the toggle differs from the OS.
3. A3 + A4: Space key and real buttons for design list, scorecard rows, BOM rows, build stages and chips (`app.js:131`, `designs.js:61/68`, `bom.js:30`, `build.js:15`).
4. A5, A6, A7: add `aria-label` to `sel-a`, `sel-b`, the edit-table cells and run checkboxes, and the timeline scrub.
5. FM3: `role="alert"` on `.dlg-err` (`edit.js:30`); one attribute.
6. C2 and C1: `min-width: 0` plus ellipsis on `.pid` and the design name block; removes the horizontal scroll in the tree.
7. A8 + A9: names and state on eye/ghost/caret; remove or complete the tab roles on `#modes`.
8. N1: make design list entries real links with hash URLs.
9. F2 (introduced): remove `border-radius` and the dead `[role="treeitem"]` from `style.css:364` before the pass is committed; H2 (introduced): drop `font-weight: 600` at `style.css:220`.
10. T1-T3, FM2 batch: `…`, `→`, non-breaking spaces and placeholder ellipses; five-minute copy pass with no behaviour change.

## Notes

- Counts: 2 critical, 12 major, 38 minor. Findings marked INTRODUCED: F2, D3, H2 (3 of 52). Pass 1 closes #3, #5, #6, #16, #22 and part of #2, #10, #11, #12, #17, #21.
- Validator limit: the detector ran regex-only (no parsed page), so tiny-text and contrast rules were not run by the tool; the contrast figures above are my own calculation with the WCAG formula.
- Nothing was run in a browser; sizes such as the 20 x 22 tree buttons come from CSS values, not measurement.
