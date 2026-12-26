"""T-412 / T-414: every forward transition of the last round starts on a fresh pack (15.45 V at rest); older rounds keep their rule (only above 1.981 kg)"""
import os, re, subprocess, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final_t353 as F
from test_final_t353 import run
H = os.path.dirname(os.path.abspath(__file__)); T352 = os.path.join(H, "..", "T352_tip"); OLD = "card HOV=2.5 HW=2.0 LO=1.28 HI=1.42 MF=2.02 RM=1.35\n"
class Fresh(unittest.TestCase):
    def tearDown(self): F.set_card("")
    def test_all_masses_when_the_card_says_so(self):
        F.set_card(OLD.replace("RM=1.35", "RM=1.35 FP=15.45")); self.assertEqual(F.group(run(r=1.35)), "pack not fresh enough"); self.assertEqual(F.group(run(r=1.35, vrest=15.45)), "card"); self.assertEqual(F.group(run(mass=2.02, r=1.35)), "pack not fresh enough for this mass"); self.assertEqual(F.group(run("land", wind=2.0, vrest=14.92)), "card")
    def test_older_rounds_keep_their_rule(self): F.set_card(OLD); self.assertEqual(F.group(run(r=1.35)), "card")
    def test_the_rule_does_not_stay_for_the_next_log(self): F.set_card(OLD.replace("RM=1.35", "RM=1.35 FP=15.45")); F.set_card(OLD); self.assertEqual(F.group(run(r=1.35)), "card")
class Plan(unittest.TestCase):
    def test_every_transition_of_the_round_is_flown_on_a_fresh_pack(self):
        e = dict(os.environ, HOV="2.5", RL="1.28", RM="1.35", RH="1.42", N="18", DRY="1", STK="5", ENTRY="hand", RT="14"); o = subprocess.run(["bash", "run_fn7.sh"], cwd=T352, env=e, capture_output=True, text=True).stdout.splitlines(); n = 0; self.assertGreater(len(o), 600)
        for x in o:
            c = re.search(r"\bcase=(\w+)", x); v = re.findall(r"\bvrest=([\d.]+)", x)
            if c and c.group(1) in ("trans", "battL", "battC", "allfs", "rcC", "moC", "roll"): n += 1; self.assertTrue(v, x); self.assertGreaterEqual(float(v[-1]), 15.45, x); v[-1] == "15.45" and self.assertIn("vret=14.92", x)      # hi_fresh keeps a full pack all the way, on purpose
        self.assertGreater(n, 400)
    def test_another_pack_limit_reaches_every_transition(self):      # T-420 V2: 15.45 is typed into five lists
        e = dict(os.environ, HOV="2.5", RL="1.30", RM="1.37", RH="1.44", N="18", DRY="1", STK="5", ENTRY="hand", RT="14", FP="15.65"); o = subprocess.run(["bash", "run_fn7.sh"], cwd=T352, env=e, capture_output=True, text=True).stdout.splitlines(); n = 0
        for x in o:
            c = re.search(r"\bcase=(\w+)", x); v = re.findall(r"\bvrest=([\d.]+)", x)
            if c and c.group(1) in ("trans", "battL", "battC", "allfs", "rcC", "moC", "roll"): n += 1; self.assertGreaterEqual(float((v or ["0"])[-1]), 15.65, x)
            if c and c.group(1) in ("land", "hdrift"): self.assertEqual((v or ["14.92"])[-1], "14.92", x)
        self.assertGreater(n, 400)
    def test_hover_flights_and_landings_use_the_used_pack_at_every_mass(self):      # T-417 T1: vret only acts at the forward hand-over, a hover flight has none
        e = dict(os.environ, HOV="2.5", RL="1.28", RM="1.35", RH="1.42", N="18", DRY="1", STK="5", ENTRY="hand", RT="14"); o = subprocess.run(["bash", "run_fn7.sh"], cwd=T352, env=e, capture_output=True, text=True).stdout.splitlines(); n = 0
        for x in o:
            c = re.search(r"\bcase=(\w+)", x); v = re.findall(r"\bvrest=([\d.]+)", x)
            if c and c.group(1) in ("land", "hdrift") and "mass=2.02" in x: n += 1; self.assertEqual((v or ["14.92"])[-1], "14.92", x)
        self.assertGreaterEqual(n, 43)
    def test_older_scripts_are_as_they_were(self):
        o = subprocess.run(["bash", "run_t409.sh"], cwd=T352, env=dict(os.environ, DRY="1"), capture_output=True, text=True).stdout; self.assertIn("T409_lo1.28_m1_calm ::", o); self.assertNotIn("vrest", next(x for x in o.splitlines() if x.startswith("T409_lo1.28_m1_calm ")))
class Stick(unittest.TestCase):      # T-418, conductor 2026-12-24: the simulated pilot's stick timing is a stated assumption of the round
    def tearDown(self): F.set_card("")
    def test_the_header_states_the_timing(self):
        F.set_card(OLD); self.assertIn("in the same moment", F.header())
        F.set_card(OLD.replace("RM=1.35", "RM=1.35 STK=5")); self.assertIn("5 s after the switch to CRUISE", F.header()); self.assertIn("assum", F.header())
        F.set_card(OLD.replace("RM=1.35", "RM=1.35 STK=99")); self.assertIn("only before the next hover", F.header())
    def test_every_forward_transition_of_the_plan_has_it(self):
        e = dict(os.environ, HOV="2.5", RL="1.28", RM="1.35", RH="1.42", N="18", DRY="1", STK="5", ENTRY="hand", RT="14"); o = subprocess.run(["bash", "run_fn7.sh"], cwd=T352, env=e, capture_output=True, text=True).stdout.splitlines(); n = 0; own = 0
        for x in o:
            c = re.search(r"\bcase=(\w+)", x); v = re.findall(r"\bcstk=(\S+)", x)
            if c and c.group(1) in ("trans", "battL", "battC", "allfs", "rcC", "moC"): n += 1; self.assertEqual(len(v), 1, x); own += v[0] != "5"
        self.assertGreater(n, 400); self.assertLess(own, 60)
class Complete(unittest.TestCase):
    def test_a_flight_on_a_used_pack_makes_the_round_incomplete(self):      # T-417 T6
        self.assertTrue(F.pack_wrong({"card": [], "pack not fresh enough": [{"run": "x"}]})); self.assertTrue(F.pack_wrong({"pack not fresh enough for this mass": [{"run": "x"}]})); self.assertFalse(F.pack_wrong({"card": [{"run": "x"}]}))
if __name__ == "__main__": unittest.main()
