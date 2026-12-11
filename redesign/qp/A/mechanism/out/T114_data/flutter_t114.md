Hinge inertia per elevon: CAD 1.255e-05 kg m2 (cad_mass.json: elevon 8.378e-06 + balance 4.169e-06); section-model inputs here me 12.4 g plate c^2/3 + (lead+tabs) x 20 mm^2 = 1.971e-05
Elevon CG aft of the hinge: unbalanced 21.44 mm, balanced -3.60 mm (negative = ahead of the hinge, i.e. overbalanced; D-195 with 15.6 g: -7.63 mm)

| case | corner | wing f_h / f_a (Hz) | no instability <= 28.8 m/s at any K (0.01-20 N m/rad) | unstable K band | worst damping ratio needed | lowest onset over the grid (m/s) |
|---|---|---|---|---|---|---|
| A no damper, lead 10.0 g, elevon 12.4 g | kd | 10.6 / 41.3 | FAIL (379 of 600 K points) | 0.01-1.21 | 3.5e-02 at K 0.57 | 2.0 at K 0.04 |
| A no damper, lead 10.0 g, elevon 12.4 g | nom | 12.3 / 45.3 | FAIL (340 of 600 K points) | 0.01-1.45 | 2.6e-02 at K 0.77 | 2.0 at K 0.05 |
| A no damper, lead 10.0 g, elevon 12.4 g | hi | 14.2 / 51.7 | FAIL (298 of 600 K points) | 0.01-1.89 | 1.8e-02 at K 1.11 | 2.0 at K 0.07 |
| B damper hot 50 C (EST x0.6), lead 10.0 g | kd | 10.6 / 41.3 | FAIL (88 of 600 K points) | 0.24-0.74 | 5.3e-03 at K 0.49 | 27.0 at K 0.42 |
| B damper hot 50 C (EST x0.6), lead 10.0 g | nom | 12.3 / 45.3 | FAIL (22 of 600 K points) | 0.57-0.74 | 4.6e-04 at K 0.66 | 28.5 at K 0.57 |
| B damper hot 50 C (EST x0.6), lead 10.0 g | hi | 14.2 / 51.7 | **PASS** | - | <= 0 | 31.0 at K 0.83 |
| C damper nominal 25 C, lead 10.0 g | kd | 10.6 / 41.3 | **PASS** | - | <= 0 | 32.0 at K 0.32 |
| C damper nominal 25 C, lead 10.0 g | nom | 12.3 / 45.3 | **PASS** | - | <= 0 | 34.0 at K 0.42 |
| C damper nominal 25 C, lead 10.0 g | hi | 14.2 / 51.7 | **PASS** | - | <= 0 | 37.0 at K 0.63 |
| D damper cold 0 C (EST x2), lead 10.0 g | kd | 10.6 / 41.3 | **PASS** | - | <= 0 | 39.5 at K 0.08 |
| D damper cold 0 C (EST x2), lead 10.0 g | nom | 12.3 / 45.3 | **PASS** | - | <= 0 | 42.5 at K 0.04 |
| D damper cold 0 C (EST x2), lead 10.0 g | hi | 14.2 / 51.7 | **PASS** | - | <= 0 | 47.0 at K 0.09 |
| E damper half-hot (leak / half fill), lead 10.0 g | kd | 10.6 / 41.3 | FAIL (197 of 600 K points) | 0.08-0.99 | 1.9e-02 at K 0.53 | 21.5 at K 0.54 |
| E damper half-hot (leak / half fill), lead 10.0 g | nom | 12.3 / 45.3 | FAIL (124 of 600 K points) | 0.24-1.17 | 1.3e-02 at K 0.71 | 22.5 at K 0.77 |
| E damper half-hot (leak / half fill), lead 10.0 g | hi | 14.2 / 51.7 | FAIL (76 of 600 K points) | 0.57-1.46 | 6.1e-03 at K 1.03 | 24.5 at K 1.08 |

Pass limit: no instability at V <= 28.8 m/s = 1.2 x VD (VD 24 m/s) for any hinge stiffness K; the grid onset speed is reported for margin (x VD = onset / 24).