"""tests of hover_t353.py; expected values read by hand from the plant log of FIN_h60 / FIN_belly5 with numpy, or from the run's own summary"""
import json, os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hover_t353 as H
def raw(tag): a = np.genfromtxt(os.path.join(H.RUNS, tag, "case.csv"), delimiter=",", names=True); return a[a["t"] >= 0]
class T(unittest.TestCase):
    def test_lean_and_output_are_the_largest_in_the_hold(self):
        for tag in ("FIN_h60", "FIN_belly5"):
            a = raw(tag); o = H.one(tag); self.assertAlmostEqual(o["lean"], a["lean"].max(), places=2); self.assertAlmostEqual(o["peak"], max(a["u%d" % k].max() for k in (1, 2, 3, 4)), places=3)
    def test_wind_of_7_uses_the_45_deg_line(self): self.assertEqual(H.limits(dict(wind=7.0, gust=0.0))["hover lean"], 45.0); self.assertEqual(H.limits(dict(wind=4.0, gust=0.0))["hover lean"], 40.0); self.assertEqual(H.limits(dict(wind=4.0, gust=4.0))["hover lean"], 45.0)
    def test_missing_number_fails(self): self.assertTrue(H.bad(float("nan"), 40.0)); self.assertTrue(H.bad(40.1, 40.0)); self.assertFalse(H.bad(39.9, 40.0))
    def test_longest_stretch(self): self.assertAlmostEqual(H.longest(np.array([0, 1, 1, 0, 1, 1, 1], bool), 0.05), 0.15)
if __name__ == "__main__": unittest.main()
