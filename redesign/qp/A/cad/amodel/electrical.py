"""amodel/electrical.py - LANE C (avionics, power, mechanisms, harness, hardware): pack (PWR-001) + strap (PWR-002), avionics plate +
FC stack / RX / GPS / airspeed / pitot (AVN-*), servos / arms / pushrods / horns (MEC-*), landing feet (GER-*, kept here so the
PARTS/EDGES registration order stays identical), harness wires (real gauges), XT90 male half, pins (HRN-002; AM-071: the 12 AWG power pairs run through the FC current sensor, E-HRN-12 / E-HRN-15), modelled hardware sets
(HWC-*), the remaining lumps (HRN-001, HRD-001), electrical edges, and builders build_power / build_avionics / build_mechanisms /
build_landing / build_harness / build_assembly (the generic joint pass over EDGES). Lane C also owns gen_interfaces.py.

CAD FIDELITY ROUND (2026-11-15, QP-5 CAD-FIDELITY-AUDIT.md lane C). Source labels in comments:
  V  = vendor page read 2026-11-15 (URL given); DOC = repo document; CALC = computed here; ISO = standard value;
  EST = estimate / CAD interpretation, NOT published: every EST dimension is "measure on arrival" and is listed in the lane C report;
  "-" = not published, not drawn.
Lane C edits only this file. It reads shared constants from common.py (PACK_X, TRIM, TRAY_X1, SERVO_Y, SV_Z1, PLATE_*/ZP, FIN_*,
YFIN, XFIN_T, ELEV_POSE ...) and imports ESC_PADS / ESC_TOP from propulsion.py (lane B): every wire route that ends on the ESC uses
those names, so moving the ESC pads moves the routes. IMPORT ORDER MATTERS: amodel/__init__.py imports wing, propulsion,
electrical in that order.
"""
import math
import os

import numpy as np

from .common import *   # noqa: F401,F403
from .wing import CN_Y, CN_I2C, CN_I2C_D, FNB_T, FNB_GAP, RIB_Y, RIB_OD, BR_Z, BR_RO, HINGE_Z, RHO_PETG, TUBE_RO, TUBE_RI, TUBE_HL, SLV_L, SLV_R, DBL_S0, DBL_S1, DBL_RO, HOLE_S, HOLE_R, STN_S   # noqa: F401  (read only: hinge axis height for the horn hole radius; D-202 tube / hub geometry)
from .propulsion import ESC_PADS, ESC_TOP, ESC_B, ESC_HOLE_PITCH, X_MB, LEAD_DX, LEAD_L   # noqa: F401  (harness wires land on the ESC pads; lane B owns them; T-083: motor lead exit)

MM = 0.001

# AM-071 M-4: the phase-lead extensions are M22759/32-18 ETFE (19/30 tinned Cu, finished OD 0.060 in = 1.52 mm, max 6.23 ohm / 1000 ft = 20.4 mohm/m; awcwire.com/product/m22759_32-18 and the RS datasheet
# docs.rs-online.com/6cee/0900766b814ddd69.pdf, read 2026-11-29, scout file s8). This overrides common.PH_D (1.8 mm, the 20 AWG silicone of the old extensions); the X2216 stock leads stay as drawn (gauge "-").
PH_D = 1.52 * MM


# ------------------------------------------------------------------ small geometry helpers (2-D loops, 3-D vectors)
def _ring(cx, cy, r, n=14, ph=0.0):
    return [(cx + r * math.cos(ph + 2 * math.pi * i / n), cy + r * math.sin(ph + 2 * math.pi * i / n)) for i in range(n)]


def _rrect(x0, y0, x1, y1, r, n=4):
    """Counter-clockwise rounded rectangle."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _hex(cx, cy, af, ph=math.pi / 6):
    return _ring(cx, cy, af / math.sqrt(3), 6, ph)


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _add(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def _mul(a, k):
    return tuple(a[i] * k for i in range(3))


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    n = math.sqrt(_dot(a, a))
    return tuple(c / n for c in a)


def _strands(P, d, offs):
    """Round strands of diameter d laid along polyline P. offs: list of (a, b) offsets (m) along (side, up), constant, or a list of (a, b)
    per vertex. Rotation-minimising frame per segment; each corner is MITRED (the two offset lines are intersected), so strands of one
    bundle keep their spacing round a bend (D-194: the old per-vertex offsets let strands cross by 0.4-0.5 mm at corners).
    Returns [(polyline, d), ...] for ctx.wire(strands=)."""
    n = len(P)
    segs = [_unit(_sub(P[i + 1], P[i])) for i in range(n - 1)]
    ref = (0.0, 0.0, 1.0) if abs(segs[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    side = _unit(_cross(ref, segs[0]))
    fr = [(side, _cross(segs[0], side))]
    for i in range(1, n - 1):
        e0, e1 = segs[i - 1], segs[i]
        ax = _cross(e0, e1)
        if _dot(ax, ax) < 1e-12:
            fr.append(fr[-1])
            continue
        ax = _unit(ax)
        cth, sth = _dot(e0, e1), _dot(_cross(e0, e1), ax)

        def rot(v):          # Rodrigues rotation about ax by the bend angle
            return _add(_add(_mul(v, cth), _mul(_cross(ax, v), sth)), _mul(ax, _dot(ax, v) * (1 - cth)))
        sd = rot(fr[-1][0])
        fr.append((sd, _cross(e1, sd)))
    out = []
    for o in offs:
        off = []
        for i in range(n - 1):
            a_, b_ = o[i] if isinstance(o, list) else o
            off.append(_add(_mul(fr[i][0], a_), _mul(fr[i][1], b_)))
        line = [_add(P[0], off[0])]
        for i in range(1, n - 1):
            q1, q2 = _add(P[i], off[i - 1]), _add(P[i], off[i])
            e0, e1 = segs[i - 1], segs[i]
            w = _sub(q2, q1)
            c = _dot(e0, e1)
            den = 1 - c * c
            if den < 1e-9:
                line.append(q1)
                continue
            sct = (_dot(w, e0) - c * _dot(w, e1)) / den       # q1 + s e0 meets q2 + u e1 (coplanar for a rotation-minimising frame)
            line.append(_add(q1, _mul(e0, sct)))
        line.append(_add(P[-1], off[-1]))
        out.append((line, d))
    return out


# ------------------------------------------------------------------ D-199 smooth wire geometry (silicone wire as installed, not mitred rods)
def _smooth(P, R=0.006, step=0.003, sag=None):
    """Waypoints -> dense centre line. Every interior corner is rounded with a circular arc of radius R (scalar or one value per interior vertex),
    limited so the two tangent lengths of a leg never exceed 90 % of it; straight legs are subdivided to <= step; sag = {leg index: (amount m, unit
    direction)} adds a gentle drape sin(pi s) * amount to a free leg. Returns (points, effective radii of the corners)."""
    n = len(P)
    Rl = list(R) if isinstance(R, (list, tuple)) else [R] * (n - 2)
    u = [_unit(_sub(P[i + 1], P[i])) for i in range(n - 1)]
    L = [math.dist(P[i], P[i + 1]) for i in range(n - 1)]
    ang, t = [0.0] * n, [0.0] * n
    for i in range(1, n - 1):
        c = max(-1.0, min(1.0, _dot(u[i - 1], u[i])))
        ang[i] = math.acos(c)
        t[i] = Rl[i - 1] * math.tan(ang[i] / 2) if ang[i] > 1e-3 else 0.0
    for _ in range(3):
        for i in range(1, n - 1):
            lim_a = 0.5 * L[i - 1] if i > 1 else 0.9 * L[i - 1]
            lim_b = 0.5 * L[i] if i < n - 2 else 0.9 * L[i]
            t[i] = min(t[i], lim_a, lim_b)
    reff = [(t[i] / math.tan(ang[i] / 2)) if ang[i] > 1e-3 and t[i] > 0 else 9.0 for i in range(1, n - 1)]
    out = [P[0]]
    for i in range(0, n - 1):
        a0 = _sub(P[i], _mul(u[i - 1], 0)) if i == 0 else None
        s0 = P[i] if i == 0 else _add(P[i], _mul(u[i], t[i]))
        s1 = P[i + 1] if i == n - 2 else _sub(P[i + 1], _mul(u[i], t[i + 1]))
        ln = math.dist(s0, s1)
        k = max(1, int(math.ceil(ln / step)))
        amt, dr = (sag or {}).get(i, (0.0, (0, 0, -1)))
        for q in range(1, k + 1):
            f = q / k
            pt = _add(s0, _mul(_sub(s1, s0), f))
            if amt and q < k:
                pt = _add(pt, _mul(dr, amt * math.sin(math.pi * f)))
            out.append(pt)
        if i + 1 < n - 1 and t[i + 1] > 0:                    # arc round vertex i + 1
            j = i + 1
            A = _sub(P[j], _mul(u[j - 1], t[j]))
            perp = _unit(_sub(u[j], _mul(u[j - 1], _dot(u[j], u[j - 1]))))
            r = t[j] / math.tan(ang[j] / 2)
            C = _add(A, _mul(perp, r))
            m = max(2, int(math.ceil(ang[j] / 0.15)))
            for q in range(1, m + 1):
                th = ang[j] * q / m
                out.append(_add(C, _add(_mul(perp, -r * math.cos(th)), _mul(u[j - 1], r * math.sin(th)))))
    return out, reff


def _strands_s(P, d, offs, lay=None, th0=0.0, thfun=None):
    """Strands of diameter d along the smooth dense line P (parallel-transport frame, no mitring). offs = [(a, b)] constant offsets (side, up) m;
    lay = lay length (m) of a light twist: the offsets rotate once per lay length (phase-lead triples as tied / heat-shrunk). -> [(polyline, d)]"""
    n = len(P)
    T = []
    for i in range(n):
        a = P[max(i - 1, 0)]
        b = P[min(i + 1, n - 1)]
        T.append(_unit(_sub(b, a)))
    ref = (0.0, 0.0, 1.0) if abs(T[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    N = _unit(_cross(ref, T[0]))
    fr = [(N, _cross(T[0], N))]
    for i in range(1, n):
        Ni = _sub(fr[-1][0], _mul(T[i], _dot(fr[-1][0], T[i])))
        Ni = _unit(Ni)
        fr.append((Ni, _cross(T[i], Ni)))
    sacc = [0.0]
    for i in range(1, n):
        sacc.append(sacc[-1] + math.dist(P[i], P[i - 1]))
    out = []
    for a_, b_ in offs:
        line = []
        for i in range(n):
            th = th0 + (2 * math.pi * sacc[i] / lay if lay else 0.0) + (thfun(i, P) if thfun else 0.0)
            ca, sa = math.cos(th), math.sin(th)
            aa, bb = a_ * ca - b_ * sa, a_ * sa + b_ * ca
            line.append(_add(P[i], _add(_mul(fr[i][0], aa), _mul(fr[i][1], bb))))
        out.append((line, d))
    return out


def _slen(line):
    return sum(math.dist(line[i], line[i + 1]) for i in range(len(line) - 1))


def _terms(ctx, eid, margin=0.0003):
    """Solder joint / crimp block (EST) on the host part at each strand end of the wire just registered, so the strand ends sit in a part
    (a wire end must be seated). Block = strand diameter + 2 x margin, centred on the end point."""
    w = ctx.wires[-1]
    ed = [e for e in EDGES if e['id'] == eid][0]
    pa, pb = ed['part_a'], ed['part_b']
    for line, d in (w.strands or [(w.points, w.dia)]):
        for pt in (line[0], line[-1]):
            def _dist(pid):                                  # distance from the end point to the part's world bounding box
                (l0, l1) = ctx.components[pid].bbox()
                return math.sqrt(sum(max(l0[k] - pt[k], 0.0, pt[k] - l1[k]) ** 2 for k in range(3)))
            host = pa if _dist(pa) <= _dist(pb) else pb
            h = ctx.components.get(host)
            if h is None:
                continue
            r = d / 2 + margin
            pt = h.to_local(pt)
            h.box((pt[0] - r, pt[1] - r, pt[2] - r), (pt[0] + r, pt[1] + r, pt[2] + r), name='solder joint / crimp at the wire end (EST)')


def _tri(d):
    r = d / math.sqrt(3)
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (90, 210, 330)]


def _legs(part, P, d, name, ext=True):
    """Round wire body along an axis-aligned polyline P (cylinders; interior ends extended by the radius so corners close)."""
    r = d / 2
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        k = [j for j in range(3) if abs(b[j] - a[j]) > 1e-9]
        assert len(k) == 1, 'wire leg not axis-aligned'
        k = k[0]
        s = 1.0 if b[k] > a[k] else -1.0
        p0, p1 = list(a), list(b)
        if ext and i > 0:
            p0[k] -= s * r
        if ext and i < len(P) - 2:
            p1[k] += s * r
        part.cylinder('XYZ'[k], tuple(p0), p1[k] - p0[k], r, name=name)


def _pcb(part, x0, y0, x1, y1, z0, t, holes=(), hole_r=1.1 * MM, r=1.0 * MM, name='PCB'):
    loops = [_rrect(x0, y0, x1, y1, r, 3)] + [_ring(hx, hy, hole_r, 12) for hx, hy in holes]
    part.prism('Z', z0, loops, t, name=name)


def _pad(part, x, y, z, name, s=1.6 * MM, h=0.25 * MM):
    part.box((x - s / 2, y - s / 2, z), (x + s / 2, y + s / 2, z + h), name=name)


RHO_STEEL, RHO_BRASS = 7.9, 8.5          # g/cm3 ISO / catalogue (A2 stainless 7.9)


def _g_screw(d, L, dk, k, rho=RHO_STEEL):
    """CALC: pan-head screw mass g (shank + 0.85 x head disc for the dome and recess)."""
    return rho * (math.pi / 4 * d * d * L + 0.85 * math.pi / 4 * dk * dk * k) * 1e6


def _g_nut(af, m, d, rho=RHO_STEEL):
    return rho * ((math.sqrt(3) / 2 * af * af - math.pi / 4 * d * d) * m) * 1e6


# ------------------------------------------------------------------ D-198 bay cover (AVN-008) and servo-lead grooves
COV_X0, COV_X1 = 0.0225, 0.1265 + AV_DX + 0.003             # cover roof from the tray end to just ahead of the plate end (plate x 40.8..127.0)
COV_Y = 0.0265                              # half width: clear of the GPS board (y >= 27.5) with a 0.6 mm wall
COV_T = 0.0004                              # D-272 (T115_mass_options.md O2): 0.5 -> 0.4 mm, -3.65 g, offsets the E2 annex growth (14.61 -> 18.27 g) to restore CL-A-STALL-PRED; non-structural enclosure, spare printable. Was: T-077 (D-221, T-080): vacuum-formed 0.5 mm PETG sheet over a printed PLA buck (was printed single wall 0.6 mm); wall thickness is the sheet thickness, thinning at the draw is not modelled (EST)
COV_ZH1, COV_ZH2 = 0.0450, 0.0325           # roof heights: over the FC (T-301b: sockets and plugs to 39.7, 4.9 mm under the roof inner face 44.6; sensor leads at 40.5 +- 1.0, ESC signal lead to 42.9) and over the ESC with the phase bundles (z 29)
SRV_YD = 0.024                              # servo leads drop through the plate window (x 80..122, y 21..40) at |y| 24 mm
SRV_XD = 0.064                              # T-077 p5: the drop moved from x 83 to 64 (the 5 mm gap between the FC aft edge x 62 and the ESC front x 67 carries the leads out)
SRV_XD_OLD = 0.083
SRV_THD = math.pi / 2 + 0.3                  # T-115 / D-272: ribbon twist of the -y lead in its drop (+90 deg + 0.3 rad trim, set by trial so the ribbon stands on its edge in y beside the plate)
SRV_YD8 = -0.0785                           # T-115 / D-272: y of the -y lead's drop column (was -80.0): the ribbon (y -80.3..-76.7) clears the carrier arm corner at (67.1, -80.8) by 0.5 mm, inside the 8 mm slit (-84..-76)
SRV_XC8 = 0.0663                            # T-115 / D-272: x of the -y (M5) lead drop column, beside the FC carrier plate (edge x 65.5)
SRV_XC7 = 0.0629                            # T-115 / D-272: x of the +y (M6) lead across the bay (was 64.0); groove 61..67 holds the strand edge at 61.1
SRV_ZC7 = 0.0265                            # T-115 / D-272: its crossing height (was 27.3, the pad-height lead)
SRV_YB = -0.050                             # y where the +y lead leaves the FC / carrier side line x 64.0 (the carrier plate AVN-011 ends at y -56.5)
SRV_DY = 0.006                              # y length of the 1.0 mm step to SRV_XC7
BAT_Z_X = 0.0238                            # T-115 / D-272: height of the E-HRN-15 pair across the bay, x 43..72 (was 25.5): top 25.6, 0.4 mm under the +y (M6) servo lead (bottom 26.0); bottom 22.0 over the phase pad mounds (21.8)
SRV_YG = 0.190                              # groove end: 10 mm inboard of the servo centre line
RHO_PETG_ = 1.27
# T-022 Q4 (opus decision 2026-11-19, docs/audits/2026-11-19-T022-decisions.md): RX hood = low annex of the cover AVN-008 over the receiver on the -y side, so that
# the RX UART lead E-HRN-09 is enclosed. Design values of a printed part (EST, not vendor dimensions): wall = COV_T; x HOOD_X0 .. the cover aft wall; y from the cover
# wall out to the RX outer edge (-0.0525) + 0.6 mm clearance + wall; roof 8 mm over the plate top (RX top is 4.0 mm; the UART runs at z 19.5 inside, roof inner face 21.3 mm).
HOOD_X0, HOOD_X1 = 0.0995 + AV_DX, 0.1265 + AV_DX      # T-077 p5: the hood aft wall stays 2.5 mm behind the RX (x 109), where the antenna stubs and turns end in their slots; the cover aft wall is 3 mm further aft (I2C)
HOOD_Y1 = 0.0537
HOOD_ZR = ZP + 0.008
HOOD_SLOT_W, HOOD_SLOT_H = 0.004, 0.0035    # antenna exit slots in the hood aft wall: open at the bottom (the cover is lowered over the laid antennas), 4 mm wide, 3.5 mm high
UART_Y = 0.02442                            # lane |y| of the RX UART and I2C leads inside the cover: between the -y phase bundle (outer strand edge 22.94 mm) and the cover wall inner face (25.9 mm), centred
# T-022 Q1: RX antennas. RadioMaster RP3 V2: 2 x 65 mm T antennas (readymaderc 85670, read 2026-11-15: redesign/review/QP-5/CAD-FIDELITY-AUDIT.md:94; three retailer listings agree,
# redesign/team/F5/RC-LINK.md:15, claims.json:50; maker page HTTP 429): UNVERIFIED. What the 65 mm measures and the T element size are not published in the repo: T element NOT drawn.
RX_ANT_L = 0.065
RX_ANT_ANG = 45.0                           # lay angle to +x (installation choice, T-022 Q1: 90 deg V, taped to the skin)
RX_ANT_STUB = 0.0015                        # straight exit along +x before the turn
RX_ANT_R = 0.004                            # plan-view bend radius (project wire rule >= 4 mm; coax-specific minimum is not published: "-")
RX_ANT_OD = 1.1 * 1e-3                      # EST (not published)
RX_ANT_LS = 0.0085                          # x-length of the smooth step from the plate top down to the skin; it starts where the plan turn ends (x 128.3 mm, 1.3 mm past the plate end), so the 3-D bend radius stays >= 4 mm


COV_RAMP_X, COV_STEP_X = 0.0280, 0.0722              # T-077 p5: the cover front stays at x 22.5 (the pack tray slot is open ahead of it: x -10..22.5, so a front at 7.5 mm per D-224 3b has nothing to stand on: 3b moves the boards, not the cover front); the ramp is steep (22.5 -> 28 mm) so the 45 mm roof is over the FC front edge (x 32); the high roof (45 mm) ends at x 72.2 mm (was 80): the phase bundles pass over the 45 mm wide FC at z 36 and come down to z 28 only after its aft edge (x 62), under the roof step


AN_X1 = COV_STEP_X                          # T-092 (D-239): FC annex of the cover (-y side, over the FC at y -52.5..-97.5): aft wall at the main roof step x 72.2; flat roof 45 mm (same ramp as the cover)
PA_ZR = ZP + 0.0160                         # D-272: low roof (outer) of the pad annex aft of the tall annex: over the carrier arms (cap top ZP + 9.2), the RX and the UART lane (z 26); inner face ZP + 15.5 = 29.3 mm
_SOFT_ENV = os.environ.get('A_FC_SOFT', '1') == '1'     # T-115 / D-272: soft mount is the default (fin13 passed); A_FC_SOFT=0 = the old foam-tape hard mount
AN_XE = COV_X1 if _SOFT_ENV else COV_STEP_X                 # annex aft wall: soft mount = the main cover aft wall (x 114.5, antenna slots in it)
AN_YI = 0.1230 if _SOFT_ENV else 0.0990                              # annex inner half width (outer end wall face 99.6 mm): 1.5 mm clear of the FC edge (y -97.5), EST design value


def an_outer():
    """Annex roof outer profile (x, z): front on the skin, ramp, flat roof, aft wall down to the skin."""
    if _SOFT_ENV:       # T-115 / D-272: vertical front wall at x 22.5; tall (45 mm) over the FC to the roof step x 72.2, then the low roof PA_ZR over the carrier arms, pads and RX to the cover aft wall
        return [(COV_X0, zu(COV_X0)), (COV_X0, COV_ZH1), (AN_X1, COV_ZH1), (AN_X1, PA_ZR), (AN_XE, PA_ZR), (AN_XE, zu(AN_XE))]
    return [(COV_X0, zu(COV_X0)), (COV_RAMP_X, COV_ZH1), (AN_X1, COV_ZH1), (AN_X1, zu(AN_X1))]


def an_loops():
    o = an_outer()
    if _SOFT_ENV:
        i = [(COV_X0 + COV_T, zu(COV_X0 + COV_T)), (COV_X0 + COV_T, COV_ZH1 - COV_T), (AN_X1 - COV_T, COV_ZH1 - COV_T), (AN_X1 - COV_T, PA_ZR - COV_T), (AN_XE - COV_T, PA_ZR - COV_T), (AN_XE - COV_T, zu(AN_XE - COV_T))]
        return o + i[::-1]
    i = [(o[0][0] + 0.0012, zu(COV_X0 + 0.0012))] + [(x, z - COV_T) for x, z in o[1:-2]] + [(o[-2][0] - COV_T, o[-2][1] - COV_T), (AN_X1 - COV_T, zu(AN_X1 - COV_T))]
    return o + i[::-1]



def an_side_loop():
    o = an_outer()
    return o + skin_pts(COV_X0, AN_XE)[-2:0:-1]


def cov_outer():
    """Roof outer profile (x, z) from the skin at the front, ramp, flat over the FC, step, flat over the ESC, aft wall down to the skin (T-077 p5: no plate, the walls stand on the skin)."""
    return [(COV_X0, zu(COV_X0)), (COV_RAMP_X, COV_ZH1), (COV_STEP_X, COV_ZH1), (COV_STEP_X + 0.0033, COV_ZH2), (COV_X1, COV_ZH2), (COV_X1, zu(COV_X1))]


def skin_pts(xa, xb):
    """(x, zu) at xa, every core vertex XS strictly between, and xb (the polyline the upper skin of the core is made of), for parts that stand on the skin."""
    return [(xa, zu(xa))] + [(x, zu(x)) for x in XS if xa < x < xb] + [(xb, zu(xb))]


def cov_loops():
    o = cov_outer()
    i = [(o[0][0] + 0.0012, zu(COV_X0 + 0.0012))] + [(x, z - COV_T) for x, z in o[1:-2]] + [(o[-2][0] - COV_T, o[-2][1] - COV_T), (COV_X1 - COV_T, zu(COV_X1 - COV_T))]
    return o + i[::-1]


def cov_side_loop():
    """End wall: region under the roof outer line, down to the skin (T-077 p5: all the way, no plate): the roof outline then the skin polyline back to the front."""
    o = cov_outer()
    return o + skin_pts(COV_X0, COV_X1)[-2:0:-1]


def _poly_area_(l):
    return sum(l[i][0] * l[(i + 1) % len(l)][1] - l[(i + 1) % len(l)][0] * l[i][1] for i in range(len(l))) / 2


def cov_side_loops_neg():
    """-y end wall (T-022 Q4): the original end wall without the part that the RX hood replaces (x HOOD_X0 + T .. HOOD_X1 - T, below the hood roof underside).
    Three polygons (x, z): front part, the strip above the hood roof, the aft strip."""
    o = cov_outer()
    if _SOFT_ENV:       # D-272: no RX hood; the -y wall of the main cover is open under the low annex roof (x 72.2 .. 114.5): only the strip above it remains
        zi_ = PA_ZR - COV_T
        return [[(AN_X1, zi_), (AN_X1, COV_ZH1), (COV_STEP_X + 0.0033, COV_ZH2), (COV_X1, COV_ZH2), (COV_X1, zi_)]]
    xc, xd = HOOD_X0 + COV_T, HOOD_X1 - COV_T
    zi = HOOD_ZR - COV_T
    sk = skin_pts(COV_X0, COV_X1)
    # T-092: the -y wall is open over the FC annex (x < AN_X1): the wall piece starts at the annex aft wall
    a = o[2:4] + [(xc, COV_ZH2), (xc, zu(xc))] + [p_ for p_ in sk[1:-1] if AN_X1 < p_[0] < xc][::-1] + [(AN_X1, zu(AN_X1))]
    b = [(xc, COV_ZH2), (xd, COV_ZH2), (xd, zi), (xc, zi)]
    c = [(xd, COV_ZH2), (COV_X1, COV_ZH2), (COV_X1, zu(COV_X1)), (xd, zu(xd))]
    return [a, b, c]


def cov_interior(p):
    """True if the point is inside the bay cover or the RX hood (T-022 Q4; used by wire_inventory.py to class a wire as enclosed)."""
    x, y, z = p
    if COV_X0 < x < COV_X1 and abs(y) < COV_Y:
        o = cov_outer()
        for (x0, z0), (x1, z1) in zip(o, o[1:]):
            if x0 <= x <= x1 and x1 > x0:
                return z < z0 + (z1 - z0) * (x - x0) / (x1 - x0)
        return False
    if COV_X0 < x < AN_XE and -AN_YI < y <= -COV_Y:      # T-092 FC annex (D-272: extended aft to the cover aft wall)
        o = an_outer()
        for (x0, z0), (x1, z1) in zip(o, o[1:]):
            if x0 <= x <= x1 and x1 > x0:
                return z < z0 + (z1 - z0) * (x - x0) / (x1 - x0)
        return False
    return (not _SOFT_ENV) and HOOD_X0 < x < HOOD_X1 and -HOOD_Y1 < y <= -COV_Y and zu(x) - 0.0003 < z < HOOD_ZR


def hood_volume_m3():
    """Drawn volume of the RX hood walls (box sum; the 0.6 mm corner overlaps and the slot cuts are inside the EST)."""
    if _SOFT_ENV:
        return 0.0
    wy = HOOD_Y1 - COV_Y
    hz = HOOD_ZR - ZP
    L = HOOD_X1 - HOOD_X0
    roof = L * wy * COV_T
    outer = L * COV_T * (hz - COV_T)
    fore = COV_T * wy * (hz - COV_T)
    aft = COV_T * wy * (hz - COV_T) - 2 * HOOD_SLOT_W * HOOD_SLOT_H * COV_T
    return roof + outer + fore + aft


def cover_mass_g():
    arch = abs(_poly_area_(cov_loops())) * (2 * COV_Y)
    wall = abs(_poly_area_(cov_side_loop())) * COV_T                       # +y end wall
    wall += sum(abs(_poly_area_(l)) for l in cov_side_loops_neg()) * COV_T  # -y end wall without the hood opening
    arch += abs(_poly_area_(an_loops())) * (AN_YI - COV_Y)                 # T-092 FC annex roof band + aft wall
    wall += abs(_poly_area_(an_side_loop())) * COV_T                       # annex outer end wall
    return round((arch + wall + hood_volume_m3()) * 1e6 * RHO_PETG_, 1)


def servo_zc(x):
    return max(zu(x) - 0.0030, 0.0073)


# ------------------------------------------------------------------ D-199 phase-lead raceway parts (constants in common.py); D-202 hub conduits
# D-202: each phase-lead bundle leaves its arm tube through the 4.8 mm hole at s = +-18 mm (wing.py HOLE_S), enters a printed conduit HRN-004-<station> that hugs the hub sleeve
# (the sleeve and tube are seat cuts in it), rises 12 mm along the hole axis (t), runs aft along x at (y1, z1) clear of the hub, steps sideways to its raceway lane (y), and drops
# (upper arms, from above) or rises (lower arms, from below) at x = XV through a window in the raceway wall into HRN-003. The lower-arm holes are on the -t face (see D-202 CAD note):
# on the +t face the lead would leave at z -3 mm, level with the strut socket boss CGE-001 (x -65.8..-52, |z| <= 3.8, y >= 21 mm), which blocks every aft route at lane height.
CD_HW = 0.0026                              # conduit interior half width: bundle envelope radius 1.94 mm + 0.66 mm clearance (EST)
CD_T = RW_T                                 # conduit wall 0.6 mm (EST, as the raceway)
CD_TT = 0.012                               # bundle height above the tube axis at the top of the chimney (t, m)
CD_FL = 0.0064                              # conduit outer floor at t = 6.4 mm (inside the sleeve where the sleeve is: seat cut); interior from t = 7.0 mm
CD_UOFF = 0.0004                            # the bundle leaves the tube 0.4 mm inboard of the hole axis (u), so that its 4 mm bend (which hugs the outboard side) is centred in the 4.8 mm hole
CD_XCUT = 0.0045                            # the sideways step starts 4.5 mm ahead of the drop column (corner arcs of the bundle, r 4 mm)
XV = -0.053 + CD_DX                         # D-205: 3.8 mm aft (common.CD_DX); x of the drop column (bundle centre line)
XVH = XV + 0.0035                           # +x limit of the column interior (the 6 mm bend into the raceway swings the bundle 0.6..1.0 mm aft while it crosses the wall; strand radius 0.9)
CD_WX = (XV - CD_HW, XVH + 0.0004)  # T-083: window 0.4 mm longer aft (the longer X2216 lead route shifts the strand twist; strand 1 of E-HRN-03 touched the aft edge by 0.065 mm in collide run 1). Raceway window x range (the 6 mm bend of the bundle moves it 0.6..1.0 mm aft over the wall thickness)


def _cd_ut_yz(phi_deg, u, t):
    a = math.radians(phi_deg)
    return (u * math.cos(a) - t * math.sin(a), u * math.sin(a) + t * math.cos(a))


def cd_spec(st):
    """Geometry of conduit st (world metres): rotated-rectangle chimney + aft run (prism along x), corner box (sideways step), drop column, as outer and interior pieces."""
    T = TUBE_OF[st]
    xt, phi, sg, sig = TUBE_X[T], TUBE_PHI[T], STN_S[st], SIG[st]
    sy, sz = ST[st]
    u0 = sg * HOLE_S
    hw, w = CD_HW, CD_T
    y1, z1 = _cd_ut_yz(phi, u0, sig * CD_TT)
    yl = sy * (RW_YU if sz > 0 else RW_YL)
    t0o, t1o = sig * CD_FL, sig * (CD_TT + hw + w)
    t0i, t1i = sig * 0.0070, sig * (CD_TT + hw)
    po = [_cd_ut_yz(phi, u, t) for u, t in ((u0 - hw - w, t0o), (u0 + hw + w, t0o), (u0 + hw + w, t1o), (u0 - hw - w, t1o))]
    pi_ = [_cd_ut_yz(phi, u, t) for u, t in ((u0 - hw, t0i), (u0 + hw, t0i), (u0 + hw, t1i), (u0 - hw, t1i))]
    ya, yb = sorted((y1, yl))
    xr = XV - CD_XCUT
    up = sz > 0
    col_o_z = (RW_ZO[1], z1 + hw + w) if up else (z1 - hw - w, RW_ZO[0])
    col_i_z = (RW_ZO[1] - 0.0001, z1 + hw) if up else (z1 - hw, RW_ZO[0] + 0.0001)
    return dict(T=T, xt=xt, phi=phi, y1=y1, z1=z1, yl=yl, u0=u0, sig=sig,
                run_o=(po, xt - hw - w, xr), run_i=(pi_, xt - hw, xr + 0.0010),
                cor_o=((xr - w, ya - hw - w, z1 - hw - w), (XVH + w, yb + hw + w, z1 + hw + w)), cor_i=((xr, ya - hw, z1 - hw), (XVH, yb + hw, z1 + hw)),
                col_o=((XV - hw - w, yl - hw - w, col_o_z[0]), (XVH + w, yl + hw + w, col_o_z[1])), col_i=((XV - hw, yl - hw, col_i_z[0]), (XVH, yl + hw, col_i_z[1])))


CD = {st: cd_spec(st) for st in ST}


def _cd_masks(st, X, Y, Z):
    """Boolean arrays (outer union, interior union) of conduit st on points X, Y, Z (numpy)."""
    import numpy as np
    c = CD[st]
    out = np.zeros(X.shape, dtype=bool)
    inn = np.zeros(X.shape, dtype=bool)
    cp, sp = math.cos(math.radians(c['phi'])), math.sin(math.radians(c['phi']))
    U, Tt = Y * cp + Z * sp, -Y * sp + Z * cp
    hw, w, sig = CD_HW, CD_T, c['sig']
    for key, (a_lo, a_hi, t_lo, t_hi) in (('o', (c['u0'] - hw - w, c['u0'] + hw + w, CD_FL, CD_TT + hw + w)), ('i', (c['u0'] - hw, c['u0'] + hw, 0.0070, CD_TT + hw))):
        x0, x1 = (c['run_o'][1], c['run_o'][2]) if key == 'o' else (c['run_i'][1], c['run_i'][2])
        m = (X >= x0) & (X <= x1) & (U >= a_lo) & (U <= a_hi) & (sig * Tt >= t_lo) & (sig * Tt <= t_hi)
        if key == 'o':
            out |= m
        else:
            inn |= m
    for kk in ('cor', 'col'):
        for key in ('o', 'i'):
            lo, hi = c[kk + '_' + key]
            m = (X >= lo[0]) & (X <= hi[0]) & (Y >= lo[1]) & (Y <= hi[1]) & (Z >= lo[2]) & (Z <= hi[2])
            if key == 'o':
                out |= m
            else:
                inn |= m
    return out, inn


def cd_interior(st, p):
    import numpy as np
    return bool(_cd_masks(st, np.array([p[0]]), np.array([p[1]]), np.array([p[2]]))[1][0])


def cd_mass_g(st, h=0.0002):
    """Drawn conduit mass: (outer union - interior union - the sleeve, tube and doubler the conduit hugs) x 1.27, integrated on a grid of pitch h."""
    import numpy as np
    c = CD[st]
    lo = [c['run_o'][1]] + [min(c[k][0][i] for k in ('cor_o', 'col_o')) for i in (1, 2)]
    pts = [q for q in c['run_o'][0]]
    ys = [q[0] for q in pts] + [c['cor_o'][0][1], c['cor_o'][1][1], c['col_o'][0][1], c['col_o'][1][1]]
    zs = [q[1] for q in pts] + [c['cor_o'][0][2], c['cor_o'][1][2], c['col_o'][0][2], c['col_o'][1][2]]
    xs = np.arange(c['run_o'][1] + h / 2, c['col_o'][1][0], h)
    yy = np.arange(min(ys) + h / 2, max(ys), h)
    zz = np.arange(min(zs) + h / 2, max(zs), h)
    Y, Z = np.meshgrid(yy, zz, indexing='ij')
    cp, sp = math.cos(math.radians(c['phi'])), math.sin(math.radians(c['phi']))
    U, Tt = Y * cp + Z * sp, -Y * sp + Z * cp
    tot = 0
    for x in xs:
        X = np.full(Y.shape, x)
        o, i_ = _cd_masks(st, X, Y, Z)
        d2 = Tt * Tt + (x - c['xt']) ** 2
        dxx = np.abs(x - c['xt'])
        hub = ((np.abs(U) <= SLV_L) & (np.maximum(np.maximum(dxx, np.abs(Tt)), (dxx + np.abs(Tt)) / math.sqrt(2.0)) <= SLV_R)) | (d2 <= TUBE_RO ** 2) | ((np.abs(U) >= DBL_S0) & (np.abs(U) <= DBL_S1) & (d2 <= DBL_RO ** 2))
        tot += int(np.count_nonzero(o & ~i_ & ~hub))
    return tot * h ** 3 * 1e6 * RHO_PETG


def _rect_loop(a0, a1, b0, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def _area(l):
    return abs(_poly_area_(l))


def raceway_mass_g():
    wall = (RW_YO[1] - RW_YO[0]) * (RW_ZO[1] - RW_ZO[0]) - (RW_YI[1] - RW_YI[0]) * (RW_ZI[1] - RW_ZI[0])
    v = wall * (RW_X1 - RW_XI0) + (RW_YO[1] - RW_YO[0]) * (RW_ZO[1] - RW_ZO[0]) * (RW_XI0 - RW_XO0)
    v -= 2 * (CD_WX[1] - CD_WX[0]) * (2 * CD_HW) * RW_T          # windows for the upper and the lower bundle (D-202)
    return round(v * 1e6 * RHO_PETG, 2)


def hubhop_mass_g(st):
    return round(cd_mass_g(st), 2)


def enclosure_class(p):
    """'ARM' if the point is inside an arm tube bore or its 4.8 mm exit hole, 'RACE' if inside a printed raceway / hub conduit interior, 'GROOVE' in the foam ditch, else None
    (D-199, D-202). Mirror-symmetric in y for the raceway and ditch."""
    x, y, z = p
    ya = abs(y)
    e = 5e-5
    if RW_XI0 - e <= x <= RW_X1 + e and RW_YI[0] - e <= ya <= RW_YI[1] + e and RW_ZI[0] - e <= z <= RW_ZI[1] + e:
        return 'RACE'
    for st in ST:
        if cd_interior(st, p):
            return 'RACE'
    for st in ST:                                    # tube bore and exit hole
        T, sg, sig = TUBE_OF[st], STN_S[st], SIG[st]
        a = math.radians(TUBE_PHI[T])
        u, t = y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
        dx = x - TUBE_X[T]
        if dx * dx + t * t <= (TUBE_RI + e) ** 2 and abs(u) <= TUBE_HL:
            return 'ARM'
        if dx * dx + (u - sg * HOLE_S) ** 2 <= (HOLE_R + e) ** 2 and 0.0045 <= sig * t <= 0.0100:
            return 'ARM'
    if RW_X1 < x <= DITCH_X1 + e and RW_YI[0] - e <= ya <= RW_YI[1] + e and RW_ZI[0] - e <= z < zu(x):
        return 'GROOVE'
    return None


def build_raceway(ctx):
    """HRN-003-R / -L: closed printed channel under the tray plate; HRN-004-<station>: hub conduits (D-199, D-202)."""
    rw = ctx.part('HRN-003-R', rgb=(0.95, 0.75, 0.2))
    rw.prism('X', RW_XI0, [_rect_loop(RW_YO[0], RW_YO[1], RW_ZO[0], RW_ZO[1]), _rect_loop(RW_YI[0], RW_YI[1], RW_ZI[0], RW_ZI[1])], RW_X1 - RW_XI0, name='phase-lead raceway, 0.6 mm walls, closed section (D-199)')
    rw.box((RW_XO0, RW_YO[0], RW_ZO[0]), (RW_XI0, RW_YO[1], RW_ZO[1]), name='raceway front wall (D-199)')
    rw.cut_box((CD_WX[0], RW_YI[0], RW_ZI[1] - 0.0001), (CD_WX[1], RW_YU + CD_HW, RW_ZO[1] + 0.0001), name='window for the upper bundle drop (D-202)')
    rw.cut_box((CD_WX[0], RW_YL - CD_HW, RW_ZO[0] - 0.0001), (CD_WX[1], RW_YI[1], RW_ZI[0] + 0.0001), name='window for the lower bundle rise (D-202)')
    ctx.mirror('HRN-003-R', 'HRN-003-L', plane='XZ')
    for st in ST:
        c = CD[st]
        h = ctx.part('HRN-004-' + st, rgb=(0.95, 0.75, 0.2))
        po, x0o, x1o = c['run_o']
        pi_, x0i, x1i = c['run_i']
        h.prism('X', x0o, [po], x1o - x0o, name='hub conduit chimney and aft run, outer (D-202)')
        h.box(c['cor_o'][0], c['cor_o'][1], name='hub conduit sideways step, outer (D-202)')
        h.box(c['col_o'][0], c['col_o'][1], name='hub conduit drop column, outer (D-202)')
        h.cut_prism('X', x0i, [pi_], x1i - x0i, name='conduit chimney and run interior (D-202)')
        h.cut_box(c['cor_i'][0], c['cor_i'][1], name='conduit step interior (D-202)')
        h.cut_box(c['col_i'][0], c['col_i'][1], name='conduit column interior, open to the raceway window (D-202)')
        ctx.seat('HRN-004-' + st, 'CGE-001', 'conduit floor hugs the hub sleeve (D-202)')
        sy_ = 1 if c.get('y1', 1) >= 0 else -1
        yr = sorted((sy_ * 0.0136, sy_ * 0.0400))
        h.cut_box((HUB[0] + 0.024 - 0.0012, yr[0], 0.003), (HUB[0] + 0.024, yr[1], 0.011),
                  name='relief beside the tray pad flange (D-208: keeps the D-202 conduit shape the old 80 mm flange cut, so the conduit still slides past the flange corner)')
        ctx.seat('HRN-004-' + st, 'CGE-002-' + c['T'], 'conduit floor over the arm tube (D-202)')
        ctx.seat('HRN-004-' + st, 'CGE-009-' + st, 'conduit floor over the doubler (D-202)')


# ------------------------------------------------------------------ lane C constants (m)
PACK_L, PACK_W, PACK_H = 0.107, 0.033, 0.046                    # V T-077: RDQ Series 14.8 V 4S 2800 mAh 100C (sold with an XT60 on an 80 mm lead; the students re-terminate it to an XT90 female (sockets), AM-071 M-1), 107 x 33 x 46 mm, 270 g +-1 %, vendor lead 80 mm, JST-XH balance 35 mm (racedayquads.com/products/rdq-series-11-1v-4s-2800mah-100c-lipo-battery-xt60, read 2026-11-19, T079_cost_closure.md addendum). Orientation: 107 along y, 33 along x, 46 up (z): the 46 mm side cannot lie along x (T077_cad.md s1)
PAD_T = 1.0 * MM                            # D-199: anti-slip pad on the tray floor, 1.0 mm EST (silicone rubber sheet cut to 100 x 30 mm: thickness and density are EST, measure on arrival)
PACK_Z0 = 0.008 + PAD_T                     # the pack now stands on the drawn pad (tray plate top z 8.0)
PACK_R = 3.0 * MM                           # EST pouch corner radius under the shrink (not published): measure
LEAD_D = 3.0 * MM                           # EST pack-lead insulation OD (vendor lead, gauge "-": the RDQ page was not readable, AM-071): measure
LEAD_LEN = 0.080                            # V RDQ page 2026-11-19: vendor lead 80 mm (T-077; the Tattu 'about 100 mm' no longer applies). The drawn route is longer: see T077_cad.md exposed-wire table (extension splice)
LEAD_PITCH = 10.0 * MM                      # EST XT90 pin pitch (AM-071; was 7.2 mm for the XT60; no Amass drawing readable): measure on arrival
XT90_W, XT90_H = 20.8 * MM, 9.9 * MM        # EST, measure on arrival (AM-071 M-1): no Amass XT90 drawing was readable (china-amass XT90-2+2-F-SPEC.pdf has no text dimensions); the retailer figures are a search-snippet body footprint of about 20.8 x 9.9 mm (docs/audits/2026-11-29-AM071-vendor-scout.md s3, page not opened) and rotorama.com "pair 20 x 15 x 8 mm" (opened, conflicting: not used); caliper the XT90 pigtails (BOM W10) on arrival
XT90_L = 15.0 * MM                          # EST, measure on arrival: each half 15 mm so a mated pair is 30 mm (scout s3 snippet "about 29-31 mm long", page not opened)
XT90_CH = 2.0 * MM                          # EST keying chamfer on the lower corners (XT60 value kept; measure on arrival)
BAL_X = PACK_X_FLY[1] - 0.0009                  # D-199: balance lead leaves the end face 0.9 mm ahead of the pack's aft face, x 13.6 mm with the pack as flown (wires 3.0 / 1.2 mm)
PACK_XL = PACK_X_FLY[1] - 0.0050                            # EST: power leads leave the pack end face 5 mm ahead of its aft face, x 9.5 mm with the pack as flown; the 3.0 mm power strand clears the balance lead (T-077)
PACK_ZL = PACK_Z0 + PACK_H / 2              # lead exit height: mid thickness (EST)
LEAD_Y1 = 0.0635                            # EST: leads leave the end face (y +52.5 mm) 11 mm, then run aft on the skin outboard of the plate (half width 55)
_xt0 = 0.085 + AV_DX + 0.024 - 2 * XT90_L   # pack half (female, sockets) starts here (EST), aircraft half (male, pins) to _xt0 + 2 XT90_L; AM-071: the 30 mm XT90 pair (was 24 mm) starts 6 mm further forward so the aircraft half's back face stays at x 94 and the battery-tail geometry through the cover slot (x 101) is unchanged
XT_Z = max(zu(x) for x in (_xt0, _xt0 + 2 * XT90_L)) + XT90_H / 2 + 0.0002          # CALC: connector centre height, sits on the skin
STRAP_W, STRAP_T = 20 * MM, 1.6 * MM        # D-199: BOM W08 = STRIX Non-Slip Battery Strap 20 x 300 mm (V readymaderc, 2026-11-15; was 25 mm hook-and-loop EST); thickness EST
STRAP_YC = 0.035                            # T-077 p4 (D-224 rung 3a): two straps at y +-35 mm (20 mm wide: y 25..45), outboard of the hub collar (|y| <= 12) and of the raceway / conduits (|y| <= 24.2), inboard of the end walls (|y| 54)
STRAP_XI = (TRAY_X0 - 0.0003, TRAY_X1 + 0.0003)      # inner faces of the fore and aft legs: 0.3 mm outside the tray plate front (hub aft face, x -57) and aft end (x -2.8): each strap is a closed loop round the whole plate + pack, in the x-z plane
# T-335 (E2-14): block that fills the space ahead of the pack, so the pack cannot slide forward (12 g on 273 g = 32 N, E2-14): one XPS offcut of the wing foam, on the tray plate top, ahead of the pack
BLOCK_X = (PACK_X[0], PACK_X[0] + TRIM_FLY - 0.0005)    # from the forward-stop face of the pack (x -53.5, 0.6 mm behind the hub conduits) to 0.5 mm ahead of the flying pack: TRIM_FLY - 0.5 = 34.5 mm long
BLOCK_HY, BLOCK_H = 0.045, 0.020                        # |y| <= 45 mm (inside the end walls |y| 54; the strap legs run outside the tray, the conduits end at x -54.1), 20 mm high above the plate top (z 8..28)
STRAP_ZLIP = 0.0183                         # aft leg stands straight up to here: rear lip tab top (z 18.0, amodel/wing.py) + 0.3 mm
STRAP_ZB = 0.0059                           # inner face of the bottom run: 0.1 mm under the root pad underside (z 6.0), 0.9 mm under the plate (6.8)
STRAP_ZT = 0.0580                           # inner face of the top run: pack top (z 55.0) + 3.0 mm so the balance lead (drawn up to z 56.8 at the pack top edge) passes under it (first try 56.5 gave 0.27 mm overlap)
STRAP_CUT = 0.282                           # each strap cut to 282 mm (EST): the loop below + about 50 mm of overlap under the buckle; BOM W08 is 300 mm long


def strap_loop(t=0.0):
    """T-349b N3: closed (x, z) line of one pack strap, counter-clockwise, t outside its inner face. A tight strap runs straight from edge to edge: under the plate, up the aft end past the rear lip,
    over the balance lead at the pack's aft top edge, along the pack top (3 mm above it, room for the balance lead), over the pack's front top edge, down over the foam block's front edge to the plate front."""
    xf, xa = STRAP_XI; zk = 0.008 + BLOCK_H + 0.0003; x1, z1 = PACK_X_FLY[0] - 0.0003, PACK_Z0 + PACK_H + 0.0003
    pts = [(xf, STRAP_ZB), (xa, STRAP_ZB), (xa, STRAP_ZLIP), (BAL_X + 0.0015, STRAP_ZT), (xf + (x1 - xf) * (STRAP_ZT - zk) / (z1 - zk), STRAP_ZT), (xf, zk)]
    if not t: return pts
    out = []
    for i, p in enumerate(pts):                                             # every edge moved out by t, corners where the moved edges meet
        a, c = pts[i - 1], pts[(i + 1) % len(pts)]; n = []
        for q, r in ((a, p), (p, c)): L = math.hypot(r[0] - q[0], r[1] - q[1]); n.append(((r[1] - q[1]) / L, (q[0] - r[0]) / L))
        k = t / (1 + n[0][0] * n[1][0] + n[0][1] * n[1][1]); out.append((p[0] + k * (n[0][0] + n[1][0]), p[1] + k * (n[0][1] + n[1][1])))
    return out


X_GROUND = 0.3405                           # D-277 (T-141): pad aft face; pad 33 mm DOC (was 30 mm, X_GROUND 0.3375): pad runs from the shoe plate face XFIN_T + 0.0135 = 0.3075 to here; usable crush 22 mm (was 20)
FC_DX = float(os.environ.get('A_FC_DX', '0.0'))                     # T-115 sub-decision B2: FC (and carrier) shift aft, m (trial)
FC_X0 = 0.032 + FC_DX                                                  # T-077 p5 (R2, D-224 3b): Kakute H743-Wing board front edge. Board 45 x 30 mm, M2 holes on 25 x 25 mm (READ, knowledge/2026-12-22-kakute-h743-wing-layout.md): the orientation (45 mm along y, 30 along x, centre x 47 = 13 mm forward of the old stack centre) is my choice, so that the pack-side phase bundles can pass over it and the x room is that of the old 30 mm stack
GEL = 0.0030                                                           # (T-115: the foam-tape hard mount is replaced by the soft mount below; GEL kept for history)
T_PCB = 1.6 * MM                                                       # Kakute boards 1.6 mm (READ, knowledge/2026-12-22-kakute-h743-wing-layout.md s1); GPS and airspeed boards EST: measure
FC_LX, FC_LY = 0.030, 0.045                                            # V docs.holybro.com kakute-h743-wing 2026-11-20: 45 x 30 mm board (orientation mine)
FC_CX = FC_X0 + FC_LX / 2
FC_YC = -0.075                                                         # T-092 (D-239): board centre 75 mm off the wing centre along the spar, on the LEFT (-y) side (CAD +y = right wing, servo R). Reasons (T092_report.md s1): the pitch-gain benefit is the T-091 node s+-0.075 (beam FE symmetric in y); one enclosed annex of the bay cover instead of a tunnel past the GPS (GPS board y +27.5..52.5 is on +y); the RX UART and airspeed I2C leads go to -y anyway; cost: CG y moves from -1.66 mm by 28 g x 75 mm / total (about -1.3 mm, limit 5 mm, A-P4); FC hard mount unchanged (D-186)
FC_HOLES = [(FC_CX + sx * 0.0125, FC_YC + sy * 0.0125) for sx in (-1, 1) for sy in (-1, 1)]   # V 25 x 25 mm M2 pattern (docs.holybro.com kakute-h743-wing 2026-11-20); hole diameter -, drawn 2.2 mm clearance
# ---- T-115 / D-272 (AM-107): FC SOFT MOUNT, design mechanism/out/T115_design.md (Stage 5 s5.3 model): the board on four 2 mm spacers on an X-shaped 0.8 mm CF carrier plate on four pads at the corners of an 80 mm square centred on the FC (D-274: solid silicone Shore 30A, was Sorbothane)
SB_DX, SB_DY = 0.080, 0.080                       # D-272 sub-decisions D / E: pad rectangle 80 x 80 mm; pad centroid (FC_CX + 20 mm, FC_YC): the inboard row at x 27 (core tray slot to x 22.5 + 6 mm post + front wall), the outboard row at x 107; the FC stays at x 47 (the ESC front is at x 67), so its CG is 20 mm forward of the pad centroid (in the model, T115_impl.md E)
SB_L = 6.35 * MM                            # D-274: solid silicone Shore 30A, 0.25 in sheet (Zoro E-James 2830-1/4P, BOM S1); was Sorbothane 30 duro 0.25 in (D-272 sub-decision E); pad length along its inclined axis
SB_PHI = math.radians(35.26)                # compression axis tilt above horizontal, pointing in toward the pad centroid (tan^2 phi = 1/2: x = y = z translation stiffness for the +-45 deg radii)
SB_RUN, SB_RISE = SB_L * math.cos(SB_PHI), SB_L * math.sin(SB_PHI)
SB_Z0 = 2.5 * MM                            # lower pad end centre above the post top (pad plane ZP)
WG_HALF, WG_W = 2.5 * MM, 5.5 * MM           # wedge face half length (5 mm slope for a 4 mm pad) and wedge width (inside the 6 x 6 post, 45 deg turned)
CAR_HW, CAR_WSTOP = 6.0 * MM, 3.0 * MM       # carrier T-section web depth under the cap and the web stop before the tip (T115_impl.md: first plate mode 381 Hz, E 50 GPa EST)
SB_E, SB_FT, SB_ZETA = 1.142e6, 32.5, 0.14       # D-274 (T-133): Pa E of silicone Shore 30A, uncertain: 1.142 MPa by Gent's relation (departs from data below 40A) to 0.731 MPa by BS 903 (S = 100 erf(3.186e-4 sqrt(E))), Wikipedia 'Shore durometer' read 2026-12-05 (EST, no data sheet value); the model carries the Gent value, design translation 32.5 Hz (x, y, z), zeta: bench gate 0.035-0.14 (silicone tan delta 0.07-0.28 class, EST; TP-10b 7b measures it). Was Sorbothane 30: 0.658e6, 40.0, 0.40 (D-272)
CAR_T, CAR_W, CAR_RHO = 0.0005, 0.012, 1.6  # carrier: BOM T2 0.5 mm CF sheet, 12 mm wide T-section arms (cap + web of the same sheet), 1.6 g/cm3
CAR_PL = 0.037                              # central plate 37 x 37 mm under the FC (covers the 25 x 25 M2 pattern with 6 mm margin)
CAR_S0 = 0.020                              # strip start (distance from the FC centre along the strip axis, inside the central plate)
SPC_H, SPC_OD, SPC_ID = 0.002, 0.004, 0.0022   # four M2 spacers between the carrier and the board (Stage 5: 2 mm standoff); OD 4.0 / ID 2.2 mm drawn, printed PETG (D-291)
SB_ZC = ZP + SB_Z0 + SB_RISE + WG_HALF * math.cos(SB_PHI) + 0.0005     # carrier cap underside (the carrier wedge top is 0.5 mm under it at its face)
FC_MASS_G = 28.0                            # AVN-002 (28 g with USB extender)
SB_CX = FC_CX + 0.020                        # pad centroid x
SB_XY = [(FC_CX + dx_, FC_YC + sy * SB_DY / 2) for dx_ in (-0.020, 0.060) for sy in (-1, 1)]   # T-115: pad (post) centres (27 / 107, -35 / -115)
SB_SZC_ = None


def pad_dir(px, py):
    """unit vector (plan) from a pad toward the pad centroid"""
    vx, vy = SB_CX - px, FC_YC - py
    n_ = math.hypot(vx, vy)
    return vx / n_, vy / n_


def car_tips():
    """carrier tip = pad upper end centre in plan (post centre + run toward the centroid)"""
    out = []
    for (px, py) in SB_XY:
        ux_, uy_ = pad_dir(px, py)
        out.append((px + SB_RUN * ux_, py + SB_RUN * uy_))
    return out


def _car_pieces():
    """Carrier cap pieces (x, y polygons, m): central plate and four 12 mm arms from inside it to the pad upper-end tips (+ 4 mm past the tip over the pad end)."""
    c = [(FC_CX - CAR_PL / 2, FC_YC - CAR_PL / 2), (FC_CX + CAR_PL / 2, FC_YC - CAR_PL / 2), (FC_CX + CAR_PL / 2, FC_YC + CAR_PL / 2), (FC_CX - CAR_PL / 2, FC_YC + CAR_PL / 2)]
    out = [c]
    for (px, py) in car_tips():
        vx, vy = px - FC_CX, py - FC_YC
        L = math.hypot(vx, vy)
        ux, uy = vx / L, vy / L
        nx, ny = -uy, ux
        w = CAR_W / 2
        a0, a1 = CAR_S0, L + 0.004
        out.append([(FC_CX + ux * a0 + nx * w, FC_YC + uy * a0 + ny * w), (FC_CX + ux * a1 + nx * w, FC_YC + uy * a1 + ny * w),
                    (FC_CX + ux * a1 - nx * w, FC_YC + uy * a1 - ny * w), (FC_CX + ux * a0 - nx * w, FC_YC + uy * a0 - ny * w)])
    return out


def car_webs():
    """T-section webs (x, y polygon of the 0.5 mm web footprint, along the arm axis) from the plate edge to CAR_WSTOP before the tip; returns list of (polygon, length m)."""
    out = []
    for (px, py) in car_tips():
        vx, vy = px - FC_CX, py - FC_YC
        Lf = math.hypot(vx, vy)
        ux, uy = vx / Lf, vy / Lf
        nx, ny = -uy, ux
        s_ = max(abs(vx), abs(vy)) / (CAR_PL / 2)
        L0 = Lf / s_ if s_ > 1 else 0.0
        L1 = Lf - CAR_WSTOP
        w = CAR_T / 2
        out.append(([(FC_CX + ux * L0 + nx * w, FC_YC + uy * L0 + ny * w), (FC_CX + ux * L1 + nx * w, FC_YC + uy * L1 + ny * w),
                     (FC_CX + ux * L1 - nx * w, FC_YC + uy * L1 - ny * w), (FC_CX + ux * L0 - nx * w, FC_YC + uy * L0 - ny * w)], L1 - L0))
    return out



def pad_sz_polys():
    """(s, z) polygons in the vertical radial plane of a pad (s along the plan direction toward the pad centroid, origin at the post centre; z absolute): pad, lower wedge (on the post), upper wedge (under the carrier tip)."""
    sp_, cp_ = math.sin(SB_PHI), math.cos(SB_PHI)
    z0 = ZP + SB_Z0
    a = WG_HALF * sp_
    pad = []
    for A_, b_ in ((0.0, -SB_S / 2), (SB_L, -SB_S / 2), (SB_L, SB_S / 2), (0.0, SB_S / 2)):
        pad.append((A_ * cp_ - b_ * sp_, z0 + A_ * sp_ + b_ * cp_))
    lo = [(a, z0 - WG_HALF * cp_), (a, ZP), (-a, ZP), (-a, z0 + WG_HALF * cp_)]
    z1 = z0 + SB_RISE
    up = [(SB_RUN + a, z1 - WG_HALF * cp_), (SB_RUN - a, z1 + WG_HALF * cp_), (SB_RUN - a, SB_ZC), (SB_RUN + a, SB_ZC)]
    return pad, lo, up


def wedge_mass_g():
    _p, lo, up = pad_sz_polys()
    return 4 * (abs(_poly_area_(lo)) + abs(_poly_area_(up))) * WG_W * 1e6 * RHO_PETG_


def sz_prism_mesh(poly, px, py, halfw):
    """closed convex prism: polygon in the (s, z) radial plane of the pad at (px, py), extruded +-halfw across it; outward-wound triangles"""
    ux, uy = pad_dir(px, py)
    vx, vy = -uy, ux
    V = []
    for sgn in (-1, 1):
        for (s_, z_) in poly:
            V.append((px + s_ * ux + sgn * halfw * vx, py + s_ * uy + sgn * halfw * vy, z_))
    n = len(poly)
    F = []
    for k in range(1, n - 1):
        F.append((0, k, k + 1)); F.append((n, n + k + 1, n + k))
    for k in range(n):
        k2 = (k + 1) % n
        F.append((k, k2, n + k2)); F.append((k, n + k2, n + k))
    # orient by signed volume
    vol = 0.0
    for (a, b, c) in F:
        pa, pb, pc = V[a], V[b], V[c]
        vol += (pa[0] * (pb[1] * pc[2] - pb[2] * pc[1]) - pa[1] * (pb[0] * pc[2] - pb[2] * pc[0]) + pa[2] * (pb[0] * pc[1] - pb[1] * pc[0])) / 6.0
    if vol < 0:
        F = [(a, c, b) for (a, b, c) in F]
    return V, F



def car_raster(h=0.0002):
    """Area (m2) and second moments of area about the FC centre (Ixx = int y^2, Iyy = int x^2 dA) of the union of the carrier pieces, by raster at h, with the 4 M2 holes removed."""
    ps = _car_pieces()
    xs = [q[0] for pc in ps for q in pc]
    ys = [q[1] for pc in ps for q in pc]
    X, Y = np.meshgrid(np.arange(min(xs) + h / 2, max(xs), h), np.arange(min(ys) + h / 2, max(ys), h), indexing='ij')
    m = np.zeros(X.shape, dtype=bool)
    for pc in ps:
        ins = np.ones(X.shape, dtype=bool)
        sgn = 1.0 if sum(pc[k][0] * pc[(k + 1) % 4][1] - pc[(k + 1) % 4][0] * pc[k][1] for k in range(4)) > 0 else -1.0
        for k in range(4):
            (x0, y0), (x1, y1) = pc[k], pc[(k + 1) % 4]
            ins &= ((x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)) * sgn >= 0
        m |= ins
    for (hx, hy) in FC_HOLES:
        m &= ((X - hx) ** 2 + (Y - hy) ** 2) > (1.1 * MM) ** 2
    dA = h * h
    return float(m.sum() * dA), float(((Y[m] - FC_YC) ** 2).sum() * dA), float(((X[m] - FC_CX) ** 2).sum() * dA)


CAR_AREA, CAR_IXX, CAR_IYY = car_raster()
CAR_WEB_AREA = sum(l_ for _p, l_ in car_webs()) * CAR_HW        # m2 of web side face
CAR_G = (CAR_AREA * CAR_T + CAR_WEB_AREA * CAR_T) * 1e6 * CAR_RHO       # g: cap + central plate + webs, all cut from the 0.5 mm T2 sheet
SB_MTOT_KG = (FC_MASS_G + CAR_G) * 1e-3        # isolated mass (FC + carrier), kg
SB_S = 2.865 * MM                          # D-274 (T-133 phase 2): square pad side for 32.5 Hz with silicone 30A E 1.142 MPa EST on the drawn posts (t115_inc12.model_inc: x / y / z 32.5 / 32.7 / 32.5 Hz, rotation 76.2 / 137.3 / 76.2 Hz on the fin13 basis; mechanism/out/T133_screen.md Phase 2). Was 4.0 mm Sorbothane 30 (39.1 / 39.7 / 39.1 Hz). Sits on the unchanged 5 mm wedge faces
SB_RHO = 1.2                                # g/cm3 solid silicone density: EST (not read from a data sheet; was 1.3 Sorbothane)
FC_SOFT = _SOFT_ENV
FC_ZB = (SB_ZC + CAR_T + SPC_H) if FC_SOFT else (ZP + GEL)           # board underside: carrier cap underside SB_ZC, cap, spacers (hard mount was ZP + 3 mm tape)
FC_ZB_TOP = FC_ZB + T_PCB                   # top face of the lower (power) board: the battery pads
# T-301b: the real part is TWO boards. All dimensions: knowledge/2026-12-22-kakute-h743-wing-layout.md (READ = written in the source, SCALED = measured from its drawing or photo).
FC_GAP = 7.0 * MM                           # READ: gap between the boards
FC_ZF = FC_ZB_TOP + FC_GAP                  # underside of the flight (upper) board
FC_TOP = FC_ZF + T_PCB                      # top face of the flight board: signal pads, sockets, screw heads
FC_ENV_TOP = FC_ZB + 0.0146                 # READ: overall height 14.6 mm = top of the JST-GH sockets
FC_B = ((FC_X0, FC_YC - FC_LY / 2, FC_ZB), (FC_X0 + FC_LX, FC_YC + FC_LY / 2, FC_TOP))   # both boards


def fc_xy(r, a):
    """Board frame (r right of the arrow, a along the arrow, mm from the board centre) -> aircraft x, y (m). Arrow toward the left wing tip, top up (AHRS_ORIENTATION 6): x = X0 - r, y = Y0 - a."""
    return FC_CX - r * MM, FC_YC - a * MM


def _fc_grid():
    """The 77 through pads of the flight board (positions SCALED, pitch 2.54; names of revision RC04; revision RC02 names the front, left and aft-left grids differently): [(name, r, a)]."""
    g = []
    for a, nm in ((21.34, 'G 5V R7 T7 RTS CTS G G G G G G'), (18.80, 'G 5V CAM1 T3 R3 IO2 Vx Vx Vx Vx Vx Vx'), (16.26, 'G 5V CAM2 T2 R2 IO1 M14 M13 M12 M11 M10 M9')):
        g += [(n, -13.97 + 2.54 * i, a) for i, n in enumerate(nm.split())]
    for i in range(8):
        a = -8.89 + 2.54 * i
        g += [('M%d' % (i + 1), 8.75, a), ('Vx', 11.29, a), ('G', 13.83, a)]
    for a, nm in ((8.76, 'G G'), (6.23, '5V 9V'), (3.69, 'R6 V0'), (1.15, 'T6 T5')):
        g += [(n, r, a) for n, r in zip(nm.split(), (-13.50, -10.96))]
    for a, nm in ((-16.3, 'Curr2 R5 R8'), (-18.8, 'Vbat2 Buz+ T8'), (-21.4, 'G Buz- RSI')):
        g += [(n, r, a) for n, r in zip(nm.split(), (-13.75, -11.23, -8.69))]
    return g


FC_GRID = _fc_grid()
FC_STANDOFF_D = 4.2 * MM                    # SCALED
FC_HDR = (1.8, 10.6, 10.7 * MM, 4.6 * MM)   # SCALED: 2 x 5 board-to-board header, centre r, a, size along r and a
FC_SOCK_D = 4.05 * MM                       # READ: JST-GH side-entry body depth
FC_SOCKETS = (('GPS & I2C1', 6, 10.75 * MM, -0.5, -20.0, '-a'), ('I2C2', 4, 8.25 * MM, 10.2, -20.0, '-a'), ('CAN', 4, 8.25 * MM, -12.5, -5.2, '-r'))    # name, pins, body width (READ), centre r, a (SCALED), opening side
FC_USB = (-13.0, -5.5, 4.5 * MM, 8.7 * MM, 2.5 * MM)     # SCALED: JST-SH 6-pin socket of the USB lead under the flight board: centre r, a, size along r and a, height
FC_IMU = (0.0, 2.7, 3.0 * MM, 1.0 * MM)     # SCALED: ICM-42688-P on the flight board: centre r, a, side, height
GH_PITCH = 1.25 * MM                        # READ
GH_PLUG_L, GH_PLUG_H = 7.15 * MM, 4.35 * MM  # READ: mated JST-GH plug, overall depth from the socket back face, height; its width is drawn as the socket width (EST)
FC_PWR_A, FC_PWR_LA = -19.35, 6.1 * MM      # SCALED: power pads a -16.3 .. -22.4
FC_PWR = {'BI': ('BAT-IN pad', -12.8, 3.9 * MM), 'BO': ('BAT-OUT pad', 1.7, 4.1 * MM), 'GO': ('GND pad (ESC side)', 7.4, 4.1 * MM), 'GI': ('GND pad (battery side)', 12.7, 4.1 * MM)}      # SCALED: centre r, width


def _gh_plug_back(k):
    """y of the back face (wire side) of the plug mated in socket k (opening -a = +y)."""
    return fc_xy(0.0, FC_SOCKETS[k][4])[1] - FC_SOCK_D / 2 + GH_PLUG_L


# Wire ends (keys as before plus one key per conductor). ESC signals on M1..M4 + the ground pad of the M1 row; LEFT (-y) servo lead on M5 = SERVO5, RIGHT (+y) servo lead on M6 = SERVO6 (A.param SERVO5_FUNCTION 77, SERVO6_FUNCTION 78;
# until T-301b the CAD had them swapped); receiver on R5 / T5 (UART5 = SERIAL5, audit E4-3); GPS and airspeed leads plug into GPS & I2C1 and I2C2; battery pads on the lower board, all at the inboard edge.
FC_PADS = {k: fc_xy(r, a) + (FC_TOP,) for k, r, a in (
    [('M%d' % (i + 1), 8.75, -8.89 + 2.54 * i) for i in range(4)] + [('MG', 13.83, -8.89), ('ESC', 8.75, -5.08),
     ('S5', 8.75, 1.27), ('V5', 11.29, 1.27), ('G5', 13.83, 1.27), ('S6', 8.75, 3.81), ('V6', 11.29, 3.81), ('G6', 13.83, 3.81),
     ('R5', -11.23, -16.3), ('T5', -10.96, 1.15), ('RV', -13.50, 6.23), ('RG', -13.50, 8.76), ('RX', -10.96, 1.15)])}
FC_PADS.update({k: (fc_xy(FC_SOCKETS[i][3], 0.0)[0], _gh_plug_back(i) - 1.0 * MM, FC_TOP + GH_PLUG_H / 2) for k, i in (('GPS', 0), ('I2C', 1))})     # conductor ends 1 mm inside the plugs
# AM-071 C-1: the battery current passes through the FC current sensor: pack -> XT90 -> 12 AWG pair -> FC BAT-IN + GND -> FC BAT-OUT + GND -> 12 AWG pair -> ESC battery pads.
# Holybro pinout (docs.holybro.com/autopilot/kakute-h743-wing/pinout, read 2026-11-29): BAT-IN "Connect to Battery positive", BAT-OUT "Connect to ESC positive", GND; sensor 90 A continuous / 220 A peak, 36.36 A/V.
# T-301b: the pads lie in the 7 mm gap; the wires go in from the inboard (+y) side. The OUT pair takes BAT-OUT and the GND pad next to it; the ground of the IN pair takes the outer GND pad and passes over the OUT pair.
WIRE12_D = 3.6 * MM                         # EST 12 AWG silicone OD: no opened source (RMRC pages list no OD; scout s4); measure on arrival
WIRE12_P = 2.0 * MM                         # EST half pitch of a flat 12 AWG pair (strands 4.0 mm apart, 0.4 mm between the insulation surfaces)
FC_PWR_Y = fc_xy(0.0, FC_PWR_A)[1] - 0.8 * MM            # y of the conductor ends on the power pads (pad y -58.7 .. -52.6)
FC_PWR_XI, FC_PWR_XO = FC_X0 + 0.023, FC_X0 + 0.013      # x of the two pairs in the bay: IN 55, OUT 45
FC_PADS.update({k: (fc_xy(v[1], 0.0)[0], FC_PWR_Y, FC_ZB_TOP) for k, v in FC_PWR.items()})
RX_B = (((0.080, FC_YC - 0.0065), (0.102, FC_YC + 0.0065)) if FC_SOFT else ((0.102 + AV_DX, -0.0525), (0.124 + AV_DX, -0.0395)))   # V RadioMaster RP3 V2 22 x 13 x 4 mm (readymaderc 85670, 2026-11-15): 22 along x, 13 along y. D-272 sub-decision D: moved out of the pad row to x 80..102, y -81.5..-68.5 (the corridor between the two aft carrier arms, behind the FC)
RX_T = 4.0 * MM
GPS_B = ((0.045 + AV_DX, 0.0275), (0.070 + AV_DX, 0.0525))   # V TBS M10Q 25 x 25 x 7.7 mm (readymaderc 86501)
GPS_T = 7.7 * MM
AS_T = 8.0 * MM                             # EST
# D-208 pitot (AVN-006), its two short pneumatic lines (AVN-009-T / -S) and the airspeed board (AVN-005), all at the LEFT wing tip.
# RMRC publishes the kit contents and the tubing only (readymaderc RMRC-PIX-AIR-SEN, 2026-11-18: "Tubing Size: 2mm ID / 4mm OD", "approx. 0.5m";
# the replacement pitot page: "Pitot Tube (Prandtl Tube) with plastic attachment point"). Probe length, OD, the attachment block, the barbs and the
# board size are NOT published: every such dimension below is EST and must be measured on arrival (BUILD step E1).
# The board sits next to the probe (user 2026-11-18, "move the sensor board"): 2 x 39 mm of tubing instead of 2 x 388 mm (saves 7.6 g of silicone);
# the light 4-wire I2C lead runs inboard in a foam-core groove instead.
PIT_Y = -0.420                              # probe axis: 10 mm outboard of the fin rib saddle ring (|y| 0.35..0.41), 55 mm in from the tip (B/2 - 0.420 at B 0.95; was 30 mm at B 0.90, D-278: the pitot station is unchanged); prop discs end at |y| 0.309
PIT_X0, PIT_X1 = -0.130, 0.030              # EST probe 160 mm, tip 130 mm ahead of the LE; rear end in the plastic attachment block
PIT_R, PIT_RI = 0.0015, 0.0010              # EST 3 mm brass probe
PIT_B = (0.030, 0.038, 0.0045, 0.0030)      # EST plastic attachment block: x 30..38, half width 4.5 (y), half height 3.0 (z)
PIT_NR = 0.0010                             # EST barb OD 2.0 mm = the tubing bore (V RMRC 2 mm ID); a real barb is a slight press fit: measure
PIT_DY = {'T': 0.0022, 'S': -0.0022}        # EST barb positions on the block's rear face (+-2.2 mm in y: two 4 mm tubes side by side)
PT_D = 0.004                                # V RMRC silicone tubing OD 4 mm (ID 2 mm)
PT_XR, PT_ZT = 0.049, 0.0090                # tubes rise at x 49 (spar from x 54) and run aft at z 9 over the spar (top z 6; skin z 12.3 at x 60)
AS_B = ((0.069, PIT_Y - 0.0075), (0.084, PIT_Y + 0.0075))   # EST board 15 x 15 in a pocket aft of the spar (x <= 66), y -427.5..-412.5 (saddle ring to -410)
AS_ZB = 0.0035                              # board underside z 3.5 (sensor top z 11.5, skin z 12.3 at x 75)
AS_SX = (0.0715, 0.0785)                    # EST sensor body x range; its barbs point -x (forward) from x 71.5 to 66.5 at z PT_ZT
I2C_X = 0.1095                              # I2C lead groove x: T-077 p5: aft of the 40 mm rib socket (x <= 106.5; the CF clamshell cradle of D-221 is withdrawn, D-225/D-226), inside the bay cover (x <= 111.5), ahead of the servo pockets (x >= 127); was 0.095
I2C_ZD = zu(I2C_X) - 0.0065                 # deep under the servo-lead groove that crosses at |y| 0.19 (its bottom z ~6.9)
I2C_ZS = zu(I2C_X) - 0.0019                 # shallow over the fin rib tube at |y| 0.38 (its top z 7.0): T-077 p5: the skin is lower at x 109.5, so the 2 x 2 bundle (bottom z 7.4) sits 0.4 mm over the rib and the groove top (ZS + 1.7 = 10.15) stays under the skin (10.35)
I2C_XF, I2C_YF, I2C_YO, I2C_XB = 0.064, -0.335, -0.4085, 0.0875   # T-077 p8 (D-226): the 25 mm rib (|y| 370.5..395.5, z +-12.5, from x 70.5) fills the section, so the lead
                                            # crosses the fin node AHEAD of the rib nose: along x at |y| 335 to x 64 (over the spar, top z 6), along y through two 3 mm holes in the fin
                                            # bulkheads to |y| 408.5 (outboard of the plates, inboard of the board pocket |y| 412.5), aft to x 87.5 (behind the board), then to the plug
assert abs(I2C_X - CN_I2C[0]) < 1e-9 and abs(I2C_ZD - CN_I2C[1]) < 1e-9, 'wing.CN_I2C must equal the I2C groove crossing at |y| 60'
I2C_XD = 0.078                              # T-077 p5: the lead leaves the cover lane z 22 and drops into the core at x 78, 5 mm ahead of the RX UART drop (x 83), then runs aft in a deep groove along x at |y| UART_Y to I2C_X
I2C_ZH = 0.0220                             # T-022 Q4: height of the I2C lead in the cover lane (above the servo-lead drop column at x 83, below the UART)
UART_ZH, UART_ZL = 0.0250, 0.0195           # T-022 Q4: UART lane height under the roof step (aft of x 83), and inside the RX hood (roof inner face 21.3 mm)
SV_X0, SV_X1, SV_DY, SV_Z0 = 0.1270, 0.1554, 0.01335, -0.0013 - WING_DZ    # SERVO.md: EMAX ES3054HV 28.4 x 13.0 x 26.7 (servodatabase / getfpv, 2026-11-15); ears, output boss: "-" (no drawing)
SV_XS = 0.1405                              # spline axis x (kept; spline axis is vertical, arm turns in the x-y plane)
ARM_R = 8.5 * MM                            # D-212 rev 2: servo arm hole 8.5 mm from the spline axis (was 12; the ES3054HV arm hole row is not published, "-": drill #48 (1.93 mm, D-269) at 8.5 mm and measure; window 7.8..8.97 mm, review m-4). Horn / arm = 1.077 keeps the proof claim ratio (was 12.9 / 12 = 1.075)
ARM_Z0 = SV_Z1                              # arm sits on the case top (output boss height "-": measure; a real boss lifts the arm)
ARM_T = 2.0 * MM                            # EST arm thickness
ARM_Z1 = ARM_Z0 + ARM_T
ROD_D = 0.072 * 25.4 * MM                   # D-269: V DuBro 2-56 rod 0.072 in = 1.83 mm (RMRC page read 2026-12-02); was the RMRC set's 1.2 mm rod, which failed the beam-column check at 1.5 x the 56.9 N stall force
ROD_KEEP = 0.3 * MM                         # vertical freedom of the Z-bend leg in its hole: from the rod resting on the arm top up to the printed keeper bridge (MEC-008, D-212 rev 3; 0.3 mm is the drawn gap, print tolerance EST). Boss height under the arm "-": if a measured boss lifts the arm, ARM_Z0 and every height above it (rod, horn hole, keeper) follow the measured value before printing
ROD_Z = ARM_Z1 + ROD_D / 2 + ROD_KEEP / 2   # CALC 9.45 mm: rod axis at the middle of its vertical freedom (9.30 resting on the arm, 9.60 against the keeper); the rod is NOT a fixed-height point, mechanism/linkage_core.py models the arm joint as prismatic in z over [ROD_Z - KEEP/2, ROD_Z + KEEP/2]
ROD_LEG_GAP = 0.25 * MM                     # T-020 rung 2: the wire's leg end stops 0.25 mm inside the arm hole at the mid joint height (leg length from the rod axis ROD_LEG_L = 2.50 mm, a cut dimension, tolerance EST +-0.2 mm). The leg is rigid with the rod, so at the lo state (rod resting on the arm, 0.15 mm lower) its end is still 0.10 mm above the servo case top (the arm sits on the case, no tail below it); at hi it is 1.60 mm inside the 2 mm arm. Was 0.1 mm: the lo state then put the end 0.05 mm into the case (mesh sweep T-020)
ROD_LEG_L = ROD_Z - ARM_Z0 - ROD_LEG_GAP    # CALC 2.50 mm, rod axis to leg end
ROD_GAP = ROD_KEEP / 2                      # rod bottom to arm top at the mid position (0 when the rod rests on the arm)
HORN_R = ROD_Z - HINGE_Z                    # CALC 9.155 mm: hole DIRECTLY ABOVE the hinge axis at the rod height, so the horn is perpendicular to the rod at neutral (D-212 rev 2; was 12.9 on the 44 deg line)
HORN_XH = XH                                # D-212: hole x = hinge x (was XH + 9.24 mm, 44 deg up-and-aft of the hinge)
HORN_T = 2.0 * MM                           # TOTAL horn thickness (D-271: head and blade are 0.5 mm CF / 1.0 mm PETG / 0.5 mm CF = 2.0 mm, the rib below the skin is 2.0 mm PETG). D-212 rev 3: the horn is ONE flat printed PETG profile 2 mm thick (blade above the skin + rib through the elevon), printed lying flat so every bending stress is in the layer plane
HORN_PX0 = XH + 0.0025                      # front edge of the stem and of the rib, 2.5 mm aft of the hinge line (a part from 0.8 mm aft measured 0.41 mm into the coarse 8-sample elevon nose in the mesh gate, D-212)
HORN_BX1 = XH + 0.0240                      # D-212 rev 3 (review M-3, C-1): blade base aft edge at the skin, 21.5 mm root (was a 5 mm stem on a 1 mm plate); straight aft edge up to the head. 24 rather than 14 mm spreads the horn moment into the rib (foundation peak -25 %, linkage_loads_check.py)
HORN_RIB_X1 = XH + 0.0550                   # D-212 rev 3 (review C-1): rib aft end 55 mm aft of the hinge line (elevon chord 61.25; depth there 1.1 mm); the rib is let into a slot through the full elevon depth
HORN_RIB_IN = 0.2 * MM                      # rib top / bottom edges 0.2 mm inside the skin lines zu / zl (epoxy and the re-taped skin cover them)
HORN_SLOT_W = HORN_T + 0.2 * MM             # slot through the elevon 2.2 mm wide (0.1 mm epoxy each side), cut with a 2 mm saw / hot wire guide
HORN_SLOT_X = (HORN_PX0 - 0.0001, HORN_RIB_X1 + 0.0001)
HORN_HOLE_D = 0.042 * 25.4 * MM          # D-271 (T-114): horn hole drilled with a #58 drill (0.0420 in = 1.067 mm; 0.067 mm on the 1.0 mm clevis pin; K5 needs >= 0.06 mm). Was 1.1 mm reamed (0.1 mm, D-212 rev 3 review M-4): the free play was 1.239 deg against 1 deg. Drilled through the CF cheeks and the PETG core together. Drilled clearance is measured at E1
ARM_HOLE_D = 1.90 * MM                      # D-271 (T-114): arm hole drilled 1.90 mm metric (0.071 mm on the 1.83 mm rod; K5 needs >= 0.07 mm for the 1.0 deg leg tilt). Was rod + 0.1 mm = 1.93 mm (#48, D-269); a metric 1.90 mm drill is stock
HORN_CF_T = 0.5 * MM                        # D-271 (T-114): CF cheek plate thickness, BOM T2 0.5 mm CF sheet (waterjet / saw cut), one on each face of the horn head and blade
HORN_CORE_T = HORN_T - 2 * HORN_CF_T        # D-271: PETG core 1.0 mm over the head and blade (the same 2.0 mm total, so the clevis fits as before)
RHO_CF_SHEET_ = 1.6                         # g/cm3, CF sheet (ACP PDS, as wing.py RHO_CF_SHEET)
ROD_Y = lambda sy: sy * (SERVO_Y - ARM_R)   # arm tip (neutral) and horn hole share this y: the rod runs parallel to x
HORN_HR = 2.5 * MM                          # EST head radius round the hole: 1.95 mm of PETG round the 1.1 mm hole (AM-071 M-2: was 2.2 mm / 1.65 mm; the servo rail is the Kakute's 8 V jumper setting, 8 V stall torque 0.440 N m EST, so the stall-load shear-out ligament grows with the load)
HORN_TOP = ROD_Z + HORN_HR                  # EST blade top
# Z-bend keeper (D-212 rev 3, review M-5): printed PETG strip clamped under the arm screw (M2 x 8, was x 6). A 1.5 mm spacer on the arm top and a 1.0 mm bridge (0.8 mm before AM-071) whose underside is the
# rod top in the "hi" state of the joint (ROD_Z + ROD_KEEP / 2 + ROD_D / 2 = 10.20 mm): the bridge covers the Z-bend leg and the bend, so the rod cannot lift more than ROD_KEEP.
# Arm-local frame: a from the spline axis towards the arm hole, b = sy * (-u_y, u_x) (= +x, towards the horn, at neutral).
KEEP_T = 1.0 * MM                           # AM-071 M-2: keeper bridge MEC-008 1.0 mm (was 0.8 mm) for the 8 V stall load (0.440 N m EST, +10.7 % over the 7.2 V basis)
KEEP_Z0 = ROD_Z + ROD_KEEP / 2 + ROD_D / 2  # CALC 10.20 mm bridge underside
KEEP_Z1 = KEEP_Z0 + KEEP_T
KEEP_A0 = -2.0 * MM                         # strip starts 2 mm behind the spline axis (round the screw)
KEEP_SP1 = ARM_R - 2.0 * MM                 # spacer ends 2 mm short of the hole centre: clear of the rod over the +-23 deg servo travel (>= 0.66 mm)
KEEP_A1 = ARM_R + 1.6 * MM                  # bridge reaches 1.6 mm past the hole centre
KEEP_B = (-1.5 * MM, 1.6 * MM)              # bridge across the arm; the spacer is -1.5 .. +1.5 mm
ARM_SCREW_L = 0.008                         # M2 x 8 pan (stock): clamps keeper (2.3 mm) + arm (2.0 mm), 3.7 mm into the output shaft (M2 x 6 through the bare arm gave 4.0 mm)


def horn_zb():
    """Skin height at the stem front (kept for callers): the blade base starts on the skin, the rib continues below it."""
    return zu(HORN_PX0)


def horn_profile(n=10, ns=24):
    """D-212 rev 3 horn outline (x, z), one closed polygon: round head whose centre is the hole, directly above the hinge axis and reaching forward over
    the hinge line; blade from 2.5 to 24 mm aft of the hinge line at the skin with a straight aft edge up to the head; below the skin a rib through the
    elevon from 2.5 to 55 mm aft of the hinge line, its edges 0.2 mm inside zu / zl."""
    zlo = ROD_Z - HORN_HR
    pts = [(HORN_XH + 0.0050, HORN_TOP), (HORN_XH, HORN_TOP)]
    pts += [(HORN_XH + HORN_HR * math.cos(math.radians(90 + 180 * i / n)), ROD_Z + HORN_HR * math.sin(math.radians(90 + 180 * i / n))) for i in range(1, n)]
    pts += [(HORN_XH, zlo), (HORN_PX0, zu(HORN_PX0))]                  # sloped neck front edge: head bottom to the stem front on the skin (stays aft of the hinge line at +-21 deg)
    xs = [HORN_PX0 + (HORN_RIB_X1 - HORN_PX0) * i / ns for i in range(ns + 1)]
    pts += [(x, zl(x) + HORN_RIB_IN) for x in xs]                       # rib bottom edge, front to aft
    xt = [x for x in reversed(xs) if x > HORN_BX1] + [HORN_BX1]
    pts += [(x, zu(x) - HORN_RIB_IN) for x in xt]                       # rib top edge, aft to the blade base
    return pts


def horn_blade_loop(zb=None, n=10):
    """Kept name: the horn outline (the whole profile, blade and rib)."""
    return horn_profile(n)


def horn_skin_line(n=10):
    """Skin line (upper surface zu) from the stem front to the blade base aft edge, front to aft."""
    xs = [HORN_PX0 + (HORN_BX1 - HORN_PX0) * i / n for i in range(n + 1)]
    return [(x, zu(x)) for x in xs]


def horn_cheek_profile(n=10):
    """D-271 (T-114): outline of one CF cheek = the horn head and blade down to the skin line (the part of horn_profile() above the upper skin). Same outline for the PETG core above the skin."""
    zlo = ROD_Z - HORN_HR
    pts = [(HORN_XH + 0.0050, HORN_TOP), (HORN_XH, HORN_TOP)]
    pts += [(HORN_XH + HORN_HR * math.cos(math.radians(90 + 180 * i / n)), ROD_Z + HORN_HR * math.sin(math.radians(90 + 180 * i / n))) for i in range(1, n)]
    pts += [(HORN_XH, zlo)]
    pts += horn_skin_line(n)                                          # head bottom -> stem front on the skin -> along the skin to the blade base aft edge (neck front edge is the first segment)
    return pts


def horn_rib_profile(ns=24):
    """D-271 (T-114): the 2.0 mm PETG rib below the skin line (what horn_profile() has under the upper skin): front edge at the stem front, bottom edge, top edge 0.2 mm inside the skin aft of the blade base, then the skin line back to the front."""
    xs = [HORN_PX0 + (HORN_RIB_X1 - HORN_PX0) * i / ns for i in range(ns + 1)]
    pts = [(HORN_PX0, zu(HORN_PX0))]
    pts += [(x, zl(x) + HORN_RIB_IN) for x in xs]
    xt = [x for x in reversed(xs) if x > HORN_BX1] + [HORN_BX1]
    pts += [(x, zu(x) - HORN_RIB_IN) for x in xt]
    pts += [(x, zu(x)) for x, _ in reversed(horn_skin_line())]       # up the 0.2 mm step at the blade base, then the skin line back to the front
    return pts


def poly_area(pl):
    return abs(sum(pl[i][0] * pl[(i + 1) % len(pl)][1] - pl[(i + 1) % len(pl)][0] * pl[i][1] for i in range(len(pl)))) / 2


def horn_mass_g():
    """CALC mass of the printed PETG horn core from the drawn volume (D-271): head and blade outline x 1.0 mm + rib outline x 2.0 mm - the hole (1.0 mm core)."""
    hole = math.pi * (HORN_HOLE_D / 2) ** 2
    vol = (poly_area(horn_cheek_profile()) - hole) * HORN_CORE_T + poly_area(horn_rib_profile()) * HORN_T
    return vol * 1e6 * RHO_PETG


def horn_cheeks_mass_g():
    """CALC mass of the two CF cheeks of one horn (D-271): outline - hole, x 0.5 mm, x 2, CF sheet 1.6 g/cm3."""
    hole = math.pi * (HORN_HOLE_D / 2) ** 2
    return (poly_area(horn_cheek_profile()) - hole) * HORN_CF_T * 2 * 1e6 * RHO_CF_SHEET_


def keeper_loops(sy, theta=0.0):
    """(spacer loop, bridge loop, screw hole loop) in x-y for side sy and servo angle theta (CCW about +z)."""
    yc = sy * SERVO_Y
    ux, uy = sy * math.sin(theta), -sy * math.cos(theta)
    bx, by = sy * -uy, sy * ux
    def rect(a0, a1, b0, b1):
        return [(SV_XS + a * ux + b * bx, yc + a * uy + b * by) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    hole = [(SV_XS + 1.1 * MM * math.cos(2 * math.pi * i / 12), yc + 1.1 * MM * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    return rect(KEEP_A0, KEEP_SP1, -1.5 * MM, 1.5 * MM), rect(KEEP_A0, KEEP_A1, KEEP_B[0], KEEP_B[1]), hole


def keeper_mass_g():
    sp, br, _h = keeper_loops(1)
    hole = math.pi * (1.1 * MM) ** 2
    vol = (poly_area(sp) - hole) * (KEEP_Z0 - ARM_Z1) + (poly_area(br) - hole) * KEEP_T
    return vol * 1e6 * RHO_PETG


SPLINE_TEETH = 23                           # V readymaderc 85975 "23T output gear spline" (read 2026-11-15); the old stack said 25T (ES3352 copy): RESOLVED to 23T

# hardware masses CALC (HW_DIMS M2: pan dk 3.8 k 1.6; thin nut af 4.0 m 1.2; nut ISO 4035/DIN 439 EST)
FCS_L = {}                                  # per-hole screw length, filled below
_NUT_M = 1.2 * MM


def _nut_bottom(x):
    if not FC_SOFT:
        return max(zu(x + dx) for dx in (-2.4 * MM, 0.0, 2.4 * MM)) + 0.0001
    return SB_ZC - _NUT_M                 # T-115: the thin nut sits under the carrier central plate (plate bottom z SB_ZC)


FCS_STOCK_LEN = (0.006, 0.008, 0.010, 0.012, 0.016, 0.020, 0.025)   # stock M2 pan-screw lengths (T-301b: the screw head sits on the flight board and the shank runs through the standoffs, the lower board, the spacers and the carrier to the nut: 13.9 mm to the nut underside, so M2 x 16; the shortest stock length that reaches is taken)
FCS_L = {h: next(L for L in FCS_STOCK_LEN if L >= FC_TOP - _nut_bottom(h[0]) - 0.0001) for h in FC_HOLES}
M_FC_SCREWS = round(sum(_g_screw(2.0 * MM, L, 3.8 * MM, 1.6 * MM) for L in FCS_L.values()), 2)
M_FC_NUTS = round(4 * _g_nut(4.0 * MM, _NUT_M, 2.0 * MM), 2)
M_FC_SET = round(M_FC_SCREWS + M_FC_NUTS, 2)    # HWC-001 screws + HWC-003 nuts (nuts are seated in the plate before the plate goes on the skin: separate build step)
M_ARM_SCREW = round(_g_screw(2.0 * MM, ARM_SCREW_L, 3.8 * MM, 1.6 * MM), 2)     # M2 x 8 pan (D-212 rev 3: clamps the Z-bend keeper; was M2 x 6)
M_XT90_F = 4.5                              # EST g: one XT90 half, here the aircraft tail (pins) (AM-071; no opened mass source: weigh on arrival); the 12 AWG power pairs (old tail 5 g) are itemised in HRN-001 from the CAD routes
M_STRAP = 5.5                               # V 5.5 g each: readymaderc STRIX Non-Slip Battery Strap 20 x 300 mm (page read 2026-11-15; was EST 3.0 g for a 25 mm hook-and-loop)


# ------------------------------------------------------------------ parts
# power / avionics
P('PWR-001', 'Pack RDQ Series 2800 mAh 4S 100C, XT60 as sold re-terminated to an XT90 female, sockets (BOM W10 pigtail cut to 25 mm and lap-spliced, AM-071 review N-6) (107 x 33 x 46 mm, 270 g, T-077; + 3.4 g EST: XT90 half 4.5 g - XT60 3.0 g + 2 x 25 mm of 12 AWG at 38 g/m)', 'power', 273.4, 'LiPo', 'buy', 'source')
_sl = strap_loop(); STRAP_LOOP = sum(math.dist(_sl[i - 1], _sl[i]) for i in range(len(_sl)))    # CALC: inner perimeter of one drawn loop
P('PWR-002', 'Pack straps x2: 20 mm webbing with buckle, each cut to %.0f mm (inner loop %.0f mm, the rest is overlap, EST), at y +-35 mm, each a closed loop round the tray plate, the front edge of the foam block and the pack; buckle not drawn; BOM W08 STRIX 20 x 300 mm covers each loop; mass scaled 5.5 g x length / 300 mm per strap, EST (11 g if both are used uncut)' % (STRAP_CUT * 1e3, STRAP_LOOP * 1e3), 'power', round(2 * M_STRAP * STRAP_CUT / 0.300, 1), 'nylon webbing + plastic buckle', 'buy')
PAD_M = round(0.100 * 0.030 * PAD_T * 1.15 * 1e6, 1)     # g: 100 x 30 x 1 mm, silicone rubber 1.15 g/cm3 (EST)
P('PWR-003', 'Anti-slip pad 100 x 30 x 1.0 mm on the tray floor (BOM W09, non-slip shelf liner since D-291; thickness EST, mass EST as silicone sheet 1.15 g/cm3: weigh the liner)', 'power', PAD_M, 'non-slip shelf liner (foamed PVC on mesh, EST)', 'buy')
BLOCK_G = round((BLOCK_X[1] - BLOCK_X[0]) * 2 * BLOCK_HY * BLOCK_H * 25.0 * 1000.0, 2)     # g: drawn volume x 25 kg/m3
P('PWR-004', 'Pack forward block (T-335, E2-14): XPS 25 kg/m3, offcut of the wing foam (BOM R01, $0), %.1f x %.0f x %.0f mm, bonded on the tray plate ahead of the pack at its flying position (%.0f mm aft of the forward stop); stops the pack sliding forward; mass = drawn volume x 25 kg/m3' % ((BLOCK_X[1] - BLOCK_X[0]) * 1e3, 2 * BLOCK_HY * 1e3, BLOCK_H * 1e3, TRIM_FLY * 1e3), 'power', BLOCK_G, 'XPS foam 25 kg/m3')
P('AVN-010', 'R2 mounting bosses (T-073 R2, T-077 p5): 4 FC pad posts 6 x 6 mm on the 80 mm square, no holes, 4 ESC bosses 6 x 6 on the 20 x 20 pattern, 4 GPS corner pads 6 x 6 and 2 RX strip pads 5 x 11 mm (T-073 s.R2 Phase 2: GPS / RX pads), each up to the pad plane ZP (heights from the skin), bonded to the skin, printed PETG 6 x 6 x h (T-070); mass = drawn volume x T-067 basis', 'avionics', 4.0, 'PETG (printed)')   # replaces AVN-001 (plate 17.91 g)
P('AVN-002', 'Flight controller Holybro Kakute H743-Wing: two 45 x 30 x 1.6 mm boards 7.0 mm apart, 14.6 mm overall, M2 holes 2.2 mm on 25 x 25 mm, 28 g with USB extender (READ, knowledge/2026-12-22-kakute-h743-wing-layout.md); drawn at SCALED positions: lower (power) board with the battery pads, four standoffs, 2 x 5 header, flight board with its 77 pads (names of revision RC04), JST-GH sockets GPS & I2C1, I2C2 and CAN, USB lead socket underneath, IMU, arrow, and the two plugs of the GPS and airspeed leads (plug width EST); corner radius EST 1.5 mm; not drawn because no height or size is published: chips, shunt, SD slot, USB extender board; mounted with the arrow to the left wing tip, top up (AHRS_ORIENTATION 6 = yaw 270); position (T-092, D-239): board centre x 47 mm, y -75 mm (75 mm off the wing centre, left side, on the soft mount)', 'avionics', 28.0, 'PCB', 'buy', 'bus')
if FC_SOFT:
    P('AVN-007', 'Solid silicone Shore 30A pads x4 (D-274 / T-133: FC soft mount, replaces the D-272 Sorbothane 30 pads): %.2f x %.2f mm x %.2f mm each (0.25 in sheet, cut into square strips), compression axis inclined %.2f deg above horizontal pointing toward the pad centroid; E 0.73-1.14 MPa (BS 903 / Gent) from Shore 30A, G = E / 3, EST; cut 3.6 mm and trimmed to the TP-10b 7b band (2.87-3.35 mm); design translation 32.5 Hz, damping ratio 0.035-0.14 (bench gate TP-10b 7b); density %.1f g/cm3 EST; vendor part and price: BOM S1 (Zoro E-James 2830-1/4P)' % (SB_S * 1e3, SB_S * 1e3, SB_L * 1e3, math.degrees(SB_PHI), SB_RHO), 'avionics', round(4 * SB_S * SB_S * SB_L * 1e6 * SB_RHO, 3), 'silicone rubber Shore 30A', 'buy')
    P('AVN-011', 'FC carrier (T-115 / D-272 sub-decisions D, E): BOM T2 0.5 mm CF sheet, all parts cut from the same sheet: central 37 x 37 mm plate under the FC and four 12 mm arms to the pad tips (cap), each with a T-section web strip (%.0f mm deep, 0.5 mm, stops %.0f mm before the tip) bonded on edge under the cap; 4 M2 holes 2.2 mm on the FC 25 x 25 pattern; first plate mode 381 Hz (E 50 GPa EST, t115_inc12.py); mass = (cap raster area %.0f mm2 + web side area %.0f mm2) x 0.5 mm x 1.6 g/cm3' % (CAR_HW * 1e3, CAR_WSTOP * 1e3, CAR_AREA * 1e6, CAR_WEB_AREA * 1e6), 'avionics', round(CAR_G, 2), 'CFRP sheet', 'make')
    P('AVN-013', 'Pad wedges x8 (T-115 / D-272 sub-decision E): printed PETG, four on the FC posts and four under the carrier arm tips, each a trapezoid prism %.1f mm wide whose face (normal tilted %.2f deg above horizontal) carries the pad end; mass = drawn volume x 1.27 g/cm3 (EST)' % (WG_W * 1e3, math.degrees(SB_PHI)), 'avionics', round(wedge_mass_g(), 3), 'PETG (printed)', 'make')
    P('AVN-012', 'M2 spacers x4 (T-115 / D-272, D-291): printed PETG, OD 4.0 x ID 2.2 x 2.0 mm between the carrier and the FC board (Stage 5: 2 mm standoff)', 'avionics', round(4 * math.pi / 4 * (SPC_OD ** 2 - SPC_ID ** 2) * SPC_H * 1e6 * 1.27, 3), 'PETG (printed)', 'make')
else:
    P('AVN-007', 'Foam-tape pads x4 (FC hard mount, 3.0 mm)', 'avionics', 1.0, 'VHB-class foam tape', 'buy')
P('AVN-003', 'Receiver RP3 V2 ELRS', 'avionics', 4.6, 'PCB', 'buy', 'sink')       # V 4.6 g with antennas (readymaderc 85670)
P('AVN-004', 'GPS TBS M10Q + compass', 'avionics', 13.5, 'PCB', 'buy', 'sink')
P('AVN-005', 'Airspeed sensor MS4525 board', 'avionics', 3.0, 'PCB', 'buy', 'sink')
P('AVN-006', 'Pitot-static probe (RMRC kit; size not published: EST 166 x 3 mm, measure)', 'avionics', 5.0, 'brass tube', 'buy')
for _k, _n in (('T', 'total'), ('S', 'static')):    # D-208: mass and length set after pitot_paths() exists (end of file)
    P('AVN-009-' + _k, 'Pitot line, %s pressure: silicone tubing 2 / 4 mm (V RMRC)' % _n, 'avionics', 0.0, 'silicone rubber', 'buy')
P('AVN-008', 'Bay cover (D-198, T-022 Q4): %.1f mm printed PETG hood over the FC (T-092: now at y -75 under the FC annex, x 22.5-72.2, y -99 to -26.5), ESC and the phase-lead runs from the foam ditch to the ESC pads, with a low annex (RX hood) over the receiver enclosing the RX UART lead; bottom-open slots for the GPS lead, the battery tail and the two antennas' % (COV_T * 1e3), 'avionics', cover_mass_g(), 'PETG (printed)')
P('HWC-001', 'FC mounting screws: 4 x M2 x %.0f pan screw through both FC boards and the standoffs (T-301b; stock length)' % (max(FCS_L.values()) * 1e3) + '', 'avionics', M_FC_SCREWS, 'A2 stainless', 'buy')
P('HWC-003', ('FC mounting nuts: 4 x M2 thin nut (DIN 439 1.2 mm) under the carrier central plate (soft mount: the screws never reach the wing bosses, T-135)' if FC_SOFT else 'FC mounting nuts: 4 x M2 thin nut (DIN 439 1.2 mm) in the boss hex pockets'), 'avionics', M_FC_NUTS, 'A2 stainless', 'buy')
# mechanisms (30 g with linkage)
for s in 'RL':
    P('MEC-001-' + s, 'Servo EMAX ES3054HV (%s)' % s, 'mechanisms', 20.5, 'plastic / metal gear', 'buy', 'sink')
    P('MEC-002-' + s, 'Servo arm (%s)' % s, 'mechanisms', 1.0, 'nylon', 'buy')
    P('MEC-003-' + s, 'Pushrod DuBro 2-56 rod 1.83 mm with Z-bend and spring-steel Kwik-Link clevis (%s, D-269; link 1 g per DuBro #109 page, rod 45 mm x 1.83 mm steel 0.94 g, CALC; link dimensions not published: clevis drawn EST)' % s, 'mechanisms', 1.94, 'steel', 'buy')
    P('MEC-005-' + s, 'Clevis pin of the Kwik-Link, drawn 1.0 x 4.4 mm EST (%s; D-269: DuBro publishes no pin diameter, caliper on arrival); mass CALC steel' % s, 'mechanisms', 0.03, 'steel', 'buy')
    P('MEC-004-' + s, 'Control horn core (%s), printed PETG: head and blade 1.0 mm thick (between the two CF cheeks MEC-009) + 2.0 mm rib through a slot in the elevon, 2.5-55 mm aft of the hinge; hole #58 drilled 1.067 mm through core and cheeks (D-271 T-114; was a 2 mm all-PETG profile, hole reamed 1.1 mm, D-212 rev 3; mass CALC from the drawn volume)' % s, 'mechanisms', round(horn_mass_g(), 2), 'PETG (printed)', 'make')
    P('MEC-009-' + s, 'Horn CF cheeks x2 (%s, D-271 T-114): two 0.5 mm CF plates (BOM T2 sheet, waterjet or saw cut), one on each face of the horn head and blade down to the skin line, bonded with epoxy (T4); the bearing and shear-out of the clevis pin hole are carried by the CF, the PETG core is ignored; hole #58 drilled 1.067 mm through the stack; mass CALC from the drawn outline x 1.6 g/cm3' % s, 'mechanisms', round(horn_cheeks_mass_g(), 2), 'CF fabric laminate (cut sheet)', 'make')
    P('MEC-008-' + s, 'Z-bend keeper (%s), printed PETG: 1.5 mm spacer + 1.0 mm bridge (AM-071 M-2) over the Z-bend, clamped under the arm screw (D-212 rev 3; mass CALC)' % s, 'mechanisms', round(keeper_mass_g(), 2), 'PETG (printed)', 'make')
    P('HWC-002-' + s, 'Servo arm screw M2 x 8 pan (%s)' % s, 'mechanisms', M_ARM_SCREW, 'A2 stainless', 'buy')
# D-199 phase-lead raceway: printed, mass = drawn wall volume x 1.27 (walls 0.6 mm, EST basis as AVN-008)
for s_ in 'RL':
    P('HRN-003-' + s_, 'Phase-lead raceway (D-199, %s): closed 0.6 mm PETG channel under the tray plate, hub pad slot to the tray end, two bundles side by side' % s_, 'harness', raceway_mass_g(), 'PETG (printed)')
for s_ in ST:
    P('HRN-004-' + s_, 'Hub conduit (D-199, D-202, %s): 0.6 mm PETG tunnel over the 4.8 mm tube exit hole, aft run, sideways step, then the drop / rise into the raceway window' % s_, 'harness', hubhop_mass_g(s_), 'PETG (printed)')
# landing
for s in ST:
    P('GER-001-' + s, 'Foot shoe (%s; T-077 p8: Markforged X7 Onyx, the T-080 s3.5 / CG-closure s2 recovery, -1 g; mass from printed_mass.json at Onyx 1.20 g/cm3)' % s, 'landing', 1.4, 'Onyx (Markforged X7, printed)')
    P('GER-002-' + s, 'Foot pad 12x15x33 (%s; foam and block area open until TP-3: kneeling pad T7 or XPS R01)' % s, 'landing', 0.77, 'foam, chosen by TP-3 (mass EST for EVA / PE)')
# harness: XT90 male half, pins (modelled), remaining lump
P('HRN-002', 'XT90 male (pins) + 12 AWG tail (modelled housing; the tail wire mass is in HRN-001, AM-071)', 'harness', M_XT90_F, 'copper / silicone / nylon', 'buy', 'bus', carried=True)
P('HRN-001', 'Harness remainder (wire, connectors, ties, tubing; MASS-GATE avionics 110 g less itemised parts) - lumped',
  'harness', None, 'copper / silicone', mass_proxy=True, carried=True)      # T-349b N1: no typed cg; the drawn lump stands at HRN_CG
HRD_BASE_G = 30.0                           # QP-4 FIXES 37 -> 30 g (before this round)
HRD_C_MODELLED_G = round(M_FC_SET + 2 * M_ARM_SCREW, 2)    # lane C hardware now drawn (lanes A and B subtract theirs)
P('HRD-001', 'Hardware: screws, nuts, epoxy fillets, paint (MASS-GATE 40 g less rib saddles) - lumped, less modelled sets', 'assembly',
  round(HRD_BASE_G - HRD_C_MODELLED_G, 2), 'steel / epoxy', mass_proxy=True, carried=True)      # T-349b N1: no typed cg; the drawn lump stands at HRD_X
HRN_BASE_G = 106.0                          # old MASS-GATE avionics allocation (110 g less itemised parts): superseded by the bottom-up list below (D-198)
PARTS['HRN-001']['mass_g'] = 0.0            # set after phase_route() exists, see HRN_ITEMS


# ------------------------------------------------------------------ edges
# power
E(en('PWR'), 'PWR-002', 'CGE-008', 'CT-STRAP-VELCRO', 'power', 'two buckle straps at y +-35 mm, each a closed loop round the whole tray plate and the pack: over the pack top, round the plate front edge (hub aft face) and aft end, under the plate (D-224 rung 3a; the bridge tube and the hub collar are not enclosed)',
  retention=dict(item='20 mm strap', count=2, load_n=38.8), field_joint=True)
E(en('PWR'), 'PWR-001', 'CGE-008', 'CT-STRAP-VELCRO', 'power', 'pack sits on the anti-slip pad PWR-003 on the tray floor, between the block PWR-004 and the rear lip; strap PWR-002 holds it',
  retention=dict(item='anti-slip pad + strap', count=1), field_joint=True)
E(en('PWR'), 'PWR-003', 'CGE-008', 'CT-TAPE-FOAM', 'power', 'pad stuck on the tray plate (adhesive-backed sheet, EST)')
E(en('PWR'), 'PWR-002', 'PWR-001', 'CT-STRAP-VELCRO', 'power', 'strap bears on the pack top face')
E(en('PWR'), 'PWR-004', 'CGE-008', EPX, 'power', 'pack forward block bonded on the tray plate top; its aft face stops the pack 0.5 mm ahead of the flying position (T-335, E2-14)')
# avionics
E(en('AVN'), 'AVN-010', 'WNG-001', CA, 'avionics', 'R2 bosses and pads: bases follow the upper skin (same vertices as the core), bonded with CA / epoxy; no plate (T-073 R2)')
if FC_SOFT:
    E(en('AVN'), 'AVN-007', 'AVN-010', 'CT-GEL-PAD', 'avionics', 'four silicone 30A pads (D-274) on the four corner post wedges at the 80 mm square, trimmed on temporary tape then bonded with RTV silicone (BOM S2, 24 h cure, 3 mm displacement proof, T-135) (FC on the wing, 75 mm left of centre (D-239 / D-240), not on the cage hub; T-115 soft mount)')
    E(en('AVN'), 'AVN-011', 'AVN-007', 'CT-GEL-PAD', 'avionics', 'carrier wedges bonded on the four pads with RTV silicone (BOM S2, T-135); fail-safe: 2 slack glass-yarn loops (8 yarns of T3 style 1080 cloth each, epoxy-spliced, about 0.07 g EST, slack 10 mm, non-conductive, not drawn) round 2 diagonal arms and posts (T-115 soft mount)', retention=dict(item='RTV silicone bond + 2 slack glass-yarn safety loops', count=2, load_n='3 mm displacement proof along x, y, z, 60 s each (about 4 x the quiet-flight travel 0.8 mm; pad strain about 29 % axial / 41 % shear, EST)', inspection='each flight day: 8 bond lines, loops slack and unfrayed; 7b re-tap every 5 flights and after a hard landing'))
    E(en('AVN'), 'AVN-013', 'AVN-010', 'CT-GEL-PAD', 'avionics', 'four printed wedges bonded on the FC posts, one under each pad (T-115 sub-decision E)')
    E(en('AVN'), 'AVN-011', 'AVN-013', 'CT-GEL-PAD', 'avionics', 'four printed wedges bonded under the carrier arm tips, facing the pads (T-115 sub-decision E)')
    E(en('AVN'), 'AVN-012', 'AVN-011', 'CT-GEL-PAD', 'avionics', 'spacers between the carrier and the board, held by the M2 screws (T-115)')
    E(en('AVN'), 'AVN-002', 'AVN-012', 'CT-GEL-PAD', 'avionics', 'FC on the spacers and the carrier plate, M2 screws and thin nuts under the plate (T-115 soft mount, translation 40 Hz EST)')
else:
    E(en('AVN'), 'AVN-007', 'AVN-010', 'CT-GEL-PAD', 'avionics', 'four thin foam-tape pads on the FC bosses (FC on the wing, 75 mm left of centre (D-239 / D-240), not on the cage hub: SITL-FLIGHT follow-up 2; hard mount, BOARD D-186)')
    E(en('AVN'), 'AVN-002', 'AVN-007', 'CT-GEL-PAD', 'avionics', 'FC on the tape pads, M2 screws (hard mount; gel only if its frequency is measured at 40-70 Hz)')
E(en('AVN'), 'AVN-005', 'WNG-001', TAPEF, 'avionics', 'airspeed board in its pocket in the left wing core next to the pitot, foam tape; pocket taped over (D-208)', retention=dict(item='VHB-class tape', count=1))
for pid in ('AVN-003', 'AVN-004'):
    E(en('AVN'), pid, 'AVN-010', TAPEF, 'avionics', 'foam tape + tie on the R2 pads', retention=dict(item='VHB-class tape', count=1))
E(en('AVN'), 'AVN-006', 'WNG-001', EPX, 'avionics', 'pitot in a groove in the LE at y = -0.42 (D-208: left wing, the sensor board side; 0.11 m outboard of the prop discs, EST)')
for _k, _n, _p in (('T', 'total', 'P1'), ('S', 'static', 'P2')):
    _ret = dict(item='push-on silicone on the barb', count=1, load_n='none (pneumatic)', inspection='set-up: line on the barb to the shoulder; blow test reads > 0')
    E(en('AVN'), 'AVN-009-' + _k, 'AVN-006', 'CT-PITOT-TUBING', 'avionics', _n + ' line on the probe ' + _n + ' outlet barb (D-208)', retention=_ret)
    E(en('AVN'), 'AVN-009-' + _k, 'AVN-005', 'CT-PITOT-TUBING', 'avionics', _n + ' line on board port ' + _p + ' (ARSPD_TUBE_ORDR 2: a swap is harmless; D-208)', retention=_ret)
    E(en('AVN'), 'AVN-009-' + _k, 'WNG-001', TAPEF, 'avionics', _n + ' line in its foam-core groove, laid in from above through a slit in the skin, slit taped (as the servo grooves; D-208)')
E(en('AVN'), 'AVN-008', 'WNG-001', TAPEF, 'avionics', 'cover walls stand on the skin (T-077 p5: no plate), foam tape + two ties; removable for FC access (D-198)', retention=dict(item='VHB-class tape + ties', count=1))
_e_fc = en('AVN')
EDGES.append(dict(id=_e_fc, part_a='HWC-001', part_b='AVN-002', via='CT-HW-SEATED', owner='avionics', hardware=True,
                  notes='four M2 screws through the flight board, the standoffs, the power board, the spacers and the carrier plate (hardware of E-AVN-03; T-115, T-301b)',
                  joint_stack=STACK('M2 x 16 pan screw', 4, 'board hole 2.2 mm clearance (READ)', 30,
                                    eng=1.2, mineng=1.0)))
_e_fs = en('AVN')
EDGES.append(dict(id=_e_fs, part_a='HWC-001', part_b='HWC-003', via='CT-HW-SEATED', owner='avionics', hardware=True,
                  notes='screw threads into the nut (shortest stock length that reaches the nut bottom)',
                  joint_stack=STACK('M2 x 16 pan screw into M2 thin nut', 4, 'nut thread', 31, eng=1.1, mineng=1.0)))
_e_fp = en('AVN')
EDGES.append(dict(id=_e_fp, part_a='HWC-003', part_b='AVN-011' if FC_SOFT else 'AVN-010', via='CT-HW-SEATED', owner='avionics', hardware=True,
                  notes=('four M2 thin nuts under the carrier central plate, clamped by the screws and the spacers (T-115 soft mount)' if FC_SOFT else 'four M2 thin nuts trapped in hex pockets in the FC bosses (seated before the bosses go on the skin)'),
                  joint_stack=STACK('M2 pan screw + M2 thin nut (DIN 439, 1.2 mm)', 4, '2.2 mm hole + hex pocket in the boss (boss 1.6-3.0 mm over the skin)', 30,
                                    eng=1.2, mineng=1.0)))
# mechanisms
for s in 'RL':
    E(en('MEC'), 'MEC-001-' + s, 'WNG-001', EPX, 'mechanisms', 'servo in its pocket')
    E(en('MEC'), 'MEC-002-' + s, 'MEC-001-' + s, 'CT-SERVO-SPLINE', 'mechanisms', 'arm on the 23T output spline (V readymaderc 85975; the old 25T was an ES3352 copy)',
      joint_stack=STACK('M2x8 retaining screw (through the keeper)', 1, 'arm bore on the 23T spline', 20, eng=3.7, mineng=3.0))
    E(en('MEC'), 'MEC-003-' + s, 'MEC-002-' + s, 'CT-CLEVIS', 'mechanisms', 'rod Z-bend in the arm tip hole (vertical pin)',
      motion=dict(axis='Z', range_deg=[-30, 30]))
    E(en('MEC'), 'MEC-003-' + s, 'MEC-004-' + s, 'CT-CLEVIS', 'mechanisms', 'rod clevis on the horn hole (horizontal pin)',
      motion=dict(axis='Y', range_deg=[-ELEV_POSE, ELEV_POSE]))
    E(en('MEC'), 'MEC-009-' + s, 'MEC-004-' + s, EPX, 'mechanisms', 'two 0.5 mm CF cheeks bonded with epoxy on both faces of the horn head and blade (D-271, T-114); drilled together with the core')
    E(en('MEC'), 'MEC-004-' + s, 'WNG-006-' + s, EPX, 'mechanisms', 'horn rib bonded in its slot through the elevon (D-212 rev 3); slot taped over top and bottom')
    E(en('MEC'), 'MEC-008-' + s, 'MEC-002-' + s, 'CT-HW-SEATED', 'mechanisms', 'Z-bend keeper clamped on the arm top by the arm screw (D-212 rev 3)',
      joint_stack=STACK('M2x8 arm screw (shared with the arm-on-spline joint)', 1, 'keeper hole 2.2 mm over the arm hub', 20, eng=3.7, mineng=3.0))
    EDGES.append(dict(id='E-MEC-PIN-%s4' % s, part_a='MEC-005-' + s, part_b='MEC-004-' + s, via='CT-HW-SEATED', owner='mechanisms', hardware=True,
                      notes='clevis pin through the horn hole (pressed in along y after the clevis is lowered onto the blade); moves with the horn',
                      joint_stack=STACK('1.0 mm clevis pin', 1, 'horn hole #58 drilled 1.067 mm through the CF cheeks and the core (D-271)', 40, eng=2.0, mineng=2.0)))
    EDGES.append(dict(id='E-MEC-PIN-%s3' % s, part_a='MEC-005-' + s, part_b='MEC-003-' + s, via='CT-CLEVIS', owner='mechanisms',
                      notes='clevis pin through the cheek holes of the rod (the rod turns on it); linkage path not modelled in the poses',
                      motion=dict(axis='Y', range_deg=[-ELEV_POSE, ELEV_POSE])))
    for tgt in ('MEC-002-', 'MEC-001-'):
        EDGES.append(dict(id='E-MEC-HW-%s%s' % (s, tgt[6]), part_a='HWC-002-' + s, part_b=tgt + s, via='CT-HW-SEATED', owner='mechanisms',
                          hardware=True, notes='arm retaining screw (hardware of the spline joint)',
                          joint_stack=STACK('M2x6 pan', 1, 'arm bore / output-shaft thread', 20, eng=4.0, mineng=3.0)))
# landing
for s in ST:
    tube = 'FIN-001-' + ('R' if ST[s][0] > 0 else 'L')
    E(en('GER'), 'GER-001-' + s, tube, EPX, 'landing', 'shoe cap on the tube end')
    E(en('GER'), 'GER-002-' + s, 'GER-001-' + s, TAPEF, 'landing', 'pad PSA on the shoe plate')
# lumps (non-structural: located by ties)
E('E-HRN-30', 'HRN-003-R', 'CGE-008', EPX, 'harness', 'raceway bonded to the tray plate underside (top face z 6.0), lowered from above before the tray, in its foam groove (D-199)')
E('E-HRN-32', 'HRN-003-R', 'WNG-001', TAPEF, 'harness', 'raceway taped in its foam groove (D-199)')
E('E-HRN-33', 'HRN-003-L', 'WNG-001', TAPEF, 'harness', 'raceway taped in its foam groove (D-199)')
E('E-HRN-31', 'HRN-003-L', 'CGE-008', EPX, 'harness', 'raceway bonded to the tray plate underside (top face z 6.0), lowered from above before the tray, in its foam groove (D-199)')
for _i, s_ in enumerate(ST):
    E('E-HRN-4%d' % _i, 'HRN-004-' + s_, 'CGE-001', EPX, 'harness', 'hub conduit floor bonded on the hub sleeve and the tube (D-199, D-202)')
    E('E-HRN-5%d' % _i, 'HRN-004-' + s_, 'HRN-003-' + ('R' if ST[s_][0] > 0 else 'L'), EPX, 'harness', 'conduit drop column bonded on the raceway wall round its window (D-199, D-202)')
E('E-HRN-21', 'HRN-002', 'WNG-001', TAPEF, 'harness', 'XT90 pair and tail taped on the skin (foam tape) and tied', retention=dict(item='VHB-class tape', count=1))
E('E-HRN-20', 'HRN-001', 'WNG-001', 'CT-TIE', 'harness', 'harness lump: ties and tape on the wing')
E('E-ASM-01', 'HRD-001', 'WNG-001', 'CT-TIE', 'assembly', 'hardware lump')
# electrical (owner harness); ELEC[eid] = wire diameter in the CAD (bundle envelope; strands carry the real diameters)
EDGES.append(dict(id='E-HRN-01', part_a='PWR-001', part_b='HRN-002', via='CT-XT90', owner='harness',
                  notes='pack lead XT90 female (sockets; re-terminated by the students from the sold XT60, AM-071 M-1) mated to the aircraft XT90 male (pins; disconnect); both lead pairs run outboard of the plate',
                  wire=WIRE(12, 'XT90', 'R-A-01', ['tape on the skin'], 6, 'heat-shrink + tie', True),
                  current_a=dict(cont=19.9, peak=72)))   # cont: hover pack current (prop_a.py, EST); peak: Q_M_BAT_CURR_MAX 72 A
ELEC['E-HRN-01'] = 0.003
EDGES.append(dict(id='E-HRN-12', part_a='HRN-002', part_b='AVN-002', via='CT-SOLDER-DC', owner='harness',
                  notes='AM-071 C-1: 12 AWG pair from the XT90 male (pins, aircraft tail) to the FC BAT-IN + GND pads (power input of the Kakute current sensor): through the bottom-open cover slot, climbs behind the ESC, crosses over the ESC and the right servo lead, down into the gap between the two FC boards onto the pads at the inboard edge of the lower board; enclosed under the cover and its FC annex after the slot',
                  wire=WIRE(12, 'solder + heat-shrink', 'R-A-12', ['tie at the plate edge'], 6, 'heat-shrink + tie'),
                  current_a=dict(cont=19.9, peak=72)))
ELEC['E-HRN-12'] = 0.0076
EDGES.append(dict(id='E-HRN-15', part_a='AVN-002', part_b='PRP-003', via='CT-SOLDER-DC', owner='harness',
                  notes='AM-071 C-1: 12 AWG pair from the FC BAT-OUT + GND pads (sensor output) to the ESC battery pads, solder both ends: out of the gap between the two FC boards at the inboard edge, +y in the central bay, aft over the right servo lead and the ESC, down onto the BAT pad; fully under the cover and its FC annex',
                  wire=WIRE(12, 'solder + heat-shrink', 'R-A-15', ['tie at the plate edge'], 6, 'heat-shrink + tie'),
                  current_a=dict(cont=19.9, peak=72)))
ELEC['E-HRN-15'] = 0.0076
EDGES.append(dict(id='E-HRN-13', part_a='PWR-001', part_b='HRN-002', via='CT-SOLDER-DC', owner='harness',
                  notes='D-199: pack power leads (vendor lead, gauge "-": the RDQ page was not readable, AM-071) from the pack end face through the tray end-wall notch, down to the skin and along it to the XT90 female (sockets); taped on the skin',
                  wire=WIRE('-', 'vendor leads to XT90 female', 'R-A-13', ['tray end-wall notch', 'tape on the skin'], 6, 'vendor heat-shrink'),
                  current_a=dict(cont=19.9, peak=72)))
ELEC['E-HRN-13'] = 0.0063
EDGES.append(dict(id='E-HRN-14', part_a='PWR-001', part_b='PWR-001', via='CT-SOLDER-DC', owner='harness',   # T-350: the pack's own lead, from its cells to its own balance plug; fusion/check.py tests both ends against these two bodies
                  term_a='pack cells', term_b='JST-XH 5-pin plug',
                  notes='D-199: pack balance lead (5 conductors, EST 1.2 mm bundle) from the end face over the top edge to the JST-XH plug on the pack top',
                  wire=WIRE(26, 'JST-XH 5-pin', 'R-A-14', ['pack top'], 4, 'vendor lead')))
ELEC['E-HRN-14'] = 0.0012
for i, s in enumerate(ST):
    eid = 'E-HRN-%02d' % (2 + i)
    EDGES.append(dict(id=eid, part_a='PRP-003', part_b='PRP-001-' + s, via='CT-SOLDER-PHASE', owner='harness',
                      notes='motor phase leads %s (X2216 stock leads, gauge "-", spliced to 3 x 18 AWG ETFE M22759/32-18 extensions, OD 1.52 mm, 20.4 mohm/m: AM-071 M-4): out of the motor base through the cup lead hole into the cup collar, inside the arm bore to the hub end, out through the socket floor hole, then exposed over the hub and wing (D-198) to the ESC pad' % s,
                      wire=WIRE(18, 'solder + heat-shrink', 'R-A-%02d' % (2 + i),
                                ['cup collar', 'inside the arm tube', 'hub socket floor hole', 'tie at the hub aft face', 'tie at the plate edge'], 4,
                                'heat-shrink + tie at the floor hole'),
                      current_a=dict(cont=7.4, peak=19.1)))   # one motor at the 0.94 spin cap (prop_a.py, EST)
    ELEC[eid] = 2 * (PH_D / math.sqrt(3.0) + PH_D / 2)      # tri-bundle envelope
EDGES.append(dict(id='E-HRN-06', part_a='PRP-003', part_b='AVN-002', via='CT-JST-GH-6', owner='harness',
                  notes='ESC lead to the FC: 5 conductors, soldered to the FC pads M1, M2, M3, M4 and the ground pad of the M1 row, leading-edge side of the flight board (the Kakute has no ESC socket). AM-071 C-1: the VBAT conductor is removed, the FC is now powered through its BAT-IN pad by the battery pair E-HRN-12 (the 26 AWG strand would have carried the servo-rail input current through a 1.0 mm-pitch contact)',
                  wire=WIRE(26, 'JST-GH 6-pin', 'R-A-06', ['tie on the plate'], 3, 'strain loop')))
ELEC['E-HRN-06'] = 0.0078
for i, (s, _m) in enumerate((('R', 'M6'), ('L', 'M5'))):          # T-301b: right = M6 = SERVO6, left = M5 = SERVO5 (A.param)
    eid = 'E-HRN-%02d' % (7 + i)
    EDGES.append(dict(id=eid, part_a='AVN-002', part_b='MEC-001-' + s, via='CT-SERVO-JR', owner='harness',
                      notes='servo lead %s: 3-conductor ribbon, soldered to the FC pads %s (SERVO%s), Vx and G of the same row (JR plug cut off; the FC has pads only), laid in its core groove to the servo' % (s, _m, _m[1]),
                      wire=WIRE(26, 'JR 3-pin', 'R-A-%02d' % (7 + i), ['tie at the plate edge', 'tape on the skin'], 3,
                                'strain loop')))
    ELEC[eid] = 0.0036
for eid, a, b, ct, nm, nc in (('E-HRN-09', 'AVN-002', 'AVN-003', 'CT-JST-GH-4', 'RX CRSF (4 conductors: FC pads R5, T5 (SERIAL5), 5V and G to the four RX pads, soldered both ends), enclosed under the bay cover', 4),
                              ('E-HRN-10', 'AVN-002', 'AVN-004', 'CT-JST-GH-6', 'GPS (plug at both ends: FC socket GPS & I2C1 (JST-GH 6-pin) and the GPS board; if the GPS cable has no GH plug, solder it to a GH pigtail)', 6),
                              ('E-HRN-11', 'AVN-002', 'AVN-005', 'CT-JST-GH-4', 'airspeed I2C (plug at both ends: FC socket I2C2 (JST-GH 4-pin) and the MS4525 board; the extension is spliced in between), enclosed under the bay cover, through the window drop and in the core groove (T-022 Q4)', 4)):
    EDGES.append(dict(id=eid, part_a=a, part_b=b, via=ct, owner='harness', notes=nm + ' lead',
                      wire=WIRE(28, ct, 'R-' + eid[2:], ['tie on the plate'], 3, 'strain loop')))
    ELEC[eid] = 1.0 * MM * nc               # ribbon width (flat ribbon of nc x 1.0 mm)


# ------------------------------------------------------------------ geometry builders
def _xt90_loop(cx, cz, w=XT90_W, h=XT90_H, ch=XT90_CH):
    """XT90 housing outline in the (y, z) plane (EST keying: the two lower corners chamfered)."""
    return [(cx - w / 2 + ch, cz - h / 2), (cx + w / 2 - ch, cz - h / 2), (cx + w / 2, cz - h / 2 + ch), (cx + w / 2, cz + h / 2),
            (cx - w / 2, cz + h / 2), (cx - w / 2, cz - h / 2 + ch)]


def _lead_path(k):
    """Centre line of pack lead k (+-1: outer / inner) from the end face to the back of the pack half of the XT90 (axis-aligned legs)."""
    dx = k * LEAD_D * 0.53
    y1 = LEAD_Y1 + k * LEAD_PITCH / 2
    return [(PACK_XL + dx, PACK_L / 2, PACK_ZL), (PACK_XL + dx, y1, PACK_ZL), (PACK_XL + dx, y1, XT_Z), (_xt0, y1, XT_Z)]


def build_power(ctx):
    pk = ctx.part('PWR-001', rgb=(0.15, 0.15, 0.6))
    pk.prism('Y', -PACK_L / 2, [_rrect(PACK_X_FLY[0], PACK_Z0, PACK_X_FLY[1], PACK_Z0 + PACK_H, PACK_R, 4)], PACK_L, name='pack cells (shrink-wrapped pouch)')
    # D-199: the vendor power leads are drawn as wires (E-HRN-13, harness build) so they follow the skin and are counted in the exposure inventory
    yc = LEAD_Y1
    pk.prism('X', _xt0, [_xt90_loop(yc, XT_Z)], XT90_L, name='XT90 female housing, sockets (EST dimensions, measure on arrival)')
    # balance lead: 5 x 26 AWG-class (EST 1.2 mm OD), leaves the end face aft of the strap, up over the top edge and inboard along the pack top, JST-XH 5-pin plug
    bx = BAL_X
    zt = PACK_Z0 + PACK_H
    pts = [(bx, PACK_L / 2, PACK_ZL), (bx, PACK_L / 2 + 0.0015, PACK_ZL), (bx, PACK_L / 2 + 0.0015, zt + 0.0006), (bx, 0.017, zt + 0.0006)]
    # balance lead drawn as a wire (E-HRN-14, harness build, D-199)
    pk.box((bx - 2.9 * MM, 0.017 - 14.8 * MM, zt), (bx + 2.9 * MM, 0.017, zt + 9.8 * MM - 2.6 * MM), name='JST-XH 5-pin plug (EST height; V octopart 14.8 x 5.7 mm)')   # housing 14.8 x 5.7 V (octopart/JST XHP-5 listing 2026-11-15); height listing 9.8 mm is the mounted height: 7.2 EST drawn
    pd = ctx.part('PWR-003', rgb=(0.08, 0.08, 0.08))
    pd.box((PACK_X_FLY[0] + 0.0025, -0.050, 0.008), (PACK_X_FLY[0] + 0.0325, 0.050, 0.008 + PAD_T), name='anti-slip pad 100 x 30 x 1.0 mm (EST)')
    blk = ctx.part('PWR-004', rgb=(0.85, 0.85, 0.80))
    blk.box((BLOCK_X[0], -BLOCK_HY, 0.008), (BLOCK_X[1], BLOCK_HY, 0.008 + BLOCK_H), name='pack forward block (XPS, T-335)')
    # strap loop: axis x, ring around tray + pack
    ctx_strap = ctx.part('PWR-002', rgb=(0.1, 0.1, 0.1))
    for sy_ in (1, -1):                           # D-224 rung 3a: two straps, each a rounded ring in the x-z plane round the plate (front / aft edges) and the pack, y +-35 +- 10
        ctx_strap.prism('Y', sy_ * STRAP_YC - STRAP_W / 2, [strap_loop(STRAP_T), strap_loop()], STRAP_W, name='strap loop %s' % ('+y' if sy_ > 0 else '-y'))


def rx_antenna_paths():
    """T-022 Q1: dense centre lines (x, y, z) of the two RX antennas, each 65 mm long (RX_ANT_L). Leave the RX aft edge along +x for RX_ANT_STUB, turn smoothly
    (plan radius RX_ANT_R) to +-RX_ANT_ANG, then run straight. z: on the plate top to its end (PLATE_X1), then (from the end of the plan turn, x_s0 >= PLATE_X1) a cosine step of x-length RX_ANT_LS down to the skin,
    then along the skin zu(x); 0.05 mm of clearance to the surface (as the 0.6 mm lift of the old straight legs). Antenna 1 (outboard exit) goes aft and outboard,
    antenna 2 (inboard exit) aft and inboard."""
    (rx0, ry0), (rx1, ry1) = RX_B
    th = math.radians(RX_ANT_ANG)
    rw = RX_ANT_OD / 2
    zc_pl = ZP + rw + 0.00005
    x_s0 = rx1 + RX_ANT_STUB + RX_ANT_R * math.sin(th)       # end of the plan turn
    xe = x_s0 + RX_ANT_LS
    zs_end = zu(xe) + rw + 0.00005

    def zc(x):
        if x <= x_s0:
            return zc_pl
        if x >= xe:
            return zu(x) + rw + 0.00005
        u = (x - x_s0) / RX_ANT_LS
        return zc_pl + (zs_end - zc_pl) * (1 - math.cos(math.pi * u)) / 2
    out = []
    for ya, sg in ((ry0 + 2.5 * MM, -1.0), (ry1 - 2.5 * MM, 1.0)):
        s_arc = RX_ANT_R * th
        xs = rx1 + RX_ANT_STUB
        s_str = RX_ANT_L - RX_ANT_STUB - s_arc
        for _it in range(6):                       # solve the straight length so that the 3-D length (with the z step) is RX_ANT_L
            pl = [(rx1, ya)]
            n = max(2, int(round(RX_ANT_STUB / 0.0005)))
            pl += [(rx1 + RX_ANT_STUB * k / n, ya) for k in range(1, n + 1)]
            na = 12
            pl += [(xs + RX_ANT_R * math.sin(th * k / na), ya + sg * RX_ANT_R * (1 - math.cos(th * k / na))) for k in range(1, na + 1)]
            xa, yb = pl[-1]
            ns = int(round(s_str / 0.001))
            pl += [(xa + s_str * k / ns * math.cos(th), yb + sg * s_str * k / ns * math.sin(th)) for k in range(1, ns + 1)]
            P = [(x, y, zc(x)) for x, y in pl]
            L3 = sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1))
            s_str -= (L3 - RX_ANT_L)
        out.append(P)
    return out


def _rod_mesh(P, r, n=12):
    """Closed solid round rod (radius r) swept along the dense centre line P (parallel-transport frames), flat end caps, outward wound (same winding as _tube_mesh)."""
    T = [_unit(_sub(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)])) for i in range(len(P))]
    a = (1.0, 0.0, 0.0) if abs(T[0][0]) < 0.9 else (0.0, 1.0, 0.0)
    N = _unit(_cross(T[0], a))
    V = []
    for i, p in enumerate(P):
        if i:
            N = _unit(_sub(N, _mul(T[i], _dot(N, T[i]))))
        B = _cross(T[i], N)
        for j in range(n):
            th = 2 * math.pi * j / n
            V.append(_add(p, _add(_mul(N, r * math.cos(th)), _mul(B, r * math.sin(th)))))
    c0, c1 = len(V), len(V) + 1
    V += [P[0], P[-1]]
    F = []
    for i in range(len(P) - 1):
        for j in range(n):
            a0, a1, b0, b1 = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
            F += [(a0, a1, b1), (a0, b1, b0)]
    for j in range(n):
        o0, o1 = j, (j + 1) % n
        F.append((c0, o1, o0))
        q0, q1 = (len(P) - 1) * n + j, (len(P) - 1) * n + (j + 1) % n
        F.append((q0, q1, c1))
    return V, F


def _rx_antenna_meshes():
    return [_rod_mesh(P, RX_ANT_OD / 2) for P in rx_antenna_paths()]


def build_avionics(ctx):
    # ---- R2 (T-073, T-077 p5): no plate. FC, ESC, GPS and RX stand on printed PETG bosses / pads that rise from the skin to the pad plane ZP (same plane as the old plate top, so every board keeps its height)
    pl = ctx.part('AVN-010', rgb=(0.9, 0.9, 0.9))

    def post(cx, cy, hx, hy, name):
        x0, x1 = cx - hx / 2, cx + hx / 2
        pl.prism('Y', cy - hy / 2, [skin_pts(x0, x1) + [(x1, ZP), (x0, ZP)]], hy, name=name)
    for hx_, hy_ in (SB_XY if FC_SOFT else FC_HOLES):
        post(hx_, hy_, 6 * MM, 6 * MM, 'FC pad post 6 x 6 mm at the 80 mm square corner (T-115)' if FC_SOFT else 'FC boss 6 x 6 mm (T-070 / T-073 R2), height to the pad plane')
    (ex0, ey0, _z0), (ex1, ey1, _z1) = ESC_B
    for sx_ in (1, -1):
        for sy_ in (1, -1):
            post((ex0 + ex1) / 2 + sx_ * ESC_HOLE_PITCH / 2, sy_ * ESC_HOLE_PITCH / 2, 6 * MM, 6 * MM, 'ESC boss 6 x 6 mm on the 20 x 20 pattern (ESC held by foam tape + tie, no screw)')
    (gx0_, gy0_), (gx1_, gy1_) = GPS_B
    for gx_ in (gx0_ + 4.5 * MM, gx1_ - 4.5 * MM):
        for gy_ in (gy0_ + 4.5 * MM, gy1_ - 4.5 * MM):
            post(gx_, gy_, 6 * MM, 6 * MM, 'GPS corner pad 6 x 6 mm (T-073 Phase 2; the M10Q hole pattern is not published: corner pads, foam tape on top)')
    (rx0_, ry0_), (rx1_, ry1_) = RX_B
    for rx_ in (rx0_ + 3.5 * MM, rx1_ - 3.5 * MM):
        post(rx_, (ry0_ + ry1_) / 2, 5 * MM, ry1_ - ry0_ - 2 * MM, 'RX strip pad 5 x 11 mm (T-073 Phase 2, EST), foam tape on top')
    for hx, hy in ([] if FC_SOFT else FC_HOLES):
        pl.cut_cylinder('Z', (hx, hy, -0.05), ZP + 0.05, 1.1 * MM, name='M2 clearance hole')
        nb = _nut_bottom(hx)
        pl.cut_prism('Z', nb - 0.0001, [_hex(hx, hy, 4.2 * MM)], _NUT_M + 0.0003, name='M2 nut pocket')
    # ---- foam-tape pads (one per M2 hole) / T-115 soft-mount pads, silicone 30A since D-274 (one per square corner)
    gl = ctx.part('AVN-007', rgb=(0.6, 0.8, 0.9))
    if not FC_SOFT:
        for gx, gy in FC_HOLES:
            gl.prism('Z', ZP, [[(gx - 3 * MM, gy - 3 * MM), (gx + 3 * MM, gy - 3 * MM), (gx + 3 * MM, gy + 3 * MM), (gx - 3 * MM, gy + 3 * MM)],
                               _ring(gx, gy, 1.1 * MM, 12)], GEL, name='foam tape pad')
    for gx, gy in (SB_XY if FC_SOFT else []):
        _pd, _lo, _up = pad_sz_polys()
        v_, t_ = sz_prism_mesh(_pd, gx, gy, SB_S / 2)
        gl.mesh(v_, t_, name='Silicone 30A pad %.2f x %.2f x %.2f mm, axis %.2f deg above horizontal toward the pad centroid (D-274; geometry T-115 sub-decision E)' % (SB_S * 1e3, SB_S * 1e3, SB_L * 1e3, math.degrees(SB_PHI)))
    # ---- carrier (T-section arms) and spacers, wedges
    if FC_SOFT:
        cp = ctx.part('AVN-011', rgb=(0.15, 0.15, 0.15))
        pcs = _car_pieces()
        for k_, pc in enumerate(pcs):
            cp.prism('Z', SB_ZC, [pc], CAR_T, name='carrier ' + ('central plate 37 x 37 mm' if k_ == 0 else 'arm %d cap, 12 mm wide, to the pad tip' % k_) + ' (T-115, 0.5 mm CF, BOM T2)')
        for k_, (wp, wl) in enumerate(car_webs()):
            cp.prism('Z', SB_ZC - CAR_HW, [wp], CAR_HW, name='carrier arm %d web 0.5 x %.0f mm x %.1f mm long, bonded on edge under the cap (T-115, same T2 sheet)' % (k_ + 1, CAR_HW * 1e3, wl * 1e3))
        for hx, hy in FC_HOLES:
            cp.cut_cylinder('Z', (hx, hy, SB_ZC - 0.0001), CAR_T + 0.0002, 1.1 * MM, name='M2 clearance hole 2.2 mm in the carrier (T-115)')
        sp = ctx.part('AVN-012', rgb=(0.9, 0.9, 0.8))
        for hx, hy in FC_HOLES:
            sp.prism('Z', SB_ZC + CAR_T, [_ring(hx, hy, SPC_OD / 2, 16), _ring(hx, hy, SPC_ID / 2, 16)], SPC_H, name='M2 spacer OD 4.0 x ID 2.2 x 2.0 mm (T-115, EST)')
        wg = ctx.part('AVN-013', rgb=(0.9, 0.9, 0.9))
        _pd, _lo, _up = pad_sz_polys()
        for gx, gy in SB_XY:
            for nm_, pl_ in (('lower wedge on the post', _lo), ('upper wedge under the carrier tip', _up)):
                v_, t_ = sz_prism_mesh(pl_, gx, gy, WG_W / 2)
                wg.mesh(v_, t_, name='pad %s (T-115 sub-decision E, printed PETG)' % nm_)

    # ---- FC: Kakute H743-Wing, two boards (T-301b; dimensions and marks: see FC_GAP and the part text)
    fc = ctx.part('AVN-002', rgb=(0.1, 0.1, 0.5))
    fy0, fy1 = FC_YC - FC_LY / 2, FC_YC + FC_LY / 2
    _pcb(fc, FC_X0, fy0, FC_X0 + FC_LX, fy1, FC_ZB, T_PCB, FC_HOLES, r=1.5 * MM, name='Kakute H743-Wing power (lower) board 45 x 30 x 1.6 mm (corner radius EST)')
    _pcb(fc, FC_X0, fy0, FC_X0 + FC_LX, fy1, FC_ZF, T_PCB, FC_HOLES, r=1.5 * MM, name='Kakute H743-Wing flight (upper) board 45 x 30 x 1.6 mm (corner radius EST)')
    for hx, hy in FC_HOLES:
        fc.prism('Z', FC_ZB_TOP, [_ring(hx, hy, FC_STANDOFF_D / 2, 16), _ring(hx, hy, 1.1 * MM, 16)], FC_GAP, name='board standoff 4.2 mm (SCALED), bore 2.2 mm')
    cx_, cy_ = fc_xy(FC_HDR[0], FC_HDR[1])
    fc.box((cx_ - FC_HDR[2] / 2, cy_ - FC_HDR[3] / 2, FC_ZB_TOP), (cx_ + FC_HDR[2] / 2, cy_ + FC_HDR[3] / 2, FC_ZF), name='2 x 5 board-to-board header (SCALED)')
    for k_, (nm_, n_, w_, r_, a_, op_) in enumerate(FC_SOCKETS):
        cx_, cy_ = fc_xy(r_, a_)
        hx_, hy_ = (w_ / 2, FC_SOCK_D / 2) if op_ == '-a' else (FC_SOCK_D / 2, w_ / 2)
        fc.box((cx_ - hx_, cy_ - hy_, FC_TOP), (cx_ + hx_, cy_ + hy_, FC_ENV_TOP), name='JST-GH %d-pin socket %s' % (n_, nm_))
        if op_ == '-a':
            fc.box((cx_ - hx_, cy_ + hy_, FC_TOP), (cx_ + hx_, _gh_plug_back(k_), FC_TOP + GH_PLUG_H), name='JST-GH %d-pin plug of the %s lead (width EST)' % (n_, ('GPS', 'airspeed')[k_]))
    cx_, cy_ = fc_xy(FC_USB[0], FC_USB[1])
    fc.box((cx_ - FC_USB[2] / 2, cy_ - FC_USB[3] / 2, FC_ZF - FC_USB[4]), (cx_ + FC_USB[2] / 2, cy_ + FC_USB[3] / 2, FC_ZF), name='JST-SH 6-pin socket for the USB lead, under the flight board (SCALED)')
    cx_, cy_ = fc_xy(FC_IMU[0], FC_IMU[1])
    fc.box((cx_ - FC_IMU[2] / 2, cy_ - FC_IMU[2] / 2, FC_TOP), (cx_ + FC_IMU[2] / 2, cy_ + FC_IMU[2] / 2, FC_TOP + FC_IMU[3]), name='IMU ICM-42688-P (SCALED)')
    fc.prism('Z', FC_TOP, [[fc_xy(6.8 + d_, a_) for d_, a_ in ((1.0, -2.6), (0.0, 0.8), (-1.0, -2.6))]], 0.05 * MM, name='arrow mark on the flight board, toward the left wing tip (width EST)')
    for nm_, r_, a_ in FC_GRID:
        _pad(fc, *fc_xy(r_, a_), FC_TOP, 'solder pad %s (SCALED, size EST)' % nm_)
    for nm_, r_, w_ in FC_PWR.values():
        cx_, cy_ = fc_xy(r_, FC_PWR_A)
        fc.box((cx_ - w_ / 2, cy_ - FC_PWR_LA / 2, FC_ZB_TOP), (cx_ + w_ / 2, cy_ + FC_PWR_LA / 2, FC_ZB_TOP + 0.25 * MM), name=nm_ + ' on the power board (SCALED)')
    # ---- FC mounting hardware set (screws from the flight board down to a thin nut under the carrier plate)
    hw = ctx.part('HWC-001', rgb=(0.7, 0.7, 0.75))
    for hx, hy in FC_HOLES:
        L = FCS_L[(hx, hy)]
        k9.hw_screw(hw, 'Z', (hx, hy, FC_TOP), -1, 'M2', L, 'pan', name='M2 pan screw')
    hn = ctx.part('HWC-003', rgb=(0.7, 0.7, 0.75))
    for hx, hy in FC_HOLES:
        nb = _nut_bottom(hx)
        hex_ = _hex(hx, hy, 4.0 * MM)
        hn.prism('Z', nb, [hex_, _ring(hx, hy, 1.0 * MM, 12)], _NUT_M, name='M2 thin nut')
    # ---- receiver RP3 V2: PCB, RF shield, solder pads, 2 antennas (65 mm, T-022 Q1: laid in a 90 deg V on the skin, tips 12.7 mm ahead of the hinge at x 183.75)
    rx = ctx.part('AVN-003', rgb=(0.2, 0.2, 0.2))
    (rx0, ry0), (rx1, ry1) = RX_B
    _pcb(rx, rx0, ry0, rx1, ry1, ZP, 1.2 * MM, r=1.0 * MM, name='RP3 V2 PCB (EST 1.2 mm)')
    rx.box((rx0 + 6 * MM, ry0 + 2.5 * MM, ZP + 1.2 * MM), (rx0 + 16 * MM, ry1 - 2.5 * MM, ZP + RX_T), name='RF shield / SoC (EST: total height 4 mm V)')
    for j in range(4):
        _pad(rx, rx0 + 1.2 * MM, ry0 + 2.2 * MM + j * 2.8 * MM, ZP + 1.2 * MM, 'CRSF pad %d' % j)
    for j, (v_, t_) in enumerate(_rx_antenna_meshes()):
        rx.mesh(v_, t_, name='antenna %d: 65 mm lead (V readymaderc 85670 + 3 retailers, UNVERIFIED: maker page not read), EST OD 1.1, T element span "-" not drawn (measure on arrival); '
                'laid in a 90 deg V (%+d deg to +x), taped to the plate and the skin (T-022 Q1)' % (j + 1, (-1, 1)[j] * int(RX_ANT_ANG)))
    # ---- GPS TBS M10Q: PCB, patch, JST-SH plug, cable stub
    gp = ctx.part('AVN-004', rgb=(0.3, 0.3, 0.3))
    (gx0, gy0), (gx1, gy1) = GPS_B
    _pcb(gp, gx0, gy0, gx1, gy1, ZP, T_PCB, r=1.0 * MM, name='M10Q PCB (EST 1.6 mm)')
    gcx, gcy = (gx0 + gx1) / 2, (gy0 + gy1) / 2
    gp.box((gcx - 9 * MM, gcy - 9 * MM, ZP + T_PCB), (gcx + 9 * MM, gcy + 9 * MM, ZP + GPS_T), name='GNSS patch (EST 18 x 18; total height 7.7 V)')
    gp.box((gcx - 3.9 * MM, gy0, ZP + T_PCB), (gcx + 3.9 * MM, gy0 + 4.2 * MM, ZP + T_PCB + 3.5 * MM), name='JST-SH 6-pin plug (ASSUMED connector, EST size)')
    # ---- airspeed board MS4525 (EST 15 x 15): PCB, sensor, 2 barbed ports, JST-GH plug; D-208: in a pocket in the left wing next to the pitot
    asd = ctx.part('AVN-005', rgb=(0.3, 0.3, 0.3))
    (ax0, ay0), (ax1, ay1) = AS_B
    _pcb(asd, ax0, ay0, ax1, ay1, AS_ZB, T_PCB, r=1.0 * MM, name='MS4525 board (EST 15 x 15 x 1.6)')
    asd.box((AS_SX[0], PIT_Y - 0.0050, AS_ZB + T_PCB), (AS_SX[1], PIT_Y + 0.0050, AS_ZB + AS_T), name='MS4525DO sensor body (EST)')
    for j_, k in enumerate(('T', 'S')):          # ports point -x towards the probe (EST layout: RMRC gives no drawing)
        asd.cylinder('X', (AS_SX[0], PIT_Y + PIT_DY[k], PT_ZT), -0.0050, PIT_NR, name='barbed port P%d (%s), EST OD 2.0' % (j_ + 1, 'total' if k == 'T' else 'static'))
    asd.box((ax1 - 0.0040, PIT_Y - 0.0032, AS_ZB + T_PCB), (ax1, PIT_Y + 0.0032, AS_ZB + T_PCB + 4.2 * MM), name='JST-GH 4-pin plug (EST size), opening +x')
    # ---- D-198 bay cover: roof band with the ramp / step profile, two end walls (COV_T), notches for the bundles that leave at |y| 26.5 mm
    cv = ctx.part('AVN-008', rgb=(0.85, 0.9, 0.95))
    cv.prism('Y', -COV_Y, [cov_loops()], 2 * COV_Y, name='cover roof band (%.1f mm)' % (COV_T * 1e3))
    cv.prism('Y', COV_Y, [cov_side_loop()], COV_T, name='cover end wall (%.1f mm)' % (COV_T * 1e3))
    cv.prism('Y', -AN_YI, [an_loops()], AN_YI - COV_Y, name='FC annex roof band and aft wall (T-092, D-239; 0.5 mm vacuum-formed, EST design value)')
    cv.prism('Y', -AN_YI - COV_T, [an_side_loop()], COV_T, name='FC annex outer end wall (T-092)')
    for k_, lp_ in enumerate(cov_side_loops_neg()):
        cv.prism('Y', -COV_Y - COV_T, [lp_], COV_T, name=('cover end wall, -y side (%.1f mm; open under the RX hood, T-022 Q4)' if k_ == 0 else 'cover end wall strip, -y side, over / behind the RX hood (%.1f mm)') % (COV_T * 1e3))
    if FC_SOFT:     # D-272: no RX hood; two bottom-open antenna slots in the annex aft wall (x 114.5) where the antennas cross it
        for P_ in rx_antenna_paths():
            yq = min(P_, key=lambda p_: abs(p_[0] - (AN_XE - COV_T / 2)))[1]
            cv.cut_box((AN_XE - COV_T - 0.0001, yq - HOOD_SLOT_W / 2, zu(AN_XE) - 0.003), (AN_XE + 0.0001, yq + HOOD_SLOT_W / 2, zu(AN_XE) + 0.0045), name='antenna exit slot in the annex aft wall, open at the bottom (D-272)')
    else:
        # T-022 Q4: RX hood (annex of the cover over the receiver, -y side): roof, outer wall, fore wall, aft wall with two bottom-open antenna exit slots (the cover is lowered over the RX and the laid antennas)
        hz = HOOD_ZR - ZP
        cv.box((HOOD_X0, -HOOD_Y1, HOOD_ZR - COV_T), (HOOD_X1, -COV_Y, HOOD_ZR), name='RX hood roof (0.6 mm, EST design value)')
        cv.prism('Y', -HOOD_Y1, [skin_pts(HOOD_X0, HOOD_X1) + [(HOOD_X1, HOOD_ZR - COV_T), (HOOD_X0, HOOD_ZR - COV_T)]], COV_T, name='RX hood outer wall (stands on the skin, T-077 p5)')
        cv.box((HOOD_X0, -HOOD_Y1 + COV_T, max(zu(HOOD_X0), zu(HOOD_X0 + COV_T))), (HOOD_X0 + COV_T, -COV_Y, HOOD_ZR - COV_T), name='RX hood fore wall')
        cv.box((HOOD_X1 - COV_T, -HOOD_Y1 + COV_T, max(zu(HOOD_X1), zu(HOOD_X1 - COV_T))), (HOOD_X1, -COV_Y, HOOD_ZR - COV_T), name='RX hood aft wall')
        (rxa0, rya0), (rxa1, rya1) = RX_B
        for ya_ in (rya0 + 2.5 * MM, rya1 - 2.5 * MM):
            cv.cut_box((HOOD_X1 - COV_T - 0.0001, ya_ - HOOD_SLOT_W / 2, zu(HOOD_X1) - 0.003), (HOOD_X1 + 0.0001, ya_ + HOOD_SLOT_W / 2, ZP + HOOD_SLOT_H),
                       name='antenna exit slot in the RX hood aft wall, open at the bottom (T-022 Q4)')
    for sy in (1, -1):
        ya, yb = sorted((sy * (COV_Y - 0.001), sy * (COV_Y + COV_T + 0.001)))
        if sy > 0:      # D-199: GPS lead slot, open at the bottom
            cv.cut_box((0.0575 + AV_DX - 0.0038, ya, zu(0.0575 + AV_DX) - 0.003), (0.0575 + AV_DX + 0.0038, yb, 0.0198), name='GPS lead slot, open at the bottom, closed roof (D-199)')
            # D-199: slot open at the bottom (the cover is lowered over the tail lying on the plate), closed at the top
            cv.cut_box((0.1160 + AV_DX - 0.0041, ya, zu(0.1160 + AV_DX) - 0.003), (0.1160 + AV_DX + 0.0041, yb, 0.0198), name='battery tail slot, open at the bottom, closed roof (D-199)')
    # T-022 Q4 (rung 1, subtract): the two roof-open -y sensor lead notches (x 0.0725 UART, 0.0512 I2C) are gone: both leads now stay inside the cover
    # ---- pitot: brass probe + silicone tube stub on its rear
    pt = ctx.part('AVN-006', rgb=(0.8, 0.7, 0.2))
    pt.tube('X', (PIT_X0, PIT_Y, 0.0), PIT_X1 + 0.0005 - PIT_X0, PIT_R, PIT_RI, name='pitot-static probe (EST 160 x 3 mm: RMRC publishes no size; measure)')
    bx0, bx1, bhy, bhz = PIT_B
    pt.box((bx0, PIT_Y - bhy, -bhz), (bx1, PIT_Y + bhy, bhz), name='plastic attachment block (RMRC: "with plastic attachment point"; size EST)')
    for k in ('T', 'S'):
        pt.cylinder('X', (bx1 - 0.0005, PIT_Y + PIT_DY[k], 0.0), 0.0065, PIT_NR, name='%s outlet barb on the block rear face (EST position and OD 2.0)' % ('total-pressure' if k == 'T' else 'static'))
    build_pitot_lines(ctx)


def pitot_paths():
    """D-208: waypoints of the total (T) and static (S) lines: block barb -> aft 11 mm -> up to z 9 -> aft over the spar -> board port (4 mm onto each barb)."""
    out = {}
    for k in ('T', 'S'):
        y = PIT_Y + PIT_DY[k]
        out[k] = [(PIT_B[1] + 0.0015, y, 0.0), (PT_XR, y, 0.0), (PT_XR, y, PT_ZT), (AS_SX[0] - 0.0020, y, PT_ZT)]
    return out


def _tail(line, pts, R, back=0.003):
    """T-301b: strand 'line' starts in the common bundle, straight over its first 'back' metres; pts = its own way from the FC pad / plug pin to there, corners rounded with R."""
    i = next(k for k in range(len(line)) if math.dist(line[k], line[0]) >= back)
    return _smooth(pts + [line[0], line[i]], R)[0] + line[i + 1:]


def _oriented(P, d, offs, W):
    """Strands of diameter d along the dense line P with the bundle width held in the given direction W[i] (instead of the frame transport of _strands_s, which rolls the bundle at 3-D corners); offs = [(across, up)]."""
    n, T = len(P), []
    for i in range(n):
        T.append(_unit(_sub(P[min(i + 1, n - 1)], P[max(i - 1, 0)])))
    w = [_unit(_sub(W[i], _mul(T[i], _dot(W[i], T[i])))) for i in range(n)]
    return [([_add(P[i], _add(_mul(w[i], a), _mul(_cross(T[i], w[i]), b))) for i in range(n)], d) for a, b in offs]


def _level(P):
    """horizontal width direction for every point of P (held where the line is steep)"""
    W, last = [], (0.0, 1.0, 0.0)
    for i in range(len(P)):
        t = _unit(_sub(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)]))
        h = math.hypot(t[0], t[1])
        last = (-t[1] / h, t[0] / h, 0.0) if h > 0.35 else last
        W.append(last)
    return W


def _pin_way(line, xp, y, z):
    """way of one conductor from its plug pin (inside the plug) to the bundle: first across at its own height, then to the pin row"""
    return [(xp, y, z), (xp, y + 0.0020, z), (xp, y + 0.0055, line[0][2])]


def _flat_z(d):
    """height of a strand of diameter d lying on a pad of the flight board (0.1 mm into the solder)"""
    return FC_TOP + 0.25 * MM + d / 2 - 0.1 * MM


I2C_Z0 = FC_TOP + GH_PLUG_H / 2             # height of the two plug leads: plug mid height


def i2c_path():
    """D-208 / T-022 Q4 / T-301b: airspeed I2C lead, plug in the FC socket I2C2 (opens inboard) -> +y at plug height INSIDE the bay cover to the lane at |y| UART_Y (between the -y phase bundle and the cover
    wall) -> down to z 22 (above the servo-lead drop column at x 83) -> aft at z 22 -> down at x 78 through the part of the left plate window that lies inside the cover and the skin
    slit into the core -> outboard in a groove at x 109.5 (deep under the servo-lead groove, shallow over the fin rib tube) -> forward into the board plug. The lead never leaves the cover
    and the groove."""
    x, y, z = FC_PADS['I2C']
    return [(x, y, z), (x, y + 0.0130, z), (0.0512 + AV_DX, -UART_Y, I2C_Z0), (0.0512 + AV_DX, -UART_Y, I2C_ZH), (I2C_XD, -UART_Y, I2C_ZH), (I2C_XD, -UART_Y, I2C_ZD), (I2C_X, -UART_Y, I2C_ZD),
            (I2C_X, -0.150, I2C_ZD), (I2C_X, -0.230, I2C_ZD), (I2C_X, -0.280, I2C_ZS), (I2C_X, I2C_YF, I2C_ZS), (I2C_XF, I2C_YF, I2C_ZS), (I2C_XF, I2C_YO, I2C_ZS),
            (I2C_XB, I2C_YO, I2C_ZS), (I2C_XB, PIT_Y, I2C_ZS), (AS_B[1][0] - 0.0025, PIT_Y, AS_ZB + T_PCB + 2.1 * MM)]


I2C_LAY = 0.100
I2C_ARC0 = 0.0670                           # CALC: arc from the old FC pad to the point z 30 of the drop at |y| UART_Y (route before T-301b): the twist phase of the bundle is kept from there on, the core grooves were cut for it


def i2c_strands():
    """(dense centre line, strands): the 2 x 2 bundle starts 13 mm from the plug pins, the four conductors fan out to the plug pins (pitch 1.25)."""
    x, y, z = FC_PADS['I2C']
    wd = 1.0 * MM
    p = i2c_path()
    P = _smooth(p[1:], 0.004)[0]
    s, k = 0.0, 1
    while not (P[k][2] < 0.030 and P[k][1] > -0.030):
        s += math.dist(P[k], P[k - 1]); k += 1
    st = _strands_s(P, wd, [((j % 2 - 0.5) * wd, (j // 2 - 0.5) * wd) for j in range(4)], I2C_LAY, math.pi / 2 + 2 * math.pi * (I2C_ARC0 - s) / I2C_LAY)
    od = sorted(range(4), key=lambda j: st[j][0][0][0])
    out = list(st)
    for n, j in enumerate(od):
        xp = x + (n - 1.5) * GH_PITCH
        out[j] = (_tail(st[j][0], _pin_way(st[j][0], xp, y, z), 0.004), wd)
    return _smooth(p, 0.004)[0], out


RX_PADS = [(RX_B[0][0] + 1.2 * MM, RX_B[0][1] + 2.2 * MM + j * 2.8 * MM) for j in range(4)]          # the four pads drawn on the receiver
UART_WAY = (('R5', 3, 0.0696, -0.0732), ('T5', 2, 0.0696, -0.0744), ('RG', 1, 0.0709, -0.0756), ('RV', 0, 0.0696, -0.0768))     # FC pad, receiver pad (order EST: read the names on the receiver), x and y of its drop column


def uart_strands():
    """T-301b: receiver lead (CRSF on UART5 = SERIAL5): the four FC pads are not next to each other, so each conductor has its own way: pad -> aft off the board at z 36.4 -> to a row of four columns at x 70,
    y -73 .. -77 (between the aft edge of the carrier plate and the two aft carrier arms, 2 mm behind the left servo lead) -> down to the receiver pad height -> aft onto its pad. All under the annex."""
    d = 1.0 * MM
    z0, z1, z2 = _flat_z(d), 0.0364, ZP + 1.2 * MM + 0.25 * MM + d / 2 - 0.1 * MM
    out = []
    for k, j, xc, yc in UART_WAY:
        x, y, _ = FC_PADS[k]
        P = [(x, y, z0), (x + 0.0026, y, z1)]
        if k == 'T5':
            P += [(0.0640, yc, z1)]
        else:
            P += [(xc, y, z1)]
        P += [(xc, yc, z1), (xc, yc, z2), RX_PADS[j] + (z2,)]
        out.append((_smooth(P, 0.004)[0], d))
    return out[1][0], out


def uart_path():
    """centre line of the receiver lead = its T5 conductor"""
    return uart_strands()[0]


def _tube_mesh(P, ro, ri, n=16):
    """Closed hollow tube (outer ro, inner ri) swept along the dense centre line P with parallel-transport frames; annular end faces. Outward wound."""
    T = [_unit(_sub(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)])) for i in range(len(P))]
    a = (1.0, 0.0, 0.0) if abs(T[0][0]) < 0.9 else (0.0, 1.0, 0.0)
    N = _unit(_cross(T[0], a))
    frames = []
    for i in range(len(P)):
        if i:
            N = _unit(_sub(N, _mul(T[i], _dot(N, T[i]))))
        frames.append((N, _cross(T[i], N)))
    V = []
    for (N_, B_), p in zip(frames, P):
        for r in (ro, ri):
            for j in range(n):
                th = 2 * math.pi * j / n
                V.append(_add(p, _add(_mul(N_, r * math.cos(th)), _mul(B_, r * math.sin(th)))))

    def idx(i, o, j):                                   # o = 0 outer ring, 1 inner ring
        return i * 2 * n + o * n + (j % n)
    F = []
    for i in range(len(P) - 1):
        for j in range(n):
            a0, a1, b0, b1 = idx(i, 0, j), idx(i, 0, j + 1), idx(i + 1, 0, j), idx(i + 1, 0, j + 1)
            F += [(a0, a1, b1), (a0, b1, b0)]
            a0, a1, b0, b1 = idx(i, 1, j), idx(i, 1, j + 1), idx(i + 1, 1, j), idx(i + 1, 1, j + 1)
            F += [(a0, b1, a1), (a0, b0, b1)]
    for i, sgn in ((0, -1), (len(P) - 1, 1)):
        for j in range(n):
            o0, o1, i0, i1 = idx(i, 0, j), idx(i, 0, j + 1), idx(i, 1, j), idx(i, 1, j + 1)
            F += [(o0, i1, o1), (o0, i0, i1)] if sgn < 0 else [(o0, o1, i1), (o0, i1, i0)]
    return V, F


def build_pitot_lines(ctx):
    """The two lines as parts (silicone swept along the route, bend radius 4 mm) and their pockets in the foam core (shop cuts, routed from above)."""
    for k in ('T', 'S'):
        P_, _r = _smooth(pitot_paths()[k], 0.004)
        v, t = _tube_mesh(P_, PT_D / 2, 0.0010)          # V RMRC 2 mm ID
        ctx.part('AVN-009-' + k, rgb=(0.85, 0.85, 0.8)).mesh(v, t, name='silicone tubing 2 / 4 mm along the CAD route (D-208)')
    core = ctx.components['WNG-001']
    bx0, bx1, bhy, bhz = PIT_B
    core.cut_box((-0.003, PIT_Y - bhy - 0.0005, -bhz - 0.0005), (bx0, PIT_Y + bhy + 0.0005, bhz + 0.0005),
                 name='pitot nose channel: the attachment block slides in from the front, filled with foam and epoxy after (D-208)')
    yl, yh = PIT_Y - 0.0055, PIT_Y + 0.0055
    core.cut_box((bx0, yl, -0.0035), (PT_XR + 0.0025, yh, 0.0170), name='pitot line pocket behind the probe, open through the upper skin, taped after (D-208)')
    core.cut_box((PT_XR + 0.0025, yl, PT_ZT - 0.0028), (AS_B[0][0] + 0.0005, yh, 0.0170), name='pitot line slot over the spar, open through the upper skin (D-208; floor 0.5 mm lower, T-099 F-2b D-247: the 4 mm bend put the tube 0.19 mm under the old floor)')
    (ax0, ay0), (ax1, ay1) = AS_B
    core.cut_box((ax0 - 0.0005, ay0 - 0.0005, AS_ZB - 0.0005), (ax1 + 0.0005, ay1 + 0.0005, 0.0170), name='airspeed board pocket, open through the upper skin, taped after (D-208)')


def _arm_loop(cx, cy, ux, uy):
    """Tapered servo arm outline (hub r 4, tip r 2, EST) from the hub centre towards unit (ux, uy), tip at ARM_R."""
    ph = math.atan2(uy, ux)
    pts = [(cx + 4.0 * MM * math.cos(ph + math.radians(90 + 180 * i / 8)), cy + 4.0 * MM * math.sin(ph + math.radians(90 + 180 * i / 8)))
           for i in range(9)]
    tx, ty = cx + ux * ARM_R, cy + uy * ARM_R
    pts += [(tx + 2.0 * MM * math.cos(ph + math.radians(-90 + 180 * i / 8)), ty + 2.0 * MM * math.sin(ph + math.radians(-90 + 180 * i / 8)))
            for i in range(9)]
    return pts


def build_mechanisms(ctx):
    for s, sy in (('R', 1), ('L', -1)):
        yc = sy * SERVO_Y
        sv = ctx.part('MEC-001-' + s, rgb=(0.2, 0.2, 0.2))
        sv.box((SV_X0, yc - SV_DY, SV_Z0), (SV_X1, yc + SV_DY, SV_Z1), name='servo case (overall 28.4 x 26.7 x 13.0; ears and output boss "-")')
        sv.cylinder('Z', (0.1305, yc, SV_Z1), 0.003, 0.0020, name='servo lead strain-relief boot (EST)')
        # arm: neutral tip points inboard, perpendicular to the rod (rod parallel to x)
        ux, uy = 0.0, -sy
        ar = ctx.part('MEC-002-' + s, rgb=(0.9, 0.9, 0.9))
        loops = [_arm_loop(SV_XS, yc, ux, uy), _ring(SV_XS, yc, 1.1 * MM, 12), _ring(SV_XS, yc + uy * ARM_R, ARM_HOLE_D / 2, 12)]
        ar.prism('Z', ARM_Z0, loops, ARM_T, name='servo arm (hub bore for the 23T spline; hole 1.90 mm drilled at 8.5 mm, D-271 (was 1.93 mm D-269, 1.3 mm D-212 rev 3); hole row beyond the used hole "-")')
        # Z-bend keeper (D-212 rev 3): spacer + bridge, clamped by the arm screw
        kp = ctx.part('MEC-008-' + s, rgb=(0.9, 0.9, 0.9))
        sp_, br_, hl_ = keeper_loops(sy)
        kp.prism('Z', ARM_Z1, [sp_, hl_], KEEP_Z0 - ARM_Z1, name='keeper spacer 1.5 mm (on the arm top, 2 mm short of the arm hole)')
        kp.prism('Z', KEEP_Z0, [br_, hl_], KEEP_T, name='keeper bridge 1.0 mm over the Z-bend (underside = rod top at the hi joint state, 10.20 mm; AM-071 M-2)')
        # screw
        hw = ctx.part('HWC-002-' + s, rgb=(0.7, 0.7, 0.75))
        k9.hw_screw(hw, 'Z', (SV_XS, yc, KEEP_Z1), -1, 'M2', ARM_SCREW_L, 'pan', name='M2x8 pan screw')
        ctx.seat('MEC-001-' + s, 'HWC-002-' + s, 'output-shaft thread for the arm screw', bodies=('shank',))
        # horn: one flat PETG profile, blade above the skin + rib in a slot through the elevon (D-212 rev 3)
        hy = ROD_Y(sy)
        hn = ctx.part('MEC-004-' + s, rgb=(0.9, 0.9, 0.9))
        hole = _ring(HORN_XH, ROD_Z, HORN_HOLE_D / 2, 12)
        hn.prism('Y', hy - HORN_CORE_T / 2, [horn_cheek_profile(), hole], HORN_CORE_T,
                 name='horn core 1.0 mm PETG: head and blade (hole 9.155 mm directly above the hinge axis, drilled #58 1.067 mm; D-271)')
        hn.prism('Y', hy - HORN_T / 2, [horn_rib_profile()], HORN_T,
                 name='horn rib 2.0 mm PETG through the elevon, 2.5-55 mm aft of the hinge line (D-271: the rib below the skin is the full 2 mm)')
        hc = ctx.part('MEC-009-' + s, rgb=(0.1, 0.1, 0.12))
        for sg in (-1, 1):
            y0 = hy + (HORN_CORE_T / 2 if sg > 0 else -HORN_T / 2)
            hc.prism('Y', y0, [horn_cheek_profile(), hole], HORN_CF_T,
                     name='horn CF cheek %s 0.5 mm (BOM T2 sheet): head and blade down to the skin line, hole #58 1.067 mm (D-271)' % ('outboard' if sg * sy > 0 else 'inboard'))
        ctx.components['WNG-006-' + s].cut_box((HORN_SLOT_X[0], hy - HORN_SLOT_W / 2, -0.012), (HORN_SLOT_X[1], hy + HORN_SLOT_W / 2, 0.004),
                                               name='horn rib slot 2.2 mm through the elevon, x 2.4-55.1 mm aft of the hinge line (D-212 rev 3; taped over after bonding)')
        # pushrod: Z-bend pin in the arm hole, rod to the horn, clevis straddling the blade
        tipx, tipy = SV_XS, yc + uy * ARM_R
        rd = ctx.part('MEC-003-' + s, rgb=(0.6, 0.6, 0.6))
        rd.cylinder('Z', (tipx, tipy, ROD_Z - ROD_LEG_L), ROD_LEG_L, ROD_D / 2, name='rod Z-bend leg through the arm hole (leg 2.50 mm below the rod axis, end 0.25 mm inside the arm underside at the mid joint height; held down by the keeper MEC-008)')
        xe = HORN_XH - 0.0055                                   # clevis body starts here (5.5 mm before the hole: the horn head reaches 2.2 mm ahead of it, the sleeve ends 3.5 mm ahead; D-212)
        rd.cylinder('X', (tipx, tipy, ROD_Z), xe - tipx, ROD_D / 2, name='pushrod')
        rd.tube('X', (xe, tipy, ROD_Z), 0.0020, 1.5 * MM, ROD_D / 2, name='clevis sleeve (EST OD 3.0, 2 mm; fork cheeks follow)')
        for sg in (-1, 1):
            yb = tipy + sg * 1.5 * MM
            rd.box((xe + 0.0020, yb - 0.4 * MM, ROD_Z - 1.6 * MM), (HORN_XH + 1.5 * MM, yb + 0.4 * MM, ROD_Z + 1.6 * MM), name='clevis cheek (EST 0.8 x 3.2)')
        pn = ctx.part('MEC-005-' + s, rgb=(0.8, 0.8, 0.85))
        pn.cylinder('Y', (HORN_XH, tipy - 2.2 * MM, ROD_Z), 4.4 * MM, 0.5 * MM, name='clevis pin 1.0 mm (EST)')
        ctx.seat('MEC-003-' + s, 'MEC-005-' + s, 'pin holes in the clevis cheeks')


def build_landing(ctx):
    sh = ctx.part('GER-001-UR', rgb=(0.9, 0.9, 0.9))
    sh.tube('Z', (XFIN_T, YFIN, FIN_H - 0.012), 0.012, 0.0105, FIN_OD / 2, name='shoe ring')
    sh.cylinder('Z', (XFIN_T, YFIN, FIN_H), 0.003, 0.0105, name='shoe cap')
    sh.box((XFIN_T + 0.0080, YFIN - 0.0105, FIN_H - 0.012), (XFIN_T + 0.0135, YFIN + 0.0105, FIN_H + 0.003), name='shoe plate')
    pd = ctx.part('GER-002-UR', rgb=(0.1, 0.1, 0.1))
    pd.box((XFIN_T + 0.0135, YFIN - 0.0075, FIN_H - 0.009), (X_GROUND, YFIN + 0.0075, FIN_H + 0.003), name='foot pad')
    for pre in ('GER-001-', 'GER-002-'):
        ctx.mirror(pre + 'UR', pre + 'UL', plane='XZ')
        ctx.mirror(pre + 'UR', pre + 'LR', plane='XY')
        ctx.mirror(pre + 'UL', pre + 'LL', plane='XY')
    for st in ST:
        ctx.seat('GER-001-' + st, 'FIN-001-' + ('R' if ST[st][0] > 0 else 'L'), 'shoe bore on the tube end')
    ctx.keepout_halfspace('KO-GROUND', 'X', X_GROUND, 1, tuple('GER-002-' + s for s in ST))


def _arm_line(st):
    """Wire points along the arm (aft side), then through the cup hole to the motor lead exit."""
    ys = (R_M - 0.085)
    a0 = mworld(st, (0.020, -ys, 0.0135))
    h1 = mworld(st, (0.020, 0.0, 0.0135))
    h2 = mworld(st, (-0.0145, 0.0, 0.0135))
    return a0, h1, h2


# D-194: the harness routes were tuned at absolute heights for the old datum; they follow the skin (-WING_DZ) and the FC stack (+1.5 mm pads)
_DZ = -WING_DZ
_ZF = 0.044 - WING_DZ + 0.0015


PH_LAY = 0.080                              # EST light twist of each phase triple, one turn per 80 mm (as tied with the heat-shrink / ties; not a datasheet value)
Z_HI = 0.036                                # T-077 p5: bundle height over the FC (see phase_route)
Z_RUN = 0.017                               # height of the bundles over the plate beside the FC (bundle bottom 2.1 mm over the plate top, 0.8 mm of drape fits)


def phase_route(st, px, py, z_pad):
    """D-199 / D-202 phase-lead bundle (tri of 1.8 mm strands), motor to ESC pad, ENCLOSED over its whole length. Waypoints and the bend radius at each interior
    vertex (m). Cup frame: motor base (inside the ring) -> +x through the cup lead hole (y 5.5 mm) -> 4 mm bend in the cup collar -> -y inside the arm tube bore to
    y -0.150 -> down the bore (offset PH_DT on the exit side) to s = +-18 mm -> 4 mm bend out through the 4.8 mm tube / doubler / sleeve hole -> 4 mm bend aft inside the hub
    conduit HRN-004 (12 mm above the tube axis) -> aft along x to the drop column (x -53) -> 4 mm sideways step to the raceway lane (y 17 upper arms / 21 lower arms) -> 4 mm bend
    into the drop (upper arms) or rise (lower arms) -> 6 mm bend aft into the raceway HRN-003 (z 2.7) -> aft under the tray plate to the tray end (x 22.5) -> open foam ditch under
    the bay cover to x 29 -> up to z 17 inside the cover, aft over the plate beside the FC (|y| >= 15) -> up to z 28 under the roof over the ESC -> slanting down to the ESC pad.
    Smoothed by _smooth (>= 4 mm everywhere). Returns (points, radii, index of the vertex whose following leg is the free run over the plate)."""
    sy, sz = ST[st]
    c = CD[st]
    xa, za = ph_arm_xz(st)
    k = arm_up_sign(st)
    # T-083: the X2216 leads leave the can radially (+y, cup frame) LEAD_DX above the base face (start inside the can wall, r 11.5), 4 mm bend into the plate hole at PH_Y
    xl = X_MB - LEAD_DX
    pts = [mworld(st, (xl, 0.0115, 0.0)), mworld(st, (xl, PH_Y, 0.0)), mworld(st, (PH_XC, PH_Y, 0.0)), mworld(st, (PH_XC, -0.150, 0.0)),
           a2w(st, (xa, HOLE_S + 0.020, za)), a2w(st, (xa, HOLE_S - CD_UOFF, za)), a2w(st, (xa, HOLE_S - CD_UOFF, SIG[st] * k * CD_TT))]
    rad = [0.004, 0.004, 0.040, 0.040, 0.004, 0.004]
    yl = c['yl']
    pts += [(XV, c['y1'], c['z1']), (XV, yl, c['z1']), (XV, yl, RW_ZB), (RW_XR, yl, RW_ZB), (RW_XR, yl, Z_HI)]
    rad += [0.004, 0.004, 0.006, 0.006, 0.006]
    i_sag = len(pts) - 1
    # T-077 p5 (R2 / 3b): the 45 mm wide FC (y +-22.5) now spans the bundle lanes (y 17 / 21), so the bundles rise straight to z 36 at x 29, run aft over the FC (top of the hard-mounted FC envelope of that time z 30.4 + 0.6 clearance bottom z 34.1), come down to z 28 after the FC aft edge (x 62) under the roof step, and end on the ESC pads
    pts += [(0.0585, yl, Z_HI), (px - 0.004, yl, 0.028)]
    rad += [0.006, 0.006]
    pts += [(px, py, z_pad)]
    return pts, rad, i_sag


def phase_path(st, px, py, z_pad):
    """Dense smooth centre line of the bundle (with the drape on the free run over the plate) and the effective bend radii."""
    pts, rad, i_sag = phase_route(st, px, py, z_pad)
    return _smooth(pts, rad, sag={i_sag: (0.0008, (0, 0, -1))})


# D-198 bottom-up mass of the lumped harness remainder HRN-001 (replaces the 50.9 g "110 g allocation less itemised parts"). T-083: the X2216 has 100 mm stock
# leads (SunnySky drawing), taken to be inside the 67.5 g page mass (EST, not stated), so the length beyond 0.10 m (+ 30 mm splice overlap) is added (was 0.40 m, MN2212).
WIRE_G_PER_M = {12: 38.0, 18: 8.6, 26: 2.0, 28: 1.2}   # g per metre PER CONDUCTOR. 12 AWG silicone (AM-071): EST, copper 3.31 mm2 x 8.96 g/cm3 = 29.7 g/m + silicone wall (OD 3.6 mm EST, 1.2 g/cm3) 8.3 g/m. 18 AWG M22759/32-18 ETFE
# (AM-071 M-4): EST, copper 0.823 mm2 x 8.96 g/cm3 = 7.4 g/m + ETFE wall at 1.7 g/cm3 = 8.6 g/m (no opened mass source). 26 / 28 AWG: EST (copper 1.15 / 0.72 g/m + insulation). The old 20 AWG value (V Pimoroni 14.2 g per 2 conductors) is retired with the 20 AWG extensions.


def _plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


SRV_DROP = {1: SRV_YD, -1: FC_YC - 0.005}   # y of the skin slit where each servo lead goes down into its groove: +y lead at |y| 24 as before; -y lead at y -80 (its drop column is at y SRV_YD8), between the FC bosses (y -84.5 and -65.5 edges), slit 8 mm wide
SRV_HW = {1: 0.0045, -1: 0.0040}            # slit half width in y
ESC_XH, ESC_ZH = 0.0685, 0.0415             # T-092: lane of the ESC signal bundle along y (x 68.5, z 41.5: under the 44.5 mm roof inner face, over the phase bundles z <= 37.9, 1.9 mm aft of the RX / GPS lanes)


def _sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


SRV_D = 1.2 * MM                            # EST 26 AWG servo conductor OD
SRV_XS = 0.0410                             # the three conductors of a servo lead form one ribbon from here on, 2.75 mm aft of the signal pad


def servo_lead_pts(sg):
    """Waypoints of servo lead sg (+1 R: pads M6 / Vx / G, -1 L: pads M5 / Vx / G, T-301b): from the pads at the leading-edge side aft over the flight board, off its aft edge, to the skin slit
    -> groove along y 3 mm under the skin -> along the skin to the servo. The first point is the middle (Vx) pad."""
    x, y, z = FC_PADS['V6' if sg > 0 else 'V5']
    z0 = _flat_z(SRV_D)
    yd = SRV_DROP[sg]
    zg1 = servo_zc(SRV_XD)
    xs_ = [SRV_XD, 0.083, 0.097, 0.110, 0.1215]
    if sg > 0:
        # right lead: over the left one (z 39.6 against 37.4), down beside the board and the carrier plate at x 64.4 to z 27.3, then as T-115 / D-272: step to x SRV_XC7 and cross the bay at z SRV_ZC7 between the
        # phase bundles (above) and the battery pair E-HRN-15 (below), drop at |y| 24
        pts = [(x, y, z0), (SRV_XS, y, 0.0374), (0.0460, -0.0798, 0.0386), (0.0520, -0.0815, 0.0396), (0.0644, -0.0815, 0.0396), (0.0644, -0.0725, 0.0396), (0.0644, -0.0620, 0.0273), (0.0644, SRV_YB, 0.0273),
               (SRV_XC7, SRV_YB + SRV_DY, SRV_ZC7), (SRV_XC7, yd, SRV_ZC7), (SRV_XC7, yd, zg1), (SRV_XD, sg * SRV_YG, zg1)]
    else:
        # left lead: straight aft, then T-115 / D-272 (hit 8): down at x SRV_XC8, y SRV_YD8 beside the carrier plate with the ribbon thin in x, back to x 64.0 below the plate, flat into the groove
        pts = [(x, y, z0), (SRV_XS, y, 0.0373), (0.0460, -0.0766, 0.0383), (0.0540, -0.0779, 0.0382), (0.0600, SRV_YD8, 0.0374), (SRV_XC8, SRV_YD8, 0.0374), (SRV_XC8, SRV_YD8, 0.0205), (SRV_XD, SRV_YD8, 0.0165),
               (SRV_XD, SRV_YD8, zg1), (SRV_XD, sg * SRV_YG, zg1)]
    pts += [(xx, sg * SRV_YG, servo_zc(xx)) for xx in xs_[1:]]
    pts += [(0.1265, sg * SRV_YG, 0.0083), (0.1305, sg * SERVO_Y, SV_Z1 + 0.003)]
    return pts


SRV_R = {1: [0.004] * 9 + [0.003] * 20, -1: [0.004] * 5 + [0.003] * 20}


def servo_strands(sg):
    """(dense centre line, strands [signal, Vx, G]): a ribbon that stands on edge over its pad row (signal below, G on top, so each conductor comes down on its own pad), lies flat before it leaves the board, and keeps
    the lie of T-084 / T-115 in the drop and the groove. Width direction given directly (no twist trim)."""
    p = servo_lead_pts(sg)
    P = _smooth(p[1:], SRV_R[sg][1:len(p) - 2])[0]
    W, first = _level(P), True
    xa, xb = (0.0440, 0.0560) if sg < 0 else (0.0440, 0.0580)
    for i in range(len(P)):
        if sg < 0 and P[i][1] > SRV_YD8 - 0.0015 and P[i][2] < 0.0365:       # the drop column: ribbon along y, turned to x below the carrier plate
            a = math.pi / 2 * _sm((0.0165 - P[i][2]) / 0.007)
            W[i] = (math.sin(a), math.cos(a), 0.0)
        if first:
            a = math.pi / 2 * (1 - _sm((P[i][0] - xa) / (xb - xa)))
            first = P[i][0] < xb
            W[i] = _add(_mul(W[i], math.cos(a)), (0.0, 0.0, math.sin(a)))
    out = []
    pitch = 1.25 * MM
    for k, (q, (line, _d)) in enumerate(zip('SVG', _oriented(P, SRV_D, [(-pitch, 0.0), (0.0, 0.0), (pitch, 0.0)], W))):
        x, y, _ = FC_PADS[q + ('6' if sg > 0 else '5')]
        z0 = _flat_z(SRV_D)
        way = [(x, y, z0)] + ([] if k == 0 else [(x + (0.0019 if k == 1 else 0.0030), y, line[0][2])])
        out.append((_tail(line, way, 0.003), SRV_D))
    return _smooth(p, SRV_R[sg][:len(p) - 2])[0], out


def esc_path():
    """ESC signal bundle: ESC SIG pad -> forward over the ESC -> up to the high lane (x 68.5, z 41.5) -> under the cover roof, from y -26 on a diagonal over the sockets (top z 39.7) to the pads M1..M4 at the leading-edge side (T-301b)."""
    sx, sy_ = ESC_PADS['SIG']
    fx, fy, fz = FC_PADS['ESC']
    _zr = ESC_TOP + 0.0046
    return [(sx, sy_, ESC_TOP + 0.002), (sx - 0.007, sy_, _zr), (0.0905 + AV_DX, sy_, _zr), (ESC_XH, sy_, ESC_ZH), (ESC_XH, -0.0260, ESC_ZH), (0.0515, -0.0610, ESC_ZH), (0.0435, fy, 0.0395), (fx, fy, _flat_z(1.3 * MM))]


def esc_strands():
    """(dense centre line, 5 strands): 3 x 2 bundle to (51.5, -61), then every conductor to its own pad: M1, M2, M4, ground, M3."""
    wd = 1.3 * MM                                              # EST 26 AWG silicone OD
    p = esc_path()
    P = _smooth(p[:6], [0.004, 0.006, 0.006, 0.006])[0]
    wp = 1.42 * MM                                             # strand pitch in the bundle: 0.12 mm air, so the strands do not press into each other where the bundle turns
    st = _oriented(P, wd, [((j % 3 - 1) * wp, (j // 3 - 0.5) * wp) for j in range(5)], _level(P))   # 3 across, 2 high; AM-071: 5 conductors (VBAT removed)
    z0 = _flat_z(wd)
    out = []
    for (line, d), k in zip(st, ('M1', 'M2', 'M4', 'MG', 'M3')):
        x, y, _ = FC_PADS[k]
        way = [(x, y, z0), (0.0370, y, 0.0393), (0.0435, y + 0.0010, 0.0405)] if k == 'MG' else [(x, y, z0), (0.0435, y, 0.0403 if k == 'M3' else 0.0393)]
        out.append((_tail(line[::-1], way, 0.004)[::-1], d))
    return _smooth(p, [0.004, 0.006, 0.006, 0.006, 0.006, 0.004])[0], out


BAT_Z_LOW = 0.0150                          # EST lane height of the 12 AWG pairs (centre) low in the bay: under the I2C lane (z 22) and the UART lane (z 25) at |y| 24.4, strands 13.2 .. 16.8 over the skin (z 12 at x 55)
BAT_Z_MID = 0.0225                          # EST centre height over the +y (M6) servo lead (x 62.2 .. 65.8, top z 19.7): strand bottom 20.7, 1.0 mm clear; the turn to -y is made at this height (a pure yaw), then the descent runs along y
BAT_Z_HI = 0.0270                           # centre height over the ESC (roof inner face 32.0, strand top 28.8; ESC top 19.4 + phase pad mounds 21.8)
BAT_Z_PAD_FC = FC_ZB_TOP + 0.00025 + WIRE12_D / 2 - 0.0001   # conductor lying on the FC power pad (pad top + one radius, 0.1 mm into the solder)


def bat_in_route():
    """AM-071 C-1, E-HRN-12 (centre line of the flat 12 AWG pair; strands +-WIRE12_P across): back of the aircraft half of the XT90 (x 93.5) -> aft 7.5 mm -> inboard along y on the skin to the bottom-open cover slot
    (x 101, y 26.5) -> 45 deg diagonal to the corridor behind the ESC (x 108) -> climbs to z 27 -> inboard to y -8.5 -> forward over the ESC (the SIG bundle is at y 0, the UL pad bundle at |y| >= 11) and over the +y servo lead
    at z 22.5 -> -y at x 55, down to z 15 between y -19 and -24 -> low in the central bay, under the I2C lane (z 22) at |y| 24.4 -> T-301b: up into the gap between the two FC boards onto the BAT-IN pad (this line);
    the ground conductor leaves the pair at y -31 (bat_in_strands). Waypoints (m), bend radii."""
    x, y, _ = FC_PADS['BI']
    pts = [(_xt0 + 2 * XT90_L - 0.0005, LEAD_Y1, BAT_Z_LOW), (0.1010, LEAD_Y1, BAT_Z_LOW), (0.1010, 0.0240, BAT_Z_LOW), (0.1080, 0.0170, BAT_Z_LOW), (0.1080, 0.0050, BAT_Z_HI), (0.1080, -0.0085, BAT_Z_HI),
           (0.0730, -0.0085, BAT_Z_HI), (0.0665, -0.0085, BAT_Z_MID), (FC_PWR_XI, -0.0085, BAT_Z_MID), (FC_PWR_XI, -0.0190, BAT_Z_MID), (FC_PWR_XI, -0.0240, BAT_Z_LOW), (FC_PWR_XI, -0.0390, BAT_Z_LOW),
           (FC_PWR_XI + 0.0020, -0.0455, BAT_Z_PAD_FC), (x, -0.0515, BAT_Z_PAD_FC), (x, y, BAT_Z_PAD_FC)]
    rad = [0.006] * (len(pts) - 2)
    rad[7] = 0.005                                           # the yaw turn at (55, -8.5): inner strand radius 3 mm
    return pts, rad


def bat_in_strands():
    """(dense centre line, [BAT-IN strand, ground strand]): one pair to y -31, then BAT-IN straight on to its pad; the ground rises over the OUT pair (which lies at z 15 there) to the outer GND pad."""
    pts, rad = bat_in_route()
    P = _smooth(pts[:11] + [(FC_PWR_XI, -0.0310, BAT_Z_LOW)], rad[:10])[0]
    st = sorted(_strands_s(P, WIRE12_D, [(WIRE12_P, 0.0), (-WIRE12_P, 0.0)]), key=lambda s: -s[0][-1][0])
    zp = BAT_Z_PAD_FC
    xb, y, _ = FC_PADS['BI']
    xg = FC_PADS['GI'][0]
    xi, xo = FC_PWR_XI + WIRE12_P, FC_PWR_XI - WIRE12_P
    wb = [(xb, y, zp), (xb, -0.0515, zp), (xi + 0.0010, -0.0455, zp), (xi, -0.0390, BAT_Z_LOW)]
    wg = [(xg, y, zp), (xg, -0.0470, zp), (0.0385, -0.0390, 0.0263), (0.0470, -0.0350, 0.0215)]
    return _smooth(pts, rad)[0], [(_tail(s[0][::-1], w, 0.006)[::-1], WIRE12_D) for s, w in zip(st, (wb, wg))]


def bat_out_route():
    """AM-071 C-1, E-HRN-15: FC BAT-OUT pad in the gap between the boards (this line; its ground conductor beside it, bat_out_strands) -> down to z 15 -> +y low in the central bay (under the I2C lane at |y| 24.4) -> up to z 23.8 -> aft at y 6.5
    under the +y servo lead and over the ESC (SIG bundle edge at y 2, UR pad bundle edge at y 11.1) -> diagonal down onto the ESC BAT pad (x 89.5, y 12)."""
    bx_, by_ = ESC_PADS['BAT']
    z_p = ESC_TOP + 0.002
    x, y, _ = FC_PADS['BO']
    pts = [(x, y, BAT_Z_PAD_FC), (x, -0.0515, BAT_Z_PAD_FC), (FC_PWR_XO, -0.0455, BAT_Z_PAD_FC), (FC_PWR_XO, -0.0390, BAT_Z_LOW), (FC_PWR_XO, -0.0140, BAT_Z_LOW), (FC_PWR_XO, -0.0040, BAT_Z_X), (FC_PWR_XO, 0.0065, BAT_Z_X),
           (0.0720, 0.0065, BAT_Z_X), (0.0800, 0.0065, 0.0255), (0.0850, 0.0099, 0.0255), (bx_, by_, z_p)]      # 30 deg yaw along the pad line, the descent starts aft of the LR pad joint block (x <= 84.1; strand bottom 23.7 clears its top 23.5)
    return pts, [0.006] * (len(pts) - 2)


def bat_out_strands():
    """(dense centre line, [BAT-OUT strand, ground strand]): fan from the pads (5.7 mm apart) to the flat pair (4.0 mm apart)."""
    pts, rad = bat_out_route()
    P = _smooth([(FC_PWR_XO, -0.0310, BAT_Z_LOW)] + pts[4:], rad[3:])[0]
    st = sorted(_strands_s(P, WIRE12_D, [(WIRE12_P, 0.0), (-WIRE12_P, 0.0)]), key=lambda s: -s[0][0][0])
    zp, out = BAT_Z_PAD_FC, []
    for s, k in zip(st, ('BO', 'GO')):
        xp, y, _ = FC_PADS[k]
        xs = s[0][0][0]
        out.append((_tail(s[0], [(xp, y, zp), (xp, -0.0515, zp), (xs, -0.0455, zp), (xs, -0.0390, BAT_Z_LOW)], 0.006), WIRE12_D))
    return _smooth(pts, rad)[0], out


def gps_path():
    """GPS lead: plug on the GPS board -> up inside the cover slot -> across the bay at z 40.5 over the phase bundles -> down to plug height -> plug in the FC socket GPS & I2C1 (T-301b)."""
    (gx0, gy0), (gx1, gy1) = GPS_B
    gcx = (gx0 + gx1) / 2
    zp_ = ZP + T_PCB + 1.8 * MM
    x, y, z = FC_PADS['GPS']
    return [(gcx, gy0 + 2.0 * MM, zp_), (gcx, 0.02475, zp_), (gcx, 0.02475, _ZF), (x - 0.0005, -0.0270, _ZF), (x, y + 0.0130, z + 0.0002), (x, y + 0.0090, z), (x, y, z)]


def gps_strands():
    """(dense centre line, 6 strands): 3 x 2 bundle, fan to the plug pins (pitch 1.25) over the last 13 mm."""
    wd = 1.0 * MM
    p = gps_path()
    x, y, z = p[-1]
    R = [0.0025, 0.004, 0.006, 0.006, 0.006]            # 2.5 mm at the GPS plug as before: a wider turn there lengthens the run outside the cover
    st = _strands_s(_smooth(p[:-2], R[:-2])[0], wd, [((j % 3 - 1) * wd, (j // 3 - 0.5) * wd) for j in range(6)])
    out = []
    for (line, d), n in zip(st, (0, 2, 5, 1, 3, 4)):           # pin order from the forward end: outer pins from the lower row
        xp = x + (n - 2.5) * GH_PITCH
        out.append((_tail(line[::-1], _pin_way(line[::-1], xp, y, z), 0.004)[::-1], d))
    return _smooth(p, R)[0], out


def _smean(eidf):
    """mean strand length (m) of a wire function"""
    st = eidf[1]
    return sum(_plen(l) for l, _d in st) / len(st)


SERVO_EXT_R, SERVO_EXT_L = 0.190, 0.040      # m, build step E3b (review 4 of the audit fixes, 2026-12-22)


def hrn_items():
    ext = 0.0                                          # D-272 (T-115 O1): splice allowance 30 -> 20 mm per strand, a lap solder splice on 18 AWG under the 15 mm heat-shrink
    for st in ST:
        px, py = ESC_PADS[st]
        ext += 3 * max(0.0, _plen(phase_path(st, px, py, ESC_TOP + 0.002)[0]) - LEAD_L + 0.020)
    pin, pout = _smean(bat_in_strands()), _smean(bat_out_strands())        # T-301b: mean length of the drawn strands
    lesc, lrx, lgps, li2c = (_smean(fn()) for fn in (esc_strands, uart_strands, gps_strands, i2c_strands))
    return [('phase-lead extensions: 12 strands of 18 AWG ETFE M22759/32-18, CAD route beyond the 0.10 m X2216 stock lead + 20 mm splice allowance (D-272 O1: a lap solder splice on 18 AWG under the 15 mm heat-shrink; was 30 mm) (%.2f m) at 8.6 g/m (EST)' % ext, round(ext * WIRE_G_PER_M[18], 1)),
            ('12 splices: solder + 15 mm heat-shrink, 0.15 g each (EST)', 1.8),
            ('battery power path through the FC current sensor (AM-071 C-1): 12 AWG pairs E-HRN-12 (%.0f mm, XT90 to FC BAT-IN / GND) + E-HRN-15 (%.0f mm, FC BAT-OUT / GND to the ESC), 4 conductors, mean drawn strand lengths, 38 g/m per conductor (EST); replaces the 5 g tail of the XT60 era'
             % (pin * 1e3, pout * 1e3), round(2 * (pin + pout) * WIRE_G_PER_M[12], 1)),
            ('8 power solder joints (2 XT90 cups on the aircraft half, 4 FC pads, 2 ESC pads) with 6 mm heat-shrink, 0.3 g each (EST)', 2.4),
            ('ESC signal ribbon 5 x 26 AWG x %.0f mm (CAD route to the FC pads M1..M4 and G, T-301b; AM-071: the VBAT conductor is removed, was 6) at 2.0 g/m (EST)' % (lesc * 1e3), round(5 * lesc * WIRE_G_PER_M[26], 1)),
            ('RX / GPS leads: RX 4 conductors of 28 AWG x %.0f mm and GPS 6 x %.0f mm (CAD routes, T-022 Q4, T-092) at 1.2 g/m (EST) + 2 JST plugs 0.5 g each (EST)' % (lrx * 1e3, lgps * 1e3),
             round(4 * lrx * WIRE_G_PER_M[28] + 6 * lgps * WIRE_G_PER_M[28] + 1.0, 1)),
            ('airspeed I2C lead (D-208): 4 conductors of 28 AWG x %.0f mm (CAD route to the left wing tip) at 1.2 g/m (EST) + 2 JST plugs 0.5 g each (EST; T-301b: plug at both ends)' % (li2c * 1e3),
             round(4 * li2c * WIRE_G_PER_M[28] + 1.0, 1)),
            ('servo leads: the 3-wire stock leads (240 +-8 mm, RMRC page, knowledge/order-risk-2026-12-05.md) are in the 20.5 g servo mass, plus 2 groove fish-wire ties', 0.2),
            ('servo lead extensions: the drawn routes are %.0f mm (right, M6) and %.0f mm (left, M5) against the 240 mm stock lead; extensions cut %.0f and %.0f mm (gap + 8 mm tolerance + 15 mm lap + about 15 mm slack), 3 x 26 AWG at 2.0 g/m + 1 splice 0.15 g each (EST), splices under the bay cover AVN-008 (enclosed, not in the exposed inventory)'
             % (_smean(servo_strands(1)) * 1e3, _smean(servo_strands(-1)) * 1e3, SERVO_EXT_R * 1e3, SERVO_EXT_L * 1e3),
             round(3 * (SERVO_EXT_R + SERVO_EXT_L) * WIRE_G_PER_M[26] + 0.30, 1)),
            ('heat-shrink sleeves at the cup collar / floor hole, ties, foam tape, solder (EST)', 5.0)]


HRN_ITEMS = hrn_items()
PARTS['HRN-001']['mass_g'] = round(sum(g for _n, g in HRN_ITEMS), 1)


def _route_centroid(pts):
    """Length-weighted centroid of a polyline (m)."""
    tot, c = 0.0, [0.0, 0.0, 0.0]
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        tot += L
        for k in range(3):
            c[k] += L * (a[k] + b[k]) / 2
    return [v / tot for v in c], tot


_ci, _li = _route_centroid(bat_in_route()[0])
_co, _lo = _route_centroid(bat_out_route()[0])
BAT_PATH_G = round(2 * (_li + _lo) * WIRE_G_PER_M[12], 1)
BAT_PATH_CG = [(_ci[k] * _li + _co[k] * _lo) / (_li + _lo) for k in range(3)]    # CAD centroid of the two 12 AWG pairs


def _pts_after(pts, d):
    """The polyline from the point d metres along it to its end."""
    for i in range(len(pts) - 1):
        L = math.dist(pts[i], pts[i + 1])
        if d <= L:
            return [tuple(pts[i][k] + (pts[i + 1][k] - pts[i][k]) * d / L for k in range(3))] + list(pts[i + 1:])
        d -= L
    return pts[-2:]


def hrn_rows():
    """T-335 (docs/audits/2026-12-24-harness-cg-check.md s1, s2, s5): the HRN_ITEMS rows as point masses, each on its own drawn route: [(row, g, (x, y, z))], one entry per route segment, so that the rows also give the spread (own inertia).
    Phase extensions start 80 mm along the route (100 mm of stock lead, which is in the motor mass, less the 20 mm splice overlap). Splices sit at that start. The 5.0 g row has no route: mean of the other rows."""
    g = [v for _n, v in HRN_ITEMS]
    out = []

    def routes(row, mass, lines):                       # split a row over its routes by length
        segs = [(math.dist(a, b), tuple((a[k] + b[k]) / 2 for k in range(3))) for l in lines for a, b in zip(l, l[1:])]
        tot = sum(L for L, _c in segs)
        out.extend((row, mass * L / tot, c) for L, c in segs)
    cl = lambda ps: [ps[0]]                             # centre line of the bundle; every *_strands function returns (centre line, strands)
    ph = [_pts_after(phase_path(st, ESC_PADS[st][0], ESC_PADS[st][1], ESC_TOP + 0.002)[0], LEAD_L - 0.020) for st in ST]
    routes('phase extensions', g[0], ph)
    for p in ph:
        out.append(('phase splices', g[1] / 4, tuple(p[0])))
    bi, bo = bat_in_route()[0], bat_out_route()[0]
    routes('battery pairs', g[2], [bi, bo])
    for p in (bi[0], bi[-1], bo[0], bo[-1]):              # 2 XT90 cups, 2 + 2 FC pads, 2 ESC pads
        out.append(('power joints', g[3] / 4, tuple(p)))
    routes('ESC signal', g[4], cl(esc_strands()))
    routes('RX and GPS leads', g[5], cl(uart_strands()) + cl(gps_strands()))
    routes('airspeed lead', g[6], cl(i2c_strands()))
    sr, sl = cl(servo_strands(1)), cl(servo_strands(-1))
    routes('groove ties', g[7], sr + sl)
    for sts, e in ((sr, SERVO_EXT_R), (sl, SERVO_EXT_L)):   # the extension is the first e metres from the FC pads
        for l in sts:
            keep = max(0.0, _plen(l) - e)
            routes('servo lead extensions', g[8] * e / (SERVO_EXT_R + SERVO_EXT_L) / len(sts), [_pts_after(list(l)[::-1], keep)])
    M_ = sum(r[1] for r in out)
    out.append(('sleeves, ties, tape, solder', g[9], tuple(sum(r[1] * r[2][k] for r in out) / M_ for k in range(3))))
    assert abs(sum(r[1] for r in out) - sum(g)) < 1e-6
    return out


HRN_ROWS = hrn_rows()
HRN_CG = tuple(sum(r[1] * r[2][k] for r in HRN_ROWS) / sum(r[1] for r in HRN_ROWS) for k in range(3))
HRD_X = 0.088                               # T-335: epoxy, screws and paint lump at the contact-area mean of the CAD joints, x 88 mm (docs/audits/2026-12-24-harness-cg-check.md s4; was typed at 100 mm without a source)
PARTS['HRN-001']['name'] = 'Harness remainder, bottom-up (D-198): phase-lead extensions, splices, ESC ribbon, sensor leads, servo ties, sleeves / ties / tape / solder - lumped'


def _wire_l(ctx, eid, ps):
    """Register a wire from (dense centre line, [(strand line, diameter)]); every strand ends on its own pad or pin."""
    ctx.wire(eid, ps[0], dia=ELEC[eid], strands=ps[1])
    _terms(ctx, eid)


def build_harness(ctx):
    build_raceway(ctx)
    h = ctx.part('HRN-001', proxy=True)
    h.cylinder('X', (HRN_CG[0] - 0.001, HRN_CG[1], HRN_CG[2]), 0.002, 0.001, name='harness lump at the mass centroid of its rows (hrn_rows, T-335)')
    z_pad = ESC_TOP + 0.002
    bx, by = ESC_PADS['BAT']
    # XT90 male half, pins (mated to the female, sockets, on the pack lead); AM-071 C-1: the 12 AWG pairs run to the FC BAT-IN / GND pads (E-HRN-12) and from the FC BAT-OUT / GND pads to the ESC battery pads (E-HRN-15)
    hf = ctx.part('HRN-002', rgb=(0.15, 0.15, 0.15))
    hf.prism('X', _xt0 + XT90_L, [_xt90_loop(LEAD_Y1, XT_Z)], XT90_L, name='XT90 male housing, pins (EST dimensions, measure on arrival)')
    xe = _xt0 + 2 * XT90_L
    m = 0.5 * MM
    ctx.wire('E-HRN-01', [(_xt0 + XT90_L - m, LEAD_Y1, XT_Z), (_xt0 + XT90_L + m, LEAD_Y1, XT_Z)], dia=0.003)
    # AM-071 C-1 battery pair IN (12 AWG, flat, strands +-WIRE12_P): out of the back of the aircraft half, inboard along y at x 101 on the skin THROUGH THE BOTTOM-OPEN SLOT in the cover end wall (the cover is lowered over it),
    # aft diagonal to the corridor behind the ESC (x 108), climbs to z 27 over the ESC, forward over the ESC / the +y servo lead / the central bay, then -y in the FC annex to the BAT-IN / GND pads on the FC inboard edge
    _wire_l(ctx, 'E-HRN-12', bat_in_strands())
    # AM-071 C-1 battery pair OUT: FC BAT-OUT / GND pads -> +y in the central bay -> aft over the ESC -> down onto the ESC BAT pad
    _wire_l(ctx, 'E-HRN-15', bat_out_strands())
    # D-199 vendor pack power leads (vendor lead, gauge "-", about 100 mm): from the pack end face, out through the tray end-wall notch, down to the skin and along it to the XT90
    # XT90 female; they follow the skin (taped), drawn as wires so the exposure count sees them
    leads = []
    for k in (-1, 1):
        dx = k * LEAD_D * 0.53
        xk = PACK_XL + dx
        y1 = LEAD_Y1 + k * LEAD_PITCH / 2
        sk = lambda x_: zu(x_) + LEAD_D / 2 + 0.0024            # on the skin, taped (chord of the convex skin under the arcs: 0.9 mm of lift)
        wp = [(xk, PACK_L / 2 - 0.0001, PACK_ZL), (xk, y1, PACK_ZL), (xk, y1, sk(xk) + 0.002)]
        wp += [(x_, y1, sk(x_)) for x_ in (0.003, 0.015, 0.027, 0.039, 0.051, 0.057) if x_ > PACK_XL + 0.012]      # T-077 p5 3b: the XT pair is 15 mm further forward; AM-071: the 30 mm XT90 pair starts at x 64 (back face of the pack half), last skin waypoint 7 mm before it
        wp += [(_xt0, y1, XT_Z)]
        Pk, rk = _smooth(wp, [0.004, 0.005] + [0.04] * (len(wp) - 3))
        leads.append((Pk, rk))
    ctx.wire('E-HRN-13', leads[1][0], dia=ELEC['E-HRN-13'], strands=[(leads[0][0], LEAD_D), (leads[1][0], LEAD_D)])
    _terms(ctx, 'E-HRN-13')
    # balance lead (5 conductors bundled, 1.2 mm class): end face aft of the strap, over the top edge, inboard along the pack top, JST-XH plug
    bxl = BAL_X
    zt = PACK_Z0 + PACK_H
    wpb = [(bxl, PACK_L / 2 - 0.0001, PACK_ZL), (bxl, PACK_L / 2 + 0.0020, PACK_ZL), (bxl, PACK_L / 2 + 0.0020, zt + 0.0012), (bxl, 0.017, zt + 0.0012)]
    Pb, rb = _smooth(wpb, 0.0015)
    ctx.wire('E-HRN-14', Pb, dia=ELEC['E-HRN-14'], strands=[(Pb, 1.2 * MM)])
    _terms(ctx, 'E-HRN-14')
    # phase leads: smooth, lightly twisted triples (D-199)
    for i, st in enumerate(ST):
        px, py = ESC_PADS[st]
        eid = 'E-HRN-%02d' % (2 + i)
        P, reff = phase_path(st, px, py, z_pad)
        sts = _strands_s(P, PH_D, _tri(PH_D), PH_LAY, 0.7 * i)
        ctx.wire(eid, P, dia=ELEC[eid], strands=sts)
        _terms(ctx, eid)
    # ESC signal lead: 5 x 26 AWG, one conductor per pad at the FC (T-301b)
    _wire_l(ctx, 'E-HRN-06', esc_strands())
    core = ctx.components['WNG-001']
    for i, sg in enumerate((1, -1)):          # +y lead on M6, -y lead on M5 (T-301b)
        yc = sg * SERVO_Y
        # D-198 / T-092: from the pads at the leading-edge side aft over the flight board (+y lead: down beside the aft board edge, along y across the FC annex and the bay, under the cover; -y lead: straight down behind the board), down through a slit in the skin into a
        # groove in the foam core 3 mm under the upper skin (ribbon 3 x 1.2 mm), outboard along y at x 64, then aft along the skin to the servo pocket wall. Only the last 6 mm (pocket wall to the lead boot) is exposed.
        yd, hw = SRV_DROP[sg], SRV_HW[sg]
        zg1 = servo_zc(SRV_XD)
        xs_ = [SRV_XD, 0.083, 0.097, 0.110, 0.1215]
        _wire_l(ctx, 'E-HRN-%02d' % (7 + i), servo_strands(sg))
        # grooves in the core (routed, shop cuts): drop slot, y run, x run following the skin
        ya, yb = sorted((yd - hw, yd + hw))
        core.cut_box((SRV_XD - 0.0035, ya, zg1 - 0.0020), (SRV_XD + 0.0035, yb, 0.0150), name='servo lead drop slot through the skin (D-198, T-092: %s lead at y %.0f mm)' % ('+y' if sg > 0 else '-y', yd * 1e3))
        ya, yb = sorted((yd - sg * hw, sg * (SRV_YG + 0.0030)))
        core.cut_box((SRV_XD - 0.0030, ya, zg1 - 0.0016), (SRV_XD + 0.0030, yb, zg1 + 0.0016), name='servo lead groove along y, 3 mm under the skin (D-198)')
        loop = [(xx, servo_zc(xx) - 0.0016) for xx in [SRV_XD - 0.003, SRV_XD, 0.083, 0.097, 0.110, 0.1215, 0.1250]] + [(xx, servo_zc(xx) + 0.0016) for xx in [0.1250, 0.1215, 0.110, 0.097, 0.083, SRV_XD, SRV_XD - 0.003]]
        ya, yb = sorted((sg * (SRV_YG - 0.0030), sg * (SRV_YG + 0.0030)))
        core.cut_prism('Y', ya, [loop], yb - ya, name='servo lead groove along x, following the skin (D-198)')
        if sg > 0:       # T-092: the -y groove no longer crosses the left centre bulkhead (it starts at y -76, outboard of |y| 60)
            ya, yb = sorted((sg * (CN_Y - 0.0001), sg * (CN_Y + FNB_T + 0.0001)))
            ctx.components['WNG-013-R'].cut_box((SRV_XD - 0.0030, ya, zg1 - 0.0016), (SRV_XD + 0.0030, yb, zg1 + 0.0016), name='servo-lead slot 6 x 3.2 mm in the centre bulkhead (= the groove, T-077 p8)')
    # receiver lead, GPS lead (plug in GPS & I2C1), airspeed lead (plug in I2C2): T-301b, see the *_strands functions
    _wire_l(ctx, 'E-HRN-09', uart_strands())
    _wire_l(ctx, 'E-HRN-10', gps_strands())
    _wire_l(ctx, 'E-HRN-11', i2c_strands())
    hg = 0.0017                                  # groove half width / height round the 2 x 2 bundle (envelope 1.4 mm) + 0.3 mm
    hw = hg + 0.0005                             # T-099 F-2b (D-247): plan-view clearance of the shallow grooves +0.5 mm (the 4 mm bend fillet and the bundle offset put a strand up to 0.34 mm into the foam wall at the corners; GLB gate)
    core = ctx.components['WNG-001']
    core.cut_box((I2C_XD - hw, -UART_Y - hw, I2C_ZD - hw), (I2C_XD + hw, -UART_Y + hw, 0.0150), name='I2C lead drop slot through the skin, inside the cover (D-208, moved by T-022 Q4, T-077 p5; AM-084: hw clearance, the bend fillet put a strand 0.31 mm into the restored core)')
    core.cut_box((I2C_XD - hw, -UART_Y - hw, I2C_ZD - hw), (I2C_X + hg, -UART_Y + hw, I2C_ZD + hw), name='I2C lead groove along x, deep, from the drop to the groove along y (T-077 p5; AM-084: hw clearance at the drop corner)')
    core.cut_box((I2C_X - hg, -0.2300, I2C_ZD - hg), (I2C_X + hg, -UART_Y + hg, I2C_ZD + hg), name='I2C lead groove along y, deep (under the servo-lead groove) (D-208, extended inboard to the drop slot by T-022 Q4)')
    core.cut_box((I2C_X - hw, -UART_Y - 0.0060, I2C_ZD - hg), (I2C_X + hg, -UART_Y + hg, I2C_ZD + hg), name='I2C lead deep corner relief x->y, 6 mm (D-272 GLB gate: the bend fillet put strand 1 0.07 mm into the inside corner)')
    core.cut_prism('X', I2C_X - hg, [[(-0.2300, I2C_ZD - hg), (-0.2300, I2C_ZD + hg), (-0.2800, I2C_ZS + hg), (-0.2800, I2C_ZS - hg)]], 2 * hg,
                   name='I2C lead groove ramp (D-208)')
    core.cut_box((I2C_X - hw, I2C_YF - hw, I2C_ZS - hg), (I2C_X + hw, -0.2800, I2C_ZS + hg), name='I2C lead groove along y, shallow, to the fin-node lane at |y| 335 (T-077 p8)')
    core.cut_box((I2C_XF - hw, I2C_YF - hw, I2C_ZS - hg), (I2C_X + hw, I2C_YF + hw, I2C_ZS + hg), name='I2C lead groove along x at |y| 335 (T-077 p8)')
    core.cut_box((I2C_XF - hw, I2C_YO - hw, I2C_ZS - hg), (I2C_XF + hw, I2C_YF + hw, I2C_ZS + hg), name='I2C lead groove along y at x 64 over the spar, through the fin-node bulkheads, ahead of the rib nose (T-077 p8)')
    core.cut_box((I2C_XF - hw, I2C_YO - hw, I2C_ZS - hg), (I2C_XB + hw, I2C_YO + hw, I2C_ZS + hg), name='I2C lead groove along x at |y| 408.5 (T-077 p8)')
    core.cut_box((I2C_XB - hw, PIT_Y - hw, I2C_ZS - hg), (I2C_XB + hw, I2C_YO + hw, I2C_ZS + hg), name='I2C lead groove along y behind the board pocket (T-077 p8)')
    core.cut_box((AS_B[1][0], PIT_Y - hw, AS_ZB + T_PCB), (I2C_XB + hw, PIT_Y + hw, I2C_ZS + hg), name='I2C lead groove into the board pocket (D-208)')
    # T-077 p8 (D-226): holes for the lead in the left fin-node bulkheads (3 mm round the 2 x 2 bundle, envelope r 1.21 mm), the left centre bulkhead and the left flange of the centre node
    ctx.components['FIN-005-L'].cut_cylinder('Y', (I2C_XF, -(RIB_Y + RIB_OD / 2 + FNB_GAP + FNB_T + 0.001), I2C_ZS), 2 * (RIB_OD / 2 + FNB_GAP + FNB_T + 0.001), 0.0015, name='I2C lead hole 3 mm (T-077 p8)')
    for pid_ in ('WNG-013-L', 'CGE-006'):
        ctx.components[pid_].cut_cylinder('Y', (I2C_X, -(CN_Y + FNB_T + 0.001), I2C_ZD), FNB_T + 0.002 + 0.0015, CN_I2C_D / 2, name='I2C lead hole 4 mm at |y| 60 (T-077 p8)')


def build_assembly(ctx):
    """Joints and contacts for every mechanical edge, after all parts exist (wires are registered by the harness)."""
    hw = ctx.part('HRD-001', proxy=True)
    core_ = ctx.components['WNG-001']        # T-077 p3: the skin and the cove strip carry every explicit cut of the core (slots, pockets, windows, wire slits cut by the later modules); seats are realised later
    for pid_ in ('WNG-011', 'WNG-012', 'WNG-014-R', 'WNG-014-L'):     # T-077 p8: the skin plies 2-3 carry the same openings
        sk_ = ctx.components[pid_]
        sk_.cuts = list(core_.cuts)
        # T-099 F-2: the mesh backend keeps its own cut list (Component.cut calls backend.cut); copying the list above bypassed it, so
        # the exported GLB's skin plies had none of these openings while the CAD gates honoured them. Mirror the copy into the backend.
        bcuts_ = getattr(ctx.backend, 'cuts', None)
        if isinstance(bcuts_, dict):
            bcuts_.pop(pid_, None)
            for s_, m_, _n, _shop in sk_.cuts:
                ctx.backend.cut(sk_, s_, m_)
    hw.cylinder('X', (HRD_X - 0.001, 0.0, 0.0), 0.002, 0.001, name='hardware lump')
    comps = ctx.components
    for e in EDGES:
        via = e['via']
        if e['owner'] == 'harness' and e['id'] in ELEC:
            continue
        a, b = comps.get(e['part_a']), comps.get(e['part_b'])
        if a is None or b is None:
            continue
        ba, bb = a.bbox(), b.bbox()
        lo = [max(ba[0][i], bb[0][i]) for i in range(3)]
        hi = [min(ba[1][i], bb[1][i]) for i in range(3)]
        at = tuple((lo[i] + hi[i]) / 2 if lo[i] <= hi[i] else (min(ba[1][i], bb[1][i]) + max(ba[0][i], bb[0][i])) / 2
                   for i in range(3))
        if via == 'CT-TAPE-HINGE':
            sgn = 1 if e['part_a'].endswith('R') else -1
            ctx.revolute(e['id'], e['part_a'], e['part_b'], (XH, sgn * (ELEV_Y0 + ELEV_Y1) / 2, zu(XH)), 'Y',
                         limits=(-ELEV_POSE, ELEV_POSE))
        elif via == 'CT-CLEVIS':
            ctx.revolute(e['id'], e['part_a'], e['part_b'], at, e['motion']['axis'])
        elif via in ('CT-A-M25-SHCS-MOTOR', 'CT-A-M3-CSK-MOTOR', 'CT-A-M3-BOLT-MOUNT', 'CT-A-PROP-NUT', 'CT-A-PROP-ADAPTER', 'CT-SERVO-SPLINE') or e.get('hardware'):
            ctx.rigid(e['id'], e['part_a'], e['part_b'], at)
        else:
            ctx.contact(e['id'], via)


# D-208: pitot line lengths and masses from the CAD route (silicone rubber 1.15 g/cm3 EST; 2 / 4 mm V RMRC)
PITOT_LINE_M = {}
for _k in ('T', 'S'):
    _P, _r = _smooth(pitot_paths()[_k], 0.004)
    PITOT_LINE_M[_k] = sum(math.dist(_P[i], _P[i + 1]) for i in range(len(_P) - 1))
    PARTS['AVN-009-' + _k]['mass_g'] = round(math.pi / 4 * (PT_D ** 2 - 0.002 ** 2) * PITOT_LINE_M[_k] * 1.15e6, 1)
    PARTS['AVN-009-' + _k]['name'] += ', %.0f mm (CAD route)' % (PITOT_LINE_M[_k] * 1e3)
