import sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_supplement as S, final_t353 as F
class T(unittest.TestCase):
    def ns(self): d = {"__name__": "x", "__file__": S.P}; exec(compile(S.source("FN7"), S.P, "exec"), d); return d
    def test_base_round_is_the_argument(self):
        n = ["FN7_a", "FN7_leg0", "T430v_leg0", "T430h_x", "FN6_a"]
        self.assertEqual(self.ns()["pick"](n, ["T430h_"], "T430v_"), ["FN7_a", "T430v_leg0", "T430h_x"])
        self.assertEqual(F.pick(n, ["T430h_"], "T430v_"), ["T430v_leg0", "T430h_x", "FN6_a"])      # why the wrapper exists: the FN7 flights are lost
    def test_a_swap_never_drops_a_flight_without_its_replacement(self): self.assertEqual(self.ns()["pick"](["FN7_leg0", "FN7_leg1", "T430v_leg0"], [], "T430v_"), ["FN7_leg1", "T430v_leg0"])
    def test_only_the_named_lines_differ(self):
        a = open(S.P, encoding="utf-8").read().split("\n"); b = S.source("FN7").split("\n"); self.assertEqual(len(set(a) - set(b)), 3); self.assertEqual(len(set(b) - set(a)), 5)      # pick() two lines, the header text; three lines around rules_changed
    def test_fingerprints(self):
        now = "results_t353.py:aaaa final_t353.py:bbbb hover_t353.py:89af2daf"; old = "judge " + " ".join(sorted(S.AT_START)) + "\n"; new = "judge " + now + "\n"
        self.assertEqual(S.changed(old + new, now), ""); self.assertNotEqual(S.changed(old, now), ""); self.assertNotEqual(S.changed("", now), ""); self.assertNotEqual(S.changed(old + new + "judge x:1 y:2 z:3\n", now), "")
    def test_the_signed_copies_are_those_of_the_round(self):
        import hashlib
        for f in ("results_t353.py", "final_t353.py"): self.assertIn("%s:%s" % (f, hashlib.md5(open(os.path.join(S.H, "before432_" + f), "rb").read()).hexdigest()[:8]), S.AT_START)
unittest.main()
