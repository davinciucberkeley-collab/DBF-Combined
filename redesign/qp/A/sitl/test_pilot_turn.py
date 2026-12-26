"""python -B -m unittest test_pilot_turn: replays recorded flights"""
import csv, glob, json, math, os, pathlib, unittest
from pilot_turn import TurnEnd, wrap
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs"); HALF, LANE, AIM, SIDE = 37.5, 74.8, 60.0, 1
def track(t):
    with open(os.path.join(R, t, "case.fwd.csv")) as f: return [(float(r["t"]), float(r["pn"]), float(r["pe"]), math.degrees(math.atan2(float(r["ve"]), float(r["vn"]))) % 360, float(r["roll"]), float(r["V"])) for r in csv.DictReader(f)]
def turn1(t, stop):
    """end of the first turn: (time, course, seconds in the turn), None if it never ends"""
    k = track(t); mk = json.loads(pathlib.Path(R, t, "result.json").read_text())["marks"]; k = [x for x in k if x[0] >= mk["t_cruise_mode"]]
    i = next(j for j, x in enumerate(k) if x[1] >= HALF); T = TurnEnd(k[i][3], SIDE, 15.0, **({} if stop is None else {"stop": stop})); t0 = k[i][0]
    for x in k[i:]:
        if x[0] - t0 > 30: return None
        if T.step(x[3], math.degrees(math.atan2(LANE - x[2], -HALF - AIM - x[1]))): return x[0], x[3], x[0] - t0
class Turns(unittest.TestCase):
    def test_the_wide_turn_never_ended_and_now_does(self):
        self.assertIsNone(turn1("T410s_sn10_low_w", 1e9)); e = turn1("T410s_sn10_low_w", None); self.assertIsNotNone(e); self.assertLess(e[2], 24); self.assertLess(abs(wrap(e[1] - 180)), 90)      # southward, not back out
    def test_healthy_turns_end_where_they_did(self):
        n = 0
        for d in glob.glob(os.path.join(R, "T409_*")) + glob.glob(os.path.join(R, "FN6_R*")) + glob.glob(os.path.join(R, "FN6_cg*")):
            t = os.path.basename(d)
            if not (os.path.exists(d + "/result.json") and os.path.exists(d + "/case.fwd.csv")): continue
            try: a = turn1(t, 1e9)
            except (KeyError, StopIteration, TypeError): continue
            if a: n += 1; self.assertEqual(a, turn1(t, None), t)
        self.assertGreater(n, 80)
    def test_a_straight_run_in_is_kept(self):
        T = TurnEnd(0.0); self.assertFalse(any(T.step(c, 180.0) for c in range(0, 160, 2))); self.assertTrue(T.step(166.0, 180.0))
if __name__ == "__main__": unittest.main()
