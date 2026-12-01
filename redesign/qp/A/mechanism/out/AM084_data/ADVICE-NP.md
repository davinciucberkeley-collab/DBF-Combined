# AM-084: which neutral point to use, and where the pack should sit (advisor, 2026-12-01; saved by the conductor)

Advisor recommendation (one option): take the NP from the drawn prop position, not SIZING-A's -85 mm; move the flying pack forward so
SM >= 5 % again; run one SITL round of the four forward-flight cases (T074, Z5, RQ4, RQ5); re-derive cg_hi / cg_hard_aft; first flight
(TP-11) at the forward CG, move aft only on measured NP (M5 / M6).

Reasons (advisor): SM and elevon pitch use both depend mainly on the CG-to-NP distance; the AM-077 drop of pitch use (0.59 -> 0.43) came
mostly from the NP moving forward (40.7 -> 38.2), not from the 0.67 mm CG move (inference: mass and parameters also changed); the SITL plant
at NP 38.2 is more stable than the aircraft if the NP is really further forward.

Not recommended: (a) keep the pack aft and carry SM as a flight item (keeps a known-stale input); (b) pack mid-slot (SM about 5.0 % at
NP 34.9, misses the corrected hard aft limit). Evidence that would change it: pitch use > 0.60 in the new round; a cited prop normal-force
method giving NP >= 37 mm; a measured NP.

Conductor check of the numbers (aero_am084.json, same prop rule a_p = 4 x 0.6 x pi R^2):
| prop plane | NP | hard aft (NP - 0.05 c) | SM, pack at the forward stop (6 mm fwd, CG 21.87 mm at 1,918 g) |
|---|---|---|---|
| -110 mm (motors -99 / props -121 mid) | 34.9 mm | 22.67 mm | 5.32 % |
| -121 mm (prop disk, where the normal force acts) | 33.7 mm | 21.45 mm | 4.83 % |

So with the force at the prop disk even the forward stop misses 5 % by about 0.4 mm of CG: the size of the prop normal-force term decides.
Next: scout the prop normal-force derivative (cited), then decide (D-265).
