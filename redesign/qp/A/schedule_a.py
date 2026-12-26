"""Concept A schedule model (I2).  Reproduce: python -I schedule_a.py  (stdlib; prints markdown; writes nothing)
Every input is an EST except the cited ones.  Flight programme = H2 gates F01-F06 (team/H2/FLIGHT-TEST-PLAN.md s6 mornings: 2,5,4,3,5,3 = 22).
A morning is flown with p = P_FLY: the share of mornings under the wind limit of the flight card, airport records of Oakland and Concord, the lower of the two
(docs/audits/2026-12-24-T390-cruise-rule.md, D-300): 0.66 at 2.5 m/s (hover only, F01 and F02; was 4 m/s until T-402, D-301, and 3 m/s with 0.78 until T-405), 0.58 at 2.0 m/s (every flight with a transition, F03 to F06). It was 0.72 for all
(DECISION.md l.175, a K09-L basis). RFS wind not yet measured, WIND-RFS.md 0 of 3.  Booked mornings per week is the team's choice; RECESS (22-26 Mar) books +1."""
from datetime import date, timedelta as td
DEADLINE = date(2027, 4, 30)
GATES = [("F01 tethered hover", 2), ("F02 free hover + landing practice", 5), ("F03 fixed-wing tune", 4),
         ("F04 first transition + back-transition", 3), ("F05 round trips + landing practice", 5), ("F06 full missions", 3)]
P_FLY = [0.66, 0.66, 0.58, 0.58, 0.58, 0.58]      # per gate F01 to F06, EST
BOOKED = 5                         # mornings a week; was 4 (D-300: the lower wind limit costs flying days)
REPAIR_SET_H = 0.65 * (16 + 4 + 9)      # h to make one repair set: K09-L stages 4, 8 and 10 (fins and tubes, mounts, feet; team/G4/BUILD-STEPS.md s2) x 0.65, EST
REPAIR_DAYS, REDO = 11, 3          # crash loop after F04: 11 d (K09-L CR1 10.5 d rounded up, I2-R2) then F04 repeated (3 mornings)
RECESS = (date(2027, 3, 22), date(2027, 3, 26))
# --- team hours of a flight morning (T-411), all EST unless a source is named. Crew: FLIGHT-CARD-A names four roles; ground station and safety lead in one person gives three
CREW = 3
FIELD_H = dict(travel=1.0,         # both ways with loading; Richmond Field Station is 5.2 miles from campus in a straight line (knowledge/2026-12-24-sedan-trunk-and-faa.md), drive time EST
               setup=1.0,          # set-up, wind reading, range check, pre-flight list, packing up
               flying=2 * (18.6 + 20) / 60)   # two sorties with ground checks and 20 min turnaround (team/E2/ENERGY.md CALC-E2-TESTDAY, K09-L)
CHARGE_H = 2 * 59 / 60             # two packs one after the other on the one charger (59 min a pack, team/E2/ENERGY.md CL-E2-CHARGE-MIN, UNVERIFIED), two people present (BATTERY-SHEET-A); the logs are read while the packs charge
PAPER_H = 0.5                      # flight request and the report within 3 business days (team/H3/COMPLIANCE.md)
WAIT_H = 0.5                       # a morning that turns out too windy: read the wind, wait, go home
def flown_h(crew=CREW): return crew * sum(FIELD_H.values()) + 2 * CHARGE_H + PAPER_H
def lost_h(crew=CREW, seen_before=False): return 0.0 if seen_before else crew * (FIELD_H["travel"] + WAIT_H)
def week_h(booked, p, crew=CREW, seen_before=False): return booked * (p * flown_h(crew) + (1 - p) * lost_h(crew, seen_before))
# --- AM-037 (2026-11-23, T-103, D-248 or later): no fabrication before Jacobs reopens; orders from 1-4 Dec -------------------------
REOPEN = date(2027, 1, 19)         # spring instruction begins Tue 19 Jan 2027 (Registrar UCB_AcademicCalendar_2026-27_a11y.pdf, read 2026-11-23); Jacobs
                                   # makerspace access from 19 Jan to 14 May 2027, closed 13-15 Feb and 20-28 Mar (jacobsinstitute.berkeley.edu/making-at-jacobs/, read 2026-12-24)
CLOSED = [(date(2027, 2, 13), date(2027, 2, 15)), (date(2027, 3, 20), date(2027, 3, 28))]   # Jacobs closed (same page; review T-342 B3). 15 Feb is Presidents' Day
OFFSITE_H = 12.0                   # h of the build that need no shop: the checks before the first hover (weigh and balance, range check, settings), EST. They can fall on closed days; everything else waits
SPARES_READY = True                # the plan: one repair set (arms, cups, ribs, feet) is cut and printed before Sat 20 Mar and the repair is glued at workspace W. False: the repair waits for the shop
HOURS = dict(bench="TP-1/TP-2 stand build + prints + solder + campaign: 12 h EST (no source; was inside 'B0')",
             precut=8.5, b1=30.0, b2=14.5, checks=12.0)   # 8.5 / 30 / 14.5 / 12 h: SCHEDULE-A Basis (K09-L 82 h x 0.65 = 53 h, EST)
BENCH_H = 12.0
# Coupon tests, days as TEST-PLAN-O4B s1 states them (cures not counted; TP-13 to TP-18, TP-21, TP-22 have no stated duration, so they are NOT counted)
COUPON_DAYS = {"TP-3 + drop rig": 2.0, "TP-4": 1.0, "TP-5": 1.0, "TP-7": 1.5, "TP-8": 1.5, "TP-9": 0.5, "TP-10b": 0.5}
H_PER_DAY = 6.0                    # team hours in one test day, EST (the plan states days, not hours)
COUPON_H = sum(COUPON_DAYS.values()) * H_PER_DAY
ORDER_LAST = date(2027, 1, 8)      # last order date: 7 d lead (EST) puts parts in by 15 Jan (audit E4-7, double-check V2); Order 1 ON HOLD until early Jan 2027
RATE = 40.0                        # team hours per week: 4 people x 10 h per person at the minimum (Dillon, AM-458 D16, 2026-12-24); was 21 (20-22 h/wk EST)
MAIN_LEAD = 7                      # d, RMRC / Amazon 5-7 d (K09-L ORDER-PLAN), EST; Zoro / Carbonwebshop "-"
TP1_DONE = 3                       # d after REOPEN: TP-1 done and the main order placed, Fri 22 Jan 2027 (AM-458 D2: the TP-1 set is ordered first, the rest waits for TP-1), EST
def f01_start(rate=RATE, scale=1.0, main_after_bench=True, decided=TP1_DONE):
    """first tethered-hover Monday-or-later date. Hours are worked in sequence from REOPEN (team-hour limited);
    if main_after_bench (the plan since AM-458 D2) the build (B1-B3) cannot start before the bench decision + MAIN_LEAD."""
    bench_h = (BENCH_H + HOURS["precut"]) * scale
    build_h = (HOURS["b1"] + HOURS["b2"] + HOURS["checks"] + COUPON_H) * scale
    t_bench = REOPEN + td(days=round(7 * bench_h / rate))
    if main_after_bench:
        gng = REOPEN + td(days=max(decided, round(7 * BENCH_H * scale / rate)))      # TP-1 result; go / no-go of the whole bench campaign stays Fri 29 Jan 2027
        start = max(t_bench, gng + td(days=MAIN_LEAD))
        d = start + td(days=round(7 * build_h / rate))
    else:
        d = REOPEN + td(days=round(7 * (bench_h + build_h) / rate))
    return past_closures(d, OFFSITE_H * scale * 7 / rate)
def closed(d): return any(a <= d <= b for a, b in CLOSED)
def past_closures(end, offsite_days):
    """end of the build when shop work stops on closed days; up to `offsite_days` of closed days are used by work that needs no shop. A start of flights on a closed day moves behind it (15 Feb is a holiday)."""
    free = offsite_days; d = REOPEN
    while d < end:
        if closed(d):
            if free >= 1: free -= 1
            else: end += td(days=1)
        d += td(days=1)
    while closed(end): end += td(days=1)
    return end
def repair_end(d, spares):
    """REPAIR_DAYS of repair from day d; without a ready spares set the closed days do not count"""
    n = REPAIR_DAYS
    while n > 0:
        if spares or not closed(d): n -= 1
        d += td(days=1)
    return d
def rate(d, booked, p):
    wk_end = d + td(days=6)
    b = booked + (1 if RECESS[0] <= d <= RECESS[1] else 0)
    return b * p
def advance(d, need, booked, p):
    """date when `need` more flown mornings are done, starting at date d (Monday-based weekly rate, linear within week)"""
    while need > 0:
        r = rate(d, booked, p)
        if need <= r: return d + td(days=round(7 * need / r))
        need -= r; d += td(days=7)
    return d
def run(start, booked, p, crash, spares=None, gates=None, redo=REDO):
    d, out = start, []; spares = SPARES_READY if spares is None else spares
    for i, (name, n) in enumerate(gates or GATES):
        s = d; q = p[i] if isinstance(p, (list, tuple)) else p
        d = advance(d, n, booked, q)
        out.append((name, s, d))
        if crash and name.startswith("F04"):
            e = repair_end(d, spares); out.append(("CR1 crash repair", d, e)); d = e
            s = d; d = advance(d, redo, booked, q); out.append(("F04 redo", s, d))
    return out
def latest_start(booked, p, crash):
    s = date(2027, 2, 8)
    while run(s, booked, p, crash)[-1][2] > DEADLINE: s -= td(days=1)
    while run(s + td(days=1), booked, p, crash)[-1][2] <= DEADLINE: s += td(days=1)
    return s
if __name__ == "__main__":
    S = f01_start()
    print("Order 1 on hold until early January 2027; last order date", ORDER_LAST, "; go / no-go 2027-01-29")
    print("Coupon tests:", " + ".join(f"{k} {v:g}" for k, v in COUPON_DAYS.items()), f"= {sum(COUPON_DAYS.values()):g} days x {H_PER_DAY:g} h = {COUPON_H:g} h (EST)")
    print("Pre-AM-037 plan start of F01 was 2027-02-08 (fabrication in December).  AM-037 plan: fabrication from", REOPEN)
    print("F01 start, main order after TP-1 (plan):", f01_start(), "| everything ordered at once:", f01_start(main_after_bench=False), "| main order after 29 Jan:", f01_start(decided=10),
          "| 28 h/wk:", f01_start(rate=28), "| 21 h/wk (old plan):", f01_start(rate=21), "| hours x1.23 (66 h scale):", f01_start(scale=66/53))
    print("Plan start of F01 (first tethered hover week):", S)
    LAB = {0: "card (0.66 / 0.58)", 1: "0.72 (old)", 2: "0.45 (Oakland at 1.5 m/s) for F03 on"}; PS = [P_FLY, 0.72, [0.66, 0.66, 0.45, 0.45, 0.45, 0.45]]
    print("\n| Booked mornings/wk | p fly | Crash loop | F06 ends | Slack to 30 Apr (d) | Latest-safe F01 start |\n|---|---|---|---|---|---|")
    for booked in (3, 4, 5, 6):
        for i, p in enumerate(PS):
            for crash in (False, True):
                e = run(S, booked, p, crash)[-1][2]
                print(f"| {booked} | {LAB[i]} | {'yes' if crash else 'no'} | {e:%d %b} | {(DEADLINE-e).days:+d} | {latest_start(booked,p,crash):%d %b} |")
    print("\nBaseline (%d booked, card limits, one crash):" % BOOKED)
    for n, s, e in run(S, BOOKED, P_FLY, True): print(f"- {n}: {s:%d %b} - {e:%d %b}")
    def slack(st, b=BOOKED, p=P_FLY, c=True, sp=None): return (DEADLINE - run(st, b, p, c, sp)[-1][2]).days
    print("\nJacobs closures (13-15 Feb, 20-28 Mar): plan %+d d | repair waits for the shop %+d d | repair waits, 6 mornings a week %+d d | repair waits, everything ordered at once %+d d | plan, 6 mornings %+d d"
          % (slack(f01_start()), slack(f01_start(), sp=False), slack(f01_start(), b=6, sp=False), slack(f01_start(main_after_bench=False), sp=False), slack(f01_start(), b=6)))
    print("Main order arrives after 10 d: %+d d, after 14 d: %+d d" % tuple(slack(f01_start(decided=TP1_DONE + x)) for x in (3, 7)))
    print("\nTeam hours of a flight morning (EST): flown %.1f h with 3 people, %.1f h with 4; lost to wind %.1f h with 3 people, 0 if it is called off the evening before" % (flown_h(3), flown_h(4), lost_h(3)))
    print("| Booked a week | flown, F03 on | team h, F03 on | left of 40 h | team h, hover weeks | left of 40 h | mornings per person | F06 ends | slack | without a crash |\n|---|---|---|---|---|---|---|---|---|---|")
    for b in (2, 3, 4, 5):
        e = run(S, b, P_FLY, True)[-1][2]; e0 = run(S, b, P_FLY, False)[-1][2]; h, hh = week_h(b, .58), week_h(b, .66)
        print(f"| {b} | {b*.58:.1f} | {h:.0f} | {RATE-h:+.0f} | {hh:.0f} | {RATE-hh:+.0f} | {b*3/4:.1f} | {e:%d %b} | {(DEADLINE-e).days:+d} d | {e0:%d %b}, {(DEADLINE-e0).days:+d} d |")
    LEAN = [("F01 tethered hover", 2), ("F02 free hover + landing practice", 5), ("F03 fixed-wing tune", 3), ("F04 first transition + back-transition", 2), ("F05 round trips + landing practice", 3), ("F06 full missions", 2)]
    HALL = [1.0] + P_FLY[1:]; W25 = [0.66, 0.66, 0.58, 0.58, 0.66, 0.66]; ONCE = f01_start(main_after_bench=False)
    print("\n| Lever | 3 booked | 4 booked | 5 booked |\n|---|---|---|---|")
    for lab, st, p, g, rd in (("plan as written", S, P_FLY, GATES, REDO), ("A everything ordered at once, by 8 Jan", ONCE, P_FLY, GATES, REDO), ("B F03 and F04 merged (7 to 5 mornings)", S, P_FLY, [GATES[0], GATES[1], ("F03", 3), ("F04 t", 2)] + GATES[4:], REDO),
                              ("C F05 with 10 instead of 20 landings (5 to 3)", S, P_FLY, GATES[:4] + [("F05", 3), GATES[5]], REDO), ("D F06 two missions (3 to 2), F04 repeat 2 instead of 3", S, P_FLY, GATES[:5] + [("F06", 2)], 2),
                              ("E wind limit 2.5 m/s from F05, after the stall test", S, W25, GATES, REDO), ("F tethered hover F01 in a hall, no wind", S, HALL, GATES, REDO), ("B + C + D", S, P_FLY, LEAN, 2), ("B + C + D + E", S, W25, LEAN, 2), ("A + B + C + D + E", ONCE, W25, LEAN, 2)):
        r = [run(st, b, p, True, None, g, rd)[-1][2] for b in (3, 4, 5)]
        print("| %s | %s |" % (lab, " | ".join(f"{e:%d %b}, {(DEADLINE-e).days:+d} d" for e in r)))
    def lean(st, b): return (DEADLINE - run(st, b, P_FLY, True, None, LEAN, 2)[-1][2]).days
    last = lambda f: max(x for x in range(0, 40) if f(f01_start(decided=TP1_DONE + x - MAIN_LEAD)) >= 0)
    for lab, f in (("5 booked, as written", lambda st: slack(st)), ("4 booked, B + C + D", lambda st: lean(st, 4)), ("5 booked, B + C + D", lambda st: lean(st, 5))):
        print("Parts of the main order at the latest %d days after 22 Jan (%s): %s" % (last(f), lab, format(date(2027, 1, 22) + td(days=last(f)), "%d %b")))
    print("No crash, 3 booked, B + C + D: %+d d" % (DEADLINE - run(S, 3, P_FLY, False, None, LEAN, 2)[-1][2]).days)
    print("Team hours with windy mornings called off the evening before: 4 booked %.0f h (F03 on), %.0f h (hover weeks); 5 booked %.0f h, %.0f h; repair set %.0f h (EST)" % (week_h(4, .58, 3, True), week_h(4, .66, 3, True), week_h(5, .58, 3, True), week_h(5, .66, 3, True), REPAIR_SET_H))
    for lab, p in (("afternoon, transition limit 2.0 m/s", .12), ("afternoon, hover limit 2.5 m/s", .19), ("morning, transition limit", .58), ("morning, hover limit", .66)):
        print("%s: %.1f bookings and %.0f team hours per flown session" % (lab, 1 / p, week_h(1, p) / p))
    print("\nSlack by option / sensitivity (%d booked, card limits, one crash unless stated):" % BOOKED)
    for lab, st, b, p, c in (("plan: main order after TP-1 on 22 Jan", f01_start(), BOOKED, P_FLY, True),
                              ("everything ordered at once", f01_start(main_after_bench=False), BOOKED, P_FLY, True),
                              ("main order after 29 Jan", f01_start(decided=10), BOOKED, P_FLY, True),
                              ("4 mornings/wk", f01_start(), 4, P_FLY, True), ("6 mornings/wk", f01_start(), 6, P_FLY, True), ("3 mornings/wk", f01_start(), 3, P_FLY, True),
                              ("only 45 % of the mornings under the limit (F03 on)", f01_start(), BOOKED, PS[2], True), ("wind limit 2.5 m/s after TP-11 (0.66 from F05)", f01_start(), BOOKED, [0.66, 0.66, 0.58, 0.58, 0.66, 0.66], True),
                              ("no crash", f01_start(), BOOKED, P_FLY, False), ("28 h/wk", f01_start(rate=28), BOOKED, P_FLY, True), ("21 h/wk (old plan)", f01_start(rate=21), BOOKED, P_FLY, True),
                              ("hours x1.25", f01_start(scale=1.25), BOOKED, P_FLY, True), ("hours x0.8", f01_start(scale=0.8), BOOKED, P_FLY, True)):
        e = run(st, b, p, c)[-1][2]
        print(f"| {lab} | F01 {st:%d %b} | F06 {e:%d %b} | {(DEADLINE-e).days:+d} d |")
    print("Latest-safe F01 start (plan):", latest_start(BOOKED, P_FLY, True))
