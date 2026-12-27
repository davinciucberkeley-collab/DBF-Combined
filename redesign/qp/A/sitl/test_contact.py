"""T-450: the key contact=<s after the script acts>:<s> of run_fwd_t444.py, without the simulator: the functions both_lost and contact are taken out of the runner and run against a clock.  python -B test_contact.py  (1 s)"""
import math, os, re
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_fwd_t444.py"), encoding="utf-8").read()
body = "\n".join(re.search(r"(?ms)^def %s\(.*?(?=^\S)" % n, SRC).group(0) for n in ("both_lost", "switch_off", "lose", "contact"))
def fly(kv, acts=3.4, down=50.0):
    """one loss at t = 100; the script acts `acts` s later (None: never), motors off `down` s after the loss. Returns the frames that went out, (s after the loss, sticks), and the marks"""
    st = dict(t=95.0, pn=40.0, pe=0.0, crs=127.0, alt=50.0, armed=True); rc = [1500, 1900, 1500, 1500, 1000, 1425, 1500, 1500, 1000]; send = [True]; ev = []; out = []; desc = [45.0]; mk = {}; sent = []; loss = [None]
    class Mav:
        def param_set_send(self, a, b, n, v, t): sent.append((n.decode(), v)); loss[0] = loss[0] or st["t"]
    class M: mav = Mav(); target_system = target_component = 1
    def run_for(sec, cond=None):
        t0 = st["t"]
        while st["t"] - t0 < sec - 1e-9:
            if send[0]: out.append((st["t"], list(rc)))
            st["t"] = round(st["t"] + 0.1, 3)
            if desc[0] is not None and loss[0]: rc[1] = 1100 if st["alt"] > desc[0] else 1500      # the runner's own descent rule in pump()
            if loss[0] and acts is not None and st["t"] - loss[0] >= acts and not ev: ev.append([st["t"], "landing.lua: GPS+RADIO LOST, down on the spot"])
            if loss[0] and st["t"] - loss[0] >= down: st["armed"] = False
            if cond and cond(): return True
        return False
    G = dict(st=st, rc=rc, send_rc=send, kv=kv, mk=mk, res={}, SIDE=1.0, m=M(), math=math, run_for=run_for, desc=desc, QHOV=1556, bank_pwm=lambda d: 1700, seen=lambda s, since=0.0: any(s in e[1] and e[0] >= since for e in ev))
    exec(body, G)
    try: G["both_lost"](126.0)
    except SystemExit: pass
    return [(round(t - loss[0], 1), r) for t, r in out if t >= loss[0]], mk, sent, st["t"] - loss[0]
n = 0
def ok(name, x):
    global n; assert x, name; n += 1
f, mk, sent, end = fly(dict(leg="75", bank="25")); ok("no key: nothing goes out after the loss", f == []); ok("both switched off", sent == [("SIM_GPS1_ENABLE", 0.0), ("SIM_RC_FAIL", 1.0)]); ok("15 s more", abs(end - 65) < 0.3); ok("no mark", "t_contact" not in mk)
f, mk, sent, end = fly(dict(leg="75", bank="25", contact="22:0.7"))
ok("starts 22 s after the script acts", abs(f[0][0] - 25.4) < 0.25); ok("lasts 0.7 s, one piece", len(f) == 7 and abs(f[-1][0] - f[0][0] - 0.6) < 0.05); ok("sticks centred, throttle in the middle, switch on QHOVER", all(r[:4] == [1500] * 4 and r[5] == 1556 for _, r in f)); ok("the radio itself is not switched on again (its rest values are throttle 0 and switch 1)", len(sent) == 2); ok("marks", abs(mk["t_contact"] - mk["t_gps"] - 25.4) < 0.25 and "t_contact_end" in mk); ok("still waits for the motors, then 15 s", abs(end - 65) < 0.3)
f, mk, sent, end = fly(dict(leg="75", bank="25", contact="22:0.7"), down=20.0); ok("on the ground before: no contact", f == [] and "t_contact" not in mk and abs(end - 35) < 0.3)
f, mk, sent, end = fly(dict(leg="75", bank="25", contact="22:0.7"), acts=None); ok("the script never acts: no contact, the record goes on", f == [] and end > 60)
print("%d cases right" % n)
