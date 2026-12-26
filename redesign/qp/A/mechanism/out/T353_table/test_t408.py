"""T-408: the rules the reviewer rejected, as they are now. One angle line from the stall speed to the hover, no exception for the elevon tests, the fence line until the circle down starts, what counts with a broken airspeed sensor, the card's limits read from the round log."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import results_t353 as X, final_t353 as F
ANGLE = "angle of attack in forward flight"
def values(tag): return {v[1]: v[2] for v in X.one(tag)["values"]}
def fails(tag): return [f[1] for f in X.one(tag)["fails"]]
def res(tag): return X.load(os.path.join(X.RUNS, tag))
def view(tag): o = X.one(tag); F.sensor_view(tag, res(tag), o); return o
class Angle(unittest.TestCase):
    """B2, M1: from the first time the airspeed reaches the stall speed after the FBWA command to the first hover mode"""
    def test_the_stall_at_the_weak_entry_is_seen(self):
        for t in ("FN6_lo_a0_s2", "FN6_lo_a20_s2", "FN6_lo_a340_s2", "FN6_lo"): self.assertTrue(20 < values(t)[ANGLE] < 24, t); self.assertIn(ANGLE, fails(t), t)
    def test_the_card_mark_passes(self):
        for t in ("FN6_mid", "FN6_hi_high"): self.assertLess(values(t)[ANGLE], 12.3); self.assertNotIn(ANGLE, fails(t), t)
    def test_late_in_the_flight_counts_too(self): self.assertAlmostEqual(values("FN6_RQ4s2")[ANGLE], 12.76, delta=0.02); self.assertIn(ANGLE, fails("FN6_RQ4s2")); self.assertAlmostEqual(values("FN6_cg30.35_high")[ANGLE], 12.51, delta=0.02)
    def test_the_way_back_to_the_hover_is_not_judged(self): self.assertLess(values("T407_trim_mid")[ANGLE], 12.3)
    def test_it_replaces_the_two_angle_lines_and_two_lift_rows(self):
        self.assertTrue(F.counting(ANGLE)); self.assertEqual(X.LIM[ANGLE][0], 12.3); self.assertEqual([k for k in X.LIM if k.startswith("angle of attack")], [ANGLE]); self.assertEqual([k for k in X.LIM if k.startswith("lift coefficient")], ["lift coefficient at the switch to cruise"])
class ElevonTests(unittest.TestCase):
    """B1: 1.21 is the line of a 30 deg turn, and these flights ask for 30 deg"""
    def test_they_are_held_to_the_turn_line(self):
        for t in ("FN6_RQ4", "FN6_RQ4s2"): self.assertIn("stall margin in the turns, median", fails(t), t)
        self.assertFalse([k for k in X.LIM if "elevon test" in k])
class Fence(unittest.TestCase):
    """B3: the 215 m line ends when the circle down after a low battery starts, with the changed script only"""
    def test_only_the_circle_down_with_the_cure_ends_the_line(self):
        self.assertAlmostEqual(X.fence_ends(res("T407_v8_leg0_s1")), 114.52, delta=0.1); self.assertIsNone(X.fence_ends(res("FN6_leg0_s1")))
        r = dict(fence_quiet_low_battery=True, args=["case=battL"], marks=dict(t_fail=50.0), modes=[[40.0, "CRUISE"], [50.1, "QLAND"]]); self.assertIsNone(X.fence_ends(r)); r["modes"][1] = [50.1, "RTL"]; self.assertIsNone(X.fence_ends(r)); r["modes"][1] = [50.1, 25]; self.assertEqual(X.fence_ends(r), 50.1); r["marks"] = {}; self.assertIsNone(X.fence_ends(r))
    def test_up_to_the_circle_the_line_holds(self): v = values("T407_v8_leg340_s1"); self.assertLess(v["farthest point"], 215); self.assertGreater(v["farthest point after a failsafe"], 215); self.assertIn("farthest point", fails("T407_v7_leg340_s1"))
class Sensor(unittest.TestCase):
    """B4: every line counts until the sensor is dead or the guard has answered; afterwards the short list, with speed and height. A silent guard excuses nothing"""
    def test_speed_and_height_are_on_the_short_list(self):
        for k in ("airspeed", "highest point"): self.assertIn(k, F.FAULT)
    def test_a_silent_guard_excuses_nothing(self):
        self.assertIsNone(F.fault_seen(res("T400_sn25_w"))); k = [f[1] for f in view("T400_sn25_w")["fails"]]
        for x in ("motor at full", "stall margin in the turns, lowest moment"): self.assertIn(x, k)
    def test_too_fast_with_a_low_sensor_is_a_miss(self): self.assertIn("airspeed", [f[1] for f in view("T395_al20_m17")["fails"]])
    def test_after_the_answer_only_the_short_list(self):
        t = next(t for t in F_ANSWERED if any(f[1] not in F.FAULT for f in X.one(t)["fails"])); o = view(t); full = {v[1] for v in X.one(t)["values"]}
        self.assertTrue(o["after_fault"]); self.assertTrue(set(F.FAULT) & full <= {v[1] for v in o["values"]}); self.assertIsNotNone(F.fault_seen(res(t)))
    def test_before_the_answer_every_line(self):
        t = F_ANSWERED[0]; v = [x[1] for x in view(t)["values"]]
        for k in ("pitch use", "motor at full"): self.assertIn(k, v)
        self.assertNotIn("a turn was flown", v)
def answered(t):
    r = res(t); return X.guard_trip(r) is None and X.guard_at(r) is not None and "t_fbwa" in (r.get("marks") or {})
F_ANSWERED = [t for t in sorted(os.listdir(X.RUNS)) if t.startswith("T400_") and all(os.path.exists(os.path.join(X.RUNS, t, f)) for f in ("result.json", "case.fwd.csv")) and answered(t)]
def run(case="trans", mass=1.981, wind=0.0, frm=0, r=None, extra=()):
    return dict(cfg=dict(wind=wind, wind_from_deg=frm), mass=mass, landing="all", estimator_ready=True, args=["case=" + case, "prof=1", *extra], entry=dict(r_target=r) if r else None)
class Card(unittest.TestCase):
    def tearDown(self): F.set_card("")
    def test_the_hover_wind_limit_follows_the_round_log(self):
        F.set_card("card HOV=2.5 HW=2.0 LO=1.28 HI=1.42 MF=2.02\n"); self.assertEqual(F.group(run("land", wind=2.5, frm=90)), "card"); self.assertEqual(F.group(run("land", wind=3.0, frm=90)), "wind over the card limit")
        self.assertTrue(F.enough([dict(case="land", wind=2.5), dict(case="trans", wind=2.0)])); self.assertFalse(F.enough([dict(case="land", wind=2.0), dict(case="trans", wind=2.0)]))
    def test_the_entry_window_follows_the_round_log(self):
        self.assertEqual(F.group(run(r=1.22)), "card"); F.set_card("card HOV=3.0 HW=2.0 LO=1.28 HI=1.42 MF=2.02\n"); self.assertEqual(F.group(run(r=1.22)), "entry thrust below the window"); self.assertEqual(F.group(run(r=1.42)), "card"); self.assertEqual(F.group(run(r=1.44)), "entry thrust above the window")
    def test_a_landing_in_less_wind_counts(self):
        """M2"""
        for w in (0.5, 1.0, 2.0): self.assertIn(F.group(run("land", wind=w, frm=90)), F.COUNTS)
    def test_a_light_aircraft_counts_in_every_kind_of_flight(self):
        """m4"""
        for x in (run(mass=1.85, r=1.30), run("land", mass=1.85, wind=3.0)): self.assertEqual(F.group(x), F.LIGHT)
        self.assertIn(F.LIGHT, F.COUNTS); self.assertEqual(F.group(run(mass=1.85, r=1.10)), "entry thrust below the window"); self.assertEqual(F.group(run(mass=1.70, r=1.30)), "lighter than the card expects")
class Round(unittest.TestCase):
    def test_the_rules_are_compared_with_the_start_of_the_round(self):
        """M4"""
        now = F.rules_md5(); self.assertIn("results_t353.py:", now); self.assertEqual(F.rules_changed("judge " + now + "\n"), ""); self.assertIn("results_t353.py", F.rules_changed("judge " + now.replace("results_t353.py:", "results_t353.py:0") + "\n")); self.assertIn("no fingerprint", F.rules_changed("a exit 0\n"))
    def test_the_share_of_the_most_lift(self):
        """M5"""
        self.assertAlmostEqual(F.lift_share(11.38), 0.992, delta=0.002); self.assertAlmostEqual(F.lift_share(12.33), 1.0, delta=0.001)
if __name__ == "__main__": unittest.main()
