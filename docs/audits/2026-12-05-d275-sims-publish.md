# T-136b: D275 sims published to status text and Explorer (2026-12-05)

Source: redesign/qp/A/mechanism/out/D275_sims/REPORT.md (1.949 kg, flying CG 26.87 mm).

## Changed
- README.md:22, 25, 156, 162: "1 claim fails" -> 2 claims fail (CL-A-STALL-PRED 18.06 vs 18 m/s; CL-A-LANDING-STROKE 20.08 vs 20 mm); stale labels removed; sims current; INS_HNTCH_* not loaded by SITL (gain-margin model only). Dated history lines left.
- redesign/README.md:5 and docs/DEMO-INDEX.md:4: same.
- redesign/site/sync_status_a.py: rows 5 (proof build), 6 (pitch use 0.57 of 0.60, fwd stop 0.72 at CG 22.26), 8 (landing stroke 20.08 FAIL, badge UNVERIFIED -> FAIL, fwd stop 20.14), page summary, claims bullet, history line.
- redesign/site/app.html: hand-written Strict proof build row (about line 464); the Status tab is regenerated from sync_status_a.py.
- redesign/site/make_sims_view.py:187: summary now "Latest round: D-275 (2026-12-05)" with the numbers and both failures, plus a visible line that the replays and plots below are still the D-272 round.
- `python -I tools/refresh.py --accept sims` run (see below). Regenerated: proofs, viewer_data, bom, status, replays, bibliography, explorer (index.html).

## Not possible
- Re-pointing the Simulations page to D275_sims: `replays` reads sims3d/out/flight_*.json (3-D replay tracks) and mechanism/out/T097_results.json plus T097/T098/T109 plots. The D-275 round produced d275_results.json / land_d275.json / table.txt, no sims3d flight_D275_*.json tracks and no plots. Not fabricated, D-272 tracks not relabelled. Needed: a step exporting flight_D275_{T074,Z5,RQ4}.json into redesign/qp/A/sims3d/out and a landing plot / table source for D275 in make_sims_view.py.
- `sims` accepted: its inputs (A.param, a_plant.py, a_aero.py, run_fwd.py, cad_mass.json, landing_a.py) have no output files; it only records that a round ran at those inputs. REPORT.md states none was edited and the round used cad_mass.json cg_x 22.265. Caveat: the landing run used land_d275.py (copy of land_d272.py), not landing_a.py directly. The `film` target was not touched.

## Check output
- unittest test_refresh.py: Ran 57 tests, OK.
- refresh --check, stale list verbatim:
  - STALE step  98 s  STEP files (per part + whole aircraft): inputs changed since 2026-12-05 12:51
  - STALE ga_sheet  3.3 min  general arrangement sheet (Aircraft page): inputs changed since 2026-12-05 12:57
  - STALE film  107.8 min  build film ... [MANUAL: ask before running]
  - STALE explorer  44 s  ... downstream of stale ga_sheet
- grep "1 claim fail|sim re-run pending|STALE" in index.html, README.md, redesign/README.md, docs/DEMO-INDEX.md: no hits.
- Explorer needed three runs (inputs changed during run, bibliography also writes app.html); the last --only bibliography explorer finished clean.
