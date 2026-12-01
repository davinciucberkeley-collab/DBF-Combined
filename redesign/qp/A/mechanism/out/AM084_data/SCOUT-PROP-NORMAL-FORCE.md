# AM-084-PNF: propeller normal force for the neutral point (scout, 2026-12-01)

Format note: knowledge/TEMPLATE-*.md does not exist in this repo; LOCAL.md maps scout output to docs/audits, but the brief named this path and a table, so this follows the brief. Research only, no option is picked.

## Question
Is the model rule a_p = 0.6 x pi R^2 = 0.0246 m2 per prop (aero_s5010.py line 79) about right for the destabilising prop normal force?

## Short answer
The only cited method found (Ribner, NACA Report 819) gives about 0.0027 to 0.0042 m2 per prop at cruise (0.11 to 0.17 of the rule), and about 0.0055 to 0.0084 m2 once wing upwash and the thrust-tilt term are added (0.22 to 0.34 of the rule). The rule looks 3 to 9 times too large, so the NP would sit near 46 to 51 mm instead of 33.7 mm. This rests on one 1945 method plus my own estimates (marked EST); a bench or CFD check is not done.

## Inputs
- Prop APC 9x4.5MR, 2 blades, D 0.2286 m, disk S' = pi R^2 = 0.04104 m2. Chord and pitch per station read from APC PE0 file 9x45MR-PERF.PE0 (chord 0.67 in at 0.75R, sigma = 0.0635).
- Cruise rpm: repo value 7,300-7,600 (mid 7,450) at 17 m/s from the SITL/APC data (structures_run_full_regen.md line 59-60); prop_a.py itself only has static rows. At 18 m/s: J = 18/(n D) = 0.61 (7,700 rpm) to 0.63 (7,450 rpm); bracket J 0.5-0.9 not needed, result barely moves with J (J 0.73 gives the same C within 1%).
- Thrust per prop 0.49 N at cruise (repo, structures_a scratch); Ct = 0.0095, T_c = T/(rho V^2 D^2) = 0.024, inflow factor a = 0.015, f(a) = 1.02. Cruise q = 198 Pa.

## Method (Ribner, NACA Report 819, eq. 1, 1a, 2, 2a-2c, Fig. 1-3, pp. 2-4)
- dC_N/d alpha = k_s f(a) sigma I1 / (I1/(I1 - Delta) + k_a sigma I1) for a single-rotation propeller (eq. 2; eq. 1 without Delta for dual rotation), normalised by q S'. k_a = 0.4 (sidewash), k_s = 1.14 with a spinner (1.0 without), m0 = 0.95 x 2 pi.
- Report text: the prop acts as a fin of the projected blade area, effective aspect ratio about 8 (about 2/3 of that for single rotation); +/-10 percent accuracy claimed against experiment; formulas are for yaw side force and "may be applied" to normal force vs angle of attack "if proper account is taken of the upwash or downwash from the wing" (Summary).
- My numbers (python, integrating APC chord and pitch): sigma I1 = 0.079 (blade angle = quoted pitch angle) to 0.092 (blade angle +3 deg, EST zero-lift offset). Result C = 0.065 to 0.089 per rad (single rotation, k_s 1.0 to 1.14, EST offset), 0.079 to 0.103 if Delta is dropped (eq. 1).
- Two readings of the scan were needed: eq. 2a-2c are cut off at the page edge in the scan, I rebuilt Delta from the visible text; I3 was integrated from the formula, not read from Fig. 2. Treat the third digit as soft.

## Options table (props x_p = -121 mm, wing a_w = 3.57 x 0.22 = 0.785 m2 at AC 56.8 mm, viscous shift -3.3 mm, chord 245 mm)

| Option | a_p per prop (m2) | NP (mm aft of LE) | SM at CG 21.87 mm | SM at CG 24.16 mm | Confidence | Source |
|---|---|---|---|---|---|---|
| Model rule 0.6 x pi R^2 | 0.0246 | 33.7 | 4.8 % | 3.9 % | uncited | aero_s5010.py line 79 |
| No prop term (reference) | 0 | 53.5 | 12.9 % | 12.0 % | bound only | arithmetic |
| Ribner eq. 2, low (k_s 1.0, blade angle = quoted pitch) | 0.0027 | 51.1 | 11.9 % | 11.0 % | medium-low | NACA Rep. 819 |
| Ribner eq. 2, mid (k_s 1.14, quoted pitch) | 0.0031 | 50.8 | 11.8 % | 10.9 % | medium-low | NACA Rep. 819 |
| Ribner eq. 1 (dual-rotation form), high (k_s 1.14, +3 deg) | 0.0042 | 49.7 | 11.4 % | 10.4 % | medium-low | NACA Rep. 819 |
| Ribner eq. 2 mid x wing upwash 1.37 (EST) | 0.0042 | 49.8 | 11.4 % | 10.5 % | low | Rep. 819 + my vortex estimate |
| Ribner eq. 2 mid + thrust tilt T/q (0.0025 m2, EST) | 0.0055 | 48.6 | 10.9 % | 10.0 % | low | Rep. 819 + T = 0.49 N |
| Ribner mid x 1.37 + T/q | 0.0067 | 47.7 | 10.5 % | 9.6 % | low | as above |
| Ribner high x 1.4 + T/q (worst case found) | 0.0084 | 46.2 | 9.9 % | 9.0 % | low | as above |

Notes on the two EST rows:
- Upwash: the report gives no upwash number. My estimate is a 2-D/lifting-line vortex ahead of the wing, d_eps/d_alpha = CLa c / (4 pi d) = 3.57 x 0.245 / (4 pi x 0.178 m) = 0.39, trimmed a little for finite span, so the prop sees about 1.35 to 1.4 times the body angle of attack. Not from a cited source.
- Thrust tilt: the thrust vector rotates with the body, adding T sin(alpha) = T alpha of lift at the prop plane. Whether it belongs in "normal force" depends on axes (Ribner's body-axis derivative excludes it). Shown separately so the conductor can include or drop it.
- Not included in any row: slipstream dynamic-pressure rise over the wing (changes wing lift and the pitching moment, a separate effect), and prop-wing interference on the wing's AC.

## Findings and gaps
- The 0.6 x pi R^2 rule is not supported by the one cited method; it is 3 to 9 times larger. The rule may have come from large high-pitch propellers or a wind-axis fit; origin not found.
- Low-pitch 2-blade MR props at Re about 5e4 sit outside the propellers Ribner checked (Hamilton Standard, NACA 10-3062-045, 2-6 blades, 15-60 deg blade angle). Accuracy there is untested.
- Not opened or not usable: Strzelczyk 2004 (PAN, scan with no readable text), NACA Report 820 (not opened), Phillips, DATCOM section 4.6, ESDU 89047, Raymer, Etkin (not reached; no independent second source for the magnitude). A wind-tunnel or CFD run on this prop is the way to settle between 0.003 and 0.008 m2.
- Because the NP stays at 46-51 mm for every Ribner-based option, the SM changes from 4-5 % (rule) to 9-12 %, so CG could move aft by about 20 mm before the 5 % limit.

## Sources opened
- https://ntrs.nasa.gov/api/citations/19930091896/downloads/19930091896.pdf (checked 2026-12-01): Ribner NACA Report 819 scan, pages 1-4 read as images (Summary, symbols, eq. 1-2, Fig. 1-3).
- https://www.apcprop.com/files/PER3_9x45MR.dat (2026-12-01): Ct at J 0.6-0.65, 7,000 rpm table.
- https://www.apcprop.com/wp-content/uploads/2026/02/PE0-FILES_WEB-202602.zipx (2026-12-01): 9x45MR-PERF.PE0 blade chord and pitch table.
- https://www.apcprop.com/technical-information/file-downloads/ (2026-12-01): link to the PE0 archive.
- https://www.czasopisma.pan.pl//Content/125012/PDF/5_MECHANICAL_51_2004_4_Strzelczyk_Method.pdf (2026-12-01): opened, unreadable (scan).
- Repo: redesign/qp/A/aero_s5010.py (lines 70-90), redesign/qp/A/prop_a.py, redesign/qp/A/mechanism/out/T064_data/structures_run_full_regen.md (cruise rpm).
- Search results (not fetched) were used only to find the NTRS and APC pages.
