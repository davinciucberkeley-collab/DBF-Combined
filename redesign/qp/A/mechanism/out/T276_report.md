# T-276 report: fixes for reviews R6 and R7 (2026-12-21)

Wording, labels, dates and notes only; no number changed. No commit, push, simulation, film render, run_all or refresh (only `--check` by the reviewers).

## R6 findings
- R6 T-273-1 (major): `CLAUDE.md` line 37 and `README.md` line 22: "robust" removed; states 231.6 vs 201.6 s (+14.9 %), 207.5 s (+2.9 %) with mass +3 % and thrust -3 %, fails if the 15 s hold at 50 m runs about 4 s over (5.9 s / 1.41 s per hover second), the hold is an EST procedure limit not flown; the CLmax clause (D-281, TP-11) now sits with the stall claim only. DONE.
- R6 T-273-2: `redesign/qp/A/TEST-PLAN-O4B.md` TP-20 paragraph (line 278): dated note added (now 231.6 s, text is the 1.918 kg record). DONE.
- R6 T-273-3: `redesign/site/sync_status_a.py` and `redesign/site/app.html` (identical edits): cruise removed from the thin list (+14.9 % nominal, +2.9 % both-low); run_all date set to 2026-12-21, D-288 (the History lines that cite D-286 as a past event were left). `index.html` is generated, not touched; refresh needed. DONE.
- R6 T-273-4: `T273_report.md`: correction note (row removed, not moved). DONE.
- R6 T-273-5: `redesign/qp/A/MISSION.md` line 68: labelled as the Tattu 2300 / 180 s record. DONE.
- R6 T-273-6: `docs/audits/2026-12-21-sensitivity.md`: note that the run includes D-288 (hover 141.7 s). DONE (numbers untouched).
- R6 T-273-7 (sims not checked against a 35 s hold): NOT DONE, needs a read of SITL inputs; left for the conductor.
- R6 T-274-1 (`refresh --check` stale: bibliography, explorer): NOT DONE, refresh forbidden here; conductor runs it after the records are committed.
- R6 T-274-2: `tools/refresh.py` line 181 "15.5 min" -> "17.1 min" (no other film length in the file). DONE.
- R6 T-274-3 (four frames only): no action (stated honestly in the row).
- R6 T-270-1: `README.md` line 154 and `redesign/README.md` line 5: "BOM now $1,983.71, margin $16.29, 2026-12-21" added next to the dated figures. DONE.
- R6 T-270-2: `docs/integration/team-handoffs.md` line 87: chain extended with the current 1,983.71 / 16.29 / 926.51 (old totals kept as dated history). DONE.
- R6 T-269-1/2: `knowledge/cruise-margin-options-2026-12-21.md` and `knowledge/pack-options-2026-12-21.md`: "Superseded in part" note at the top (D-288 hover lever, baseline 231.6 s, margin $16.29; currency of candidate 1 not stated, cost verdict unconfirmed). DONE. Ledger row T-269 text ("overruns the margin"): NOT DONE (ledger forbidden), for the conductor.
- R6 T-269-3: scratchpad path in the pack file replaced by a statement that the script was not kept. DONE.
- R6 T-138-1 (row text "not yet carried"): NOT DONE (ledger forbidden), for the conductor.
- R6 T-138-2 (major): `redesign/qp/A/SCHEDULE-A.md`: dated risk note on the Pocket TX backorder (new subsection before "Order split"); CSV files not edited. A ledger task for the second source is NOT DONE (ledger forbidden), for the conductor. DONE for the schedule note.
- R6 T-138-3, T-139-1, T-139-2 (per-line read dates, T-139 row stops at 12-20, no independent reproduction): NOT DONE (ledger rows / independent run), for the conductor.

## R7 findings
- R7 1 (major): light-theme screenshots re-taken: `redesign/qp/A/mechanism/out/T112_data/explorer-front-light.png` and `explorer-proofchain-light.png` (theme switch: localStorage `k09l.theme` = `light`, site.js line 19). Body background rgb(244, 241, 232), md5 differs from the dark files; 0 page errors, 0 failed requests (`T276_data/shots.txt`, script `T276_data/shoot_light.py`); server stopped. The dark files are unchanged and still show data built 2026-12-11 on the front page (the proof chain page now shows built 2026-12-21 20:09 UTC). DONE.
- R7 2 (major, reel "Thinnest margins" label): NOT DONE on purpose, decision for Dillon (`redesign/site/reel/index.html` lines 176-181 and the hangar copy).
- R7 3 (no stored error logs for T-271 / T-275): NOT DONE (needs Playwright reruns of the hangar reel; hangar copy off limits).
- R7 4 (T-271 row text): NOT DONE (ledger), for the conductor.
- R7 5: `knowledge/hangar-main-since-pr23-2026-12-21.md`: recounted from its table and `git log --no-merges 05a27e1..origin/main -- viewer/`: KEPT 10, CHANGED 5, REMOVED 3 (18 rows); 11 commits touch viewer/ (not 13). Headline lines corrected. DONE. Ledger row T-272 text: NOT DONE (ledger).
- R7 6 (refresh stale): see R6 T-274-1, NOT DONE.
- R7 7: `T267_report.md`: "All 114" is the proof-chain page, front page "Claims 88" counts claims linked to parts; noted at the top. DONE. The Explorer front page itself carries no label for 88: NOT DONE (generated page / source change not in the list).
- R7 8a: `redesign/site/reel/index.html` line 170 comment: "run_all 2026-12-21 after D-288". DONE (comment only).
- R7 8b: `redesign/site/index.html` lines 473 / 474 ("run_all, 2026-12-09, D-286", "bom_a.py, 2026-12-05"): the source `app.html` / `sync_status_a.py` run_all date fixed; the BOM label "2026-12-05" NOT DONE (not in the list; index.html is generated).
- R7 8c: reel footer "Concept A 2026-12-10": NOT DONE (not in the list; both reel copies).
- R7 9: `T267_report.md` status lines rewritten and the "NOT yet" lines marked superseded. DONE.
- R7 10: `docs/audits/2026-12-21-AM111-status.md`: nine statements corrected, "Updated 2026-12-21 evening after reviews R6 / R7" at the top. DONE. The two statements with no source found (8 branches removed, 99 tasks) were left unchanged: NOT DONE, no source to correct against.
- R7 11 (Manrope CDN): no action, an owner decision.

## Left for the conductor
Reel slide 10 "Thinnest margins" label and list (R7 2); ledger row texts (T-138, T-139, T-269, T-271, T-272, T-112, and the new task for a second TX source); `refresh.py` for bibliography and explorer (and the generated index.html, data, proofs copies of the edits above); hangar copy (reel footer date, error logs); reel / Explorer "2026-12-05" BOM label; SITL input check for the hover hold (R6 T-273-7).
