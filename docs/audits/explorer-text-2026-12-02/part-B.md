# Explorer text pass, part B (hand-written pages + stale values), 2026-12-01

Files edited: `redesign/site/app.html` (outside generated regions), `redesign/site/make_replays_view.py` (replay intro and two captions only). Regenerated with `make_sims_view.py` then `make_index.py`. Not committed.

Checks run: `python -I tools/explorer_text_check.py check docs/audits/explorer-text-2026-12-02/before-B.json` -> exit 1, because of the stale-value replacements listed under P1 (every LOST token is deliberate). `make_index.py` ran clean. `python -I tools/ledger_audit.py`: 0 errors.

## P1: LOST tokens, all deliberate replacements

| Page | old -> new | Row / reason |
|---|---|---|
| decision | 1.918 kg (x4) -> 1.920 kg | staleness.md Decision rows 451, 426/471, 458, 455 |
| decision | 1,674.7 g -> 1,676.1 g | row 451 |
| decision | -30.5 % -> -30.6 % | CL-A-MASS-PRED, row 451 (with the 1.920 kg value) |
| decision | 194.2 s (x2) -> 193.7 s | rows 455, 458 |
| decision | "14 claims FAIL" -> 13; elevon pitch use "0.71 vs 0.60" now PASS at 0.58 (old values kept as "was ...") | row 455 |
| decision | about $1,014 with three elevon servos -> $953.76 (ORDER-1.csv, D-262); "is approved" -> "goes for approval 1-4 December (T-093)" (CLAUDE.md) | row 466 |
| decision | a_assembly 2026-11-30 / D-262 and collide_glb_a re-run 2026-11-30 / D-264 -> 2026-12-01, D-266 wing-core restoration, D-267 | row 461 (the two "30" and D-264) |
| decision | "$1 779 · $221 left (+$100 at +30 %)" -> "$1,997.94 · $2.06 left (D-262)" (tokens 779, 221, 100) | extra: constraint C1 contradicted the BOM; not in the audit table |
| decision | "35 of 35 build steps" -> "67 of 67 build steps" (token 35 x2) | extra: constraint C6, build is 67 steps |
| subsystems | 1641 g (x8) -> 1,671.3 g; card percentages recomputed (wing 18, fins 13, cage 14, propulsion 23, power 17, avionics 4, mechanisms 3, harness 6 %; tokens 15, 24, 4) | row 1189-1196 |
| subsystems | Harness card 68.7 g -> 99.0 g | extra: viewer-data.json harness parts sum to 98.98 g; the 8 cards now plus 27.8 g lumped = 1,671.3 g |
| subsystems | "+-10 mm pack trim" (token 10) -> "pack travel 6 mm forward / 29 mm aft (D-267)" | row 1193 |
| subsystems | "rebuilt 2026-12-02" -> "2026-12-01 local, 2026-12-02 UTC" (both dates kept, nothing lost) | row 1186 |
| aircraft | "re-rendered 2026-11-30, AM-078" -> "audited 2026-11-30, AM-078; re-rendered 2026-12-01, AM-084" (nothing lost) | build intro row (Build, app.html ~365) |

Decision page also: sh-meta now "updated 2026-12-01 (D-262 to D-267)" (row 444); "(at selection)" added to C1-C8 and the first actions (row 427); lifeboat bullet notes "withdrawn 2026-11-19 (AM-008)" (CLAUDE.md).

## P2: long paragraphs (checker, > 300 chars), pages edited

Before 14,521 chars (aircraft 1,920, decision 2,130, team 310, subsystems 723, bom 457, build 5,406, structures 3,272, docs 303); after 5,299 (team 310, build 4,989): -63.5 %. Remaining: the team K09-L history paragraph (inside `<details class="hist">`, kept complete) and the 12 paragraphs of the generated build guide and drawings (not editable here). Sims also fell 1,335 -> 0 via make_replays_view.py. Excluding the generated build guide the edited hand-written pages fall to 310 chars.

## P3

`make_index.py` clean. Generated regions compared before/after: build-guide, proof-embed, drawings, morph-sketches and the GA block are byte-identical; the sims-view region changed only through `make_sims_view.py` (replay text from make_replays_view.py).

## P4: staleness.md rows in scope

- Decision: all 8 rows fixed (above).
- Subsystems: Power card, caption stamp, denominators fixed; "predicted 1.920 kg" row was already right.
- Build (intro only): re-render date fixed. The weigh-in / hold-point rows are in the generated build guide (already current: 1.920 kg, 19-31.35); skipped as briefed.
- Team: rebuilt for concept A (four students from CLAUDE.md "Team"; six agent roles from agents-v0.2.md; no student duties invented); K09-L roster is in `<details class="hist">`.
- Docs: new "Concept A documents" section first (CHANGE-LOG, qp/A files, analysis-records, audits, agent standard); K09-L cards, sources and footers labelled "record". The footer long paragraph became a bullet list (there was no long command `<p>`; the command blocks are already `<pre class="cmd">`). `<section id="bibliography">` placeholder added at the end of the Docs page. NOT done: the row asking to add the AM-077 / D-267 T-109 reports next to "Full report" (that link is inside the generated sims-view region).
- Structures row (confirm FEA load-case mass): not confirmed by me. Note for the conductor: the arm paragraph and tables still hold the D-210 run (0.47 flight, 0.90 strike) while the callout gives the AM-084 re-run (0.42 / 0.44 / 0.79). I labelled the arm paragraph "values below are from the D-210 run (current_d210)" and left the tables unchanged; regenerating the arm table from `data/fea-arm.js` would clear it.

## Other open items seen (not changed)

- Build intro says "39 sheets" and "38 STL"; the generated drawings block on the same page says "60 sheets". Source numbers need one owner.
- Decision page carries other K09-L-era numbers inside "record" sections (kept as history).

## Text rewrites and diagrams

Rewritten to one-line lead + `ul.pts`: aircraft (K09-L summary, how it flies, build film, renders), decision (hero, Order 1, derived numbers, morph how-to, K09-L decision, GA ref, case, trade), bom, build intro (2), subsystems caption, structures (callout, summary with history details, use lines, arm paragraph), docs footers, replay intro and two replay captions. New inline SVGs (CSS variables only): Decision timeline (2026-11-09, 11-14 D-182, 11-19 AM-008, 12-01 D-267); Structures coverage list (hub, arm and cup, no 3-D FEA).
