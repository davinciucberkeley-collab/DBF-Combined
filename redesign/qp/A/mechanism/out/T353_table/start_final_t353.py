"""The judging rules as they stood when round FN6 started (2026-12-24 16:54). Kept only so that rulediff_t353.py can show which verdicts changed; do not use it for a result.
T-353: the results table of the final round. Splits the flights into those that count against the limits (inside the flight card) and named information groups, and writes both.
usage: python -B -I final_t353.py <round> [prefix pattern]   -> final_<round>.json, final_<round>.md"""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import start_results_t353 as X, hover_t353 as Y
MASS = 1.981; CG_FWD = 24.0; ANG = 20.0      # ANG: wind angle off the heading at the transition, T-366
ROWS = [(2.02, 2.0, 1.22, 1.37, 15.45)]      # D-297, D-300: heaviest built mass kg, wind m/s at the hand (2 m) for a flight with a transition, flown entry thrust / weight from, to, lowest rest voltage of the pack at the forward transition
MASS_FLY = ROWS[-1][0]; WIND, LO, HI = ROWS[0][1:4]; WIND_HOVER = 3.0      # m/s at the hand, flights that stay in the hover (A-P8; was 4 until T-402)
MASS_STATIC = 2.00      # D-297: heaviest aircraft flown inside every limit with the fixed motor cap 0.94, used pack (T-379)
GUST8, HEAVIEST, SENSOR = "8 m/s gust, survive and land", "heaviest aircraft of the card", "airspeed sensor 10 % low or worse, or lost"
COUNTS = ("card", GUST8, HEAVIEST, SENSOR)      # these groups count: a miss is a fail. Every other group is information
def group(r):
    """r = result.json of the flight: what was flown, not what was typed (review T-355 M2)"""
    c = r["cfg"]; kv = dict(str(a).split("=", 1) for a in r.get("args", []) if "=" in str(a) and not str(a).startswith("P:")); wind = float(c.get("wind") or 0); cg = 1000 * float(c["cg_aft"]) if c.get("cg_aft") else float(kv.get("cg", CG_FWD))
    if r.get("estimator_ready") is not True: return "armed on the backup position estimator"      # T-403
    if (r.get("landing") or "off") != "all": return "landing script changed"
    if cg < CG_FWD - 1e-6: return "CG ahead of 24.0 mm"
    m = r["mass"]; heavy = m > MASS + 0.002; e = (r.get("entry") or {}).get("r_target"); row = next((x for x in ROWS if m <= x[0] + 1e-9 and wind <= (WIND_HOVER if e is None else x[1])), None)
    par = dict(str(a)[2:].split("=", 1) for a in r.get("args", []) if str(a).startswith("P:") and "=" in str(a))
    if m < MASS - 0.002: return "lighter aircraft"
    if kv.get("case") == "land" and 0 < wind < WIND_HOVER - 1e-9: return "hover landing in less wind than the card allows"      # T-400 B1
    if kv.get("case") == "land" and float(c.get("gust") or 0) > 2.4 and m <= MASS_FLY + 1e-9: return GUST8      # A-P8 asks for this one whatever the card's mean wind is; flown with the same wind at every height, 8 m/s at the aircraft
    if row is None: return "heavier than the card allows" if heavy else "wind over the card limit"
    lo, hi, v = row[2:]
    if heavy and e is not None and float(c.get("vrest") or 14.92) < v: return "pack not fresh enough for this mass"
    if e is not None and e > hi + 1e-9: return "entry thrust above the window"
    if e is not None and e < lo - 1e-9: return "entry thrust below the window"
    if e is not None and wind > 0 and abs((float(c.get("wind_from_deg") or 0) + 180) % 360 - 180) > ANG + 1e-6: return "transition wind over 20 deg off the heading"
    if wind > 0 and kv.get("prof", "0") != "1": return "wind the same at every height"      # T-392: the hand reading is at 2 m
    if "asfail" in kv or "asrtl" in kv or "aslow" in kv or float(par.get("SIM_ARSPD_FAIL", 0)) or float(par.get("SIM_ARSPD_RATIO", 2)) >= 2.4: return SENSOR
    return GUST8 if float(c.get("gust") or 0) > 2.4 else HEAVIEST if heavy else "card"
APART = {"farthest point, wind behind": "transition with the wind behind, forbidden by the flight card"}
def counting(limit): return limit not in APART      # these two fence rows are information; every other value of the same flights counts
def enough(C):
    """T-400 B1: a round is a result only with hover landings and transitions flown at the card's wind limits. C = [dict(case, wind)] of the counting flights"""
    return any(x["case"] == "land" and x["wind"] >= WIND_HOVER - 1e-9 for x in C) and any(x["case"] != "land" and x["wind"] >= WIND - 1e-9 for x in C)
def missing(planned, seen): return [t for t in planned if t not in seen]
def collect(pattern):
    d = [x for x in sorted(glob.glob(os.path.join(X.RUNS, pattern))) if os.path.isdir(x)]
    if not d: sys.exit("no run folder matches " + pattern)
    return d
def near(S, hov, thr=10.0):
    """every limit of the counting groups with less than thr % of room left, and every miss: (limit and phase, worst, limit value, margin %, run), smallest margin first"""
    o = [("%s, %s" % (s["limit"], s["phase"]), "%.3g %s" % (s["worst"], s["unit"].replace("-", "")), "%.4g" % s["lim"], s["margin"], s["run"]) for g in COUNTS for s in S.get(g, []) if counting(s["limit"]) and s["margin"] is not None and s["margin"] < thr]
    o += [("hover lean, hover only", "%.1f deg" % h["lean"], "%.4g" % h["limits"]["hover lean"], 100 * (1 - h["lean"] / h["limits"]["hover lean"]), h["run"]) for h in hov if h["lean"] > (1 - thr / 100) * h["limits"]["hover lean"]]
    return sorted(o, key=lambda x: x[3])
def header():
    return ("Wind: the mean of 60 s read by hand 2 m above the ground, at most %g m/s for a flight with a transition and %g m/s for a flight that stays in the hover. In every flight of this table the wind grows with height, except the hover-only runs and the 8 m/s gust, which have the same at every height as it meets the aircraft (log law, ground roughness 0.03 m, open grass, EST): x 1.38 at 10 m, 1.68 at 35 m, 1.77 at 50 m. "
            "Over rougher ground upwind the factor at 50 m is 2.07 (roughness 0.10 m), 2.55 (0.25 m, scattered trees and buildings) or 3.00 (0.40 m), and these flights then do not cover the same hand reading. Gusts: 0.26 x the hand reading, rms, plus the single gusts named in the run.") % (WIND, WIND_HOVER)
def md(S):
    out = ["| Limit | Phase | Worst | Limit value | Margin | Result | Worst run | Runs over |", "|---|---|---|---|---|---|---|---|"]
    for s in S: out.append("| %s | %s | %.3f %s | %.4g | %s | %s | %s | %d of %d |" % (s["limit"], s["phase"], s["worst"], s["unit"].replace("-", ""), s["lim"], "-" if s["margin"] is None else "%.1f %%" % s["margin"], s["result"], s["run"], s["over"], s["runs"]))
    return "\n".join(out)
if __name__ == "__main__":
    rd = sys.argv[1]; G = {}; skipped = []; hov = []; FL = []; D = collect(sys.argv[2] if len(sys.argv) > 2 else rd + "_*"); plan = os.path.join(H, "planned_%s.txt" % rd)
    planned = open(plan).read().split() if os.path.exists(plan) else None; lost = missing(planned, [os.path.basename(d) for d in D if os.path.exists(os.path.join(d, "result.json"))]) if planned else []      # PLAN=<file> in the run scripts writes the list
    for d in D:
        t = os.path.basename(d)
        if not os.path.exists(os.path.join(d, "result.json")): skipped.append((t, "no result file")); continue
        try:
            if os.path.exists(os.path.join(d, "case.fwd.csv")): o = X.one(t); q = X.load(d); g = group(q); G.setdefault(g, []).append(o); FL += [dict(case=str(q.get("case")), wind=float(q["cfg"].get("wind") or 0))] if g in COUNTS else []
            else: hov.append(Y.one(t))
        except Exception as e: skipped.append((t, repr(e)[:160]))
    S = {g: X.table(R) for g, R in G.items()}; land = [o for g in COUNTS for o in G.get(g, []) if o["touch"]]; ok = not skipped and not lost and planned is not None and enough(FL)
    json.dump(dict(round=rd, groups={g: [o["run"] for o in R] for g, R in G.items()}, tables=S, hover=hov, not_judged=skipped, never_flown=lost, planned=None if planned is None else len(planned), complete=ok, landings=len(land), fell=sum(o["touch"]["fell"] for o in land), runs=G), open(os.path.join(H, "final_%s.json" % rd), "w"), indent=0)
    L = ["Flights: %s planned, %d judged, %d never flown, %d not judged. %s" % ("no list of" if planned is None else len(planned), sum(map(len, G.values())) + len(hov), len(lost), len(skipped), "Complete." if ok else "**NOT COMPLETE: this table is not a result.**"), "", header(), ""]
    for g in COUNTS:
        if g in G: L += ["## %s: %d flights, every limit counts" % ("Inside the flight card" if g == "card" else g[0].upper() + g[1:], len(G[g])), "", md([s for s in S[g] if counting(s["limit"])]), ""]
    med = [(x[2], o["run"]) for g in COUNTS for o in G.get(g, []) for x in o["values"] if x[1] == "stall margin in the turns, median"]; trips = [o["run"] for g in COUNTS for o in G.get(g, []) for x in o["values"] if x[1] == "airspeed guard takes out a good sensor" and x[2]]; ng = sum(x[1] == "airspeed guard takes out a good sensor" for g in COUNTS for o in G.get(g, []) for x in o["values"])
    L += ["Turns: 1.24 x stall at the flown bank is 1.3 x stall in level flight carried to 25 deg of bank; the line used is %.2f (T-390, D-300). Flights under 1.24: %d of %d%s." % (X.TURN, sum(m < 1.24 for m, _ in med), len(med), ", lowest %.3f (%s)" % min(med) if med else ""), "Airspeed guard with a good sensor: %d false trips in %d flights%s." % (len(trips), ng, " (%s)" % ", ".join(trips) if trips else ""), ""]
    for k, why in APART.items():
        beh = [s for g in COUNTS for s in S.get(g, []) if s["limit"] == k]
        if beh: L += ["## Information: %s (farthest point only; every other value of these flights is in the tables above)" % why, "", md(beh), ""]
    for g in sorted(k for k in G if k not in COUNTS): L += ["## Information: %s (%s)" % (g, ", ".join(o["run"] for o in G[g])), "", md([s for s in S[g] if s["over"] or s["result"] != "pass"]) if any(s["over"] or s["result"] != "pass" for s in S[g]) else "All limits met.", ""]
    L += ["## Hover only: %d runs" % len(hov), "", "| Run | Wind | Gust | Lean, deg | Limit | Highest output | 0.85 or more, s | Full, s | Result |", "|---|---|---|---|---|---|---|---|---|"] + ["| %s | %.0f | %.0f | %.1f | %.0f | %.3f | %.2f | %.2f | %s |" % (o["run"], o["wind"], o["gust"], o["lean"], o["limits"]["hover lean"], o["peak"], o["ge85"], o["full"], "; ".join(o["fails"]) or "pass") for o in hov]
    L += ["", "## Every margin under 10 %", "", "| Limit | Worst | Limit value | Margin | Run |", "|---|---|---|---|---|"] + ["| %s | %s | %s | %.1f %%%s | %s |" % (*x[:3], x[3], " **miss**" if x[3] < 0 else " thin" if x[3] < 5 else "", x[4]) for x in near(S, hov)]
    L += ["", "Radius fence off on purpose (straight test legs), farthest point not judged: " + (", ".join(o["run"] for R in G.values() for o in R if o["fence"] != "on") or "none") + ".", "Not judged: " + ("; ".join("%s (%s)" % x for x in skipped) or "none") + ". Planned and never flown: " + (", ".join(lost) or "none") + "."]
    open(os.path.join(H, "final_%s.md" % rd), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("\n".join(L))
