"""T-421: factor of the entry script and its constant in the Lua file"""
import os, re, sys, unittest
A = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); sys.path.insert(0, A); import entry_factor as EF
LUA = open(os.path.join(A, "sitl", "lua", "entry.lua"), encoding="utf-8").read(); K = lambda n: float(re.search(r"(?m)^local %s\s*= (\S+)" % n, LUA).group(1))
class Factor(unittest.TestCase):
    def test_script_constant_is_the_factor_of_the_model(self):
        for m in (1.85, 1.981, 2.02):
            for v in (15.65, 16.4): self.assertAlmostEqual(EF.factor(EF.model(m, 1, v), EF.model(m, EF.RATIO, v), v) / K("GAIN"), 1, delta=0.012)
    def test_same_duty_gives_one(self): self.assertAlmostEqual(EF.factor(0.6, 0.6, 16.0), 1)
    def test_more_thrust_needs_a_larger_factor(self): self.assertGreater(EF.factor(0.6, 0.78, 16.0), EF.factor(0.6, 0.74, 16.0))
class Script(unittest.TestCase):
    def test_every_parameter_it_raises_is_put_back(self):
        names = set(re.findall(r'param:set\("(\w+)"', LUA)); back = set(re.findall(r'param:set\("(\w+)"', re.search(r"local function restore\(\).*", LUA).group(0))); self.assertEqual(names, back)
    def test_position_three_is_never_a_forward_mode_in_the_hover(self): self.assertIn("set_slot(w == \"\" and QSTAB or QLOITER)", LUA); self.assertEqual(LUA.count("set_slot(CRUISE)"), 1)
    def test_a_new_steady_hover_starts_a_new_reading(self):      # T421_early_*: the reading from the ground was kept, 3.4 % too little thrust at the moment of READY
        self.assertRegex(LUA, r"if not since then since = now; if slot ~= QSTAB then hov = nil end end")
    def test_a_failsafe_in_the_nose_down_phase_hovers(self):      # the answer is QLOITER, the same as the pilot's own break-off. T421_radio1: ArduPlane went to CIRCLE, held the height of that moment, cut the motors at the hand-over and dived from 65 to under 37 m
        self.assertRegex(LUA, r"\(now_in == FBWA and \(m == CIRCLE or m == RTL or m == LALT\)\) then vehicle:set_mode\(QLOITER\)")
    def test_the_thrust_is_lowered_only_after_the_nose_starts_down(self):      # T-422 E1: it was tied to the time of the switch; a pause of 0.1 s in the script gave a nose-down phase at hover thrust (1.00 to 1.03 x weight)
        self.assertIn("if raised and (not t0 or (now_in == FBWA and now - raised >= RAISE_MS)) then lower() end", LUA); self.assertIn("vehicle:set_mode(FBWA); now_in = FBWA; raised = now;", LUA); self.assertNotIn("LEAD_MS + RAISE_MS", LUA)
    def test_another_forward_mode_during_the_entry_hovers(self): self.assertRegex(LUA, r"if m == FBWA or m == CRUISE or \(now_in == FBWA and")      # T-422 E2: a mode commanded from the ground station
    def test_position_two_is_a_forward_mode_only_disarmed_or_in_the_stall_test(self):      # T-422 E3: without the script position 2 (FBWA) started a transition at hover thrust
        self.assertRegex(open(os.path.join(A, "A.param"), encoding="utf-8").read(), r"(?m)^FLTMODE2,19\s*$"); self.assertRegex(LUA, r"if not arming:is_armed\(\) then .*set_slot2\(FBWA\); return end"); self.assertIn("if STALL and slot2 == FBWA and was == FBWA and m ~= FBWA then STALL = false end", LUA); self.assertIn("set_slot2(STALL and not t0 and not vtol(m) and FBWA or hover0 and now - hover0 >= LAND_MS and QLAND or QLOITER)", LUA)      # D-312: armed, position 2 is the hover, then the landing; FBWA only in the stall test TP-11 (until D-312: FBWA in every forward flight)
    def test_the_permission_runs_out(self):      # T-422 E5: READY given minutes ago is an old reading
        self.assertIn("now - calm < LOST_MS", LUA); self.assertIn("if not t0 and (slot == QSTAB or vtol(m)) then set_slot(QLOITER) end", LUA)
    def test_no_permission_with_the_airspeed_tube_switched_off(self): self.assertRegex(LUA, r'param:get\("ARSPD_USE"\) or 0\) == 0 then')      # T-422 E6b
    def test_switch_moved_in_the_nose_down_phase_stops_it(self): self.assertRegex(LUA, r"elseif not third\(\) then stop\(\); vehicle:set_mode\(QLOITER\); say")      # T-422 E6d
    def test_the_ground_cap_of_the_landing_script_uses_the_stored_hover_value(self):      # T-422 E4: entry.lua dead with the value raised (0.47 to 0.54) switched the cap off without a word
        L = open(os.path.join(A, "sitl", "lua", "landing.lua"), encoding="utf-8").read(); self.assertEqual(L.count('param:get("Q_M_THST_HOVER")'), 1); self.assertRegex(L, r'(?m)^local HOVER = param:get\("Q_M_THST_HOVER"\) or 0'); self.assertIn("thr < CARRY * HOVER", L)
    def test_every_break_off_takes_the_permission_away(self):      # a second entry needs a new steady hover and a new reading
        self.assertRegex(LUA, r"local function stop\(\) t0 = nil; lower\(\); set_slot\(QLOITER\) end"); self.assertIn("if m ~= now_in then stop()", LUA); self.assertIn("LONG_MS then stop()", LUA)
    def test_switch_back_to_position_one_in_the_climb_stops_it(self): self.assertLess(LUA.index("elseif not third() then stop()"), LUA.index("elseif m == QSTAB then if now - t0 >= LEAD_MS"))      # the same mode as position 3: the mode alone does not show it
    def test_stops_into_the_hover(self): self.assertRegex(LUA, r"if t0 then vehicle:set_mode\(QLOITER\) end")
    def test_ends_before_the_wing_takes_over(self): self.assertGreater(K("NOSE"), 90 - 70)      # Q_TAILSIT_ANGLE 70: hand-over at 20 deg of nose
import subprocess, final_t353 as F
from test_t414 import OLD, T352, run
CARD = OLD.replace("RM=1.35", "RM=1.35 FP=15.45 ENT=1")
class Judge(unittest.TestCase):
    def tearDown(self): F.set_card("")
    def test_the_header_names_the_script(self): F.set_card(CARD); self.assertIn("entry.lua", F.header()); self.assertNotIn("after the switch to CRUISE", F.header())
    def test_a_flight_by_hand_does_not_count(self):
        F.set_card(CARD); a = run(r=1.35, vrest=15.45); self.assertEqual(F.group(a), "thrust set by hand"); a["args"] = list(a["args"]) + ["entry=script"]; self.assertEqual(F.group(a), "card")
        self.assertTrue(F.pack_wrong({"card": [], "thrust set by hand": [{"run": "x"}]}))
class Refused(unittest.TestCase):
    def test_a_refused_entry_is_a_miss_and_not_a_crash(self):      # the aircraft never leaves the hover: "hand-over completed" 0
        import results_t353 as X
        d = os.path.join(X.RUNS, "T421_lowpack")
        if not os.path.isdir(d): self.skipTest("flight not on this disk")
        o = X.one("T421_lowpack"); self.assertIn(("forward", "hand-over completed", 0.0), o["values"]); self.assertTrue(any(f[1] == "hand-over completed" for f in o["fails"]))
class Plan(unittest.TestCase):
    def test_every_transition_is_flown_by_the_script(self):
        e = dict(os.environ, HOV="2.5", RL="1.30", RM="1.37", RH="1.44", N="18", DRY="1", RT="14", FP="15.65", ENTRY="script"); o = subprocess.run(["bash", "run_fn7.sh"], cwd=T352, env=e, capture_output=True, text=True).stdout.splitlines(); n = 0
        for x in o:
            c = re.search(r"\bcase=(\w+)", x)
            if " :: hover " in x or not c: continue
            n += 1; self.assertIn(" entry=script", x)
            if c.group(1) in ("trans", "battL", "battC", "allfs", "rcC", "moC", "roll"): self.assertIn(" hot=0.97", x); self.assertNotIn(" cstk=", x)
        self.assertGreater(n, 600)
if __name__ == "__main__": unittest.main()
