"""stop_tab_a.py - T-335 (E2-2 option A): hand checks of the carbon elevon stop tab, its joints, the stop boss and the lens cap at servo stall.
    python -I redesign/qp/A/structures/stop_tab_a.py        (stdlib + cad/a_model.py for the drawn geometry; runs in seconds; prints a table)
Load: servo stall 0.521 N m shared by the two tabs of one elevon (docs/audits/2026-12-22-audit-verification-V2.md s E2-2), 22.7 N per tab at the boss (T-335 brief), factor 1.4375 = 1.15 x 1.25
(fitting x printed / bonded, structures/structures_a.py:31). With the servo endpoints 1280 / 1720 the servo does not reach the stop in normal use: this is the fault case.
Allowables, all EST: CF sheet 350 MPa, PETG 20 MPa, epoxy 2.0 MPa (E2-2), foam tension 0.129 MPa and shear 0.086 MPa (structures/foam_103.py). MS = allowable / (stress x factor) - 1."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cad'))
import a_model as m   # noqa: E402

T_STALL, F_TAB, KF = 0.521, 22.7, 1.15 * 1.25
CF, PETG, EPX, FOAM_T, FOAM_S = 350.0, 20.0, 2.0, 0.129, 0.086
rows = []


def row(name, formula, sig, allow, need=True):
    ms = allow / (sig * KF) - 1
    rows.append((name, formula, sig, sig * KF, allow, ms, need))
    return ms


mm = 1e3
b, d = m.BAL_ARM_W * mm, m.BAL_ARM_T * mm                       # plate 1.0 x 4.0 mm
M_tab = T_STALL / 2 * mm                                        # N mm per tab, at the hinge line
Z = b * d * d / 6
row('Plate, root bending at the hinge line', 'M / (b d^2 / 6) = %.1f / %.3f' % (M_tab, Z), M_tab / Z, CF)
xe = m.BAL_REACH * mm - m.BAL_L * mm / 2                         # aft edge of the lead, mm ahead of the hinge
s0, s1 = [0.4 + f * (xe - 0.4) for f in m.BOSS_S]               # boss contact range ahead of the hinge
Lc, arm = s1 - s0, (s0 + s1) / 2
F_geo = M_tab / arm
row('Boss contact, bearing on the plate edge (PETG side)', 'F / (b Lc) = %.1f / (%.1f x %.2f)' % (F_TAB, b, Lc), F_TAB / (b * Lc), PETG)
# buried part
Lb, h0 = m.BAL_BURY * mm, None
Ip = 2 * (Lb * d) * (Lb * Lb + d * d) / 12                      # two glued faces, polar moment about the middle
tau = M_tab * math.hypot(Lb / 2, d / 2) / Ip
row('Plate glued in the flock tie, both faces', 'M r / Ip = %.1f x %.2f / %.0f' % (M_tab, math.hypot(Lb / 2, d / 2), Ip), tau, EPX)
hs = min((m.zu(m.XH + x / mm) - m.zl(m.XH + x / mm)) * mm for x in (0, Lb / 2, Lb))
hm = (m.zu(m.XH + Lb / 2 / mm) - m.zl(m.XH + Lb / 2 / mm)) * mm
Vs = M_tab / hm
row('Flock tie to each glass skin, shear', '(M / h) / (w L) = (%.1f / %.2f) / (%.1f x %.0f)' % (M_tab, hm, m.BAL_FLK_W * mm, Lb), Vs / (m.BAL_FLK_W * mm * Lb), EPX)
row('If the tie to the skins were missing: foam beside the plate, shear', 'as the glued faces', tau, FOAM_S, False)
# lead joint, gust 3.4 g (E2-2)
Wl = (m.BAL_LEAD_G / 2) * 1e-3 * 9.81 * 3.4
Mb = Wl * m.BAL_L * mm / 2
row('Lead joint in a 3.4 g gust, butt joint 1.0 x %.2f mm (not used)' % (m.BAL_T * mm), '6 W e / (b t^2), W %.3f N, e %.1f mm' % (Wl, m.BAL_L * mm / 2), 6 * Mb / (b * (m.BAL_T * mm) ** 2), EPX, False)
Ls, tl = m.BAL_SLOT_L * mm, m.BAL_T * mm
Ip2 = 2 * (Ls * tl) * (Ls * Ls + tl * tl) / 12
row('Lead joint in a 3.4 g gust, plate in the 3.5 mm slot (drawn)', 'W / A + W e r / Ip, e %.2f mm' % (Ls / 2), Wl / (2 * Ls * tl) + Wl * Ls / 2 * math.hypot(Ls / 2, tl / 2) / Ip2, EPX)


def cap(side):
    """Cap wall as a strip CAP_PAD_W wide, held at the wedge end (skin side), loaded by one boss: all the load on this one path (the end wall 20 mm away and the wall between the bosses are ignored: conservative)."""
    W, t0, tp = m.CAP_PAD_W * mm, m.CAP_WALL * mm, m.CAP_PAD_T * mm
    bl = m.boss_loop(side)
    xc = sum(p[0] for p in bl) / len(bl)
    a = (xc - m.CAP_WEDGE_X[side]) * mm
    return a, 6 * F_TAB * a / (W * t0 ** 2), 6 * F_TAB * a / (W * (t0 + tp) ** 2), W, t0, tp


for sd, nm in (('U', 'upper'), ('L', 'lower')):
    a, s_thin, s_pad, W, t0, tp = cap(sd)
    row('Cap wall, %s, 0.6 mm (as before)' % nm, '6 F a / (W t^2), a %.1f, W %.0f, t %.1f mm' % (a, W, t0), s_thin, PETG, False)
    row('Cap wall, %s, with the T-335 pad' % nm, '6 F a / (W t^2), a %.1f, W %.0f, t %.1f mm' % (a, W, t0 + tp), s_pad, PETG)
bw = m.BOSS_W * mm
row('Punching of the boss through the 0.6 mm wall', 'F / (2 (w + Lc) t) = %.1f / (2 x (%.0f + %.2f) x 0.6)' % (F_TAB, bw, Lc), F_TAB / (2 * (bw + Lc) * m.CAP_WALL * mm), PETG / math.sqrt(3))
A_cap = 2 * 34 * 3 + 108 * 3 + 2 * (34 + 108) * 0.6              # mm2, structures/foam_103.py
row('Cap pulled off the foam, both bosses, even spread (method of foam_103.py)', '2 F / %.0f mm2' % A_cap, 2 * F_TAB / A_cap, FOAM_T)
cl = 24.0 * 15.0
row('Skin-to-foam pull under one wedge alone, no spreading', 'F / (24 x 15) + F e / (24 x 15^2 / 6), e %.1f mm' % (cap('L')[0] + 7.5), F_TAB / cl + F_TAB * (cap('L')[0] + 7.5) / (24 * 225 / 6), FOAM_T, False)
up, lo = m.bal_slot_fit_mm()
if __name__ == '__main__':
    print('Stop tab, T-335: plate %.1f x %.1f mm, %.0f mm in the elevon; boss contact %.2f mm long, %.2f mm ahead of the hinge (force there %.1f N per tab; %.1f N used); factor %.4f' % (b, d, Lb, Lc, arm, F_geo, F_TAB, KF))
    print('Cover of the buried plate to the section outline: %.2f mm above, %.2f mm below (>= 0.5)' % (up, lo))
    print('| Check | Formula | Stress (MPa) | x 1.4375 (MPa) | Allowable EST (MPa) | MS | Result |'); print('|---|---|---|---|---|---|---|')
    bad = 0
    for n, f, s, sf, al, ms, need in rows:
        bad += need and ms < 0
        print('| %s | %s | %.2f | %.2f | %.3g | %+.2f | %s |' % (n, f, s, sf, al, ms, ('PASS' if ms >= 0 else 'FAIL') if need else 'for information'))
    print('Checks that must pass: %s' % ('PASS' if not bad and min(up, lo) >= 0.5 else 'FAIL'))
    sys.exit(1 if bad or min(up, lo) < 0.5 else 0)
