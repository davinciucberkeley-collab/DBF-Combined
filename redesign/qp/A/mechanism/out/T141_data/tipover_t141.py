"""T-141 (D-277): static tip-over with the 33 mm foot pad, T-084 method (landing_a.static formula), no simulation.
usage (repo root): python -I redesign/qp/A/mechanism/out/T141_data/tipover_t141.py > redesign/qp/A/mechanism/out/T141_data/tipover_t141.txt
tip = atan((z_pivot - cg_z) / (x_ground - cg_x)); pivot = outer pad edge (z = FIN_H + 3 mm) on the CG side (edge toward CG, A-P9 / D-215 definition) or pad centre (z = FIN_H - 3 mm, information bound)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
cm = json.load(open(os.path.join(HERE, "..", "..", "..", "sitl", "cad_mass.json")))
FIN_H = cm["fin_h_m"]; ZE, ZC = FIN_H + 0.003, FIN_H - 0.003
t = lambda xg, cx, cz, z: math.degrees(math.atan2(z - cz, xg - cx))
print("# tip-over, narrow axis, FIN_H %.4f m, pad edge z %.4f, centre z %.4f; x_ground 0.3375 (30 mm pad) vs 0.3405 (33 mm pad, D-277)" % (FIN_H, ZE, ZC))
print("# basis A = T-084: CG x 20.96 mm (drawn forward trim end), CG z 6.48 mm (reproduces the T-084 31.00 deg with the 30 mm pad)")
print("# basis B = current sitl/cad_mass.json: CG z %.2f mm" % (cm["cg_z_m"] * 1e3))
print("| basis | CG x mm | CG z mm | edge toward CG, 30 mm | edge toward CG, 33 mm | centre toward CG, 30 mm | centre toward CG, 33 mm |\n|---|---|---|---|---|---|---|")
for name, cx, cz in (("A T-084 fwd trim", 0.02096, 0.00648), ("B fwd trim", 0.02096, cm["cg_z_m"]), ("B flying CG", 0.02687, cm["cg_z_m"]), ("B forward stop 22.32", 0.02232, cm["cg_z_m"])):
    print("| %s | %.2f | %.2f | %.3f | **%.3f** | %.3f | %.3f |" % (name, cx * 1e3, cz * 1e3, t(.3375, cx, cz, ZE), t(.3405, cx, cz, ZE), t(.3375, cx, cz, ZC), t(.3405, cx, cz, ZC)))
print("# stored claim value (CL-A-TIPOVER) = basis A, edge toward CG, 33 mm pad = %.2f deg; pad-centre bound at the forward-trim CG (information, not a flight configuration) basis B = %.2f deg" % (t(.3405, .02096, .00648, ZE), t(.3405, .02096, cm["cg_z_m"], ZC)))
