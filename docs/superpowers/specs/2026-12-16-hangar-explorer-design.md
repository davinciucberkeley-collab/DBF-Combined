# Concept A Explorer into the hangar: plan for approval (2026-12-16)

Status: direction A chosen and go-ahead given by Dillon 2026-12-16 (AM-301, AM-302): approach 2, mockups of A first, the conductor picks the strongest and builds on; film re-render authorized; UI pass 1 kept. Nothing is pushed.
Source of the request: Dillon, 2026-12-16 (AM-294 to AM-302, verbatim in `docs/spec-amendments.md`).

## What was asked

- Bring everything in the Concept A Explorer (`redesign/site/`) into the hangar viewer (`../dbf-hangar/viewer`), as a
  separate tab or built in.
- Concept A is the default design in the hangar.
- The build film can be watched from the hangar.
- A landing page that is easy to navigate and looks professional.
- Easy switching between tools (Explorer, build film, OpenCAE, reel), with room for more.
- Less text, more diagrams; everything realistic.
- Several audits and a comparison with professional sites; several mockups to choose from.
- Use the impeccable, web-design-guidelines and superpowers skills; use the DESIGN.md collection at
  `github.com/voltagent/awesome-design-md` as a design reference.
- Plan first.

## Where things stand (facts, checked 2026-12-16)

- Branch `std/dillon-ui` (local, from `std/dillon-consolidated`, which holds PRs 17 to 22). Nothing pushed.
- One uncommitted change on it: `viewer/style.css` "UI pass 1" (contrast, four type sizes, focus rings, hit targets,
  47 lines added, 32 removed). Made before "make a plan first"; not yet looked at in the browser. Kept or dropped at
  Dillon's word.
- Hangar viewer: one page (`index.html`, 79 lines), modes Design, Analysis, BOM/Budget, Build, Ledger, Compare. The
  default design is the first in the index (the Cessna). No landing page. The reel is at `viewer/reel/` (11 MB).
- Explorer: one page with these groups: aircraft (stage, how it flies, how it is built, pictures), decision (morph
  chart, concepts, trade, risks), team, subsystems, status, BOM, build guide (10 stages), structures (hub stress),
  simulations (flight, landing, linkage replays), proof chain (114 claims), documents and bibliography. Its assets are
  128 MB, most of it film and replay files.
- Overlap already in the hangar: 3-D model, parts, BOM with verified prices, build stages, claims with numbers,
  joints. Not in the hangar: films, pictures, decision story, simulations and replays, hub stress view, build guide
  text, proof chain view, documents.
- OpenCAE Studio (`tools/opencae-studio/`) is a desktop program, not a web page. A hangar link can open its page on
  GitHub or its results, not the program itself.
- Benchmark and audit of the hangar viewer: `knowledge/hangar-ui-benchmark-2026-12-16.md` (11 pages opened, 23 gaps,
  3 options).
- The hangar is Tristan's repo. He merges. Viewer code may be edited on our branch (AM-165). Designs change only
  through `plane design set`. Each commit touches one area.

## Approaches

**1. Link out (smallest).** Landing page and a tool switcher in the hangar; every Explorer item opens the existing
public Explorer page at the right section. Cost: about 1 day. No large files enter the hangar. Weak point: two looks,
two sites; "incorporated" only in name.

**2. Hybrid, in stages (recommended).** Landing page and tool switcher first. Then the content the hangar does not
have comes in as hangar pages in its own look, heaviest value first: films, pictures, simulations, decision story.
Film and replay files stay where they are and are streamed from the public DBF-Combined page, so the hangar repo does
not grow by 128 MB. What the hangar already shows (model, BOM, build stages, claims) is not duplicated. Cost: about
1 day per stage, 5 stages. Each stage is one reviewable commit set, so Tristan can merge part of it.

**3. Full port.** Every Explorer section rebuilt as a native hangar mode reading hangar data files. Cost: weeks; needs
new index builders in `core/` (Tristan's area) and new design data. Best end state, but too large for one branch and
it changes his code.

Recommendation: 2. It gives the landing page and switching at once, keeps each step small enough to review, and
leaves 3 open for later.

## Stages (approach 2)

| # | Stage | What Dillon sees | Touches |
|---|---|---|---|
| 0 | Audits and mockups | Audit report; 3 landing-page mockups to choose from | no hangar code (mockups are throwaway files) |
| 1 | Landing page, tool switcher, Concept A default | Opening the hangar shows the chosen landing page; one menu switches between Hangar, Films, Simulations, Reel, Explorer, OpenCAE page | `viewer/index.html`, `app.js` (default design, 1 rule), new `viewer/home.*` |
| 2 | Films | Build film with its 10 stage clips and the flight film, playable in the hangar | new `viewer/modes/film.js` or page; files streamed |
| 3 | Pictures and diagrams | The 15 current pictures; diagrams in place of text where a figure exists | new page; pictures copied (about 1.5 MB) |
| 4 | Simulations | Flight, landing and linkage replays; CG figure; hub stress | new page; replay files streamed |
| 5 | Decision story and documents | Morph chart, concepts, trade, risks as diagrams with short captions; document list | new page |

After each stage: hangar tests, browser check in light and dark and at phone width, the web-design-guidelines audit
and the impeccable detector on the changed files, one independent reviewer, then a local commit. No push without
Dillon's go.

## Stage 0 in detail (the only stage proposed to start now)

1. Audits of the current hangar viewer: web-design-guidelines rule check; impeccable audit and critique; the benchmark
   already done. One report: `docs/audits/2026-12-16-hangar-ui-audit.md`.
2. Design references: read 4 to 6 DESIGN.md files from the collection that fit an engineering product (candidates:
   Linear, Vercel, SpaceX, Apple, BMW, GitHub); record which patterns are borrowed and why. No look is copied whole.
3. Product context for impeccable (`PRODUCT.md` for the hangar surface) written from what Dillon has already said;
   kept in DBF-Combined, not in the hangar repo.
4. Three landing-page mockups, each a real page with the real pictures and numbers, different in kind, not only in
   colour:
   - A "Hangar floor": the 3-D aircraft is the page; tools sit around it as a quiet rail.
   - B "Mission brief": one picture, six key numbers as small diagrams, tool cards below.
   - C "Film first": the build film leads; the page reads as a sequence from design to build to test.
   Each in light and dark, desktop and phone, sent as screenshots and openable in the browser pane.
5. Dillon picks one (or parts of several). Then the design for stage 1 is fixed and built.

## Goals, non-goals, anti-goals

- Goals: one place for the team to see Concept A; professional look; fast switching between tools; figures over text;
  every number from its source file.
- Non-goals: changing how Tristan's modes behave; moving large files into the hangar; replacing the Explorer (it stays
  as it is until the hangar covers it).
- Anti-goals: a generic template look; invented numbers or pictures; a second copy of data that can drift from the
  design files.

## Open points for Dillon

1. Approach 1, 2 or 3.
2. Keep or drop the uncommitted "UI pass 1" stylesheet change.
3. OpenCAE: is a link to its page and results enough, or is something else meant?
4. Film re-render: the hangar would show the current film, whose end card and three chapter titles are out of date
   (F26). Show as is, or re-render first (needs his go)?
