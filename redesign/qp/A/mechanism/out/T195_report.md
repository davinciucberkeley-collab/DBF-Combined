# T-195 team highlight reel

Files: `redesign/site/reel/index.html`, `reel.css`, `reel.js`, new `img/hangar-site.webp`, `img/hangar-site-dark.webp` (screenshots of the public Hangar site, 2026-12-09), `img/opencae-bracket-von-mises.webp` (104 KB re-encode of `tools/opencae-studio/docs/images/bracket_von_mises.png`). Evidence in `T195_data/`: `sources.md`, `check_output.txt` (61 PASS, ALL OK), `browser_check.js`, `shoot_hangar.js`, `reshoot.js`, `shots/` (every slide, light and dark, 1920x1080 and 390x844). Note: `T195_data/README.md` was not present, so the brief and `team_facts.md` were the only inputs.

## Slide order (12 slides, autoplay about 3 minutes: 8+11+11+12+18+16+20+22+18+20+14+14 = 184 s)
1. Title (team). 2. Tristan, DBF Hangar. 3. Vaibhav, OpenCAE. 4. James, agent standards. 5. Dillon, concept A tooling (old slide 8, includes the DaVinci line). 6. How it flies. 7. How we got here. 8. The build. 9. Inside. 10. Proved before built. 11. Budget. 12. What is next, with the closing credit line.
Concept A slides 6 to 12 are unchanged except the kicker now starts "The aircraft:" (slide 12 keeps "What is next") and the slide-5 title and kicker.

## New slide words, picture, sources
- 1 Title: kicker "DBF VTOL team"; h1 "An aircraft designed with AI agents, built by students"; "Concept A: a scaled quad tailsitter VTOL." "Designed by Claude, built by the students." Picture a-hero-iso (unchanged). Source CLAUDE.md line 25 (AM-008).
- 2 Tristan, "DBF Hangar": "One design format, command line and viewer for any aircraft." "Rehearsal: a 1:10 Cessna 172, 0 failing checks in 51 min." Picture: screenshot of the public site (loaded, HTTP 200, title "Plane Studio", no page errors), caption "The public Hangar site, Cessna 172 page, as loaded 2026-12-09. The page shows its own current check state." Source: team_facts.md; viewer modes in the picture (Design, Analysis, BOM/Budget, Build, Ledger) agree with `git -C ../dbf-hangar ls-tree origin/main viewer/modes/` (origin/main 7343caf, 2026-12-08). The "since then" items were not used on the slide (no space); the gate flip is on origin/main as merge 8d32dfe (2026-12-07, "the 12-08 blocking flip").
- 3 Vaibhav, "OpenCAE": "Import a CAD file, fill one parameter sheet, press Run all." "Mass, propulsion, FEA, CFD, hover sim and requirement checks, with a command line for agents." Picture: OpenCAE Studio bracket von Mises stress example, caption says it is an example and not the aircraft. Source: team_facts.md (Vaibhav's card). `docs/validation/` does not exist in this repo, so only the tools/opencae-studio images were considered.
- 4 James, "Agent standards": "Six fixed roles, cheapest model first." "James also made the weekly updates page that tracks each member's tasks." Six role names, each with one shortened purpose line from agents-v0.2.md lines 20-25. No picture (typographic slide, as briefed). Sources: team_facts.md; agents-v0.2.md; CLAUDE.md (cheapest tier first).
- 5 Dillon, "Concept A tooling": same three screenshots and strip as before.
- 12 closing line: "Tristan: DBF Hangar. Vaibhav: OpenCAE. James: agent standards and weekly updates. Dillon: concept A."

## Checks
1920x1080 and 390x844, light and dark: 0 page errors, 0 failed or 4xx/5xx requests (cancelled .mp4 filtered), 0 broken images, 0 overflow, no text under 16 px (desktop) or 12 px (phone). ArrowRight, ArrowRight, ArrowLeft moves one slide each; build stages 1 to 10 play; build video paused off-screen; autoplay advances, stops on keyboard use, stops at slide 12; reduced-motion checks pass. Counter and progress bar use 12. After reading the screenshots I changed two things once: Hangar frame to 16:9 (larger picture) and a larger closing credit line; re-shot slides 2 and 12 (0 overflow). Playwright was used from an existing install outside the repo (NODE_PATH), nothing installed. Server on 8767 left running.

## Weak points
- The Hangar screenshot shows the live page state: tag "rejected" and one FAIL ("Bill of materials line not verified: 17 lines"), next to a slide line that says "0 failing checks in 51 min". The caption says the page shows its own current state, but a viewer may read it as a contradiction. Tristan should say which view or design to show (or whether the 51 min run's result is a different state).
- The OpenCAE picture is a generic Studio example (L-bracket), not the drone dashboard; the repo has no drone-pipeline screenshot among the files looked at.
- James's slide has no picture; "tracks each member's tasks" came from the brief, not from his card.
- Slide 5 still says "DBF Hangar viewer: concept A is being moved in", partly overlapping slide 2; not changed (existing content).
- The Tristan "since then" claims were verified but are not on the slide.

## What teammates should confirm
- Tristan: the sentence "One design format, command line and viewer for any aircraft", the 0 checks / 51 min figure with the wording "Rehearsal", and whether the public Cessna page is the right picture.
- Vaibhav: that "press Run all" and the pipeline list are current, and whether he wants a drone-dashboard screenshot instead of the bracket example.
- James: that the six role lines are fair shortenings, "cheapest model first", and that the weekly updates page "tracks each member's tasks".
