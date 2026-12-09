# T151D_data (T-151D, 2026-12-08, builder)
Running: t151d_run.py (copy of T145_data/t145d_run.py; overrides: rpm schedule at 1.9625 kg, GM inertia target 1.9625/1.71424).
Subset of 153 of 432 tasks (t151d_subset.py -> t151d_subset.json), 6 workers, env A_FC_SOFT=0 A_SPAN=0.95 T135_BW=30.
Log: run_sub.log ; results r_sub.jsonl (append, restart skips done) -> r_sub.json at end.
Restart: cd here; A_SPAN=0.95 A_FC_SOFT=0 T135_BW=30 T151D_SUBSET=t151d_subset.json OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nohup python -I t151d_run.py r_sub.json 6 > run_sub.log 2>&1 &
Result table: python -I t151d_table.py r_sub.json t151d_sub.json   (aggregation = T-145D's, restricted to the subset)
Status: (update below)
Item 2: t151d_corners.py -> t151d_corners.txt/.err (started)
Item 3: t151d_path.py (copy of D279 path_d279.py) -> path_t151d_{fly,fwd}_z005.txt, strength_t151d_*.json; zeta 0.05 N4a row = ms_bond_thin
Compare (after r_sub.json exists): python -I t151d_table.py r_sub.json t151d_sub.json > table_stdout.txt ; python -I t151d_compare.py t151d_sub.json > t151d_compare.txt
Note: main run needs ~11 min per task per worker under CPU load (first result 15:15 after 15:04 start); expect hours.
Status: DONE 2026-12-08; report ../T151D_report.md

T-157 (review m-4): in t152_rll095.json the printed field mass_kg_min_max [1.9305, 1.9305] is unused by the run; the rpm schedule and inertia basis for those runs is 1.9625 kg (GM.M_PRED / GM.M_BASIC 1.9625 / 1.71424), see ../T151D_report.md line 11.
T-157 (review m-9): the 153-task subset (r_sub.json) is a separate earlier run; the full 432-task old-gain run is r_full.json (min 1.99988), compare file t151d_compare_full.txt.
