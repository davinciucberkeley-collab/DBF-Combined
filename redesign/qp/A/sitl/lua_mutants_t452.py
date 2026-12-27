"""T-452: are the stand-in tests able to notice a fault? Breaks one line of landing_t452.lua at a time (in memory of a temporary folder) and runs lua_test_landing_t452.lua on the copy: every copy must fail at least one case.  python -B lua_mutants_t452.py  (from sitl/, 30 s; needs texlua)"""
import os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, "lua", "landing_t452.lua"), encoding="utf-8").read()
M = [
    ('not lost or down or not arming', 'not lost or not arming'),
    ('E.gap <= END_MS', 'E.gap <= 0'),
    ('E.gap <= END_MS', 'false'),
    ('not E.begun and E.gap', 'E.gap'),
    ('math.max(0, E.gap - dt / 2)', '0'),
    ('math.max(0, E.gap - dt / 2)', 'E.gap'),
    ('else E.radio = nil; if', 'else if'),
    ('now - E.radio >= RC_BACK and hands()', 'now - E.radio >= RC_BACK'),
    ('now - E.radio >= RC_BACK and hands()', 'hands()'),
    ('RC_BACK, HAND, STUCK = 2000', 'RC_BACK, HAND, STUCK = 1000'),
    ('2000, 60, 500 ', '2000, 40, 500 '),
    ('2000, 60, 500 ', '2000, 500, 500 '),
    ('2000, 60, 500 ', '2000, 60, 5000 '),
    ('2000, 60, 500 ', '2000, 60, 100 '),
    ('for i = 1, 4 do if math.abs((rc', 'for i = 1, 3 do if math.abs((rc'),
    ('for i = 1, 4 do if math.abs((rc', 'for i = 2, 4 do if math.abs((rc'),
    ('if now - E.radio >= RC_BACK then E.gap', 'if true then E.gap'),
    ('if not good then E.gap', 'if true then E.gap'),
    ('hands() then E.ending = nil; E.tt = nil; E.hs = nil', 'hands() then E.ending = nil'),
    ('E.radio = nil; E.tt = nil; E.hs = nil; return false', 'E.radio = nil; return false'),
    ('or "NOT off")); E.tt = nil', 'or "NOT off"))'),
    ('HOVER < HOV_MIN or HOVER > HOV_MAX or thr', 'HOVER > HOV_MAX or thr'),
    ('(rc:get_pwm(i) or 1500)', 'rc:get_pwm(i)'),
    ('or now - E.alive > STUCK then', 'then'),
    ('if h ~= E.raw then E.raw = h; E.alive = now end', 'E.alive = E.alive or now'),
    (' or m == QRTL and from_hover) then', ' ) then'),
    ('m == QRTL and from_hover) then', 'm == QRTL) then'),
    ('m >= QSTAB and (m <= QLAND', 'm >= QLAND and (m <= QLAND'),
    ('m >= QSTAB and (m <= QLAND or', 'm >= QSTAB and (m < QLAND or'),
    ('now - E.fs >= FWD_MS then', 'true then'),
    ('if not E.fwd then E.fwd = now end ', 'E.fwd = E.fwd or -1e9 '),
    ('now - E.fwd < STOP_MS', 'false'),
    ('E.ending = true; E.begun = true', 'E.ending = true'),
    ('if not E.begun then gcs', 'if true then gcs'),
    ('E.gap = 0; E.ending = nil; E.begun = nil', 'E.gap = 0; E.ending = nil'),
    ('math.min(now - (E.t or now), 100)', 'now - (E.t or now)'),
    ('not down and not E.ending and rc', 'not down and rc'),
    ('E.hs = E.hs and E.hs + math.min(1, (now - E.hn) / SMOOTH_MS) * (h - E.hs) or h', 'E.hs = h'),
    ('E.tt = now; E.lo = E.hs; E.hi = E.hs', 'E.tt = now; E.lo = E.lo or E.hs; E.hi = E.hi or E.hs'),
    ('vehicle:get_mode() ~= QLAND', 'false'),
    ('h > LOW_H and DOWN', 'false and DOWN'),
    ('rate ~= LOW or', 'false or'),
    ('HOVER < HOV_MIN or HOVER > HOV_MAX or thr >= CARRY * HOVER or now', 'thr >= CARRY * HOVER or now'),
    (' or thr >= CARRY * HOVER or now - E.alive', ' or now - E.alive'),
    ('math.max(E.hi, E.hs) - math.min(E.lo, E.hs) >= T_DROP', 'false'),
    ('else E.lo = math.min(E.lo, E.hs); E.hi', 'else E.hi'),
    ('math.min(E.lo, E.hs); E.hi = math.max(E.hi, E.hs) end', 'math.min(E.lo, E.hs) end'),
    ('T_DROP, T_MS, SMOOTH_MS = 0.2, 1500', 'T_DROP, T_MS, SMOOTH_MS = 0.3, 1000'),
    ('local ok = arming:disarm()', 'local ok = true'),
    ('stop and END_LEAN or', ''),
    ('auto and not E.ending', 'auto'),
    ('then auto = false end', 'then end'),
]
with tempfile.TemporaryDirectory() as d:
    def one(i):
        a, b = M[i]; assert s.count(a) == 1, a; f = os.path.join(d, "m%02d.lua" % i); open(f, "w", encoding="utf-8").write(s.replace(a, b))
        r = subprocess.run(["texlua", "lua_test_landing_t452.lua", f.replace(os.sep, "/"), "lua/landing.lua"], cwd=H, capture_output=True, text=True, env=dict(os.environ, QUIT="1")); return a, b, next((l for l in r.stdout.splitlines() if " cases, " in l), "no result"), r.returncode
    R = list(ThreadPoolExecutor(14).map(one, range(len(M))))
for a, b, l, c in R: print("%-45s -> %-30s %s  %s" % (a, b or "(gone)", l, "noticed" if c else "NOT NOTICED"))
print("%d of %d noticed" % (sum(1 for r in R if r[3]), len(R)))
