"""T-410: the four blocking findings of the second look (S1 to S4) and S5 to S12. Real logs wherever there is one."""
import os, re, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import results_t353 as X, final_t353 as F, rulediff_t353 as R
from test_t408 import res, view, fails, values
H = os.path.dirname(os.path.abspath(__file__)); T352 = os.path.join(H, "..", "T352_tip")
def script(n): return open(os.path.join(T352, n), encoding="utf-8").read()
class Fence(unittest.TestCase):
    """S1: the autopilot passes through mode 25 for 0.2 s in every low battery flight; only a circle that lasts ends the 215 m line"""
    def test_a_pass_through_is_no_circle(self):
        for t in ("FN6_st340_turn", "FN6_allfs", "FN6_allfs_w"):
            r = res(t); r["fence_quiet_low_battery"] = True; self.assertTrue(any(str(m) == "25" for _, m in r["modes"]), t); self.assertIsNone(X.fence_ends(r), t)
    def test_a_real_circle_after_a_low_battery_is(self): self.assertIsNotNone(X.fence_ends(res("T407_v8_leg0_s1")))
    def test_only_a_low_battery_flight(self): r = res("T407_v8_leg0_s1"); r["args"] = [a.replace("case=battL", "case=allfs") for a in r["args"]]; self.assertIsNone(X.fence_ends(r))
class Sensor(unittest.TestCase):
    def test_a_breach_on_purpose_keeps_its_distance_line(self):
        """S2: snx_rtl: the sensor dies outside the fence; the 350 m still count"""
        k = "farthest point, breach on purpose"; self.assertIn(k, F.FAULT); self.assertIn("farthest point after a failsafe", F.FAULT)
    def test_what_comes_after_the_answer_is_gone_from_the_long_list(self):
        """S12: a high pitch use after the answer must not count, one before it must"""
        t = "T400_off_w"; old = X.one
        def one(tag, until=None): o = old(tag, until=until); o["values"] = [v for v in o["values"] if v[1] != "pitch use"] + [("forward", "pitch use", 0.30 if until is not None else 0.95)]; return o
        X.one = one
        try: o = X.one(t); F.sensor_view(t, res(t), o); self.assertEqual([v[2] for v in o["values"] if v[1] == "pitch use"], [0.30]); self.assertEqual([v[2] for v in o["after_fault"] if v[1] == "pitch use"], [0.95])
        finally: X.one = old
    def test_the_hover_home_counts_again(self):
        """the hover does not use the airspeed sensor: motors and lean on the way back count in every flight (T-410 section 3)"""
        o = view("T395_gd30_w180"); self.assertIn("motor at full", [f[1] for f in o["fails"]]); v = [x[1] for x in view("T400_off_w")["values"] if x[0] == "return"]
        for k in ("motor at full", "motor >= 0.85, motors steer", "hover lean"): self.assertIn(k, v)
class Round(unittest.TestCase):
    def test_the_fingerprint_made_by_the_round_script_matches(self):
        """S3: the line is made with the command of run_fn7.sh, not by the judge"""
        cmd = re.search(r"(?m)^J\(\)\{ echo \"judge \$\((.*)\)\"; \}", script("run_fn7.sh")); self.assertTrue(cmd)
        line = "judge " + subprocess.run([r"C:\Program Files\Git\bin\bash.exe", "-c", 'T3="%s"; ' % H.replace("\\", "/") + cmd.group(1)], capture_output=True, text=True).stdout; self.assertNotIn("*", line); self.assertEqual(F.rules_changed(line + "\n"), "")
    def test_a_changed_rule_makes_the_round_not_complete(self): self.assertIn("not rules_changed(log)", open(os.path.join(H, "final_t353.py"), encoding="utf-8").read().split("ok = ")[1].split("\n")[0])      # S7
    def test_the_start_rules_get_the_card_of_the_round(self):
        """S8"""
        R.set_card("card HOV=2.5 HW=2.0 LO=1.28 HI=1.42 MF=2.02\n")
        try: self.assertEqual((R.F0.LO, R.F0.HI, R.F0.WIND_HOVER), (1.28, 1.42, 2.5)); self.assertEqual((R.F.LO, R.F.HI, R.F.WIND_HOVER), (1.28, 1.42, 2.5))
        finally: R.set_card("")
class Gust(unittest.TestCase):
    """S4: the bank a stick share asks for: share x 500 us from the centre, full stick 400 us (RC1_MAX 1900), limit 45 deg = share x 56.25 deg"""
    def test_the_stick_shares_of_the_added_flights(self): self.assertEqual({b: round(float(x) * 56.25) for b, x in re.findall(r"\b(25|30):([\d.]+)", script("run_fn7c.sh"))}, {"25": 25, "30": 30})
    def test_the_old_tests_bank_37_deg(self):
        r = res("FN6_RQ4"); a = r["marks"]["t_cruise_mode"] + 3; z = min([t for t, m in r["modes"] if str(m).startswith("Q") and t > a], default=1e9); b = [abs(float(x["roll"])) for x in X.read(os.path.join(X.RUNS, "FN6_RQ4")) if a < float(x["t"]) < z]; self.assertAlmostEqual(max(b), 37.5, delta=1.5)
if __name__ == "__main__": unittest.main()
