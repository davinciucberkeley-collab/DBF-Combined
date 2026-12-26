"""T-423 F8: runs lua/entry.lua in a Lua interpreter against a stand-in for the autopilot (sitl/lua_test_entry.lua). Needs texlua (part of the LaTeX installation on this laptop) or lua 5.3+."""
import os, re, shutil, subprocess, unittest
S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "sitl")); LUA = shutil.which("texlua") or shutil.which("lua") or shutil.which("texlua", path=os.path.expandvars(r"%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64"))
class Runs(unittest.TestCase):
    @unittest.skipUnless(LUA, "no Lua interpreter on this computer")
    def test_every_case(self):
        o = subprocess.run([LUA, "lua_test_entry.lua", os.environ.get("ENTRY_LUA", "lua/entry.lua")], cwd=S, capture_output=True, text=True).stdout.splitlines()
        self.assertRegex(o[-1] if o else "", r"^\d+ cases$"); self.assertEqual([x for x in o if x.startswith("FAIL")], []); self.assertGreater(sum(x.startswith("ok") for x in o), 60)      # 63 cases since T-430, the early break-off included
    @unittest.skipUnless(LUA, "no Lua interpreter on this computer")
    def test_gps_part_of_the_landing_script(self):      # T-428: landing.lua part 6
        o = subprocess.run([LUA, "lua_test_landing_gps.lua", os.environ.get("LANDING_LUA", "lua/landing.lua")], cwd=S, capture_output=True, text=True).stdout.splitlines()
        self.assertRegex(o[-1] if o else "", r"^\d+ cases, 0 failed$")
    def test_the_written_out_value_is_the_one_of_the_parameter_file(self):      # T-431 F1
        A = open(os.path.join(S, "..", "A.param"), encoding="utf-8").read(); L = open(os.path.join(S, os.environ.get("ENTRY_LUA", "lua/entry.lua")), encoding="utf-8").read()
        self.assertEqual(float(re.search(r"(?m)^Q_TAILSIT_ANG_VT[, ]+(\S+)", A).group(1)), float(re.search(r"(?m)^local SOFT_0\s*= (\S+)", L).group(1)))
if __name__ == "__main__": unittest.main()
