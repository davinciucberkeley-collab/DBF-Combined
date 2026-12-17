# T-129b doc corrections, 2026-12-05 (old -> new, with sources)

Scope: gaps 4 and 5 and section 7 of `docs/audits/2026-12-05-task-completion-audit.md`. Docs only. Not run: refresh, gates, run_all, sims, renders. Not touched: `redesign/qp/A/cad/`, `redesign/site/`, ledger, session-state, spec files, CLAUDE.md, ../dbf-hangar (read-only git only).

## A. Hangar provenance (source: read-only git in `../dbf-hangar`, 2026-12-05)

Facts:
- `origin/main` holds, in order: e7a42e2 (2026-11-30, import of DBF-Combined be7a25b5, D-264), merge 9fa7147 of PR #15 (head 3149875), then 47064c4 (2026-12-01, Tristan, "re-import from DBF-Combined 559a54f8 (T178)").
- 2f30072 (the 990bce6e re-import, D-267, 2026-12-01) is contained only in branch `design/concept-a-reborn/concept-a-reborn-import-dbf-combined` (local and origin); `git merge-base --is-ancestor 2f30072 origin/main` is false. 47064c4 is on main.
- Not checked: whether 47064c4 was pushed by a PR or directly (no PR merge commit seen for it).

| File | Old | New |
|---|---|---|
| `docs/audits/2026-12-04-hangar-migration.md` header | local checkout on the PR #15 branch, `origin/main` stale | same, in past tense, pointing at the provenance note |
| same, item 14 | merged content "990bce6e"; "PR title still says be7a25b5 although content is 990bce6e" | merged content is the be7a25b5 import (e7a42e2), as the title says |
| same, new line after item 14 | (none) | "Provenance note (corrected 2026-12-05)" with the facts above |
| same, item 15 | "design is at 990bce6e" | design on hangar main is the 559a54f8 import (47064c4) |
| same, matrix row "Aircraft geometry" | "already done at 990bce6e" | done at the 559a54f8 import (47064c4); re-import for D-272 to D-274 |
| same, section 4 Tristan Q1 | "PR #15 merged ... at 990bce6e" | merge 9fa7147 (be7a25b5), 47064c4 (559a54f8) on main; 990bce6e only on the unmerged branch |
| same, section 5 step 1 | "PR #15 branch is merged", re-import from 3fdc4c1b | PR #15 merged, its head branch holds one unmerged later commit 2f30072; re-import from current main (D-272 to D-274) |
| same, section 5 | (none) | dated note 2026-12-05: local re-import attempt failed on non-manifold motor cups (`docs/audits/2026-12-05-hangar-reimport.md`), fixed at source as T-134, retry pending the gates |
| `docs/integration/team-handoffs.md` (c), "Copied from ..." paragraph (l.60) | copied PR #15 detail, 990bce6e | pointer to the migration file provenance note; no restated hangar detail |
| same, question 1 (l.63) | "PR #15 merged ... at 990bce6e" | "Provenance as in the migration file" |
| same, data-only steps (l.71-77) | six copied steps (re-import from 3fdc4c1b) | one sentence pointing at migration file section 5 |

## B. DEMO-INDEX (`docs/DEMO-INDEX.md`)

| Old | New | Source |
|---|---|---|
| BOM $1,997.65 of $2,000, margin $2.35 | $1,983.42, margin $16.58 | `python -I redesign/qp/A/bom_a.py` run 2026-12-05; `MANUFACTURING-STRATEGY.md` section (a) |
| goods $1,416.24, tax $145.16, ship $82.78 | goods $1,411.45, spend $1,634.95, tax $144.67, ship $73.83 | `redesign/qp/A/out/mfg_strategy.json` |
| unverified $288.62; +30 % $2,110.14, margin -$110.14 | $283.83; $2,094.33, margin -$94.33 | `bom_a.py` |
| (not stated) | reserve left $365.05 (348.47 + 16.58); two airframes do not fit; Order 1 $930.71 | `MANUFACTURING-STRATEGY.md` sections (i), (h) |
| vibration "1.3 % margin", C1 open (66.3 vs 30) | worst 29.79 vs 30 m/s2, typical 20.66, gain margin 2.06 vs 2.0, silicone 30A pads + fixed gyro notch + roll D filter; 66.3 kept as dated history | `redesign/qp/A/mechanism/out/T133_report.md` |
| sections 5, 6, 7 C1 "open" | addressed 2026-12-05 by T-133, pending independent re-check and refresh | T133_report.md |
| topic 7 film status | film and clips show the pre-D-274 design (D-272 render, Sorbothane text); not re-rendered until Dillon says go | CLAUDE.md memory item "Film fix queue"; highlights README |
| topic 3 visual "None" | "No visual yet"; asset: screenshot of the DaVinci project page; not made (needs a logged-in session, nothing captured during the gates). Only JSON probe outputs exist in `docs/integration/` | repo search |
| topic 4 visual "None" | no image; closest is the text table in `2026-12-04-regen-profile.md` "Before / after, four changes"; asset: bar chart of predicted minutes; not made because the times are predicted, not run | repo search |
| topic 9 hangar line and visual | corrected provenance (A above); "No visual yet"; asset: screenshot of the Hangar viewer; not made because the hangar design is stale pending re-import; T-134 retry note added | A above |

Discrepancy to resolve (CLAUDE.md is not mine to edit): the CLAUDE.md status paragraph still says $1,997.65, margin $2.35, reserve $350.82 and "1 claim FAILS". `bom_a.py` and `MANUFACTURING-STRATEGY.md` give $1,983.42 / $16.58 / $365.05. DEMO-INDEX uses the generated values. The vibration claim status after T-133 was not re-run here (`run_all` not allowed).

## C. `redesign/showcase/concept-a/highlights/README.md`

- h06 row: kept; added "Shows the D-272 mount (Sorbothane); D-274 (2026-12-05) changed the pad material to silicone 30A. Clip kept, not re-rendered"; label now "ILLUSTRATIVE ANIMATION (pre-D-274 design)".
- Header paragraph: added that all build-film clips show the pre-D-274 design and h06 is the one whose content changed. No other entry names Sorbothane. No media edited.

## D. Grep of `docs/integration/`, `docs/DEMO-INDEX.md`, `docs/video/FILM-FINAL-CUT-PLAN.md`

Patterns: `1,997.65`, `2.35`, `350.82`, `1,649.18`, `66.3`, `29.56`, `Sorbothane`, `1 claim FAILS`.

| Hit | Action |
|---|---|
| `team-handoffs.md` l.74: $1,997.65, $2.35, -$110.14; `spend` 1649.18; goods_total 1416.24; TAX/SHIP values | replaced with current ones (1,983.42; 16.58; -94.33; 1634.95; 1411.45; 144.67 / 73.83); old values kept once, marked superseded |
| `team-handoffs.md` l.74: Order 1 "$953.76 per CLAUDE.md, not reconciled" | now: `ORDER-1.csv` is stale (V07 at pre-D-272 price, $23.05), per `MANUFACTURING-STRATEGY.md` (h) |
| `DEMO-INDEX.md` l.4, 57, 61 (BOM) | updated, see B |
| `DEMO-INDEX.md` l.4, 40 (66.3 history) | kept as dated history, with the D-274 result next to it |
| `DEMO-INDEX.md` Sorbothane mentions | only in the "pre-D-274 film" warnings (intended) |
| `FILM-FINAL-CUT-PLAN.md` l.83 BOM card $1,997.65 / $2.35 | card spec now D-274 values, with a note not to use the D-272 ones |
| `docs/integration/davinci-findings.md` l.215, 222, 228 and `DAVINCI.md` l.30 ("BOM 1,997.9x read back") | not changed: dated records of imports at past shas (be7a25b5, 559a54f8, 990bce6e), history |
| `29.56`, `350.82`, `1 claim FAILS`, `Sorbothane` in integration docs and the film plan | no hits |

Other hits seen but outside the named files (not edited): `docs/audits/2026-12-04-engineering-audit.md` (dated audit, history).
