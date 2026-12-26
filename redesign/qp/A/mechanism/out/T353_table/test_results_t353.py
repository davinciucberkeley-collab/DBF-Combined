"""Expected values: computed by the fresh T-353 reviewer with their own code (docs/audits/2026-12-24-T353-column-check.md), not by the script under test."""
import os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import results_t353 as X
C = {}
def r(tag):
    if tag not in C: C[tag] = X.one(tag)
    return C[tag]
class Values(unittest.TestCase):
    def test_the_farthest_point_limit_is_the_fence_of_the_settings_file(self):      # T-397: the fence moved twice in a day and the number here stayed behind
        f=[l.split(",")[1] for l in open(os.path.join(H,"..","..","..","A.param"),encoding="utf-8") if l.startswith("FENCE_RADIUS,")]
        self.assertEqual(len(f),1); self.assertEqual(X.fence_radius("FENCE_ACTION,1\nFENCE_RADIUS,177\n"),177.0)
        for k in ("farthest point","farthest point, wind behind"): self.assertEqual(X.LIM[k][0],float(f[0].split()[0]))
    def test_pitch_use_is_on_15_deg_and_covers_the_return(self):
        for tag, ph, want in (("FIN_batL_w000", "return", 0.792), ("FIN_batL_w180", "return", 0.671), ("FIN_cg260", "return", 0.6047), ("FIN_cg3035_NP43", "return", 0.6023), ("D286_Z5", "return", 0.865), ("D286_Z5", "forward", 0.457)):
            self.assertAlmostEqual(r(tag)["phases"][ph]["use15"], want, delta=0.0011, msg=tag)
    def test_a_value_just_over_the_limit_fails(self):
        self.assertIn("pitch use", [f[1] for f in r("FIN_cg260")["fails"]]); self.assertIn("pitch use", [f[1] for f in r("FIN_cg3035_NP43")["fails"]])
    def test_elevon_peak_whole_flight(self): self.assertAlmostEqual(max(p["elevon"] for p in r("FIN_batL_w000")["phases"].values()), 15.6, delta=0.06)
    def test_motor_output(self):
        self.assertAlmostEqual(r("FIN_tr147")["phases"]["forward"]["u"], 0.982, delta=0.001); self.assertAlmostEqual(r("FIN_batL_w180")["phases"]["return"]["u"], 0.925, delta=0.001)
    def test_time_over_085_is_one_motor(self): self.assertAlmostEqual(r("FIN_cg260_wind")["phases"]["forward"]["ge85"], 3.15, delta=0.051)
    def test_touchdown_is_read_before_contact(self):
        for tag, sink, side in (("FIN_tr136", 0.30, None), ("FIN_cg3035", 0.30, None), ("FIN_tr147_wind", None, 0.34), ("T293_land4e2", 0.31, 0.72), ("T352_e90_s8", None, 0.91)):
            t = r(tag)["touch"]
            if sink: self.assertAlmostEqual(t["sink"], sink, delta=0.02, msg=tag)
            if side: self.assertAlmostEqual(t["side"], side, delta=0.03, msg=tag)
    def test_lean_and_final_attitude(self):
        t = r("T352_f0b")["touch"]; self.assertAlmostEqual(t["lean_n"], -18.4, delta=0.6); self.assertTrue(t["fell"]); self.assertIn("fell over", [f[1] for f in r("T352_f0b")["fails"]])
        self.assertFalse(r("T293_land4e2")["touch"]["fell"])
    def test_far_and_fence(self):
        self.assertAlmostEqual(r("FIN_batL_w270")["far"], 286.3, delta=0.1); self.assertIn("farthest point", [f[1] for f in r("FIN_batL_w270")["fails"]])
        self.assertNotIn("farthest point", [f[1] for f in r("FIN_roll100")["fails"]])      # height fence only: a straight test leg
    def test_no_flight_time_is_left_out(self):
        """samples judged against samples in the log between arming and contact (review T-353b, M8)"""
        for tag in ("FIN_batL_w180", "FIN_roll100", "FIN_tr136", "T352_f180"): o = r(tag); self.assertGreater(o["judged"], 500); self.assertEqual(o["judged"], o["in_flight"], tag)
    def test_roll(self): self.assertAlmostEqual(r("FIN_roll100")["roll_s"], 1.05, delta=0.051); self.assertAlmostEqual(r("FIN_roll100")["roll_rate"], 89.7, delta=0.6)
def changed(tag, f):
    """the run with its log rows changed by f, as the reviewer did"""
    keep = X.read
    try: X.read = lambda d: f(keep(d)); return X.one(tag)
    finally: X.read = keep
kinds = lambda o: [f[1] for f in o["fails"]]
class Review(unittest.TestCase):
    """findings of docs/audits/2026-12-24-T353b-review.md; the values are the reviewer's own"""
    def test_b3_motor_time_is_judged_on_both_sides_of_the_hand_over(self):
        o = r("FIN_cg260_wind")["phases"]["forward"]; self.assertAlmostEqual(o["ge85_before"] + o["ge85_after"], 3.15, delta=0.1); self.assertGreater(o["ge85_before"], 2.0)      # one stretch of 3.15 s (reviewer) that runs across the hand-over
        self.assertEqual(X.LIM["motor >= 0.85, motors steer"][0], 0.5); self.assertEqual(r("FIN_tr136")["phases"]["forward"]["ge85_before"], 0.0)
    def test_b4_lean_after_the_hand_over(self): self.assertAlmostEqual(r("T352_f180")["phases"]["return"]["lean"], 54.1, delta=0.3); self.assertIn("hover lean", kinds(r("T352_f180")))
    def test_b5_a_bank_that_never_comes_fails(self):
        o = changed("FIN_roll100", lambda w: [dict(x, roll="0") for x in w]); self.assertIn("60 deg bank change", kinds(o))
    def test_b5_a_log_that_ends_in_the_air_fails(self): self.assertIn("landed", kinds(changed("FIN_batL_calm", lambda w: [x for x in w if float(x["t"]) < 150])))
    def test_b5_nan_fails(self): self.assertIn("pitch use", kinds(changed("FIN_batL_w000", lambda w: w[:3000] + [dict(w[3000], dl="nan")] + w[3001:])))
    def test_m1_winding_current(self): self.assertAlmostEqual(max(p["amps"] for t in ("FIN_tr136", "FIN_tr147", "FIN_tr147_wind", "FIN_batL_w180", "FIN_cg260_wind") for p in r(t)["phases"].values()), 14.9, delta=0.3)
    def test_m2_short_log_after_contact(self): self.assertIn("log after contact", kinds(r("T352_k180")))
    def test_m7_lean_after_contact(self): self.assertAlmostEqual(r("T352_Lcut_180_s3")["touch"]["after"], 30.3, delta=0.3); self.assertIn("lean after contact", kinds(r("T352_Lcut_180_s3")))
    def test_m1_return_starts_with_the_first_vtol_landing_mode(self):
        o = r("T352_cg2157_batL270")["phases"]["return"]; self.assertAlmostEqual(o["ge85"], 1.60, delta=0.051); self.assertAlmostEqual(o["full"], 1.35, delta=0.051); self.assertGreater(o["secs"], 40)
    def test_start_with_the_wind_behind_is_a_row_of_its_own(self):
        """FLIGHT-CARD-A.md line 35: transition into the wind, never downwind. Such a run is shown, not mixed with the runs the card allows"""
        o = r("T352_Ylap180"); k = [x[1] for x in o["values"]]; self.assertNotIn("farthest point", k); self.assertIn("farthest point, wind behind", kinds(o)); self.assertIn("farthest point", [x[1] for x in r("T352_Ylap90")["values"]])
    def test_a_breach_flown_on_purpose_is_a_row_of_its_own(self):
        """case allfs without steer=1 starts the failure 18 m inside the fence on the way out, so it crosses. It shows how far the aircraft goes on after a breach (clear zone), not whether the laps stay inside"""
        o = r("FN3_br0_s2"); k = {x[1]: x[2] for x in o["values"]}; self.assertNotIn("farthest point", k); self.assertAlmostEqual(k["farthest point, breach on purpose"], 276.1, delta=0.1)
        self.assertIn("farthest point", [x[1] for x in r("FN3_allfs")["values"]])      # the same case with the pilot holding the laps (steer=1) fails 96 m from home and must stay inside: an ordinary fence row
        self.assertIn("farthest point, wind behind", [x[1] for x in r("FN3_allfs_w")["values"]])
        for t in ("T393_br_f200_b25_dn", "T393_hv_qrtl_0"): k = [x[1] for x in r(t)["values"]]; self.assertIn("farthest point, breach on purpose", k); self.assertNotIn("farthest point", k)      # out=1: the pilot flies straight on over the fence; passive: nobody at the sticks in a hover
        self.assertIn("farthest point", kinds(r("FN3_st270_turn"))); self.assertIn("farthest point", kinds(r("FN3_tr126_cross")))      # a breach nobody asked for still fails
    def test_one_motor_line_for_the_whole_forward_phase(self):
        """review T-355 B1: the hover assist steers with the motors after the hand-over (up to Q_ASSIST_SPEED), so 0.5 s holds there too. T352_low126: 0 s before, 0.95 s after"""
        o = r("T352_low126"); self.assertNotIn("motor >= 0.85, motors only push", X.LIM); self.assertEqual(o["phases"]["forward"]["ge85_before"], 0.0)
        self.assertIn(("forward", "motor >= 0.85, motors steer", 0.95), [(n, k, round(x, 2)) for n, k, x in o["fails"]]); self.assertFalse([k for k in kinds(r("T358_a13_w126")) if "motor" in k])
    def test_a_hand_over_that_never_completes_fails_and_keeps_the_strict_line(self):
        """review T-355 M3: without the hand-over mark the whole forward phase is judged with the line for steering motors"""
        keep = X.load
        try: X.load = lambda d: (lambda r: dict(r, marks={k: v for k, v in r["marks"].items() if k != "t_fwdone"}))(keep(d)); o = X.one("T352_ent141")
        finally: X.load = keep
        self.assertIn("hand-over completed", kinds(o)); self.assertGreater(o["phases"]["forward"]["ge85_before"], 1.0); self.assertNotIn("hand-over completed", kinds(r("T352_ent141")))
class T390(unittest.TestCase):
    """Stall margin in the turns: true airspeed over the stall speed at the flown bank (T-390). FN5 numbers read with bank390.py, written separately from the csv."""
    def test_the_return_after_a_fence_breach_misses_the_gust_line_and_holds_the_steady_one(self):
        o = r("FN5_br20_s2"); k = {x[1]: x[2] for x in o["values"]}; self.assertAlmostEqual(k["stall margin in the turns, lowest moment"], 1.04, delta=0.01); self.assertAlmostEqual(k["stall margin in the turns, median"], 1.23, delta=0.01)
        self.assertIn("stall margin in the turns, lowest moment", [f[1] for f in o["fails"]]); self.assertNotIn("stall margin in the turns, median", [f[1] for f in o["fails"]])
    def test_a_flight_without_cruise_has_no_such_row(self): self.assertNotIn("stall margin in the turns, median", {x[1] for x in r("FN5_calm_s2")["values"]})
class T385(unittest.TestCase):
    def test_a_take_off_is_judged_from_the_throttle_on(self): self.assertNotIn("elevon at the stop", [f[1] for f in r("T402_to_a180")["fails"]])      # T-402: the servos stand at the stop for 1.4 s while the autopilot starts, 30 s before the motors run
    """findings of docs/audits/2026-12-24-T385-review.md"""
    def test_side_speed_is_judged_on_each_axis(self):
        """A-P9 (T-387): 0.5 m/s across the narrow axis, 0.9 m/s along the span. FN4_calm_s2 has 0.91 / 0.48 (reviewer's own reading)"""
        o = r("FN4_calm_s2"); k = {x[1]: x[2] for x in o["values"]}; self.assertAlmostEqual(k["side speed, belly to back"], 0.91, delta=0.03); self.assertAlmostEqual(k["side speed, along the span"], 0.48, delta=0.03)
        self.assertEqual((X.LIM["side speed, belly to back"][0], X.LIM["side speed, along the span"][0]), (0.5, 0.9)); self.assertIn("side speed, belly to back", kinds(o)); self.assertNotIn("side speed, along the span", kinds(o))
    def test_the_gust_line_of_the_turns_belongs_to_the_wind_limit(self):
        """T-395, line395.py: 2.0 m/s at the hand, CLmax 0.70, 1.99 kg gives 1.124, rounded up"""
        self.assertEqual(X.LIM["stall margin in the turns, lowest moment"][0], 1.13)
    def test_the_airspeed_guard_may_not_take_out_a_good_sensor(self):
        """T-395: landing.lua part 5. Judged with a sensor within about 7 % of the truth, not with one that is wrong on purpose"""
        ev = [[90.0, "landing.lua: AIRSPEED WRONG 16 m/s, hover now"]]; g = lambda e, *a: X.guard_trip(dict(events=e, args=list(a)))
        self.assertEqual(g(ev, "case=trans", "P:SIM_ARSPD_RATIO=1.896"), 1.0); self.assertEqual(g([], "case=trans"), 0.0); self.assertEqual(g(ev, "case=trans", "P:SIM_ARSPD_RATIO=1.78"), 1.0)
        for a in (("P:SIM_ARSPD_RATIO=3.125",), ("asfail=12",), ("P:SIM_ARSPD_FAIL=2",)): self.assertIsNone(g(ev, "case=trans", *a))
        self.assertTrue(X.bad("airspeed guard takes out a good sensor", 1.0)); self.assertFalse(X.bad("airspeed guard takes out a good sensor", 0.0))
    def test_the_height_part_of_the_guard_counts_as_a_trip(self):
        """T-400: landing.lua part 5 has a second message, for an aircraft under 30 m"""
        self.assertEqual(X.guard_trip(dict(events=[[90.0, "landing.lua: TOO LOW, reading 19 m/s, hover now"]], args=["case=trans"])), 1.0)
    def test_a_dead_sensor_nobody_answers_is_a_miss(self):
        """T-400 M8: a sensor that fails in forward flight must be answered by landing.lua. A sensor that only reads low need not be: judged on the lowest height"""
        ev = [[90.0, "landing.lua: AIRSPEED WRONG 0 m/s, hover now"]]; g = lambda e, *a: X.guard_dead(dict(events=e, args=list(a)))
        self.assertEqual(g(ev, "asfail=12"), 1.0); self.assertEqual(g([], "asfail=12"), 0.0); self.assertEqual(g([], "P:SIM_ARSPD_FAIL=2"), 0.0); self.assertEqual(g([], "asrtl=5"), 0.0)      # asrtl: the tube fails only if RTL in forward flight starts at all (T400_asrtl went straight to QRTL)
        self.assertEqual(X.guard_dead(dict(events=[], args=["asrtl=5"], marks=dict(t_asfail=120.0))), 0.0); self.assertEqual(X.guard_dead(dict(events=ev, args=["asrtl=5"], marks=dict(t_asfail=80.0))), 1.0)
        for a in ((), ("P:SIM_ARSPD_RATIO=3.125",)): self.assertIsNone(g([], *a))
        self.assertTrue(X.bad("dead airspeed sensor answered", 0.0)); self.assertFalse(X.bad("dead airspeed sensor answered", 1.0))
    def test_lowest_height_after_the_switch_to_cruise(self):
        """T-400: from the log by hand: T394_en52_m15 hits the ground in CRUISE (0 m); T397_turn_low_1.22 dips to about 49 m after a switch at 57 m"""
        k = {x[1]: x[2] for x in r("T394_en52_m15")["values"]}; self.assertLess(k["lowest height in forward flight"], 1.0); self.assertIn("lowest height in forward flight", kinds(r("T394_en52_m15")))
        o = r("T397_turn_low_1.22"); k = {x[1]: x[2] for x in o["values"]}; self.assertTrue(37 < k["lowest height in forward flight"] < 50); self.assertNotIn("lowest height in forward flight", kinds(o))
    def test_a_hover_flight_carried_over_the_fence_is_a_breach_on_purpose(self):
        """T-400 M3: case hdrift has nobody at the sticks; its farthest point belongs to the 350 m circle, not to the fence"""
        for a in (dict(case="hdrift"), dict(case="trans", passive="1"), dict(case="allfs"), dict(case="allfs", steer="1", out="1")): self.assertTrue(X.on_purpose(a), a)
        for a in (dict(case="trans"), dict(case="allfs", steer="1"), dict(case="rcC", steer="1")): self.assertFalse(X.on_purpose(a), a)
    def test_lift_needed_in_the_change_to_cruise(self):
        """T-400 M12: 1 s before to 3 s after the switch. switch400.py: 0.691 for T397_turn_high_1.22, 0.605 for T397_turn_low_1.22"""
        k = "lift coefficient at the switch to cruise"
        for t in ("T397_turn_high_1.22", "T397_turn_low_1.22"): self.assertAlmostEqual({x[1]: x[2] for x in r(t)["values"]}[k], {"T397_turn_high_1.22": 0.691, "T397_turn_low_1.22": 0.606}[t], delta=0.002)
        self.assertGreater({x[1]: x[2] for x in r("FN6_lo_a340_s2")["values"]}[k], 0.75)
    def test_a_transition_the_pilot_breaks_off_is_not_judged_on_the_speed_it_never_reaches(self):
        """T-386: a break-off before the hand-over has no hand-over message and no 1.3 Vs; every load, motor, height and landing limit still counts"""
        o = r("TRY386_ab-2"); k = [x[1] for x in o["values"]]; self.assertNotIn("hand-over completed", k); self.assertNotIn("time to 1.3 Vs", k)
        for need in ("pitch use", "motor >= 0.85, motors steer", "motor at full", "hover lean", "highest point", "landed", "fell over"): self.assertIn(need, k)
        o = r("TRY386_abdown"); k = [x[1] for x in o["values"]]; self.assertIn("hand-over completed", k); self.assertIn("time to 1.3 Vs", k)      # broken off late: the entry was complete
if __name__ == "__main__": unittest.main()
