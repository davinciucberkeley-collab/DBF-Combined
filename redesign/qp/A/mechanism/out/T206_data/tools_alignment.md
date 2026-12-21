# T-206b tools alignment with D-286 (m = basic x gf / (1 - overrun_frac))

## Edits (only these two files)
- tools/davinci_verify_a.py:40 template of CALC-A-MASS-PRED
  - before: `{P:mass.basic_cad_kg} * {P:mass.growth_factor} + {P:mass.overrun_frac} * {P:req.mass_gate_kg}`
  - after:  `{P:mass.basic_cad_kg} * {P:mass.growth_factor} / (1 - {P:mass.overrun_frac})`
- tools/sensitivity_a.py fam_mass (about :239-240; the only place predicted mass is computed or scaled)
  - before: `s = (target - vals["over"] * vals["gate"]) / other`  (comment m = basic*gf + over*gate)
  - after:  `s = target * (1 - vals["over"]) / other`  (comment m = basic*gf/(1-over) (D-286))
- tools/sensitivity_a.py:623 report text: now `basic_CAD x growth_factor / (1 - overrun_frac) (MASS-GATE s7; D-286)`.
  Note: the old code read vals["gate"], an input the graph node no longer has (inputs: basic, gf, over).

## Checks (offline; no network, token not read)
- `python -I tools/davinci_verify_a.py --branch verify-a-00000000-1 --dry-run`: ran, exit 0 (live 14, stored 58, skipped 22, "nothing sent").
  It has no formula self-check, so the template was evaluated locally with params-A.json values:
  1.71424 * 1.1174 / (1 - 0.032) = 1.978813818181818; graph.json CALC-A-MASS-PRED m_kg = 1.978813818181818; diff 0.0 < TOL 1e-3, PASS.
- `python -I tools/sensitivity_a.py --out redesign/qp/A/mechanism/out/T206_data/sensitivity_after`: ran, wrote sensitivity_after.md/.json here.
  Dated audit docs/audits/2026-12-08-sensitivity.* not touched. No test existed before the edit (test-first not applicable); the new input scales are exactly 1+d, as the formula requires.

## Sensitivity comparison (baseline 1.9788 kg now; dated audit baseline 1.9625 kg)
- Claims with margin under 5 % or failing: 12 now, 12 in the dated audit (unchanged count).
- Flips to fail (both levers, basic_CAD and growth_factor, identical):
  | mass | now | dated audit |
  |---|---|---|
  | +1 % | CL-A-CRUISE-AVAIL, CL-A-STALL-PRED (1.9986 kg) | none (1.9822 kg) |
  | +2 % | same two (2.0184) | same two (2.0018) |
  | +3 % | same two (2.0382) | same two (2.0214) |
  | +5 % | same two (2.0778) | same two (2.0607) |
- Reason for the +1 % change: the baseline now includes the D-286 mass (1.9788 vs 1.9625 kg), so +1 % is a higher absolute mass; the two claims have less room.
- Section numbering shifted (thin-claims section at line 266 vs 257); the per-claim detail was not diffed.

## Not checked
- No live DaVinci run (forbidden here); the live template was checked only by local evaluation.
- Other 11 thin claims were not compared one by one against the dated audit beyond the count.
