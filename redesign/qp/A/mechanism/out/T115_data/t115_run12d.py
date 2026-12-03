"""python -I t115_run.py <names-file|all> <out.json> <groups: nominal|screen|all>   (nominal = nominal cell, 6061 hub, 50 A pad / tray 24; screen = nominal cell x 2 hubs x 6 pad cases = 12 groups; all = the 24 T-085 groups)
Stage-2 combinations are read from t115_extra.py (registers X.CANDS entries)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t115_lib as X
import t115_extra  # noqa
import t115_s5  # noqa
import t115_s12d  # noqa: fin12
L = X.L
if __name__ == '__main__':
    spec, outp, grp = sys.argv[1:4]
    names = list(X.CANDS) if spec == 'all' else [l.strip() for l in open(spec) if l.strip()]
    groups = {'nominal': [('nominal', 'al6061', L.PAD_NOM)], 'screen': [g for g in L.GROUPS if g[0] == 'nominal'], 'all': L.GROUPS, 'petg1': [('nominal', h, L.PAD_NOM) for h in ('petg', 'al6061')]}[grp]
    tasks = [(n, g, k) for n in names for g in groups for k in L.KINDS]
    print(len(tasks), 'tasks', flush=True); t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(min(os.cpu_count() or 1, 18)) as ex: res = list(ex.map(X.do, tasks, chunksize=1))
    json.dump(res, open(outp, 'w'), default=str); print('done %.0f s' % (time.time()-t0))
