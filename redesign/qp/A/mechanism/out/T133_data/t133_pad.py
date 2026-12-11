"""T-133: pad section for a scaled mount frequency (t115_inc12.model_inc, fin13 layout: pads (27/107, -35/-115) mm, FC CG (47, -75), phi 35.26 deg, 6.35 mm thick).
Sorbothane 30 at E30 / G30 of t115_mount12 (EST); 'alt' = a lower-loss elastomer with modulus E_alt (EST, argument in MPa)."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T115_data')))
import t115_mount12 as M12, t115_inc12 as I
fc = (0.047, -0.075); pads = [(0.027, -0.035), (0.107, -0.035), (0.027, -0.115), (0.107, -0.115)]
for lab, E in (('sorbothane30', M12.E30),) + tuple(('alt E %.2f MPa' % float(a), float(a)*1e6) for a in sys.argv[1:]):
    M12.E30 = E; M12.G30 = E/3.0; I.pad_k = M12.pad_k
    for s in (2.0e-3, 2.5e-3, 2.8e-3, 3.0e-3, 3.2e-3, 3.4e-3, 3.6e-3, 4.0e-3):
        o = I.model_inc(pads, fc, phi_deg=35.26, pad_s=s); pa = I.per_axis_inc(o)
        print(lab, 'pad %.1f mm' % (s*1e3), 'trans x/y/z', [round(pa[k], 1) for k in ('x', 'y', 'z')], 'rot rx/ry/rz', [round(pa[k]) for k in ('rx', 'ry', 'rz')], 'carrier modes', [round(x) for x in o['f_modes'][6:9]])
