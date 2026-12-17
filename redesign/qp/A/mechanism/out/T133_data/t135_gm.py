"""T-135 (N-M4): GM-only re-run of p3 with the throttle-tracking INS_HNTCH bank added to the F14 filter set (fu_cage.hntch_bank).
Same candidates as p3 (t133_filt: D30 nine rows, D30b three rows, both stops, 72 bound cases each), the firmware-Q fixed notch and roll FLTD 20 as p3,
plus INS_HNTCH (115 Hz, REF 0.42, BW 40, ATT 40 dB default, harmonics 1 + 2) at tracked throttle points THR (0.42 = REF, notch at its 115 Hz floor and full depth;
0.50 hover learnt in SITL; 0.75; 1.0 = full, 177 Hz).  Forced response is unchanged by gyro filters, so it is not recomputed.
python -I t135_gm.py <out.json>   (A_FC_SOFT=0)"""
import sys, os, json, time, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_filt as C
X = C.X; L = X.L; FC = C.FC
THR = (0.42, 0.50, 0.75, 1.00)
NAMES = ['C1d D30 | fly [F14 F11 + rll FLTD 20]', 'C1d D30 | fwd [F14 F11 + rll FLTD 20]', 'C1d D30b | fly [F14 F11 + rll FLTD 20]', 'C1d D30b | fwd [F14 F11 + rll FLTD 20]']
if os.environ.get('T135_D30B6') == '1':   # also the six D30b band rows of t135_d30b.py
    for _pos, _x in (('fly', C.S.X_FLY), ('fwd', C.S.X_FWD)):   # same registration as t135_d30b.py (not imported: circular)
        _nm = 'C1d D30b+ | %s [F14 F11 + rll FLTD 20]' % _pos
        if _nm not in X.CANDS: X.reg(_nm, 'filt', '', cfg=[C.GC.cfgx(z, C.GEO['D30b'], ' D30b s%.1f' % sc, sc) for z, sc in ((0.035, 1.0), (0.035, 1.1), (0.07, 0.9), (0.07, 1.1), (0.14, 0.9), (0.14, 1.0))], pack=dict(x=_x), **C.KW)
        NAMES = NAMES + [_nm]
F14 = C.FILT['F14 F11 + rll FLTD 20']


def fset(thr):
    bank = FC.hntch_bank(thr, bw=float(os.environ.get('T135_BW', '40')))   # T-135: BW 30 after the t135_hscreen.py screen (BW 40 gave roll 1.97 at -20 %, throttle 0.42)
    return {ax: dict(F14[ax], notches=tuple(bank)) for ax in F14}


def task(t):
    name, group, kind = t
    cd = dict(X.CANDS[name]); cell, hub, pad = group
    F, res = X.solve2(kind, cell, hub, pad, cd); bi = X.base_I(group, kind)
    out = dict(name=name, group=list(group), kind=kind, cfg={})
    for c_ in cd['cfg']:
        lab, node, fiso = c_[:3]; zi = c_[3]; op = c_[4]
        r = {}
        for thr in THR:
            FC.A_PARAM_GM = fset(thr)
            g = X.gm_node(F, node, bi, fiso, cd.get('ks_mult', 1.0), zi, res=res, frot=op.get('frot'), zrot=op.get('zrot'), detail=False)
            r['%.2f' % thr] = {ax: {str(k): v for k, v in g[ax].items()} for ax in g}
        out['cfg'][lab] = r
    return out


if __name__ == '__main__':
    tasks = [(n, g, k) for n in NAMES for g in L.GROUPS for k in L.KINDS]
    if len(sys.argv) > 2: tasks = tasks[:int(sys.argv[2])]
    print(len(tasks), 'tasks', 'THR', THR, flush=True); t0 = time.time()
    # T-135 rerun: the first run (18 workers alongside a second 18-worker run) died of a MemoryError at the end; results are now appended per task
    # to <out>.jsonl (a restart skips the done tasks) and BLAS threads are set to 1 by the caller (OPENBLAS/MKL/OMP_NUM_THREADS=1).
    from concurrent.futures import ProcessPoolExecutor, as_completed
    part = sys.argv[1] + 'l'; done = set()
    rev = os.environ.get('T135_REVERSE') == '1'   # a second instance works from the end of the list into its own file; merge with dedupe
    if rev: part = sys.argv[1] + '.rev.jsonl'
    for pp in (sys.argv[1] + 'l', sys.argv[1] + '.rev.jsonl'):
        if os.path.exists(pp):
            for ln in open(pp): d = json.loads(ln); done.add((d['name'], tuple(d['group']), d['kind']))
    todo = [t for t in tasks if (t[0], tuple(t[1]), t[2]) not in done]
    if rev: todo = todo[::-1]
    print(len(todo), 'to run', flush=True)
    with ProcessPoolExecutor(int(os.environ.get('T135_WORKERS', '18'))) as ex, open(part, 'a') as fo:
        for n, fu in enumerate(as_completed([ex.submit(task, t) for t in todo]), 1):
            fo.write(json.dumps(fu.result()) + chr(10)); fo.flush()
            if n % 18 == 0: print(n, 'done %.0f s' % (time.time()-t0), flush=True)
    res = {}
    for pp in (sys.argv[1] + 'l', sys.argv[1] + '.rev.jsonl'):
        if os.path.exists(pp):
            for ln in open(pp): d = json.loads(ln); res[(d['name'], tuple(d['group']), d['kind'])] = d
    res = list(res.values())
    json.dump(res, open(sys.argv[1], 'w')); print('done %.0f s' % (time.time()-t0), len(res), 'results', flush=True)
