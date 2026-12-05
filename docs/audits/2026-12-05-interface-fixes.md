# T-131d: interface audit "fix now" items (2026-12-05)

Source audit: `docs/audits/2026-12-05-interface-audit.md` (C1, C2, C3). Truth and labelling only; no visual change. index.html is generated, never hand-edited.

Values used (D-274 state): 0 claims fail (run_all 2026-12-05); mass 1.934 kg EST vs 1.971 kg flying limit; BOM $1,983.42, margin $16.58 (`bom_a.py` run 2026-12-05, 57 lines); 77 steps, 134 parts (`cad/out/ASSEMBLY.md` line 3); Order 1 $930.71 (`sync_bom_a.py` output). Cruise: run_all chain says 215 s vs 201.6 s, CLAUDE.md paragraph says 218 s; the page uses the run_all value.

## Fixes (source -> before -> after)

| Finding | Source fixed | Before -> after |
|---|---|---|
| C1 Status page claims, phases, issues, tests, decisions | `redesign/site/sync_status_a.py` (PHASES, ISSUES, TESTS, DECISIONS, header block) | 13 FAIL (D-267) -> 0 FAIL (run_all 2026-12-05, D-274) with the D-267 / 2026-12-04 history dated; mass 1,920 g gate missed -> 1,934 g EST vs 1,971 g limit, mass not a gate (AM-103); budget $1,992.19 -> $1,983.42, margin $16.58; stall 17.93 -> 17.99 m/s; landing 19.96 mm at D-272; pitch use 0.55 (D-274 re-run); exposed wire 0.583 -> 0.608 strand-m; Order 1 $953.76 -> $930.71; header stamp 2026-12-01 (D-267) -> 2026-12-05 (D-274) |
| C1 BOM block ($1,997.94, $2.06) | generator `redesign/site/sync_bom_a.py` re-run (not in refresh targets) | $1,997.94 / margin $2.06 -> $1,983.42 / $16.58 |
| C1 Aircraft summary and timeline, Decision baseline rows (mass, BOM, strict proof, cruise, 3-D gates, cost, current prediction), Subsystems page mass | `redesign/site/app.html` (hand-written) | 1.920 kg -> 1.934 kg; $1,997.94 -> $1,983.42; 13 FAIL -> 0 FAIL; cruise 193.7 s -> 215 s; gates "67 steps, 129 parts, 2026-12-01" -> "77 steps, 134 parts, 2026-12-05"; weigh-in gate wording -> retired (AM-103, D-273); old values kept only as dated history |
| C1 Sims summary | `redesign/site/make_sims_view.py` template and the rendered copy in `app.html` | "Latest (D-267, 2026-12-01) all pass" -> "Latest full round D-272 (2026-12-04); design now D-274; only hover and transition re-run for it; landing and tables not re-run; D-267 values labelled as such" |
| C1 stale build-step text | `redesign/qp/A/make_build_guide_a.py:342` | 1.918 kg, CG 26.87 mm -> 1.934 kg, flying CG 27.76 mm (D-272) |
| C2 Status chips | `sync_status_a.py` ISSUES | Every chip is now `B(status)` with the word equal to its status; only styled values are used (FAIL, UNVERIFIED). Removed `data-status="PASS"` (no style), and the OPEN / MARGINAL / EST chip words (moved into the row text). Row 7 (stall) no longer shows FAIL for a pass. Styled set (site.css / explorer.css): CHECKED, FAIL, MODELLED, PROPOSED, UNVERIFIED, VERIFIED |
| C3 Build nav tooltip | `app.html` line 132 | "(K09-L, previous design)" -> "concept A, 77 steps in 10 stages (stage clips: D-272 render ...)" |
| C3 Film label | `app.html` line 365 | "67 steps ... re-rendered 2026-12-02 at D-267" -> "rendered 2026-12-03 at D-272 (refresh stamp); design now D-274, 77 steps, 134 parts; not re-rendered; the written guide is current" |
| C3 Build page "67 steps" | `app.html` line 1328 | "67 steps ... 50.9 h" -> "77 steps ... 56.5 h" (matches guide body and its time summary) |

## Not changed (reason)
- Dated records (D-228 1.913 kg, AM-077 1.918 kg sims, D-267 landing plots, replay labels): kept, labelled with their design.
- Sim replays, landing plots, film: not regenerated (manual targets).
- Main-order split amounts ($1,478.94, $113.29, $591.69) in the Status "Next steps" rows: not re-derived; they are order splits, not totals.
- Hangar-migration items (M1-M6, m1-m5): left as the audit assigns.

## Checks
Run by the coordinator's refresh after the other builder finishes; see the hand-back line for the state at the time of writing.

## State at hand-back
- Late fix: Decision constraint C1 line (`app.html:482`) $1,997.94 / $2.06 -> $1,983.42 / $16.58.
- Greps on app.html and index.html (before this late fix): no "13 strict / 13 claims FAIL", no "67 steps", no K09-L Build tooltip, no "Latest (D-267"; data-status values used are CHECKED, FAIL, MODELLED, PROPOSED, UNVERIFIED, VERIFIED, all styled.
- index.html still has the line-482 old value until the explorer target re-runs. Targets left stale (inputs changed by the other builder's edits): fingerprint, cad_mass, gates, glb, wire_table, proofs, viewer_data, step, drawings, build_guide, ga_sheet, bibliography, explorer, plus manual film, sims, replays. The conductor should run `python -I tools/refresh.py --only status build_guide bibliography explorer` last.
