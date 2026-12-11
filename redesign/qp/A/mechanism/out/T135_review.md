# T-135 review (fresh reviewer, 2026-12-05)

Scope: fixes for N-C1, N-M1, N-M2, N-M4, N-M5, N-M6 of `docs/audits/2026-12-05-final-engineering-audit.md`. Read-only; no refresh, run_all, gate or sim was run. Criteria used: CLAUDE.md working rules ("every number cites its source", "label estimates", "unknowns are —"), REQUIREMENTS-A A-P10 / A-P13, `docs/reference/REVIEW-STYLE.md`. Validators were not run (a refresh is running, per brief); I read the stored outputs instead (`proofs/out/CHAIN.md`, data json).

**Verdict: NOT VERIFIED.** 0 critical, 3 major, 7 minor. All six findings have a fix in the source files and the quoted numbers trace; the majors are a build-order contradiction in the new E3e, an unbounded proof pull, and a stale "PASSES" text on the now-failing stall claim.

## 1. Each finding: fix in source, and does it answer the finding

| Finding | In source? | Answers it? |
|---|---|---|
| N-C1 pad bond / retention | Yes: BOM-A.csv:59 (S2), a_build_steps.py:707-725 (E3e), TEST-PLAN-O4B.md:311 (7b) | Partly: adhesive, coupon, acceptance tap, proof pull and loops are all specified, but the E3e order is wrong (M1) and the proof pull is unbounded (M2) |
| N-M1 FC screws | Yes: a_build_steps.py:741-747 (E3a: nuts under carrier only; "carrier moves freely" check) | Yes |
| N-M2 cup print | Yes: solid 14.96 g (printed_mass.json via report; mass roll-up in CHAIN.md CL-A-MASS-PRED 1.949 kg) | Yes; consequence CL-A-STALL-PRED 18.06 fails, left failing (CHAIN.md:1551) |
| N-M4 throttle-tracking notch in GM | Yes: fu_cage.py:42-55 `hntch_bank`, A.param:233 `INS_HNTCH_BW,30`; gen_params gm vectors (gen_params_a.py:212-214) | Yes (numbers recomputed below). Stale comments remain (m2) |
| N-M5 rpm below sweep | Yes: A.param:76-77 (`Q_M_SPIN_MIN,0.23`, `Q_M_SPIN_ARM,0.10`); TP-10b 7b parameter check | Yes, with a SITL gap (m6) |
| N-M6 bench band | Yes: TEST-PLAN-O4B.md:311 band 29.3-32.5 Hz (32.5-35.8 only at zeta <= 0.07); gen_params_a.py:211; REQUIREMENTS-A.md:43 | Yes. The 29.79 row is excluded by narrowing the band, which is legitimate only because 7b gates the built unit (it does) |

## 2. Numbers recomputed

| Quoted | Check | Result |
|---|---|---|
| GM 2.03 / 2.06 / 2.09 | min over `t135_gm_bw30.json` (432 tasks, all axes, throttle 0.42-1.00, shifts 1.0 / 0.8 / 1.2) | 2.0309 / 2.0624 / 2.0945. Confirmed. `t135_table_bw30.txt` agrees |
| BW 40 failed at 1.97 | `t135_d30b.json` `hntch` part (BW 40 run) min at shift 0.8 | 1.99988 for the D30b rows; the 1.97 is in `t135_gm.json` (BW 40). Consistent with the report; not re-minimised |
| 25.26 m/s2 | `t135_env2.txt` tail: vib_fc band [11.39, 20.06, 12.11, 21.04, 13.21, 25.26] | Confirmed, row zeta 0.07 x1.1, 6,025 rpm |
| 22 N | 3 x 0.0310 kg x 231 = 21.48 N | Confirmed (rounded up) |
| Cup 14.96 g | 11,782.25 mm3 x 1.27 g/cm3 | 14.963 g. Confirmed |
| 1.3 Vs 18.06 | 1.3 sqrt(2 m g / (1.2 x 0.22 x 0.75)) at 1.949 kg | 18.063. Also 17.99 x sqrt(1.949/1.934) = 18.060. Confirmed; mass needed for 18.00 = 1.936 kg (matches s7) |
| BOM 1,991.56 / 8.44 | 1,418.83 x 1.1025 + 73.83 + 5.00 + 348.47 | 1,991.56. Confirmed (S2 adds 8.14 with tax) |
| Loop travel 4.5 / 6.8 mm | 231 / (2 pi f)^2 at 36.25 / 29.3 Hz | 4.45 / 6.82 mm. Confirmed |
| Pad stress 0.67 MPa | 22 / (4 x 2.865^2) | 0.670. Confirmed arithmetic (but see M2) |
| Q_M_SPIN_MIN 0.23 rpm 2,842-3,217 | `t135_lowrpm.txt` shows only the 0.15 / 0.10 rows (1,861-2,112; 1,236-1,406) | 0.23 rpm is not in the file; it is derived in the report from the same model. Not reproducible from a stored data file (m5) |
| 6.6 / 7.7 m/s2 at spin-min | `t135_env2.txt` rows 2,700-3,500 rpm: 7.7 at 2,700, 5.4-5.9 at 2,800-2,900, 2.2-4.9 above | Consistent (max 7.7 over 2,700-4,800; 6.6 not listed, within the 25 rpm grid) |

## 3. hntch_bank vs ArduPilot law and A.param

- fu_cage.py:49-54 implements f = FREQ sqrt(thr / REF), harmonics n f, floor n x FREQ x FM_RAT, fade to 0.25 x floor, Q from FREQ / BW, depth = A^2 with A = 10^(-ATT/40). I checked the Q hand: 115 / 30 BW 40 gives about 2.6 (report 2.601), consistent with `ap_notch_q`. Not re-fetched from ArduPilot source by me (the parameters page fetch was truncated before the Q_ / INS_ sections), so the firmware semantics are the builder's reading, dated 2026-12-05.
- A.param: `INS_HNTCH_MODE 1`, `REF 0.42` (= Q_M_THST_HOVER 0.42, A.param:81), `FREQ 115`, `BW 30`, `HMNCS 3` (bits 0 and 1 = harmonics 1 and 2). `INS_HNTCH_ATT` and `FM_RAT` are not set, so the model assumes firmware defaults (40 dB, 1.0): stated in the docstring, not verified against hardware. Model defaults match A.param.
- Thrust and throttle assumptions: `Q_M_HOVER_LEARN,2` means THST_HOVER is learned in flight while REF is fixed at 0.42; the tracking error this causes is not in the GM sweep (builder notes BW 20 would leave less room). Throttle points modelled are 0.42, 0.50, 0.75, 1.00 only; nothing below 0.42, where the notch fades, although SPIN_MIN is now 0.23 (m4).

## 4. CL-A-STALL-PRED honesty and stale claims

- Not tuned: CLmax stays 0.75 EST (gen_params_a.py:157), the claim reads 18.06 and FAILS (CHAIN.md:1551). D-275 reasoning (keep solid cups, carry the failure, list ways out, cruise at 18.1 m/s is Dillon's call) is sound.
- D-275 misquote: CHANGE-LOG row D-275 says the miss is "on CLmax 0.81 EST". The model uses 0.75 (0.81 is the A-P6 TP-11 requirement). At 0.81 the claim would pass (17.38 m/s). Fix the text (m1).
- Stale and marked: `landing_stroke_mm` (gen_params_a.py:249) and `pitch_use_15_worst` (gen_params_a.py:189), both flagged in CHAIN.md:425, 750. Honest.
- Stale and NOT marked: `lean_belly_5ms_deg`, `wind_ge85_s`, `cn_beta`, `wind_peak` (gen_params_a.py:190-194) are D-272 runs at 1.934 kg / CG 27.76 mm / SPIN_MIN 0.15 and carry no STALE note, though D-275 names "the SITL wind / roll claims" as stale. Size of effect is small (mass +0.8 %, CG -0.9 mm) but the marking is incomplete (m3).
- CHAIN.md:1555 (source claims_a1_flight.py:298) still says "PASSES on the estimate ... 1.3 Vs 17.99 m/s at the predicted 1.934 kg", directly under the new "FAILS" line (M3).

## Findings

### Critical
None.

### Major
- **M1. E3e build order contradicts the tap test it relies on.** a_build_steps.py:715-721: the trim tap, the 24 h acceptance tap, the proof pull and the loop re-tap all precede the last fit step, which stacks the spacers and the FC ("Stack the spacers and the FC ... the screws follow in E3a"). TEST-PLAN-O4B.md:311 requires the tap with "the FC IMU logging on the mount as flown", and the 29.3-32.5 Hz band is for the mount carrying the 31.0 g FC + carrier (the proof load is also 31.0 g). With the carrier alone (about 3 g) the mount frequency is far higher and there is no IMU. Fix: move the stacking (and E3a screws) before the trim tap, or state that the FC is mounted for the taps and removed or left on for the pull; after E3a add a final tap, since the screws change the clamped mass. The build guide generated from this step carries the same order.
- **M2. The 22 N proof pull has no safe stop.** The report itself (T135_report.md s1) computes that 22 N on k = 1,294 N/m gives about 17 mm, beyond the linear range, against a 6.35 mm pad; the pull is inclined 35.26 deg pads loaded mostly in shear while the 0.67 MPa figure treats it as tension on 4 x 2.865^2 mm2 (EST, tensile strength not read). a_build_steps.py:719 and TEST-PLAN-O4B.md:311 state only "pull to 22 N, hold 60 s, no peel". Risk: a go/no-go test that can tear the trimmed pads or hit an unreachable force. Fix: state the maximum deflection and a stop rule (stop at first visible peel or at a named displacement), say the pass criterion is shear-loaded, and label the 3x factor and the 231 m/s2 basis as EST. Also the 231 m/s2 is a double-resonance response under the corrected low-rpm model that Q_M_SPIN_MIN 0.23 now excludes from steady flight, so 22 N is conservative; say so in the step.
- **M3. Stale PASS text on a failing gate claim.** claims_a1_flight.py:298 (rendered CHAIN.md:1555): "PASSES on the estimate (T-123c ...) 17.99 m/s at 1.934 kg". CL-A-STALL-PRED now FAILS at 18.06 (1.949 kg). Fix: rewrite the `how` to state the T-135 value and failure, keep the TP-11 gate sentence.

### Minor
- **m1.** CHANGE-LOG D-275 "on CLmax 0.81 EST": model value is 0.75 (gen_params_a.py:157). Correct the text.
- **m2.** Stale comments contradict the fix: A.param:239 ends "the throttle-tracking INS_HNTCH bank above is still NOT in the GM model"; fu_cage.py:56 says the same; A.param:225 still says "BW 40". A.param is the flashed file, so a reader will be misled. Update all three.
- **m3.** Mark `lean_belly_5ms_deg`, `wind_ge85_s`, `cn_beta`, `wind_peak` (gen_params_a.py:190-194) STALE like the other two, or state in D-275 that they are judged insensitive.
- **m4.** GM was run only at throttle >= 0.42; SPIN_MIN is now 0.23 and descent/idle throttles lie below the REF, where the notch fades. The builder's expectation (less lag) is plausible but not run. Add 0.23-0.35 throttle points or say "not run".
- **m5.** The SPIN_MIN 0.23 rpm (2,842-3,217) and 17-22 % thrust figures are not in a stored data file (`t135_lowrpm.txt` has only the 0.15 / 0.10 rows). Add the 0.23 rows to the file, and read the Q_M_SPIN_MIN range (0.0-0.25 per the A.param comment) from the parameter page into a stored note; I could not confirm it (page fetch truncated).
- **m6.** SITL not re-run with SPIN_MIN 0.23 or BW 30; the QuadPlane land-detector argument is a code reading, not a run. Listed in D-275 as pending approval; acceptable but keep it on the open list. Also the 25 rpm sweep grid (0.42 Hz) against a structural half-width of about 0.18 Hz (zeta 0.5 %) can under-resolve peaks by about a third; the quiet-window margins (7.7 vs 30) absorb that.
- **m7.** GM 2.03 is on a 1.5 % step grid, margin about +1.5 % on a model with EST pads and EST structural damping; the claim is correctly UNVERIFIED and gated by 7b, but CLAUDE.md-style statements should keep saying "thin".

## Process
`plans/agent-log.jsonl` does not exist in this repo (LOCAL.md: hooks and agent log not adopted). Process taken from the brief and report: builder produced T135_report.md; this is a fresh reviewer run. No launch by me. No process miss assessable beyond that.

## Non-blocking suggestions
- Subtract: the second harmonic in `INS_HNTCH_HMNCS 3` costs GM (the filter screen shows harmonic-1-only gives 2.062 at BW 40 against 1.969) and the fixed INS_HNTC2 already covers the band; HMNCS 1 might allow keeping BW 40 and drop a tuning change. Not run.
- Could be simpler: E3e now has 10 sub-steps; the safety loops (0.07 g) and the proof pull could be one inspection item once M1 and M2 are settled.
- The 22 N proof pull could be replaced by the coupon result plus the post-cure tap if the coupon shows silicone tear (the pull is then redundant risk).
- Offsets for the stall failure are already listed in T135_report.md s7; nothing else to remove.
