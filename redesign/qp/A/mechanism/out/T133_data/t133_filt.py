"""T-133 1d: flight-controller filter sets in the GM model (sitl/fu_cage.py loop(): PID with D filter FLTD, 2nd-order gyro LPF, motor lag, delay, optional notches).
Base = A.param D-191 set as FC.A_PARAM_D191 (pitch gyro 60 / FLTD 60 / P 0.12 / D 0.0012; roll gyro 60 / FLTD 32 / P 0.20 / D 0.003; yaw gyro 60 / FLTD 32 / P 0.37).
Notch (ArduPilot INS_HNTC2_*, MODE 0 = fixed): fu_cage notch tuple (f, q, depth) with q = FREQ / BW, depth = 10^(-ATT/20); a gyro notch filters every axis.
Filter set per candidate: the candidate name ends with '[<set>]'; t115_lib.do is wrapped so the set is applied in the worker before the GM.
python -I t133_filt.py      GM-only screen (A_FC_SOFT=0)"""
import sys, os, math, copy, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import t133_geo_cands as GC
S = GC.S; X = GC.X; KW = GC.KW
FC = X.FC
BASE = copy.deepcopy(getattr(FC, "A_PARAM_D191_ORIG", FC.A_PARAM_D191))   # D-191 set without the D-274 notch / roll FLTD (fu_cage.py now carries them in A_PARAM_D191)
FC.A_PARAM_GM = FC.A_PARAM_D191   # t115_lib.gm_node reads FC.A_PARAM_GM (else the D-191 record); do() / screen_one() fill this dict with the filter set


# notch Q: firmware formula (fu_cage.ap_notch_q, NotchFilter.cpp calculate_A_and_Q) since the review fixes (p3). Records filt_screen*, d1d, d1e, p2 used q = f / bw:
# set T133_NOTCH_Q=fbw to reproduce them.
def nt(f, bw, att): return (f, (f/bw) if os.environ.get("T133_NOTCH_Q") == "fbw" else FC.ap_notch_q(f, bw), 10**(-att/20.0))


def fs(gyro=None, notch=None, pit=None):
    d = copy.deepcopy(BASE)
    for ax in d:
        if gyro: d[ax]['gyro_lpf'] = gyro
        if notch: d[ax]['notch2'] = notch
    if pit: d['pit'].update(pit)
    return d


FILT = {
    'F0 base': fs(),
    'F1 notch 120/50/40': fs(notch=nt(120, 50, 40)),
    'F2 notch 120/80/30': fs(notch=nt(120, 80, 30)),
    'F3 notch 115/60/40': fs(notch=nt(115, 60, 40)),
    'F4 gyro 45': fs(gyro=45),
    'F5 pit FLTD 30': fs(pit=dict(fltd=30)),
    'F6 pit P 0.10 D 0.001': fs(pit=dict(P=0.10, D=0.001)),
}

_do = X.do


def do(task):
    name = task[0]; k = name[name.rfind('[')+1:-1] if name.endswith(']') else 'F0 base'
    FC.A_PARAM_D191.clear(); FC.A_PARAM_D191.update(copy.deepcopy(FILT[k]))
    return _do(task)
X.do = do

D1 = GC.f6(0.080, 35.26, ft=32.5)          # drawn posts 27 / 107, silicone 20A sized for 32.5 Hz
GEO = {'D1': D1, 'G1': GC.GEOS['G1 dx120 phi35']}


def rows(f, t):
    return [GC.cfgx(z, f, ' %s s%.1f' % (t, sc), sc) for z in (0.035, 0.07, 0.14) for sc in (0.9, 1.0, 1.1)]


def reg_c(geo, filt):
    for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
        X.reg('C1d %s | %s [%s]' % (geo, pos, filt), 'filt', '', cfg=rows(GEO[geo], geo), pack=dict(x=x), **KW)


def pm_rigid(c, ax, filt):
    """rigid-body loop (modes < 1 Hz only), nominal thrust: phase margin (deg) at the first 0 dB crossing and the crossover (Hz)"""
    r = FILT[filt][ax]; L = FC.loop([m for m in c['modes'] if m[0] < 1.0], ax, 0.01, **r)
    w = 2*math.pi*np.geomspace(0.1, 100, 4000); Lw = FC.freq(L, w); a = np.abs(Lw)
    i = next(i for i in range(1, len(w)) if (a[i-1]-1)*(a[i]-1) < 0)
    return 180.0+math.degrees(np.angle(Lw[i])) % 360 - (360 if math.degrees(np.angle(Lw[i])) % 360 > 180 else 0), w[i]/2/math.pi


def screen_one(arg):
    case, filt, sc, z = arg
    import t133_diag as D
    FC.A_PARAM_D191.clear(); FC.A_PARAM_D191.update(copy.deepcopy(FILT[filt]))
    cd = dict(cfg=S._cf[:1], mod=S.mod_all, over=dict(arm_tube=(0.010, 0.008)), pack=dict(x=S.X_FLY))
    F, res = X.solve2(case[3], case[0], case[1], D.pname(case[2]), cd)
    bi = X.base_I(tuple([case[0], case[1], D.pname(case[2])]), case[3]); f = D1
    fd = dict(pit=f['ry']*sc, rll=f['rx']*sc, yaw=f['rz']*sc)
    g, lim = X.gm_node(F, 's+0.075', bi, (f['x']*sc, f['y']*sc, f['z']*sc), 1.0, z, frot=fd, zrot=z, detail=True)
    pm = {ax: pm_rigid(X.L.axis_case(F, 's+0.075', ax), ax, filt) for ax in ('pit', 'rll', 'yaw')}
    return dict(case='/'.join(case), filt=filt, sc=sc, z=z, gm={ax: {k: round(v, 2) for k, v in g[ax].items()} for ax in g},
                lim={ax: {k: (round(v, 1) if v else v) for k, v in lim[ax].items()} for ax in lim}, pm={ax: (round(p, 1), round(fc, 2)) for ax, (p, fc) in pm.items()})


if __name__ == '__main__':
    print('D1', {k: round(float(v), 2) for k, v in D1.items()}, flush=True)
    cases = [('nominal', 'al6061', 'rigid+rot', 'hi'), ('lower', 'al6061', 'pad nom', 'hi'), ('lower', 'al6061', 'rigid+rot', 'nom'), ('nominal', 'al6061', 'pad soft', 'kd')]
    args = [(c, k, sc, z) for c in cases for k in FILT for (sc, z) in ((0.9, 0.035), (1.0, 0.07))]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(18) as ex: out = list(ex.map(screen_one, args, chunksize=1))
    json.dump(out, open('filt_screen.json', 'w'), indent=1)
    for k in FILT:
        for sc, z in ((0.9, 0.035), (1.0, 0.07)):
            rs = [o for o in out if o['filt'] == k and o['sc'] == sc]
            g = {ax: min(min(o['gm'][ax].values()) for o in rs) for ax in ('pit', 'rll', 'yaw')}
            w = min(rs, key=lambda o: min(o['gm']['pit'].values()))
            pm = {ax: min(o['pm'][ax][0] for o in rs) for ax in ('pit', 'rll', 'yaw')}
            print('%-24s D1 f x%.1f z %.3f | GM pit %.2f rll %.2f yaw %.2f | worst pit %s lim %s | rigid PM pit/rll/yaw %.1f / %.1f / %.1f deg (crossover pit %.2f Hz)' % (
                k, sc, z, g['pit'], g['rll'], g['yaw'], w['case'], w['lim']['pit'], pm['pit'], pm['rll'], pm['yaw'], rs[0]['pm']['pit'][1]), flush=True)

reg_c('D1', 'F2 notch 120/80/30')      # 1d C: design (1) with the best filter set from filt_screen.txt

# 1d B2: roll limit found in d1d (lim 34.9 Hz, lower / petg / pad * / hi): roll D-filter lag and notch lag at 35 Hz
def _rl(d, **kw):
    d = copy.deepcopy(d); d['rll'].update(kw); return d
FILT['F7 notch 125/60/30'] = fs(notch=nt(125, 60, 30))
FILT['F8 F2 + rll FLTD 60'] = _rl(FILT['F2 notch 120/80/30'], fltd=60)
FILT['F9 F2 + rll FLTD 45'] = _rl(FILT['F2 notch 120/80/30'], fltd=45)
FILT['F10 F7 + rll FLTD 60'] = _rl(FILT['F7 notch 125/60/30'], fltd=60)
FILT['F0r base'] = fs()
FILT['F11 notch 120/40/30'] = fs(notch=nt(120, 40, 30))
FILT['F12 notch 118/50/30'] = fs(notch=nt(118, 50, 30))
FILT['F13 F2 + rll FLTD 20'] = _rl(FILT['F2 notch 120/80/30'], fltd=20)
FILT['F14 F11 + rll FLTD 20'] = _rl(FILT['F11 notch 120/40/30'], fltd=20)
FILT['F15 F11 + rll D 0.0025'] = _rl(FILT['F11 notch 120/40/30'], D=0.0025)
reg_c('D1', 'F14 F11 + rll FLTD 20')   # 1d C rerun: best set from filt_screen3.txt (notch 120 / BW 40 / ATT 30 + Q_A_RAT_RLL_FLTD 20)
# phase 2 (D-274): Shore 30A silicone (Zoro E-James 2830-1/4P, E 1.142 MPa by Gent, EST) on the drawn posts, sized for 32.5 Hz: pad 2.865 mm square x 6.35 mm
E30A = 0.0981*(56+7.62336*30)/(0.137505*(254-2.54*30))*1e6
GEO['D30'] = GC.f6(0.080, 35.26, E=E30A, ft=32.5)
reg_c('D30', 'F14 F11 + rll FLTD 20')

# review fixes (T133_review.md M1 / M3): p3 = D30 with the firmware notch Q, nine rows; D30b = BS 903 modulus variant (E 0.731 MPa, S = 100 erf(3.186e-4 sqrt(E)),
# Wikipedia "Shore durometer" read 2026-12-05) sized for 32.5 Hz (3.35 mm pads), three rows (zeta 0.035 x0.9, 0.07 x1.0, 0.14 x1.1)
from scipy.special import erfinv as _erfinv
EBS903 = (_erfinv(0.30)/3.186e-4)**2
GEO['D30b'] = GC.f6(0.080, 35.26, E=EBS903, ft=32.5)
def reg_c3(geo, filt):
    for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
        cf = [GC.cfgx(z, GEO[geo], ' %s s%.1f' % (geo, sc), sc) for z, sc in ((0.035, 0.9), (0.07, 1.0), (0.14, 1.1))]
        X.reg('C1d %s | %s [%s]' % (geo, pos, filt), 'filt', '', cfg=cf, pack=dict(x=x), **KW)
reg_c3('D30b', 'F14 F11 + rll FLTD 20')
