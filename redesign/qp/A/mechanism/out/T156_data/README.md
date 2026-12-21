# T156 plan (D-282 roll gains x0.95, D-283 damper 40,000 cSt)
1. A.param roll gains + comment
2. grep other places (roll gains, 35,000 cSt); generated files via generators
3. gen_params_a.py: gm arrays, vib notes, damper, roll A1, hover, SITL notes
4. CHANGE-LOG rows D-282, D-283
5. run_all, ledger_audit
6. T156_report.md
Status: started
Status: step1 A.param done
Status: steps 1,2,3 patch applied; next linkage_loads_check rerun, run_all, CHANGE-LOG, docs, report
Status: params, build text, CHANGE-LOG, README/CLAUDE done; run_all 0 fails; remaining: report
Status: DONE, see ../T156_report.md
