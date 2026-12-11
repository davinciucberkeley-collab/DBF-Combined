"""T-152 (AM-127): the INS_HNTCH gain-margin part of t151d_run.task() for every task of r_full.jsonl, with the roll rate-loop gains x T152_S (default 0.95; gm_node gscale: P, I, D of roll).
Everything else (modes, forced response, base GM) is copied unchanged from r_full.jsonl, so only `hntch` differs. Stored 300-point scan, as T-151D.
python -I t152_gm.py <out.json> [workers]   (same env as t151d_run.py)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t151d_run_d286 as R
X = R.X; FC = R.FC; TG = R.TG
S = float(os.environ.get('T152_S', '0.95'))

def task(d):
    name, group, kind = d['name'], tuple(d['group']), d['kind']
    cd = dict(X.CANDS[name]); cell, hub, pad = group
    F, res = X.solve2(kind, cell, hub, pad, cd); bi = X.base_I(group, kind); hn = {}
    for c_ in cd['cfg']:
        lab, node, fiso = c_[:3]; zi = c_[3]; op = c_[4]
        if not R.inband(lab): continue
        r = {}
        for thr in TG.THR:
            FC.A_PARAM_GM = TG.fset(thr)
            g = X.gm_node(F, node, bi, fiso, cd.get('ks_mult', 1.0), zi, res=res, frot=op.get('frot'), zrot=op.get('zrot'), gscale={'rll': S}, detail=False)
            r['%.2f' % thr] = {ax: {str(k): v for k, v in g[ax].items()} for ax in g}
        hn[lab] = r
    FC.A_PARAM_GM = FC.A_PARAM_D191
    d = dict(d, hntch=hn); d['rll_gain_scale'] = S
    return d

if __name__ == '__main__':
    src = [json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T151D_data', 'r_full.jsonl'))]
    part = sys.argv[1] + 'l'; done = set()
    if os.path.exists(part):
        for ln in open(part): d = json.loads(ln); done.add((d['name'], tuple(d['group']), d['kind']))
    todo = [d for d in src if (d['name'], tuple(d['group']), d['kind']) not in done]; print(len(src), 'tasks', len(todo), 'to run, roll gain x', S, flush=True); t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as ex, open(part, 'a') as fo:
        for n, fu in enumerate(as_completed([ex.submit(task, d) for d in todo]), 1):
            fo.write(json.dumps(fu.result(), default=str) + chr(10)); fo.flush()
            if n % 20 == 0: print(n, 'done %.0f s' % (time.time()-t0), flush=True)
    json.dump([json.loads(l) for l in open(part)], open(sys.argv[1], 'w')); print('done %.0f s' % (time.time()-t0), flush=True)
