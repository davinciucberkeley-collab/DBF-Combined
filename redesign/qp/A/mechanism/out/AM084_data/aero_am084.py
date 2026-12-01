"""AM-084: independent check of the neutral point and CLmax of concept A (DBF-Combined values: NP 38.2 mm from the
SIZING-A rule in aero_s5010.py; CLmax 0.75 EST). Tools: AeroSandbox 4.2.10 vortex-lattice method (wing planform) and
NeuralFoil (S5010 section, viscous, from subsystems/wing/s5010.dat). Run: python mechanism/out/AM084_data/aero_am084.py
(needs aerosandbox + neuralfoil, not -I: they live in the user site). Prints; writes aero_am084.json next to this file."""
import json, math, os
import numpy as np
import aerosandbox as asb
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
C, B, S = 0.245, 0.90, 0.22                       # a_aero.py S_W, B_W, C_W (S drawn 0.2205)
CG = 0.02416                                      # flying CG (D-255 pack aft, AM-077)
M = 1.918; RHO = 1.20; NU = 1.5e-5                 # mass EST (D-262); air as in a_aero / CL-A-STALL-PRED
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
# ---- 3-D wing (VLM), reference at the CG
wing = asb.Wing(name='wing', symmetric=True, xsecs=[asb.WingXSec(xyz_le=[0, 0, 0], chord=C, airfoil=af), asb.WingXSec(xyz_le=[0, B / 2, 0], chord=C, airfoil=af)])
plane = asb.Airplane(name='A', xyz_ref=[CG, 0, 0], wings=[wing], s_ref=S, c_ref=C, b_ref=B)
res = {}
for a in (2.0, 4.0):
    r = asb.VortexLatticeMethod(airplane=plane, op_point=asb.OperatingPoint(velocity=18, alpha=a), spanwise_resolution=16, chordwise_resolution=10).run()
    res[a] = (float(r['CL']), float(r['Cm']))
cla = (res[4.0][0] - res[2.0][0]) / math.radians(2); cma = (res[4.0][1] - res[2.0][1]) / math.radians(2)
np_wing = CG - cma / cla * C
a_w = cla * S; a_p = 4 * 0.6 * math.pi * (9 * 0.0254 / 2) ** 2     # prop normal-force term as aero_s5010.py (SIZING-A rule)
out['vlm'] = dict(CLa_per_rad=round(cla, 3), NP_wing_mm=round(np_wing * 1e3, 1))
for xp in (-0.085, -0.110):
    npv = (a_w * np_wing + a_p * xp) / (a_w + a_p) - 0.0033
    out['vlm']['NP_with_props_xp%d_mm' % round(-xp * 1e3)] = round(npv * 1e3, 1)
    out['vlm']['SM_flying_xp%d_pct' % round(-xp * 1e3)] = round((npv - CG) / C * 100, 2)
# ---- 3-D CLmax and stall speed: rectangular unswept wing CLmax ~ 0.9 x section clmax (Raymer 12.4 rule, low sweep), trimmed with the
#      elevon deflection the section data shows (TE up loses lift); Vs = sqrt(2 W / (rho S CLmax))
W = M * 9.807
for key in [k for k in out if k.startswith('section V14')]:
    CLm = 0.9 * out[key]['clmax']; Vs = math.sqrt(2 * W / (RHO * S * CLm))
    out[key].update(CLmax_3d=round(CLm, 3), Vs_mps=round(Vs, 2), V13_mps=round(1.3 * Vs, 2))
json.dump(out, open(os.path.join(HERE, 'aero_am084.json'), 'w'), indent=1)
for k, v in out.items(): print(k, v)
