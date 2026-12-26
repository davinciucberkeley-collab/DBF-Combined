"""T-407: the wing just before the switch to cruise, the fence line back as it stood at the start of the round, the old lift line as its own row, and the list of changed verdicts."""
import math, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import results_t353 as X, final_t353 as F
SITL = os.path.join(X.H, "..", "..", "..", "sitl")
def values(tag): return {v[1]: v[2] for v in X.one(tag)["values"]}
def fails(tag): return [f[1] for f in X.one(tag)["fails"]]
ANGLE, OLD = "angle of attack in forward flight", "lift coefficient at the switch to cruise"
class Wing(unittest.TestCase):
    def test_the_limit_is_the_angle_where_the_simulated_wing_gives_its_most_lift(self):
        sys.path.insert(0, SITL); import a_aero as A
        def lift(d):
            a = math.radians(d); V = 16.0; f = A.airframe(V * math.cos(a), 0, V * math.sin(a), 0, 0, 0, 0, 0)[0]; return f[0] * math.sin(a) - f[2] * math.cos(a)
        peak = max(range(0, 3000), key=lambda k: lift(k / 100)) / 100
        self.assertAlmostEqual(X.LIM[ANGLE][0], peak, delta=0.1)
    def test_a_weak_entry_that_stalls_the_wing_before_the_switch_is_caught(self): self.assertGreater(values("T366_r1.16_calm")[ANGLE], 20); self.assertIn(ANGLE, fails("T366_r1.16_calm"))
    def test_past_the_peak_after_the_switch_is_a_miss(self):
        for t in ("T394_en52_m15", "FN6_cg30.35_high"): self.assertIn(ANGLE, fails(t), t)
class OldLiftLine(unittest.TestCase):
    def test_it_keeps_its_own_row_and_does_not_count(self):
        self.assertEqual(X.LIM[OLD][0], 0.75); self.assertFalse(F.counting(OLD)); self.assertIn(OLD, F.LIFT)
        self.assertAlmostEqual(values("T397_turn_high_1.22")[OLD], 0.691, delta=0.002); self.assertGreater(values("FN6_lo_a340_s2")[OLD], 0.75); self.assertLess(values("FN6_mid")[OLD], 0.75)
class Fence(unittest.TestCase):
    CROSS = ("FN6_cg24.0_leg0", "FN6_cg24.0_leg340", "FN6_cg30.35_leg0", "FN6_cg30.35_leg340")
    def test_the_four_crossings_after_a_low_battery_stay_misses(self):
        for t in self.CROSS: self.assertIn("farthest point", fails(t), t); self.assertGreater(values(t)["farthest point"], 230)
        self.assertTrue(F.counting("farthest point"))
    def test_the_keep_clear_circle_is_judged_as_well(self): self.assertLess(values(self.CROSS[0])["farthest point after a failsafe"], 350)
class Finished(unittest.TestCase):
    """The plan file only lists flights that were started, so a stopped round has no missing flight. The round log has to say that it ran to its end on unchanged files"""
    def test_only_a_round_that_ran_to_its_end_on_unchanged_files_is_finished(self):
        self.assertTrue(F.finished("a exit 0 wall 3 s\nfn7 ALL DONE, files unchanged\n")); self.assertFalse(F.finished("a exit 0 wall 3 s\nfn6 STOPPED by hand\n")); self.assertFalse(F.finished("a exit 0 wall 3 s\n")); self.assertFalse(F.finished("fn6 ALL DONE, FILES CHANGED DURING THE ROUND\n"))
class Verdicts(unittest.TestCase):
    def test_the_rules_of_the_start_are_kept(self):
        import start_results_t353 as S; self.assertIn(OLD, S.LIM); self.assertNotIn(ANGLE, S.LIM); self.assertNotIn("farthest point after a failsafe", S.LIM)
    def test_a_changed_verdict_is_found(self):
        import rulediff_t353 as D
        a = dict(group="card", misses=["a"]); self.assertEqual(D.change(a, dict(group="card", misses=["a"])), ""); self.assertEqual(D.change(a, dict(group="card", misses=[])), "miss -> pass"); self.assertEqual(D.change(dict(group="card", misses=[]), a), "pass -> miss")
        self.assertEqual(D.change(dict(group="lighter aircraft", misses=None), a), "information -> miss"); self.assertEqual(D.change(a, dict(group="card", misses=["b"])), "miss for another reason")
if __name__ == "__main__": unittest.main()
