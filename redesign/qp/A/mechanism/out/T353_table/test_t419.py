"""T-419: the winding current comes from the plant (iw1 to iw4). Bus current over the COMMANDED duty gives a peak that does not exist when the command drops within one log step: the plant's output lags the command by 0.04 s"""
import csv, json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import results_t353 as X
SRC = os.path.join(X.RUNS, "T418_v14_1.44_m2_a340_s1_cnever")
class Winding(unittest.TestCase):
    def one(self, iw):
        old = X.RUNS; d = tempfile.mkdtemp(); t = os.path.join(d, "x"); os.makedirs(t); shutil.copy(os.path.join(SRC, "result.json"), t); rows = X.read(SRC)
        for r in rows:
            if iw: r.update({"iw%d" % k: iw(r, k) for k in (1, 2, 3, 4)})
        with open(os.path.join(t, "case.fwd.csv"), "w", newline="") as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
        X.RUNS = d
        try: return X.one("x")["phases"]["forward"]["amps"]
        finally: X.RUNS = old; shutil.rmtree(d)
    def test_the_logged_winding_current_is_used(self): self.assertAlmostEqual(self.one(lambda r, k: 7.5), 7.5)
    def test_a_real_overcurrent_is_still_seen(self): self.assertAlmostEqual(self.one(lambda r, k: 30.0 if float(r["t"]) > 105 and k == 2 else 7.5), 30.0)
    def test_older_logs_keep_the_old_way(self): self.assertAlmostEqual(self.one(None), 29.4, delta=0.1)
    def test_the_plant_logs_it(self):
        s = open(os.path.join(os.path.dirname(X.RUNS), "a_plant.py"), encoding="utf-8").read(); self.assertIn("nz,iw1,iw2,iw3,iw4", s)
if __name__ == "__main__": unittest.main()
