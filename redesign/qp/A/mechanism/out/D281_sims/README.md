# D281_sims (T-151A) status, written 2026-12-08

## Done
- Optional flags added (default behaviour unchanged): `NOTCH1=1` env var in `sitl/run_fwd.py` and `sitl/run_case.py` (loads the INS_HNTCH_* lines of A.param); `bat_seq=T:V,...` and `poll=NAME` args in `sitl/run_case.py` (hold-branch test).
- Parameter file of each run (`sitl/runs/D281_*/A_sitl.parm`) holds INS_HNTCH_ENABLE 1 / MODE 1 / REF 0.42 / FREQ 115 / BW 30 / HMNCS 3 and INS_HNTC2_* (FREQ 120, BW 40, ATT 30). Source: `redesign/qp/A/A.param` lines 232-240 (bank 1), 241-247 region (bank 2), Q_A_RAT_RLL_FLTD 20 at line 124.
- Part 2 (Lua hold branch): three SITL runs done, all exit 0. Attempt 1 (10 V injection) did not hold: resting estimate stayed above 12 V. Attempt 2 (6 V) entered the branch. Attempt 3 added MAVLink polling of Q_M_SPIN_MAX: `holdtest3_poll.json`, `readback_D281_holdtest3.txt`. Result: bad-reading message at sim 57.13 s (VoltR 8-9 V), Q_M_SPIN_MAX polled 1.0 for the whole bad period (51.8 s to 76.8 s), resumed to 0.929 within 1.1 s of the recovery to 16.8 V (77.66 s message).
- Main set: 8 of 24 transition runs done, all exit 0 (see `sitl_d281.log`).

## Running now
- `go.sh` -> `run_d281.sh` (24 runs, log `sitl_d281.log`, console `nohup_main.out`), then `run_d281_roll.sh` (log `sitl_d281_roll.log`). It ends with ALLDONE in each log.
- Remaining: NP43/FWDCG runs, 8 hover runs, 4 Lua runs, then the roll run (about 25-30 min more at the current CPU load).

## Not yet done
- INS_HNTCH read-back from the BIN of a main run, `d281_results.json`, `side_by_side.md`, `REPORT.md`.

## When both logs show ALLDONE
1. `cd redesign/qp/A/sitl && C:/Users/dillo/tools/ardupilot-sitl/venv/Scripts/python.exe ../mechanism/out/D281_sims/readback_d281.py D281_T074 D281_Z5_lua` (parameter read-back), then
2. `python -I redesign/qp/A/mechanism/out/D281_sims/collect_d281.py` (writes `d281_results.json` and `side_by_side.md`).
