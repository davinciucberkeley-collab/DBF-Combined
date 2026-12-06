"""T-145 (D-280) COPY of T143_data/aero_t143.py with the centre strip WNG-016 (full chord |y| <= 0.0395, elevons 0.04-0.35, so full chord from 0 to ELEV_Y1), spanwise resolution 8/16/24 and the D-265 NP formula; writes aero_t145.json. Earlier header: T-143c (D-278) COPY of AM084_data/aero_am084.py: adds the drawn planform at 0.95 m (full chord 0.245 where the wing has a trailing edge, hinge chord 0.18375 elsewhere) and the old rectangle for comparison; writes aero_t145.json. Original header: AM-084: independent check of the neutral point and CLmax of concept A (DBF-Combined values: NP 38.2 mm from the
SIZING-A rule in aero_s5010.py; CLmax 0.75 EST). Tools: AeroSandbox 4.2.10 vortex-lattice method (wing planform) and
NeuralFoil (S5010 section, viscous, from subsystems/wing/s5010.dat). Run: python mechanism/out/AM084_data/aero_am084.py
(needs aerosandbox + neuralfoil, not -I: they live in the user site). Prints; writes aero_t145.json next to this file."""
import json, math, os
import numpy as np
import aerosandbox as asb
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
import sys; sys.path.insert(0, A)
import planform_a as PF
C, B, S = PF.C, PF.B, PF.S                  # D-278: from the CAD (was 0.245, 0.90, 0.22); S = drawn planform
CG = 0.02416                                      # flying CG (D-255 pack aft, AM-077)
M = round(json.load(open(os.path.join(A, 'sitl', 'cad_mass.json')))['mass_basic_kg'] * 1.1174 + 0.032 * 1.47, 3); RHO = 1.20; NU = 1.5e-5                 # mass EST (D-262); air as in a_aero / CL-A-STALL-PRED
pts = np.array([list(map(float, l.split())) for l in open(os.path.join(A, '..', '..', 'subsystems', 'wing', 's5010.dat')).read().splitlines()[1:] if l.strip()])
af = asb.Airfoil(name='S5010', coordinates=pts)
out = {}
# ---- section (NeuralFoil), Re at 14 and 18 m/s
for V in (14.0, 18.0):
    Re = V * C / NU; al = np.linspace(-4, 18, 89)
    for dfl in (0.0, -5.0, -10.0):                # elevon trailing edge up (negative), hinge 0.75 c (EL_CF 0.25 in a_aero)
        a2 = af.add_control_surface(deflection=dfl, hinge_point_x=0.75) if dfl else af
        r = a2.get_aero_from_neuralfoil(alpha=al, Re=Re, mach=V / 340.0, model_size='large')
        cl = np.array(r['CL']); cm = np.array(r['CM']); k = int(np.argmax(cl))
        out['section V%d d%+d' % (V, dfl)] = dict(Re=round(Re), clmax=round(float(cl[k]), 3), alpha_stall=round(float(al[k]), 2), cm_at_cl0=round(float(np.interp(0, cl[:k], cm[:k])), 4),
                                                cla_per_rad=round(float(np.polyfit(np.radians(al[(al >= 0) & (al <= 4)]), cl[(al >= 0) & (al <= 4)], 1)[0]), 3))
# ---- 3-D wing (VLM), reference at the CG. Two models: 'rect' = the old B x C rectangle (reproduces the AM-084 number at 0.90 m, S ref 0.22),
#      'drawn' = the CAD planform (chord 0.245 on elevon |y| 0.04-0.35 and strips |y| 0.401-B/2, hinge chord 0.18375 elsewhere; 1 mm chord steps)
def run_vlm(xsecs, s_ref, b_ref, tag, spanres=16, chordres=10):  # spanres is per wing section pair in AeroSandbox
    wing = asb.Wing(name='wing', symmetric=True, xsecs=[asb.WingXSec(xyz_le=[x, y, 0], chord=c, airfoil=af) for (x, y, c) in xsecs])
    plane = asb.Airplane(name='A', xyz_ref=[CG, 0, 0], wings=[wing], s_ref=s_ref, c_ref=C, b_ref=b_ref)
    res = {}
    for a in (2.0, 4.0):
        r = asb.VortexLatticeMethod(airplane=plane, op_point=asb.OperatingPoint(velocity=18, alpha=a), spanwise_resolution=spanres, chordwise_resolution=chordres).run()
        res[a] = (float(r['CL']), float(r['Cm']))
    cla = (res[4.0][0] - res[2.0][0]) / math.radians(2); cma = (res[4.0][1] - res[2.0][1]) / math.radians(2)
    return cla, CG - cma / cla * C
XH = 0.75 * C
STEP = 0.012          # m: chord step transitions are tapered over 12 mm (1 mm steps make the VLM panels singular; checked at steps 6 and 12 mm, resolution 4-16)
rect = [(0, 0, C), (0, 0.90 / 2, C)]
_cd = PF.__dict__['_c']
def drawn(b, strips=True, centre=True):
    # centre strip WNG-016 |y|<=STRIPC_Y1 (0.0395) is full chord; elevon gap 0.5 mm is ignored (chord stays C); elevons ELEV_Y0..ELEV_Y1 full chord
    y1, ys = _cd.ELEV_Y1, _cd.STRIP_Y0
    if centre: xs = [(0, 0, C), (0, y1, C), (0, y1 + STEP, XH)]
    else: xs = [(0, 0, XH), (0, _cd.ELEV_Y0 - STEP, XH), (0, _cd.ELEV_Y0, C), (0, y1, C), (0, y1 + STEP, XH)]
    return xs + ([(0, ys - STEP, XH), (0, ys, C), (0, b / 2, C)] if strips else [(0, b / 2, XH)])
cases = [('rect_0.90_S0.22', rect, 0.22, 0.90), ('rect_%.2f_S_BxC' % B, [(0, 0, C), (0, B / 2, C)], B * C, B),
         ('drawn_0.90_nostrip_S%.4f' % _cd.wing_area_drawn(False, 0.90), drawn(0.90, False, False), _cd.wing_area_drawn(False, 0.90), 0.90),
         ('drawn_0.95_nocentre_S%.4f' % (S - 2 * _cd.STRIPC_Y1 * (C - XH)), drawn(B, True, False), S - 2 * _cd.STRIPC_Y1 * (C - XH), B),
         ('drawn_%.2f_S%.4f' % (B, S), drawn(B), S, B)]
res = {}
a_p = 4 * 0.6 * math.pi * (9 * 0.0254 / 2) ** 2     # prop normal-force term as aero_s5010.py (SIZING-A rule)
out['vlm'] = {}
for tag, xs, sref, bref in cases:
    cla, np_wing = run_vlm(xs, sref, bref, tag)
    cla2, np2 = run_vlm(xs, sref, bref, tag, 8, 10)           # resolution check (coarser)
    sweep = {}
    for sr in (6, 8, 10, 12, 14, 16, 18, 20, 22, 24):
        try:
            c_, n_ = run_vlm(xs, sref, bref, tag, sr, 10); sweep[sr] = (round(c_, 3), round(n_ * 1e3, 1))
        except Exception as e: sweep[sr] = 'ERR'
    cla3, np3 = run_vlm(xs, sref, bref, tag, 24, 10)
    d = dict(res_sweep={str(k): v for k, v in sweep.items()}, CLa_res24=round(cla3, 3), NP_wing_res24_mm=round(np3 * 1e3, 1), S_ref=round(sref, 5), CLa_per_rad=round(cla, 3), NP_wing_mm=round(np_wing * 1e3, 1), CLa_res8=round(cla2, 3), NP_wing_res8_mm=round(np2 * 1e3, 1), CLa_x_S=round(cla * sref, 4))
    a_w = cla * sref
    for xp in (-0.085, -0.110):
        npv = (a_w * np_wing + a_p * xp) / (a_w + a_p) - 0.0033
        d['NP_with_props_xp%d_mm' % round(-xp * 1e3)] = round(npv * 1e3, 1)
    out['vlm'][tag] = d
# ---- D-265 method (SCOUT-PROP-NORMAL-FORCE-2.md): NP = (a_w (AC - 3.3 mm) - 4 a_p 121) / (a_w + 4 a_p), a_w = CLa x S_ref, a_p = 0.0027 (Ribner low) .. 0.0084 (Ribner high x 1.4 + T/q) m2 per prop, prop plane 121 mm ahead of the LE
out['np_d265_method'] = {}
for tag, v in out['vlm'].items():
    aw = v['CLa_per_rad'] * v['S_ref']; ac = v['NP_wing_mm'] - 3.3
    out['np_d265_method'][tag] = {'a_p_%.4f' % ap: round((aw * ac - 4 * ap * 121) / (aw + 4 * ap), 1) for ap in (0.0027, 0.0084)}
# ---- 3-D CLmax and stall speed: rectangular unswept wing CLmax ~ 0.9 x section clmax (Raymer 12.4 rule, low sweep), trimmed with the
#      elevon deflection the section data shows (TE up loses lift); Vs = sqrt(2 W / (rho S CLmax))
W = M * 9.807
for key in [k for k in out if k.startswith('section V14')]:
    CLm = 0.9 * out[key]['clmax']; Vs = math.sqrt(2 * W / (RHO * S * CLm))
    out[key].update(CLmax_3d=round(CLm, 3), Vs_mps=round(Vs, 2), V13_mps=round(1.3 * Vs, 2))
json.dump(out, open(os.path.join(HERE, 'aero_t145.json'), 'w'), indent=1)
for k, v in out.items(): print(k, v)
