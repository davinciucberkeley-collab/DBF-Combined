# AM-084-PNF2: second source for propeller normal force (scout, 2026-12-01)

Format note: no knowledge/TEMPLATE-*.md exists; follows the brief (table + notes). Research only, no option picked. Companion to SCOUT-PROP-NORMAL-FORCE.md (PNF, Ribner).

## Question
Independent check of a_p = dN/dalpha / q per prop (m2) for a 9x4.5 2-blade prop at J about 0.62; PNF gave Ribner 0.0027-0.0042 vs the rule 0.0246.

## Conversion used (derived here, shown)
Leng/Simmons define CN = N/(rho n^2 D^4) (Leng p.8 eq., Simmons eq. 7, n in rev/s). With q = 0.5 rho V^2 and J = V/(nD):
a_p = (dN/dalpha)/q = 2 (dCN/dalpha) D^2 / J^2  (alpha in rad).
D = 0.2286 m, D^2 = 0.05226 m2, J = 0.62, J^2 = 0.3844.
NP (4 props, checked: reproduces PNF rows 0.0246 -> 33.7 mm and 0.0027 -> 51.1 mm):
NP = (0.785 x 53.5 - 4 a_p x 121) / (0.785 + 4 a_p), mm aft of LE; SM = (NP - CG)/245 mm. (0.785 m2 = wing a_w, 53.5 mm = AC 56.8 minus viscous 3.3; wing values from SCOUT-PROP-NORMAL-FORCE.md; aero_am084.json holds only airfoil-section data, no a_w.)

## Options table
| Option | What it measured / derived | Value read | a_p per prop at J 0.62 (m2) | NP (mm) | SM at CG 21.87 / 24.16 mm | Confidence |
|---|---|---|---|---|---|---|
| Rule (reference) | uncited | n/a | 0.0246 | 33.7 | 4.8 / 3.9 % | uncited |
| Ribner NACA 819 (PNF) | method | n/a | 0.0027-0.0042 | 51.1-49.7 | 11.9-11.4 / 11.0-10.4 % | medium-low |
| A. Leng et al. 2019 Fig 6a, 9-in Graupner E-prop (pitch 5 in per Simmons p.~11 citing Theys), tunnel data, agrees with Theys 2014 points | CN vs incidence, 0-90 deg, 4000 and 4500 rpm | CN slope 15-45 deg: 4500 rpm (0.0066-0.0015)/0.5236 rad = 0.0097/rad; 4000 rpm (0.0060-0.0005)/0.5236 = 0.0105/rad | at tested J (V = 6 m/s: J 0.35-0.39): 2x0.0105x0.05226/0.152 = 0.0072 (J 0.39); EST scale to J 0.62 using Fig 10 CN(J) ratio 1.3-1.46: 0.0037-0.0039. If test V was 3 m/s (J 0.18-0.20) the scaled value is about 0.0072 | 50.3 (0.0037) to 47.3 (0.0072) | 11.6-10.4 / 10.7-9.4 % | low-medium: V for Fig 6 not stated in paper; J scaling is my EST from a different (printed) prop |
| B. Leng et al. 2019 Fig 13, printed NACA0012 constant-chord prop, tip blade angle 10 deg (pitch/D = pi tan10 = 0.55, near our 4.5/9 = 0.5), J 0.45 | CN vs incidence | CN(30 deg) = 0.0082 -> 0.0157/rad | D not found in text (assumed 0.2286 for arithmetic; a_p scales with D^2): J 0.45: 2x0.0157x0.05226/0.2025 = 0.0081; EST to J 0.62 (x1.12 from Fig 10 CN ratio J0.7/J0.45 at 30 deg) = 2x0.0176x0.05226/0.3844 = 0.0048 | 49.3 (0.0048); 46.6 (0.0081) | 11.2 / 10.3 %; 10.1 / 9.2 % | low: D and blade count unknown, J scaling EST |
| B2. same, tip angle 20 deg (high pitch, not our prop) | same | CN(30 deg, J 0.62) interpolated 0.031 -> 0.059/rad | 2x0.059x0.05226/0.3844 = 0.0160 (D assumed) | 40.3 | 7.5 / 6.6 % | shows pitch sensitivity: factor 5 high vs low pitch (Leng text p.13) |
| C. AeroSandbox AeroBuildup / Propulsor | checked source | no prop normal force: Propulsor (geometry/propulsor.py) is geometry only, not referenced in aerodynamics/; library/propulsion_propeller.py is axial thrust/power only (no incidence terms) | none | n/a | n/a | not a source |

## Notes
- Both Leng points land at 0.004-0.008 m2, i.e. same order as Ribner (0.003-0.004) and 3-6 times below the rule. Neither reaches 0.0246 at J >= 0.35 for a pitch/D about 0.5 prop. The 0.0246 level appears only at J about 0.18 (E-prop, V = 3 m/s reading: 2x0.0097x0.05226/0.0306 = 0.033), because CN/alpha grows with J slower than J^2 (Leng Fig 10: CN falls off at low J, so a_p rises as J falls).
- Measured CN includes only the in-plane force (no thrust-tilt term); the PNF thrust-tilt add-on (+0.0025 m2 at 0.49 N) and upwash EST still apply on top if wanted.
- Leng wind-tunnel rig reliability: balance drift limits small-N accuracy (Leng p.9); error bars in Fig 6a are about +/-0.0015 at 15 deg. Slopes use 15-45 deg to avoid the 0 deg offset (-0.0004 to -0.0017).
- Reynolds number: NACA props Re at 75% R 3.5-5.3e4 (Leng Table 2), similar to our APC at cruise.
- Not usable / not converted: Simmons & Hatke NASA TM 2021-14010 (opened, 16x8 3-blade folding props, CTz only in figures, J outside our range, no values read); Cerny et al. DLRK 2018 (TUM, 0.46 m 2-blade, J about 0.16, side force coefficient vs inflow angle in figures; not converted); Russell/Jung 2016 and Russell/Sekula 2017 NASA Ames (opened: whole-vehicle / hover only, no H-force vs angle).
- Not reached: Kolaei 2018 IJAE (Wiley, returned non-PDF); Theys 2017 J. Aircraft and ICUAS 2014 (not fetched; only cited via Leng); Leng 3AF 2019 and AIAA Yaggy NACA TN D-318 (search listing only); de Young 1965, DATCOM, McCormick (not found online/opened).
- Gap: a direct 2-blade 9x4.5 H-force vs alpha at J 0.6 does not exist in what I opened. Closest measured data are Leng A/B, with J scaling and (B) diameter assumed.

## Sources opened
- https://hal.archives-ouvertes.fr/hal-01979061/document (2026-12-01): Leng, Jardin, Bronz, Moschetta, AIAA SciTech 2019-1331; text read fully; Fig 6a (p.11), Fig 10 (p.14), Fig 13 (p.16) viewed as images; Table 1, 2, CN definition p.8.
- https://d-nb.info/1230020977/34 (2026-12-01): Cerny et al., DLRK 2018; text skimmed (J about 0.16, not converted).
- https://ntrs.nasa.gov/api/citations/20210014010/downloads/NASA-TM-20210014010.pdf (2026-12-01): Simmons and Hatke, CTz definition (eq. 7), literature review; no numbers used.
- https://rotorcraft.arc.nasa.gov/Publications/files/72-2016-374.pdf and https://rotorcraft.arc.nasa.gov/Publications/files/Russell20170011320.pdf (2026-12-01): searched text, no H-force data.
- C:\Users\dillo\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages\aerosandbox: aero_3D/aero_buildup.py (grep, no propeller terms), geometry/propulsor.py, library/propulsion_propeller.py.
- Repo: SCOUT-PROP-NORMAL-FORCE.md, aero_am084.json (no wing a_w; section data only).
- Web search listings (not fetched, used for leads only): DOAJ/Wiley Kolaei 2018 (DOAJ page 403, Wiley not PDF).
