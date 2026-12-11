"""T-133 runner (copy of T123_data/t123_run.py, imports t133_cands).  Run with A_FC_SOFT=0.
python -I t133_run.py <names-file> <out.json> <all|cases-file>   (cases-file: lines 'cell|hub|pad|kind' to run a subset)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t133_cands as C  # noqa: registers candidates (also in the worker processes)
X = C.X; L = X.L; SU = C.S
if __name__ == '__main__':
    spec, outp, grp = sys.argv[1:4]
    names = [l.strip() for l in open(spec) if l.strip()]
    if grp == 'all':
        tasks = [(n, g, k) for n in names for g in L.GROUPS for k in L.KINDS]
    else:
        sel = [l.rstrip('\n').split('|') for l in open(grp) if l.strip()]
        tasks = [(n, tuple(s[:3]), s[3]) for n in names for s in sel]
    print('XP %.4f X_FLY %.4f MOUNT_LUMP %s' % (SU.X_FWD, SU.X_FLY, SU.MOUNT_LUMP), len(tasks), 'tasks', flush=True); t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(min(os.cpu_count() or 1, 18)) as ex: res = list(ex.map(X.do, tasks, chunksize=1))
    json.dump(res, open(outp, 'w'), default=str); print('done %.0f s' % (time.time()-t0), flush=True)
