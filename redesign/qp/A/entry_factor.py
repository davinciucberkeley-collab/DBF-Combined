"""D-307 (T-421): the factor GAIN of sitl/lua/entry.lua from two throttle readings of the thrust stand.
GAIN = flight controller throttle for the entry thrust / throttle for the hover. The controller does not work in motor duty: duty -> share between Q_M_SPIN_MIN and the scheduled Q_M_SPIN_MAX -> times rest voltage / Q_M_BAT_VOLT_MAX -> thrust curve Q_M_THST_EXPO
(AP_MotorsMulticopter, thrust_to_actuator; checked against the simulator in T-336, T-372).
usage: python -B entry_factor.py                                   prints the two thrusts one motor has to give, and the factor of the plant model at four pack voltages
       python -B entry_factor.py <duty hover> <duty entry> <V>     factor from the stand: motor duty (0 to 1) at the two thrusts and the pack at rest, V"""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "sitl"))
import a_aero as AE
P = {l.split(",")[0]: float(l.split(",")[1].split()[0]) for l in open(os.path.join(H, "A.param"), encoding="utf-8") if l[:1].isalpha() and "," in l}
CANT, RATIO, G = math.radians(17.0), 1.37, 9.80665
def throttle(duty, v):
    """what the flight controller calls throttle when it gives this motor duty on a pack of v volts at rest"""
    top = min(1.0, max(0.90, AE.pv("prop", "v_limit") / v)); a = (duty - P["Q_M_SPIN_MIN"]) / (top - P["Q_M_SPIN_MIN"]) * min(max(v, P["Q_M_BAT_VOLT_MIN"]), P["Q_M_BAT_VOLT_MAX"]) / P["Q_M_BAT_VOLT_MAX"]
    return P["Q_M_THST_EXPO"] * a * a + (1 - P["Q_M_THST_EXPO"]) * a
def factor(d0, d1, v): return throttle(d1, v) / throttle(d0, v)
def need(m, ratio=1.0): return m * ratio / (4 * AE.DOWNLOAD * math.cos(CANT))      # kg per motor: the motors lean 17 deg, the wing in the slipstream costs DOWNLOAD
def model(m, ratio, v, hot=0.97):
    """duty of the plant model for this share of the weight"""
    lo, hi = 0.05, 1.0
    for _ in range(40):
        u = 0.5 * (lo + hi); vb = v
        for _ in range(20): T, I = AE.motor(u * vb, 0.0)[1::2]; vb = v - 0.030 * (4 * u * I / 0.98 + 0.5)
        lo, hi = (u, hi) if 4 * T * AE.DER * AE.DOWNLOAD * hot * math.cos(CANT) < ratio * m * G else (lo, u)
    return 0.5 * (lo + hi)
if __name__ == "__main__":
    if len(sys.argv) == 4: print("GAIN %.3f" % factor(*map(float, sys.argv[1:])))
    else:
        for m in (1.85, 1.981, 2.02): print("%.3f kg: one motor gives %.0f gf in the hover, %.0f gf at %.2f x weight | model factor %s" % (m, 1000 * need(m), 1000 * need(m, RATIO), RATIO, ", ".join("%.3f at %.2f V" % (factor(model(m, 1, v), model(m, RATIO, v), v), v) for v in (15.65, 16.0, 16.4, 16.6))))
