"""refresh.py - keep every concept A output in step with the design (2026-12-02, Dillon: "when a design change is made, the
drawings, videos, build instructions, simulations, etc. auto update"). Dependency-aware since T-125 (2026-12-04).

    python -I tools/refresh.py --check          # seconds: list every output that is out of date and why (exit 1 if any)
    python -I tools/refresh.py                  # FULL VALIDATION: rebuild everything out of date, gates included, in dependency order; the MANUAL targets (sims, film) are reported, never run
    python -I tools/refresh.py --quick          # CHEAP ONLY: the 'quick' group (model, fingerprint, proofs, cad_mass, wire_table, status, bibliography,
                                                #   viewer_data, build_guide, replays, explorer); never the gates, Blender or STEP targets (and, as always, never the manual sims / film)
    python -I tools/refresh.py --force          # full regeneration: every NON-MANUAL target, stale or not; manual targets (sims, film) are still not run (with --quick: the quick group only)
    python -I tools/refresh.py --only drawings  # target names and/or named groups (gates, heavy, quick, full); forced (a manual one is only reported, SKIP); unknown names are an error;
                                                #   runs ONLY those targets: the gates they follow are NOT run first
    python -I tools/refresh.py --jobs 2         # run independent targets concurrently (default 1: serial, stop at the first failure)
    python -I tools/refresh.py --dry-run        # what would run, with predicted times (measured durations from the stamps; est if never built)
    python -I tools/refresh.py --bench          # est against the measured / last-5 durations per target, and the predicted time of the stale set
    python -I tools/refresh.py --accept T [T..] # record T as current without running it (after a manual run; 'all' = every NON-manual target; --accept sims / film for a manual one run by hand)
    python -I tools/refresh.py --list           # the target table

How it works. Each TARGET names its input files (globs), the commands that rebuild it and the targets it must follow. A target
is stale when (1) the hash of its inputs differs from the hash recorded in tools/refresh_stamps.json at its last successful build
(the inputs are hashed before the run and again after it; if they changed during the run the target is NOT stamped: 'inputs changed during
the run: stale'; a target's own `outs` are never part of its inputs; `rewrites` names an input the target itself rewrites idempotently),
(2) it declares `outs` (output globs) and one matches nothing, or (3) a target it follows (`after`) is stale: one CAD edit marks
everything downstream stale and one run brings it all back. A dependency listed in `soft` only orders the run (and stops it on a
failure) without propagating: used for the 3-D gates and the fingerprint, which validate or describe the design but whose outputs the
later targets do not read (hard constraint, CLAUDE.md: a failing gate stops the run, so nothing is published from a design that fails it).
Staleness is re-evaluated target by target during a run (no start-of-run snapshot); the run exits non-zero if a non-manual target is
left stale. A target stale ONLY because a MANUAL target (sims, film) is stale is reported and not run: run the manual target, then --accept it. A target whose own
inputs also changed is run anyway (the stale manual upstream stays reported).

Hashing. Files are hashed by content: CRLF is normalised; for .py files comments, blank lines and spacing are ignored (tokenize; raw bytes
if tokenize fails). Input globs may also be fingerprint tokens: '@geometry', '@appearance', '@properties', '@constants' stand for the
digests written by tools/cad_fingerprint.py (target 'fingerprint', about 15 s). Geometry is what the collision / build-sequence gates read,
appearance is colour / material, so a colour-only edit leaves the gates current. When the CAD sources changed and the fingerprint is not
rebuilt yet, --check / --dry-run compute it live (read only) so the answer is exact.

Groups (GROUPS): quick, gates (gate_cad, gate_build, gate_glb), heavy (gates, glb, drawings, ga_sheet, film, step; film is manual and only reported), full (all non-manual).
--quick / --only restrict the run to their scope: stale targets outside it are listed and not run, and propagation from outside the scope is
ignored, so a quick run exits 0 when its own targets are current.

Concurrency (--jobs N). A target starts when everything it follows has finished; one lock ('app_html') serialises every target that writes
site/app.html (proofs, drawings, ga_sheet, build_guide, replays, status, bibliography, explorer) and one ('blender') serialises glb, ga_sheet, film
and step. A failure stops its downstream targets only; with --jobs 1 the whole run stops at the first failure (exit 2).

What does NOT run by itself (manual=True): the SITL / landing simulation rounds (target 'sims': the standing rule is to ask Dillon before a
simulation round, and a round takes hours) and the build film (target 'film', about 108 min: standing rule, no film re-render until Dillon
says go). --check still reports them stale when their inputs change; --only / --force never run them (SKIP line); run the film by hand
(`python redesign/showcase/concept-a/render_build_a.py`, then `python -I redesign/showcase/concept-a/publish_assets.py`) and then --accept film.

Heavy targets run on this PC (Blender): they are not for GitHub Actions. The pre-push hook
(.githooks/pre-push, enabled with `git config core.hooksPath .githooks`) runs --check and warns before a push with stale outputs.
"""
import argparse
import concurrent.futures
import fnmatch
import glob as globmod
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import tokenize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAMPS = os.path.join(ROOT, 'tools', 'refresh_stamps.json')
WORK = os.path.join(ROOT, 'redesign', '.refresh_work')            # git-ignored scratch (GLB export, STEP meshes, merged interfaces)
FINGERPRINT = os.path.join(WORK, 'fingerprint.json')
BLENDER = os.environ.get('BLENDER', r'C:/Users/dillo/tools/blender/blender-4.5.14-windows-x64/blender.exe')
PY = sys.executable
A = 'redesign/qp/A'
CAD = [A + '/cad/amodel/*.py', A + '/cad/model/**', A + '/cad/a_assembly_plan.py']
SITE = 'redesign/site'
W = WORK.replace('\\', '/')
FP_TARGET = 'fingerprint'
GEO, APP, PRO, CON = '@geometry', '@appearance', '@properties', '@constants'
FUSION_CORE = ['redesign/fusion/fusionkit.py', 'redesign/fusion/build_all.py', 'redesign/fusion/backends/stub_backend.py',
               'redesign/interfaces/*.py', 'redesign/interfaces/seats.json', 'redesign/params/params.json']
COLLIDE_SRC = [A + '/cad/collide_a.py', A + '/cad/a_collide_blender.py', 'redesign/collision/*.py'] + FUSION_CORE
GLB_SRC = ['redesign/blender/*.py', A + '/cad/viewer_data_a.py'] + FUSION_CORE


def py(script, *args):
    return [PY, '-I', script] + list(args)


def blender(script, *args):
    return [BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-P', script, '--'] + list(args)


def FP_CMD(out):
    return py('tools/cad_fingerprint.py', '--out', out)


# name: dict(inputs=[globs or @tokens], cmds=[argv lists], after=[targets], soft=[after entries that only order], outs=[globs],
#            est=minutes, manual=bool, locks=[names], what=text)
TARGETS = {
    # model: build_a.py writes cad/model/** (part names and masses on the sheets, viewer data and guide come from its interfaces.json).
    # It reads the amodel sources, never cad/model/**, and fingerprint (which does read cad/model/**) follows it: no loop. proofs/out/graph.json
    # (read for mass_budget.json) is left out of the inputs on purpose: proofs follows fingerprint, which follows this target.
    'model':      dict(inputs=[A + '/cad/amodel/*.py', A + '/cad/amodel/*.npz', A + '/cad/amodel/*.json', A + '/cad/a_model.py', A + '/cad/gen_interfaces.py',
                               A + '/cad/build_a.py', A + '/params-A.json', 'redesign/fusion/check.py'] + FUSION_CORE,
                       cmds=[py(A + '/cad/build_a.py')], outs=[A + '/cad/model/mass_budget.json', A + '/cad/model/modules.txt', A + '/cad/model/*/interfaces.json'],
                       est=1, what='CAD model files cad/model/** (part names, masses, interfaces) from the amodel sources'),
    'fingerprint': dict(after=['model'], soft=['model'], inputs=CAD + [A + '/cad/amodel/*.npz', A + '/cad/a_model.py', 'tools/cad_fingerprint.py'] + FUSION_CORE,
                        cmds=[FP_CMD(W + '/fingerprint.json')], outs=[W + '/fingerprint.json'], est=1,
                        what='per-part geometry / appearance / properties digests of the CAD (early cutoff for the targets below)'),
    'cad_mass':   dict(inputs=[GEO, PRO, CON, A + '/sitl/cad_mass.py', A + '/cad/build_a.py'] + FUSION_CORE, cmds=[py(A + '/sitl/cad_mass.py')],
                       after=['fingerprint'], soft=['fingerprint'], outs=[A + '/sitl/cad_mass.json'], est=1, what='mass and CG from the CAD (sitl/cad_mass.json)'),
    'gate_cad':   dict(inputs=[GEO] + COLLIDE_SRC, cmds=[py(A + '/cad/collide_a.py')], after=['fingerprint'], soft=['fingerprint'],
                       outs=[A + '/cad/out/report.json'], est=18, what='3-D gate: CAD interference (collide_a)'),
    'gate_build': dict(inputs=[GEO, A + '/cad/a_build_steps.py', A + '/cad/a_assembly_plan.py', A + '/cad/a_assembly.py',
                               A + '/cad/a_assembly_blender.py'] + COLLIDE_SRC,
                       cmds=[py(A + '/cad/a_assembly.py')], after=['gate_cad', 'fingerprint'], soft=['gate_cad', 'fingerprint'],
                       outs=[A + '/cad/out/assembly.json'], est=35, what='3-D gate: build sequence, 78 steps, no part blocked (a_assembly)'),
    'glb':        dict(inputs=[GEO, APP, PRO] + GLB_SRC, after=['gate_build', 'fingerprint'], soft=['gate_build', 'fingerprint'],
                       outs=[SITE + '/assets/concept-a.glb', W + '/glb/assembly.glb'], est=4,
                       what='exported 3-D model (GLB) for the Explorer, replays and viewer',
                       cmds=[blender('redesign/blender/export_glb.py', '--root', A + '/cad/model', '--out', W + '/glb'),
                             [PY, '-I', '-c', "import shutil,sys; sys.path.insert(0,'%s/cad'); shutil.copy('%s/glb/assembly.glb','%s/data/assembly.glb');"
                              " import viewer_data_a as v; v.compress('%s/data')" % (A, W, SITE, SITE)]]),
    'gate_glb':   dict(inputs=[GEO, A + '/cad/collide_glb_a.py', A + '/cad/collide_glb_a_blender.py'] + COLLIDE_SRC + GLB_SRC,
                       cmds=[py(A + '/cad/collide_glb_a.py')], after=['glb', 'fingerprint'], soft=['glb', 'fingerprint'],
                       outs=[A + '/cad/out/glb/glb_report.json'], est=10,
                       what='3-D gate: exported model interference + wire ends (collide_glb_a)'),
    'wire_table': dict(inputs=[GEO, A + '/cad/wire_inventory.py', A + '/cad/exposed_wire_table.py'] + FUSION_CORE,
                       cmds=[py(A + '/cad/wire_inventory.py'), py(A + '/cad/exposed_wire_table.py')], after=['gate_cad', 'fingerprint'], soft=['gate_cad', 'fingerprint'],
                       outs=[A + '/cad/out/wire_inventory.json', A + '/cad/out/EXPOSED-WIRING.md'], est=1, what='wire inventory and exposed wiring table'),
    'viewer_data': dict(inputs=[GEO, APP, PRO, CON, SITE + '/assets/concept-a.glb', A + '/cad/model/mass_budget.json', A + '/proofs/out/graph.json',
                                A + '/cad/parts_links_a.py', A + '/cad/viewer_data_a.py', 'redesign/interfaces/*.py'],
                        after=['glb', 'proofs', 'fingerprint'], soft=['fingerprint'], outs=[SITE + '/data/viewer-data.json'], est=3,
                        what='Explorer part data (masses, claims, budget, Data built)',
                        cmds=[py(A + '/cad/parts_links_a.py'),
                              py('redesign/interfaces/merge_check.py', '--root', A + '/cad/model', '--out', W + '/merge', '--budget', A + '/cad/model/mass_budget.json'),
                              py(A + '/cad/viewer_data_a.py', '--glb', W + '/glb', '--interfaces', W + '/merge/interfaces.json', '--out', SITE + '/data')],
                        ok_codes={1: (0, 1)}),     # command 1 only: merge_check exits 1 when its merge report has errors (reported, not fatal). Python also exits 1 on a crash,
                                                   # so parts_links_a.py / viewer_data_a.py (commands 0 and 2) must exit 0 (T-125b C1)
    'step':       dict(inputs=[GEO, SITE + '/data/viewer-data.json', 'tools/davinci_export_meshes.py', 'tools/davinci_step_build.py',
                               'tools/blender_decimate_whole.py', 'tools/mesh_to_step.py'] + GLB_SRC,
                       after=['gate_glb', 'glb', 'viewer_data', 'fingerprint'], soft=['gate_glb', 'glb', 'viewer_data', 'fingerprint'],
                       outs=[A + '/cad/step/concept-a-whole.step'], est=12, what='STEP files (per part + whole aircraft)',
                       cmds=[blender('tools/davinci_export_meshes.py', SITE + '/assets/concept-a.glb', SITE + '/data/viewer-data.json', W + '/step/mesh'),
                             py('tools/davinci_step_build.py', W + '/step/mesh', W + '/step/step', W + '/step/step_check.csv'),
                             blender('tools/blender_decimate_whole.py', W + '/step/mesh', W + '/step/whole_lite.json', '0.25', '400'),
                             py('tools/mesh_to_step.py', W + '/step/whole_lite.json', W + '/step/concept-a-whole-lite.step', 'Concept A whole aircraft (lite)'),
                             blender('tools/blender_decimate_whole.py', W + '/step/mesh', W + '/step/whole_full.json', '1.0', '100000000'),
                             py('tools/mesh_to_step.py', W + '/step/whole_full.json', W + '/step/concept-a-whole.step', 'Concept A whole aircraft'),
                             [PY, '-I', '-c', "import glob,os,shutil; d='%s/cad/step'; [os.remove(f) for f in glob.glob(d+'/parts/*.step') if not f.endswith('-solid.step')];"
                              " [shutil.copy(f, d+'/parts/') for f in glob.glob('%s/step/step/*.step')]; shutil.copy('%s/step/step_check.csv', d+'/parts/');"
                              " [shutil.copy('%s/step/'+n, d) for n in ('concept-a-whole.step','concept-a-whole-lite.step')]" % (A, W, W, W)]]),
    'proofs':     dict(inputs=[A + '/proofs/*.py', A + '/params-A.json', A + '/A.param', A + '/sitl/cad_mass.json', A + '/REQUIREMENTS-A.md',
                               A + '/BOM-A.csv', A + '/mechanism/out/T109_data/t109_results.json',
                               A + '/cad/amodel/*.py', A + '/cad/out/wire_inventory.json', A + '/cad/out/report.json'],     # read by gen_params_a.py
                       after=['cad_mass', 'wire_table', 'gate_cad'], soft=['gate_cad'], outs=[A + '/proofs/out/graph.json'], est=2,
                       what='proof chain + plain-English cards (run_all; strict FAILs are reported, not fatal)',
                       cmds=[py(A + '/proofs/run_all.py'), py(A + '/proofs/render_readable_a.py'), py(SITE + '/make_proof_embed.py')],
                       ok_codes={0: (0, 1)}),     # command 0 only: run_all.py exits 1 on a reported strict FAIL; render / embed (1, 2) must exit 0. Route chosen: per-command codes,
                                                  # because run_all.py passes a child's code through and build_graph.py (not editable here) also exits 1 on both a FAIL and a crash
    'drawings':   dict(inputs=[GEO, PRO, CON, A + '/drawings/*.py'] + FUSION_CORE, after=['gate_build', 'fingerprint'], soft=['gate_build', 'fingerprint'],
                       outs=[A + '/drawings/out/DRAWINGS-A.md'], est=12, what='engineering drawings, STL print files, carriers',
                       cmds=[[PY, '-B', A + '/drawings/make_drawings_a.py'], py(SITE + '/make_drawing_gallery.py')]),
    'build_guide': dict(inputs=[GEO, PRO, CON, A + '/cad/a_assembly_plan.py', A + '/cad/a_build_steps.py', A + '/make_build_guide_a.py', A + '/cad/parts_links_a.py',
                                A + '/cad/secure_a.py', A + '/sitl/cad_mass.json', A + '/drawings/out/DRAWINGS-A.md',
                                A + '/BOM-A.csv', A + '/drawings/out/links.json'],        # make_build_guide_a.py reads BOM-A.csv (:29) and links.json (:197)
                        after=['drawings', 'cad_mass', 'fingerprint'], soft=['fingerprint'], outs=[A + '/BUILD-GUIDE-A.md'], est=1,
                        what='written build guide (BUILD-GUIDE-A.md and the Explorer page)',
                        cmds=[py(A + '/make_build_guide_a.py'), py(SITE + '/make_build_guide.py')]),
    'build_sequence': dict(inputs=[A + '/cad/a_assembly_plan.py', A + '/cad/a_build_steps.py', A + '/cad/export_build_sequence.py', A + '/cad/out/assembly.json',
                                   A + '/cad/out/assembly_bench.json', A + '/cad/out/assembly_spar.json'],
                           after=['gate_build'], soft=['gate_build'], outs=[A + '/cad/out/build-sequence-a.json'], est=1,
                           what='78-step build sequence file for the hangar viewer (T-174 / T-186; the hangar copy is a separate hangar commit, reported, not written)',
                           cmds=[py(A + '/cad/export_build_sequence.py')]),
    'ga_sheet':   dict(inputs=[GEO, APP, PRO, CON, 'redesign/showcase/concept-a/make_sheet_a.py', 'redesign/showcase/drawing/*.py', 'redesign/blender/*.py',
                               A + '/params-A.json', 'redesign/params/CHANGE-LOG.md'],
                       after=['gate_build', 'fingerprint'], soft=['gate_build', 'fingerprint'], outs=['redesign/showcase/concept-a/drawing/a-sheet.svg'], est=2,
                       what='general arrangement sheet (Aircraft page)',
                       cmds=[blender('redesign/showcase/drawing/render_drawing.py', '--root', os.path.join(ROOT, A, 'cad', 'model'),
                                     '--out', os.path.join(ROOT, 'redesign', 'showcase', 'concept-a', 'drawing')),
                             py('redesign/showcase/concept-a/make_sheet_a.py')]),
    'film':       dict(inputs=[GEO, APP, PRO, CON, A + '/cad/a_build_steps.py', A + '/cad/a_assembly_plan.py', 'redesign/showcase/concept-a/render_build_a.py',
                               'redesign/showcase/concept-a/publish_assets.py', 'redesign/blender/*.py',
                               # what render_build_a.py reads (T-125b M3): params, mass, wires, linkage table, T097 / T098 / T101 records, claims, fea_arm.py as text, secure_a.py
                               A + '/params-A.json', A + '/sitl/cad_mass.json', A + '/cad/out/wire_inventory.json', A + '/cad/secure_a.py',
                               A + '/mechanism/out/linkage_kinematics.csv', A + '/mechanism/out/linkage_kinematics.json', A + '/mechanism/out/T101_results.json', A + '/mechanism/out/T098_results.json',
                               A + '/mechanism/out/T097_data/**', A + '/structures/fea_arm.py', A + '/proofs/claims.a*.json'],
                       after=['gate_build', 'fingerprint'], soft=['gate_build', 'fingerprint'], outs=['redesign/showcase/concept-a/animation/a-build.mp4'], est=80,
                       manual=True,           # standing rule (Dillon): no film re-render until he says go; run by hand, then --accept film (T-125b M2)
                       what='build film (17.1 min) and stage clips (MANUAL: no re-render until Dillon says go; then --accept film)',
                       cmds=[[PY, 'redesign/showcase/concept-a/render_build_a.py'], py('redesign/showcase/concept-a/publish_assets.py')]),
    'sims':       dict(inputs=[A + '/A.param', A + '/sitl/a_plant.py', A + '/sitl/a_aero.py', A + '/sitl/run_fwd.py', A + '/sitl/cad_mass.json',
                               A + '/structures/landing_a.py'], manual=True, est=240,
                       what='SITL flight / hover / landing rounds (MANUAL: ask Dillon first; then --accept sims)'),
    # audit S1-8: hand-run checks behind typed values in the claims; a change to the motor model, mass, parameters or linkage must show as stale
    'design_checks': dict(inputs=[A + '/structures/structures_a.py', A + '/structures/foam_103.py', A + '/structures/arm_cup_checks.py',
                                  A + '/structures/bridge_torsion_d206.py', A + '/structures/flutter_a.py', A + '/mechanism/*.py',
                                  A + '/prop_a.py', A + '/sitl/cad_mass.json', A + '/params-A.json'], manual=True, est=240,
                          what='structure, flutter and linkage checks (MANUAL: run by hand, then --accept design_checks)'),
    'replays':    dict(inputs=[A + '/sims3d/out/*.json', SITE + '/make_replays_view.py', SITE + '/make_sims_view.py', A + '/mechanism/out/T097_results.json'],
                       after=['sims'], est=1, what='Simulations page and 3-D replays', cmds=[py(SITE + '/make_sims_view.py')]),
    'status':     dict(inputs=[SITE + '/sync_status_a.py', 'docs/task-ledger.md', 'redesign/params/CHANGE-LOG.md', A + '/bom_a.py', A + '/BOM-A.csv'], est=1,
                       what='Status page', cmds=[py(SITE + '/sync_status_a.py')]),
    # bom: sync_bom_a.py rewrites the BOM tab of site/app.html and the hand-written BOM figures elsewhere on the page (T-125c); like status, app.html is not declared as an out (see the app_html lock)
    'bom':        dict(inputs=[A + '/BOM-A.csv', A + '/ORDER-1.csv', A + '/ORDER-TP1.csv', A + '/bom_a.py', SITE + '/sync_bom_a.py'], est=1,
                       what='BOM tab and BOM figures on the Explorer page', cmds=[py(SITE + '/sync_bom_a.py')]),
    # raw=True: make_bibliography.py scans text line by line, so a citation in a comment is an input (T-125b M4). Declared from its in_scope(): the
    # claims / params json, site/*.py and every text file under docs/. site/app.html is NOT declared: other targets rewrite it (cache tags, status,
    # guide) and would make this one stale in a loop; see docs/audits/2026-12-05-refresh-fixes.md.
    'bibliography': dict(inputs=['tools/make_bibliography.py', 'redesign/params/CHANGE-LOG.md', A + '/**/*.md', A + '/**/*.py', A + '/**/claims*.json', A + '/**/params*.json',
                                 SITE + '/*.py'] + ['docs/**/*' + e for e in ('.md', '.py', '.txt', '.html', '.yml', '.yaml', '.json', '.csv', '.js')],
                         raw=True, after=['wire_table', 'proofs', 'build_guide', 'drawings'], soft=['wire_table', 'proofs', 'build_guide', 'drawings'],   # orders only: they write its inputs
                         outs=['docs/BIBLIOGRAPHY.md'], est=1, what='bibliography (docs/BIBLIOGRAPHY.md and the Docs page)',
                         cmds=[py('tools/make_bibliography.py', '--site')]),
    'explorer':   dict(inputs=[SITE + '/app.html', SITE + '/*.css', SITE + '/*.js', SITE + '/data/viewer-data.json'],
                       after=['viewer_data', 'proofs', 'build_guide', 'ga_sheet', 'film', 'replays', 'status', 'bom', 'bibliography', 'drawings'],
                       outs=[SITE + '/index.html'], est=1, rewrites=[SITE + '/app.html'],      # cache_tags.py rewrites app.html (idempotent): hashed after the run
                       what='Explorer page (cache tags from file content, then index.html from app.html)', cmds=[py('tools/cache_tags.py'), py(SITE + '/make_index.py')]),
}

# groups usable with --only; 'quick' is also what --quick runs
GROUPS = {
    'quick': ['model', 'fingerprint', 'proofs', 'cad_mass', 'wire_table', 'status', 'bom', 'bibliography', 'viewer_data', 'build_guide', 'build_sequence', 'replays', 'explorer'],
    'gates': ['gate_cad', 'gate_build', 'gate_glb'],
    'heavy': ['gate_cad', 'gate_build', 'gate_glb', 'glb', 'drawings', 'ga_sheet', 'film', 'step'],
}
GROUPS['full'] = [n for n in TARGETS if not TARGETS[n].get('manual')]
# one lock per shared resource: lock name -> targets holding it while they run (copied into each target's `locks`)
LOCKS = {
    'app_html': ['proofs', 'drawings', 'ga_sheet', 'build_guide', 'replays', 'status', 'bom', 'bibliography', 'explorer'],   # all write site/app.html (docs/session-state.md:83; replays: make_sims_view.py:288)
    'blender': ['glb', 'ga_sheet', 'film', 'step'],
}
for _lock, _names in LOCKS.items():
    for _n in _names:
        TARGETS[_n].setdefault('locks', []).append(_lock)
SKIP_DIRS = ('/runs/', '/__pycache__/', '/.refresh_work/', '/out_fea/', '/_work/', '/node_modules/')
FILES_CACHE = {}      # file list and per-file hashes of one evaluation pass; cleared whenever a target finishes
FP_CACHE = {}
STLOCK = threading.Lock()


# ---------------------------------------------------------------- files and hashing
def _all_files():
    fl = FILES_CACHE.get('files')
    if fl is None:
        if os.path.exists(os.path.join(ROOT, '.git')):
            r = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
            if r.returncode != 0:               # an empty list would make every digest cover no files (T-125b m2)
                raise RuntimeError('refresh: git ls-files failed (exit %s): %s' % (r.returncode, (r.stderr or '').strip()[:200]))
            fl = [f for f in r.stdout.split('\n') if f]
        else:                                   # not a git checkout (the unit tests): walk the tree
            fl = []
            for d, _dirs, names in os.walk(ROOT):
                for n in names:
                    fl.append(os.path.relpath(os.path.join(d, n), ROOT).replace('\\', '/'))
        FILES_CACHE['files'] = fl               # local variable returned: another thread may clear the cache meanwhile
    return fl


def files_for(globs):
    """Tracked files plus untracked-but-present files matching the globs (git ls-files keeps scratch out)."""
    allf = _all_files()
    out = set()
    for g in globs:
        if g.startswith('@'):
            continue
        pat = g.replace('**/', '*').replace('/**', '/*')
        for f in allf:
            if fnmatch.fnmatch(f, pat) and not any(s in '/' + f for s in SKIP_DIRS):
                out.add(f)
    return sorted(out)


def normalise_py(data):
    """Token stream without comments, blank lines, spacing or indent width (a comment / whitespace edit is not a design change);
    None if tokenize cannot read it (the caller then hashes the raw bytes)."""
    try:
        toks = list(tokenize.tokenize(io.BytesIO(data).readline))
    except Exception:
        return None
    skip = (tokenize.COMMENT, tokenize.NL, tokenize.ENCODING, tokenize.ENDMARKER)
    keep_empty = (tokenize.INDENT, tokenize.DEDENT, tokenize.NEWLINE)
    return '\n'.join('%d:%s' % (t.type, '' if t.type in keep_empty else t.string) for t in toks if t.type not in skip).encode('utf-8')


def file_hash(f, raw=False):
    """raw=True: comments count (for consumers that read comments as data, e.g. the bibliography)."""
    key = ('h', f, raw)
    v = FILES_CACHE.get(key)
    if v is None:
        with open(os.path.join(ROOT, f), 'rb') as fh:
            data = fh.read()
        if f.endswith(('.py', '.md', '.html', '.css', '.js', '.json', '.param', '.csv', '.txt', '.yml', '.yaml')):
            data = data.replace(b'\r\n', b'\n')                          # line endings are not a design change
        if f.endswith('.py') and not raw:
            n = normalise_py(data)
            data = data if n is None else b'N' + n
        v = FILES_CACHE[key] = hashlib.sha256(data).digest()
    return v


def fp_digests(st):
    """Digests of tools/cad_fingerprint.py: from the file when the fingerprint target is current, else computed live into a temp file
    (read only: no stamp, no change to the work directory). None if unavailable."""
    cached = FP_CACHE.get('d', '__none__')       # .get: another thread may clear the cache between a membership test and the read
    if cached != '__none__':
        return cached
    d = None
    rec = (st or {}).get(FP_TARGET)
    trusted = os.path.isfile(FINGERPRINT) and (FP_TARGET not in TARGETS or (rec and rec.get('hash') in (digest(FP_TARGET, st), digest(FP_TARGET, st, legacy=True))))
    try:
        if trusted:
            with open(FINGERPRINT, encoding='utf-8') as f:
                d = json.load(f)['digests']
        elif FP_CMD is not None and FP_TARGET in TARGETS:
            with tempfile.TemporaryDirectory() as td:
                out = os.path.join(td, 'fingerprint.json')
                r = subprocess.run(FP_CMD(out), cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
                if r.returncode == 0:
                    with open(out, encoding='utf-8') as f:
                        d = json.load(f)['digests']
                else:                           # T-125b m4: say why the fingerprint is unavailable
                    last = [l for l in (r.stderr or '').strip().splitlines() if l.strip()]
                    print('refresh: live fingerprint failed (exit %d): %s' % (r.returncode, last[-1] if last else 'no message'), file=sys.stderr)
    except (OSError, ValueError, KeyError):
        d = None
    FP_CACHE['d'] = d
    return d


def portable(cmds):
    """The commands with machine-specific paths replaced by names (interpreter, Blender, repo, work dir), so a digest means the same on every
    checkout (T-125b M5). Backslashes become slashes first."""
    reps = [(PY, 'python'), (BLENDER, 'blender'), (WORK, '$WORK'), (ROOT, '$ROOT')]       # WORK is inside ROOT: replace it first
    out = []
    for c in cmds:
        row = []
        for x in c:
            s = str(x).replace('\\', '/')
            for src, name in reps:
                s = s.replace(str(src).replace('\\', '/'), name)
            row.append(s)
        out.append(row)
    return out


def _rel_globs(globs):
    """Repo-relative form of globs (absolute ones under ROOT are made relative; others dropped)."""
    root = ROOT.replace('\\', '/').rstrip('/') + '/'
    out = []
    for g in globs:
        g = g.replace('\\', '/')
        if os.path.isabs(g) or (len(g) > 1 and g[1] == ':'):
            if not g.startswith(root):
                continue
            g = g[len(root):]
        out.append(g)
    return out


def digest(name, st=None, legacy=False, skip=()):
    """Hash of target `name`: its commands, input globs, fingerprint tokens and input files. A target's own `outs` are never inputs, and neither are
    the globs in `skip`. legacy=True reproduces the digest recorded by refresh.py before T-125b (absolute paths in the commands, outs not excluded)
    so that old stamps still match."""
    h = hashlib.sha256()
    t = TARGETS[name]
    h.update(json.dumps([t.get('cmds', []) if legacy else portable(t.get('cmds', [])), t['inputs']], default=str).encode())
    tokens = [i for i in t['inputs'] if i.startswith('@')]
    if tokens:
        d = fp_digests(st if st is not None else load())
        for tok in tokens:
            h.update(('%s=%s' % (tok, (d or {}).get(tok[1:], 'unavailable'))).encode())
    files = files_for(t['inputs'])
    if not legacy:
        excl = set(files_for(_rel_globs(list(t.get('outs', [])) + list(skip))))
        files = [f for f in files if f not in excl]
    raw = bool(t.get('raw'))
    for f in files:
        if os.path.isfile(os.path.join(ROOT, f)):
            h.update(f.encode())
            h.update(file_hash(f, raw))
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
    if not os.path.exists(STAMPS):
        return {}
    try:
        with open(STAMPS, encoding='utf-8') as f:
            st = json.load(f)
        if not isinstance(st, dict):
            raise ValueError('not a JSON object')
        return st
    except ValueError as e:                       # empty or corrupt (json.JSONDecodeError is a ValueError): one clear line, no traceback (T-125b M7)
        raise SystemExit('refresh: %s is empty or corrupt (%s). Restore it with `git checkout -- tools/refresh_stamps.json`, or delete it to treat '
                         'every target as never built.' % (os.path.relpath(STAMPS, ROOT).replace('\\', '/'), e))


def save(st):
    """Atomic: write a temp file in the same directory, then os.replace it over the stamps (a failed write leaves the old file intact)."""
    with STLOCK:
        txt = json.dumps(st, indent=1, sort_keys=True)
        tmp = STAMPS + '.%d.tmp' % os.getpid()
        for attempt in range(6):   # Windows: the file is at times held by another process (Errno 22 / 13); retry so a long run is not lost
            try:
                with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(txt)
                os.replace(tmp, STAMPS)
                return
            except OSError:
                if attempt == 5:
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass
                    raise
                time.sleep(0.5 * (attempt + 1))


# ---------------------------------------------------------------- staleness
def own_reason(n, st):
    """(digest, reason) when target n is stale by itself (never built, inputs changed, declared output missing); else None."""
    t = TARGETS[n]
    dg = digest(n, st)
    rec = st.get(n)
    if not rec:
        return dg, 'never built by refresh.py'
    if rec['hash'] != dg and rec['hash'] != digest(n, st, legacy=True):     # a stamp written before T-125b (absolute paths) still counts when nothing changed
        return dg, 'inputs changed since %s' % rec.get('at', '?')
    for pat in t.get('outs', []):
        if not globmod.glob(os.path.join(ROOT, pat), recursive=True):
            return dg, 'output missing: %s' % pat
    return None


def stale_one(n, st, ignore=(), memo=None):
    """(digest, reason) when n is stale: by itself or because a hard (non-soft) `after` target not in `ignore` is stale; else None."""
    memo = {} if memo is None else memo
    if n in memo:
        return memo[n]
    t = TARGETS[n]
    r = own_reason(n, st)
    if r is None:
        for d in t.get('after', []):
            if d in t.get('soft', []) or d in ignore:
                continue
            if stale_one(d, st, ignore, memo):
                r = (digest(n, st), 'downstream of stale %s' % d)
                break
    memo[n] = r
    return r


def stale(st, ignore=()):
    FP_CACHE.clear()
    memo, res = {}, {}
    for n in order():
        r = stale_one(n, st, ignore, memo)
        if r:
            res[n] = r
    return res


def manual_blocker(n, st, ignore=()):
    """Name of a stale MANUAL target that n follows (hard, transitively), else None."""
    for d in TARGETS[n].get('after', []):
        if d in TARGETS[n].get('soft', []) or d in ignore:
            continue
        if TARGETS[d].get('manual') and stale_one(d, st, ignore):
            return d
        b = manual_blocker(d, st, ignore)
        if b:
            return b
    return None


# ---------------------------------------------------------------- timing
def dur(n, st):
    """Seconds: the last measured build, else parsed from `how`, else the stated est."""
    rec = (st or {}).get(n) or {}
    if rec.get('secs') is not None:
        return float(rec['secs'])
    how = rec.get('how', '')
    if how.startswith('built '):
        try:
            return float(how.split()[1])
        except (ValueError, IndexError):
            pass
    return TARGETS[n]['est'] * 60.0


def predict(names, jobs, st):
    """Predicted wall seconds for running `names` with `jobs` workers (list scheduling in order(): dependencies inside the set, one lock at a time per
    name, measured durations). Prediction only; CPU sharing between concurrent targets is not modelled."""
    todo = [n for n in order() if n in set(names)]
    running, t, held = [], 0.0, set()
    while todo or running:
        started = True
        while started and len(running) < max(1, jobs):
            started = False
            for n in todo:
                tg = TARGETS[n]
                if any(d in todo or any(d == r[1] for r in running) for d in tg.get('after', []) if d in names):
                    continue
                if held & set(tg.get('locks', [])):
                    continue
                running.append((t + dur(n, st), n))
                held |= set(tg.get('locks', []))
                todo.remove(n)
                started = True
                break
        if not running:
            break
        running.sort()
        end, n = running.pop(0)
        t = end
        held -= set(TARGETS[n].get('locks', []))
        for e, m in running:                       # locks still held by other running targets
            held |= set(TARGETS[m].get('locks', []))
    return t


def fmt_s(s):
    return '%d s' % s if s < 120 else '%.1f min' % (s / 60.0)


# ---------------------------------------------------------------- run
def run_target(n, st, locks_rt):
    """Run the commands of n under its locks; stamp it on success. Returns (ok, seconds, message).
    The inputs are hashed before the commands run and again after them (T-125b C2): if they changed during the run the target is not stamped
    (and counts as failed, so nothing downstream is built from it). Any exception is a reported FAIL, not a crash of the whole run."""
    t = TARGETS[n]
    names = sorted(t.get('locks', []))
    for ln in names:
        locks_rt[ln].acquire()
    t0 = time.time()
    try:
        logp = os.path.join(WORK, 'log_%s.txt' % n)
        rw = list(t.get('rewrites', []))            # inputs the target itself rewrites (idempotently): left out of the before / after comparison
        FILES_CACHE.clear()
        FP_CACHE.clear()
        pre = digest(n, st, skip=rw)
        ok_codes = t.get('ok_codes', {})            # {command index: accepted exit codes}; every other command must exit 0 (T-125b C1)
        cmd_secs = []
        with open(logp, 'w', encoding='utf-8') as log:
            for i, c in enumerate(t['cmds']):
                c0 = time.time()
                r = subprocess.run(c, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
                cmd_secs.append(round(time.time() - c0, 1))
                if r.returncode not in ok_codes.get(i, (0,)):
                    return False, time.time() - t0, 'FAIL  %-13s exit %d in %s (log %s)' % (n, r.returncode, ' '.join(str(x) for x in c[:4]), logp)
        secs = time.time() - t0
        FILES_CACHE.clear()
        FP_CACHE.clear()
        if digest(n, st, skip=rw) != pre:
            return False, secs, 'STALE %-13s inputs changed during the run: stale (not stamped; its dependents are not built; run it again)' % n
        old = st.get(n) or {}
        hist = (list(old.get('history', [])) + [round(secs, 1)])[-5:]
        st[n] = dict(hash=digest(n, st), at=time.strftime('%Y-%m-%d %H:%M'), how='built %.0f s' % secs, secs=round(secs, 1), cmd_secs=cmd_secs, history=hist)
        save(st)
        return True, secs, ''
    except Exception as e:                           # includes a failed stamps write after retries
        return False, time.time() - t0, 'FAIL  %-13s %s: %s' % (n, type(e).__name__, str(e)[:200])
    finally:
        for ln in reversed(names):
            locks_rt[ln].release()


def execute(sel, forced, jobs, st, ignore):
    """Run the targets in `sel` (set) in dependency order. Returns (ran, failed, blocked)."""
    pending = [n for n in order() if n in sel]
    state, ran, failed, blocked = {}, [], [], []
    held, running = set(), {}
    locks_rt = {}
    for n in TARGETS:
        for ln in TARGETS[n].get('locks', []):
            locks_rt.setdefault(ln, threading.Lock())
    stop = False
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        while pending or running:
            progressed = False
            for n in list(pending):
                t = TARGETS[n]
                deps = [d for d in t.get('after', []) if d in sel]
                if stop or any(state.get(d) in ('failed', 'blocked') for d in deps):
                    state[n] = 'blocked'
                    pending.remove(n)
                    blocked.append(n)
                    print('NOT RUN %-12s %s' % (n, 'stopped after a failure (not run)' if stop else 'a target it follows failed or was not run'), flush=True)
                    progressed = True
                    continue
                if any(d not in state for d in deps):
                    continue
                if t.get('manual'):
                    pending.remove(n)
                    state[n] = 'manual'
                    if n in forced or stale_one(n, st, ignore):
                        print('SKIP  %-13s manual target, never run by refresh.py: %s' % (n, t['what']), flush=True)
                    progressed = True
                    continue
                if n not in forced:
                    r = stale_one(n, st, ignore)                      # re-evaluated now: upstream targets may have rewritten its inputs
                    if r is None:
                        pending.remove(n)
                        state[n] = 'current'
                        progressed = True
                        continue
                    b = manual_blocker(n, st, ignore)
                    if b:
                        why = stale_one(b, st, ignore)[1]
                        if own_reason(n, st) is None:                 # stale only because of the manual target: report, do not run
                            pending.remove(n)
                            state[n] = 'waiting'
                            blocked.append(n)
                            print('NOT RUN %-12s waits for stale manual target %s (%s); run it by hand, then --accept %s' % (n, b, why, b), flush=True)
                            progressed = True
                            continue
                        print('NOTE  %-13s runs although manual target %s is stale (%s): its own inputs changed' % (n, b, why), flush=True)
                if len(running) >= max(1, jobs) or held & set(t.get('locks', [])):
                    continue
                pending.remove(n)
                held |= set(t.get('locks', []))
                print('RUN   %-13s %s (about %s)' % (n, t['what'], fmt_s(dur(n, st))), flush=True)
                running[pool.submit(run_target, n, st, locks_rt)] = n
                progressed = True
            if running and not progressed:
                done, _ = concurrent.futures.wait(list(running), return_when=concurrent.futures.FIRST_COMPLETED)
                for fu in done:
                    n = running.pop(fu)
                    held -= set(TARGETS[n].get('locks', []))
                    for m in running.values():
                        held |= set(TARGETS[m].get('locks', []))
                    ok, secs, msg = fu.result()
                    if ok:
                        state[n] = 'built'
                        ran.append(n)
                    else:
                        state[n] = 'failed'
                        failed.append(n)
                        print(msg + ('; stopping: nothing downstream is rebuilt' if jobs <= 1 else '; its downstream targets are not run'), flush=True)
                        if jobs <= 1:
                            stop = True
            elif not running and not progressed and pending:
                raise RuntimeError('refresh: scheduler stuck on %s' % pending)
    return ran, failed, blocked


def expand(names):
    out = []
    for n in names:
        for m in (GROUPS[n] if n in GROUPS and n not in TARGETS else [n]):
            if m not in out:
                out.append(m)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--bench', action='store_true')
    ap.add_argument('--force', action='store_true', help='rebuild every non-manual target (with --quick: the quick group)')
    ap.add_argument('--quick', action='store_true', help='cheap targets only (group quick); never the gates, the film or Blender')
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--only', nargs='+')
    ap.add_argument('--accept', nargs='+')
    a = ap.parse_args(argv)
    if a.only and a.quick:
        ap.error('--only and --quick cannot be combined')
    if a.jobs < 1:
        ap.error('--jobs must be at least 1')
    FILES_CACHE.clear()
    FP_CACHE.clear()
    st = load()
    if a.list:
        for n in order():
            t = TARGETS[n]
            print('%-13s %4d min  %s%s  (after: %s)' % (n, t['est'], t['what'], '  [MANUAL]' if t.get('manual') else '', ', '.join(t.get('after', [])) or '-'))
        print('groups: %s' % '; '.join('%s = %s' % (g, ', '.join(v)) for g, v in GROUPS.items()))
        return 0
    known = list(TARGETS) + [g for g in GROUPS if g not in TARGETS]
    for names in (a.only, a.accept if a.accept and a.accept != ['all'] else None):
        bad = [n for n in (names or []) if n not in known]
        if bad:
            print('refresh: unknown target or group: %s (targets: %s; groups: %s)' % (', '.join(bad), ', '.join(TARGETS), ', '.join(GROUPS)), file=sys.stderr)
            return 2
    if a.accept:
        names = [n for n in order() if not TARGETS[n].get('manual')] if a.accept == ['all'] else expand(a.accept)
        for n in names:
            old = st.get(n) or {}
            st[n] = dict(old, hash=digest(n, st), at=time.strftime('%Y-%m-%d %H:%M'), how='accepted (built by hand)')
        save(st)
        print('accepted: %s' % ', '.join(names))
        return 0
    nonmanual = [n for n in order() if not TARGETS[n].get('manual')]
    if a.only:
        scope = set(expand(a.only))
    elif a.quick:
        scope = set(GROUPS['quick'])
    else:
        scope = set(TARGETS)
    scoped = bool(a.only or a.quick)
    ignore = set(TARGETS) - scope if scoped else set()            # propagation from outside the scope does not count
    forced = set()
    if a.only:
        forced = set(scope)
    elif a.force:
        forced = {n for n in scope if not TARGETS[n].get('manual')}
    if a.bench:
        todo = {n: r for n, r in stale(st, ignore).items() if n in scope}
        todo.update({n: (digest(n, st), 'forced') for n in forced})
        print('%-13s %7s %10s %10s %6s  %s' % ('target', 'est', 'measured', 'avg last5', 'builds', 'state'))
        for n in order():
            if n not in scope:
                continue
            rec = st.get(n) or {}
            hist = rec.get('history') or ([rec['secs']] if rec.get('secs') is not None else [])
            print('%-13s %7s %10s %10s %6d  %s' % (n, '%d min' % TARGETS[n]['est'], fmt_s(dur(n, st)) if rec else '-', fmt_s(sum(hist) / len(hist)) if hist else '-',
                                                    len(hist), 'STALE' if n in todo else 'current'))
        run_names = [n for n in todo if not TARGETS[n].get('manual')]
        print('predicted (not run): est %s, measured %s for %d stale target(s); wall time %s with --jobs 1, %s with --jobs 2, %s with --jobs 4'
              % (fmt_s(sum(TARGETS[n]['est'] for n in run_names) * 60), fmt_s(sum(dur(n, st) for n in run_names)), len(run_names),
                 fmt_s(predict(run_names, 1, st)), fmt_s(predict(run_names, 2, st)), fmt_s(predict(run_names, 4, st))))
        return 0
    todo = {n: r for n, r in stale(st, ignore).items() if n in scope}
    for n in forced:
        todo[n] = (digest(n, st), 'forced by --only' if a.only else 'forced by --force')
    if a.check or a.dry_run:
        if not todo:
            print('refresh: everything is up to date (%d targets)' % (len(scope)))
            return 0
        tot = 0
        names = []
        for n in order():
            if n not in todo:
                continue
            _, why = todo[n]
            t = TARGETS[n]
            if not t.get('manual'):
                tot += dur(n, st)
                names.append(n)
            print('STALE %-13s %7s  %s: %s%s' % (n, fmt_s(dur(n, st)), t['what'], why, '  [MANUAL: ask before running]' if t.get('manual') else ''))
        print('refresh: %d stale, about %s to rebuild (predicted from %s; not run)%s' % (
            len(todo), fmt_s(tot), 'measured durations, est where never built',
            '' if a.dry_run else '; run python -I tools/refresh.py'))
        if a.dry_run:
            print('predicted wall time: %s with --jobs 1, %s with --jobs 2' % (fmt_s(predict(names, 1, st)), fmt_s(predict(names, 2, st))))
        return 1 if a.check else 0
    os.makedirs(WORK, exist_ok=True)
    ran, failed, blocked = execute(scope, forced, a.jobs, st, ignore)
    FILES_CACHE.clear()
    left = stale(st, ignore)
    left_scope = [n for n in order() if n in left and n in scope]
    outside = [n for n in order() if n in stale(st) and n not in scope]
    print('refresh: rebuilt %s; still stale: %s' % (', '.join(ran) or 'nothing', ', '.join(left_scope) or 'none'))
    if outside:
        print('refresh: stale outside the %s scope (not run): %s' % ('quick' if a.quick else '--only', ', '.join(outside)))
    if failed:
        return 2
    return 1 if any(not TARGETS[n].get('manual') for n in left_scope) else 0


if __name__ == '__main__':
    sys.exit(main())
