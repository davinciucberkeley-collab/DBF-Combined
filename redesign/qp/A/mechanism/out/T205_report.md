# T-205 report: build-overrun allowance = 3.2 % of predicted mass (AM-230, D-286), 2026-12-09

Outcome: DONE. New predicted mass 1.978814 kg (was 1.962532). run_all rc 0, fails 0 of 114 claims. Nothing committed or pushed; no web, sim, FE, landing, SITL or film run; ../dbf-hangar and redesign/site/reel/ untouched.

## Formula
| | Before | After |
|---|---|---|
| Where | redesign/qp/A/proofs/claims_a1_flight.py:75-79 (CALC-A-MASS-PRED), inputs basic, gf, over, gate = P:req.mass_gate_kg | same lines: `basic * gf / (1 - over)`, no gate input |
| Formula | m = basic x gf + over x gate | m = basic x gf / (1 - over) (self-consistent: overrun = over x m) |
| Param note | gen_params_a.py:138 (-> params-A.json:326-331) "of the gate ... 48 g" | basis: of predicted mass (AM-230, D-286); was of the 1.47 kg gate |
Other places the term exists: tools/davinci_verify_a.py:40 and tools/sensitivity_a.py:623 repeat the OLD formula as text / expression (not changed: not part of the chain; flagged, see Not checked); hangar importer dbf_claims.py:25 and calcs/concept_a.py:77-78 are in ../dbf-hangar (not touched; the hangar still computes the old way). req.mass_gate_kg untouched (1.47).

## Numbers (kg)
m_base = 1.71424 x 1.1174 = 1.915492; old overrun 47.04 g, old predicted 1.962532 (CHAIN 1.963); new overrun 63.32 g (0.032 x 1.978814), new predicted 1.978814 (CHAIN 1.979), +16.28 g (+0.83 %). The scout's non-self-consistent 1.9783 differs by 0.5 g (0.032 x 0.016 kg second-order term).

## Moved claims (9 of 114; 0 fail; full table T205_data/margins_before_after.md)
| Claim | Value before -> after | Limit | Margin before -> after |
|---|---|---|---|
| CL-A-STALL-PRED | 17.876 -> 17.950 m/s | 18 | +0.69 % -> +0.28 % |
| CL-A-CRUISE-AVAIL | 207.74 -> 203.36 s | 201.58 | +3.06 % -> +0.88 % |
| CL-A-MASS-GATE-ROOM | 1.9625 -> 1.9788 kg | 2.1627 | +9.25 % -> +8.50 % |
| CL-A-WINDOW-MASS | 2.1627 kg | 1.9625 -> 1.9788 | +10.20 % -> +9.29 % |
| CL-A-TW-FRESH-PRED | 2.293 -> 2.274 | 2 | +14.6 % -> +13.7 % |
| CL-A-TW-SAG-PRED | 2.025 -> 2.008 | 1.6 | +26.6 % -> +25.5 % |
| CL-A-WINDOW-PRED | 9.83 -> 9.42 % | 5 | +96.6 % -> +88.4 % |
| CL-A-MASS-PRED / MASS-USER | 1.9788 kg | 20 / 25 | +90.19 -> +90.11 % / +92.15 -> +92.09 % |
Flying CG, SM and all other claims unchanged (CG does not use the allowance). Other thin claims (CL-A-ASSY-* etc. with margin 0.0) are count-type, unchanged.

## Thin / derived
- Stall and cruise are both under 1 %. Stall break-even mass about 1.990 kg (11 g room, was 27 g); cruise break-even about 1.9855 kg (about 7 g room; T-204 scout bisection with the same formulas, not re-run here). Needed CLmax for 1.3 Vs = 18: 0.746 nominal, 0.768 at mass +3 % (hand scaling by mass ratio 1.0083, not a chain run).
- FINDING: CL-A-WINDOW-MASS-STATIC (information, no limit) = 1.9705 kg is now 0.4 % BELOW the predicted 1.979 kg: with the Lua spin-cap script not running, the +-5 % window no longer covers the predicted mass. Texts updated (claim `how`, A.param comment); fly only with the script loaded.

## Files changed (hand-edited)
Code: redesign/qp/A/proofs/claims_a1_flight.py, explain_a.py (cards and LaTeX), gen_params_a.py. Docs: CLAUDE.md, README.md, redesign/README.md, docs/DEMO-INDEX.md, docs/integration/team-handoffs.md, redesign/qp/A/{REQUIREMENTS-A.md, TEST-PLAN-O4B.md, MISSION.md, BUILD-GUIDE-A.md, A.param (comment only), cad/a_build_steps.py (text), cad/model/mass_budget.json (_note)}, redesign/params/CHANGE-LOG.md (D-286). Regenerated: params-A.json, claims.a1_flight.json, proofs/out/*, refresh outputs. cad_mass.json and part masses: unchanged (git status clean for sitl/cad_mass.json; the change does not touch CAD).

## Leftover 1.9625 / 1.963 (live files), all justified
CLAUDE.md:33 (the "was ... 1.963" clause) and :40 (gain margin re-run at 1.9625 kg: stored FE/vibration run); README.md:22-25 (sims / landing at 1.9625 kg, now flagged "run at 1.9625 kg, not re-run"); redesign/README.md and DEMO-INDEX.md (same sim sentence); params-A.json and gen_params_a.py notes, claims_a1_flight.py / claims_a2_struct.py / claims_a0_base.py how-texts (describe stored sim / FE / landing runs at 1.9625 kg); A.param:120,186 (vibration re-run and Vs comment at 1.9625 kg: sim basis); TEST-PLAN-O4B.md:361,371 and REQUIREMENTS-A.md:28,46 (dated sim / CG statements at 1.9625 kg); mechanism/out/D27x-D28x_sims (run records); docs/session-state.md:16,22 (dated checkpoint records). Dated records (CHANGE-LOG history, audits, knowledge, ledger, overnight log, spec-amendments, reports) not rewritten.

## Verification
run_all after: T205_data/run_all_after.txt (rc 0, fails 0); before = committed proofs/out/CHAIN.md (T205_data/CHAIN_before.md) and committed graph.json. Refresh sequence: T205_data/refresh.log (see Stale). ledger_audit and check_mfg_strategy: see below.

## Not checked / stale
- Sims, FE, landing, SITL, vibration gain margin (2.13), structures: made at 1.9625 kg, not re-run (AM-230). Sensitivity audit and the mass +3 % / thrust -3 % stress cases not re-run.
- tools/davinci_verify_a.py:40 and tools/sensitivity_a.py:623 still show the old formula text; the hangar (calcs/concept_a.py, importer map) still uses gate x overrun, so hangar values will differ from ours until its owner applies the same change.
- Film and Explorer: manual targets, not rendered or accepted. .claude/session-state.precompact.md is hook-protected, not edited.

## Refresh and audits (final)
refresh, cache_tags (2 updated), refresh, --check done (T205_data/refresh.log is partial; full output in the task log): the a_build_steps.py text edit made refresh re-run gate_build (3-D build gate, about 34 min) and ga_sheet; both rebuilt, no failure reported. --check: film, sims, replays, explorer stale (manual / downstream; not rendered, not accepted). ledger_audit: 0 errors (126 requirements, 204 tasks). check_mfg_strategy: PASS (58 lines, goods 1408.30). sitl/cad_mass.json unchanged.
