"""T-453 P1, P2, P5, P14: made-up results that must miss a line of judge452.py, and good ones that must keep all. No simulator, no log.  python -B test_judge452.py"""
import copy, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; sys.dont_write_bytecode = True
import judge452 as J
G = dict(t1=100.0, t2=100.0, start=["landing.lua loaded: TRIAL T-452, stops motors"], faults=[], acts=1, touch=60.0, dist=200.0, sink=0.9, full=0.0, air=False, stop=2.0, off=2.0, contact=[], not_qland=0.0, modes=[(0.0, 7), (3.3, 20)], msgs=[(3.3, "GPS+RADIO LOST")], mk={}, before=7, act=3.3)
def z(tag, **k): return dict(copy.deepcopy(G), tag=tag, **k) if not set(k) & set(G) else dict(copy.deepcopy(G), **dict(k, tag=tag))
MODE = {"T452_entry1": 5, "T452_entry3": 5, "T452_home_s1": 21, "T452_home_s2": 21, "T452_land_s1": 20, "T452_land_s2": 20, "T452_hov_s1": 19, "T452_hov_s2": 19}
n = bad = 0
def want(name, x, missed, ref=None):
    global n, bad; n += 1
    try: got = [a for a, k in J.lines(x, ref) if not k]
    except Exception as e: got = ["CRASH %r" % e]
    ok = got == [] if missed is None else len(got) >= 1 and any(missed in g for g in got) and not any("CRASH" in g for g in got)
    if not ok: bad += 1; print("WRONG %s: wanted %s, missed lines %s" % (name, missed, got))
for t in J.LOST:
    c = dict(contact=[1.5]) if t == "T452_tog_s2" else {}; want(t + " good", z(t, before=MODE.get(t, 7), **c), None)
    want(t + " lost in another phase", z(t, before=25 if MODE.get(t, 7) != 25 else 7, **c), "phase"); want(t + " hover instead", z(t, before=18, **c), "phase")
    for k, v, w in (("dist", 351.0, "350 m"), ("sink", 1.21, "sink"), ("full", 0.05, "full"), ("air", True, "in the air"), ("off", 5.1, "5 s"), ("stop", None, "5 s"), ("acts", 0, "once"), ("acts", 2, "once"), ("touch", None, "touches"), ("faults", ["Lua: error"], "fault"), ("start", [], "fault")): want(t + " " + k, z(t, before=MODE.get(t, 7), **dict(c, **{k: v})), w)
RB = dict(stop=None, mk=dict(t_radioback=125.3), modes=[(0.0, 7), (3.3, 20), (27.4, 18)]); want("rcback good", z("T452_rcback", **RB), None)
want("rcback, only a flash of QHOVER", z("T452_rcback", **dict(RB, modes=[(0.0, 7), (3.3, 20), (27.4, 18), (27.42, 20)])), "the pilot has"); want("rcback, no mark", z("T452_rcback", **dict(RB, mk={})), "the pilot has"); want("rcback acts twice", z("T452_rcback", **dict(RB, acts=2)), "once"); want("rcback, other phase", z("T452_rcback", **dict(RB, before=19)), "phase"); want("rcback, script stops", z("T452_rcback", **dict(RB, stop=1.0)), "stops no motor")
GB = dict(stop=None, msgs=[(3.3, "GPS+RADIO LOST"), (18.5, "landing.lua: GPS back")]); want("gpsback good", z("T452_gpsback", **GB), None); want("gpsback acts twice", z("T452_gpsback", **dict(GB, acts=2)), "once"); want("gpsback, no message", z("T452_gpsback", **dict(GB, msgs=[])), "GPS back"); want("gpsback, away in RTL", z("T452_gpsback", **dict(GB, modes=[(0.0, 7), (3.3, 20), (20.0, 11), (30.0, 20)])), "GPS back"); want("gpsback, motors stay on", z("T452_gpsback", **dict(GB, off=None)), "stops no motor")
GA = dict(stop=None, mk=dict(t_gap=130.0, t_gap_end=133.5), modes=[(0.0, 7), (1.2, 18), (33.2, 20), (36.0, 18)]); want("gap good", z("T452_gap", **GA), None)
want("gap, only a flash of QSTABILIZE", z("T452_gap", **dict(GA, modes=GA["modes"][:3] + [(36.8, 17), (36.82, 20)])), "the pilot has"); want("gap, never again", z("T452_gap", **dict(GA, modes=GA["modes"][:3])), "the pilot has"); want("gap, no mark", z("T452_gap", **dict(GA, mk={})), "the pilot has"); want("gap, script stops", z("T452_gap", **dict(GA, stop=1.0)), "stops no motor"); want("gap, on the ground by then", z("T452_gap", **dict(GA, modes=GA["modes"][:3], touch=34.5)), None)
R = dict(copy.deepcopy(G), tag="ref", modes=[(1.2, 1), (5.3, 11), (86.9, 20)], acts=0)
for t in J.SINGLE:
    want(t + " good", z(t, acts=0, modes=[(1.2, 1), (5.4, 11), (88.0, 20)]), None, R); want(t + " speaks", z(t, acts=1, modes=R["modes"]), "silent", R); want(t + " other order", z(t, acts=0, modes=[(1.2, 1), (5.3, 20)]), "order", R); want(t + " later", z(t, acts=0, modes=[(1.2, 1), (5.4, 11), (92.0, 20)]), "3 s", R); want(t + " other phase", z(t, acts=0, before=19, modes=R["modes"]), "same modes", R); want(t + " both in the wrong phase", z(t, acts=0, before=19, modes=R["modes"]), "phase", dict(R, before=19))
n += 1; x = J.safe("T452_no_such_flight")
if not (x.get("broken") and [k for _, k in J.lines(x)] == [False]): bad += 1; print("WRONG: a flight without a result must be a miss of its own", x)
print("%d cases, %d wrong" % (n, bad)); sys.exit(bad > 0)
