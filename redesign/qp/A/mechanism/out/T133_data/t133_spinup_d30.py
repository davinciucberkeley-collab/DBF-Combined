"""T-133 review fixes M4 (b), information only: spin-up (600-6,000 rpm) FC acceleration for the D-274 pads (D30 Gent 30A 2.865 mm; D30b BS 903 3.35 mm), t133_spinup.spin.
python -I t133_spinup_d30.py   (A_FC_SOFT=0)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_filt as F
import t133_spinup as SP
for key in ('D30', 'D30b'):
    for zi in (0.035, 0.07, 0.14):
        for pos, x in (('fly', SP.S.X_FLY), ('fwd', SP.S.X_FWD)):
            r = [SP.spin(F.GEO[key], zi, c, x) for c in SP.CASES]
            print('%s zeta %.3f %s: peak below 6,000 rpm %s' % (key, zi, pos, ' | '.join('%s %.2f m/s2 @ %.0f rpm' % ('/'.join(c), a, rp) for c, (a, rp) in zip(SP.CASES, r))), flush=True)
