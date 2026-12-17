# T-115: vibration trade for the 94.6-108.7 Hz mode (mass, subtract, modify, rearrange). 2026-12-02. PARTIAL (session paused by the user); nothing committed or applied to CAD / BOM / params.

Labels: EST = estimate; "-" = unknown. Categories: FEA-lite beam frame (`structures/fe_a.py`, T-085 model, unchanged), linear control analysis (`sitl/fu_cage.py configure("t089")`, D-191 gains and limits unchanged), modal forced response (`t089_fvib.py` Modal; the sum is re-implemented only to add the isolator factor and the mass-dependent window), hand calculation (rpm, T/W). No CFD, no rigid-body or flight sim, no strength re-run. No limit relaxed.

## 0. Status and outcome so far
- **No candidate makes all four claims pass in the nominal-group screen** (nominal wing cell, 6061 hub, 50 A pad, tray 24, kd / nom / hi, FC at s+0.075). The 72-case confirmation was **not run** (paused). The baseline 72 at s+0.075 already exists in `../T091_data/nodes_all.json` / `fin1_summary.txt` (1.8796 kg basis): 65 of 72 D-185 FAIL, pitch GM 2.81 / 4.00 / 2.52, FC window 32.2 / 32.7, sweep 94.9 / 180.5.
- **Mass alone does not work (hypothesis not supported in the screen).** Pack +300 g (2.222 kg): hover 7,374 rpm, band edge 101.4 Hz, a 102 Hz strong mode is still in band, sweep 69 / 125 m/s2. Hub point mass +300 g: the ~100 Hz mode leaves the band but the band top rises to 324.5 Hz and a strong 332 Hz mode stays in band in 1 of 3 corners (2 of 3 at +200 g); sweep 41 / 56 m/s2, window 17. The band edge rises only about 6 Hz per 300 g (hover rpm ~ sqrt(mass)); the strong motor / arm modes at 296-333 Hz and the 6,000-11,415 rpm sweep (limit 30) remain.
- **Best subtract / rearrange row: C2 = arms 9x7 + pack moved -10 mm** (mass -16.7 g, 1.905 kg): D-185 0 of 3 corners in the new band (1 of 3 in the old fixed 94-321 Hz band), GM min pitch 8.0 / roll 6.45 / yaw 2.26, FC window 15.3 m/s2, but the sweep is 51.6 / 72.9 m/s2 (limit 30): CL-A-VIB-FC (sweep) still fails.
- **The FC isolator removes the sweep problem** (arms 9x7 + isolator 20 Hz, zeta 0.3: sweep 3.5 / 4.9, window 1.6, GM min 2.06) but at the brief's zeta 0.1 it destroys pitch / roll gain margin (GM 1.0, unstable at nominal gain: the isolator rotation pole sits near the 27-30 Hz flexible mode). With zeta 0.3 only 20 Hz keeps GM >= 2.0. Isolator zeta 0.3 / 0.5 is beyond the brief and an EST ("-" for a real mount).
- **Most promising untested combination (stage 3, registered in `t115_extra.py`, not run): arms 9x7 + pack -10 mm + isolator 20 Hz zeta 0.3 at s+0.075** (subtract + rearrange + modify, -16.7 g). It joins C2 (D-185 clear, GM >= 2.26) with the isolator row (sweep 4.9, window 1.6). It has not been solved, so no pass is claimed.
- Dropping the V struts or the bridge tube fails (GM / window), see s2.

## 1. Method
- Tooling: T-091 libs imported unchanged (`t091_lib.py` solve / axis_case, `fu_cage.py`, `t089_gm.py`, `t089_fvib.py`). New in `T115_data/`: `t115_lib.py` (candidates, mass-dependent rpm / band / window, GM with the model's own inertia change, isolator), `t115_run.py`, `t115_sum.py`, `t115_extra.py`.
- Take-off mass = 1.922 kg (CAD basic 1.67802 kg x 1.1174 + 0.032 x 1.47, `params-A.json` mass.growth_factor note, MASS-GATE s7) + the FE mass difference of the candidate to the same group and corner (pack / hub adds exact; tubes A x rho). The claims' basis is 1.8796 kg (6,789 rpm, 94.3 Hz; reproduced with `prop_a.hover(1.8796, 1.0)`); at 1.922 kg the same method gives 6,869 rpm and a band edge of 95.4 Hz, so the baseline row below is not exactly the claim row.
- Hover rpm: `prop_a.py hover(m, 1.0)` (X2216 9x4.5 schedule, derate 1.0) as `structures_a.py` s4. Band: BAND_LO = min(op)/60/1.2, BAND_HI = max(op)/30 x 1.2, op = hover derate 1.0, hover 0.93, lean 1.3 W (hover(1.3 m, 0.93)), cruise 7,300 / 7,600 rpm (EST): 95.4-324.5 Hz at 1.922 kg. D-185 FAIL = a strong mode (cx or cy >= 0.5, 60-400 Hz) in that band; the old fixed 94-321 Hz verdict is printed too.
- Forced response: T-089 rule unchanged (1P unbalance 1.0 g mm per rotor, 2P ripple 5 % of static thrust, four rotors worst phase, absolute modal sum, zeta 1 % / 0.5 %, 400 modes). **Sweep = 6,000-11,415 rpm, fixed** (t089_fvib.py RPM_MIN / RPM_MAX; independent of mass; the lower bound is the MN2212-era hover rpm 6,018 rounded). Window = [hover 1P rpm, lean rpm] at the candidate mass (6,789-8,028 at 1.8796 kg; 6,869-8,113 at 1.922 kg). "Sweep from new hover rpm" is information only, not the claim definition.
- GM: D-191 method (zeta 0.3 / 1 %, thrust x 0.77 / 1 / 1.25, modes x 1.0 / 0.8 / 1.2); loop gain rescaled to the T-089 CAD inertia basis plus the model's own FE inertia change (as `t091_run.py`); FC at node s+0.075 (D-239 / D-240). T/W = 4 x TFULL x cos 17 deg / (m g), TFULL 14.17 N per motor (T-089).
- Isolator model (EST): SDOF transmissibility sqrt(1+(2 z r)^2)/sqrt((1-r^2)^2+(2 z r)^2) on the FC response at each rotor order frequency, and the same second-order response in series with the gyro in the rate loop.
- Not modelled / caveats: "remove hub doublers" is **not in the FE** (the hub is the T-085 solid-hub superelement, no doublers; "-"); the pack move keeps the drawn pad / collar nodes (EST); the opposite-face pack is a CG mirror only; shorter arms scale motor y / z and the control lever kt by the same factor (EST); hub joint x0.5 and bridge z x0.5 need a real section that is not designed. Screens are the nominal group only (3 corners); T-091 showed nominal screens can pass GM that fail over all 24 groups.
- Strength rows to re-run (hand list): R1 drop V struts: D-206 bridge torsion / bending, strut-clamp plug rows WNG-003..005, landing through the cage (D-243). R2 drop bridge: D-225 strut buckling, strut sockets, spar clamp bearing, cage pitch moment 3.77 N m through the struts. R3 / R4 arms: arm bending / buckling, prop strike, hub socket, D-206; tube price "-". M1 / M2 / M5: undesigned section or CAD redraw ("-"). M3 / M4: CG / NP rows (TP-11), tray / strap / CAD clearance. M6: FC mount design, vibe check A-P10(d).

## 2. Stage 1 screen (33 candidates, kd / nom / hi worst, nominal group, FC at s+0.075)
Columns: dm = FE mass change; mass = 1.922 kg + dm; "all 4 pass" = D-185 0 failing, every GM >= 2.0, FC window and sweep <= 30 at zeta 1 % and 0.5 %.

| Candidate | n | dm g | mass kg | T/W | rpm lo | band lo Hz | D-185 FAIL (cases) | gov. mode Hz | pit x1/.8/1.2 | rll min | yaw min | FC window 1 / 0.5 % | FC sweep 1 / 0.5 % | sweep from new hover rpm 0.5 % (info) | all 4 pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B0 as drawn [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 101, 106, 305, 322, 324] | 4.25 / 5.04 / 4.25 | 8.51 | 2.13 | 22.1 / 22.1 | 85.5 / 162.5 | 70.6 | no |
| R1 drop the V struts (keep bridge) [rigid@0.075] | 3 | -22.3 | 1.900 | 2.99 | 6827 | 94.8 | 3/3 (old band 3) | [97, 99, 105, 129, 136, 149, 170, 181, 202, 316] | 3.38 / 4.32 / 3.22 | 2.16 | 1.94 | 125.9 / 226.4 | 175.7 / 327.5 | 327.5 | no |
| R2 drop the bridge tube (keep V struts) [rigid@0.075] | 3 | -5.6 | 1.916 | 2.96 | 6859 | 95.3 | 3/3 (old band 3) | [234, 246, 259, 265, 274, 291, 296] | 1.00 / 1.00 / 1.00 | 1.00 | 2.09 | 17.1 / 21.9 | 43.8 / 65.6 | 65.6 | no |
| R3 arms 10x8 (T-091 C5) [rigid@0.075] | 3 | -11.1 | 1.911 | 2.97 | 6848 | 95.1 | 3/3 (old band 3) | [99, 300, 318] | 15.04 / 11.94 / 16.00 | 8.51 | 2.13 | 18.8 / 18.8 | 52.3 / 69.8 | 69.8 | no |
| R4 arms 9x7 (T-091 C5b) [rigid@0.075] | 3 | -16.7 | 1.905 | 2.98 | 6838 | 95.0 | 2/3 (old band 3) | [296, 314] | 13.30 / 8.00 / 15.04 | 6.55 | 2.09 | 18.7 / 18.8 | 54.9 / 70.1 | 70.1 | no |
| M1 bridge z-bending x0.5 (T-085 C1) [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [96, 99, 105, 305, 322, 324] | 12.89 / 11.58 / 15.27 | 8.64 | 2.13 | 20.3 / 20.3 | 81.6 / 150.3 | 70.5 | no |
| M1 bridge z-bending x0.25 (T-085 C1) [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [96, 102, 305, 322, 324] | 11.58 / 5.79 / 14.14 | 8.64 | 2.13 | 18.7 / 18.7 | 78.3 / 147.6 | 70.4 | no |
| M2 hub joint x0.5 [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [96, 289, 304, 317] | 14.36 / 10.39 / 16.00 | 5.44 | 2.13 | 18.2 / 18.2 | 50.9 / 69.0 | 69.0 | no |
| M2 hub joint x0.25 [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [265, 277, 288, 316] | 9.62 / 2.89 / 13.09 | 3.17 | 2.09 | 18.7 / 20.4 | 52.1 / 69.6 | 69.6 | no |
| M3 pack moved -10.0 mm along the tray [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 100, 106] | 4.12 / 4.89 / 4.12 | 9.48 | 2.26 | 20.1 / 20.2 | 78.9 / 145.7 | 69.0 | no |
| M3 pack moved +10.0 mm along the tray [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [99, 102, 108, 260, 275, 284] | 4.52 / 5.20 / 4.52 | 6.86 | 2.09 | 26.5 / 26.6 | 93.0 / 174.7 | 70.6 | no |
| M3 pack moved +22.5 mm along the tray [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [101, 104, 110, 247, 256, 263, 265, 281, 304, 320] | 4.81 / 5.44 / 4.89 | 5.36 | 2.13 | 34.4 / 34.8 | 102.4 / 194.0 | 77.6 | no |
| M4 pack on the opposite face of the tray (z mirrored) [rigid@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [99, 101, 107, 324] | 4.25 / 5.04 / 4.25 | 8.77 | 2.19 | 23.3 / 23.4 | 86.1 / 162.2 | 72.3 | no |
| M5 shorter arms x0.9 (arm_len_scale) [rigid@0.075] | 3 | -6.1 | 1.916 | 2.96 | 6858 | 95.2 | 3/3 (old band 3) | [103, 106, 111, 323] | 1.69 / 2.06 / 1.64 | 3.70 | 2.41 | 40.0 / 41.4 | 90.6 / 165.5 | 70.8 | no |
| M5 shorter arms x0.8 (arm_len_scale) [rigid@0.075] | 3 | -12.2 | 1.910 | 2.97 | 6846 | 95.1 | 3/3 (old band 3) | [110, 113, 119] | 1.13 / 1.28 / 1.13 | 4.12 | 2.76 | 98.0 / 185.2 | 98.0 / 185.2 | 185.2 | no |
| M6 FC soft mount 20 Hz, zeta 0.1, at s+0.075 [iso20@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 101, 106, 305, 322, 324] | 2.85 / 1.00 / 4.45 | 1.00 | 1.24 | 1.0 / 1.0 | 4.5 / 8.6 | 1.8 | no |
| M6c FC soft mount 20 Hz, zeta 0.1, at centre [iso20@0.000] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 101, 106, 305, 322, 324] | 3.94 / 1.00 / 6.25 | 1.00 | 1.49 | 1.0 / 1.0 | 4.6 / 8.9 | 1.4 | no |
| M6 FC soft mount 30 Hz, zeta 0.1, at s+0.075 [iso30@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 101, 106, 305, 322, 324] | 1.00 / 1.00 / 1.59 | 1.00 | 2.09 | 1.9 / 1.9 | 8.9 / 17.0 | 3.2 | no |
| M6c FC soft mount 30 Hz, zeta 0.1, at centre [iso30@0.000] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 101, 106, 305, 322, 324] | 1.00 / 1.00 / 1.00 | 1.00 | 2.13 | 1.9 / 1.9 | 9.2 / 17.7 | 2.4 | no |
| M6 FC soft mount 45 Hz, zeta 0.1, at s+0.075 [iso45@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 101, 106, 305, 322, 324] | 1.00 / 3.54 / 1.00 | 1.00 | 2.13 | 4.1 / 4.1 | 20.4 / 38.7 | 6.1 | no |
| M6c FC soft mount 45 Hz, zeta 0.1, at centre [iso45@0.000] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 101, 106, 305, 322, 324] | 1.00 / 1.22 / 1.00 | 1.00 | 2.13 | 4.0 / 4.1 | 20.8 / 40.1 | 4.7 | no |
| P100 pack +100 g at the tray [rigid@0.075] | 3 | +100.0 | 2.022 | 2.81 | 7049 | 97.9 | 3/3 (old band 3) | [99, 104, 273, 290, 301] | 4.00 / 4.81 / 3.94 | 7.29 | 2.03 | 20.7 / 22.3 | 78.8 / 144.6 | 62.5 | no |
| P200 pack +200 g at the tray [rigid@0.075] | 3 | +200.0 | 2.122 | 2.67 | 7212 | 100.2 | 3/3 (old band 3) | [103, 252, 266, 277] | 3.82 / 4.59 / 3.70 | 6.06 | 1.97 | 20.5 / 22.6 | 73.9 / 138.9 | 54.6 | no |
| P300 pack +300 g at the tray [rigid@0.075] | 3 | +300.0 | 2.222 | 2.55 | 7374 | 101.4 | 3/3 (old band 3) | [102, 236, 250, 259] | 3.65 / 4.45 / 3.54 | 4.89 | 1.91 | 20.6 / 20.9 | 69.2 / 124.6 | 51.1 | no |
| H100 point mass +100 g at the hub node [rigid@0.075] | 3 | +100.0 | 2.022 | 2.81 | 7049 | 97.9 | 3/3 (old band 3) | [101, 304, 322] | 4.06 / 4.81 / 4.00 | 8.38 | 2.13 | 18.1 / 18.3 | 64.3 / 115.0 | 63.9 | no |
| H200 point mass +200 g at the hub node [rigid@0.075] | 3 | +200.0 | 2.122 | 2.67 | 7212 | 100.2 | 2/3 (old band 2) | [321, 333] | 3.82 / 4.67 / 3.76 | 8.25 | 2.13 | 17.4 / 17.4 | 42.8 / 60.0 | 60.0 | no |
| H300 point mass +300 g at the hub node [rigid@0.075] | 3 | +300.0 | 2.222 | 2.55 | 7374 | 101.4 | 1/3 (old band 1) | [332] | 3.70 / 4.52 / 3.59 | 8.12 | 2.09 | 17.3 / 17.6 | 40.7 / 56.1 | 56.1 | no |

## 3. Stage 2 (arms + hub mass / pack move / joint / bridge combinations; isolator zeta 0.3 / 0.5 variants; nominal group)
| Candidate | n | dm g | mass kg | T/W | rpm lo | band lo Hz | D-185 FAIL (cases) | gov. mode Hz | pit x1/.8/1.2 | rll min | yaw min | FC window 1 / 0.5 % | FC sweep 1 / 0.5 % | sweep from new hover rpm 0.5 % (info) | all 4 pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 arms 10x8 + 100 g at the hub [rigid@0.075] | 3 | +88.9 | 2.011 | 2.82 | 7031 | 97.7 | 3/3 (old band 2) | [299, 317, 330] | 15.27 / 12.31 / 16.00 | 8.51 | 2.09 | 17.5 / 17.6 | 53.3 / 74.0 | 74.0 | no |
| C1 arms 10x8 + 200 g at the hub [rigid@0.075] | 3 | +188.9 | 2.111 | 2.69 | 7194 | 99.9 | 3/3 (old band 2) | [297, 315, 328] | 15.51 / 12.70 / 16.75 | 8.51 | 2.09 | 16.8 / 16.9 | 50.7 / 71.4 | 71.4 | no |
| C1 arms 10x8 + 300 g at the hub [rigid@0.075] | 3 | +288.9 | 2.211 | 2.57 | 7356 | 101.4 | 3/3 (old band 2) | [296, 314, 327] | 16.00 / 12.89 / 17.28 | 8.51 | 2.09 | 16.8 / 17.0 | 48.7 / 69.5 | 69.5 | no |
| C1 arms 9x7 + 100 g at the hub [rigid@0.075] | 3 | +83.3 | 2.005 | 2.83 | 7022 | 97.5 | 3/3 (old band 2) | [294, 312, 326] | 13.50 / 8.12 / 15.51 | 6.45 | 2.09 | 17.7 / 17.7 | 55.0 / 76.9 | 76.9 | no |
| C1 arms 9x7 + 200 g at the hub [rigid@0.075] | 3 | +183.3 | 2.105 | 2.70 | 7185 | 99.8 | 3/3 (old band 2) | [293, 310, 324] | 13.71 / 8.12 / 15.75 | 6.55 | 2.09 | 17.0 / 17.0 | 52.1 / 74.0 | 74.0 | no |
| C1 arms 9x7 + 300 g at the hub [rigid@0.075] | 3 | +283.3 | 2.205 | 2.57 | 7347 | 101.4 | 3/3 (old band 2) | [292, 309, 323] | 13.93 / 8.25 / 16.00 | 6.55 | 2.09 | 17.1 / 17.5 | 49.8 / 71.5 | 71.5 | no |
| C2 arms 9x7 + pack moved -10 mm [rigid@0.075] | 3 | -16.7 | 1.905 | 2.98 | 6838 | 95.0 | 0/3 (old band 1) | [] | 13.30 / 8.00 / 15.04 | 6.45 | 2.26 | 15.3 / 15.3 | 51.6 / 72.9 | 72.9 | no |
| C3 arms 9x7 + hub joint x0.5 [rigid@0.075] | 3 | -16.7 | 1.905 | 2.98 | 6838 | 95.0 | 3/3 (old band 3) | [278, 294, 308] | 10.88 / 4.06 / 13.71 | 3.88 | 2.06 | 18.9 / 18.9 | 58.3 / 78.0 | 78.0 | no |
| C4 arms 9x7 + bridge z x0.5 [rigid@0.075] | 3 | -16.7 | 1.905 | 2.98 | 6838 | 95.0 | 2/3 (old band 2) | [296, 313] | 11.58 / 5.12 / 14.14 | 6.45 | 2.09 | 17.9 / 17.9 | 57.2 / 79.3 | 79.3 | no |
| I20 z0.3 FC isolator 20 Hz zeta 0.3 at s+0.075 (info, beyond the brief zeta 0.1) [iso20z0.3@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 100, 106, 322, 323] | 3.08 / 1.03 / 5.88 | 2.72 | 2.06 | 2.3 / 2.3 | 10.1 / 18.9 | 4.7 | no |
| I20 z0.5 FC isolator 20 Hz zeta 0.5 at s+0.075 (info, beyond the brief zeta 0.1) [iso20z0.5@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 100, 106, 322, 323] | 2.44 / 1.45 / 5.28 | 4.89 | 2.06 | 3.6 / 3.7 | 16.1 / 30.2 | 7.8 | no |
| I30 z0.3 FC isolator 30 Hz zeta 0.3 at s+0.075 (info, beyond the brief zeta 0.1) [iso30z0.3@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 100, 106, 322, 323] | 1.32 / 1.64 / 2.19 | 1.38 | 2.09 | 3.7 / 3.7 | 16.5 / 31.2 | 7.4 | no |
| I30 z0.5 FC isolator 30 Hz zeta 0.5 at s+0.075 (info, beyond the brief zeta 0.1) [iso30z0.5@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 100, 106, 322, 323] | 1.82 / 1.91 / 2.52 | 3.27 | 2.09 | 5.7 / 5.7 | 25.2 / 47.2 | 11.8 | no |
| I45 z0.3 FC isolator 45 Hz zeta 0.3 at s+0.075 (info, beyond the brief zeta 0.1) [iso45z0.3@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 100, 106, 322, 323] | 2.33 / 3.17 / 2.03 | 2.98 | 2.13 | 6.4 / 6.4 | 30.0 / 57.5 | 11.9 | no |
| I45 z0.5 FC isolator 45 Hz zeta 0.5 at s+0.075 (info, beyond the brief zeta 0.1) [iso45z0.5@0.075] | 3 | +0.0 | 1.922 | 2.95 | 6869 | 95.4 | 3/3 (old band 3) | [98, 100, 106, 322, 323] | 2.44 / 3.08 / 2.41 | 3.76 | 2.13 | 9.1 / 9.2 | 41.2 / 77.5 | 18.4 | no |
| C5 arms 9x7 + isolator 20 Hz zeta 0.3 at s+0.075 [iso20z0.3@0.075] | 3 | -16.7 | 1.905 | 2.98 | 6838 | 95.0 | 2/3 (old band 3) | [296, 313] | 6.65 / 5.97 / 7.07 | 4.67 | 2.06 | 1.6 / 1.6 | 3.5 / 4.9 | 4.9 | no |
| C5 arms 9x7 + isolator 45 Hz zeta 0.3 at s+0.075 [iso45z0.3@0.075] | 3 | -16.7 | 1.905 | 2.98 | 6838 | 95.0 | 2/3 (old band 3) | [296, 313] | 10.08 / 3.22 / 3.70 | 5.88 | 2.09 | 4.4 / 4.4 | 8.7 / 12.2 | 12.2 | no |

Reading of stage 2: hub mass on top of arms 10x8 / 9x7 does not clear D-185 (the 293-330 Hz motor / arm modes stay in the band, the band top rises with mass); the sweep stays 48-77. C2 (arms 9x7 + pack -10 mm) is the only row with D-185 clear in the new band, GM >= 2.0 and window <= 30; its sweep (51.6 / 72.9) is the single failing number. Isolator rows fix the sweep but need zeta >= 0.3 for GM, and only 20 Hz (zeta 0.3, with arms 9x7) is >= 2.0 on all axes.

## 4. Still to run (nothing is running)
1. Stage 3 nominal screen (4 candidates x 3 corners, about 3 min):
   `cd redesign/qp/A/mechanism/out/T115_data; python -I t115_run.py st3.txt s3_nom.json nominal; python -I t115_sum.py s3_nom.json s3_nom_table.txt`
2. 72-case confirmation of the best passing candidate, plus the baseline at s+0.075 with the same code: put the names in `st3best.txt` (one per line, e.g. `B0 as drawn` and the winning C6 row), then
   `python -I t115_run.py st3best.txt fin3.json all; python -I t115_sum.py fin3.json fin3_summary.txt` (about 20 min per candidate on 18 workers; run in the background).
3. If a candidate passes the 72 cases: strength rows above, CAD / fit rows (arms 9x7 hub bores, pack travel, isolator mount), regenerate CL-A-VIB-IN-BAND / -FC / -GM / -GM-SHIFT and the gen_params hover_1p_rpm_lo for the new mass (owner action; params and claims were not edited).
4. Not run: arms 8x6, other mass + move combinations, soft-mount variants beyond 20 / 30 / 45 Hz.

## 5. Which candidate makes all four claims pass
**None shown yet** (no screen row passes; no 72-case run). Lowest rung so far: C2 (subtract + rearrange, -16.7 g) clears D-185, GM and the window and leaves only the sweep (51.6 / 72.9 vs 30). Next: stage 3 (C6 rows).

## 6. Files (`redesign/qp/A/mechanism/out/T115_data/`)
`t115_lib.py`, `t115_run.py`, `t115_sum.py`, `t115_extra.py`, `st2.txt`, `st3.txt`; results `s1_nom.json` + `s1_nom_table.txt`, `s2_nom.json` + `s2_nom_table.txt`, `s2.log`.

## Stage 3-4 (conductor summary, 2026-12-02; the stage-4 builder stopped at its turn limit before writing this section)
- Stage 3 (s3_nom_table.txt, s4_nom_table.txt, s5_nom_table.txt): C6 = arms 9x7 + pack -10 mm + FC isolator 30 Hz zeta 0.3 at s+0.075 passes all four on the
  nominal group; zeta 0.15 fails GM, 0.2 passes; arms 10x8 (RMRC stock) fails D-185 at 98 Hz on the nominal group. 9x7 tube: no US vendor found.
- C6 72 cases (fin3.json / fin3_summary.txt): D-185 FAIL 34 / 72; roll GM 1.26-1.66 in the PETG-hub (bond / pin slack proxy) bound; pitch / yaw pass; FC sweep <= 25.9.
- Stage 4 (st10 / st11, fin4 / fin5): C7 = C6 + 20 g removed from the outer wing (|y| >= 0.285 m; NOT designed: no part named) + FC mount translation 30 Hz /
  rotation 60 Hz zeta 0.3 (net -36.7 g, 1.885 kg). C7b rotation sweep: with the FC mount rigid in rotation (translation 30 Hz zeta 0.3): GM min pitch 4.12 /
  roll 3.88 / yaw 2.06, FC window 2.5 / 2.8, sweep 15.6 / 27.1 m/s2 (zeta 1 / 0.5 %): CL-A-VIB-FC, -GM, -GM-SHIFT PASS over all 72 cases.
  **D-185 (a) still FAILS 30 / 72**: pack bounce 189-202 Hz (cy 1.5-1.6) in every soft-pad (30A) case; elsewhere modes at 180-321 Hz with coupling 0.50-0.64
  (rigid+rot and PETG-hub bounds). No candidate tried clears D-185 over all credible bounds (stages 1-4: about 70 rows).
- Open for the design owner: (1) the soft-pad bound disappears if the pack pad is specified (durometer / thickness) instead of bounded; (2) the remaining
  0.50-0.64 coupling modes have small forced response (the FC sweep passes); D-185 (a) is a screening rule (coupling >= 0.5 -> 20 % separation), so either
  more structural iteration or a decision on the rule is needed; (3) the "20 g off the outer wing" lever is not designed; (4) an FC mount rigid in rotation
  and soft in translation (30 Hz, zeta 0.3: 50-durometer Sorbothane, tan delta 0.64 at 30 Hz, knowledge/vibration-flutter-parts-2026-12-02.md) needs a design.

## Stage 5 (AM-106 forced-response rule)
Rule: pass = over all 72 cases (24 bound groups x kd / nom / hi) FC acceleration <= 30 m/s2 (operating window and 6,000-11,415 rpm sweep, zeta 1 % and 0.5 %) AND gain margin >= 2.0 on pitch / roll / yaw at mode scales 1.0 / 0.8 / 1.2. D-185 (a) is information only. Category: FEA-lite beam frame + linear control analysis + modal forced response, EST inputs as stages 1-4 (no tested hardware). Tooling in `T115_data/`: `t115_s5.py` (registry: D-271 elevons, E / ST / O / F2 candidates, mount model), `t115_sum3.py` (rule table), `t115_lib.py` (per-axis `frot` dict, summed motor acceleration `out['motor']`), `t115_run.py` (now imports t115_s5). Results: `s12_scr.json` + `s12_table.txt` (15 candidates x 6 screen cases), `fin6.json` / `fin6_table.txt` / `fin6_sum2.txt` (72 cases: E4, E3), `s14_scr.json` / `s14_table.txt` (F2 screen), `fin7.json` / `fin7_table.txt` / `fin7_sum2.txt` (72 cases: F2 = E2 with 12 mount variants).

### 5.1 D-271 elevons in the base
+5.7 g per elevon, uniform over |y| 0.040-0.350 m, lumped at the spar nodes 0 / 0.075 / 0.150 / 0.228 / 0.285 / 0.300 / 0.380 (half of each segment's overlap to either end node; `elev_mod`): +11.4 g total. "dm" below is against the 1.922 kg model base and includes these +11.4 g; subtract 11.4 g for "vs today with D-271". (Whether the 1.922 kg figure already includes D-271's +11.5 g EST, CHANGE-LOG D-271 / D-273, cannot be separated from the files read; both nets are given.)

### 5.2 Outer-wing mass at |y| >= 0.285 m (CAD centroids from `build_a.centroids()` and `PARTS`; 280.9 g in all; motors at y 0.228 excluded)
| Part | g | y mm | Note |
|---|---|---|---|
| FIN-001 fin tube 16x14 x 0.387 m | 29.2 x 2 | 380 | |
| FIN-002 fin rib tube 14x12 | 26.0 x 2 | 383 | |
| FIN-003 root fitting (machined 6061) | 12.04 x 2 | 382 | |
| FIN-005 / -009 node bulkheads / in-plane plates | (10.0 + 9.2) x 2 | 383 | CF sheet |
| FIN-004 fin fairing XPS + tape | 9.04 x 2 | 380 | |
| FIN-006 / -010 rib fairings | 1.0 x 2 | 383 | |
| WNG-007 elevon balance (lead) | 10.5 x 2 | 285 | flutter balance, not touched |
| WNG-008 lens caps + stops (4) | 14.8 | 285 | printed |
| CGE-007 strut clamp | 6.34 x 2 | 291 | |
| GER-001 / -002 foot shoes + pads | 5.0 x 4 | 380 | |
| WNG-004 / -005 spar plugs | 1.42 x 4 | 300 / 380 | |
| WNG-009 / -010 damper stator / rotor | 2.47 x 2 | 357-361 | |
| AVN-005 / -006 / AVN-009 airspeed board, pitot, lines | 9.2 | 418-422 | |

Swaps screened (FE, on E2, mount d45 / d60 / rigid, 6 cases; `s12_table.txt`; dm vs E2): O1 fin tube 14x12 -7.8 g (rows: fin bending / landing D-243, FIN-003 ring bore and foot-shoe bore 16 -> 14 mm); O2 fin rib tube 12x10 -30.6 g in the FE (rows: rib bending / torsion, FIN-003 plug in the rib end, node bulkhead hole); O3 fin foam 2 mm -2.8 g; O4 root fitting pocketed -8.0 g (FIN-003 FEA, pin / bore rows); O5 = O1-O4 together -49.2 g; O6 foot shoes -1 g each -4.0 g. Result: none improves the rule: pitch GM falls to 1.0-1.15 with O2 / O5, the others leave pitch / roll GM at the E2 values (roll 1.20 / 1.70 at d45 / d60). Because D-185 (a) is no longer a rule, the "20 g off the outer wing" lever of C7 is **not needed** and is dropped (no outer-wing subtraction is recommended).

### 5.3 FC mount model (buildable; replaces "rigid in rotation")
FC (Kakute H743-Wing 28 g, 30 x 45 x 13.5 mm, AVN-002, uniform box EST) on an X-shaped 0.8 mm CF carrier (8 mm strips along the diagonals; the FC M2 25 x 25 holes lie on the diagonals; 1.6 g/cm3), 4 Sorbothane 50 pads 3 mm thick at the diagonal ends on a square of side d. k = m (2 pi f_t)^2, isotropic (EST); zeta 0.3 (tan delta 0.64 at 30 Hz, data sheet 101, `knowledge/vibration-flutter-parts-2026-12-02.md`). Rotation: f_rot = f_t d / (2 rho) for pitch / roll (K_rot = k d^2 / 4, pads at +-d/2), yaw f = f_t d / (sqrt2 rho_z); rho = sqrt(I / m) about the pad mid-plane axes with the FC CG 9.3 mm above it (1.5 half pad + 0.8 plate + 2 standoff + 5 mm, EST). The model gives pitch and roll the lower in-plane value (board-axis mapping not fixed).

| d mm | plate g | rho x / y / z mm | f_rot in-plane (x, y) / yaw Hz, f_t 30 | f_t 40 | total A/t compression mm (E 1.14 MPa) | fits the drawn bay at s+0.075 |
|---|---|---|---|---|---|---|
| 30 | 1.03 | 16.3 / 13.2 / 15.6 | 27.7, 34.1 / 40.8 | 36.9, 45.5 / 54.4 | 0.90 | yes |
| 45 | 1.47 | 16.4 / 13.4 / 15.9 | 41.2, 50.5 / 60.0 | 54.9, 67.3 / 80.0 | 0.92 | marginal (free y 44 mm) |
| 60 | 1.90 | 16.6 / 13.7 / 16.6 | 54.1, 65.5 / 76.9 | 72.2, 87.4 / 102.5 | 0.93 | no (needs bay recut, "—") |
| 80 | 2.48 | 17.3 / 14.6 / 18.0 | 69.4, 82.3 / 94.3 | 92.6, 109.7 / 125.7 | 0.95 (1.69 at f_t 40) | no (needs bay recut, "—") |
| 100 | 3.06 | — | 81.8, 94.6 / 105.6 | 109.1, 126.1 / 140.8 | 0.97 (1.72 at f_t 40) | no |

Fit (CAD bounding boxes): FC now x 32-62, y -98..-52, z 17-23 on 3 mm foam pads (AVN-007, 25 x 25 hole pattern); bay cover AVN-008 x 22-114, y -100..27, z 8-45; pack y -54..74 (z 9-62); receiver x 87-155; ESC x 67-102, |y| < 18; spar x 54-66. Clear chordwise 22-87 mm (65 mm), clear spanwise y -100..-56 (44 mm): a square d >= 60 mm does not fit the drawn bay; the printed cover and the foam core carve-out would have to be extended outboard (not drawn, "—"). Pads are tiny: total A/t 0.9 mm (f_t 30) to 1.7 mm (f_t 40) in compression, about 1-1.3 mm2 per pad at 3 mm (shear mounting about 3x); shape factor and static strain (0.34 N over 4 pads) unverified: tap test needed. Sorbothane is not in the BOM; no price found.

### 5.4 Screen, nominal wing cell, both hubs (6 cases each; `s12_table.txt`), D-271 elevons in, FC at s+0.075
| Candidate | dm g | mount | GM pit / rll (worst over cases); yaw | FC window / sweep (0.5 %) | pass (6 cases) |
|---|---|---|---|---|---|
| E0 as drawn (arms 12x10, pack drawn) | +11.4 | d30..d80 | pit 1.24-2.30 / roll 1.00-1.82; yaw 2.13 | 3.5 / 30.7 | no |
| E1 arms 12x10 + pack -10 mm | +11.4 | d30..d80 | pit 1.20-2.30 / roll 1.00-1.88; yaw 2.26 | 3.2 / 29.8 | no (passes only with the unbuildable rigid-rotation mount: 3.76 / 2.52 / 2.26) |
| E2 arms 10x8 RMRC + pack -10 mm | +0.3 | d30 / 45 / 60 / 80 | pit 3.88 / 2.52 / 2.19 / 1.82; roll 1.00 / 1.20 / 1.69 / 2.19; yaw 2.26 | 2.4 / 8.7 | no at f_t 30 |
| E3 arms 9x7 (no US vendor) + pack -10 mm | -5.3 | d60 | 2.26 / 2.23 / 2.26 | 2.1 / 7.2 | yes (6 cases); fails 72 |
| E4 arms 8x6 RMRC + pack -10 mm | -10.8 | d30..d80 | pit 2.30-3.65 / roll 2.03-2.52; yaw 2.23 | 2.0 / 7.2 | yes (6 cases); fails 72 |
| E5 arms 10x8, pack as drawn | +0.3 | d30..d80 | pit 1.82-3.88 / roll 1.00-2.16 | 2.7 / 9.8 | no |

FC station sweep (model nodes 0 / 0.075 / 0.150; s+0.050 and 0.100 are not nodes, interpolate; pitch GM at s+0.000 / 0.075 / 0.150): E2 d45 1.02 / 2.52 / 2.26, d60 1.20 / 2.19 / 3.13; E3 d60 1.20 / 2.26 / 3.32; E1 d60 1.00 / 2.30 / 3.27 (roll 1.47). Outboard gives the best pitch GM, the centre the worst. F2 screen (E2, `s14_table.txt`): d80 f_t 40 passes (2.81 / 2.60); d100 f_t 30 and 40 pass; d80 f_t 30 zeta 0.5 passes (3.03 / 2.23); at s+0.150 d60 f_t 40 passes.

### 5.5 Roll-limiting mode, PETG-hub bound
Worst roll GM sits in the low-cell PETG-hub (bond / pin-slack proxy) bound with the pack pad at nominal. Limiting closed-loop mode: 36-38 Hz for E2 / E3 with d45-d60 mounts (mount rotation pole at 41-54 Hz beside the 27-38 Hz wing / hub flexible mode: the mount's phase lag pushes that mode over), 25 Hz with d30 (mount rotation 28 Hz), 15-17 Hz in the E4 cases (pack / pad bounce class). f_rot in the 40-70 Hz band is the worst; f_rot >= 90 Hz (d80 at f_t 40: 92.6 Hz) or more damping (zeta 0.5, d80, f_t 30: pit 3.03 / roll 2.23 in the screen) clears it. Same finding as C6 (stage 4).

### 5.6 72-case results (`fin6_table.txt`, `fin7_table.txt`)
FC window / sweep at zeta 1 / 0.5 %; motors summed = sum over the 4 motor nodes of the same modal metric, no limit (information).
| Candidate [mount] | mass kg / dm g | GM pit / rll / yaw | FC window | FC sweep | motors summed sweep | D-185 (a) (info) | PASS |
|---|---|---|---|---|---|---|---|
| E3 9x7 [rigid-rotation 30 Hz mount, no 20 g] | 1.917 / -5.3 | 4.25 / 3.88 / 2.16 | 2.5 / 2.7 | 13.9 / 24.1 | 1970 / 3344 | 33 of 72 | yes, but unbuildable mount and no 9x7 vendor |
| E3 9x7 [d30 / 45 / 60 / 80] | 1.917 / -5.3 | pit 4.12 / 2.16 / 1.54 / 1.74; roll 1.06 / 1.59 / 2.09 / 2.81 | 2.5 / 2.7 | 13.9 / 24.1 | 1970 / 3344 | 33 of 72 | no |
| E4 8x6 [d30 / 45 / 60 / 80] | 1.911 / -10.8 | pit 3.43 / 2.37 / 1.97 / 2.16; roll 2.52 / 2.03 / 1.88 / 1.80; yaw 2.13 | 2.7 / 2.8 | 17.6 / 30.7 | 1995 / 3382 | 37 of 72 | no (0.5 % sweep 30.7; roll 1.80-1.88 for d60 / d80) |
| **E2 10x8 [d80, f_t 40, zeta 0.3, s+0.075]** | **1.922 / +0.3** | **2.06 / 2.52 / 2.16** | **3.7 / 4.0** | **15.4 / 25.9** | **1871 / 2620** | 36 of 72 | **yes** |
| E2 10x8 [d100, f_t 40, s+0.075] | 1.922 / +0.3 | 2.76 / 2.68 / 2.16 | 3.7 / 4.0 | 15.4 / 25.9 | 1871 / 2620 | 36 of 72 | yes (d100 does not fit) |
| E2 10x8 [d100, f_t 30, s+0.150] | 1.922 / +0.3 | 2.56 / 2.41 / 2.13 | 3.0 / 3.5 | 15.2 / 26.2 | 1871 / 2620 | 36 of 72 | yes (d100 does not fit; FC 0.150 outboard) |
| E2 [d80 f_t 30; d60 f_t 40; d100 f_t 30; all s+0.075] | 1.922 / +0.3 | pit 1.38 / 1.45 / 1.82; roll 2.16-2.41 | 2.6-3.7 | 11.1-18.6 | 1871 / 2620 | 36 of 72 | no (pitch GM) |
| E2 [d80 f_t 40 / zeta 0.5 / d100 f_t 40, s+0.150] | 1.922 / +0.3 | pit 2.76 / 3.65 / 3.70; roll 2.19-2.68 | 4.3-4.8 | 21.2-24.6 / 36.4-42.3 | 1871 / 2620 | 36 of 72 | no (0.5 % sweep 36-42 > 30) |
| E2 [d80 f_t 30, s+0.150; d60 f_t 40, s+0.150] | 1.922 / +0.3 | pit 1.85 / 1.97 | 3.0-4.3 | 15.2-21.2 | 1871 / 2620 | 36 of 72 | no (pitch GM) |

Motor summed acceleration (information): about 1,870-1,995 m/s2 (zeta 1 %) and 2,620-3,380 m/s2 (0.5 %) summed over four motors at the sweep peak; the motors are at the arm tips next to the 1/rev and 2/rev excitation; not an FC value.

### 5.7 Recommended design (best buildable that passes all 72 cases)
**E2 = D-271 elevons + arms 10x8 mm carbon tube (RMRC stock, $11.44 bulk / $14.50 3K per 1 m; 9x7 has no US vendor; 12x10 is the drawn tube) + battery pack 10 mm toward the hub (-10 mm along the tray; CG / NP / TP-11 rows to redo) + FC on a carrier plate on 4 Sorbothane 50 pads, translation 40 Hz (EST stiffness), zeta 0.3, pad square d = 80 mm, FC at s+0.075.**
Parts and mass: arms 12x10 -> 10x8 (about -11.1 g vs 12x10 in the FE); carrier 0.8 mm CF X-plate 2.5 g (BOM T2 stock); 4 pads about 0.5 g; minus foam-tape pads 1.0 g (AVN-007). Mount net about +2.0 g. Mass: model 1.922 kg + 0.3 g (E2 incl. +11.4 g elevons) + 2.0 g = **+2.3 g vs the 1.922 base (if 1.922 already includes D-271) or -9.1 g vs base + D-271**. At "today = with D-271" net <= 0; at "today = 1.922 incl. D-271" it is +2.3 g, not <= 0 (CL-A-STALL-PRED has about 0 % margin): the owner decides, or the 2 g comes from O4 / O6 (root fitting pocketing -8 g, foot shoes -4 g), which do not change the rule. No outer-wing subtraction is otherwise needed.
Results (72 cases): GM min 2.06 pitch / 2.52 roll / 2.16 yaw; FC window 3.7 / 4.0, sweep 15.4 / 25.9 m/s2; D-185 (a) still flags 36 of 72 (information only). Margin is thin: pitch GM 2.06 is 3 % above 2.0, and a 25 % softer pad (f_t 30) gives 1.38 at d80; d100 f_t 40 gives 2.76 / 2.68.
Open items (not passes): (1) d >= 80 mm does not fit the drawn bay (65 x 44 mm clear; cover AVN-008 and foam core not redrawn, "—"); the mounts that fit today (d30 / d45) fail roll GM for E2 (1.00 / 1.20). (2) 10x8 arm strength: scaled from the stored CL-A-MS-ARM (+0.82 at 12x10, 192 MPa at 9.8 N m) by section modulus (D^4-d^4)/D (12x10 895, 10x8 590, 9x7 462, 8x6 350 mm3) the stress is 291 MPa vs 350, MS about +0.20 (EST, not run); 9x7 about -0.06 and 8x6 about -0.29 (both fail): 9x7 / 8x6 are out on strength, vendor and the 72 cases. Rows to re-check for 10x8: CL-A-MS-ARM, -ARM-BLADE, -FATIGUE-ARM, arm buckling, hub socket and cup bores (12 -> 10 mm OD), prop strike clearance, CAD interference. (3) Sorbothane mount: about 1.1 mm2 per pad at 3 mm and f_t 40 Hz; 40 Hz is an estimate (E 1.14 MPa at 30 Hz, shape factor ignored): tap test (TP), new vendor, no price. (4) Rate-loop gains of D-191 unchanged. (5) Claims and params not regenerated (owner action).

### 5.8 Exact remaining failures
- Mounts that fit today's bay (d30 / d45, f_t 30): E2 roll GM 1.00 / 1.20; E3 roll 1.06 / 1.59; E4 passes pitch / roll GM only at d30 (3.43 / 2.52) and d45 (2.37 / 2.03) but its 0.5 % sweep is 30.7 (> 30) and arm strength fails (MS about -0.29).
- Passes all 72 only with a larger bay: E2 d80 f_t 40, d100 (above).
- Passes all 72 with an unbuildable mount: E3 rigid in rotation (and no 9x7 vendor).
