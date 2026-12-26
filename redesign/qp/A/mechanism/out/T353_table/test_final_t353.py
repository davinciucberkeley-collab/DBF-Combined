"""Which flights count against a limit, and which are information. Basis: FLIGHT-CARD-A.md (wind read at the hand at 2 m, growing with height: 2.0 m/s for a flight with a transition, 3 m/s for hover only (T-402), D-300; transition into the wind, CG 24.0 to 30.35 mm, 1.22 to 1.37 x weight flown, D-295), cad_mass.json 1.9810 kg, mass rows of D-297, A-P8 (survive and land in an 8 m/s gust).
The state of a flight is read from its result.json, not from the typed arguments (review T-355 M2)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_t353 as F
def run(case="trans", mass=1.981, r=1.36, wind=0.0, gust=0.0, frm=0.0, landing="all", vrest=14.92, prof=1, par=(), **kw):
    a = ["case=" + case, "cg=27.06", "prof=%d" % prof] + ["P:" + x for x in par] + ["%s=%s" % x for x in kw.items()]
    return dict(args=a, case=case, mass=mass, landing=landing, estimator_ready=True, cfg=dict(wind=wind, gust=gust, wind_from_deg=frm, vrest=vrest), entry=dict(r_target=r) if case in ("trans", "battL", "allfs", "rcC", "roll") else None)
class Group(unittest.TestCase):
    def counts(self, r, name=None): g = F.group(r); self.assertIn(g, F.COUNTS); self.assertEqual(g, name or "card")
    def info(self, r, name): g = F.group(r); self.assertNotIn(g, F.COUNTS); self.assertEqual(g, name)
    def test_card_flights_count(self):
        for r in (run(), run(r=1.37, wind=2.0), run(cg=24.0), run(cg=30.75), run(r=1.22, drag="high"), run("land", wind=3, frm=90)): self.counts(r)
    def test_a_flight_armed_before_the_main_estimator_runs_is_information(self):      # T-403: the real aircraft cannot be armed like that (pre-arm check)
        a = run(); del a["estimator_ready"]; self.info(a, "armed on the backup position estimator"); self.info(dict(run("land", wind=3, frm=90), estimator_ready=False), "armed on the backup position estimator")
    def test_the_gust_of_a_p8_counts(self): self.counts(run("land", wind=4, gust=4, prof=0), "8 m/s gust, survive and land")
    def test_heaviest_aircraft_of_the_card_counts(self):
        """D-297: a row of the mass table gives the heaviest aircraft, the wind, the throttle range and the lowest rest voltage of the pack at the forward transition"""
        for m, w, lo, hi, v in F.ROWS:
            for r in (lo, hi): self.counts(run(mass=m, r=r, wind=w, vrest=v), "heaviest aircraft of the card"); self.counts(run(mass=m, r=r, wind=0, vrest=v), "heaviest aircraft of the card")
        self.assertEqual(F.ROWS, [(2.02, 2.0, 1.22, 1.37, 15.45)]); self.assertEqual(F.WIND_HOVER, 3.0); self.assertEqual(F.MASS_FLY, 2.02)
    def test_heavier_aircraft_needs_the_fresh_pack_for_the_transition(self):
        m, w, lo, hi, v = F.ROWS[-1]; self.info(run(mass=m, r=1.30, vrest=14.92), "pack not fresh enough for this mass"); self.counts(run("land", mass=m, wind=3, frm=90, vrest=14.92), "heaviest aircraft of the card")
    def test_heaviest_aircraft_outside_its_row(self):
        self.info(run(mass=2.00, wind=2.0, r=1.20, vrest=15.45), "entry thrust below the window"); self.info(run(mass=2.00, wind=2.0, frm=90, vrest=15.45), "transition wind over 20 deg off the heading"); self.info(run(mass=2.00, wind=2.0, cg=23.0, vrest=15.45), "CG ahead of 24.0 mm"); self.info(run(mass=2.00, wind=2.0, r=1.30), "pack not fresh enough for this mass")
    def test_heavier_than_the_card(self):
        for r in (run(mass=2.163, r=1.30), run(mass=2.163, r=1.30, wind=2.0), run(mass=F.MASS_FLY + 0.02, r=1.30, vrest=15.8)): self.info(r, "heavier than the card allows")
    def test_a_lighter_aircraft_counts(self): self.counts(run(mass=1.90, r=1.30), "lighter aircraft"); self.info(run(mass=1.80, r=1.30), "lighter than the card expects")      # T-408 m4
    def test_forward_stop(self): self.info(run(cg=21.59, pack="fwd"), "CG ahead of 24.0 mm"); self.info(run(cg=23.0), "CG ahead of 24.0 mm")
    def test_entry_thrust_outside_the_window(self): self.info(run(r=1.47), "entry thrust above the window"); self.info(run(r=1.20), "entry thrust below the window"); self.info(run(r=1.40), "entry thrust above the window")
    def test_entry_thrust_is_the_flown_one(self): r = run(r=1.47); r["args"].append("r=1.36"); self.info(r, "entry thrust above the window")
    def test_other_landing_script_is_information(self):
        for s in ("turn", "off", "brake", "all:60"): self.info(run("land", wind=4, landing=s), "landing script changed")
    def test_transition_wind_angle(self):
        """T-366: the card allows the transition with the wind within 20 deg of the heading; a hover or landing flight may have it from any side"""
        for frm in (0, 20, 340, -20): self.counts(run(wind=2.0, frm=frm)); self.counts(run("battL", wind=2.0, frm=frm))
        for frm in (21, 90, 180, 270, 339): self.info(run(wind=2.0, frm=frm), "transition wind over 20 deg off the heading")
        self.info(run("battL", wind=2, frm=180), "transition wind over 20 deg off the heading"); self.counts(run(wind=0, frm=180)); self.counts(run("land", wind=3, frm=180))
    def test_wind_over_the_card(self):
        """D-300: 2.0 m/s at the hand for every flight with a transition, 3 m/s for hover only (T-402)"""
        self.info(run("land", wind=6), "wind over the card limit"); self.info(run(wind=3), "wind over the card limit"); self.info(run("battL", wind=4), "wind over the card limit"); self.info(run("land", wind=4, frm=90), "wind over the card limit"); self.counts(run("land", wind=3, frm=90))
    def test_a_hover_landing_in_less_wind_counts_but_is_no_proof_for_the_round(self):
        """T-400 B1: the first list of the last round flew the 98 hover landings at 2.0 m/s and would have passed"""
        for w in (1.0, 2.0, 2.9): self.counts(run("land", wind=w, frm=90))      # T-408 M2: a fall at 1 m/s has to count
        self.counts(run("land", wind=0)); self.counts(run("land", wind=3, frm=90)); self.info(run("land", wind=4, frm=90), "wind over the card limit"); self.assertFalse(F.enough([dict(case="land", wind=2.0)])); self.assertTrue(F.enough([dict(case="land", wind=3.0), dict(case="trans", wind=2.0)])); self.assertFalse(F.enough([dict(case="land", wind=3.0)]))
    def test_a_transition_in_wind_that_does_not_grow_with_height_is_information(self):
        """T-392: the same 2.0 m/s at every height is 1.1 m/s at the hand"""
        self.info(run(wind=2.0, prof=0), "wind the same at every height"); self.counts(run(wind=0, prof=0)); self.info(run("land", wind=3, prof=0), "wind the same at every height")
    def test_a_wrong_or_lost_airspeed_sensor_is_its_own_group_and_counts(self):
        for x in (run(par=("SIM_ARSPD_FAIL=2",)), run(asfail=12), run(par=("SIM_ARSPD_RATIO=3.125",)), run(mass=2.02, r=1.30, vrest=15.45, par=("SIM_ARSPD_RATIO=2.469",))): self.counts(x, "airspeed sensor 10 % low or worse, or lost")
        for x in (run(par=("SIM_ARSPD_RATIO=1.896",)), run(par=("SIM_ARSPD_RATIO=1.78",))): self.counts(x)
class Planned(unittest.TestCase):
    def test_a_planned_flight_that_never_started_is_named(self): self.assertEqual(F.missing(["FN9_a", "FN9_b"], ["FN9_a"]), ["FN9_b"])
    def test_a_round_without_flights_is_an_error(self):
        with self.assertRaises(SystemExit): F.collect("NOSUCHROUND_*")
class InfoRows(unittest.TestCase):
    def test_only_the_forbidden_wind_stands_apart(self):
        """every other limit counts, the ordinary farthest point too"""
        import final_t353 as F, results_t353 as R
        self.assertEqual({k for k in R.LIM if not F.counting(k)}, {"farthest point, wind behind"} | set(F.LIFT)); self.assertTrue(F.counting("farthest point"))
class Header(unittest.TestCase):
    def test_the_table_says_how_the_wind_is_read(self):
        """conductor, 2026-12-24: the final table says in its header that the wind grows with height and is read by hand at 2 m"""
        h = F.header()
        for x in ("2 m above the ground", "mean of 60 s", "grows with height", "roughness 0.03 m", "2 m/s", "3 m/s", "1.77", "same at every height"): self.assertIn(x, h)
class Near(unittest.TestCase):
    def test_every_margin_under_ten_percent_is_listed_with_its_run(self):
        """conductor, 2026-12-24: limits of the counting groups and of the hover runs, smallest margin first, misses included, information groups left out"""
        t = lambda l, m, r: dict(limit=l, phase="return", worst=1.0, lim=1.0, unit="deg", margin=m, result="pass", run=r, over=0, runs=3)
        S = {"card": [t("hover lean", 6.6, "a"), t("sink", 40.0, "b"), t("landed", None, "c"), t("farthest point, wind behind", 2.0, "d")], F.HEAVIEST: [t("pitch use", -4.0, "e")], "lighter than the card expects": [t("pitch use", 1.0, "f")]}
        H = [dict(run="g", lean=38.0, limits={"hover lean": 40.0}, peak=.7, ge85=0.0, full=0.0, fails=[])]
        self.assertEqual([(x[0], x[-1]) for x in F.near(S, H)], [("pitch use, return", "e"), ("hover lean, hover only", "g"), ("hover lean, return", "a")])
    def test_the_clear_circle_is_the_limit_of_a_breach_on_purpose(self): self.assertEqual(F.X.LIM["farthest point, breach on purpose"][0], 350.0); self.assertEqual(F.X.LIM["farthest point"][0], 215.0)
if __name__ == "__main__": unittest.main()
