"""T-444: are the stand-in tests able to notice a fault? Breaks one line of landing_t444.lua at a time (in memory of a temporary folder) and runs lua_test_landing_t444.lua on the copy: every copy must fail at least one case.  python -B lua_mutants_t444.py  (from sitl/, 15 s; needs texlua)
Known gap (T-445 F12): a copy that never renews the reference height of the touch test passes, because the stand-in aircraft has no height noise."""
import os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, "lua", "landing_t444.lua"), encoding="utf-8").read()
M = [("or down or rc:has", "or rc:has"), ("now - both < END_MS", "now - both < 0"), ("vehicle:get_mode() ~= QLAND", "false"), ("now - ending < STOP_MS", "false"), ("h > LOW_H and DOWN", "false and DOWN"), ("rate ~= LOW or", "false or"), ("HOVER < HOV_MIN or HOVER > HOV_MAX or thr >= CARRY * HOVER then tt", "thr >= CARRY * HOVER then tt"),
     (" or thr >= CARRY * HOVER then tt = nil", " then tt = nil"), ("math.abs(h - th) >= T_DROP", "false"), ("math.abs(h - th)", "(th - h)"), ("local ok = arming:disarm()", "local ok = true"), ("stop and END_LEAN or", ""), ("auto and not ending", "auto"), ("then auto = false end", "then end")]
with tempfile.TemporaryDirectory() as d:
    def one(i):
        a, b = M[i]; assert s.count(a) == 1, a; f = os.path.join(d, "m%02d.lua" % i); open(f, "w", encoding="utf-8").write(s.replace(a, b))
        r = subprocess.run(["texlua", "lua_test_landing_t444.lua", f.replace(os.sep, "/"), "lua/landing.lua"], cwd=H, capture_output=True, text=True); return a, b, next((l for l in r.stdout.splitlines() if " cases, " in l), "no result"), r.returncode
    R = list(ThreadPoolExecutor(8).map(one, range(len(M))))
for a, b, l, c in R: print("%-45s -> %-30s %s  %s" % (a, b or "(gone)", l, "noticed" if c else "NOT NOTICED"))
print("%d of %d noticed" % (sum(1 for r in R if r[3]), len(R)))
