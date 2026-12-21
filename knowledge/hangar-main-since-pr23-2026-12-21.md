# Hangar origin/main since PR 23 (T-272, scout, 2026-12-21)

Subject: what changed in dbf-hangar `viewer/` between 05a27e1 (merge of PR 23, "merge std/dillon-ui (PR #23) into integration W36-1", 2026-12-18) and origin/main 378d740 (2026-12-19; fetched once with `git fetch origin`, then only `git log/show/diff/grep/ls-tree/archive` against origin/main; nothing in dbf-hangar was switched, edited, committed or pushed).
Method: read the diff 05a27e1..origin/main (`git diff 05a27e1 origin/main -- viewer`), the files at origin/main, and DBF-Combined docs/spec-amendments.md AM-315 to AM-392. Nothing was run in a browser; nothing was run from the hangar's Python (its dependencies, e.g. trimesh, are not installed here; I did not install them).
Line numbers below are origin/main (378d740) unless a commit is named.

## Headline finding (read first)

- Only 13 files under `viewer/` differ between 05a27e1 and origin/main (plus 30 flight JSON files under viewer/xp/assets/sims3d, each only losing a local `cmd_file` path). `git diff --stat 05a27e1 origin/main -- viewer` lists: README.md, app.js, cae.html (deleted), cae.js (deleted), film.js, home.css, home.html, home.js, index.html, lib.js, pictures.js, skin.css, tools.js.
- "Parts rail, inspector and toolbar rebuilt in Dillon's components" (378d740, 2026-12-19) is a brief only: that commit adds `briefs: U20.16-2b ...` and touches no file under viewer/. The Studio shell and Aircraft-stage work (U20.16 Steps 1, 2a) appear in main only as briefs and reviews (3ba8be2, e60c05a, 1e427bd, 34ed745, e457b79, ad68ba5, 378d740 are briefs/review commits); no viewer/ file changed for them. So visitors see no Studio rebuild yet on main. (Read from git log; not run.)
- Most of the "since PR 23" viewer changes were merged into the same integration before the PR merge commit was made on main: b15471c (main merge of integration W36-1) includes review fixes S3-S7 as commits after 05a27e1 on the integration branch. They are all counted below because they sit after 05a27e1.
- Commit count 05a27e1..origin/main: 47 non-merge commits touching anything; 11 touch viewer/ (`git log --oneline --no-merges 05a27e1..origin/main -- viewer/`, listed in Q1). Corrected 2026-12-21 (T-276, review R7): this line said 13.

## Q1. Commits touching viewer/, grouped by theme

Theme A. Publish-safety fixes from review W36-R (U20.15-4)
- 444206d viewer: drop the ?base= override of the media host (S3) | viewer/film.js, viewer/pictures.js
- ccc1026 viewer: strip the local cmd_file path from the 30 flight files (S4) | viewer/xp/assets/sims3d/flight_*.json (30 files)
- 65880f0 viewer: links are https only, http stays text (S5) | viewer/lib.js (+ tests/test_design_links_js.py)
- 3d081b8 viewer: home lede says the aircraft is to be built (S7) | viewer/home.js (+ tests/test_viewer_publish_safety.py)
Visitor sees: the Film and Pictures pages can no longer be pointed at another media host with `?base=`; a design link that begins `http://` is shown as plain text and not a clickable link; the home lede now reads "Designed by an AI, to be built by four students" (was "built by"). The 30 flight data files lost a path that only mattered to whoever opened them.

Theme B. Stress analysis moved into Studio
- 60e08ba viewer: stress analysis opens Studio's Stress mode; drop cae.html (S6) | viewer/cae.html (deleted), viewer/cae.js (deleted), viewer/tools.js (+ tests/test_tools_js.py)
Visitor sees: the "Stress analysis" tool no longer opens an "OpenCAE not added yet" placeholder page; it opens the 3-D viewer's Stress mode (index.html#m=stress). The hint changed from "OpenCAE Studio, not added yet" to "Stress results per part". The separate "OpenCAE Studio" entry (GitHub link, new tab) is still in the top bar.

Theme C. Reel picture (churn, net zero)
- bebf94e remove the OpenCAE bracket picture from the reel | viewer/reel/index.html, viewer/reel/img/opencae-bracket-von-mises.webp
- 11820cc Revert of bebf94e | same files
- 75ee736 (PROVENANCE only, no viewer/ file) OpenCAE picture with permission; reel code row names its source
Visitor sees: nothing different; the OpenCAE bracket picture is on reel slide 3 (reel/index.html:68) with the line "It is not our aircraft" (:70).

Theme D. Home is the landing page
- 2155e83 U20.15-6: home page is the landing page of Pages and plane studio (D170 part 1) | viewer/index.html, viewer/home.html, viewer/home.js (+ tests/test_viewer_model.py, test_viewer_static.py)
Visitor sees: opening the bare address (no `#`) of the app page now redirects to home.html (index.html:8); "Open the 3-D model" and the claims pill on home now go to `index.html#m=designs` (home.html:34, :44), not the bare index.html.

Theme E. Concept A extras tagged, ordered after the core tools, hidden for other designs
- fa547f7 Concept A extras are tagged and shown only for Concept A; hero model kept (D170, D173) | viewer/app.js, viewer/home.css, viewer/home.js, viewer/tools.js (+ tests)
- 6667d3d style the Concept A tag in the Tools menu | viewer/skin.css
- 11b189b docs: home page, tool list, Concept A extras and defaults | viewer/README.md
Visitor sees: eight entries (Simulations, Proof chain, Decision story, Pictures, Build film, Flight film, Team reel, Explorer) carry a small "Concept A" tag, hints begin "Concept A: ...", they are listed after the core tools (3-D model, Build stages, Budget, Limits, Stress analysis), and they do not appear at all when a design other than concept-a-reborn / concept-a is chosen. On the home page the numbering 01, 02, ... now runs core tools first. The Team reel entry used to show for every design; now Concept A only.

Non-viewer commits since 05a27e1 (counted for context, not detailed): BOM re-verification (96bbac8, 463461b, e04c528, 553e87e, 7f181a8; designs/concept-a, concept-a-reborn plane.yaml, baseline.json, tests), D171/D172 docs, PROVENANCE rows (231e987, 75ee736), reviews (f5fceeb, a7c399b, f72e3d3, ad68ba5, e457b79, 34ed745), plans and briefs for U20.15 and U20.16 (D173 to D176).

## Q2. Design E features on origin/main

Count: KEPT 10, CHANGED 5, REMOVED 3 (recounted from the table below, 18 rows; corrected 2026-12-21, T-276, review R7: was KEPT 11, CHANGED 4) (REMOVED items are things Tristan's fixes took away; none of Dillon's design-E look was removed). Evidence for "unchanged since 05a27e1": `git diff 05a27e1 origin/main` shows no change to home.css (line 57 only), skin.css (line 124 only), film.css, theme.js, home-first.js, xp/*.css and reel/* beyond the files named in Q1.

| Feature | Status | Evidence on origin/main |
|---|---|---|
| Palette: dark #08080a, ink #f4f3ef, magenta #ff2d8a | KEPT | viewer/home.css:5-6 (dark values), :2 (light values, mark #d1006b); viewer/skin.css:14-16, :19-21; viewer/xp/hangar-skin.css:25-30 |
| Fonts Archivo / Instrument Serif italic / IBM Plex Mono | KEPT | home.css:4 (--sans, --serif, --mono); home.html:10-12 (three font stylesheets); skin.css:8 (Archivo + Plex; no serif there); xp/hangar-skin.css:5-6, :9-12 (Archivo + Plex) |
| Capsule menu bars | KEPT | home.css:25 (.chip, .pick summary 18px radius), :55 (.dock a 99px radius, one capsule per tool); skin.css:37, :40-43 (top bar buttons, mode tabs pill 18px/15px); film.css:5 (.seg 18px); xp/xp.css:17 (.xp-tools summary, .xp-chip 18px) |
| Home model turns by itself; idle return | KEPT | home.js:53-54 (autoRotate, speed 0.6, off for reduced motion), :22 `const IDLE_MS = 5000`, :56-69 `goHome` (ease-in/out, 1.6-3.0 s swing, turn picks up over 2.5 s), :58 drag stops turn, :59 `end` starts the idle clock, :90 loop calls goHome. Pinned by tests/test_tools_js.py:207 |
| Exploded slider, labels ASSEMBLED / EXPLODED, 0.8 spread | KEPT | home.html:40 (`<span>Assembled</span>` ... `<span>Exploded</span>`, range 0-100); home.js:85 `p.out, x * 0.8`; :86 camera back-off 0.12 x (AM-374); :110 oninput. Pinned by tests/test_tools_js.py:196-197. (Visible text is "Assembled" / "Exploded"; the capital letters come from CSS, not checked.) |
| Figures row labels | KEPT | home.js:129 "Part claims failing" (value "of N, M not confirmed"); :135 "Goods, before tax" (shown only when bom total > 0 and no unpriced lines; else :136 "Parts"); :132 "Predicted mass" (from the claim whose id ends MASS-PRED); :133 "Modelled parts" fallback in grams (uses mass.json mass_g). No label reads "parts mass"; the nearest are "Modelled parts" and "Predicted mass". Unchanged by 05a27e1..main |
| Dark default | KEPT | theme.js:8-10: dark unless localStorage plane-theme is 'light'; system setting not followed. home.css:5 still has a prefers-color-scheme dark block but theme.js always sets data-theme, so it never decides. home.js:96, :108 |
| Pictures grid fix (.home-page .lead) | KEPT | home.css:44 `.home-page .lead` (scoped; the home lead block); film.css:39 `.pics .lead { grid-column: span 2; grid-row: span 2; }`. Also home.css:87 `.home-page .lead` in the narrow layout |
| Proof-chain bar offset in viewer/xp | KEPT | viewer/xp/xp.css:26-27: `html.in-hangar #proofapp { margin-top: 68px; } ... .app { height: calc(100vh - 84px); min-height: 0; }`; xp/index.html:9 adds class in-hangar |
| Three copied sections (simulations, proof chain, decision story) | CHANGED (marked, not altered) | Still in xp/index.html:169 (#decision), :846 (#sims), :1035 (#proof); tools.js:12, :13, :15 entries. Now flagged `extra: true`, hint "Concept A: ...", only for the two Concept A designs, sorted after core tools (tools.js:12-15, home.js:117). xp.js:3 still hard-codes design id concept-a-reborn |
| Team reel | CHANGED | tools.js:19 now `only: A, extra: true` (was available for every design at 05a27e1). Reel files unchanged (reel/index.html, reel.css, reel.js, reel3d.js; OpenCAE picture kept, reel/index.html:68) |
| Tool list entries | CHANGED | 14 entries in tools.js:8-21: model, build, bom, limits, sims, proof, stress, story, pictures, film, fly, reel, explorer, cae. Links outside the hangar: explorer (tools.js:20, DBF-Combined Pages site, `external: true`) and cae (tools.js:21, OpenCAEModel repo on GitHub, `external: true`), both drawn in the top bar (home.js:119). Everything else stays inside. Changes: stress now index.html#m=stress&d={d} (tools.js:14); extras sorted last and tagged (home.js:117-118, skin.css:124, home.css:57, app.js:159) |
| Home page lede | CHANGED | home.js:17 "Designed by an AI, to be built by four students." Pinned by tests/test_viewer_publish_safety.py:28-29 |
| Landing behaviour | CHANGED | index.html:8 redirect; home.html:34, :44 targets `index.html#m=designs` |
| Corner plus marks stay removed | KEPT | no corner / plus rule in home.css, skin.css, film.css, xp/xp.css, xp/hangar-skin.css, reel/reel.css (grep for plus, crosshair, corner finds none; reel.css `.tl li::before` squares at :130-131 are timeline markers, not corner marks). Not looked at in a browser |
| cae.html and cae.js | REMOVED | deleted by 60e08ba (no references left under viewer/, tests/, docs/; `git grep` found only plans/reviews text) |
| `?base=` override of the film and picture host | REMOVED | film.js:21 `idx.base + p`; pictures.js:17 `list.base + p.src` |
| http:// design links as clickable links | REMOVED | lib.js:46 regex now `^https:\/\/` |

Note on "Open the 3-D model" bar: home.html:44 kept with href changed (see Theme D).

## Q3. Main versus Dillon's verbatim requests

1. AM-378 (2026-12-17), Dillon: "add a place for open CAE to go once it is added". Reading recorded: its own menu entry and page in the hangar look that says plainly it is not added yet. Main: cae.html and cae.js deleted (60e08ba); the "Stress analysis" entry now opens Studio's Stress mode (tools.js:14); only an external "OpenCAE Studio" GitHub link remains (tools.js:21). The placeholder page he asked for no longer exists. Tristan's review (reviews/2026-12-18-w36.md, S6) gave the reason: Studio already has a Stress mode. Contradiction in wording; the review treats it as a fix.
2. AM-386 (2026-12-17), Dillon: "fix the 3d viewer showing the old numbers and add the missing file". Reading: hangar data for concept-a-reborn should match D-286 (1.9788 kg, 114 claims, $1,982.94). Main: designs/concept-a-reborn/claims.yaml is "imported ... from DBF-Combined @ a77e7de4"; its CALC-A-MASS-PRED output is 1.9625 kg (basic 1.71424 x growth 1.1174 + 0.032 x 1.47); 115 claim nodes, 88 with parts; BOM total in the viewer data $1,421.16 (test-pinned). So the home figures show 1,963 g predicted mass, "of 88" part claims, and $1,421 goods, not 1.9788 kg / 114 / $1,982.94. The review itself flags this as F7 (reviews/2026-12-18-w36.md). The missing file concepts.js is present (viewer/xp/data/concepts.js).
3. AM-329 (2026-12-16), Dillon: only the Concept A (Explorer) and OpenCAE entries "should [be] the only items that directly link to the outside sources, everything else should be formatted the same throughout". Main: still exactly two external entries (tools.js:20-21). Not contradicted.
4. AM-364 / AM-365, Dillon: "build it into the hangar and update all of the subsections to match". Main still matches for existing pages. The tool menus on Film, Pictures and the Explorer sections (film.js:18, pictures.js:14, xp/xp.js:11) list tools via `toolsFor` without the new sort or "Concept A" tag that home.js and app.js apply. A visitor sees the menus ordered and tagged differently by page. Not a contradiction of a stated request; a consistency gap against AM-329 "formatted the same throughout". Read from code, not run.
5. Nothing found against AM-315 to AM-317 (pill), AM-327 and AM-349 to AM-356 (reel text), AM-368 (larger model), AM-369 / AM-377 (slider, spread), AM-374, AM-375 (proof chain bar), AM-379 / AM-381 (idle return), AM-382 (plus marks), AM-389 (dark default), AM-391 (pictures grid).

Count of contradictions found: 2 (AM-378, AM-386) plus 1 consistency gap (item 4).

## Q4. Broken or half-finished (all read from code, not run)

- Stale comments: viewer/xp/hangar-skin.css:1-2 says the skin is "Active only when the page is opened with ?skin=hangar, which the hangar's frame.html adds"; there is no frame.html in the repo (git ls-tree) and xp/index.html:9 adds the class unconditionally. Review S8 notes frame.html was removed in e3d87f5. Cosmetic.
- Review follow-ups not yet done in code (reviews/2026-12-18-w36.md "Follow-up (ledger)"): F1 (~14 string-presence tests in tests/test_tools_js.py:84-221 pin text, not behaviour; for example :196-197 and :207 assert source strings, so they would pass on a page that does not render); F2 (viewer/home-first.js writes sessionStorage HTML into the page; same-origin Pages sites could inject markup); F3 (mp4 LFS rule; xp/viewer.js, 817 lines, imported but never started); F5 (no SRI on font CSS from jsDelivr: home.html:10-12, xp/index.html:16-17); F7 (reel numbers 114 claims / $1,982.94 / 137 parts come from DBF-Combined, home shows hangar data). Whether each is still open on main was not re-verified beyond the files above.
- Dead links to removed pages: none found. `git grep cae.html cae.js` over viewer/, tests/, docs/, README.md, PROVENANCE.md, .github returns no live reference (only plans/ and reviews/ text). tests/test_viewer_publish_safety.py exists to pin the `?base=` removal.
- Tests pinning removed behaviour: none found that reference cae.html or `?base=`; tests/test_tools_js.py:87 pins the new stress href. Not run.
- Hard-coded design id in the copied sections: xp/xp.js:3 `D = 'concept-a-reborn'` (menu links from the Explorer sections always point to concept-a-reborn, even when the visitor came from `concept-a`). Read from code.
- xp/proofs/data/graph.js still carries old claim text ("Predicted mass <= 1.470 kg (D-208 ...", graph.js:694); the claims page in viewer/xp is a copy of an older DBF-Combined build (readable.js:2 "generated 2026-12-11"). Not Tristan's change; stale copy.

## Q5. Does designs/concept-a-reborn match the figures row (numbers only)

Could not run `plane build-index` (core/hangar imports trimesh and other packages not installed; I did not install anything). Values read from files:
- mtow_g: 1979 (designs/concept-a-reborn/plane.yaml:21; comment "params-A.json req.mass_gate_kg 1.47 kg").
- mass_g that core/hangar/index.py would write into index.json ("mass_g": mp["mass_g"], index.py:306) is the sum of the modelled parts; designs/concept-a-reborn/baseline.json quotes "1714 g aircraft" in T1.point_mass_location, so the modelled parts mass is 1714 g (a text example, not a recomputed number).
- Home "Predicted mass" figure (home.js:131-132) takes claim CL-A-MASS-PRED: calculation output m_kg 1.9625317759999998 (claims.yaml; inputs basic 1.71424, growth 1.1174, overrun 0.032, gate 1.47) => "1,963 g" displayed if recomputed with these inputs (my arithmetic: 1.71424 x 1.1174 + 0.032 x 1.47 = 1.96253). Whether the hangar's own recompute gives the same was not run.
- BOM total: 1421.16 USD, mvp 1421.16, reusable 888.18, consumable 532.98, remaining 578.84, cap 2000, 57 rows, unpriced [] (tests/test_build_index_design.py:164-172; also concept-a: tests/test_concept_a_reimport.py:12 1268.82). Home shows "Goods, before tax $1,421 of $2,000" (home.js:135).
- Claims count: claims.yaml has 115 claim nodes, 88 of them with a `parts` list (my regex count on the file; the viewer's claims.json keeps only claims with parts, index.py:243-264). Home figure "Part claims failing N of 88" with N not determinable without running the recompute; baseline.json lists T9 SKIPs (CL-A-STALL-PRED, horn coupon claims) and T8 BOM verification FAILs (avn-007, avn-012 have no BOM line; b04, g02, g03, g04, r01, r05, r11, r13, r14, t10, w04, w05, w06, w09 not verified or stale).
- For comparison only: DBF-Combined CLAUDE.md gives 1.9788 kg predicted, BOM $1,982.94, 114 claims.

## Sources opened (this run)

All via git against the local clone of dbf-hangar (origin/main 378d740 after one `git fetch origin`), no web pages:
- `git log 05a27e1..origin/main` (full and --stat for viewer/), `git diff 05a27e1 origin/main -- viewer ...` (home.js, home.css, home.html, index.html, tools.js, skin.css, app.js, lib.js, film.js, pictures.js, README.md, reel/index.html), `git diff --stat`.
- origin/main files: viewer/home.js, tools.js, theme.js, home.html, home.css, skin.css, film.css, xp/xp.js, xp/xp.css, xp/hangar-skin.css, xp/index.html (head, header, section ids), xp/app.css, xp/explorer.css, xp/proofs/embed.css, reel/index.html, reel/reel.css; tests/test_tools_js.py, test_viewer_static.py, test_viewer_model.py (grep), test_build_index_design.py, test_concept_a_reimport.py, test_concept_a_param.py (grep), test_viewer_publish_safety.py (grep); core/hangar/index.py (lines 225-262 and grep); pyproject.toml; designs/concept-a-reborn/plane.yaml, baseline.json, claims.yaml, CHANGELOG.yaml; reviews/2026-12-18-w36.md (lines 86-100, grep); plans briefs U20.15-4 (grep).
- DBF-Combined docs/spec-amendments.md lines 3299-3925 (AM-315 to AM-392), minus push-only entries.
