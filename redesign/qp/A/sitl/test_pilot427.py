"""Tests of the two hand-landing rules of T-427 (edge_error, WaitRule in run_fwd_t427.py). usage: python -B -I test_pilot427.py [file]"""
import math, os, re, sys, unittest
F = sys.argv.pop(1) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_fwd_t427.py")
s = open(F, encoding="utf-8").read(); a = s.index("def edge_error("); b = s.index("def pilot_lands("); G = {"math": math}; exec(s[a:b], G); edge_error, WaitRule = G["edge_error"], G["WaitRule"]
ax = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))
class T(unittest.TestCase):
    def test_flat_side_into_the_wind_turns_a_quarter(self): self.assertAlmostEqual(abs(edge_error(ax(0), 0)), 90, 6)
    def test_nearer_wing_tip(self): self.assertAlmostEqual(edge_error(ax(330), 0), -60, 6); self.assertAlmostEqual(edge_error(ax(30), 0), 60, 6)
    def test_already_edge_on(self): self.assertAlmostEqual(edge_error(ax(270), 180), 0, 6); self.assertAlmostEqual(edge_error(ax(90), 180), 0, 6)
    def test_error_beside_the_wind(self): self.assertAlmostEqual(edge_error(ax(90), 0, 10), 10, 6)
    def drive(self, drift, sink=0.3, n=900, alt=1.6):
        w = WaitRule(); h = [alt]; dt = 0.1
        for i in range(n):
            c = w.climb(i * dt, h[-1], drift(i * dt), sink); h.append(h[-1] + c * dt)
            if h[-1] <= 0.3: return w, h, i * dt
        return w, h, None
    def test_calm_goes_straight_down_after_one_second(self): w, h, t = self.drive(lambda t: 0.1); self.assertEqual(w.backs, 0); self.assertFalse(w.forced); self.assertLess(t, 6.0)
    def test_waits_while_it_drifts(self): w, h, t = self.drive(lambda t: 0.6 if t < 20 else 0.1); self.assertGreater(t, 21); self.assertGreater(min(h[:200]), 1.1); self.assertFalse(w.forced)
    def test_climbs_back_when_the_drift_grows(self): w, h, t = self.drive(lambda t: 0.7 if 3 < t < 8 else 0.1); self.assertEqual(w.backs, 1); self.assertGreater(t, 9); self.assertGreater(max(h[40:80]), 1.0)
    def test_lands_anyway_after_forty_seconds(self): w, h, t = self.drive(lambda t: 0.8); self.assertTrue(w.forced); self.assertLess(t, 46); self.assertGreater(t, 40)
    def test_no_climb_in_the_last_ten_centimetres(self): w = WaitRule(); w.climb(0, 1.2, 0.1, 0.3); w.go = True; self.assertEqual(w.climb(2, 0.38, 0.9, 0.3), -0.3)
unittest.main(argv=["x"])
