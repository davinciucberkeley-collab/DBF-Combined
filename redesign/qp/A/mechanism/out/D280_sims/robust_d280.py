"""T-145 stage F: robustness rows (as T143_report.md): tools/sensitivity_a.py used as a module, Ev overrides in memory; nothing written. python -I robust_d280.py"""
import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.dont_write_bytecode = True
import sensitivity_a as S
print('MASS0', S.MASS0, 'derate nominal', S.N.get('P:prop.derate', {}).get('value'))
cases = {'nominal': {}, 'mass +3 %': {S.MASS_ID: S.MASS0 * 1.03}, 'derate 0.90': {'P:prop.derate': 0.90}, 'both': {S.MASS_ID: S.MASS0 * 1.03, 'P:prop.derate': 0.90}}
for cid in ('CL-A-STALL-PRED', 'CL-A-CRUISE-AVAIL'):
    c = S.N[cid]
    for k, o in cases.items():
        m = S.Ev(o).margin(c)
        print(cid, k, None if m is None else 'value %.4g limit %.4g margin %+.1f %%' % (m[0], m[1], 100 * m[2] if abs(m[2]) < 5 else m[2]))
