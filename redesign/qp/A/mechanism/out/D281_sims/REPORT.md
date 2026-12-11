# D281 sim round, part 1 (T-151A, AM-126, 2026-12-08): gyro notch loaded in SITL; Lua hold branch

Method: the D280 case set (24 runs + the roll run; 1.9625 kg, NP 45.9 mm EST, flying CG 27.53 mm) re-run with `NOTCH1=1` (new default-off flag in `sitl/run_fwd.py`, `sitl/run_case.py`), which loads the INS_HNTCH_* / INS_HNTC2_* lines of `redesign/qp/A/A.param` (lines 232-247; Q_A_RAT_RLL_FLTD 20 at line 124). No limit or other input changed.

Read-back from the BIN logs (`readback_d281.py`, runs D281_T074 and D281_Z5_lua): INS_HNTCH_ENABLE 1, MODE 1, REF 0.42, FREQ 115, BW 30, ATT 40, HMNCS 3; INS_HNTC2_ENABLE 1, FREQ 120, BW 40, ATT 30; Q_A_RAT_RLL_FLTD 20; SCHED_LOOP_RATE 300.

Result (all 25 runs exit 0, `sitl_d281.log`, `sitl_d281_roll.log`; table `side_by_side.md`, data `d281_results.json`):
- Pitch use, governing cases (Z5, Z5b, T074, T074b, T074c): worst 0.51 (D280 0.51), limit 0.60. Per-case changes -0.02 to +0.03.
- Hover wind, 8 runs: lean max 28.7 deg (28.6), 0 s at u >= 0.85 in all runs.
- Roll: peak 61.6 deg/s (61.8), 60 deg change 1.37 s (1.47); limits >= 44.8 deg/s, <= 1.7 s.
- Rows that exceeded 0.60 in D280 (RQ4, RQ4b, FWDCG_T074, FWDCG_RQ4: stress and forward-stop cases, not flying limits) exceed it by the same amount here; RQ5 / RQ5b sit at 0.59-0.60 as before.

What this shows: the filters as configured do not change the simulated flight results beyond 0.03 in pitch use. What it does not show: vibration rejection. The SITL plant has no structural vibration, so the notch's benefit and its phase cost against real noise are covered only by the FE / gain-margin model (T-145D) and the bench test TP-10b.

## Lua hold-on-bad-reading branch (spin_cap.lua)
Three SITL runs, exit 0 (`sitl_d281_holdtest*.log`, `readback_D281_holdtest3.txt`, `holdtest3_poll.json`). A 10 V injection did not trip the branch (the resting estimate stayed above the 12 V floor). With a 6 V injection: resting estimate 8.4-9.2 V, message "spin_cap: bad battery reading" at sim 57.13 s; Q_M_SPIN_MAX polled 1.0 for the whole bad period (the value before the fault: pack at 14.8 V rest, schedule 1.0); on recovery to 16.8 V the schedule resumed and the cap fell to 0.929 within 1.1 s (77.66 s message).
Limit by design, not a defect found: a wrong reading inside the plausible band (12.0-17.2 V) is not detected; a falsely low reading on a fresh pack would give a cap up to 1.0. Limit of the test (T-163, review m-4): the poll cannot tell a hold from a schedule value of 1.0 (a pack at 14.8 V rest gives 1.0 from the schedule), so the test shows that the branch was entered (message at 57.13 s) and that the schedule resumed at 0.929 after recovery, not that Q_M_SPIN_MAX was held.
