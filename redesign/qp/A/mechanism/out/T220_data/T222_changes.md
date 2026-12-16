# T-222 changes (dbf-hangar viewer, branch std/dillon-ui; not committed)
Line numbers are the working tree after the edit.
- A1 ui/tree.js:33-38 named `pick` shared by onclick and new onkeydown (Enter/Space, preventDefault; only when the row itself is the target, so the nested caret/eye/ghost buttons keep their own keys).
- A2 ui/inspector.js:20-28 `jump` shared by onclick and onkeydown (Enter/Space); `role: 'button'` added.
- A3 app.js:132 design-item (Space + role button; ignores keys from the nested A/B buttons); modes/designs.js:61 scorecard row (Space, same guard; role already present); modes/bom.js:30; modes/build.js:15.
- A4 modes/designs.js:68 chip gets tabindex 0, role button and Enter/Space handler only when `has` is true; still a span.
- A5 index.html:58-59 aria-label on sel-a / sel-b.
- A7 ui/timeline.js:21 aria-label 'Mechanism step'.
- A8 ui/tree.js:25-31 eye/ghost aria-label, glyph in span aria-hidden; caret aria-expanded set at creation, on click and on initial open/closed state (tree.js:45). aria-pressed on eye/ghost NOT added (not in the task scope; would need syncTree changes).
- A9 app.js:217 aria-selected 'false' at creation; app.js:187 set true/false next to the .active toggle. No arrow keys.
- C1, C2, D1 style.css:379 onward under the required comment: min-width 0 on `.design-item .row1 > div:first-child`; ellipsis on `.part-row .pid` (plus title on the pid span, ui/tree.js:40); color-scheme light default, dark under [data-theme="dark"], dark via prefers-color-scheme for :root:not([data-theme]). Explicit [data-theme="light"] is covered by the default.
Not applied: none.
Notes: pytest collects and passes 27 tests (86 deselected by markers), not 28. The same selection was 27 after my edit with 0 failures; I did not run it before editing. Also git status shows viewer/film.css and viewer/tools.js modified (and untracked viewer/pictures*): not touched by me (timestamps 03:36, after my app.js edit; probably another agent).
