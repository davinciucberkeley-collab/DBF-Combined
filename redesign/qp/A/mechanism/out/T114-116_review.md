# Review: T-114 (D-271), T-115 (D-272), T-116 (D-273), fresh reviewer, 2026-12-03

Commit 3310868a on redesign/v1. Criteria: task-ledger acceptance columns; CLAUDE.md hard constraints and working rules; docs/spec-amendments.md AM-102..AM-110; docs/reference/REVIEW-STYLE.md. There is no `standards/` folder and no `plans/agent-log.jsonl` in this repo; LOCAL.md maps them to the above. Not run, per brief: 3-D gates, sims, FEA.

## Validators run
- `python -I redesign/qp/A/proofs/run_all.py`: exit OK, "status: UNVERIFIED 250, PROPOSED 20, CHECKED 321, VERIFIED 0; fails 0", "OK: every stored number re-computes". Re-running left the working tree unchanged (git status still only docs/session-log.md modified), so the stored claims are reproducible.
- `python -I tools/ledger_audit.py`: 113 requirements, 116 tasks, 0 errors; T-114/115/116 are 3 of the 5 READY FOR REVIEW rows.
- Gate logs read, not re-run (redesign/.refresh_work/): log_gate_cad.txt "collide_a: PASS (623 bodies in 134 parts, 3 poses, 835 s)", 0 penetrations in 3 poses, 0 wire-end / fold faults; log_gate_build.txt "77 steps ... 134 parts placed of 134; steps with a blocked path or no support: 0"; log_gate_glb.txt "collide_glb_a: PASS (134 part bodies, 45 wire strands)", 0 pairs, 0 unseated, 0 bad entries. Logs are timestamped 04:02 / 05:00 / 05:20 on 2026-12-03, after the last CAD source edit I could find (cad/amodel/wing.py 00:13, cad/a_build_steps.py 03:47), so they cover the CUP_STEP_L loft. The ledger figures (623 / 134 / 3 poses / 77 / 134 / 45) match the logs.
- Limit comparison, `git show 71d05f14:` vs HEAD for claims.a0..a3 JSON and params-A.json (all claim limits resolved through P: refs):

| Claim | Old limit | New limit | Judgement |
|---|---|---|---|
| CL-A-MASS-PRED | <= 1.47 (mass_target) | <= 20 kg (mass_carry, AM-103) | Authorised by AM-103; check is now near-vacuous (+90 %), honest about it |
| CL-A-MASS-GATE-ROOM | <= 1.47 gate | <= CL-A-WINDOW-MASS 1.971 kg | Replaced by a physical limit; authorised by AM-103 |
| CL-A-CUTS-REQUIRED | present | removed | Retired with reason in D-273 (counted cuts toward the retired target); acceptance allows "retired with reason" |
| CL-A-VIB-IN-BAND | <= 0 (value 3, FAIL) | no limit, "information only" | Authorised by AM-106 ("Use forced response"); forced-response limits kept |
| CL-A-HORN-BEARING-HOLD / -STALL | PETG 20 MPa | CF 220 MPa (EST) | Material changed by D-271; allowable is EST, see T-114 findings |
| CL-A-HORN-SHEAROUT-STALL | PETG 11.55 | CF 30 MPa (EST) | same |
| CL-A-ELEVON-SKIN-HOLD/-STALL, CL-A-HORN-STRAP-STALL | n/a | new | New claims, EST allowables |

No other limit changed: CL-A-VIB-FC 30 m/s2, GM and GM-SHIFT 2.0 (req.vibe_max_ms2, req.gm_min equal in both revisions), foam shear 85.8 kPa, free play 1.0 deg, CL-A-STALL-PRED 18.00 m/s, CL-A-CRUISE-NEED 201.6 s are unchanged. No numeric limit was loosened without a user amendment.

## T-114 (D-271 elevon load path)
Claims (run_all now): CL-A-HORN-RIB-FOAM-HOLD 11.57 kPa (+87 %), -STALL 53.82 (+37 %), CL-A-ELEVON-TORSION-FOAM 11.57 (+87 %), CL-A-HORN-BEARING-HOLD 36.77 / -STALL 81.82 MPa (+83 / +63 %), CL-A-LINKAGE-FREEPLAY 0.863 deg (+14 %); also new skin / strap claims and CL-A-HORN-SHEAROUT-STALL 20.8 vs 30. All PASS, fails 0. Servo factor 1.644 / cold 1.596 and flutter lowest onset 30.0 vs 28.8 m/s are thin (+10 %, +6 %, +4 %) but pass, and the limits are unchanged.

Findings
- **Major (acceptance wording): "with sourced allowables" is not met for three of the new allowables.** knowledge/elevon-load-path-2026-12-02.md states "no sourced 1080 wet-layup strengths"; glass skin shear 25 MPa, strap bond 5 MPa and CF bearing 220 MPa (0.4 x NCAMP 551 MPa autoclave) are labelled EST in params-A.json and D-271 (CLAUDE.md "label estimates as estimates": satisfied). Only CF shear-out 30 MPa (low end of a sourced range) and the cold-viscosity factor (Dow PMX-0210 data sheet) carry a source. Passing on EST allowables is a legitimate analysis pass, but it does not meet the column as written. Coupon tests TP-16 / TP-17 are named as the closure. Fix: conductor amends the acceptance to "labelled EST, coupon-confirmed at TP-16/17", or finds sources.
- **Minor: stale 50,000 cSt text remains** (M3 of the earlier review only partly fixed). `proofs/gen_params_a.py:274` / params-A.json:1450 `servo_speed_margin_r2` note still says "damper 0.0392 N m with the 50,000 cSt fluid" while the design and the 1.414 value use 35,000 cSt (0.02744). Fix the sentence; no numbers change.
- **Minor:** the five named claims have no plain-English card (run_all warning for CL-A-HORN-RIB-FOAM-HOLD, -STALL, ELEVON-TORSION-FOAM, HORN-BEARING-STALL, LINKAGE-FREEPLAY). Presentation only.
- Gates: pass with consistent evidence (above). CHANGE-LOG D-271 cites knowledge/ files and the Dow data sheet with the read date, labels EST allowables, gives before / after numbers that match run_all (foam 11.6 / 53.8, skin 3.38 / 15.74, strap 0.06, bearing 81.8, shear-out 20.8, free play 0.863, servo 1.644 / 1.596).

Verdict T-114: **NOT VERIFIED COMPLETE yet.** The five claims pass and the gates pass, but the acceptance says "sourced allowables" and three are EST. One conductor edit (amend the acceptance to EST + TP-16/17, plus the one-line stale note) closes it; no re-run is needed.

## T-115 (D-272 vibration E2 + motor cup FEA)
Claims: CL-A-VIB-FC 29.56 <= 30 (+1 %), CL-A-VIB-GM 2.41 >= 2.0, CL-A-VIB-GM-SHIFT 2.37 >= 2.0, CL-A-VIB-IN-BAND now information only. Matches the ledger. Basis is forced response per AM-106; limits for FC and GM are unchanged.

Review M1-M4 (T115_review.md) vs the current tree
- **M1 (cup step spot, unconverged): resolved.** T115_cup_fea.md "Review M1 response" agrees with the review: it concedes h^-0.5 growth, withdraws the false "doubling" sentence, locates the peak (re-entrant edge where two fillet prisms meet), reports one trial that failed and was not kept, then adds a 1.5 mm loft + cone (wing.py CUP_STEP_L, shared with fea_arm.py). The new ladder is 0.20 / 0.12 / 0.08 mm: S2 13.09 / 14.33 / 13.28, F1 3.38 / 3.47 / 3.22, so 0.12 -> 0.08 is -7 % (criterion 10 %), not growing. Utilisation arithmetic re-checked: 3.22 x 2.156 / 20 = 0.347 (0.35), 13.28 / 20 = 0.664 (0.66), 7.16 / 20 = 0.36. Matches the ledger "util <= 0.66". Caveats: the interlayer figure 7.1 / 9.5 = 0.75 is scaled, not re-run, and 9.5 MPa and the 30 N strike are EST; stated in the note. I did not re-run FEA (brief).
- **M2 (print orientation): resolved.** a_build_steps.py:259 now reads "sleeve (arm axis) vertical, motor plate standing as a wall (D-272)"; BUILD-GUIDE-A.md lines 80 and 521 agree and show 11.6 g.
- **M3 (stale 50,000 / x4): mostly resolved.** T114_design.md Addendum 2 records the 35,000 cSt / x2.8 change; SRC-A-D195FL and linkage_loads_check.py:85 are corrected; BOM R12 is 35,000 cSt. One leftover: see the T-114 minor finding (gen_params_a.py:274).
- **M4 (doubler bore 10.2 vs 10.0 stock): resolved by marking, not by geometry.** The wing.py comment now says the ID is sanded to about 10.2 mm, wall 1.0 -> about 0.9 mm (EST), stop at 0.85, measured on arrival at build step B0g1 (exists in a_build_steps.py and BUILD-GUIDE-A.md). CAD still draws 10.2 mm, which is acceptable under the CAD-fidelity rule because the unknown is flagged; no strength row covers the sanded doubler (noted in the comment).

D-272 sims (AR-020) REPORT.md vs table.txt / land_d272.txt: every number I compared matches (T074 0.52 / 0.54 / 0.54, Z5 0.49 / 0.51, RQ5 0.64, RQ4 0.73 / 0.77, elevon 19.1 / 19.7 deg, sat 0 / 0.1 s, NP44 0.43, FWDCG 0.68 and 0.86 at 20.0 deg, sat 0.3 s; landing 8 rows including 19.96, 20.07 FAIL, 17.52, 16.89, n, tilt and rib RF). Hover rows were taken from the report only (hover_d272_wsum.txt not opened); table.txt shows all 8 hover runs armed and reached altitude.

Findings
- **Minor: ledger acceptance text "limits unchanged" is not literally true** for CL-A-VIB-IN-BAND (limit removed under AM-106). The CHANGE-LOG and A-P10 do say so; add "AM-106" to the ledger row.
- **Minor: records disagree on the flying CG / mass.** D-272 text says "predicted 1.935 kg" and SITL "flying CG 28.15 mm" (AM-107 round) while the AR-020 round and run_all use 1.934 kg and 27.76 mm. The later numbers govern; reconcile the sentence.
- **Minor (carried, not new): margins are thin.** CL-A-VIB-FC +1.3 %, landing 19.96 vs 20 mm (0.04 mm), RQ4 19.1-19.7 vs 20 deg stop. The forward-CG corner (23.12 mm) FAILS pitch use (0.68, RQ4 0.86 at the stop) and landing 20.07 mm, reported as informational. The "aft stop only" rule is stated in D-272 and TEST-PLAN-O4B.md; the pass holds only inside that operating rule. Single-sample sim cases (scatter 0.01-0.03).
- **Minor: Explorer landing replays stay on the T-098 (1.881 kg) basis**, disclosed in REPORT.md as a pending decision. Not a gate item.
- REPORT.md states "Model version: git HEAD 71d05f14 plus the uncommitted tree; ArduPlane.elf not re-hashed". Provenance is honest; the commit now exists (3310868a).

Verdict T-115: **VERIFIED COMPLETE** against its acceptance (four claims PASS in run_all, FC / GM limits unchanged, forced-response basis, review majors M1-M4 closed, gates pass), conditional on the minor ledger wording fix. The reviewer did not independently re-run FEA or sims; evidence is the recorded outputs, which I cross-checked.

## T-116 (D-273 mass gate re-derived)
Claims: CL-A-MASS-PRED 1.934 kg <= 20 (+90 %), CL-A-MASS-GATE-ROOM 1.934 <= 1.971 (+2 %), CL-A-CRUISE-AVAIL 214.9 s vs 201.6 (+7 %), CL-A-STALL-PRED 17.99 <= 18.00 (+0 %), CL-A-CUTS-REQUIRED retired with reason. Physics checks at 1.934 kg: T/W, window, stall, cruise pass in run_all; SITL / landing at 1.934 kg pass at the flying CG (see T-115). Hover budget re-derived from QLAND settings (ardupilot.org qland-mode, read 2026-12-02 per CHANGE-LOG) under AM-105; I did not re-open the URL.

Findings
- **Major (record integrity): the D-273 CHANGE-LOG row is stale.** It still says CRUISE-AVAIL 218.2 s, margin "1.922 kg, +2 %", STALL-PRED 17.94 and "$7.81 margin"; after D-272 the claims are 214.9 s, 1.934 kg, 17.99 and the margin is $2.35. The ledger row has the right numbers; the CHANGE-LOG (the place the team logs design decisions) does not. Append a dated correction, do not rewrite history.
- **Minor: STALL-PRED passes at 17.99 vs 18.00 on CLmax 0.75 EST.** The limit was not relaxed (verified). The pass is only honest as "not failing"; the CHANGE-LOG already says no mass may be added without a re-check. The D-272 offsets that bought the margin (splice 30 -> 20 mm, cover 0.5 -> 0.4 mm) are paper mass cuts; revert the splice to 30 mm if the weigh-in disagrees.
- **Minor: CL-A-MASS-PRED vs 20 kg is a vacuous check** (+90 %). It is what AM-103 asked for; the real constraint is MASS-GATE-ROOM (+2 %). Say so on the claim card so the +90 % is not read as slack.
- Cruise-time basis changed (hover 180 -> 161.7 s) under AM-105, the need 201.6 s is unchanged, and the new value passes at 214.9 s after the D-272 mass; no limit relaxed.

Verdict T-116: **VERIFIED COMPLETE conditional on the CHANGE-LOG correction** (the claims, limits, and physics checks meet the acceptance; the stale decision-log row is the only defect). If the conductor wants strictness, hold as NOT VERIFIED until the correction is appended.

## Process
`plans/agent-log.jsonl` does not exist here (LOCAL.md maps process to the ledger and docs/session-state.md); agents, models and steps for T-114..T-116 could not be read from a log. The ledger rows give routing "C (S scout, S builder)" for T-114/115 and "C" for T-116. Process miss under standards/agents.md: no per-agent record is kept, so model / step accountability is unreviewable. Also, docs/session-state.md lines 17-18 are the only note that this review was pending.

## Non-blocking suggestions (simpler / removable)
- T114_design.md keeps the superseded 50,000 cSt section above Addendum 2; collapse it to a pointer instead of keeping two designs.
- FC carrier + spacers + wedges (AVN-011/012/013) add three parts for 1.3 % sweep margin; once margins are settled, test merging wedges into the carrier print.
- Delete the vacuous CL-A-MASS-PRED, or merge it into MASS-GATE-ROOM, rather than keeping a +90 % card that implies slack.
- If the weigh-in shows no stall problem, revert the splice allowance to 30 mm (honest value) rather than carrying a paper cut.

## Summary table
| Task | Verdict | Blockers | Majors | Minors |
|---|---|---|---|---|
| T-114 | NOT VERIFIED COMPLETE (acceptance says "sourced allowables"; three are EST) | 0 | 1 | 2 |
| T-115 | VERIFIED COMPLETE (after minor ledger wording) | 0 | 0 | 4 |
| T-116 | VERIFIED COMPLETE conditional on CHANGE-LOG D-273 correction | 0 | 1 | 3 |
