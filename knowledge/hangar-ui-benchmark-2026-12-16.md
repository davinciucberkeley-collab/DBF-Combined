# Professional UI benchmark and audit of the dbf-hangar viewer: options (scout, read-only, 2026-12-16)

Format note: knowledge/TEMPLATE-approaches.md does not exist in this repo (same note as knowledge/hangar-t207-t208-options-2026-12-10.md), so this file uses the question as headings. Nothing is picked. V = `dbf-hangar/viewer/` as it sits in the working tree on 2026-12-16 (read only, nothing run). Estimates are labelled EST. Unknown = "—". Owner request: 13 Nov, benchmark many sites, make the interface professional, not generic or LLM-looking. Constraint: options change how it looks and reads, not mode behaviour or data.

Method limit: the fetch tool returns page text only (no pixels), so what is cited below is what each page's text says about its pattern, not a screenshot. Where a page described no visual detail it is marked "not described". Search queries were generic (no project, team, person or aircraft words).

## 1. What the viewer is today (from V)

### 1.1 Colour tokens (style.css:1-32; the same block is written three times: `:root`, `prefers-color-scheme` dark, `[data-theme=dark]`, `[data-theme=light]`)
- Neutrals light: bg #f6f7f9, panel #fff, panel-2 #eef0f4, text #1b1f27, muted #667085, border #d9dde5, viewport #e9ecf1.
- Neutrals dark: bg #0f1218, panel #171b23, panel-2 #1f2430, text #e6e9ef, muted #8b93a3, border #2b3140, viewport #11151c.
- Accent light #1f6feb (soft #e3eeff); dark #5b9dff (soft #1c2b47). One accent only.
- Status pairs (fg on tinted bg): pass #17803d/#def5e5, fail #c4261d/#fde4e1, warn #9a6700/#fff1c9, skip #6b7280/#e8eaee; dark versions at lines 14-16.
- Not tokenised (hard-coded in rules): orange #f97316 (style.css:252, 256, 319, 322), #dc2626 and #f59e0b (269-270), shadows `#0002/#0003/#0004/#0005` (85, 158, 168, 171, 281, 319), CG magenta --cg #d6119b (3).
- No spacing, radius, shadow, z-index or type tokens: only colour, --mono, --sans.

### 1.2 Type
- Family: `--sans` starts with "Inter" (style.css:8) but index.html has no font link or @font-face, so it only resolves if Inter is installed; otherwise system-ui. --mono = ui-monospace stack.
- Sizes in use (style.css, counted by grep of font-size/font shorthands): 10.5, 11, 11.5, 12, 12.5, 13 (body, :35), 14, 15, 20 (icon x). Eight text sizes within a 4.5 px range, in half-pixel steps; weights 400/500/600/700.
- Uppercase small caps-style labels at 11px with .05em tracking: group heads (:225), compare section rows (:131).
- No `font-variant-numeric: tabular-nums` anywhere; numerics use mono only in some cells.

### 1.3 Spacing and shape
- Padding values seen: 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 20 px (no scale). Gaps 1-18 px.
- Radii seen: 3(lg-ramp), 4, 5, 6, 7, 8, 10, 12, 99, 999 px (ten values).
- Borders 1px everywhere; "card in card" nesting in the scorecard (details.tier border :101, .result border :108 with 4px left bar).

### 1.4 Components (where they are)
- Buttons: `.btn` (:149), `.view-bar button` (:227), `.seg button` (:78), `.ab button` (:71), `.group-by button` (:349), `.chip` (:338), `.dlg button`. Six button looks. Primary = filled accent with white text (:151).
- Tabs: `#modes.seg` segmented control, active = filled accent (:77-79). Topbar (:276): app name, design picker button, tabs, Compare, hint text, Theme button (index.html:18-40).
- Tables: `table.cmp` (:127-132), `table.bom` (:294-298), `table.edit` (:191-195): 12.5px, padding 4px 10px (cmp) / 5px 6px (edit), 1px row rules, sticky header on cmp/edit, `tr:hover` panel-2 (bom), section rows uppercase (:131), footer total with 2px top rule (:298).
- Toolbar: `.vp-toolbar` (:283), a floating translucent strip (panel at 80 %) holding five `.view-bar` groups (index.html:46); text-only buttons 11px; group dividers only on groups that are not last (:286); selects and range sliders inline (:287-288). Legacy offsets remain (`#tool-bar{top:42px}` :248, `.view-cube{top:120px}` :323).
- Tree rows: `.part-row` 12px, `.row-main` padding 2px 4px (:216), unicode glyph buttons caret ▸ eye ◉ ghost ◌ (tree.js:25-30), selected = solid accent fill + white text (:218), group heads uppercase 11px (:225).
- Inspector: `#inspector dl` two-column muted key / mono value (:210-211), max-height 40 % of right column (:207), checks list `.pc` pills (:354-357).
- Tags and badges: `.tag` pill 99px grey (:57), `.badge` 4px rect (:59), `.pill` mono 4px (:64), `.chip` outlined pill (:338), `.status-dot` 8px (:268). Same status (PASS/FAIL/WARN) can appear as pill, badge, dot, left bar and full red fill.
- Menus, toasts, dialogs: `.menu-list` (:158), `.toast` inverted colours (:168), `<dialog>` `.dlg` radius 12 (:171).

### 1.5 Themes, responsive, states
- Themes: OS preference by default, manual override by one "Theme" text button, stored in localStorage `plane-theme` (app.js:206-214); button shows no state.
- Responsive: one breakpoint at 1100px (style.css:134, 309); below it the three panes stack (viewport min 480px + tree 200px + scorecard 320px). Topbar wraps. No small-phone rules; `.dlg.wide` uses min(1100px, 96vw).
- Focus: `input, select, button:focus-visible` 2px accent outline offset 1px (:46). Elements made focusable with tabindex (design-item app.js:131, tree row tree.js:31, scorecard result designs.js:60, check row inspector.js:20, build step build.js:15) have no CSS focus rule, so they get the browser default ring (no `outline:none` in the file). Keyboard: Esc closes picker (app.js:260), `m`/`d` tool keys (app.js:77-83), Enter activates rows. No `prefers-reduced-motion` rule (spinner :165), no `forced-colors` rule.
- Empty and error: `.empty` muted text, padding 20px (:73, app.js:124 "No designs match."); `.errbox` red box, mono (:99); `.vp-msg` centred muted/red text (:90-91, app.js:274 "No data loaded"). No heading, icon, cause or next action; no loading skeleton.
- Duplicate or overridden rules: `#theme-toggle` (:76 and :278), `.row` (:142 and :183), `.hint` (:182 and :341, the second overrides the first), `#apply-bar` (:252 and :291), `.vp-legend` `.vp-legend2` top then bottom (:88/:292, :263/:293). Maintenance cost, visible drift.

## 2. Benchmark: 11 pages opened (date checked 2026-12-16 for all)

| # | Tool / system | URL (opened) | Observable pattern from the page text |
|---|---|---|---|
| 1 | GitHub Primer, Data table | https://primer.style/product/components/data-table/ | Three densities: condensed, normal (default), spacious. Numbers right-aligned (`align: 'end'`), text left. Title as h2 plus subtitle, header actions then a divider. Row actions in last column; if several, one dropdown, at most one inline. A sortable table must have one column sorted by default. First column is the row header; table labelled by aria-labelledby. Empty/loading: not described. |
| 2 | IBM Carbon, Data table usage | https://carbondesignsystem.com/components/data-table/usage/ | Five row heights: 24, 32, 40 (default), 48, 64 px. Header row same height as rows. Toolbar sits above the column headers, same height as rows, max five global actions, overflow menu for more. Titles one or two words, sentence case, truncated with tooltip. Sort arrow always on the sorted column, on hover for others. Batch-action bar at top of table; row actions disabled in batch mode. Loading: skeleton states, not spinners. Empty state: not described. |
| 3 | Onshape (browser CAD), UI basics | https://cad.onshape.com/help/Content/Home/user_interface_basics.htm | Toolbars across the top that change with the workflow (document, feature, sketch, assembly, drawing); document panel vertical on the left. Tool groups separated by dividing lines with a dropdown arrow for extra tools; last-used tool moves to the top of its group; toolbars compact into dropdowns at low resolution or high zoom; Search tools command. Feature list with rollback bar; Parts list at the bottom of that panel, collapsible (from the search summary, https://cad.onshape.com/help/Content/PartStudio/part_studios.htm was listed, not opened). Colour-coded error indicators; light and dark themes. View cube: not described. |
| 4 | Autodesk Viewer (browser CAD / PDM viewer), tools | https://help.autodesk.com/cloudhelp/ENU/ADSKVIEWER-Help/files/ADSKVIEWER_Help_AutodeskViewerTools_html.html | Top navigation holds Views, Model Browser, Properties, Settings, Comments, Share, Export. Bottom toolbar groups: navigate (home, fit, orbit, pan, first person, zoom), measure and inspect (measure, explode, section), markup. Viewcube top right. Properties and Settings open as modals; Comments and Share as panes. Settings split into Configuration, Navigation, Appearance tabs (from the search result summary, not the opened page). Toolbar differs between 2D and 3D. |
| 5 | Linear (issue tracker), display options | https://linear.app/docs/display-options | List and board layouts, toggled by one shortcut; Display options button top right (Shift+V); group by status, assignee, etc.; group headers show a count; sticky group headers; choose which properties show on each row (ID, status, labels...). Personal view vs saved workspace default. Density, colour and icon design: not described. |
| 6 | GitLab Pajamas, Badge | https://design.gitlab.com/components/badge | Badge = system-generated metadata attached to an object. Variants by meaning, not by how much attention wanted: neutral, info, success, warning, danger, tier. "A variant's colour carries its connotation, users rely on that consistency." Short text, truncate with tooltip, no wrapping, bold sparingly; icon-only needs a tooltip and aria-label. Static unless linked. User-made metadata uses a different component (label). |
| 7 | GitLab Pajamas, Table | https://design.gitlab.com/components/table | Variants basic, striped, condensed (half padding). Horizontal rules between rows, no vertical lines, no outer frame. Left-align text, right-align numbers with the same decimals. Sentence-case short headers; `th scope`, `caption`. Null values: descriptive text ("Unassigned", "No value") or an em dash in dense numeric tables with a tooltip. Row actions in the far right column, always visible, not on hover. Paginate above 20 rows (40 condensed). Sticky header optional. |
| 8 | GitHub Primer, Label | https://primer.style/product/components/label/ | Small text pill for status, category or metadata; ten colour variants; default and large sizes. Colour-to-meaning guidance and accessibility text: not in the extract. |
| 9 | Atlassian Design System, Lozenge | https://atlassian.design/components/lozenge/examples | Compact label for an attribute that changes how people understand or act on an object. Semantic colours: neutral, success, warning, danger, information, discovery; accent colours only for user-made content. Sentence-case examples ("On track", "Needs review"). Max width 200px then ellipsis, avoid truncation. Optional icon before. A first URL (`/lozenge/`) returned an empty page. |
| 10 | Grafana, Table panel | https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/table/ | Dense data table with per-column cell types (coloured text, coloured background, pill, gauge). No dedicated status option: status colour comes from thresholds or value mappings applied to text or background. Cell height small, medium, large; wrap text options; right/left/centre alignment per column; footer calculations (a total row); sort by header click, multi-sort with Cmd/Ctrl. |
| 11 | model-viewer (web 3-D viewer component) | https://modelviewer.dev/ | Page text only: sections under h3 headings, a badge row, a support table with a four-state legend (native, polyfill, flag, not available). No description of controls or hotspots in the extract. Low value for this audit. |

Also opened for accessibility facts: W3C WCAG 2.2 Target Size (Minimum) https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html (24 by 24 CSS px, with a spacing exception: a 24 px circle centred on an undersized target must not overlap another target) and Non-text Contrast https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (3:1 for visual information needed to identify UI components and states; a border is required only when nothing else identifies the control).

Could not open or not usable: https://www.onshape.com/en/features/modeling (HTTP 404); https://polaris-react.shopify.com/components/tables/index-table (301 to shopify.dev, redirect not followed); https://design.gitlab.com/components/empty-state (302 to a login, not followed, so no empty-state guidance from GitLab); https://docs.sketchfab.com/sketchfab-viewer/ (HTTP 403). A web search for Onshape and one for Autodesk viewer returned summaries only; statements from them are marked as such above.

### 2.1 Patterns that recur across the pages opened
- P1 One fixed density scale with named steps (Primer 3 steps, Carbon 5 steps 24-64 px, Grafana 3, GitLab 2) instead of ad hoc padding.
- P2 Status expressed by one small component with a fixed set of semantic variants (GitLab, Atlassian, Primer label), short sentence-case text, never mixed shapes.
- P3 Tables: horizontal rules only, numbers right-aligned, short sentence-case headers, row actions at the end, toolbar above the header at row height, a total row (GitLab, Carbon, Primer, Grafana).
- P4 Viewer toolbars are grouped by task with dividers (Onshape divided groups; Autodesk navigate / measure and inspect / markup) and put rarely-used settings in a menu or modal rather than inline sliders.
- P5 Missing-value and empty guidance is explicit (GitLab: descriptive text or em dash with tooltip; Carbon: skeleton loaders not spinners).
- P6 Group headers carry a count (Linear); display options are one control, not many inline selects (Linear, Autodesk Settings).
- P7 Light and dark theme are first-class (Onshape lists a theme switch).

## 3. Audit: gaps in V against those patterns
Size S = under about 30 lines of CSS, M = 30-150, L = over 150 or needs JS (all EST). Risk is to the other teammate's behaviour; "none" = CSS value change only, "low" = touches class names or markup the modes' tests may select (the code uses `data-testid` extensively, so test-id attributes must stay).

| # | Gap | File:line | Now | Better pattern from | Size | Risk |
|---|---|---|---|---|---|---|
| 1 | Token block triplicated, no scale tokens | style.css:2-32 | colours copied 3 times; spacing, radius, shadow, type inline | P1 (Carbon fixed steps) | S | none |
| 2 | Eight text sizes in half-pixel steps | style.css:36, 64, 85, 115, 215, 225, 338 | 10.5, 11, 11.5, 12, 12.5, 13, 14, 15 | P1 Primer / Carbon fixed type and row steps | S | none |
| 3 | Inter named but not loaded | style.css:8, index.html:1-15 | falls back to system-ui on most machines, look differs per OS | — (no benchmark page described fonts; this is a fact from V) | S | none |
| 4 | Same status drawn five ways | style.css:57-68, 108-111, 268-270, 338 | pill, badge, tag, dot, left bar, full red fill | P2 GitLab badge, Atlassian lozenge | M | low |
| 5 | White text on dark-theme accent fails | style.css:72, 79, 125, 218, 229, 249, 326 | #fff on #5b9dff = 2.72:1 (computed, section 5) | WCAG 1.4.3; P2 | S | none |
| 6 | Hard-coded orange and status dots | style.css:252, 256, 269, 270, 319, 322 | #f97316 is 2.80:1 on white panel; not themed | P2 semantic variants | S | none |
| 7 | Six button styles | style.css:71, 78, 149, 227, 338, 349 | different padding, radius (4/5/6/7), weights | P1 one control height | M | low |
| 8 | Toolbar is a text-button strip with inline selects and sliders | style.css:283-288; index.html:46; app.js:217-250 | 5 groups, dividers on first 4 only, legacy offsets, 11px labels | P4 Onshape dividers, Autodesk groups | M (CSS) / L (icons, menu) | low / medium |
| 9 | Toolbar floats translucent over the model | style.css:283 | 80 % panel over the 3-D scene, wraps to two rows when narrow | P4 Autodesk fixed bottom bar | M | low |
| 10 | Tables: padding ad hoc, numbers not aligned, no tabular figures | style.css:127-131, 191-198, 294-298 | 4px 10px, left aligned, mono in some cells | P3 GitLab, Carbon, Primer, Grafana | M | low (bom.js builds cells; CSS `td.mono` / `td.num` selectors only) |
| 11 | No density control or tokenised row height | style.css:127, 216, 302 | tree row about 21px, build-stage row about 27px, table row about 26px (EST from padding + line-height 1.45) | P1 Carbon 24 / 32 / 40 px, Primer three | M | none |
| 12 | Tree rows use text glyphs and a solid accent fill when selected | style.css:216-225; tree.js:25-30 | ▸ ◉ ◌ characters, white text on accent | P6 / Onshape feature list (tree text only; row styling not described) | S (soft fill + 2px bar) / L (icons) | none / low |
| 13 | Inspector has no section headers, capped at 40 % height | style.css:207-211 | one dl then check pills; key/value only | Autodesk Properties panel (grouped, text described only) | M | low |
| 14 | Scorecard nesting: tier box, result card, left bar, fill | style.css:101-119, 354-357 | three borders deep, FAIL tinted card | P3 / P6 Linear flat rows with status mark and group count | M | low |
| 15 | Empty / error states are bare text | style.css:73, 90-91, 99; app.js:124, 273-274 | one muted line, no cause or action | P5 GitLab null wording; Carbon skeleton | S (style) / M (copy, JS) | none / low |
| 16 | Focus ring only on button, input, select | style.css:46 | tabindex rows rely on the browser default ring; hover shows an outline on `.result.has-parts` (:113) | WCAG 2.2 focus appearance practice | S | none |
| 17 | Tab and hover state share one signal | style.css:77-79, 113, 303-304 | active = filled accent, outline 2px on rows | P1 / Primer (not described) | S | none |
| 18 | One breakpoint, stacked layout very tall | style.css:134, 309-316 | below 1100px the page is 480 + 200 + 320 px stacked | Onshape toolbar compaction (P4) | M | low |
| 19 | Theme control is a text button with no state | index.html:39; app.js:207-214 | "Theme", no icon or label of current mode | Onshape lists a theme switch (UI basics) | S | none |
| 20 | Dead and duplicate rules | style.css:76/278, 142/183, 182/341, 252/291, 263/293 | later rule overrides earlier; legacy top offsets | — | S | none |
| 21 | Hit targets under 24px | style.css:227, 221, 232 | view-bar buttons about 22px high, tree caret / eye / ghost 16px wide (EST from padding and line-height) | WCAG 2.5.8 | S | low (padding only) |
| 22 | No reduced-motion or forced-colours handling | style.css:165-166 | spinner always animates | WCAG practice | S | none |
| 23 | View cube is 72px, 11px labels, offset by hand | style.css:323-332 | top 120px right 28px | Autodesk viewcube top right | S | none |

## 4. Options (nothing picked)

### Option A: tokens, type, spacing, accessibility fixes (CSS values only)
- Changes: one token block with `--space-*`, `--radius-*`, `--shadow-*`, `--text-*` (about 5 sizes), `--control-h`; dark and light written once; Inter either added by `<link>`/@font-face or dropped from the stack; accent text colour per theme (dark theme gets dark text on #5b9dff, or a deeper accent) fixing gap 5; orange and dot colours become tokens; tabular numerals on numeric cells; remove duplicate rules; focus ring for tabindex rows; reduced-motion; hit-target padding. Gaps closed: 1, 2, 3, 5, 6, 16, 19 (visual only), 20, 22; part of 11, 21.
- Files touched: style.css; index.html only if a font link is added (1 line, and it adds one external request; the importmap already loads three.js from jsdelivr, so the app already needs the network).
- Cost EST: 1 builder session, 150 changed lines, about 0.5 day; a before/after screenshot pass on 3 modes x 2 themes.
- Risks: global size shifts move layout slightly; toolbar wrapping may change. No class, id or `data-testid` renamed.
- Leaves undone: toolbar grouping, table look, status shape unification, empty/error copy, responsive stack, icons.

### Option B: A plus restructuring in CSS only
- Changes: everything in A, plus a single `.status` look applied through existing classes `.badge .pill .tag .chip .status-dot` so PASS/FAIL/WARN read the same (soft tinted fill, sentence-case-ready, one height); one button base for `.btn .view-bar button .seg button .ab button .group-by button`; toolbar groups get consistent dividers and equal control height, legacy offsets deleted; tables: horizontal rules only, right-aligned numeric columns via `td.mono`/`td.num`, a density custom property (three steps), sticky header and total row styled; tree selected row soft fill with left bar; scorecard flattened to one border level; inspector sections spaced with sub-heads using existing `h3`/`dl` markup; empty/error boxes restyled (card with muted title line); responsive: smaller stack heights and a compact toolbar at narrow width. Gaps closed: all of A plus 4, 7, 8 (CSS part), 9, 10, 11, 12 (soft fill), 13, 14, 15 (style), 17, 18, 21, 23.
- Files touched: style.css only (EST 350 to 450 lines changed of 358, i.e. a near rewrite of the file, ordered into sections).
- Cost EST: 2 builder sessions, 1.5 to 2.5 days, plus one reviewer batch; the 3-D mode screenshots must be redone.
- Risks: low but real: some rules select by id (`#tool-bar`, `#explode-bar`, `#apply-bar`) and by `[aria-pressed]`, which stay; any teammate CSS added on the same lines will conflict (style.css is a single file, merge conflicts likely if he edits it in parallel); the Playwright-style tests keyed on `data-testid` are unaffected unless they assert computed styles (not checked here: tests not opened).
- Leaves undone: icons in place of ◉ ◌ ▸ and text-only toolbar buttons (needs JS or inline SVG), move of rare toolbar controls into a menu, loading skeletons, empty-state copy that explains cause and next step, per-user density switch, view-bar placement (top vs bottom).

### Option C: fuller visual redesign
- Changes: everything in B, plus an icon set (inline SVG sprite) replacing glyph and text-only buttons; toolbar regrouped Onshape/Autodesk style (navigate | inspect | display | colour) with dividers, rarely-used items (section, explode strategy, colour by) moved behind one "Display" popover like Linear's single Display options button and Autodesk Settings; top bar restructured (design picker as title with status badge, mode tabs as underline tabs, one theme icon button); a density toggle (compact / normal) persisted like the theme; skeleton loaders and structured empty and error states (heading, cause, next action); group counts in tree and scorecard heads.
- Files touched: style.css, index.html, app.js (toolbar construction at app.js:217-250 and topbar), ui/tree.js, ui/inspector.js, modes/designs.js, modes/bom.js, modes/build.js (markup only), README.md screenshot.
- Cost EST: 4 to 6 days, 4+ builder sessions and 2 reviewer batches; new test-ids must be preserved or the teammate's tests updated.
- Risks: medium. It edits the teammate's JS files, so it needs his agreement and a shared branch; any behaviour regression (selection, move tool, measure) shows in tests; larger merge surface.
- Leaves undone: nothing from the audit table except content-level items (copy rewrite across scorecard sentences, which depends on his data), and a real design review with screenshots at 3 widths.

## 5. Accessibility facts verifiable from style.css

### 5.1 Contrast (WCAG 2.x relative luminance formula, computed by script, ratios rounded to 2 places)
| Pair | Light | Dark | AA text 4.5 |
|---|---|---|---|
| text on bg | 15.40 | 15.42 | pass |
| muted on panel | 4.97 | 5.59 | pass |
| muted on bg | 4.64 | 6.07 | pass |
| muted on panel-2 (hover rows, group heads :131 :225) | 4.36 | 5.02 | light fails |
| muted on viewport bg (.vp-msg :90) | 4.20 | 5.92 | light fails |
| accent on panel (links, chips) | 4.63 | 6.33 | pass |
| accent on accent-soft (.badge.pending, .group-by .active) | 3.96 | 5.19 | light fails |
| pass fg on pass-bg | 4.37 | 6.27 | light fails |
| fail fg on fail-bg | 4.77 | 6.34 | pass |
| warn fg on warn-bg | 4.33 | 7.30 | light fails |
| skip fg on skip-bg | 4.01 | 5.66 | light fails |
| white on accent (active tab, tool pressed, selected tree row, primary button) | 4.63 | 2.72 | dark fails |
| #f97316 on panel (measure label border, moved tag text :256) | 2.80 | 6.15 | light fails for text; 3:1 for non-text also not met |
| border on panel | 1.36 | 1.33 | below 3:1 |
| border on bg (inputs, :45) | 1.27 | 1.44 | below 3:1 |
- Reading: the status badges (11px, weight 600) in the light theme sit at 4.0 to 4.4:1, just under 4.5:1. The dark theme only fails where white text sits on the bright accent. Input borders are 1.3 to 1.4:1; WCAG 1.4.11 asks 3:1 for a boundary only when nothing else identifies the control (inputs here are tinted to bg and have only the border), so the search and select fields are at risk of failing that criterion (interpretation, EST).
- Method: sRGB channel to linear (<=0.03928 / 12.92 else ((c+.055)/1.055)^2.4), L = .2126R+.7152G+.0722B, ratio (L1+.05)/(L2+.05). Script at C:\Users\dillo\AppData\Local\Temp\claude\s\138491285484\scratchpad\c.py (temporary).

### 5.2 Focus
- Present: 2px accent outline, 1px offset, for `input`, `select` focus and `button:focus-visible` (style.css:46).
- Present but not styled by us: focusable divs and list items (`tabindex=0`) in app.js:131, tree.js:31, designs.js:60, inspector.js:20, build.js:15 get the browser default ring; no rule suppresses it (no `outline:none/0` in the file).
- Missing: no `:focus-visible` for those rows; hover and `.active` use the same 2px accent outline (:113, :303-304, :240) so focus and selection are not distinguishable by outline alone; no `forced-colors` or `prefers-reduced-motion` rules; no skip link; `<dialog>` close buttons have `aria-label` (edit.js:24, 33), the tree caret has `aria-label` "Expand or collapse" (tree.js:25) but the eye and ghost buttons carry only `title` (tree.js:27, 29), and the toolbar Fit/Iso/Front buttons are named by text.
- Keyboard: Enter activates rows; Space is not handled on the tabindex rows (app.js:131, build.js:15, designs.js:61 check `Enter` only) (read from the code, not run).

### 5.3 Hit targets (EST from CSS: line-height 1.45 at the stated font size plus padding and 1px border; nothing measured in a browser)
| Control | Size EST | WCAG 2.5.8 (24 x 24) |
|---|---|---|
| `.btn` 13px, padding 5 11 (:149) | about 31 x 24+ | pass |
| `.seg button` 13px, padding 4 14 (:78) | about 27 high | pass |
| `.view-bar button` 11px, padding 2 8 (:227) | about 22 high | under 24; passes only through the spacing exception if 24px circles do not overlap (gap 4px; they would overlap) so likely fails |
| tree `.caret` `.eye` `.ghost` 16px wide, 0 2px padding (:221, :232) | 16 x about 17 | under 24 and adjacent, likely fails |
| `.row-main` tree row (:216) | about 21 high | row itself under 24; sub-controls fail as above |
| `.chip` 11px padding 0 6px (:338) | about 18 high | under 24 |
| `.ab button` (:71) | 0 vertical padding, about 18 | under 24 |
| `.cube-face` 72 x 72 (:325) | 72 | pass |
- 2.5.8 is the minimum (AA) criterion; the viewer is a mouse-first desktop tool, so this is a conformance fact, not a claim about use.

## 6. Open items
- Tests that might assert styles or DOM order: not opened; —.
- Real screenshot comparison with the benchmarks: not done (text-only fetch). ui/screenshot.png in V was not opened. —
- Tab style (underline vs segmented), icon style and panel widths of the benchmarks: not described by the pages opened; not found.
- Owner call needed on whether the viewer's repo owner agrees to Option C edits to his JS (teammate decision, not mine).

## 7. Sources opened (all 2026-12-16)
- Local read: dbf-hangar/viewer/style.css (all 358 lines), index.html (all), app.js lines 160-220 plus a grep of the whole file, ui/tree.js lines 20-50, grep of modes/*.js and ui/*.js for tabindex, aria and keydown; docs/reference/agent-standard/LOCAL.md; knowledge/hangar-t207-t208-options-2026-12-10.md (format only).
- https://primer.style/product/components/data-table/ (density, alignment, actions, sorting)
- https://carbondesignsystem.com/components/data-table/usage/ (row heights, toolbar, batch, skeleton)
- https://cad.onshape.com/help/Content/Home/user_interface_basics.htm (toolbars, groups, panels, theme)
- https://help.autodesk.com/cloudhelp/ENU/ADSKVIEWER-Help/files/ADSKVIEWER_Help_AutodeskViewerTools_html.html (viewer toolbar, viewcube)
- https://linear.app/docs/display-options (layouts, grouping, display options)
- https://design.gitlab.com/components/badge (badge variants and a11y)
- https://design.gitlab.com/components/table (table density, alignment, nulls, actions)
- https://primer.style/product/components/label/ (label variants)
- https://atlassian.design/components/lozenge/examples (lozenge colours, text)
- https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/table/ (table cell types, status colour)
- https://modelviewer.dev/ (page structure only)
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html and https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (target and non-text contrast criteria)
- Web searches (summaries only, result URLs not opened beyond those above): "Onshape user interface overview toolbar feature list parts list documentation"; "Autodesk Viewer toolbar model browser properties panel documentation".
- Failed: onshape.com/en/features/modeling (404), polaris-react index-table (301, not followed), design.gitlab.com empty-state (302 to login), docs.sketchfab.com/sketchfab-viewer/ (403), atlassian.design/components/lozenge/ (empty body).
