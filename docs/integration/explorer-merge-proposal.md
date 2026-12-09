# Proposal: concept A Explorer into the hangar viewer, in stages

For Tristan and Douglas, from Dillon. 2026-12-09. Status: DRAFT, not sent.
Background and evidence: `knowledge/explorer-into-hangar-2026-12-09.md` (options, sizes, file references) and `docs/audits/2026-12-05-interface-audit.md` (what maps where). EST = estimate.

## Where this stands (2026-12-09, AM-165)

- **Confirmed by Dillon:** one viewer with modes added in stages is what Douglas wanted.
- **Confirmed by Dillon:** the hangar is a shared repo and the viewer code may be edited by all of us. So this is a plan we are starting on, not a request for permission. Stage 1 is being built on a local branch; pushes and pull requests go through Dillon.
- **Stage 1 state (2026-12-09):** built on the local hangar branch `design/concept-a-reborn/bom-budget-mode` (viewer commits 6345bf9, c324da0; core commit a64c583, made with Dillon's permission: the index builder now writes the BOM lines and budget into the viewer data). The BOM tab shows 57 priced lines, flags, part links and the goods total $1,408.12. Not pushed. Open: table width in the side panel; tax, shipping and reserve are not in the hangar data.
- **Stage 2 state (2026-12-09, AM-169):** Dillon chose our own step file with all 77 steps, bench steps included. Built on the local hangar branch `design/concept-a-reborn/build-sequence-mode` (14bb0bf data file `designs/concept-a-reborn/build-sequence.json`, 984d315 core line that ships it, e1c8195 Build tab). The importer and the check rules are untouched. Not pushed. Open: bench steps are shown in place on the aircraft; no insertion motion; the hangar's own 49-step list still has six duplicated ids (code read, check not run).
- **Correction (2026-12-09, later):** stages 1 and 2 as built here are NOT to be pushed. The hangar main (fetched late) already has a BOM / Budget mode and a Build mode by Tristan (2026-12-07 / 12-08); our local tabs were built on a stale base, conflict with main and would shadow its data files. Comparison and options: `knowledge/hangar-main-vs-our-viewer-work-2026-12-09.md`. This plan's stage 1 and stage 2 rows need rewriting once Dillon and Tristan choose what of ours is still wanted.
- **Still for Tristan:** the four questions at the end, and a review of each mode before it merges.

## Why this route

In the 2026-12-02 meeting the goal was one studio with different modes, going from a couple of tools to one, with fewer interfaces to keep up (transcript [46:19], [24:16]). The BOM and a budget view tied to each part were asked for inside the plane viewer ([37:59]). The hangar was agreed as the shared tool, each person on their own branch ([55:38]).

So the merge is about one viewer, not one repository. Two shortcuts do not meet that:
- **Copying the Explorer into the hangar site** keeps two interfaces behind one address. It also adds 153 MB (88 MB is video) to a repo whose history is 36 MB today.
- **Only linking to it** keeps two interfaces.

A full rebuild in one go is 4 to 8 builder-weeks (EST) and about half the Explorer has no place in Plane Studio yet. Stages get the same result without a long period where nothing is visible.

## Stages

| Stage | What lands in Plane Studio | What it needs | Explorer page retired |
|---|---|---|---|
| 0, now | A link from the hangar to the public Explorer (https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/). The design data is already there: pull request 16. | One link (Tristan). No code from us. | none |
| 1 | **BOM and budget mode.** Prices, quantity, order group and verified / estimate flag per line; total against $2,000; click a line to highlight its parts, click a part to see its line. | The BOM tab today shows parts and mass, not prices. The import already carries the BOM lines (57 costed). Needs price fields shown, and the team total (tax, shipping, reserve: $1,982.74) beside the goods total ($1,408.12). | BOM |
| 2 | **Build sequence.** The 77 build steps played in the 3-D viewer, step by step. | The hangar's assembly sequence has 49 steps against our 77 (counted 2026-12-09 at 87f188d; the 67 quoted earlier was an older import): the import drops our 16 bench steps and folds 13 marker steps into notes. Reconcile first; options in `knowledge/build-steps-67-vs-77-2026-12-09.md`. The film stays a linked video, not in git. | Build guide (steps) |
| 3 | **Claims and proof chain.** Each claim with its value, limit, margin and what it depends on. | Shares its source with the requirements tracker. The 10 failing claim checks need the core calc update first (PR 16 description), or the hangar shows 10 failures where our chain shows 0. | Proofs |
| 4 | **Simulation replays.** Flight and landing runs. | No player exists yet. Do it together with Vaibhav's simulation mode so there is one. | Sims |
| 5 | Drawings, written build guide, bibliography, decision record. | No place yet; simplest as documents attached to the design. | the rest |

Each stage is one pull request. A page leaves the Explorer in the same week its mode merges, so the count of interfaces goes down, not up.

## Who does what

- **Dillon (with Claude):** builds each mode on a branch of dbf-hangar; keeps producing the design data (`tools/refresh.py` here, then the hangar import); removes the Explorer page when its mode lands.
- **Tristan:** built the viewer and owns the core code. Reviews each mode; says which data fields a mode should read and where large media live; makes the core calc update for the 10 claim checks.
- **Vaibhav:** stage 4 shares his simulation mode.
- **James:** stage 3 shares the requirements source.

We keep to the hangar rules: a commit changes `designs/` or `core/`, not both; thresholds only in `standards/`; no edits to plans, ledger, reviews or PROGRESS.

## What we need to know from Tristan

1. Is a new mode a file in `viewer/modes/` plus fields in the generated design data, or do you want another pattern? There is no written guide for adding a mode.
2. Can a design carry its own links and documents (a link field in `plane.yaml`)? None was found.
3. Where should video and images live? The hangar's large-file rules cover models (glb, stl, step), not mp4, png or webp.
4. Who runs the import after a design change, and how often? It has been run from Dillon's side three times so far.

## What this does not decide

- Dates. Stage 1 size: about 2 to 4 days of build and review (EST, not measured).
- Whether the public Explorer stays up after the last stage.
- Anything about the aircraft design.
