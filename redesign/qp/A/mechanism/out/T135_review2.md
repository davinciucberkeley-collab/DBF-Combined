# T-135 review 2 (fresh reviewer, 2026-12-05)

Scope: closure of M1-M3 and m1-m7 of `T135_review.md` in the SOURCE files, and new contradictions. Read-only; no refresh, run_all, gate or sim run; generated files (BUILD-GUIDE-A.md, CHAIN.md, cad/out) not judged. Validators were not run (brief forbids; a regeneration is in progress). Criteria: CLAUDE.md working rules (every number cites its source, label estimates), REQUIREMENTS-A A-P10, docs/reference/REVIEW-STYLE.md. `standards/` does not exist in this repo (LOCAL.md mapping), so no named criterion beyond these.

**Verdict: NOT VERIFIED.** 0 critical, 1 major, 5 minor. M1, M3 and m1-m7 are closed. M2 is closed in form (displacement limit, stop rule, 22 N gone as a requirement) but the chosen 7 mm displacement itself over-strains the pads (section 3), so the proof can damage the trimmed mount it is meant to accept. Smaller number needed.

## 1. First-review findings

| Finding | Status | Evidence |
|---|---|---|
| M1 build order | Closed (one residual ambiguity, N2) | `a_build_steps.py:708,715` FC, spacers, E3a screws first; every tap "FC on, as flown" (l.715-719); `a_assembly_plan.py:88` (E3e caption "stacked and screwed first") and :91 (E3a "fitted before the E3e taps, checked here, final acceptance tap after them"); `TEST-PLAN-O4B.md:311` "Order" sentence. Step ids and order E3e, E3f, E3g, E3a, E3d, E3b unchanged; 77 steps per the builder (not re-counted, generated). Reads coherently start to finish except N2 and N3 |
| M2 unbounded proof | Closed in form, new major N1 on the magnitude | `a_build_steps.py:720` 7 mm feeler, x/y/z, 60 s each, "STOP at the first visible peel and never pull beyond 7 mm", force labelled EST and not a criterion, "22 N would imply about 17 mm"; `TEST-PLAN-O4B.md:311` same; `amodel/electrical.py:1045-1046` load_n text now the displacement proof. The only "22 N" left in source are the negative statements ("do not use a force target") in l.720 and TEST-PLAN l.311; BOM-A.csv and REQUIREMENTS-A.md carry none. 7 mm < 10 mm loop slack (l.708, 721) and > 6.8 mm computed travel: consistent (6.8 < 7 < 10); proof is explicitly before the loops |
| M3 stale PASS text | Closed | `claims_a1_flight.py:298` "FAILS on the estimate since T-135 ... 18.06 m/s at 1.949 kg, CLmax 0.75 EST ... Left failing, not tuned", TP-11 gate kept; `explain_a.py:333` same. Residual stale phrase in `explain_a.py:334` (N4) |
| m1 CLmax 0.81 | Closed | `redesign/params/CHANGE-LOG.md:988` row "D-275 review fixes" states CLmax 0.75 (0.81 is the A-P6 requirement); row 987 left untouched (append-only, correct) |
| m2 stale comments | Closed | `A.param:225` says BW 30; `A.param:239` "IS in the GM model since T-135 ... not run below 0.42"; `sitl/fu_cage.py:56` same; grep for "still NOT" / "NOT in the GM" returns nothing |
| m3 STALE marks | Closed | `gen_params_a.py:190-194` lean_belly_5ms_deg, wind_ge85_s, cn_beta, wind_peak start "STALE since T-135 ... effect judged small (mass +0.8 %, CG -0.9 mm), not re-run"; values unchanged. (`wind_cap_s` l.192 is an older run, unmarked, unaffected by this change) |
| m4 GM below 0.42 | Closed (stated "not run") | `gen_params_a.py:212`, `claims_a2_struct.py:171`, `REQUIREMENTS-A.md:43`, `A.param:239`, `fu_cage.py:56` all say points 0.42-1.00, below 0.42 down to Q_M_SPIN_MIN 0.23 "is not run" |
| m5 0.23 rows not stored | Accepted as stated | `T135_report.md` s4 note says derived, not stored; I did not re-open it beyond the builder's summary (report tail) |
| m6 SITL not re-run | Accepted as carried | CHANGE-LOG row 987 lists SITL/landing as stale, awaiting Dillon's approval |
| m7 GM margin thin | Accepted as stated | `gen_params_a.py:212-214` gives 2.03 / 2.06 / 2.09 with the 1.5 % grid note per builder; claim stays UNVERIFIED and gated by 7b |

## 2. Does the E3e / E3a sequence read start to finish

Sequence in `a_build_steps.py:715-722`: wedges, stack FC and screws, trim on tape and tap, coupon, bond (24 h), acceptance tap, 7 mm proof, loops and re-tap. E3a then only re-checks. Coherent, with two points:
- N2: "final acceptance tap" is defined as the one after the E3a screws, which is the E3e acceptance tap (screws already in), yet E3a's `line` (l.743) says "take the final acceptance tap" and its `checks` (l.747) hold no tap row. A student may take it twice or neither. Say once: the E3e acceptance tap is the final one; E3a repeats the tap only if a screw had to be fitted or re-snugged (l.746 does say that).
- N3: E3b (after E3a) solders the ESC ribbon and servo leads to the FC pads and E3h adds the other leads. The mount is tapped bare of leads and never re-tapped with them, while TP-10b 7b says "as flown". Pre-existing, not new from the fixes, but it undercuts "as flown". Add a final check tap after E3b/E3h or state the leads are strain-relieved on the wing and judged negligible (EST).

## 3. Is a 7 mm hand displacement sensible for these pads

Geometry (my estimate, stated assumptions, not in the repo): pad axes at 35.26 deg elevation, 45 deg azimuth, i.e. along (+-1, +-1, 1)/sqrt(3) toward the pad centre; the carrier displaced rigidly by d along x, y or z. By that symmetry each pad sees, for any one axis, an axial component d/sqrt(3) and a transverse (shear) component d sqrt(2/3).
- d = 7 mm: axial 4.04 mm over L = 6.35 mm = **64 % strain** (two pads in tension, two in compression), shear 5.72 mm = **shear strain 0.90**.
- Pad section 2.87-3.6 mm square, so slenderness L/s = 1.8-2.2. A 2:1 rubber post at 64 % compression combined with 90 % shear rolls over or buckles at its ends and loads the bond edges in peel, well outside the linear range the frequency model (`t115_mount12.pad_k`: shear plus bending in series, axial `E(1+2S^2)A/t`) assumes. Common practice for elastomer mounts is compression strain of the order 25-30 % or less in service (general knowledge, not looked up here: treat as EST).
- Rigid carrier is an upper bound: the 0.5 mm CF T-arms flex and take some of the displacement, so the pad strain by hand is somewhat lower. Unknown, not computed.
- Force: `pad_k` at E 1.14 MPa, 2.87 mm pad gives axial about 1,540 N/m and shear about 190 N/m per pad, so the pad-only stiffness along one axis is of order 2,500 N/m, i.e. possibly about 18 N at 7 mm against the quoted 9 N (from m w^2 = 1,294 N/m). The two differ because the frequency also includes arm flexibility; I could not reconcile them from the files. The 9 N is labelled EST and not a criterion, so no finding on the text, but do not tell students "about 9 N" as an expected reading.
- Meaning of the number: 6.8 mm is the linear-model travel of the withdrawn 231 m/s2 double-resonance case, now excluded from steady flight by Q_M_SPIN_MIN 0.23. Quiet-window flight travel at the 30 m/s2 limit is 30 / (2 pi 31)^2 = 0.8 mm. A hard-landing or crash peel load is the real bond risk and is not 7 mm of a hand pull either.

**Plain answer: the proof should be smaller.** Recommend 3 mm per axis (axial 29 %, shear 0.41 strain, about 4 x the quiet-flight travel and 3.7 x the 30 m/s2 travel margin), stop rule unchanged; the 10 mm loop slack and 6.8 mm statements stay as separate facts. If the conductor wants to keep the 7 mm to match the model, then state that pad strain is about 64 % axial and 90 % shear (EST), that the two compressed pads may roll over, and that a pad that has seen it must be re-tapped (the check already says "tap unchanged") and the confounding is accepted. I recommend 3 mm.

## Findings

### Critical
None.

### Major
- **N1. The 7 mm displacement proof over-strains the pads** (`a_build_steps.py:720`, `TEST-PLAN-O4B.md:311`, `electrical.py:1046`). About 64 % axial and 90 % shear strain on 1.8-2.2 slenderness pads, hand-applied on three axes after the pads were trimmed to a 29.3-32.5 Hz band: a go/no-go step that can alter the tuned mount it accepts, and whose follow-up tap cannot separate bond damage from pad softening. Fix: reduce to about 3 mm (or justify 7 mm with a strain basis), keep the stop rule, re-state the 9 N figure as unreliable (or drop it).

### Minor
- **N2.** "Final acceptance tap" is stated three ways (E3e l.719, E3a l.743, l.746); say that the E3e post-cure tap is the final one unless a screw was refitted in E3a (`a_build_steps.py:719,743,746`, `a_assembly_plan.py:91`).
- **N3.** The tap is "as flown" but the FC leads are soldered later (E3b/E3h); no re-tap with leads (`TEST-PLAN-O4B.md:311`, pre-existing).
- **N4.** `explain_a.py:334` limit_why for CL-A-STALL-PRED still says "At most the 17 m/s cruise speed" while the claim limit is 18 m/s (pre-existing, next to the fixed M3 text).
- **N5.** `T135_report.md` section 1 (l.68-73) still presents the 22 N pull as the design, with the correction only in the appended "Review fixes" section; add a one-line "superseded" pointer at l.68 so a reader of s1 is not misled. CHANGE-LOG row 987/D-274 row (22 N) were left as history, which is correct for an append-only log.
- **N6.** The 9 N expected force (l.720, TEST-PLAN, `electrical.py:1046`) may be low by up to about 2x by my pad-only estimate (section 3). Labelled EST, so minor.

## Process
`plans/agent-log.jsonl` does not exist in this repo (LOCAL.md: agent log not adopted). From the brief: builder applied the fixes (T135_report.md "Review fixes"), this is a second fresh reviewer, model Sonnet 5.5, read-only; I launched nothing. No process miss assessable.

## Non-blocking suggestions
- Could be simpler: if the 3 mm proof is adopted, the 10 mm loops and the proof are one inspection each; consider dropping "pull beyond 7 mm" wording entirely and say "never more than 3 mm".
- Remove: the "9 N expected" sentence from three places; it invites students to use force as a criterion, which the text forbids.
- E3a could be reduced to the "carrier moves freely" check only, since the screws and the tap are in E3e.
