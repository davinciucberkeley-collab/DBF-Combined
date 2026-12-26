"""T-406: the holes the review T-404 found in the judging scripts, each with the flight or the changed log that slipped through."""
import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import results_t353 as X, final_t353 as F
from test_results_t353 import changed, kinds, r
from test_final_t353 import run
names = lambda o: {v[1] for v in o["values"]}
def val(o, k): return [v[2] for v in o["values"] if v[1] == k][0]
def loaded(tag, f):
    keep = X.load
    try: X.load = lambda d: f(keep(d)); return X.one(tag)
    finally: X.load = keep
class Complete(unittest.TestCase):
    def test_m6_a_planned_flight_whose_estimator_was_not_ready_is_named(self):
        G = {"card": [dict(run="a")], "armed on the backup position estimator": [dict(run="b")]}; self.assertEqual(F.not_flown_right(["a", "b"], G, "a exit 0 wall 3 s\nb exit 0 wall 3 s\n"), ["b (armed on the backup position estimator)"])
    def test_m6_an_exit_code_other_than_0_is_named(self):
        G = {"card": [dict(run="a"), dict(run="b"), dict(run="c")]}; self.assertEqual(F.not_flown_right(["a", "b", "c"], G, "a exit 124 wall 1800 s\na exit 0 wall 3 s\nb exit 124 wall 1800 s\n"), ["b (exit 124)", "c (no exit in the round log)"])
    def test_m7_a_round_without_a_transition_in_wind_is_not_enough(self):
        self.assertFalse(F.enough([dict(case="land", wind=3.0), dict(case="hdrift", wind=3.0)])); self.assertFalse(F.enough([dict(case="land", wind=3.0), dict(case="takeoff", wind=3.0)])); self.assertTrue(F.enough([dict(case="land", wind=3.0), dict(case="trans", wind=2.0)]))
class Hover(unittest.TestCase):
    def test_m7_a_take_off_that_falls_over_is_a_miss(self):
        o = changed("T403_to_a0", lambda w: [dict(x, pitch="0", alt="0.1") if float(x["t"]) > 55 else x for x in w]); self.assertIn("hover lean", kinds(o)); self.assertEqual(r("T403_to_a0")["fails"], [])
    def test_m7_a_take_off_that_never_reaches_its_height_is_a_miss(self): self.assertIn("height reached", kinds(loaded("T403_to_a0", lambda q: dict(q, reached_alt=False))))
class Forward(unittest.TestCase):
    def test_m4_the_flights_that_hit_the_ground_later_lost_too_much_height_after_the_switch(self):
        for t in ("T394_en52_m15", "T394_en52_m16", "T394_en52_m17"): self.assertGreater(val(r(t), "height lost after the switch to cruise"), 10.0, t); self.assertIn("height lost after the switch to cruise", kinds(r(t)), t)
    def test_m4_slower_than_the_stall_speed_after_the_switch_is_a_miss(self):
        o = r("FN6_lo_a340_s2"); self.assertGreater(val(o, "speed over stall speed after the switch to cruise"), 1.0); t = r("FN6_lo_a340_s2"); mk = X.load(os.path.join(X.RUNS, "FN6_lo_a340_s2"))["marks"]["t_cruise_mode"]
        self.assertIn("speed over stall speed after the switch to cruise", kinds(changed("FN6_lo_a340_s2", lambda w: [dict(x, V="13.0") if mk + 1 < float(x["t"]) < mk + 1.2 else x for x in w])))
    def test_m4_the_lift_lines_are_information(self):
        k = "lift coefficient at the switch to cruise"; self.assertFalse(F.counting(k)); self.assertIn(k, names(r("FN6_lo_a340_s2")))      # one row of its own since T-408
        self.assertTrue(F.counting("height lost after the switch to cruise")); self.assertTrue(F.counting("speed over stall speed after the switch to cruise"))
    def test_m1_without_a_cruise_switch_the_height_still_counts(self): self.assertIn("lowest height in forward flight", names(r("T400_sn30_122"))); self.assertGreater(val(r("T400_sn30_122"), "lowest height in forward flight"), 45)
    def test_m3_laps_without_a_turn_are_a_miss(self): self.assertIn("a turn was flown", kinds(changed("FN6_mid", lambda w: [dict(x, roll="0") for x in w]))); self.assertNotIn("a turn was flown", names(r("FN6_cg24.0_leg340")))
class Fault(unittest.TestCase):
    def test_m2_a_way_home_that_never_came_did_not_test_the_sensor(self): self.assertIn("dead airspeed sensor answered", kinds(r("T400_asrtl")))
    def test_m1_a_crossing_after_a_failsafe_misses_the_fence_and_is_held_to_the_clear_circle_as_well(self):
        o = r("FN6_cg24.0_leg340"); self.assertAlmostEqual(val(o, "farthest point"), 248.7, delta=0.2); self.assertIn("farthest point", kinds(o));      # T-407: the fence line stands as it did at the start of the round
        self.assertAlmostEqual(val(o, "farthest point after a failsafe"), 248.7, delta=0.2); self.assertNotIn("farthest point after a failsafe", kinds(o)); self.assertEqual(X.LIM["farthest point after a failsafe"][0], 350.0); self.assertTrue(o["crossed"]); self.assertFalse(r("FN6_mid")["crossed"])
    def test_m5_lines_that_count_after_a_sensor_fault(self):
        for k in ("dead airspeed sensor answered", "lowest height in forward flight", "farthest point after a failsafe", "landed", "fell over", "lean after contact", "sink at touchdown", "side speed, belly to back", "side speed, along the span"): self.assertIn(k, F.FAULT)
        for k in ("motor at full", "motor >= 0.85, motors steer", "pitch use", "hover lean", "stall margin in the turns, lowest moment"): self.assertNotIn(k, F.FAULT); self.assertTrue(F.counting(k, "card"), k); self.assertTrue(F.counting(k, F.SENSOR), k)      # T-408 B4: they count until the sensor died or the guard answered (test_t408.py)
    def test_m5_a_sensor_fault_is_a_failsafe_from_the_moment_it_is_answered(self): self.assertIn("farthest point after a failsafe", names(r("T400_sn25_w")))
class Estimator(unittest.TestCase):
    def test_m10_a_change_to_the_backup_estimator_in_the_air_is_named(self):
        self.assertFalse(X.backup_in_flight(dict(marks=dict(t_armed=54.0), events=[[0.0, "AHRS: DCM active"], [47.8, "AHRS: EKF3 active"]]))); self.assertTrue(X.backup_in_flight(dict(marks=dict(t_armed=54.0), events=[[47.8, "AHRS: EKF3 active"], [80.0, "AHRS: DCM active"]])))
class Supplement(unittest.TestCase):
    """T-405: the flights the review asked for are judged in the same table as the round"""
    def q(self, **k): return dict(dict(cfg=dict(wind=3.0, cg_aft=0.02706), args=["case=hdrift", "prof=1"], case="hdrift", mass=1.85, landing="all", estimator_ready=True), **k)
    def test_the_way_home_of_a_lighter_aircraft_counts(self): self.assertEqual(F.group(self.q()), F.LIGHT); self.assertIn(F.LIGHT, F.COUNTS)
    def test_a_lighter_aircraft_in_forward_flight_counts_as_well(self): self.assertEqual(F.group(self.q(cfg=dict(wind=2.0, cg_aft=0.02706), entry=dict(r_target=1.3), args=["case=trans", "prof=1"])), F.LIGHT)      # T-408 m4
    def test_supplement_flights_are_added_and_swapped(self):
        n = ["FN6_a", "FN6_leg0", "T405h_x", "T405v_leg0"]
        self.assertEqual(F.pick(n, add=["T405h_"], swap=None), ["FN6_a", "FN6_leg0", "T405h_x"]); self.assertEqual(F.pick(n, add=["T405h_"], swap="T405v_"), ["FN6_a", "T405h_x", "T405v_leg0"])
    def test_a_swap_never_drops_a_flight_without_its_replacement(self): self.assertEqual(F.pick(["FN6_leg0", "FN6_leg1", "T405v_leg0"], add=[], swap="T405v_"), ["FN6_leg1", "T405v_leg0"])
    def test_a_gps_loss_is_a_failsafe(self): self.assertEqual(X.fault_time(dict(t_gps=50.0, t_fail=None), {}), 50.0); self.assertEqual(X.fault_time(dict(t_fail=40.0, t_low2=60.0), {}), 40.0); self.assertIsNone(X.fault_time({}, {}))
if __name__ == "__main__": unittest.main()
