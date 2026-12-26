"""A wire whose two ends are on the same part (the pack's own balance lead): allowed only between two different terminations.

Run (repo root):  python -I redesign/interfaces/test_same_part_wire.py      (exit 1 on any failure)

Graph rule (merge_check.py): part_a == part_b is an error, except on a wire that names two different drawn bodies in term_a and term_b.
CAD rule (fusion/check.py same_part_ends): the drawn wire must start on the term_a body and stop on the term_b body, and on no other
way round, so a wire folded back onto the termination it left still fails whatever names it carries.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REDESIGN = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REDESIGN, 'team', 'A4'))
sys.path.insert(0, os.path.join(REDESIGN, 'fusion'))
import contextlib            # noqa: E402
import io                    # noqa: E402

import test_merge_check_d46 as t46   # noqa: E402  (small in-memory graphs: part, edge, graph)
import check                 # noqa: E402
import fusionkit as fk       # noqa: E402

SELF = 'edge connects a part to itself'
PACK = [t46.part('PWR-1', 'power', elec='source')]


def schema_errors(via='CT-SOLDER-DC', **kw):
    g = t46.graph(PACK, [t46.edge('E-HRN-14', 'PWR-1', 'PWR-1', via, 'harness' if via != 'CT-EPOXY' else 'power', **kw)])
    return [i[3] for i in g.issues if i[0] == 'ERROR' and i[2] == 'E-HRN-14']


class Graph(unittest.TestCase):
    def test_wire_between_two_terminations_of_one_part_is_accepted(self):
        self.assertEqual(schema_errors(term_a='pack cells', term_b='JST-XH plug'), [])

    def test_wire_without_termination_names_fails(self):
        self.assertTrue(any(SELF in m for m in schema_errors()))

    def test_wire_with_one_termination_name_fails(self):
        self.assertTrue(any(SELF in m for m in schema_errors(term_a='pack cells')))

    def test_wire_back_to_the_same_termination_fails(self):
        self.assertTrue(any(SELF in m for m in schema_errors(term_a='JST-XH plug', term_b=' jst-xh PLUG ')))

    def test_bond_of_a_part_to_itself_fails_even_with_names(self):
        self.assertTrue(any(SELF in m for m in schema_errors(via='CT-EPOXY', term_a='left face', term_b='right face')))

    def test_radio_link_of_a_part_to_itself_fails(self):
        self.assertTrue(any(SELF in m for m in schema_errors(via='CT-ELRS-RF', term_a='antenna 1', term_b='antenna 2')))

    def test_termination_name_that_is_not_text_fails(self):
        self.assertTrue(any(SELF in m for m in schema_errors(term_a=7, term_b=8)))

    def test_stowed_flag_does_not_excuse_the_ends_of_such_a_wire(self):
        self.assertTrue(any('stowed' in m for m in schema_errors(term_a='pack cells', term_b='JST-XH plug', stowed=True)))

    def test_own_lead_does_not_connect_the_part_to_anything(self):
        g = t46.graph(PACK, [t46.edge('E-HRN-14', 'PWR-1', 'PWR-1', 'CT-SOLDER-DC', 'harness', term_a='pack cells', term_b='JST-XH plug')])
        alone = t46.graph(PACK, [])
        said = [[i[3] for i in x.issues if i[2] == 'PWR-1' and i[1] == 'unconnected'] for x in (g, alone)]
        self.assertTrue(said[1]); self.assertEqual(said[0], said[1])


class Cad(unittest.TestCase):
    """Pack: cells 40 x 100 x 40 mm, plug 6 x 15 x 7 mm on top of the cells (the real layout in small numbers)."""

    def setUp(self):
        ctx = fk.Context(fk.Backend(), parts={'PWR-1': {'name': 'pack', 'mass_g': 1.0}})
        ctx.sub = 'power'
        self.pack = p = ctx.part('PWR-1')
        p.box((0.0, -0.05, 0.0), (0.04, 0.05, 0.04), name='pack cells (shrink-wrapped pouch)')
        p.box((0.017, 0.0, 0.04), (0.023, 0.015, 0.047), name='JST-XH 5-pin plug (EST height)')
        p.box((0.0191, 0.0491, 0.0191), (0.0209, 0.0509, 0.0209), name='solder joint / crimp at the wire end (EST)')

    def ends(self, *pts, a='pack cells', b='JST-XH 5-pin plug'):
        return check.same_part_ends(self.pack, fk.Wire('E-HRN-14', list(pts), 0.0012), a, b)

    CELL, PLUG = (0.02, 0.0499, 0.02), (0.02, 0.015, 0.0412)
    OVER = [(0.02, 0.052, 0.02), (0.02, 0.052, 0.0412)]

    def test_lead_from_the_cells_to_the_plug_passes(self):
        self.assertIsNone(self.ends(self.CELL, *self.OVER, self.PLUG))

    def test_lead_folded_back_to_the_cells_fails(self):
        self.assertIn('last end', self.ends(self.CELL, *self.OVER, (0.02, 0.0499, 0.025)))

    def test_lead_that_leaves_the_plug_and_returns_to_it_fails(self):
        self.assertIn('first end', self.ends(self.PLUG, *self.OVER[::-1], (0.02, 0.015, 0.044)))

    def test_lead_drawn_backwards_fails(self):
        self.assertIsNotNone(self.ends(self.PLUG, *self.OVER[::-1], self.CELL))

    def test_lead_that_stops_in_the_air_fails(self):
        self.assertIn('last end', self.ends(self.CELL, *self.OVER, (0.02, 0.030, 0.0412)))

    def test_end_far_from_every_body_is_named_by_its_distance(self):
        self.assertIn('last end is 5.0 mm off', self.ends(self.CELL, *self.OVER, (0.02, 0.0075, 0.052)))

    def test_end_within_reach_of_the_plug_but_nearer_to_the_cells_fails(self):
        self.assertIn('last end lies on the other termination', self.ends(self.CELL, *self.OVER, (0.02, 0.0155, 0.0402)))

    def test_drawn_strand_folded_back_fails_though_the_centre_line_is_right(self):
        good = [self.CELL, *self.OVER, self.PLUG]; w = fk.Wire('E-HRN-14', good, 0.0012)
        w.strands = [(good, 0.0012), ([self.CELL, *self.OVER, (0.02, 0.0499, 0.025)], 0.0012)]
        self.assertIn('last end', check.same_part_ends(self.pack, w, 'pack cells', 'JST-XH 5-pin plug') or '')

    def test_folded_centre_line_beside_a_good_strand_fails(self):
        good = [self.CELL, *self.OVER, self.PLUG]; w = fk.Wire('E-HRN-14', [self.CELL, *self.OVER, (0.02, 0.0499, 0.025)], 0.0012)
        w.strands = [(good, 0.0012)]
        self.assertIn('last end', check.same_part_ends(self.pack, w, 'pack cells', 'JST-XH 5-pin plug') or '')

    def test_name_that_several_bodies_have_fails(self):
        self.pack.box((0.017, 0.05, 0.02), (0.023, 0.051, 0.03), name='JST-XH 5-pin plug cap label')
        self.assertIn('2 bodies', self.ends(self.CELL, *self.OVER, (0.02, 0.0512, 0.025)) or '')

    def test_name_that_no_body_has_fails(self):
        self.assertIn('no body', self.ends(self.CELL, *self.OVER, self.PLUG, b='XT90'))

    def test_two_names_for_the_same_body_fail(self):
        self.assertIn('same body', self.ends(self.CELL, *self.OVER, self.CELL, a='pack cells', b='pack cells (shrink'))

    def test_the_solder_blob_at_the_wire_end_is_not_a_termination(self):
        self.assertIn('no body', self.ends(self.CELL, *self.OVER, self.PLUG, a='solder joint'))


class RunChecks(unittest.TestCase):
    """The CAD rule is applied by check.run_checks to a whole model, not only by the helper."""

    def run_model(self, fold):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for sub in ('power', 'harness'):
                os.makedirs(os.path.join(d, sub, 'fusion'))
            pts = [Cad.CELL, *Cad.OVER, (0.02, 0.0499, 0.025) if fold else Cad.PLUG]
            for sub, parts, edges, ack, src in (
                    ('power', [dict(PACK[0], status='MODELLED', cg_xyz_m=[0.02, 0.0, 0.02])], [], ['E-HRN-14'],
                     "def build(ctx):\n p = ctx.part('PWR-1')\n p.box((0.0, -0.05, 0.0), (0.04, 0.05, 0.04), name='pack cells')\n"
                     " p.box((0.017, 0.0, 0.04), (0.023, 0.015, 0.047), name='JST-XH plug')\n"),
                    ('harness', [], [{k: v for k, v in t46.edge('E-HRN-14', 'PWR-1', 'PWR-1', 'CT-SOLDER-DC', 'harness',
                                                                term_a='pack cells', term_b='JST-XH plug').items() if k[0] != '_'}], [],
                     "def build(ctx):\n ctx.wire('E-HRN-14', %r, dia=0.0012)\n" % pts)):
                with open(os.path.join(d, sub, 'interfaces.json'), 'w', encoding='utf-8') as f:
                    json.dump({'schema': 'dbf-interfaces/1', 'subsystem': sub, 'parts': parts, 'edges': edges, 'acknowledges': ack,
                               'connection_types': [t46.CTS[2]] if edges else []}, f)
                with open(os.path.join(d, sub, 'fusion', 'mod.py'), 'w', encoding='utf-8') as f:
                    f.write(src)
            with open(os.path.join(d, 'modules.txt'), 'w', encoding='utf-8') as f:
                f.write('power/fusion/mod.py\nharness/fusion/mod.py\n')
            with contextlib.redirect_stdout(io.StringIO()):
                ctx, results, issues = check.run_checks(d, os.path.join(d, 'modules.txt'))
        self.assertTrue(all(r[2] for r in results), results)
        return [i for i in issues if i[0] == 'ERROR' and i[2] == 'E-HRN-14']

    def test_model_with_a_good_lead_has_no_error_on_it(self):
        self.assertEqual(self.run_model(False), [])

    def test_model_with_a_folded_lead_fails(self):
        e = self.run_model(True)
        self.assertEqual([i[1] for i in e], ['touch'], e)


if __name__ == '__main__':
    unittest.main()
