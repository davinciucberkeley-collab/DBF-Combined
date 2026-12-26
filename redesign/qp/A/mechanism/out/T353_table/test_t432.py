"""T-432 (review T-429, M1 and M4): R32 height lost over the whole 6 s, whatever the mode; R33 a flight that takes off again after its landing"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import results_t353 as X, final_t353 as F
K, A = "height lost after the switch to cruise", "flies again after the landing"
def val(o, k): return [v for _, n, v in o["values"] if n == k]
def kinds(o): return [f[1] for f in o["fails"]]
class R32(unittest.TestCase):
    def setUp(self): F.set_card(open(os.path.join(X.H, "..", "T336_sims", "sitl_FN7.log"), encoding="utf-8").read())
    def tearDown(self): F.set_card("")
    def test_the_six_seconds_do_not_end_at_the_first_hover_mode(self):      # raw logs read in T-429: 11.0 to 16.7 m
        for t, h in (("FN7_sn30_high", 16.65), ("FN7_sn25_low_w", 11.01)): self.assertAlmostEqual(val(X.one(t), K)[0], h, delta=0.05); self.assertIn(K, kinds(X.one(t)))
    def test_it_counts_after_the_answer_of_the_script_too(self):
        g, o = F.judge("FN7_sn30_high"); self.assertEqual(g, F.SENSOR); self.assertEqual(len(val(o, K)), 1); self.assertGreater(val(o, K)[0], 16); self.assertIn(K, kinds(o))
    def test_a_normal_flight_reads_the_same(self): self.assertLess(val(X.one("FN7_mid"), K)[0], 10)
class R33(unittest.TestCase):
    def test_a_second_take_off_is_a_miss_and_its_distance_counts(self):      # T-429 M1: 1,114 m, still in the air at the end of the log; the table said 173.5 m and "landed"
        o = X.one("FN7_c_gpsc_turn_a20"); self.assertIn(A, kinds(o)); self.assertGreater(o["far"], 1100)
        self.assertGreater(max(v for _, n, v in o["values"] if n.startswith("farthest point")), 1100)
    def test_a_bounce_is_not_a_second_flight(self):
        for t in ("FN7_mid", "FN7_wrong0_s4"): self.assertNotIn(A, kinds(X.one(t))); self.assertEqual(len(val(X.one(t), A)), 1)
unittest.main()
