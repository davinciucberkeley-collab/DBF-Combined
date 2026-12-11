# T-133 / D-274 review: FC vibration fix (fresh reviewer, 2026-12-05)

**Verdict: NOT VERIFIED.** The numbers trace to p2.json, and the worst case was taken over all 144 rows. Four findings block:
- **M1** the notch Q in the model does not match ArduPilot's formula;
- **M2** the TP-10b 7b bench band is wider than the analysed window;
- **M3** the pad modulus comes from a relation that its own source says is not valid below 40A;
- **M4** the residual risks are not stated in D-274 or in the flight claims.

There are no critical findings: every A-P10 (b) / (c) value in the claims would still pass on the evidence here, but M1 and M2 leave parts of that pass unanalysed.

Scope: uncommitted diff against HEAD ac26be5c. Not run, by the brief: 3-D gates, `tools/refresh.py`, FE 72-case runs, SITL. Criteria source (LOCAL.md mapping): the brief's criteria 1-8, `REQUIREMENTS-A.md` A-P10, `CLAUDE.md` hard constraints and working rules, and `docs/reference/REVIEW-STYLE.md`.

## Validators (run 2026-12-05)
- `python -I redesign/qp/A/proofs/run_all.py`:
  - `UNVERIFIED 255, PROPOSED 20, CHECKED 323, VERIFIED 0; fails 0`, `OK: every stored number re-computes`;
  - 4 warnings (HORN / ELEVON coupons have value "-"), all unrelated to T-133.
- `python -I tools/ledger_audit.py`: `126 requirements, 133 tasks ... 0 errors`. T-133 is IN PROGRESS.
- `python -I redesign/qp/A/bom_a.py`:
  - `Total 1,983.42`, `Margin 16.58`, unverified lines 18 of 57;
  - G7 FAIL (+30 % margin -94.33), as before T-133.
- Re-extraction: `python -I mk_p2.py p2.json` (in `T133_data/`) reproduces every gen_params vector exactly (details under criterion 1).

## Findings

### Critical
None.

### Major (blocking)

**M1. The notch Q in the gain-margin model is not ArduPilot's.**
Where:
- `sitl/fu_cage.py:32` (`NOTCH_D274 = (120.0, 120.0 / 40.0, ...)`);
- `mechanism/out/T133_data/t133_filt.py:15` (`nt`: q = f / bw);
- the comment in the `A.param` INS_HNTC2 block: "Q = FREQ / BW = 3".

The firmware formula (`libraries/Filter/NotchFilter.cpp` `calculate_A_and_Q`, ArduPilot master, read 2026-12-05):
- octaves = 2 log2(f / (f - BW/2)), Q = sqrt(2^oct) / (2^oct - 1);
- for 120 / 40 this gives oct = 0.526 and **Q = 2.73, not 3.0**;
- so the firmware notch is about 10 % wider, the same as a model BW of about 44 Hz.

The depth is right: firmware A = 10^(-ATT/40) with b0 = 1 + alpha A², so the depth at the centre is 10^(-ATT/20), as in the model.

Why it matters:
- The binding claim is roll GM 2.09 (CL-A-VIB-GM, 4 % margin). Roll GM falls as the notch widens: 1.97 at BW 40, 1.94 at 118/50 and 1.88 at BW 80 (`T133_screen.md:425-428`).
- My estimate (EST) is a loss of about 0.01, to about 2.08. It is not run.

Fix:
- set q from the firmware formula in `nt` / `NOTCH_D274`;
- re-run the GM part, or state the shift with its number;
- correct the A.param comment.

**M2. The TP-10b 7b bench band is wider than the analysed window.**
Where:
- `TEST-PLAN-O4B.md` step 7b;
- `T133_screen.md:515`;
- the `gen_params_a.py:211` note;
- `CHANGE-LOG.md:985`.

Problems:
- **Damping has no lower bound.** The band is "zeta <= 0.14", but the rows only cover zeta 0.035 / 0.07 / 0.14 (`p2_table.txt`). Damping below 0.035 is accepted without analysis.
- **Rotational-mode damping is not gated.** The pass condition is on "each translational mode" only. The model sets the rotational damping equal to the translational damping (`t133_filt.py` `screen_one`: `zrot=z`), and the GM depends on the rotational Q = 1 / (2 zeta) (`T133_screen.md:370`).
- **Modes are accepted independently, but the rows move them together.** Each row scales all six mount modes by one factor (x0.9 / 1.0 / 1.1). The band accepts the translations and rotations anywhere within their own ranges, so mixed combinations are not analysed. The geometry does tie them, so this is a minor part of M2.
- The translational upper bound of 35.8 Hz is narrower than the analysed y value (36.0 Hz at x1.1). That is conservative and acceptable.

Fix: pass only for 0.035 <= zeta <= 0.14 (0.22 <= delta <= 0.89) on every fitted mount mode, or run rows below 0.035.

Measurability is fine:
- tap plus FC IMU ring-down, with the batch sampler already in A.param (`INS_LOG_BAT_MASK 1`, `OPT 5`);
- no new equipment (AM-030).

**M3. The 30A modulus comes from a relation that its source says is not valid at 30A.**
Where:
- `electrical.py:639` (SB_E 1.142e6);
- `T133_screen.md:476`;
- D-274.

The arithmetic is right: Gent at S = 30 gives 27.93 / 24.45 = 1.142 MPa (recomputed). But the Wikipedia "Shore durometer" page (read 2026-12-05; it cites Gent 1958, Rubber Chem. Technol. 31(4)) says Gent's relation "departs from experimental data for S < 40". Other relations on the same page give:
- BS 903: E of about 0.73 MPa at 30A. Then f is x0.80, about 26 Hz, below the 29.3 Hz band floor.
- Qi log-linear (valid 20-80A): 1.16 MPa.
- A durometer tolerance of ±5 points alone moves f by x0.90 to x1.05 through Gent (25A 0.92, 35A 1.40 MPa).

The value is labelled EST and step 7b gates it, so the claims are not false. But the record does not say that the expected in-band result rests on a relation used outside its range.

The trim remedy has limited reach. "Frequency high: trim" can only go down to the 2.5 mm practical minimum, which is x1.146 in frequency (2.865 / 2.5). The re-cut-larger remedy (about 3.6 mm for x0.8) has no such limit.

Fix:
- state the range caveat and the alternative relations in D-274 and 7b;
- say what to do if a cut-down pad would need to be under 2.5 mm.

**M4. Residual risks are not stated where a reader would look.**
D-274 (`CHANGE-LOG.md:985`) and the claim texts give the 29.79 corner plainly ("Thin corner", 0.7 % under the limit). They omit four things:
- **(a) The worst case sits at the sweep start.** It is at 6,025 rpm: family B, the hub-pitch mode at about 100 Hz, `T133_screen.md:24, 186`. So the result depends on where the sweep begins.
  - The sweep start (6,000 rpm) is below the lowest hover 1P (6,789 rpm, A-P10 (a)), so it is conservative for hover.
  - Lower rpm in descent, landing or transition is not discussed for D30.
- **(b) Spin-up through the 32.5 Hz mount resonance was not run for D30.** The 1c runs on G1 / G6 gave 35.9-115.9 m/s2 at 825-1,200 rpm (`T133_screen.md:310-320`, EST, steady state). Neither D-274 nor `T133_report.md` mentions it.
- **(c) The flight claims were not updated.** `proofs/claims_a1_flight.py` has no diff, so no D-274 caveat was added. CL-A-PITCH-USE and the transition / gust / forward-CG cases, and CL-A-ROLL-141 / -GATE, rest on 13 forward-flight SITL runs made with Q_A_RAT_RLL_FLTD 32 and no INS_HNTC2. Those runs read both changed parameters (`T133_sitl.md` s2, s4) and were not re-run. D-274 "Open" says only that the cases "read the changed roll FLTD and the notch".
- **(d) It is not known whether SITL accepts the INS_HNTC2 names.** `T133_sitl/check_names.txt` reads 0 parameters from the build, so the check is inconclusive. `T133_report.md` says this; D-274 does not. The "unchanged" hover re-run cannot tell a notch that was applied from one that was ignored.

Fix: add (a)-(d) to D-274 "Open" and add a D-274 caveat to the affected a1 claims.

### Minor (non-blocking)
- **m1** `bom_a.py:15`: the comment still says the eBay shipping is for "S1 Sorbothane". The S1 line is now Zoro, and the $8.95 eBay shipping has dropped out of the total, as the BOM arithmetic below confirms.
- **m2** `REQUIREMENTS-A.md:10` still calls the BOM "current" at $1,997.65 / +$2.35. It is now $1,983.42 / +$16.58. `MANUFACTURING-STRATEGY.md:15, 77` (generated) will follow the refresh.
- **m3** `fu_cage.py:34`: `A_PARAM_D191` now carries the notch and FLTD 20. `t091_lib.py:134-211` and `t115_lib.py:119` read it, so re-running the T-091 / T-115 records now gives different results from their reports. T-133 itself is safe: `t133_filt.py:12, 42` builds on `A_PARAM_D191_ORIG`, so nothing is counted twice. Better: keep `A_PARAM_D191` as the record and add a new name for the D-274 set.
- **m4** `T133_screen.md:39` says a hard mount is "about 5x worse". That holds for family A (transmissibility 0.18-0.19) but is about 2.6x for family B (0.384, line 25). The rejection is still correct.
- **m5** Parameter loading: from memory (not cited), the INS_HNTC2_* sub-parameters appear only after ENABLE = 1 and a parameter refresh, so a one-pass load of the file may drop them. The parameter docs mark HMNCS and OPTS reboot-required (the A.param comment says so). There is no pre-flight parameter read-back step; `T133_report.md` "Not done" also notes this.
- **m6** `CLAUDE.md`, status paragraph lines 34-40 (report only; the conductor edits it). These statements are stale:
  - "FC on Sorbothane 30 duro strips (D-272 E2)";
  - "1 claim FAILS ... CL-A-VIB-FC, FC vibration 66.3 vs 30 ... D-272 pass 29.56";
  - "A-P4 ... and A-P10 (b) conflict, design fix open (T-133)";
  - "gain margin 2.16 vs 2.0" (now 2.09);
  - "BOM $1,997.65 of $2,000 (margin $2.35 ...)".

## Verdict per criterion

| # | Criterion | Verdict | Reason |
|---|---|---|---|
| 1 | Numbers trace | **PASS** | `mk_p2.py` on `p2.json` (144 rows = 72 fly + 72 fwd x nine cfg rows) reproduces vib_fc [13.01, 22.92, 13.8, 23.98, 15.58, 29.79], gm_nominal / gm_shifted / gm_shifted_up exactly as `gen_params_a.py:211-214`. The worst case is the maximum over all cases, rows and stops (29.786, fly, zeta 0.14 s1.1, nominal / 6061 / pad stiff / hi, 6,025 rpm); the nominal row (20.66) is not used. REQUIREMENTS A-P10 (b) / (c), TP-10b 7b (68.6-83.8 = 76.17 x 0.9-1.1; delta 0.888 at zeta 0.14) and D-274 agree. |
| 2 | Model honesty | **FAIL** (M1) | `p2.log`: `XP -0.0370 X_FLY -0.0080 MOUNT_LUMP True` (MOUNT_LUMP is True only with A_FC_SOFT=0, `t133_s13.py:60`). No double count: the base is `_ORIG` plus `notch2`. Gyro 60, pitch FLTD 60, roll FLTD 20, notch 120 / 40 / 30 match A.param lines 110, 114, 215 and the HNTC2 block. INS_HNTCH not modelled is stated in fu_cage.py:33, A.param, gen_params and D-274. But the notch Q mapping differs from the firmware (M1). |
| 3 | ArduPilot parameters | **PASS** with the M1 comment error and m5 | Sources: HarmonicNotchFilter.cpp, NotchFilter.cpp, AP_Vehicle.cpp, AC_AttitudeControl_Multi.cpp, AP_Scheduler.cpp and ArduPlane/Parameters.cpp, ArduPilot master on GitHub, read 2026-12-05 (see Sources). The ardupilot.org parameter page text was too long for the fetch to reach INS_ / Q_. MODE 0 = Fixed: `update_dynamic_notch` calls `update_freq_hz(FREQ)`, REF is ignored, and the same function applies to all ArduPlane builds. FREQ 10-495, BW 5-250, ATT 5-50 (> 40 = hard notch), HMNCS bit 0 = 1st harmonic (reboot), OPTS 0 = single notch. No other prerequisite was found in the code read beyond ENABLE and a non-zero HMNCS. Q_A_RAT_RLL_FLTD range 5-100 Hz, so 20 is legal. It is below INS_GYRO_FILTER 60; the quadplane loop is 300 Hz (`set_default_by_name("SCHED_LOOP_RATE", 300)` when quadplane is enabled; A.param does not set it), so Nyquist is 150 Hz, above both 20 Hz and the 120 Hz notch. |
| 4 | Pad design | **FAIL** (M2, M3) | Gent arithmetic 1.142 MPa: correct, but used outside the relation's range (M3). Section 2.865 mm: reproduced by `t133_geo_cands.f6` (s_mm 2.8654; 32.5 / 32.74 / 32.5, 76.17 / 137.26 Hz), above the 2.5 mm minimum. Sag g / (2 pi 32.5)² = 0.235 mm: correct. Mass: 4 x 2.865² x 6.35 mm³ x 1.2 = 0.25 g (EST rho), down from 0.53 g. The bench band is measurable with planned equipment, but wider than analysed (M2). |
| 5 | Labels, BOM | **PASS** | S1 $10.19 flagged U (search snippet, HTTP 403), with URL and date. BOM delta: 1,997.65 - 1,983.42 = 14.23 = (14.98 - 10.19) x 1.1025 + 8.95 (eBay group shipping dropped). The modulus, damping and density are EST. No bench or flight result is claimed. |
| 6 | Residual risk | **FAIL** (M4) | The 29.79 corner is stated. The sweep-start family B, spin-up for D30, the unchanged a1 claims and whether SITL accepts the INS_HNTC2 names are not stated in D-274 or the claims. |
| 7 | Consistency | **PASS** for `redesign/qp/A` vibration text; CLAUDE.md stale (m6, report only) | Every Sorbothane / 39 Hz / zeta 0.40 / 66.34 match in the qp/A sources is a "was" or history statement: electrical.py:631-639, 770, 988; claims_a0_base.py:57; claims_a2_struct.py:168; gen_params:211; REQUIREMENTS:43; parts_links_a.py:34. The 66.3 hits in MASS-GATE and a_assembly_plan are unrelated. There are stale BOM statements (m1, m2). |
| 8 | Ladder | **PASS** | Each rung was tried in order: subtract (none available, T-115 rows); rearrange (K1 64.06, K2 88.37); modify the material (K3-K9; K6 robust only at zeta 0.15-0.20); structural tie (1b, family B not detunable); geometry (1c); filters (1d, zero cost and mass). No cheaper passing rung was skipped. The numbers of the rejected options match their tables (D-274 against `T133_screen.md:38-78, 305, 387-431`). Only the 5x in m4 is loose. F15 (roll D gain) was rejected as a gain change, although FLTD 20 also changes the D-191 basis; both need the same SITL re-check, so this is a judgement, not an error. |

**Overall: NOT VERIFIED.** Blocking: M1, M2, M3 (a statement is enough), M4.

## Non-blocking suggestions (could it be simpler, could anything go)
- The p2 data shows the fly-only and both-stop vectors are identical. gen_params could cite just the flying stop and drop the forward-stop text; the forward stop matters only for gm_shifted yaw kd (2.16).
- `A_PARAM_D191_ORIG` versus the edited `A_PARAM_D191`: one immutable record plus a new `A_PARAM_D274` is simpler and removes m3.
- TP-10b 7b repeats the full T-133 provenance. It could give just the band, the decrement formula and the action, plus one pointer to `T133_screen.md` s2.3.

## Process (no `plans/agent-log.jsonl`; LOCAL.md maps the agent table to ledger rows)
- Ledger T-133 (`docs/task-ledger.md:143`): owner "O advisor + O builder", IN PROGRESS. The phase reports name the conductor for 1b, 1c, 1d and 2.
- Not recorded where a reader can see it: the model per step, the skill per phase (R-GEN-01 / AM-052), and an earlier reviewer pass. This is a process miss under agents-v0.2 as mapped in LOCAL.md: the skill used per phase must be logged. I did not open `docs/execution-plan.md` to check whether it is logged there.

## Sources opened
- https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/Filter/HarmonicNotchFilter.cpp (2026-12-05)
- https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/Filter/NotchFilter.cpp (2026-12-05)
- https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Vehicle/AP_Vehicle.cpp (2026-12-05)
- https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AC_AttitudeControl/AC_AttitudeControl_Multi.cpp (2026-12-05)
- https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Scheduler/AP_Scheduler.cpp (2026-12-05)
- https://raw.githubusercontent.com/ArduPilot/ardupilot/master/ArduPlane/Parameters.cpp (2026-12-05)
- https://en.wikipedia.org/wiki/Shore_durometer (2026-12-05)
- https://ardupilot.org/plane/docs/parameters.html (2026-12-05; the fetch covered only the first 100k characters, which did not reach INS_ / Q_)
