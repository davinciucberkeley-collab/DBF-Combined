"""Does the autopilot load this Lua script? ArduPlane 4.7.3 allows 100 local variables at once in a function, the main part of the file included (MAXVARS in libraries/AP_Scripting/lua/src/lparser.c, tag Plane-4.7.3, read 2026-12-26; the development version allows 200, texlua on the PC too). A script over it is not loaded at all, and no stand-in test on the PC notices: the two flights T-446 of 2026-12-26 flew without their script for this reason.
python -B lua_limits.py [scripts]   (default: the three settled ones; 1 s; needs texluac). Exit 1 when one is over the limit or does not compile."""
import os, re, subprocess, sys
LIMIT = 100; H = os.path.dirname(os.path.abspath(__file__))
def most(path):
    """most local variables at once in any function of the file, and its first line (0 = main part)"""
    try: r = subprocess.run(["texluac", "-l", "-l", "-p", path], capture_output=True, text=True)
    except FileNotFoundError: raise SystemExit("texluac is missing (part of MiKTeX and TeX Live, sitl/TOOLCHAIN.md): without it nobody knows whether the autopilot will load the scripts, so nothing is flown")
    if r.returncode: raise SystemExit("%s does not compile: %s" % (path, r.stderr.strip()[:200]))
    best = (0, 0)
    for part in re.split(r"\n(?=(?:main|function) <)", "\n" + r.stdout):
        head = re.match(r"\s*(?:main|function) <[^\n]*:(\d+),\d+>", part); body = re.search(r"locals \(\d+\) for [^\n]*\n((?:\s+\d+\s+\S+\s+\d+\s+\d+\n?)*)", part)
        if not head or not body: continue
        L = [(int(l.split()[-2]), int(l.split()[-1])) for l in body.group(1).splitlines() if l.strip()]
        best = max(best, (max([1 + sum(1 for s, e in L[:i] if e >= x) for i, (x, _) in enumerate(L)] or [0]), int(head.group(1))))      # e >= x and not e > x: a variable that is never used ends where the next one starts (review T-447, F10); can count too many, never too few
    return best
if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:] or [os.path.join(H, "lua", n) for n in ("landing.lua", "entry.lua", "spin_cap.lua")]:
        n, line = most(f); bad += n > LIMIT; print("%-28s %3d of %d local variables at once (%s)  %s" % (os.path.basename(f), n, LIMIT, "main part" if line == 0 else "function at line %d" % line, "ok" if n <= LIMIT else "NOT LOADED BY THE AUTOPILOT"))
    sys.exit(1 if bad else 0)
