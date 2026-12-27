"""T-452: the keys lose=, first=, contact=22:1.5:1650, radioback=, gpsret= and gapat= of run_fwd_t444.py, without the simulator: the functions are taken out of the runner and run against a clock.  python -B test_lose.py  (1 s)"""
import math, os, re
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_fwd_t444.py"), encoding="utf-8").read()
cut = lambda n: re.search(r"(?ms)^(def|class) %s\b.*?(?=^\S)" % n, SRC).group(0)
body = "\n".join(cut(n) for n in ("lose_at", "switch_off", "lose", "contact", "RadioGap"))
def fly(kv, place, acts=3.4, down=50.0, modes=()):
    """calls lose_at(place) at t = 100. acts: s from the second loss to the message of the script; modes: (t, mode). Returns what was switched, the frames after the first loss, the marks, the end"""
    st = dict(t=100.0, pn=40.0, pe=0.0, crs=127.0, alt=50.0, armed=True, mode=7); rc = [1700, 1100, 1500, 1500, 1000, 1425, 1500, 1500, 1000]; send = [True]; ev = []; out = []; desc = [45.0]; mk = {}; sent = []; calls = []
    class Mav:
        def param_set_send(self, a, b, n, v, t): sent.append((round(st["t"] - 100, 1), n.decode(), v))
    class M: mav = Mav(); target_system = target_component = 1
    def run_for(sec, cond=None):
        t0 = st["t"]
        while st["t"] - t0 < sec - 1e-9:
            if send[0] and sent: out.append((round(st["t"] - 100, 1), list(rc)))
            st["t"] = round(st["t"] + 0.1, 3); st["mode"] = next((m for t, m in reversed(modes) if st["t"] - 100 >= t), 7)
            if desc[0] is not None and sent: rc[1] = 1100      # the runner's own descent rule in pump()
            if "t_both" in mk and acts is not None and st["t"] - mk["t_both"] >= acts and not ev: ev.append([st["t"], "landing.lua: GPS+RADIO LOST, down on the spot"])
            if "t_both" in mk and st["t"] - mk["t_both"] >= down: st["armed"] = False
            if cond and cond(): return True
        return False
    def pilot_lands(vz): calls.append((round(st["t"] - 100, 1), vz, send[0], list(rc[:6])))
    G = dict(st=st, rc=rc, send_rc=send, kv=kv, mk=mk, res={}, m=M(), math=math, run_for=run_for, desc=desc, QHOV=1556, fly_to=lambda w: calls.append(w), pilot_lands=pilot_lands, seen=lambda s, since=0.0: any(s in e[1] for e in ev))
    exec(body, G); ended = False
    try: G["lose_at"](*place)
    except SystemExit: ended = True
    return dict(sent=sent, out=out, mk=mk, end=round(st["t"] - 100, 1), calls=calls, ended=ended, G=G)
n = 0
def ok(name, x):
    global n; assert x, name; n += 1
R = fly(dict(lose="hover:5"), ("hover",)); ok("5 s later both in the same moment", R["sent"] == [(5.0, "SIM_GPS1_ENABLE", 0.0), (5.0, "SIM_RC_FAIL", 1.0)]); ok("no frame after it", R["out"] == []); ok("15 s after the motors", R["ended"] and abs(R["end"] - 70) < 0.3)
ok("another place: nothing", fly(dict(lose="hover:5"), ("home",))["sent"] == []); ok("no key: nothing", not fly({}, ("hover",))["ended"])
R = fly(dict(lose="down:0"), ("down",)); ok("flies to the leg with the wind behind first", R["calls"] == ["down"] and len(R["sent"]) == 2)
R = fly(dict(lose="home:15"), ("home",), modes=((4, 21),)); ok("15 s after the way home began (mode 21)", abs(R["sent"][0][0] - 19) < 0.25)
R = fly(dict(lose="land:8"), ("land",), modes=((2, 25), (6, 20))); ok("8 s after the landing began (mode 20)", abs(R["sent"][0][0] - 14) < 0.25)
try: fly(dict(lose="land:8"), ("land",)); bad = False
except AssertionError: bad = True
ok("the landing never comes: stops, no flight that shows something else", bad)
R = fly(dict(lose="hover:0", first="radio:3"), ("hover",)); ok("radio first, GPS 3 s later", [x[1] for x in R["sent"]] == ["SIM_RC_FAIL", "SIM_GPS1_ENABLE"] and abs(R["sent"][1][0] - 3) < 0.15 and R["out"] == [] and R["mk"]["t_both"] == R["mk"]["t_gps"] and R["mk"]["t_loss1"] == R["mk"]["t_rcloss"])
R = fly(dict(lose="hover:0", first="gps:3"), ("hover",)); ok("GPS first, radio 3 s later", [x[1] for x in R["sent"]] == ["SIM_GPS1_ENABLE", "SIM_RC_FAIL"] and abs(R["sent"][1][0] - 3) < 0.15 and R["mk"]["t_both"] == R["mk"]["t_rcloss"])
ok("between them the frames go on, the pilot lets go of the sticks after 2 s", abs(R["out"][-1][0] - 2.9) < 0.15 and all((r[:2] == [1700, 1100]) == (t < 1.95) for t, r in R["out"]) and R["out"][-1][1][:2] == [1500, 1500])
R = fly(dict(lose="hover:0", contact="22:1.5:1650"), ("hover",)); ok("contact of 1.5 s with the throttle stick up", len(R["out"]) == 15 and abs(R["out"][0][0] - 25.4) < 0.25 and all(r[:4] == [1500, 1500, 1650, 1500] for _, r in R["out"]))
R = fly(dict(lose="hover:0", gpsret="5"), ("hover",)); ok("GPS back 5 s after the script acts, no radio", R["sent"][2][1:] == ("SIM_GPS1_ENABLE", 1.0) and abs(R["sent"][2][0] - 8.4) < 0.25 and R["out"] == [] and R["ended"])
R = fly(dict(lose="hover:0", radioback="22"), ("hover",)); ok("radio back for good: the pilot lands", len(R["calls"]) == 1 and abs(R["calls"][0][0] - 25.4) < 0.25 and R["calls"][0][1:] == (1.0, True, [1500, 1500, 1500, 1500, 1000, 1556]) and R["ended"])
R = fly(dict(lose="hover:0", radioback="22"), ("hover",), down=10.0); ok("on the ground before: the record ends", R["ended"])
g = fly({}, ())["G"]["RadioGap"]("20:3.5"); s = [(t / 10, g.step(t / 10, 25 - t / 10)) for t in range(0, 200)]; ok("gap at 20 m, for 3.5 s, once", [x for x in s if x[1]] == [(5.1, "off"), (8.6, "on")])
for call in ('lose_at("entry")', 'lose_at("down")', 'lose_at("land")', 'lose_at("hover")', 'lose_at("home")'): ok(call + " is called once", SRC.count(call) == 1)
ok("the gap is asked in the landing by hand", 'if g == "off": switch_off("radio")' in SRC and 'if g == "on": send_rc[0] = True' in SRC)
print("%d cases right" % n)
