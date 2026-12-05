# T-136 review: D-275 landing + SITL round (fresh reviewer, read-only, 2026-12-05)

Verdict: **VERIFIED for the numbers; one major text correction needed (REPORT s9)**. 0 critical, 1 major, 3 minor.
Criteria: brief items 1-6; CLAUDE.md working rules (every number cites a source, estimates labelled, unknowns not invented); AM-115 (re-run only, nothing tuned).
Validators: not run by instruction (another agent is refreshing). Evidence read: files named below only. The standards/ folder does not exist in this repo; LOCAL.md maps criteria to CLAUDE.md, REQUIREMENTS-A.md and REVIEW-STYLE.md.

## Item scores

1. Scripts differ from templates only in mass / CG / tags / paths: **PASS**
   - land_d275.py vs land_d272.py (diff): header text, mass 1.934 -> 1.949, part-table name, CG pairs (23.12, 27.76) -> (22.26, 26.87), comments. Limits (s_max 0.020, stroke 20, n 12, tilt 3, rf 1), Fp/zeta corners, ten AR-014 cases, rib 0.025/0.023: unchanged.
   - run_d275.sh vs run_d272.sh: M/CG/CGF, tags, log paths only. All control args (PTCH2SRV_*, RLL2SRV_*, wind, seeds, gust args, NP values) identical. The one non-tag difference: the `cd ..` + latdir line was removed from the script and the command is quoted as a comment (run separately with system python). Same input values; latdir ran with 18 / 26.87 / 0.3 / 1.949 (latdir_d275.txt cg_mm 26.87, V 18, kp 0.3).
   - collect_d275.py vs collect_d272.py: tag and output name only.
   - run_d275_roll.sh arguments identical to run_t133_fwd.sh line 30 (T133_TU09_T074) for the `rec` control; the new run changes only mass 1.949 / cg 26.87.
   - git status shows A.param, a_plant.py, a_aero.py, run_fwd.py, run_case.py unmodified (`git diff --stat` empty; only sitl/results.jsonl modified, the runner log).
   - Values vs CHAIN.md: CL-A-MASS-PRED 1.949 kg (CHAIN.md l.109), CL-A-CG-TRIM-AFT 26.87 (l.1465), CL-A-CG-TRIM-FWD 22.26 (l.1480); cad_mass.json cg_x_m 0.0222649 = 22.26.

2. Every number traces to raw files and uses the D-272 selection rule: **PASS** (recomputed with `python -I`)
   - land_d275.json (80 runs, 10 cases x 8 corners): per-corner worst stroke 20.081 / 17.667 / 19.363 / 17.029 (CG 26.87) and 20.136 / 17.789 / 19.506 / 17.476 (CG 22.26); worst case is "hard 10 narrow + drift .5" in all eight. n max 10.79, tilt max 2.78, rib RF min 2.37 at (22.26, 37.5, 0.02), 3.19-3.35 elsewhere; REPORT's 2.37-3.35 is correct. Claimed 20.08 = worst corner (Fp 37.5 / zeta 0.02) at the flying CG, same rule as D-272.
   - d275_results.json: max pitch_use over T074, T074b, T074c, Z5, Z5b = 0.57 (the D-272 rule). RQ4 / RQ4b elevon 19.7 / 19.6 deg, sat 0.1 / 0.05 s; FWDCG_T074 0.72, FWDCG_RQ4 0.87, elevon 20.0, sat 0.5 s. All match REPORT s4.
   - hover_d275_wsum.txt: belly5 lean 28.1; 0 s >= 0.85 and floor 0 in all eight; max umax 0.792 (h60s3). Matches wind_peak 0.792, wind_ge85_s 0, lean_belly_5ms_deg 28.1. latdir_d275.txt Cn_beta 0.20429 -> 0.204.
   - Z5 u_max 0.853 with t_ge85 0.15 / 0.10 s (d275_results.json) is disclosed in REPORT s4 as reported-only.

3. Failures reported as failures: **PASS**
   - CL-A-LANDING-STROKE: gen_params landing_stroke_mm 20.08 (not rounded down), claim text says "FAILS the 20 mm by 0.08 mm"; graph.json now has CL-A-LANDING-STROKE fails True, margin -0.004 (HEAD had 19.96, no fail).
   - Forward stop treated as in D-272: reported (20.14 mm; transition 0.72 / 0.87 at the stop), "not a flight configuration", not a claim. Nothing relabelled informational that was a claim in D-272 (D-272 text: forward stop "not a claim"; FWDCG_* informational).
   - Note the margin is 0.08 mm on a rigid-body EST model with unmeasured foam; the FAIL is a modelling-resolution result, but it is correctly not hidden.

4. Landing part table regenerated from current CAD: **PASS**
   - landing_mass_cad.txt: basic mass 1702.09 g, CG (22.26, -3.60, 6.84), ratio [1.0, 1.0, 1.0] to CAD. cad_mass.json: mass_basic_kg 1.70209, cg_x 22.2649 mm, cg_y -3.5988, cg_z 6.8421. Match. D-272 table was 1688.85 g, 23.12 mm, so the file changed, not scaled by hand.
   - landing_a.py l.89: `cg = cg + cgdx` with cg from cad_mass.json, so the CG shift is relative to the basic CAD CG, as in D-272. The "at 1.949 kg" CG 28.44 mm printed by landing_mass_cad.py is the placement-growth CG and is not the flying CG; same inconsistency existed in D-272 (29.51 vs 27.76). See minor m3.

5. Stated limits true and complete: **PASS with one gap**
   - run_fwd.py l.28-29 and run_case.py l.23 SKIP lists contain "INS_HNTCH", so INS_HNTCH_BW 30 (A.param l.233) and the whole bank 1 notch (l.226-234) are not loaded: REPORT s2 is true. run_fwd.py KEEP only applies to BATT_ cases.
   - Loaded: Q_M_SPIN_MIN 0.23 (A.param l.76), Q_A_RAT_RLL_FLTD 20 (l.118), INS_HNTC2_* (l.240-246), no matching skip prefix. REPORT cites PARM records from the D275_h60 BIN; I did not open the BIN, I checked only the skip logic.
   - Other skipped A.param names: SERVO_BLH/DSHOT, SERIAL, RSSI, INS_LOG, BATT_, ARSPD_, COMPASS, INS_POS, GPS1_POS, AHRS_ORIENTATION, RC options, FLTMODE, Q_M_PWM_TYPE, BRD_, INITIAL_MODE. REPORT lists only the HNTCH skip. These are board / RC / sensor-mount lines, none control-law related, but the "complete" list is not in the REPORT. Also override block sets ARMING_CHECK, THR_FAILSAFE etc. (pre-existing). See minor m1.
   - Roll claim: kept at 62.4 deg/s and 1.50 s, stated in claims_a1_flight.py CL-A-ROLL-141 how ("the claimed value stays the lower record 62.4") and CL-A-ROLL-GATE how ("the claimed 1.50 s record stays"). Clear. New data 65.4 / 1.37 is better than the record, so keeping the old is conservative and consistent with T-133. Stale sentence remains in the "Before" block of CL-A-ROLL-141 ("Not re-run at 1.934 kg / CG 27.76 mm (needs a sim round)"): superseded by this run; see minor m2.

6. run_all strict error "A-P13: CL-A-FLUTTER-ELEVON-NOM is UNVERIFIED": **FINDING (major, text)**
   - Rule: build_graph.py l.493-495 raises `STRICT <id>: reasons[0]` for any claim or requirement with `fails` (or no claim verifies it). `_st_requirement` (l.293-300) sets `fails = any(c.fails for c in claims)` and lists reasons in claim order, so the first listed reason is usually an unrelated UNVERIFIED claim, not the failing one.
   - HEAD (`git show HEAD:.../graph.json`): A-P13 status UNVERIFIED, **fails False**, reasons[0] "CL-A-FLUTTER-ELEVON-NOM is UNVERIFIED"; CL-A-LANDING-STROKE value 19.96, no fail. A-P6 fails True (CL-A-STALL-PRED 18.06 vs 18), pre-existing.
   - Now: A-P13 fails **True**, driven by "CL-A-LANDING-STROKE: FAILS: margin -0.4% (20.08 mm vs <= 20 mm)" (graph.json). A-P13's text (claims_a0_base.py l.131) includes "landing stroke within 20 mm" and CL-A-LANDING-STROKE verifies it.
   - Classification: **a consequence of the landing failure, not a regression and not pre-existing.** The error text names the wrong claim (FLUTTER-ELEVON-NOM is only the first UNVERIFIED reason; its value 42.5 vs 28.8 m/s is unchanged and passes). REPORT s9 says "not caused by this round's edits (not investigated)": that is **wrong for A-P13** (right for A-P6). Fix below.
   - The actual strict failure set is therefore exactly the two failing claims (CL-A-STALL-PRED, CL-A-LANDING-STROKE) plus their two requirements (A-P6, A-P13), which is four ERROR lines for two physical failures.

## Findings

### Critical
None.

### Major
- M1. REPORT.md s9 states the two UNVERIFIED strict errors are "not caused by this round's edits (not investigated)". The A-P13 error is caused by this round (CL-A-LANDING-STROKE now fails; HEAD had fails False). Fix: replace that sentence with "A-P6 strict error pre-existing (CL-A-STALL-PRED). A-P13 strict error is new, caused by CL-A-LANDING-STROKE failing (20.08 vs 20 mm); the message shows the first UNVERIFIED reason, not the failing one (build_graph.py l.293-300)". Also tell the CHANGE-LOG / session-state reader the same (CHANGE-LOG last row says only "CL-A-STALL-PRED and CL-A-LANDING-STROKE fail", which is accurate; no change needed there).

### Minor
- m1. REPORT s2 gives the HNTCH skip but not the full skip list; add one line naming the skipped prefixes (run_fwd.py l.28-29, run_case.py l.23) and state that none is a control-law parameter. I confirmed this from the code only, not from the BIN.
- m2. claims_a1_flight.py CL-A-ROLL-141 "Before" block still contains "Not re-run at 1.934 kg / CG 27.76 mm (needs a sim round)". Now stale; append "(re-run at 1.949 kg / 26.87 mm in D-275: 65.4 deg/s)" or drop it.
- m3. REPORT does not mention that D275_TU09_T074 / TU09_T074rec gust runs gave pitch_use 0.78 / 0.85 and the rec run 0.1 s elevon saturation, elevon 18.5 / 19.8 deg (table.txt, d275_results.json), nor that the part-table "CG at 1.949 kg" 28.44 mm in landing_mass_cad.txt is not the CG used in the drop (landing_a.py l.89 uses CAD basic CG + cgdx). Neither changes a claim (gust cases are judged on elevon below the 20 deg stop, 19.8 < 20, and the CG shift matches D-272), but both should be stated so nobody re-derives them as discrepancies.

## Non-blocking suggestions (simplicity / subtraction)
- The 22.26 mm forward-stop landing and transition runs add 40 of 80 landing runs and two SITL runs and feed no claim (D-272 rule). Keep as a record, but they could be dropped from the next round to cut compute.
- gen_params_a.py "Before:" chains now carry four rounds of history per value; the history already lives in CHANGE-LOG.md and the D272 / T133 folders. Truncating to the latest "Before" would shrink CHAIN.md (which repeats each string three times).
- run_d275_roll.sh duplicates run_d275.sh helper code; a single script with a roll block would remove one file.
- CL-A-WIND-OUTPUT / CL-A-WIND-CAP titles still read "1.881 kg predicted ... D-258" while the value is now 1.949 kg D-275; update the title or drop the mass from it.

## Process
No plans/agent-log.jsonl exists in this repo (LOCAL.md: hooks not adopted); process read from the REPORT only. The REPORT names no agent roles, models or steps for the round, so a Process section against standards/agents.md cannot be completed. Not a miss under LOCAL.md, but the log skill/role per phase (R-GEN-01) is not visible in the evidence folder.

## Not checked
BIN PARM records (REPORT s2 claim of Q_M_SPIN_MIN loaded etc.) not opened; run_all.py, refresh.py, gates, sims not run per brief.
