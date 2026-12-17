# T-133 phase 2 report (D-274 / AM-114): D1 + F14 implementation. 2026-12-05

STATUS: done, apart from the conductor items under "Not done".

## Files changed
- `cad/amodel/electrical.py`: FC pads are now silicone Shore 30A, 2.865 mm square x 6.35 mm.
  - E 1.142 MPa (Gent, EST), f_trans 32.5 Hz, zeta 0.14 bound, rho 1.2.
  - Part text, material, edge and mesh names updated.
  - Wedges, posts and heights unchanged.
- Sorbothane text changed to silicone 30A (D-274) in `cad/a_build_steps.py`, `cad/a_assembly_plan.py`, `cad/parts_links_a.py` (AVN-007) and `mfg_strategy_build.py`.
- `BOM-A.csv` S1: E-James 2830-1/4P silicone 30A sheet from Zoro, $10.19, ship group Zoro, flag U (unverified). URL zoro.com G7934115, checked 2026-12-05.
- `A.param`:
  - Q_A_RAT_RLL_FLTD 32 -> 20.
  - INS_HNTC2_ENABLE 1 / MODE 0 / FREQ 120 / BW 40 / ATT 30 / HMNCS 1 / OPTS 0.
  - Source: https://ardupilot.org/plane/docs/parameters.html, read 2026-12-05.
- `sitl/fu_cage.py`: A_PARAM_D191 now has NOTCH_D274 on all axes and roll FLTD 20. The old set is kept as A_PARAM_D191_ORIG. INS_HNTCH is still not modelled.
- `TEST-PLAN-O4B.md` TP-10b:
  - Step 1 now uses the flying-position text (T123_vib_flying.md s6), with the material updated.
  - New step 7b: the bench band, the log decrement and the action if outside.
- `proofs/gen_params_a.py`: vib_fc_ms2, gm_nominal, gm_shifted and gm_shifted_up now hold the p2 values, with source SRC-A-T133. The note says the inputs are EST and that TP-10b 7b is the gate.
- `proofs/claims_a0_base.py`: new source SRC-A-T133. SRC-A-T115 is marked superseded for the FC mount.
- `proofs/claims_a2_struct.py`: the how text of CL-A-VIB-FC, CL-A-VIB-GM and CL-A-VIB-GM-SHIFT is D-274 first, with the history kept.
- `proofs/explain_a.py`: the CL-A-VIB-FC "via" text.
- `REQUIREMENTS-A.md`: A-P10 (b) and (c) status updated, with the history kept.
- `params/CHANGE-LOG.md`: D-274 row appended.
- `mechanism/out/T133_screen.md`: Phase 2 section added (s2.1 sizing, s2.2 p2 table, s2.3 specification).
- `mechanism/out/T133_sitl.md` and `mechanism/out/T133_sitl/` (run_t133.sh, sitl_t133.log, check_names.txt): new.
- `T133_data/`: t133_filt.py gained GEO D30 and BASE = ORIG; new p2.json, p2_table.txt, p2.log, p2_names.txt and mk_p2.py.

## Checks run
- **Pad sizing, 30A** (EST): side 2.865 mm.
  - Frequencies: 32.50 / 32.74 / 32.50 Hz; rotations 76.17 / 137.26 / 76.17 Hz.
  - The rotations differ from D1 by -2.07 % / +3.4 %, so p2 was re-run.
  - Sag at 1 g: 0.235 mm. Cover clearance 6.01 mm above the FC envelope and 6.40 mm above the carrier cap, unchanged from D-272.
- **p2** (144 tasks, 1,042 s, EXIT 0):
  - all 18 stop-rows pass 30 m/s2 and GM 2.0;
  - worst 29.79 m/s2 (zeta 0.14 x1.1, flying stop); the nominal row is 20.66;
  - minimum GM: 2.09 nominal (roll, x0.9), 2.16 at -20 %, 2.13 at +20 %.
- **`bom_a.py`:** total $1,983.42, margin $16.58 (was $1,997.65 / $2.35). ORDER-1.csv has no S1 line, so it is unchanged.
- **CAD fast import** (`import a_model`): OK, AVN-007 registered.
- **`python -I redesign/qp/A/proofs/run_all.py`:** exit 0, **fails 0** (UNVERIFIED 255, PROPOSED 20, CHECKED 323).
  - CL-A-VIB-FC 29.79 (+1 %), CL-A-VIB-GM 2.09 (+4 %), CL-A-VIB-GM-SHIFT 2.13 (+6 %), CL-A-COST-TOTAL 1,983.
- **SITL:** the 8 hover-wind cases were re-run with the new A.param. They are unchanged from D272 within rounding (`T133_sitl.md`).

## Not done
- Not run, by the brief (the conductor runs them): the 3-D gates, `tools/refresh.py`, and the generated docs (BUILD-GUIDE-A.md, interfaces.json, ASSEMBLY.md, parts-a.csv, params-A.json).
- TEST-PLAN-O4B.md has no pre-flight parameter-check table, so the two parameter changes are not added there.
- Forward-flight SITL was not run. The 12 transition / gust / forward-CG runs and the D-255 roll run read the changed parameters: about 12 min wall with 4 instances, 31 min serial.
- `check_names.py` read 0 parameters back from SITL, so whether the build accepts INS_HNTC2_* is unconfirmed.
- INS_HNTCH is not modelled in fu_cage.py.

# Review fixes (T133_review.md M1-M4, m1-m6), 2026-12-05
STATUS: done.

## Findings and fixes
| Finding | Fix | Evidence |
|---|---|---|
| M1 notch Q | Checked against the source, NotchFilter.cpp `calculate_A_and_Q` (https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/Filter/NotchFilter.cpp, read 2026-12-05): Q = sqrt(2^oct) / (2^oct - 1), oct = 2 log2(f / (f - BW/2)). That gives Q 2.727 for 120 / 40; the model used 3.0. Fixed in `sitl/fu_cage.py` (`ap_notch_q`, `NOTCH_D274`, `A_PARAM_D274`), `t133_filt.nt` (`T133_NOTCH_Q=fbw` reproduces the old records) and the A.param comment. Re-ran as **p3**: min GM 2.06 (was 2.09). All >= 2.0, so BW and ATT are unchanged | `T133_screen.md` R.1, R.4; `T133_data/p3.json`, `p3_table.txt`, `p3.log` (288 tasks, 1,797 s, EXIT 0) |
| M2 bench band | TP-10b 7b now passes only for 0.035 <= zeta <= 0.14 (delta 0.22-0.89) on every fitted mount mode. Rotations: a corner tap and the gyro ring-down, else assumed equal to the translational value, with the reason. Modes at opposite ends of their ranges get a re-run. No new equipment | `TEST-PLAN-O4B.md` 7b; `T133_screen.md` R.3 |
| M3 pad modulus | 30A: Gent 1.142, BS 903 0.731, Qi 1.161 MPa (Wikipedia "Shore durometer", read 2026-12-05). Rule: cut 3.6 mm and trim to the band; 2.87 mm at 1.14 MPa, **3.35 mm** at 0.73 MPa (computed; the 3.58 estimate assumed f ∝ side x sqrt(E)); under 2.5 mm needed only above about 1.40 MPa. The BS 903 variant D30b (rotations 77.8 / 132.8 Hz, +2.1 % / -3.3 %) was added to p3 on three rows: worst 29.79, min GM 2.09. Claims take the worst of both variants | `T133_screen.md` R.2, 2.3; D-274; gen_params note |
| M4 risks and SITL | (a) family B at the 6,025 rpm sweep start and (b) spin-up through the mount resonance (steady state 88.9-208 m/s2 at about 1,025 rpm, information only) are stated in D-274, the gen_params note, the CL-A-VIB-FC how text and REQUIREMENTS. (c) The 12 forward-flight runs and the D-255 roll run were re-run: CL-A-PITCH-USE 0.54 -> **0.55** (limit 0.60; gen_params with source SRC-A-T133SITL); roll 65.5 deg/s and 1.37 s (claims keep the record 62.4 / 1.50); the rest unchanged. D-274 notes were added to five a1 claims. (d) The SITL build accepted all seven INS_HNTC2_* values (dataflash PARM read-back) | `T133_sitl.md` s1, s4; `T133_data/spinup_d30.txt`; `T133_sitl/compare_fwd.json` |
| m1 | `bom_a.py` SHIP comment fixed (eBay no longer charged) | `bom_a.py` l.15 |
| m2 | REQUIREMENTS-A A-U1: D-274 BOM $1,983.42 / +$16.58 added; the T-123c value is kept as the record | `REQUIREMENTS-A.md` l.10 |
| m3 | `A_PARAM_D191_ORIG` is now read by `T091_data/t091_lib.py`, `T089_data/t089_gm.py`, `t089_gm_am084.py` and `t089_sens.py`. `T115_data/t115_lib.py` gm_node reads `FC.A_PARAM_GM` (set only by the T-133 scripts), else the record. Not re-run | the files named |
| m4 | "5x worse" changed to 5x for family A, 2.6x for family B | `T133_screen.md` s2 row "subtract" |
| m5 | A.param comment: read the values back after loading on hardware (load twice, reboot) | `A.param` INS_HNTC2 block |
| m6 | CLAUDE.md status is stale (report only, conductor edits): FC on Sorbothane; the "1 claim FAILS CL-A-VIB-FC 66.3"; the A-P10 (b) conflict; GM 2.16 (now 2.06); BOM $1,997.65 / $2.35 (now $1,983.42 / $16.58); pitch use (now 0.55) | - |

## Exact electrical.py text change for the conductor (after the gates; no cad/ edit made here)
- l.639 comment: replace "Pa E of silicone Shore 30A by Gent's relation E = 0.0981 (56 + 7.62336 S) / (0.137505 (254 - 2.54 S)) MPa (EST, no data sheet value)" with "Pa E of silicone Shore 30A, uncertain: 1.142 MPa by Gent's relation (departs from data below 40A) to 0.731 MPa by BS 903 (S = 100 erf(3.186e-4 sqrt(E))), Wikipedia 'Shore durometer' read 2026-12-05 (EST, no data sheet value); the model carries the Gent value". Also replace "zeta: bench gate <= 0.14" with "zeta: bench gate 0.035-0.14".
- l.770 comment: after "...T133_screen.md Phase 2)." add " The pads are cut 3.6 mm and trimmed to the TP-10b 7b band: 2.87 mm at 1.14 MPa, 3.35 mm at 0.73 MPa (T133_screen.md R.2); the CAD carries 2.865 mm."
- l.988 AVN-007 text: replace "E 1.142 MPa by Gent from Shore 30A, G = E / 3, EST" with "E 0.73-1.14 MPa (BS 903 / Gent) from Shore 30A, G = E / 3, EST; cut 3.6 mm and trimmed to the TP-10b 7b band (2.87-3.35 mm)", and "damping ratio <= 0.14" with "damping ratio 0.035-0.14".
- No geometry change: SB_S stays 2.865 mm (the Gent design point).

## Checks run
- p3: EXIT 0, 1,797 s. `mk_p3.py` gives the vectors in `T133_screen.md` R.4.
- SITL:
  - 8 hover runs (earlier) and 13 forward-flight / roll runs: all exit 0 (`T133_sitl/sitl_t133_fwd.log`);
  - parameter read-back from the dataflash log.
- `t133_spinup_d30.py`: exit 0.
- `python -I redesign/qp/A/proofs/run_all.py`: first attempt exit 1, because `cad/out/assembly.json` was missing while the conductor's refresh / gate run (Blender) was regenerating `cad/out`. Not a T-133 failure. Re-run once assembly.json was back (Blender gate still running, file parsed OK): **exit 0, fails 0** (UNVERIFIED 255, PROPOSED 20, CHECKED 324), 'every stored number re-computes'; CL-A-VIB-FC 29.79 (+1 %), CL-A-VIB-GM 2.06 (+3 %), CL-A-VIB-GM-SHIFT 2.13 (+6 %), CL-A-PITCH-USE 0.55 (+8 %), CL-A-ROLL-141 62.4, CL-A-ROLL-GATE 1.5 s, CL-A-COST-TOTAL 1,983.

## Not done
- No cad/ edit (the electrical.py text above is for the conductor). No refresh or 3-D gates.
- Rigid phase margins were not re-screened with Q 2.73 (the p2-era figures are stated as such in D-274).
- The landing round was not run (it does not read A.param).
