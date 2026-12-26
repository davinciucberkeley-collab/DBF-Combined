"""T-430: judges a round together with its supplement, with final_t353.py exactly as signed (the file on disk is not touched, its md5 stays that of the round log).
Two differences, no judging rule among them: (1) pick() in final_t353.py has the round name FN6 written into it (T-405); here the name comes from the first argument. (2) The rules R32 and R33 (review T-429, both stricter) came after round FN7 and before its supplement. So the fingerprint in the log of FN7 has to be the signed one of that round (AT_START), the one in the log of the supplement that of the files on disk; any other change is still reported as "CHANGED".
usage: python -B -I final_supplement.py FN7 --add=T430h_ --swap=T430v_ --name=FN7b   -> final_FN7b.json, final_FN7b.md"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); P = os.path.join(H, "final_t353.py")
AT_START = {"results_t353.py:1638994d", "final_t353.py:056ad74d", "hover_t353.py:89af2daf"}      # log of FN7, line 2; copies: before432_*.py
def changed(log, now):
    """names of the judging scripts that are not those of a round log: every "judge" line must be the signed one of FN7 or the files on disk, and the disk must be in there once (the supplement)"""
    import re
    L = [set(m.split()) for m in re.findall(r"(?m)^judge (.*)$", log or "")]; now = set(now.split())
    if not L: return "no fingerprint of the judging rules in the round log"
    if now not in L: return "files on disk are not those of the supplement"
    return "" if all(x in (now, AT_START) for x in L) else "a round log has another fingerprint"
def source(rd):
    s = open(P, encoding="utf-8").read(); a, b = 'pre = ("FN6_",)', 'n.startswith("FN6_") and n[4:] in sw'
    assert s.count(a) == 1 and s.count(b) == 1, "pick() in final_t353.py is not the one of T-405"
    c, d = "def rules_changed(log):\n", '"unchanged" if not rules_changed(log)'; assert s.count(c) == 1 and s.count(d) == 1
    s = s.replace(c, "def rules_changed(log):\n    import final_supplement; return final_supplement.changed(log, rules_md5())\ndef rules_changed_old(log):\n").replace(d, '"R32 and R33 added after FN7, both stricter (T-429); every flight here is judged with them" if not rules_changed(log)')
    return s.replace(a, 'pre = ("%s_",)' % rd).replace(b, 'n.startswith("%s_") and n[%d:] in sw' % (rd, len(rd) + 1))
if __name__ == "__main__":
    s = source(sys.argv[1]); sys.argv[0] = P; exec(compile(s, P, "exec"), {"__name__": "__main__", "__file__": P})
