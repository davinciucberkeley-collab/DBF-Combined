# Overnight log, 9 to 10 December 2026

What was done while Dillon was away, in the order it finished. Nothing was pushed, ordered, deleted, simulated, re-rendered or imported into DaVinci.

| # | What | Result | Where to look |
|---|---|---|---|
| 1 | Step file wired into the refresh script (T-186) | The 77-step build sequence file is rebuilt by `tools/refresh.py` with the other pages. Running it twice gives the same file. It reports that the hangar copy is behind and does not write there. | `tools/refresh.py` (target `build_sequence`), `redesign/qp/A/mechanism/out/T186_data/refresh.log` |
| 2 | Our concept A data against the hangar's main, line by line (T-184) | The hangar's main still holds the older 0.90 m, 1.918 kg design (131 components, now 139). 58 BOM lines compared: 42 same, 5 differ in wording only, 11 really differ. Ours is right on 9 of the 11 (4 of those could not be read on Amazon or Zoro and need a human look); main is right on 2. Main's build-step text differs from the current design in 11 places. | `knowledge/concept-a-hangar-data-differences-2026-12-09.md` |
| 3 | Explorer features against the hangar's main (T-188) | Main already has Design, BOM / Budget, Build, Analysis and Ledger modes. Tristan's own plan drops or links out the renders, FE maps, clips, proof graph and replays. Missing and worth building: a links field per design, a verified marker on BOM lines, claim detail in the inspector, joints, the per-wire table, mass by subsystem. | `knowledge/explorer-features-vs-hangar-main-2026-12-09.md` |
| 4 | Independent review of the DaVinci part builds (T-185) | Every reported number reproduced. 0 critical, 5 major, 12 minor findings, all about wording that claimed more than the evidence shows. Derived tally: 11 parts pass, 3 pass only with faceted circles, 1 misses, 1 extents only, 1 stays a STEP file. | `docs/audits/2026-12-09-T171-T181-davinci-review.md` |
| 5 | DaVinci report wording corrected (T-191) | 5 major and 6 minor findings fixed; 5 minor left with reasons; no number changed. | `redesign/qp/A/mechanism/out/T191_report.md` |
| 6 | Highlight reel, first draft (T-187) | 9-slide slideshow page from existing media. Loads with no errors at projector and phone size. | `redesign/site/reel/index.html`, `redesign/qp/A/mechanism/out/T187_report.md` |
| 7 | Weekly updates card | Updated with items 2 to 6. | the weekly updates artifact |
| 8 | 2 Dec meeting transcript checked for missed tasks (T-193) | 43 asks listed: 8 covered, 18 partly, 8 not covered, 9 someone else's. Top gaps: (1) the reel asked for is a combined TEAM reel and an online studio by about 16 Dec, ours covers concept A only; (2) first orders in 2 to 3 weeks against Order 1 on hold, and Douglas's offer of other teams' money for a second airframe is not picked up anywhere; (3) one shared source for requirements, updates and claims: nothing links our requirement ids and proof graph to Tristan's tracker. Also uncovered: the NTOP talk, the MEng exam presentation in Jan or Feb, the API guide and design status as viewer sections. Speaker names are inferred. | `knowledge/meeting-2026-12-02-missed-tasks.md` |
| 9 | Highlight reel, second pass (T-192) | Bigger pictures on the design-history slide; the ten build clips now open on parts moving instead of a title card; the tools slide has real screenshots of the Explorer, build guide and proof chain; dark mode, autoplay and reduced motion checked; no text under 12 px on a phone or 16 px on a projector. Known limits: only two design pictures exist (no images of concepts B, D2, T in the repo); clip seeking needs a web host that supports range requests (GitHub Pages does; Python's simple local server does not, there the clips start at their title card). | `redesign/site/reel/index.html`, `redesign/qp/A/mechanism/out/T192_report.md`, screenshots in `T192_data/shots/` |
| 10 | BOM: two stale prices corrected (T-189, D-284) | ESC 45.66 to 46.11 and receiver 23.08 to 22.83 (both read on the vendor pages 9 Dec). Goods 1,408.32; total $1,982.96 of $2,000; margin $17.04; one-aircraft reserve $365.51; Order 1 $925.76 (still on hold). 0 failing checks of 114. The damper fluid page (R12) shows Back Order, price unchanged. Left: README.md still shows an older '+30 %' figure. | `redesign/qp/A/mechanism/out/T189_report.md` |
| 11 | Hangar feature 1: verified marker on BOM lines (T-190) | Local branch `std/dillon-bom-verified` on Tristan's current main, two commits (one core, one viewer), not pushed. Each BOM line shows verified or '-', with '40 of 55 lines verified'; one bad price no longer blanks the view. Totals unchanged ($1,418.57 on main's data). New tests pass; the 13 failures in the fast suite also fail on main. To agree with Tristan before a PR: the '-' wording and the field name `unverified_count`. | `redesign/qp/A/mechanism/out/T190_report.md` |

## Decisions sent to the advisor (AM-211)

**1. Mark the build film as current without re-rendering?** The price correction changed two files the film target lists as inputs (`params-A.json`, `proofs/claims.a3_program.json`), so `tools/refresh.py --check` reports the film and the Explorer page as out of date, and the push check will reject a push. The film draws no prices or totals: it reads values through `param_value` and `claimval` (`render_build_a.py:330, 653-658, 678, 2771, 2955`) and its shot files use only box, cad3d, mass, mission, req and sim keys and the stall claim. Advisor's answer: DO NOT ACCEPT overnight. Accepting a film without a render is recorded as Dillon's call (`docs/audits/2026-12-05-refresh-fixes.md:39`), there is no precedent for it, and waiting costs nothing because the push is his. What I did: nothing; the film stays marked stale.

Before pushing in the morning, if you agree the film is unaffected, run these three, then push:

```
python -I tools/refresh.py --accept film
python -I tools/refresh.py
python -I tools/refresh.py --check
```

Outcome (2026-12-10): Dillon said to mark the film as current (AM-218); `--accept film` run, no render.
