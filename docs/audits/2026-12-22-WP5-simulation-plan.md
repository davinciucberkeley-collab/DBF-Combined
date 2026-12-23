# Simulation round after the audit fixes (WP-5): plan only, nothing run

- Task T-310, 2026-12-22. Source: `docs/audits/2026-12-22-preorder-audit.md` WP-5 and D9; values from the double-check reports V1, V2 and V4.
- Status: **not started. It needs Dillon's yes (D9)**, and D1 (cruise drag) and D8 (transition height, leg length) should be settled first, or the round runs twice.
- `A/` means `redesign/qp/A/`. No simulator file has been changed: the stored results still belong to the files on disk.

## 1. Changes to the simulated aircraft, in one edit

| File | Change | Finding |
|---|---|---|
| `A/sitl/a_aero.py:41-49` | Elevon: count the flap chord once, not twice. Roll arm 0.148 m (not 0.195). Expected: pitch about 2.0 times and roll about 3.0 times today's effect | E1-3 (V1) |
| `A/sitl/a_aero.py`, `CM0` | +0.008 to -0.007, in the same edit. Alone it moves the trim angle to 10.3 deg | E1-4 (V1) |
| `A/sitl/a_aero.py`, `CD0` | The drag build-up chosen under D1. Same number in `A/proofs/gen_params_a.py` in the same edit | E1-1, D1 |
| `A/sitl/a_aero.py:137`, `A/sitl/a_plant.py` | Motor resistance 0.089 against 0.106 in `A/prop_a.py:11`, default motor and other constants: read from `A/params-A.json` | E1-12 |
| Inertia in the plant | At the flying pack position and the predicted mass (today 2 to 4 % high in pitch) | S1-5 (V4) |
| `A/sitl/run_fwd.py:97-100` | The entry window still uses the old 0.90 spin cap. Use the scheduled cap | V4-M1 |
| `A/A.param` pitch rate gains | x 0.95 (P 0.12, D 0.0012 today). Lowest pitch gain margin is 2.014 against 2.0 on the 8 worst tasks with the aft pack and the grown mass | S1-5 (V4) |
| `A/mechanism/` landing script | Side speed 0.65 m/s added (0.63 m/s was seen at touchdown) | S1-6 |
| Fence, throttle failsafe, battery monitor | On in every run, as in flight (`A/A.param`) | E4-9 |

## 2. Runs, once, in this order

| Run | Pass line | Why |
|---|---|---|
| Gain margin, full 432-case grid, with the lower pitch gains | 2.0 or more on every axis | S1-5 |
| Transition from the D8 height at entry thrust 1.36, 1.40 and 1.47 W, fence on, script on | peak 100 m or less, no fence event, pitch use 0.60 or less | S1-1, V4-M1, V4-M2 |
| Back-transition, same settings | same (it peaked at 104.4 m from 50 m) | S1-1 |
| Roll change of 60 deg, at normal and +25 % elevon effect | 1.7 s or less | E1-3 |
| Eight hover wind cases | lean 40 deg or less; output below 0.85 | corrected inertia |
| Failsafes: low battery, radio loss and fence breach together; low battery from the D8 leg with 4 m/s wind from four directions | inside 240 m, lands without stall | E4-9, S1-9 |
| Landing, 80 cases plus side speed 0.65 m/s | stroke 22 mm or less (20.95 mm in the audit's own run) | S1-6 |
| Hub FE with the corrected motor cant | existing hub limits | H1-1 (V1) |

## 3. Not needed

- Arm FE: see the review of T-301 for the mirror question (upper right and lower left arms).
- New vibration sweep of the whole aircraft: only if the tray change (WP-2, open) moves mass.

## 4. After the round

Put the results in `A/proofs/gen_params_a.py`, run `run_all.py`, then `python -I tools/refresh.py`. Then `THR_MAX`: highest value with level speed 19.2 m/s or less (E1-7). A fresh reviewer checks the round.
