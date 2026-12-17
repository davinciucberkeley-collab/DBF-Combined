# T-168 plan
1. Read gen_interfaces.py lines 59-61 and grep readers of limit_g / _note of mass_budget.json.
2. Read predicted mass and flying limit from redesign/qp/A/proofs/out/graph.json (CL-A-MASS-PRED, CL-A-WINDOW-MASS) at write time; no typed numbers.
3. Set _note and limit_g (g, rounded) in gen_interfaces.py only.
4. Run build_a.py (build_a.log), git diff --stat model/, tools/refresh.py --check (refresh_check.log); no refresh.py.
5. Write ../T168_report.md.
