"""refresh.py - keep every concept A output in step with the design (2026-12-02, Dillon: "when a design change is made, the
drawings, videos, build instructions, simulations, etc. auto update").

    python -I tools/refresh.py --check          # seconds: list every output that is out of date and why (exit 1 if any)
    python -I tools/refresh.py                  # rebuild only what is out of date, in dependency order; stop at the first failure
    python -I tools/refresh.py --only drawings  # one target (and nothing else)
    python -I tools/refresh.py --dry-run        # what would run, with time estimates
    python -I tools/refresh.py --accept T [T..] # record T as current without running it (after a manual run; 'all' = every target)
    python -I tools/refresh.py --list           # the target table

How it works. Each TARGET names its input files (globs), the commands that rebuild it and the targets it must follow. A target
is stale when the hash of its inputs differs from the hash recorded in tools/refresh_stamps.json at its last successful build.
Outputs of one target are inputs of the next (the GLB feeds the viewer data, the drawings feed the gallery, ...), so one CAD
edit marks everything downstream stale and one run brings it all back. The 3-D gates (collide_a, a_assembly, collide_glb_a) are
targets too: a failing gate stops the run, so nothing is published from a design that fails them (hard constraint, CLAUDE.md).

What does NOT run by itself: the SITL / landing simulation rounds (target 'sims', manual=True). The standing rule is to ask
Dillon before a simulation round (memory: no-sims-until-final), and a round takes hours; --check still reports it stale when
A.param, the plant / aero models or the mass properties change, and --accept sims records a round that was run by hand.

Heavy targets run on this PC (Blender, about 75 min for the film): they are not for GitHub Actions. The pre-push hook
(.githooks/pre-push, enabled with `git config core.hooksPath .githooks`) runs --check and warns before a push with stale outputs.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAMPS = os.path.join(ROOT, 'tools', 'refresh_stamps.json')
WORK = os.path.join(ROOT, 'redesign', '.refresh_work')            # git-ignored scratch (GLB export, STEP meshes, merged interfaces)
BLENDER = os.environ.get('BLENDER', r'C:/Users/dillo/tools/blender/blender-4.5.14-windows-x64/blender.exe')
PY = sys.executable
A = 'redesign/qp/A'
CAD = [A + '/cad/amodel/*.py', A + '/cad/model/**', A + '/cad/a_assembly_plan.py']
SITE = 'redesign/site'
W = WORK.replace('\\', '/')


def py(script, *args):
    return [PY, '-I', script] + list(args)


def blender(script, *args):
    return [BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-P', script, '--'] + list(args)


# name: dict(inputs=[globs], cmds=[argv lists], after=[targets], est=minutes, manual=bool, what=text)
TARGETS = {
    'cad_mass':   dict(inputs=CAD, cmds=[py(A + '/sitl/cad_mass.py')], est=1, what='mass and CG from the CAD (sitl/cad_mass.json)'),
    'gate_cad':   dict(inputs=CAD, cmds=[py(A + '/cad/collide_a.py')], est=18, what='3-D gate: CAD interference (collide_a)'),
    'gate_build': dict(inputs=CAD + [A + '/cad/a_build_steps.py'], cmds=[py(A + '/cad/a_assembly.py')], after=['gate_cad'], est=35,
                       what='3-D gate: build sequence, 77 steps, no part blocked (a_assembly)'),
    'glb':        dict(inputs=CAD, after=['gate_build'], est=4, what='exported 3-D model (GLB) for the Explorer, replays and viewer',
                       cmds=[blender('redesign/blender/export_glb.py', '--root', A + '/cad/model', '--out', W + '/glb'),
                             [PY, '-I', '-c', "import shutil,sys; sys.path.insert(0,'%s/cad'); shutil.copy('%s/glb/assembly.glb','%s/data/assembly.glb');"
                              " import viewer_data_a as v; v.compress('%s/data')" % (A, W, SITE, SITE)]]),
    'gate_glb':   dict(inputs=[SITE + '/assets/concept-a.glb'] + CAD, cmds=[py(A + '/cad/collide_glb_a.py')], after=['glb'], est=10,
                       what='3-D gate: exported model interference + wire ends (collide_glb_a)'),
    'wire_table': dict(inputs=CAD, cmds=[py(A + '/cad/exposed_wire_table.py')], after=['gate_cad'], est=1, what='exposed wiring table'),
    'viewer_data': dict(inputs=CAD + [SITE + '/assets/concept-a.glb', A + '/cad/model/mass_budget.json', A + '/proofs/out/graph.json'],
                        after=['glb', 'proofs'], est=3, what='Explorer part data (masses, claims, budget, Data built)',
                        cmds=[py(A + '/cad/parts_links_a.py'),
                              py('redesign/interfaces/merge_check.py', '--root', A + '/cad/model', '--out', W + '/merge', '--budget', A + '/cad/model/mass_budget.json'),
                              py(A + '/cad/viewer_data_a.py', '--glb', W + '/glb', '--interfaces', W + '/merge/interfaces.json', '--out', SITE + '/data')],
                        ok_codes=(0, 1)),          # merge_check exits 1 on the known mass-gate miss (physics checks govern, D-219)
    'step':       dict(inputs=[SITE + '/assets/concept-a.glb'], after=['gate_glb'], est=12, what='STEP files (per part + whole aircraft)',
                       cmds=[blender('tools/davinci_export_meshes.py', SITE + '/assets/concept-a.glb', SITE + '/data/viewer-data.json', W + '/step/mesh'),
                             py('tools/davinci_step_build.py', W + '/step/mesh', W + '/step/step', W + '/step/step_check.csv'),
                             blender('tools/blender_decimate_whole.py', W + '/step/mesh', W + '/step/whole_lite.json', '0.25', '400'),
                             py('tools/mesh_to_step.py', W + '/step/whole_lite.json', W + '/step/concept-a-whole-lite.step', 'Concept A whole aircraft (lite)'),
                             blender('tools/blender_decimate_whole.py', W + '/step/mesh', W + '/step/whole_full.json', '1.0', '100000000'),
                             py('tools/mesh_to_step.py', W + '/step/whole_full.json', W + '/step/concept-a-whole.step', 'Concept A whole aircraft'),
                             [PY, '-I', '-c', "import glob,os,shutil; d='%s/cad/step'; [os.remove(f) for f in glob.glob(d+'/parts/*.step')];"
                              " [shutil.copy(f, d+'/parts/') for f in glob.glob('%s/step/step/*.step')]; shutil.copy('%s/step/step_check.csv', d+'/parts/');"
                              " [shutil.copy('%s/step/'+n, d) for n in ('concept-a-whole.step','concept-a-whole-lite.step')]" % (A, W, W, W)]]),
    'proofs':     dict(inputs=[A + '/proofs/*.py', A + '/params-A.json', A + '/A.param', A + '/sitl/cad_mass.json', A + '/REQUIREMENTS-A.md',
                               A + '/BOM-A.csv', A + '/mechanism/out/T109_data/t109_results.json'],
                       after=['cad_mass'], est=2, what='proof chain + plain-English cards (run_all; strict FAILs are reported, not fatal)',
                       cmds=[py(A + '/proofs/run_all.py'), py(A + '/proofs/render_readable_a.py'), py(SITE + '/make_proof_embed.py')], ok_codes=(0, 1)),
    'drawings':   dict(inputs=CAD + [A + '/drawings/*.py'], after=['gate_build'], est=12, what='engineering drawings, STL print files, carriers',
                       cmds=[[PY, '-B', A + '/drawings/make_drawings_a.py'], py(SITE + '/make_drawing_gallery.py')]),
    'build_guide': dict(inputs=CAD + [A + '/cad/a_build_steps.py', A + '/make_build_guide_a.py', A + '/sitl/cad_mass.json', A + '/drawings/out/DRAWINGS-A.md'],
                        after=['drawings', 'cad_mass'], est=1, what='written build guide (BUILD-GUIDE-A.md and the Explorer page)',
                        cmds=[py(A + '/make_build_guide_a.py'), py(SITE + '/make_build_guide.py')]),
    'ga_sheet':   dict(inputs=CAD + ['redesign/showcase/concept-a/make_sheet_a.py', A + '/params-A.json', 'redesign/params/CHANGE-LOG.md'],
                       after=['gate_build'], est=2, what='general arrangement sheet (Aircraft page)',
                       cmds=[blender('redesign/showcase/drawing/render_drawing.py', '--root', os.path.join(ROOT, A, 'cad', 'model'),
                                     '--out', os.path.join(ROOT, 'redesign', 'showcase', 'concept-a', 'drawing')),
                             py('redesign/showcase/concept-a/make_sheet_a.py')]),
    'film':       dict(inputs=CAD + [A + '/cad/a_build_steps.py', 'redesign/showcase/concept-a/render_build_a.py'], after=['gate_build'], est=80,
                       what='build film (15.5 min) and stage clips, published to the Explorer',
                       cmds=[[PY, 'redesign/showcase/concept-a/render_build_a.py'], py('redesign/showcase/concept-a/publish_assets.py')]),
    'sims':       dict(inputs=[A + '/A.param', A + '/sitl/a_plant.py', A + '/sitl/a_aero.py', A + '/sitl/run_fwd.py', A + '/sitl/cad_mass.json',
                               A + '/structures/landing_a.py'], manual=True, est=240,
                       what='SITL flight / hover / landing rounds (MANUAL: ask Dillon first; then --accept sims)'),
    'replays':    dict(inputs=[A + '/sims3d/out/*.json', SITE + '/make_replays_view.py', SITE + '/make_sims_view.py', A + '/mechanism/out/T097_results.json'],
                       after=['sims'], est=1, what='Simulations page and 3-D replays', cmds=[py(SITE + '/make_sims_view.py')]),
    'status':     dict(inputs=[SITE + '/sync_status_a.py', 'docs/task-ledger.md', 'redesign/params/CHANGE-LOG.md'], est=1,
                       what='Status page', cmds=[py(SITE + '/sync_status_a.py')]),
    'bibliography': dict(inputs=['tools/make_bibliography.py', 'redesign/params/CHANGE-LOG.md', A + '/**/*.md', A + '/**/*.py', 'docs/**/*.md'],
                         est=1, what='bibliography (docs/BIBLIOGRAPHY.md and the Docs page)', cmds=[py('tools/make_bibliography.py', '--site')]),
    'explorer':   dict(inputs=[SITE + '/app.html', SITE + '/*.css', SITE + '/*.js', SITE + '/data/viewer-data.json'],
                       after=['viewer_data', 'proofs', 'build_guide', 'ga_sheet', 'film', 'replays', 'status', 'bibliography', 'drawings'], est=1,
                       what='Explorer page (cache tags from file content, then index.html from app.html)', cmds=[py('tools/cache_tags.py'), py(SITE + '/make_index.py')]),
}
SKIP_DIRS = ('/runs/', '/__pycache__/', '/.refresh_work/', '/out_fea/', '/_work/', '/node_modules/')


def files_for(globs):
    """Tracked files plus untracked-but-present files matching the globs (git ls-files keeps scratch out)."""
    allf = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8').stdout.split('\n')
    out = set()
    for g in globs:
        pat = g.replace('**/', '*').replace('/**', '/*')
        for f in allf:
            if f and fnmatch.fnmatch(f, pat) and not any(s in '/' + f for s in SKIP_DIRS):
                out.add(f)
    return sorted(out)


def digest(name):
    h = hashlib.sha256()
    t = TARGETS[name]
    h.update(json.dumps([t.get('cmds', []), t['inputs']], default=str).encode())
    for f in files_for(t['inputs']):
        p = os.path.join(ROOT, f)
        if os.path.isfile(p):
            h.update(f.encode())
            with open(p, 'rb') as fh:
                data = fh.read()
            if f.endswith(('.py', '.md', '.html', '.css', '.js', '.json', '.param', '.csv', '.txt')):
                data = data.replace(b'\r\n', b'\n')                          # line endings are not a design change
            h.update(hashlib.sha256(data).digest())
    return h.hexdigest()[:16]


def order():
    seen, out = set(), []

    def visit(n):
        if n in seen:
            return
        seen.add(n)
        for d in TARGETS[n].get('after', []):
            visit(d)
        out.append(n)
    for n in TARGETS:
        visit(n)
    return out


def load():
    return json.load(open(STAMPS, encoding='utf-8')) if os.path.exists(STAMPS) else {}


def save(st):
    json.dump(st, open(STAMPS, 'w', encoding='utf-8', newline='\n'), indent=1, sort_keys=True)


def stale(st):
    res = {}
    for n in order():
        dg = digest(n)
        rec = st.get(n)
        if not rec:
            res[n] = (dg, 'never built by refresh.py')
        elif rec['hash'] != dg:
            res[n] = (dg, 'inputs changed since %s' % rec.get('at', '?'))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--only', nargs='+')
    ap.add_argument('--accept', nargs='+')
    a = ap.parse_args()
    st = load()
    if a.list:
        for n in order():
            t = TARGETS[n]
            print('%-13s %4d min  %s%s  (after: %s)' % (n, t['est'], t['what'], '  [MANUAL]' if t.get('manual') else '', ', '.join(t.get('after', [])) or '-'))
        return 0
    if a.accept:
        names = order() if a.accept == ['all'] else a.accept
        for n in names:
            st[n] = dict(hash=digest(n), at=time.strftime('%Y-%m-%d %H:%M'), how='accepted (built by hand)')
        save(st)
        print('accepted: %s' % ', '.join(names))
        return 0
    todo = stale(st)
    if a.only:
        todo = {n: todo.get(n, (digest(n), 'forced by --only')) for n in a.only}
    if a.check or a.dry_run:
        if not todo:
            print('refresh: everything is up to date (%d targets)' % len(TARGETS))
            return 0
        tot = 0
        for n, (_, why) in todo.items():
            t = TARGETS[n]
            tot += t['est']
            print('STALE %-13s %4d min  %s: %s%s' % (n, t['est'], t['what'], why, '  [MANUAL: ask before running]' if t.get('manual') else ''))
        print('refresh: %d stale, about %d min to rebuild%s' % (len(todo), tot, '' if a.dry_run else '; run python -I tools/refresh.py'))
        return 1 if a.check else 0
    os.makedirs(WORK, exist_ok=True)
    ran = []
    for n in order():
        if n not in todo:
            continue
        t = TARGETS[n]
        if t.get('manual'):
            print('SKIP  %-13s manual target: %s' % (n, t['what']))
            continue
        print('RUN   %-13s %s (about %d min)' % (n, t['what'], t['est']), flush=True)
        t0 = time.time()
        logp = os.path.join(WORK, 'log_%s.txt' % n)
        with open(logp, 'w', encoding='utf-8') as log:
            for c in t['cmds']:
                r = subprocess.run(c, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
                if r.returncode not in t.get('ok_codes', (0,)):
                    print('FAIL  %-13s exit %d in %s (log %s); stopping: nothing downstream is rebuilt' % (n, r.returncode, ' '.join(c[:4]), logp))
                    save(st)
                    return 2
        st[n] = dict(hash=digest(n), at=time.strftime('%Y-%m-%d %H:%M'), how='built %.0f s' % (time.time() - t0))
        save(st)
        ran.append(n)
    # outputs written by later targets can change the inputs of earlier ones (e.g. the film publish touches app.html):
    # record the final hashes of everything that ran
    for n in ran:
        st[n]['hash'] = digest(n)
    save(st)
    left = stale(st)
    print('refresh: rebuilt %s; still stale: %s' % (', '.join(ran) or 'nothing', ', '.join(left) or 'none'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
