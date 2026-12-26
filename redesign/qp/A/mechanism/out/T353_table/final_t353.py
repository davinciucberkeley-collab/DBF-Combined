"""T-353: the results table of the final round. Splits the flights into those that count against the limits (inside the flight card) and named information groups, and writes both.
usage: python -B -I final_t353.py <round> [prefix pattern]   -> final_<round>.json, final_<round>.md"""
import glob, hashlib, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import results_t353 as X, hover_t353 as Y
MASS = 1.981; CG_FWD = 24.0; ANG = 20.0      # ANG: wind angle off the heading at the transition, T-366
ROWS = [(2.02, 2.0, 1.22, 1.37, 15.45)]      # D-297, D-300: heaviest built mass kg, wind m/s at the hand (2 m) for a flight with a transition, flown entry thrust / weight from, to, lowest rest voltage of the pack at the forward transition
MASS_FLY = ROWS[-1][0]; WIND, LO, HI = ROWS[0][1:4]; WIND_HOVER = 3.0      # m/s at the hand, flights that stay in the hover (A-P8; was 4 until T-402)
STICK = 0.0       # s after the switch to CRUISE at which the simulated pilot centres the throttle stick, "card" key STK; 99 = only before the next hover (T-418)
SCRIPT = False    # "card" key ENT=1: entry.lua flies the forward transition (T-421, D-307); a flight with the thrust set by hand then does not count
FRESH = None      # V: with FP= in the "card" line every forward transition needs a pack of this rest voltage, not only above MASS (T-412, D-304)
FIRST = (ROWS, WIND_HOVER); LIGHTEST = 1.85      # kg: the lightest aircraft that is flown (T-404 M3)
def set_card(log):
    """T-408 B5: the round script writes the limits it flew with into its log ("card HOV=.. HW=.. LO=.. HI=.. MF=.."). They are read from there, so that the judge and the flights cannot differ. Without that line: the values above"""
    global ROWS, MASS_FLY, WIND, LO, HI, WIND_HOVER, FRESH, STICK, SCRIPT
    m = re.search(r"(?m)^card (.*)$", log or ""); ROWS, WIND_HOVER = FIRST; FRESH = None; STICK = 0.0; SCRIPT = False
    if m: k = {a: float(b) for a, b in (x.split("=") for x in m.group(1).split())}; ROWS = [(k["MF"], k["HW"], k["LO"], k["HI"], FIRST[0][0][4])]; WIND_HOVER = k["HOV"]; FRESH = k.get("FP"); STICK = k.get("STK", 0.0); SCRIPT = k.get("ENT", 0) == 1
    MASS_FLY = ROWS[-1][0]; WIND, LO, HI = ROWS[0][1:4]
MASS_STATIC = 2.00      # D-297: heaviest aircraft flown inside every limit with the fixed motor cap 0.94, used pack (T-379)
GUST8, HEAVIEST, SENSOR = "8 m/s gust, survive and land", "heaviest aircraft of the card", "airspeed sensor 10 % low or worse, or lost"
LIGHT = "lighter aircraft"      # T-404 M3, T-408 m4: a lighter aircraft leans more in the same wind, and it can come out lighter than predicted. Every kind of flight counts
COUNTS = ("card", GUST8, HEAVIEST, LIGHT, SENSOR)      # these groups count: a miss is a fail. Every other group is information
def group(r):
    """r = result.json of the flight: what was flown, not what was typed (review T-355 M2)"""
    c = r["cfg"]; kv = dict(str(a).split("=", 1) for a in r.get("args", []) if "=" in str(a) and not str(a).startswith("P:")); wind = float(c.get("wind") or 0); cg = 1000 * float(c["cg_aft"]) if c.get("cg_aft") else float(kv.get("cg", CG_FWD))
    if r.get("estimator_ready") is not True: return "armed on the backup position estimator"      # T-403
    if (r.get("landing") or "off") != "all": return "landing script changed"
    if cg < CG_FWD - 1e-6: return "CG ahead of 24.0 mm"
    m = r["mass"]; heavy = m > MASS + 0.002; e = (r.get("entry") or {}).get("r_target"); row = next((x for x in ROWS if m <= x[0] + 1e-9 and wind <= (WIND_HOVER if e is None else x[1])), None)
    par = dict(str(a)[2:].split("=", 1) for a in r.get("args", []) if str(a).startswith("P:") and "=" in str(a))
    if m < LIGHTEST - 0.002: return "lighter than the card expects"
    if kv.get("case") == "land" and float(c.get("gust") or 0) > 2.4 and m <= MASS_FLY + 1e-9: return GUST8      # A-P8 asks for this one whatever the card's mean wind is; flown with the same wind at every height, 8 m/s at the aircraft
    if row is None: return "heavier than the card allows" if heavy else "wind over the card limit"
    lo, hi, v = row[2:]
    if heavy and e is not None and float(c.get("vrest") or 14.92) < v: return "pack not fresh enough for this mass"
    if FRESH and e is not None and float(c.get("vrest") or 14.92) < FRESH: return "pack not fresh enough"
    if SCRIPT and e is not None and kv.get("entry") != "script": return "thrust set by hand"
    if e is not None and e > hi + 1e-9: return "entry thrust above the window"
    if e is not None and e < lo - 1e-9: return "entry thrust below the window"
    if e is not None and wind > 0 and abs((float(c.get("wind_from_deg") or 0) + 180) % 360 - 180) > ANG + 1e-6: return "transition wind over 20 deg off the heading"
    if wind > 0 and kv.get("prof", "0") != "1": return "wind the same at every height"      # T-392: the hand reading is at 2 m
    if "asfail" in kv or "asrtl" in kv or "aslow" in kv or float(par.get("SIM_ARSPD_FAIL", 0)) or float(par.get("SIM_ARSPD_RATIO", 2)) >= 2.4: return SENSOR
    return GUST8 if float(c.get("gust") or 0) > 2.4 else HEAVIEST if heavy else LIGHT if m < MASS - 0.002 else "card"
APART = {"farthest point, wind behind": "transition with the wind behind, forbidden by the flight card"}
LIFT = {"lift coefficient at the switch to cruise": "the line as it stood when round FN6 started. The simulated wing gives less lift once it has stalled, so this line cannot show a stall (review T-404 M4). Judged instead: angle of attack, speed and height lost"}
FAULT = ("dead airspeed sensor answered", "lowest height in forward flight", "farthest point after a failsafe", "farthest point, breach on purpose", "landed", "log after contact", "fell over", "lean after contact", "sink at touchdown", "side speed, belly to back", "side speed, along the span", "height reached", "hand-over completed", "airspeed", "highest point", "height lost after the switch to cruise", "flies again after the landing")      # T-404 M5, T-408 B4, T-410 S2, T-429 M1 / M4: what still counts after the sensor died or landing.lua answered a wrong one
HOVER_BACK = ("motor at full", "motor >= 0.85, motors steer", "hover lean")      # T-410: the hover does not use the airspeed sensor, so on the way back these count in every flight
def pack_wrong(G):
    """T-417 T6: with FP= every forward transition of the plan has the fresh pack; a flight without it is a fault of the list, not information. With ENT=1 the same for a transition without entry.lua"""
    return any(R for g, R in G.items() if g.startswith(("pack not fresh enough", "thrust set by hand")))
def counting(limit, group=None): return limit not in APART and limit not in LIFT      # in the group SENSOR sensor_view() has already taken out what does not count
def fault_seen(r):
    """T-408 B4, T-410 S5: from here on only the short list counts: the sensor died (not: the script answered; full throttle until the answer is what a dead sensor does) or, if it only reads wrong, landing.lua answered. None = nobody answered: every line counts to the end"""
    g = X.guard_at(r); t = (r.get("marks") or {}).get("t_asfail"); return None if g is None else min(g, t) if t is not None else g
def sensor_view(tag, r, o):
    """a flight with a broken airspeed sensor: every line up to fault_seen(), afterwards the lines of FAULT. The other lines of the time after it stay in o["after_fault"] (information)"""
    t = fault_seen(r); o["silent"] = X.guard_at(r) is None; o["after_fault"] = []
    if t is not None:
        b = X.one(tag, until=t)["values"]; mk = r.get("marks") or {}; young = t - (mk.get("t_fbwa") or t) < X.LIM["time to 1.3 Vs"][0]
        keep = lambda v: v[1] in FAULT or (v[0] == "return" and v[1] in HOVER_BACK)
        o["after_fault"] = [v for v in o["values"] if not keep(v)]; o["values"] = [v for v in o["values"] if keep(v)] + [v for v in b if v[1] not in FAULT and v[1] != "a turn was flown" and not (v[1] == "time to 1.3 Vs" and v[2] != v[2] and young)]
        o["fails"] = [(n, k, round(x, 3)) for n, k, x in o["values"] if X.bad(k, x)]
    return o
def judge(tag):
    """(group, values and misses) of one flight"""
    q = X.load(os.path.join(X.RUNS, tag)); o = X.one(tag); g = group(q); return g, sensor_view(tag, q, o) if g == SENSOR else o
RULES = ("results_t353.py", "final_t353.py", "hover_t353.py")
def rules_md5(): return " ".join("%s:%s" % (f, hashlib.md5(open(os.path.join(H, f), "rb").read()).hexdigest()[:8]) for f in RULES)
def rules_changed(log):
    """T-408 M4: the judging scripts against their fingerprint at the start of the round ("" = the same)"""
    m = re.search(r"(?m)^judge (.*)$", log or "")
    if not m: return "no fingerprint of the judging rules in the round log"
    old = set(m.group(1).split()); return ", ".join(x.split(":")[0] for x in rules_md5().split() if x not in old)
def lift_share(deg):
    """T-408 M5: lift of the simulated wing at this angle, as a share of the most it can give"""
    sys.path.insert(0, os.path.join(X.H, "..", "..", "..", "sitl")); import a_aero as A
    def lift(d): a = math.radians(d); V = 16.0; f = A.airframe(V * math.cos(a), 0, V * math.sin(a), 0, 0, 0, 0, 0)[0]; return f[0] * math.sin(a) - f[2] * math.cos(a)
    return lift(deg) / max(lift(k / 20) for k in range(160, 320))
def not_flown_right(planned, G, log):
    """T-404 M6: planned flights that were stopped before the start (estimator not ready) or did not end with exit 0 in the round log"""
    e = {}; o = []
    for x in log.splitlines():
        w = x.split()
        if len(w) > 2 and w[1] == "exit": e[w[0]] = w[2]
    bad = {f["run"] for f in G.get("armed on the backup position estimator", [])}
    for t in planned:
        if t in bad: o.append("%s (armed on the backup position estimator)" % t)
        elif e.get(t) != "0": o.append("%s (%s)" % (t, "exit " + e[t] if t in e else "no exit in the round log"))
    return o
def finished(log):
    """T-407: the plan file only lists flights that were started; the last line of the round script says whether all of them were"""
    return "ALL DONE, files unchanged" in log and "STOPPED" not in log
def enough(C):
    """T-400 B1: a round is a result only with hover landings and transitions flown at the card's wind limits. C = [dict(case, wind)] of the counting flights"""
    return any(x["case"] == "land" and x["wind"] >= WIND_HOVER - 1e-9 for x in C) and any(x["case"] not in ("land", "hdrift", "takeoff") and x["wind"] >= WIND - 1e-9 for x in C)
def missing(planned, seen): return [t for t in planned if t not in seen]
def pick(names, add=(), swap=None):
    """T-405: the flights of the round, the supplement (add: prefixes), and with swap=<prefix> the same flights on a changed file in place of the originals. A flight with no replacement stays"""
    pre = ("FN6_",) + tuple(add); sw = {n[len(swap):] for n in names if n.startswith(swap)} if swap else set()
    return [n for n in names if (n.startswith(pre) and not (n.startswith("FN6_") and n[4:] in sw)) or (swap and n.startswith(swap))]
def collect(pattern):
    d = [x for x in sorted(glob.glob(os.path.join(X.RUNS, pattern))) if os.path.isdir(x)]
    if not d: sys.exit("no run folder matches " + pattern)
    return d
def near(S, hov, thr=10.0):
    """every limit of the counting groups with less than thr % of room left, and every miss: (limit and phase, worst, limit value, margin %, run), smallest margin first"""
    o = [("%s, %s" % (s["limit"], s["phase"]), "%.3g %s" % (s["worst"], s["unit"].replace("-", "")), "%.4g" % s["lim"], s["margin"], s["run"]) for g in COUNTS for s in S.get(g, []) if counting(s["limit"], g) and s["margin"] is not None and s["margin"] < thr]
    o += [("hover lean, hover only", "%.1f deg" % h["lean"], "%.4g" % h["limits"]["hover lean"], 100 * (1 - h["lean"] / h["limits"]["hover lean"]), h["run"]) for h in hov if h["lean"] > (1 - thr / 100) * h["limits"]["hover lean"]]
    return sorted(o, key=lambda x: x[3])
def header():
    return ("Wind: the mean of 60 s read by hand 2 m above the ground, at most %g m/s for a flight with a transition and %g m/s for a flight that stays in the hover. In every flight of this table the wind grows with height, except the hover-only runs and the 8 m/s gust, which have the same at every height as it meets the aircraft (log law, ground roughness 0.03 m, open grass, EST): x 1.38 at 10 m, 1.68 at 35 m, 1.77 at 50 m. "
            "Over rougher ground upwind the factor at 50 m is 2.07 (roughness 0.10 m), 2.55 (0.25 m, scattered trees and buildings) or 3.00 (0.40 m), and these flights then do not cover the same hand reading. Gusts: 0.26 x the hand reading, rms, plus the single gusts named in the run. "
            + ("The script entry.lua sets the thrust of the forward transition and changes the modes; the simulated pilot moves one switch when it reports ready and leaves the throttle stick centred until the landing." if SCRIPT else "The simulated pilot is assumed to switch to CRUISE 1.0 s after the hand-over and to centre the throttle stick %s; flights that try another timing carry it in their name.")) % ((WIND, WIND_HOVER) if SCRIPT else (WIND, WIND_HOVER, "in the same moment" if STICK == 0 else "only before the next hover" if STICK >= 99 else "%g s after the switch to CRUISE" % STICK))
def md(S):
    out = ["| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |", "|---|---|---|---|---|---|---|---|"]
    for s in S: out.append("| %s | %s | %.3f %s | %.4g | %s | %s | %s | %d of %d |" % (s["limit"], s["phase"], s["worst"], s["unit"].replace("-", ""), s["lim"], "-" if s["margin"] is None else "%.1f %%" % s["margin"], s["result"], s["run"], s["over"], s["runs"]))
    return "\n".join(out)
if __name__ == "__main__":
    opt = {a[2:].split("=", 1)[0]: a.split("=", 1)[1].split(",") for a in sys.argv[1:] if a.startswith("--")}; sys.argv = [a for a in sys.argv if not a.startswith("--")]      # --add=T405h_,T405c_  --swap=T405v_  --name=FN6b : the round with its supplement
    rd = sys.argv[1]; G = {}; skipped = []; hov = []; FL = []; D = collect(sys.argv[2] if len(sys.argv) > 2 else rd + "_*"); plan = os.path.join(H, "planned_%s.txt" % rd); logs = [rd]; full = os.path.join(H, "expected_%s.txt" % rd); plan = full if os.path.exists(full) else plan      # T-408 m5: expected_ is written before the first flight
    planned = open(plan).read().split() if os.path.exists(plan) else None
    if opt:
        ad = opt.get("add", []); sw = opt.get("swap", [None])[0]; ex = [p for p in ad + [sw] if p]; logs += sorted({p.split("_")[0].rstrip("vhc") for p in ex}); planned = pick(sorted(set(planned + [t for r2 in logs[1:] for t in open(os.path.join(H, "planned_%s.txt" % r2)).read().split()])), ad, sw)
        D = [os.path.join(X.RUNS, t) for t in planned if os.path.isdir(os.path.join(X.RUNS, t))]; rd = opt["name"][0]
    lost = missing(planned, [os.path.basename(d) for d in D if os.path.exists(os.path.join(d, "result.json"))]) if planned else []      # PLAN=<file> in the run scripts writes the list
    lp = [os.path.join(H, "..", "T336_sims", "sitl_%s.log" % x) for x in logs]; log = "\n".join(open(p, encoding="utf-8", errors="replace").read() for p in lp if os.path.exists(p)); set_card(log)
    for d in D:
        t = os.path.basename(d)
        if not os.path.exists(os.path.join(d, "result.json")): skipped.append((t, "no result file")); continue
        try:
            if os.path.exists(os.path.join(d, "case.fwd.csv")): q = X.load(d); g, o = judge(t); G.setdefault(g, []).append(o); FL += [dict(case=str(q.get("case")), wind=float(q["cfg"].get("wind") or 0))] if g in COUNTS else []
            else: hov.append(Y.one(t))
        except Exception as e: skipped.append((t, repr(e)[:160]))
    S = {g: X.table(R) for g, R in G.items()}
    for g, R in G.items():
        for o in R: o["not_counted"] = [f for f in o["fails"] if not counting(f[1], g)]; o["fails"] = [f for f in o["fails"] if counting(f[1], g)]
    land = [o for g in COUNTS for o in G.get(g, []) if o["touch"]]; wrong = not_flown_right(planned or [], G, log); end = finished(open(lp[0], encoding="utf-8", errors="replace").read()) if os.path.exists(lp[0]) else False; ok = end and not skipped and not lost and not wrong and bool(planned) and enough(FL) and not rules_changed(log) and not (FRESH and pack_wrong(G))
    json.dump(dict(round=rd, groups={g: [o["run"] for o in R] for g, R in G.items()}, tables=S, hover=hov, not_judged=skipped, never_flown=lost, flown_wrong=wrong, planned=None if planned is None else len(planned), complete=ok, landings=len(land), fell=sum(o["touch"]["fell"] for o in land), runs=G), open(os.path.join(H, "final_%s.json" % rd), "w"), indent=0)
    L = ["Flights: %s planned, %d judged, %d never flown, %d not judged, %d not flown right. %s" % ("no list of" if planned is None else len(planned), sum(map(len, G.values())) + len(hov), len(lost), len(skipped), len(wrong), "Complete." if ok else "**ROUND STOPPED BEFORE ITS END OR FILES CHANGED: this table is not a result.**" if not end else "**NOT COMPLETE: this table is not a result.**"), "Limits of this round: hand wind %g m/s with a transition, %g m/s in the hover; entry thrust %g to %g x weight; %g to %g kg. Judging scripts since the start of the round: %s." % (WIND, WIND_HOVER, LO, HI, LIGHTEST, MASS_FLY, "unchanged" if not rules_changed(log) else "CHANGED or not known (%s)" % rules_changed(log)), "", header(), ""]
    for g in COUNTS:
        if g in G: L += ["## %s: %d flights, %s" % ("Inside the flight card" if g == "card" else g[0].upper() + g[1:], len(G[g]), "every limit counts until the sensor has died or landing.lua has answered, afterwards those of the short list" if g == SENSOR else "every limit counts"), "", md([s for s in S[g] if counting(s["limit"], g)]), ""]
    med = [(x[2], o["run"]) for g in COUNTS for o in G.get(g, []) for x in o["values"] if x[1] == "stall margin in the turns, median"]; trips = [o["run"] for g in COUNTS for o in G.get(g, []) for x in o["values"] if x[1] == "airspeed guard takes out a good sensor" and x[2]]; ng = sum(x[1] == "airspeed guard takes out a good sensor" for g in COUNTS for o in G.get(g, []) for x in o["values"])
    L += ["Turns: 1.24 x stall at the flown bank is 1.3 x stall in level flight carried to 25 deg of bank; the line used is %.2f (T-390, D-300). Flights under 1.24: %d of %d%s." % (X.TURN, sum(m < 1.24 for m, _ in med), len(med), ", lowest %.3f (%s)" % min(med) if med else ""), "Airspeed guard with a good sensor: %d false trips in %d flights%s." % (len(trips), ng, " (%s)" % ", ".join(trips) if trips else ""), ""]
    cr = [o["run"] for g in COUNTS for o in G.get(g, []) if o.get("crossed")]; back = [o["run"] for R in G.values() for o in R if X.backup_in_flight(X.load(os.path.join(X.RUNS, o["run"])))]
    L += ["Crossed the %g m fence after a failsafe: %d flights%s." % (X.FENCE, len(cr), " (%s)" % ", ".join(cr) if cr else ""), "Fell back to the backup position estimator in the air: %s." % (", ".join(back) or "none"), "Planned and not flown right: %s." % ("; ".join(wrong) or "none"), ""]
    if SENSOR in G: sl = [o["run"] for o in G[SENSOR] if o["silent"]]; L += ["Broken airspeed sensor, landing.lua did not answer (every limit counts to the end): %d of %d flights%s." % (len(sl), len(G[SENSOR]), " (%s)" % ", ".join(sl) if sl else ""), "", "## Information: the other lines in the flights with a broken airspeed sensor (worst value of the whole flight; up to the fault they count above)", "", md(X.table([dict(run=o["run"], values=[v for v in o["after_fault"] if v[1] not in LIFT]) for o in G[SENSOR]])), ""]
    an = [(x[2], o["run"]) for g in COUNTS for o in G.get(g, []) for x in o["values"] if x[1] == "angle of attack in forward flight" and x[2] <= 12.3]
    if an: L += ["Angle of attack: at %.2f deg (%s, the highest that passes) the simulated wing gives %.1f %% of its most lift. The room is small in lift even where it looks fair in degrees." % (max(an)[0], max(an)[1], 100 * lift_share(max(an)[0])), ""]
    for k, why in {**APART, **LIFT}.items():
        beh = [s for g in COUNTS for s in S.get(g, []) if s["limit"] == k]
        if beh: L += ["## Information: %s: %s" % (k, why), "", md(beh), ""]
    for g in sorted(k for k in G if k not in COUNTS): L += ["## Information: %s (%s)" % (g, ", ".join(o["run"] for o in G[g])), "", md([s for s in S[g] if s["over"] or s["result"] != "pass"]) if any(s["over"] or s["result"] != "pass" for s in S[g]) else "All limits met.", ""]
    L += ["## Hover only: %d runs" % len(hov), "", "| Run | Wind | Gust | Lean, deg | Limit | Highest output | 0.85 or more, s | Full, s | Result |", "|---|---|---|---|---|---|---|---|---|"] + ["| %s | %.0f | %.0f | %.1f | %.0f | %.3f | %.2f | %.2f | %s |" % (o["run"], o["wind"], o["gust"], o["lean"], o["limits"]["hover lean"], o["peak"], o["ge85"], o["full"], "; ".join(o["fails"]) or "pass") for o in hov]
    L += ["", "## Every margin under 10 %", "", "| Limit | Worst | Limit value | Margin | Run |", "|---|---|---|---|---|"] + ["| %s | %s | %s | %.1f %%%s | %s |" % (*x[:3], x[3], " **miss**" if x[3] < 0 else " thin" if x[3] < 5 else "", x[4]) for x in near(S, hov)]
    L += ["", "Radius fence off on purpose (straight test legs), farthest point not judged: " + (", ".join(o["run"] for R in G.values() for o in R if o["fence"] != "on") or "none") + ".", "Not judged: " + ("; ".join("%s (%s)" % x for x in skipped) or "none") + ". Planned and never flown: " + (", ".join(lost) or "none") + "."]
    open(os.path.join(H, "final_%s.md" % rd), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("\n".join(L))
