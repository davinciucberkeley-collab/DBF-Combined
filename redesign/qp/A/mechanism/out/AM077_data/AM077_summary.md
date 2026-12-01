# AM-077 simulation round on the D-262 aircraft (2026-11-30)

Approved by Dillon (AM-077: "Rerun all the simulations and build films"). Inputs changed since the D-255 / D-258 / D-260 runs: predicted mass 1.881 -> 1.918 kg EST (CL-A-MASS-PRED), CAD CG 22.05 -> 22.73 mm, flying CG (pack at the aft end of its slot, D-255) 23.49 -> 24.16 mm (22.73 + 273.4 g x 10 mm / 1,918 g), NP 40.7 -> 38.2 mm (`sitl/a_aero.py` NP_X), motor resistance 0.089 -> 0.106 ohm incl. phase leads (`prop_a.py`), A.param of D-262 (Q_M_SPIN_MAX 0.94, AIRSPEED_STALL 14.0, Q_ASSIST_SPEED 16, AIRSPEED_MIN 17). Cases and setups unchanged; Lua cases dropped (D-256).

Scripts: `run_am077.sh` (SITL: 4 forward-flight runs, 8 hover-wind runs, then `sitl/latdir_a.py`; latdir re-run with the system Python because the SITL venv has no numpy), `land_am077.py` (C5 landing, 80 runs). Run outputs: `redesign/qp/A/sitl/runs/AM077*`.

| Check | Limit | D-255 / D-258 / D-260 (1.881 kg) | AM-077 (1.918 kg) | Verdict |
|---|---|---|---|---|
| Elevon pitch use, worst C3 transition case (CL-A-PITCH-USE) | <= 0.60 | 0.59 (T074; Z5 0.53) | **0.43** (T074; Z5 0.41) | PASS, margin up from 0.01 to 0.17 |
| Cruise gust + roll reversal (RQ4): elevon peak / saturation | < 20 deg, 0 s | 16.7 deg, 0 s | 16.3 deg, 0 s; roll peak 41.1 deg | PASS |
| Transition window case (RQ5): pitch use / saturation | info | 0.62 / 0 s | 0.50 / 0 s | info |
| Transition: time to 1.3 Vs, altitude peak | <= 15 s; < 110 m | 8.5-9.4 s; 85-90 m | 9.0-9.5 s; 87-89 m | PASS |
| Hover wind, 7 cases 4 m/s + 1 m/s turbulence (CL-A-WIND-85 / CAP) | 0 s >= 0.85; 0 s at cap | 0 s; 0 s; peak 0.761 | 0 s; 0 s; **peak 0.783** | PASS |
| Belly-on hover 5 m/s, lean (CL-A-WIND-LEAN) | <= 40 deg | 28.3 deg | 28.3 deg | PASS |
| Directional stability Cn_beta (CL-A-CNBETA) | >= 0.03 /rad | 0.209 | 0.208 | PASS |
| Spiral mode (bare airframe) | flown in roll-stabilised modes only (D-260) | doubles in 2.8 s | doubles in 2.77 s | as D-260 |
| C5 landing, worst stroke at pad zeta 0.05 (CL-A-LANDING-STROKE) | <= 20 mm | 17.2 mm | **17.53 mm** (17.44 at the flying CG) | PASS |
| C5 landing, worst stroke at pad zeta 0.02 | <= 20 mm | — | **19.91 mm** | PASS, 0.09 mm margin: TP-3 must hold zeta near 0.05 |
| C5 landing, peak n / end tilt / rib RF, all 8 corners | <= 12 g; <= 3 deg; >= 1 | — | 9.0-10.9 g; 2.15-2.64 deg; 3.05-3.36 | PASS |

Notes:
- Each SITL case is one sample (repeat scatter 0.01-0.03 on pitch use, D-255).
- The landing model scales the T097 part table to 1.918 kg (EST); the D-262 harness mass is not redistributed part by part.
- Not re-run: flutter (structural, mass change +2 %: the D-205 margins at 37.5-49 m/s against VD 24 m/s are not near a limit), the T-089 cage gain margins (inertia change below 1 %).
