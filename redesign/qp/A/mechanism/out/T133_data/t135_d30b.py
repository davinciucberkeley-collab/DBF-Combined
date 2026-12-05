"""T-135 (N-M6): the D30b (BS 903 modulus) rows missing from p3 inside the T-135 bench band (zeta 0.035 x1.0 / x1.1, 0.07 x0.9 / x1.1, 0.14 x0.9 / x1.0),
both stops; forced response and GM as p3 (X.do, F14 set, firmware-Q notch) plus GM with the INS_HNTCH bank at the t135_gm.py throttle points.
python -I t135_d30b.py <out.json>   (A_FC_SOFT=0)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_filt as C
import t135_gm as TG
X = C.X; L = X.L; S = C.S; GC = C.GC
ROWS = ((0.035, 1.0), (0.035, 1.1), (0.07, 0.9), (0.07, 1.1), (0.14, 0.9), (0.14, 1.0))
NAMES = []
for pos, x in (('fly', S.X_FLY), ('fwd', S.X_FWD)):
    nm = 'C1d D30b+ | %s [F14 F11 + rll FLTD 20]' % pos
    X.reg(nm, 'filt', '', cfg=[GC.cfgx(z, C.GEO['D30b'], ' D30b s%.1f' % sc, sc) for z, sc in ROWS], pack=dict(x=x), **C.KW)
    NAMES.append(nm)


def task(t):
    C.FC.A_PARAM_GM = C.FC.A_PARAM_D191   # do() fills D191 from the name; t135_gm.task rebinds A_PARAM_GM, so restore the alias first
    base = X.do(t)
    return dict(base=base, hntch=TG.task(t))


if __name__ == '__main__':
    tasks = [(n, g, k) for n in NAMES for g in L.GROUPS for k in L.KINDS]
    print(len(tasks), 'tasks', flush=True); t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(min(os.cpu_count() or 1, 18)) as ex: res = list(ex.map(task, tasks, chunksize=1))
    json.dump(res, open(sys.argv[1], 'w'), default=str); print('done %.0f s' % (time.time()-t0), flush=True)
