"""T-439: the schedule when 40 team hours a week is a minimum and not a cap (AM-467). Every test flight is kept. All EST; the model and its inputs are redesign/qp/A/schedule_a.py, unchanged.
python -B -I nocap439.py  (a few seconds; prints markdown, writes nothing)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
from schedule_a import *
end = lambda st, b, c, p=P_FLY: run(st, b, p, c)[-1][2]
s = lambda e: "%s, %+d d" % (format(e, "%d %b"), (DEADLINE - e).days)
print("Flown mornings in the plan: %d, and %d more after a crash" % (sum(n for _, n in GATES), REDO))
print("\n| Team hours a week until the first hover (per person) | Main order | First hover | 3 booked | 4 booked | 5 booked | 6 booked |\n|" + "---|"*7)
for once in (False, True):
    for r in (40, 50, 60, 80):
        st = f01_start(rate=r, main_after_bench=not once)
        print("| %d (%.1f) | %s | %s | %s |" % (r, r/4, "with the first, by 8 Jan" if once else "after TP-1, 22 Jan", format(st, "%d %b"), " | ".join("%s; no crash %+d d" % (s(end(st, b, True)), (DEADLINE - end(st, b, False)).days) for b in (3, 4, 5, 6))))
print("\n| Booked a week | F03 on: at the field, called off the evening before | hover weeks, 17 Feb to 4 Mar | hover weeks with the repair set (19 h in 3 weeks) | per person, F03 on | per person, hover weeks with repair set | field mornings per person |\n|" + "---|"*7)
rep = REPAIR_SET_H / 3
for b in (3, 4, 5, 6):
    a, ac, h, hc = week_h(b, .58), week_h(b, .58, 3, True), week_h(b, .66), week_h(b, .66, 3, True)
    print("| %d | %.0f; %.0f h | %.0f; %.0f h | %.0f; %.0f h | %.1f; %.1f h | %.1f; %.1f h | %.1f |" % (b, a, ac, h, hc, h+rep, hc+rep, a/4, ac/4, (h+rep)/4, (hc+rep)/4, b*3/4))
def last(b, c):
    d = date(2027, 1, 1)
    while end(d + td(days=1), b, c) <= DEADLINE: d += td(days=1)
    return d
print("\n| Booked a week | latest first hover, one crash | without a crash |\n|---|---|---|")
for b in (3, 4, 5, 6): print("| %d | %s | %s |" % (b, format(last(b, True), "%d %b"), format(last(b, False), "%d %b")))
print("\nDays left with one crash, 40 h a week, main order after TP-1, by the share of mornings calm enough for a transition (hover 0.66)\n| Booked | 0.45 | 0.50 | 0.58 (plan) | 0.70 |\n|---|---|---|---|---|")
for b in (4, 5, 6): print("| %d | %s |" % (b, " | ".join("%+d" % (DEADLINE - end(f01_start(), b, True, [.66, .66] + [q]*4)).days for q in (.45, .50, .58, .70))))
