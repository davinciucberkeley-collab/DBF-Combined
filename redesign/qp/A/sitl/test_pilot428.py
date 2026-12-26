"""Test of the gentle stick high up (T-428b: lean_cap in run_fwd_t428b.py). usage: python -B -I test_pilot428.py [file]"""
import math, os, sys, unittest
F = sys.argv.pop(1) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_fwd_t428b.py")
s = open(F, encoding="utf-8").read(); a = s.index("def lean_cap("); b = s.index("def pilot_lands("); G = {"math": math}; exec(s[a:b], G); lean_cap = G["lean_cap"]
class T(unittest.TestCase):
    def test_without_the_rule_nothing_changes(self): self.assertEqual(lean_cap(60, 20.0, None), 20.0)
    def test_high_up_half_the_lean(self): self.assertEqual(lean_cap(60, 20.0, 10.0), 10.0); self.assertEqual(lean_cap(10.1, 20.0, 10.0), 10.0)
    def test_low_the_old_limit(self): self.assertEqual(lean_cap(5, 20.0, 10.0), 20.0)
    def test_no_step_between(self): self.assertAlmostEqual(lean_cap(7.5, 20.0, 10.0), 15.0)
    def test_fence_flag_for_both_wordings(self):
        i = s.index("QUIET = "); line = s[i:s.index("\n", i)]
        import re
        for t, want in (("local quiet = auto or armed and m == LQLAND", True), ("local quiet = lost or auto or armed and m == LQLAND", True), ("local quiet = auto", False)): g = {"re": re, "_t": t}; exec(line.strip(), g); self.assertEqual(bool(g["QUIET"]), want)
unittest.main(argv=["x"])
