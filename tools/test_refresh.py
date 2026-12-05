"""Tests for tools/refresh.py (T-125). Toy targets in a temp directory; no real target is built.

    python -I -m unittest discover -s tools -p test_refresh.py -v       (from the repo root; under 30 s)

refresh.ROOT / STAMPS / WORK / FINGERPRINT / TARGETS / GROUPS / LOCKS are monkeypatched per test."""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('refresh_under_test', os.path.join(HERE, 'refresh.py'))
refresh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(refresh)
PYX = sys.executable


def cmd(code):
    return [PYX, '-I', '-c', code]


def writer(path, text):
    return cmd("import os; os.makedirs(os.path.dirname(%r) or '.', exist_ok=True); open(%r,'w').write(%r)" % (path, path, text))


def tracer(name, sleep=0.0, fail=False):
    return cmd("import time,sys; t=time.time(); time.sleep(%s); open('trace_%s.txt','w').write('%s %%f %%f\\n' %% (t, time.time())); sys.exit(%d)"
               % (sleep, name, name, 3 if fail else 0))


def T(inputs=(), cmds=None, **kw):
    d = dict(inputs=list(inputs), cmds=cmds if cmds is not None else [cmd('pass')], est=1, what='toy')
    d.update(kw)
    return d


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='refresh_toy_')
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.saved = {k: getattr(refresh, k) for k in ('ROOT', 'STAMPS', 'WORK', 'FINGERPRINT', 'TARGETS', 'GROUPS', 'LOCKS', 'FP_CMD')}
        self.addCleanup(lambda: [setattr(refresh, k, v) for k, v in self.saved.items()])
        os.makedirs(os.path.join(self.tmp, 'tools'))
        refresh.ROOT = self.tmp
        refresh.STAMPS = os.path.join(self.tmp, 'tools', 'refresh_stamps.json')
        refresh.WORK = os.path.join(self.tmp, 'work')
        refresh.FINGERPRINT = os.path.join(self.tmp, 'work', 'fingerprint.json')
        refresh.GROUPS = {'quick': []}
        refresh.LOCKS = {}
        refresh.FP_CMD = None
        if hasattr(refresh, 'FILES_CACHE'):
            refresh.FILES_CACHE.clear()

    def put(self, rel, text):
        p = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        if hasattr(refresh, 'FILES_CACHE'):
            refresh.FILES_CACHE.clear()

    def read(self, rel):
        with open(os.path.join(self.tmp, rel), encoding='utf-8') as f:
            return f.read()

    def exists(self, rel):
        return os.path.exists(os.path.join(self.tmp, rel))

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = refresh.main(list(argv))
            except SystemExit as e:
                rc = e.code if isinstance(e.code, int) else 2
                err.write(str(e.code))
        return rc, out.getvalue(), err.getvalue()

    def stamps(self):
        return refresh.load()

    def trace(self):
        import glob       # one file per target: concurrent appends to one file fail on Windows
        out = []
        for f in sorted(glob.glob(os.path.join(self.tmp, 'trace_*.txt'))):
            with open(f, encoding='utf-8') as fh:
                out += [l.split() for l in fh.read().splitlines()]
        return out


class TestPropagation(Base):
    def test_downstream_stale_when_after_target_stale(self):
        self.put('a.txt', '1')
        refresh.TARGETS = {'a': T(['a.txt']), 'b': T([], after=['a']), 'c': T([], after=['b']), 'd': T([])}
        self.run_main('--accept', 'all')
        self.assertEqual(refresh.stale(refresh.load()), {})
        self.put('a.txt', '2')
        s = refresh.stale(refresh.load())
        self.assertEqual(sorted(s), ['a', 'b', 'c'])               # b, c have no changed input of their own
        self.assertIn('a', s['b'][1])

    def test_soft_dependency_orders_but_does_not_propagate(self):
        self.put('a.txt', '1')
        refresh.TARGETS = {'a': T(['a.txt']), 'b': T([], after=['a'], soft=['a'])}
        self.run_main('--accept', 'all')
        self.put('a.txt', '2')
        self.assertEqual(sorted(refresh.stale(refresh.load())), ['a'])
        self.assertEqual(refresh.order(), ['a', 'b'])

    def test_stale_manual_target_blocks_downstream_run(self):
        self.put('s.txt', '1')
        refresh.TARGETS = {'m': T(['s.txt'], manual=True), 'r': T([], cmds=[tracer('r')], after=['m'])}
        self.run_main('--accept', 'all')
        self.put('s.txt', '2')
        rc, out, _ = self.run_main()
        self.assertNotEqual(rc, 0)
        self.assertEqual(self.trace(), [])                          # r was not rebuilt from the stale manual result
        self.assertIn('r', refresh.stale(refresh.load()))


class TestRunLoop(Base):
    def test_target_whose_input_is_rewritten_upstream_in_the_same_run_is_built(self):
        self.put('in.txt', '1')
        self.put('mid.txt', 'old')
        refresh.TARGETS = {'a': T(['in.txt'], cmds=[writer('mid.txt', 'new')]),
                           'b': T(['mid.txt'], cmds=[tracer('b')], after=['a'], soft=['a'])}
        self.run_main('--accept', 'all')
        self.put('in.txt', '2')
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 0, out)
        self.assertEqual([t[0] for t in self.trace()], ['b'])      # a's output moved b's input mid-run: b ran (no start-of-run snapshot)

    def test_exit_non_zero_when_something_is_left_stale(self):
        self.put('d.txt', '1')
        self.put('e.txt', '1')
        refresh.TARGETS = {'d': T(['d.txt']), 'e': T(['e.txt'], cmds=[writer('d.txt', 'changed by e')], after=['d'], soft=['d'])}
        self.run_main('--accept', 'all')
        self.put('d.txt', '2')
        self.put('e.txt', '2')
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 1, out)                                # e rewrote d's input after d was built
        self.assertIn('still stale: d', out)

    def test_clean_run_returns_zero(self):
        self.put('x.txt', '1')
        refresh.TARGETS = {'x': T(['x.txt'])}
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 0, out)
        self.assertEqual(refresh.stale(refresh.load()), {})


class TestOuts(Base):
    def test_declared_outs_missing_means_stale(self):
        refresh.TARGETS = {'o': T([], cmds=[writer('out/o.txt', 'x')], outs=['out/*.txt'])}
        self.run_main()
        self.assertEqual(refresh.stale(refresh.load()), {})
        os.remove(os.path.join(self.tmp, 'out', 'o.txt'))
        s = refresh.stale(refresh.load())
        self.assertIn('o', s)
        self.assertIn('output', s['o'][1])

    def test_outs_are_found_even_when_untracked_or_ignored(self):
        refresh.TARGETS = {'o': T([], outs=['deep/dir/*.bin'])}
        self.run_main('--accept', 'all')
        self.assertIn('o', refresh.stale(refresh.load()))           # accept does not invent the output
        self.put('deep/dir/a.bin', '1')
        self.assertEqual(refresh.stale(refresh.load()), {})

    def test_every_real_target_with_outs_uses_a_string_list(self):
        for n, t in self.saved['TARGETS'].items():
            self.assertIsInstance(t.get('outs', []), list, n)


class TestSelection(Base):
    def setUp(self):
        super().setUp()
        self.put('a.txt', '1')
        refresh.TARGETS = {'a': T(['a.txt'], cmds=[tracer('a')]), 'b': T([], cmds=[tracer('b')], after=['a']),
                           'c': T([], cmds=[tracer('c')]), 'm': T([], manual=True, cmds=[tracer('m')])}
        refresh.GROUPS = {'quick': ['a', 'c'], 'pair': ['b', 'c']}

    def names(self):
        return sorted(t[0] for t in self.trace())

    def test_force_rebuilds_everything_non_manual(self):
        self.run_main('--accept', 'all')
        rc, out, _ = self.run_main('--force')
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.names(), ['a', 'b', 'c'])             # not the manual m
        self.assertIn('SKIP', out)

    def test_up_to_date_run_builds_nothing(self):
        self.run_main('--accept', 'all')
        rc, out, _ = self.run_main()
        self.assertEqual((rc, self.names()), (0, []))

    def test_only_accepts_a_group_name_and_force_semantics(self):
        self.run_main('--accept', 'all')
        rc, out, _ = self.run_main('--only', 'pair')
        self.assertEqual(self.names(), ['b', 'c'])

    def test_quick_runs_only_the_quick_group(self):
        rc, out, _ = self.run_main('--quick')                       # nothing stamped: a, b, c, m stale
        self.assertEqual(self.names(), ['a', 'c'])
        self.assertEqual(rc, 0, out)                                # b is outside the scope, so it does not fail a quick run
        self.assertIn('outside the quick scope', out)

    def test_quick_force_rebuilds_the_quick_group(self):
        self.run_main('--accept', 'all')
        self.run_main('--quick', '--force')
        self.assertEqual(self.names(), ['a', 'c'])

    def test_unknown_only_name_is_a_clear_error(self):
        rc, out, err = self.run_main('--only', 'nope')
        self.assertNotEqual(rc, 0)
        self.assertIn('unknown', (out + err).lower())
        self.assertIn('nope', out + err)
        self.assertEqual(self.names(), [])

    def test_accept_all_excludes_manual_targets(self):
        rc, out, _ = self.run_main('--accept', 'all')
        st = refresh.load()
        self.assertEqual(sorted(st), ['a', 'b', 'c'])
        rc, out, _ = self.run_main('--accept', 'm')                 # naming it explicitly still works
        self.assertIn('m', refresh.load())

    def test_docstring_documents_force_quick_and_groups(self):
        for w in ('--force', '--quick', '--jobs', '--bench', 'groups'):
            self.assertIn(w, refresh.__doc__)


class TestNormalisation(Base):
    def digest_of(self, text, name='f.py'):
        self.put(name, text)
        refresh.TARGETS = {'t': T([name])}
        return refresh.digest('t')

    def test_comment_and_whitespace_edits_do_not_change_the_hash(self):
        base = self.digest_of("x = 1\ny = x + 2\n")
        self.assertEqual(base, self.digest_of("x = 1  # a note\n\n\ny=x+2   \n"))
        self.assertEqual(base, self.digest_of("# header\nx = 1\r\ny = x + 2\r\n"))
        self.assertEqual(base, self.digest_of("x    =    1\ny = x +\\\n 2\n"))

    def test_real_code_change_changes_the_hash(self):
        self.assertNotEqual(self.digest_of("x = 1\n"), self.digest_of("x = 2\n"))
        self.assertNotEqual(self.digest_of("def f():\n    return 1\n"), self.digest_of("def f():\n    return 1\nprint(1)\n"))

    def test_string_content_is_not_a_comment(self):
        self.assertNotEqual(self.digest_of("s = 'a # b'\n"), self.digest_of("s = 'a # c'\n"))

    def test_indent_width_is_not_a_change_but_structure_is(self):
        self.assertEqual(self.digest_of("if 1:\n    x = 1\n"), self.digest_of("if 1:\n        x = 1\n"))
        self.assertNotEqual(self.digest_of("if 1:\n    x = 1\ny = 2\n"), self.digest_of("if 1:\n    x = 1\n    y = 2\n"))

    def test_tokenize_failure_falls_back_to_raw_bytes(self):
        a = self.digest_of("x = (1,\n", 'bad.py')                    # unterminated bracket: tokenize raises
        b = self.digest_of("x = (1,\n\n", 'bad.py')
        self.assertNotEqual(a, b)                                   # raw bytes: whitespace counts
        self.assertEqual(a, self.digest_of("x = (1,\r\n", 'bad.py'))   # CRLF is still normalised

    def test_non_python_files_keep_raw_hash_with_crlf_normalised(self):
        self.assertNotEqual(self.digest_of("a  b\n", 'n.md'), self.digest_of("a b\n", 'n.md'))
        self.assertEqual(self.digest_of("a\nb\n", 'n.md'), self.digest_of("a\r\nb\r\n", 'n.md'))


class TestTiming(Base):
    def test_stamp_stores_command_times_and_a_history_of_five(self):
        refresh.TARGETS = {'t': T([], cmds=[cmd('pass'), cmd('pass')], est=2)}
        for _ in range(7):
            self.run_main('--force')
        rec = refresh.load()['t']
        self.assertEqual(len(rec['cmd_secs']), 2)
        self.assertEqual(len(rec['history']), 5)
        self.assertIn('secs', rec)
        self.assertTrue(rec['how'].startswith('built'))

    def test_bench_prints_est_measured_and_predicted_time(self):
        self.put('i.txt', '1')
        refresh.TARGETS = {'t': T(['i.txt'], est=2), 'u': T([], after=['t'], est=3)}
        self.run_main('--force')
        rec = refresh.load()
        rec['t']['secs'] = 120.0
        rec['u']['secs'] = 30.0
        refresh.save(rec)
        self.put('i.txt', '2')                                       # t stale, u stale downstream
        rc, out, _ = self.run_main('--bench')
        self.assertEqual(rc, 0)
        for w in ('est', 'measured', 't ', 'u ', 'predicted', 'STALE'):
            self.assertIn(w, out)
        self.assertIn('2.0 min', out)                                # t measured 120 s
        self.assertIn('measured 2.5 min for 2 stale', out)           # 120 + 30 s predicted from the stamps

    def test_predicted_wall_time_depends_on_jobs_and_locks(self):
        refresh.TARGETS = {'a': T([], est=1), 'b': T([], est=1), 'c': T([], est=1, after=['a'])}
        st = {n: dict(hash='x', secs=60.0) for n in refresh.TARGETS}
        self.assertEqual(refresh.predict(['a', 'b', 'c'], 1, st), 180.0)
        self.assertEqual(refresh.predict(['a', 'b', 'c'], 2, st), 120.0)
        self.assertEqual(refresh.predict(['a', 'b'], 2, st), 60.0)
        refresh.TARGETS['a']['locks'] = ['L']
        refresh.TARGETS['b']['locks'] = ['L']
        self.assertEqual(refresh.predict(['a', 'b'], 2, st), 120.0)       # one lock: serial even with two workers


class TestJobs(Base):
    def spans(self):
        return {t[0]: (float(t[1]), float(t[2])) for t in self.trace()}

    def test_lock_prevents_overlap_and_unlocked_targets_do_overlap(self):
        refresh.TARGETS = {'l1': T([], cmds=[tracer('l1', 0.5)], locks=['app']), 'l2': T([], cmds=[tracer('l2', 0.5)], locks=['app']),
                           'l3': T([], cmds=[tracer('l3', 0.5)], locks=['app']), 'free': T([], cmds=[tracer('free', 0.5)])}
        rc, out, _ = self.run_main('--jobs', '4')
        self.assertEqual(rc, 0, out)
        s = self.spans()
        self.assertEqual(sorted(s), ['free', 'l1', 'l2', 'l3'])
        locked = sorted((s[k] for k in ('l1', 'l2', 'l3')))
        for (a0, a1), (b0, b1) in zip(locked, locked[1:]):
            self.assertLessEqual(a1, b0 + 1e-3)                    # no two locked targets overlap
        overlaps = [k for k in ('l1', 'l2', 'l3') if s[k][0] < s['free'][1] and s['free'][0] < s[k][1]]
        self.assertTrue(overlaps, 'the unlocked target should run alongside a locked one')

    def test_real_targets_declare_the_app_html_and_blender_locks(self):
        T_ = self.saved['TARGETS']
        for n in ('proofs', 'drawings', 'ga_sheet', 'build_guide', 'status', 'bom', 'bibliography', 'explorer'):
            self.assertIn('app_html', T_[n].get('locks', []), n)
        for n in ('glb', 'ga_sheet', 'film', 'step'):
            self.assertIn('blender', T_[n].get('locks', []), n)

    def test_failure_stops_downstream_only(self):
        refresh.TARGETS = {'x': T([], cmds=[tracer('x', 0.1, fail=True)]), 'y': T([], cmds=[tracer('y')], after=['x']),
                           'w': T([], cmds=[tracer('w')], after=['y']), 'z': T([], cmds=[tracer('z', 0.3)])}
        rc, out, _ = self.run_main('--jobs', '2')
        self.assertEqual(rc, 2, out)
        ran = sorted(self.spans())
        self.assertEqual(ran, ['x', 'z'])                           # z is independent and finished; y and w never ran
        st = refresh.load()
        self.assertIn('z', st)
        self.assertNotIn('x', st)
        self.assertNotIn('y', st)
        self.assertIn('not run', out)

    def test_single_job_stops_at_the_first_failure(self):
        refresh.TARGETS = {'x': T([], cmds=[tracer('x', fail=True)]), 'z': T([], cmds=[tracer('z')])}
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 2)
        self.assertEqual(sorted(self.spans()), ['x'])

    def test_dependencies_are_respected_with_jobs(self):
        refresh.TARGETS = {'a': T([], cmds=[tracer('a', 0.2)]), 'b': T([], cmds=[tracer('b', 0.2)], after=['a']),
                           'c': T([], cmds=[tracer('c', 0.2)], after=['a'])}
        rc, out, _ = self.run_main('--jobs', '3')
        s = self.spans()
        self.assertEqual(rc, 0, out)
        self.assertLessEqual(s['a'][1], min(s['b'][0], s['c'][0]) + 1e-3)


class TestFingerprintTokens(Base):
    def fp(self, **d):
        os.makedirs(refresh.WORK, exist_ok=True)
        with open(refresh.FINGERPRINT, 'w') as f:
            json.dump(dict(digests=d), f)
        if hasattr(refresh, 'FP_CACHE'):
            refresh.FP_CACHE.clear()

    def test_token_input_follows_only_its_own_digest(self):
        self.fp(geometry='g1', appearance='a1')
        refresh.TARGETS = {'gate': T(['@geometry']), 'film': T(['@geometry', '@appearance'])}
        self.run_main('--accept', 'all')
        self.fp(geometry='g1', appearance='a2')                     # colour only
        self.assertEqual(sorted(refresh.stale(refresh.load())), ['film'])
        self.fp(geometry='g2', appearance='a2')
        self.assertEqual(sorted(refresh.stale(refresh.load())), ['film', 'gate'])

    def test_stale_fingerprint_is_resolved_live_for_check(self):
        """cad.txt moves the fingerprint target's input; the live extractor says only appearance changed -> the gate stays current."""
        self.put('cad.txt', 'v1')
        script = ("import json,sys; v=open('cad.txt').read(); json.dump(dict(digests=dict(geometry='G', appearance=v)), open(sys.argv[1],'w'))")
        refresh.FP_CMD = lambda out: cmd(script) + [out]
        refresh.TARGETS = {'fingerprint': T(['cad.txt'], cmds=[refresh.FP_CMD(refresh.FINGERPRINT)], outs=['work/fingerprint.json']),
                           'gate': T(['@geometry'], after=['fingerprint'], soft=['fingerprint']),
                           'film': T(['@geometry', '@appearance'], after=['fingerprint'], soft=['fingerprint'])}
        self.run_main()                                              # builds all; fingerprint first
        self.assertEqual(refresh.stale(refresh.load()), {})
        self.put('cad.txt', 'v2')
        if hasattr(refresh, 'FP_CACHE'):
            refresh.FP_CACHE.clear()
        s = refresh.stale(refresh.load())
        self.assertEqual(sorted(s), ['film', 'fingerprint'])
        rc, out, _ = self.run_main()                                 # real run: fingerprint, then film only
        self.assertEqual(rc, 0, out)
        self.assertEqual(refresh.stale(refresh.load()), {})


class TestT125b(Base):
    """T-125b: fixes for the T-131b audit findings C1, C2, M1-M7 and the minors."""

    def crash(self):
        return cmd("raise SystemExit(1)")

    # ---- C1
    def test_c1_exit_one_is_accepted_only_for_the_named_command(self):
        refresh.TARGETS = {'t': T([], cmds=[self.crash(), cmd('pass')], ok_codes={0: (0, 1)})}
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 0, out)
        self.assertIn('t', refresh.load())

    def test_c1_a_crash_in_a_later_command_is_not_stamped(self):
        refresh.TARGETS = {'t': T([], cmds=[cmd('pass'), self.crash()], ok_codes={0: (0, 1)})}
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 2, out)
        self.assertNotIn('t', refresh.load())

    def test_c1_real_targets_accept_exit_one_only_from_the_reporting_command(self):
        T_ = self.saved['TARGETS']
        self.assertEqual(T_['proofs']['ok_codes'], {0: (0, 1)})
        self.assertIn('run_all', T_['proofs']['cmds'][0][2])
        self.assertEqual(T_['viewer_data']['ok_codes'], {1: (0, 1)})
        self.assertIn('merge_check', T_['viewer_data']['cmds'][1][2])

    # ---- C2
    def test_c2_input_edited_during_the_run_is_not_stamped(self):
        self.put('in.txt', 'v1')
        refresh.TARGETS = {'t': T(['in.txt'], cmds=[cmd("open('in.txt','w').write('v2')")]),
                           'd': T([], cmds=[tracer('d')], after=['t'])}
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 2, out)
        self.assertIn('inputs changed during the run: stale', out)
        self.assertNotIn('t', refresh.load())
        self.assertEqual(self.trace(), [])                          # the dependent did not treat t as fresh
        self.assertIn('t', refresh.stale(refresh.load()))

    def test_c2_the_stamp_is_the_hash_of_the_inputs_the_run_saw(self):
        self.put('in.txt', 'v1')
        refresh.TARGETS = {'t': T(['in.txt'])}
        self.run_main()
        self.assertEqual(refresh.stale(refresh.load()), {})
        self.put('in.txt', 'v2')
        self.assertIn('t', refresh.stale(refresh.load()))

    def test_c2_own_outputs_are_not_inputs(self):
        refresh.TARGETS = {'t': T(['o/*.txt'], cmds=[writer('o/a.txt', 'x')], outs=['o/*.txt'])}
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 0, out)
        self.assertEqual(refresh.stale(refresh.load()), {})
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 0, out)

    def test_c2_an_input_the_target_rewrites_itself_settles(self):
        self.put('app.txt', 'v1')
        refresh.TARGETS = {'t': T(['app.txt'], cmds=[writer('app.txt', 'tagged')], rewrites=['app.txt'])}
        rc, out, _ = self.run_main()
        self.assertEqual(rc, 0, out)
        self.assertEqual(refresh.stale(refresh.load()), {})
        self.put('app.txt', 'hand edit')
        self.assertIn('t', refresh.stale(refresh.load()))

    # ---- M1
    def test_m1_every_target_whose_scripts_mention_app_html_holds_the_lock(self):
        real = self.saved['ROOT']
        for n, t in self.saved['TARGETS'].items():
            for c in t.get('cmds', []):
                for a in c:
                    if isinstance(a, str) and a.endswith('.py') and os.path.isfile(os.path.join(real, a)):
                        with open(os.path.join(real, a), encoding='utf-8') as f:
                            if 'app.html' in f.read():
                                self.assertIn('app_html', t.get('locks', []), '%s runs %s' % (n, a))
        self.assertIn('app_html', self.saved['TARGETS']['replays'].get('locks', []))

    def test_t125c_bom_target_declares_what_sync_bom_a_reads_and_feeds_explorer(self):
        T_ = self.saved['TARGETS']
        ins = ' '.join(T_['bom']['inputs'])
        for need in ('BOM-A.csv', 'ORDER-1.csv', 'bom_a.py', 'sync_bom_a.py'):
            self.assertIn(need, ins)
        self.assertIn('bom', T_['explorer']['after'])
        self.assertIn('bom', self.saved['GROUPS']['quick'])

    # ---- M2
    def test_m2_film_is_manual_and_never_run_by_default_force_or_only(self):
        T_ = self.saved['TARGETS']
        self.assertTrue(T_['film'].get('manual'))
        self.assertNotIn('film', self.saved['GROUPS']['full'])
        refresh.TARGETS = {'f': T([], manual=True, cmds=[tracer('f')])}
        for argv in ((), ('--force',), ('--only', 'f')):
            rc, out, _ = self.run_main(*argv)
            self.assertEqual(self.trace(), [], argv)
        self.assertIn('SKIP', out)
        self.run_main('--accept', 'f')
        self.assertIn('f', refresh.load())

    def test_m2_docs_say_what_force_does_with_manual_targets(self):
        self.assertIn('film', refresh.__doc__)
        self.assertIn('manual', refresh.__doc__.lower())
        self.assertIn('NON-MANUAL', refresh.__doc__)

    # ---- M3 / M4
    def test_m3_film_guide_and_bibliography_declare_what_their_generators_read(self):
        T_ = self.saved['TARGETS']
        for f in ('redesign/qp/A/params-A.json', 'redesign/qp/A/sitl/cad_mass.json', 'redesign/qp/A/cad/out/wire_inventory.json',
                  'redesign/qp/A/mechanism/out/linkage_kinematics.csv', 'redesign/qp/A/mechanism/out/T101_results.json',
                  'redesign/qp/A/structures/fea_arm.py', 'redesign/qp/A/cad/secure_a.py'):
            self.assertIn(f, T_['film']['inputs'], f)
        self.assertTrue(any('T097_data' in i for i in T_['film']['inputs']))
        for f in ('redesign/qp/A/BOM-A.csv', 'redesign/qp/A/drawings/out/links.json'):
            self.assertIn(f, T_['build_guide']['inputs'], f)

    def test_m4_raw_target_hashes_comments(self):
        self.put('f.py', "x = 1\n")
        refresh.TARGETS = {'raw': T(['f.py'], raw=True), 'norm': T(['f.py'])}
        r0, n0 = refresh.digest('raw'), refresh.digest('norm')
        self.put('f.py', "x = 1  # https://vendor/datasheet\n")
        self.assertNotEqual(r0, refresh.digest('raw'))
        self.assertEqual(n0, refresh.digest('norm'))

    def test_m4_bibliography_is_raw_and_declares_its_other_inputs(self):
        b = self.saved['TARGETS']['bibliography']
        self.assertTrue(b.get('raw'))
        ins = ' '.join(b['inputs'])
        for w in ('claims', 'params', 'redesign/site/*.py', 'docs/'):
            self.assertIn(w, ins)

    # ---- M5
    def _portable_cmds(self):
        return [[refresh.PY, '-I', 'x.py'], [refresh.BLENDER, '-b'], ['p', os.path.join(refresh.ROOT, 'r', 's')],
                ['p', refresh.WORK.replace('\\', '/') + '/glb']]

    def test_m5_digest_has_no_machine_paths(self):
        self.put('a.txt', '1')
        refresh.TARGETS = {'t': T(['a.txt'], cmds=self._portable_cmds())}
        d0 = refresh.digest('t')
        other = tempfile.mkdtemp(prefix='refresh_toy2_')
        self.addCleanup(shutil.rmtree, other, True)
        os.makedirs(os.path.join(other, 'tools'))
        shutil.copy(os.path.join(self.tmp, 'a.txt'), other)
        old = (refresh.PY, refresh.BLENDER, refresh.ROOT, refresh.WORK)
        self.addCleanup(lambda: [setattr(refresh, k, v) for k, v in zip(('PY', 'BLENDER', 'ROOT', 'WORK'), old)])
        refresh.PY, refresh.BLENDER, refresh.ROOT, refresh.WORK = '/elsewhere/python', '/elsewhere/blender', other, os.path.join(other, 'work')
        refresh.TARGETS = {'t': T(['a.txt'], cmds=self._portable_cmds())}
        refresh.FILES_CACHE.clear()
        self.assertEqual(d0, refresh.digest('t'))

    def test_m5_stamps_from_the_old_digest_still_count_as_current(self):
        self.put('a.txt', '1')
        refresh.TARGETS = {'t': T(['a.txt'], cmds=[[refresh.PY, '-I', 'x.py']])}
        legacy = refresh.digest('t', legacy=True)
        self.assertNotEqual(legacy, refresh.digest('t'))
        refresh.save({'t': dict(hash=legacy, at='old')})
        self.assertEqual(refresh.stale(refresh.load()), {})
        self.put('a.txt', '2')
        self.assertIn('t', refresh.stale(refresh.load()))

    # ---- M6
    def test_m6_stale_manual_upstream_does_not_block_a_target_with_its_own_change(self):
        self.put('s.txt', '1')
        self.put('e.txt', '1')
        refresh.TARGETS = {'sims': T(['s.txt'], manual=True), 'replays': T([], cmds=[tracer('replays')], after=['sims']),
                           'explorer': T(['e.txt'], cmds=[tracer('explorer')], after=['replays'])}
        self.run_main('--accept', 'all')
        self.run_main('--accept', 'sims')
        self.put('s.txt', '2')
        self.put('e.txt', '2')
        rc, out, _ = self.run_main()
        self.assertEqual([t[0] for t in self.trace()], ['explorer'], out)   # replays only waits for sims; explorer has its own change
        self.assertIn('sims', out)
        self.assertIn('inputs changed', out)                                # the message says what is stale and why
        self.assertNotEqual(rc, 0)

    def test_m6_manual_blocker_message_names_target_and_reason(self):
        self.put('s.txt', '1')
        refresh.TARGETS = {'sims': T(['s.txt'], manual=True), 'r': T([], cmds=[tracer('r')], after=['sims'])}
        self.run_main('--accept', 'all')
        self.run_main('--accept', 'sims')
        self.put('s.txt', '2')
        rc, out, _ = self.run_main()
        self.assertEqual(self.trace(), [])
        self.assertIn('manual target sims', out)
        self.assertIn('inputs changed', out)

    # ---- M7
    def test_m7_failed_write_leaves_the_old_stamps_intact(self):
        refresh.save({'a': dict(hash='1')})
        with mock.patch.object(refresh.os, 'replace', side_effect=OSError(22, 'sharing')), mock.patch.object(refresh.time, 'sleep'):
            with self.assertRaises(OSError):
                refresh.save({'a': dict(hash='2'), 'b': dict(hash='3')})
        self.assertEqual(refresh.load(), {'a': dict(hash='1')})
        self.assertEqual([f for f in os.listdir(os.path.dirname(refresh.STAMPS)) if f.endswith('.tmp')], [])

    def test_m7_write_error_is_retried_then_succeeds(self):
        real = os.replace
        calls = []

        def flaky(a, b):
            calls.append(1)
            if len(calls) < 3:
                raise OSError(22, 'sharing')
            return real(a, b)
        with mock.patch.object(refresh.os, 'replace', side_effect=flaky), mock.patch.object(refresh.time, 'sleep'):
            refresh.save({'a': dict(hash='9')})
        self.assertEqual(refresh.load(), {'a': dict(hash='9')})

    def test_m7_empty_or_corrupt_stamps_file_is_a_clear_error(self):
        for body in ('', '{"a": '):
            with open(refresh.STAMPS, 'w') as f:
                f.write(body)
            rc, out, err = self.run_main('--check')
            self.assertNotEqual(rc, 0)
            self.assertIn('refresh_stamps.json', out + err)
            self.assertNotIn('Traceback', out + err)

    def test_m7_a_failing_save_in_a_worker_is_reported_as_a_failure(self):
        refresh.TARGETS = {'t': T([])}
        with mock.patch.object(refresh, 'save', side_effect=OSError(22, 'sharing')):
            rc, out, _ = self.run_main()
        self.assertEqual(rc, 2, out)
        self.assertIn('FAIL', out)

    # ---- minors
    def test_m1_minor_docstring_command_is_the_working_one(self):
        self.assertIn('unittest discover -s tools -p test_refresh.py', __doc__)

    def test_m2_minor_git_failure_is_an_error_not_an_empty_file_list(self):
        os.makedirs(os.path.join(self.tmp, '.git'))
        bad = mock.Mock(returncode=128, stdout='', stderr='fatal: detected dubious ownership')
        with mock.patch.object(refresh.subprocess, 'run', return_value=bad):
            with self.assertRaises(RuntimeError):
                refresh._all_files()


if __name__ == '__main__':
    unittest.main()
