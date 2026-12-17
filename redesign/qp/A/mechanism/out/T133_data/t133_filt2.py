"""T-133 1d B2: GM-only screen of the roll fix (D1, flying stop, f x0.9 / x1.0, zeta 0.035 / 0.14).  python -I t133_filt2.py (A_FC_SOFT=0)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_filt as T
if __name__ == '__main__':
    cases = [('lower', 'petg', 'pad soft', 'hi'), ('lower', 'al6061', 'pad nom', 'hi'), ('nominal', 'al6061', 'rigid+rot', 'hi'), ('lower', 'al6061', 'rigid+rot', 'nom'), ('nominal', 'al6061', 'pad soft', 'kd')]
    sets = sys.argv[1].split(',') if len(sys.argv) > 1 else ['F0r base', 'F2 notch 120/80/30', 'F7 notch 125/60/30', 'F8 F2 + rll FLTD 60', 'F9 F2 + rll FLTD 45', 'F10 F7 + rll FLTD 60']
    args = [(c, k, sc, z) for c in cases for k in sets for (sc, z) in ((0.9, 0.035), (0.9, 0.14))]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(18) as ex: out = list(ex.map(T.screen_one, args, chunksize=1))
    json.dump(out, open('filt_screen%s.json' % (sys.argv[2] if len(sys.argv) > 2 else '2'), 'w'), indent=1)
    for k in sets:
        for sc, z in ((0.9, 0.035), (0.9, 0.14)):
            rs = [o for o in out if o['filt'] == k and o['z'] == z]
            g = {ax: min(min(o['gm'][ax].values()) for o in rs) for ax in ('pit', 'rll', 'yaw')}
            pm = {ax: min(o['pm'][ax][0] for o in rs) for ax in ('pit', 'rll', 'yaw')}
            print('%-22s x%.1f z %.3f | GM pit %.2f rll %.2f yaw %.2f | rigid PM %.1f / %.1f / %.1f deg, rll crossover %.2f Hz' % (k, sc, z, g['pit'], g['rll'], g['yaw'], pm['pit'], pm['rll'], pm['yaw'], rs[0]['pm']['rll'][1]), flush=True)
