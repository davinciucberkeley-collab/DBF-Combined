"""T-151D item 2: vib_inband_corners by the T-085 method (T085_data/t085_bounds.py: t085_modes.solve, strong = cx or cy >= 0.5, 60-400 Hz) on the CURRENT model (span A_SPAN default 0.95, CAD lumps).
Credible bound = cell nominal, hub al6061, pad nominal (50 A) tray 24 (gen_params_a.py note); also all five pad cases and the lower-bound cell for context.
Band A: T-085 band 94-321 Hz (old mass). Band B: band at 1.9625 kg from T115_data/t115_lib.rpms (95.63-325.19 at 1.9305 for reference).
python -I t151d_corners.py > t151d_corners.txt"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); T085 = os.path.join(HERE, '..', 'T085_data'); T115 = os.path.join(HERE, '..', 'T115_data')
sys.path.insert(0, T085); sys.dont_write_bytecode = True
import t085_bounds as B
T = B.T
sys.path.insert(0, T115)
import t115_lib as X
for k, v in B.CASES.items(): T.PACKS[k] = v
r = X.rpms(1.9625); BL, BH = r['band_lo'], r['band_hi']; r0 = X.rpms(1.9305)
print('span env A_SPAN=%s; band A 94.0-321.0 (T-085); band B at 1.9625 kg %.2f-%.2f Hz (rpm_lo %.1f rpm_lean %.1f); at 1.9305 kg %.2f-%.2f' % (os.environ.get('A_SPAN', 'default'), BL, BH, r['rpm_lo'], r['rpm_lean'], r0['band_lo'], r0['band_hi']))
cred = 'pad nom (50A, E 2.456, zm 161), tray 24'
print('| cell | hub | pad case | corner | strong modes 60-400 Hz (f, cx/cy) | in band A | in band B |'); print('|---|---|---|---|---|---|---|')
tot = {}
for cell in ('nominal', 'lower'):
    for nm in (cred,) + tuple(k for k in B.CASES if k != cred):
        for kind in B.KINDS:
            F, res = T.solve(kind, cell, 'al6061', nm); rows = B.strongrows(res)
            a = [x for x in rows if 94.0 <= x[0] <= 321.0]; b = [x for x in rows if BL <= x[0] <= BH]
            tot[(cell, nm, kind)] = (len(a) > 0, len(b) > 0)
            print('| %s | al6061 | %s | %s | %s | %s | %s |' % (cell, nm, kind, '; '.join('%.1f (%.2f/%.2f)' % (f, cx, cy) for f, cx, cy, e, v in rows) or 'none', 'IN' if a else 'out', 'IN' if b else 'out'), flush=True)
print()
for cell in ('nominal', 'lower'):
    print('credible bound %s cell / al6061 / %s: corners with a strong mode in band A = %d of 3, band B = %d of 3' % (cell, cred, sum(tot[(cell, cred, k)][0] for k in B.KINDS), sum(tot[(cell, cred, k)][1] for k in B.KINDS)))
