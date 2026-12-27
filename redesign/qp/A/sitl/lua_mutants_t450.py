"""T-450: are the stand-in tests able to notice a fault? Breaks one line of landing_t450.lua at a time (in memory of a temporary folder) and runs lua_test_landing_t450.lua on the copy: every copy must fail at least one case.  python -B lua_mutants_t450.py  (from sitl/, 15 s; needs texlua)"""
import os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, "lua", "landing_t450.lua"), encoding="utf-8").read()
M = [("not lost or down or not arming", "not lost or not arming"), ("now - E.both < END_MS", "now - E.both < 0"), ("now - E.radio >= RC_BACK", "true"), ("E.begun = E.begun or now", "E.begun = now"), ("not down and not E.ending and rc", "not down and rc"), ("E.hs = E.hs and E.hs + math.min(1, (now - E.hn) / SMOOTH_MS) * (h - E.hs) or h", "E.hs = h"), ("E.tt = now; E.lo = E.hs; E.hi = E.hs", "E.tt = now; E.lo = E.lo or E.hs; E.hi = E.hi or E.hs"), ("vehicle:get_mode() ~= QLAND", "false"), ("now - E.begun < STOP_MS", "false"), ("h > LOW_H and DOWN", "false and DOWN"), ("rate ~= LOW or", "false or"), ("HOVER < HOV_MIN or HOVER > HOV_MAX or thr >= CARRY * HOVER then E.tt", "thr >= CARRY * HOVER then E.tt"),
     (" or thr >= CARRY * HOVER then E.tt = nil", " then E.tt = nil"), ("math.max(E.hi, E.hs) - math.min(E.lo, E.hs) >= T_DROP", "false"), ("else E.lo = math.min(E.lo, E.hs); E.hi", "else E.hi"), ("math.min(E.lo, E.hs); E.hi = math.max(E.hi, E.hs) end", "math.min(E.lo, E.hs) end"), ("T_DROP, T_MS, SMOOTH_MS = 0.2, 1500", "T_DROP, T_MS, SMOOTH_MS = 0.3, 1000"), ("RC_BACK = 2000", "RC_BACK = 1000"), ("local ok = arming:disarm()", "local ok = true"), ("stop and END_LEAN or", ""), ("auto and not E.ending", "auto"), ("then auto = false end", "then end")]
with tempfile.TemporaryDirectory() as d:
    def one(i):
        a, b = M[i]; assert s.count(a) == 1, a; f = os.path.join(d, "m%02d.lua" % i); open(f, "w", encoding="utf-8").write(s.replace(a, b))
        r = subprocess.run(["texlua", "lua_test_landing_t450.lua", f.replace(os.sep, "/"), "lua/landing.lua"], cwd=H, capture_output=True, text=True); return a, b, next((l for l in r.stdout.splitlines() if " cases, " in l), "no result"), r.returncode
    R = list(ThreadPoolExecutor(8).map(one, range(len(M))))
for a, b, l, c in R: print("%-45s -> %-30s %s  %s" % (a, b or "(gone)", l, "noticed" if c else "NOT NOTICED"))
print("%d of %d noticed" % (sum(1 for r in R if r[3]), len(R)))
