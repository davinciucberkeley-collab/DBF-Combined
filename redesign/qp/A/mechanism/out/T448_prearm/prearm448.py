"""T-448: what the forced arm of the simulator runner may have hidden. Reads the messages of every flight of round FN7b and of T-435 to T-437 (runs/<tag>/result.json, all messages with their time) and the scripts each flight had on its card.  python -B prearm448.py   (20 s)   -> prearm448.txt, prearm448.json"""
import collections, glob, hashlib, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "..", "..", ".."); RUNS = os.path.join(A, "sitl", "runs"); S3 = ("landing.lua", "entry.lua", "spin_cap.lua")
START = {"landing.lua": "landing.lua loaded", "entry.lua": "entry.lua loaded", "spin_cap.lua": "spin_cap.lua loaded"}; ERR = re.compile(r"Lua:|Scripting|[Oo]ut of memory|not enough memory|STOPPED|exceeded|insufficient", 0)
names = os.listdir(RUNS); G = collections.OrderedDict()
G["FN7b"] = json.load(open(os.path.join(H, "tags448.json")))["tags"]
for k, p in (("T-435, 84 + 15 flights", ("T435_", "T435v_")), ("T-435, trials", ("T435a_", "T435t_", "T435u_")), ("T-436 / T-437, 44 flights", ("T436_",)), ("T-436, trials", ("T436s_", "T436t_"))):
    G[k] = sorted(n for n in names if n.startswith(p) and os.path.isdir(os.path.join(RUNS, n)))
def one(tag):
    d = os.path.join(RUNS, tag); f = os.path.join(d, "result.json")
    if not os.path.exists(f): return tag, None
    r = json.load(open(f)); ev = r["events"]; ta = r.get("marks", {}).get("t_armed"); ta = ta if ta is not None else next((t for t, s in ev if "Throttle armed" in s), None)
    card = {n: hashlib.md5(open(os.path.join(d, "scripts", n), "rb").read()).hexdigest()[:8] for n in S3 if os.path.exists(os.path.join(d, "scripts", n))}
    arm = next((t for t, s in ev if "Throttle armed" in s), ta)
    return tag, dict(card=card, start={n: sum(START[n] in s for t, s in ev) for n in S3}, err=[(t, s) for t, s in ev if ERR.search(s)], pre=[(t, s) for t, s in ev if "PreArm" in s or s.startswith("Arm:")], arm=arm, est=next((t for t, s in ev if "EKF3 active" in s), None), cap=[t for t, s in ev if s.startswith("spin_cap V")], end=ev[-1][0], args=r.get("args", []), last={n: max([t for t, s in ev if s.startswith(n)] or [None], key=lambda x: x or 0) for n in S3[:2]})
if __name__ == "__main__":
    out = open(os.path.join(H, "prearm448.txt"), "w", encoding="utf-8", newline="\n")
    def say(*a): print(*a); print(*a, file=out)
    D = {}
    with ThreadPoolExecutor(16) as ex: D = {g: dict(ex.map(one, t)) for g, t in G.items()}
    json.dump(D, open(os.path.join(H, "prearm448.json"), "w"), indent=0)
    for g, R in D.items():
        ok = {t: x for t, x in R.items() if x}; say("\n## %s: %d flights, %d without a result file %s" % (g, len(R), len(R) - len(ok), [t for t, x in R.items() if not x][:8]))
        for n in S3:
            say("%-13s on the card %d, start message %d; on the card without a start message: %s; not on the card: %s; versions %s" % (n, sum(n in x["card"] for x in ok.values()), sum(x["start"][n] > 0 for x in ok.values()), [t for t, x in ok.items() if n in x["card"] and not x["start"][n]] or "none", [t for t, x in ok.items() if n not in x["card"]] or "none", dict(collections.Counter(x["card"].get(n) for x in ok.values()))))
        say("script error or stop texts:", dict(collections.Counter(s for x in ok.values() for s in {re.sub(r"\d+\.\d+", "#", s) for t, s in x["err"]})) or "none", [t for t, x in ok.items() if x["err"]][:40])
        gap = [max([b - a for a, b in zip(x["cap"], x["cap"][1:] + [x["end"]])] or [999]) for x in ok.values()]; say("spin_cap text every 10 s: longest gap %.1f s, flights with a gap over 11 s: %d" % (max(gap or [0]), sum(q > 11 for q in gap)))
        c = collections.defaultdict(set); late = collections.defaultdict(set)
        for t, x in ok.items():
            for tt, s in x["pre"]: (c if x["arm"] is None or tt <= x["arm"] else late)[s].add(t)
        say("PreArm / Arm texts before arming:"); [say("  %4d flights  %s   e.g. %s" % (len(v), s, sorted(v)[0])) for s, v in sorted(c.items(), key=lambda q: -len(q[1]))]
        say("after arming or after the landing:"); [say("  %4d flights  %s   e.g. %s" % (len(v), s, sorted(v)[0])) for s, v in sorted(late.items(), key=lambda q: -len(q[1]))]
        say("last PreArm text %.1f to %.1f s, main estimator in use %.1f to %.1f s, armed %.1f to %.1f s" % tuple(f(q) for q in ([max([t for t, s in x["pre"] if t <= (x["arm"] or 1e9)] or [0]) for x in ok.values()] or [0], [x["est"] or 0 for x in ok.values()] or [0], [x["arm"] or 0 for x in ok.values()] or [0]) for f in (min, max)))
