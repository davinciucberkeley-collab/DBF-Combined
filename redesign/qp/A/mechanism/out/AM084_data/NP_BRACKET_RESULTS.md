# AM-084 NP bracket, SITL (2026-12-01)

1.918 kg EST, flying CG 24.16 mm (pack at the aft slot stop, D-255), A.param of D-262, AM-077 setups; only the neutral point changed (env A_NP_X in sitl/a_aero.py). One run per case (repeat scatter 0.01-0.03 on pitch use, D-255). Scripts: run_np_bracket.sh, run_np_bracket_rq.sh; logs sitl_np_bracket*.log; runs sitl/runs/AM084NP*.

| NP (mm) | Source | SM at 24.16 | T074 pitch use (<= 0.60) | Z5 | RQ4 cruise gust + roll reversal: elevon peak / time at the 20 deg stop | RQ5 transition window: pitch use / elevon peak |
|---|---|---|---|---|---|---|
| 33.7 | old uncited prop rule, props at -121 mm | 3.9 % | 0.33 (elevon 5.0 deg) | - | - | - |
| 38.2 | current model (AM-077) | 5.8 % | 0.43 | 0.41 | 16.3 deg / 0 s | 0.50 / 12.1 deg |
| 46.2 | Ribner NACA Rep 819, worst cited case | 9.0 % | **0.67** (10.2 deg) | - | **20.0 deg / 0.2 s** | 0.78 / 16.1 deg |
| 51.1 | Ribner, low case | 11.0 % | **0.86** (13.0 deg) | **0.82** | **20.0 deg / 0.9 s** | 0.87 / 19.0 deg |

Reading: the pass window is NP - CG of about 12.25 (SM 5 %) to 19.7 mm (pitch use 0.60). At NP 46-51 the cruise gust case touches the elevon stops (roll recovers, peak about 41 deg) and transition pitch use fails. Decision: CHANGE-LOG D-265.

## With the aft pack travel of D-265 (CG 26.72 mm, pack 28 mm aft; run_np_aft.sh, sitl_np_aft.log)

| NP (mm) | SM at 26.72 | T074 pitch use | Z5 | RQ4 elevon peak / time at stop |
|---|---|---|---|---|
| 47.0 | 8.3 % | 0.62 | 0.58 | 19.8 deg / 0.1 s |
| 51.1 | 10.0 % | 0.79 | - | - |

## Aft ballast check (T-109 lever 1; run_np_ballast.sh, sitl_np_ballast.log)

| case | mass | CG | NP | pitch use | elevon peak / time at stop |
|---|---|---|---|---|---|
| T074 | 1.926 kg (+8 g at the fin aft ends, EST) | 28.1 mm | 47.0 | 0.63 | 9.5 deg / 0 s |
| Z5 | 1.926 | 28.1 | 47.0 | 0.55 | 8.4 deg / 0 s |
| RQ4 cruise gust + reversal | 1.926 | 28.1 | 47.0 | (0.82) | 19.3 deg / **0 s** |
| T074 | 1.949 kg (+31 g) | 32.1 | 51.1 | 0.65 | 9.8 deg / 0 s |

Reading: past CG about 26.7 mm the T074 pitch use no longer falls with CG (0.62 -> 0.63 -> 0.65): the transition peak is set by the pitch-over dynamics / controller rather than the static margin. Ballast clears the cruise gust stop contact (0 s) but not the transition limit. Next lever for T-109: the controls / pitch-over profile (as T-101 C3) or elevon authority; ballast kept as a flight-card option for the gust reserve.

## Repeat runs at the D-265 basis (NP 47, CG 26.72; run_np_repeat.sh)

T074 pitch use 0.62 / 0.66 / 0.63 / 0.63 (mean 0.635, scatter 0.04); Z5 0.58 / 0.58. T074 sits just over the 0.60 limit on every run: T-109.

## B1 tray extension reverted (D-265 revision); basis runs at the existing aft stop (run_np_basis.sh)

The 28 mm aft travel failed collide_a / collide_glb_a: with the plate end over the wing, the strap loop's bottom run crosses the leading edge (PWR-002 x WNG-001 0.92 mm, x WNG-011 0.80 mm at x 13.6-15 mm). Reverted to 10 mm.
At NP 47 / CG 24.16 mm (1.918 kg): T074 pitch use 0.71 / 0.70, Z5 0.70, RQ4 cruise gust 20.0 deg / 0.4 s at the stop. These are the claim values (CL-A-PITCH-USE 0.71, FAIL) until T-109.
