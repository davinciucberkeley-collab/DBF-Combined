# T-135 report: final engineering audit fixes (D-274 FC mount, motor cup print). 2026-12-05

STATUS: all items FIXED or stated (table). One strict FAIL in run_all: CL-A-STALL-PRED 18.06 vs 18 m/s (solid cups, N-M2), reported, not tuned.

| Item | Status | Evidence / where the output goes |
|---|---|---|
| N-M1 E3a screws | FIXED (text) | `cad/a_build_steps.py` E3a line / fit / checks (carrier nuts only + "carrier moves freely" check), AVN-010 print text (FC posts plain); `cad/a_assembly_plan.py` E3a caption; `cad/amodel/electrical.py` HWC-003 label (soft-mount variant); `make_build_guide_a.py` AVN-010 note. Guide regeneration at the end |
| N-C1 pad bond | FIXED (text; pending guide regen) | BOM S2 Permatex 80050 (total 1,991.56 / margin 8.44); mfg_strategy S2, check PASS; E3e (tape trim, coupon, RTV bond, 24 h, acceptance re-tap, **22 N** proof pull 60 s, 2 slack **glass-yarn** loops, inspection); TP-10b 7b rewritten; electrical.py edge notes + retention. Tether switched from copper to non-conductive glass yarn (s3) |
| N-M2 cup print | FIXED; consequence: **CL-A-STALL-PRED FAILS** | Repo criterion util <= 1.0 vs 20 MPa (no print knockdown; FEA solid-only) -> SOLID cups 14.96 g (s5); cad_mass basic 1.70209 kg; run_all: mass 1.949 kg, 1.3 Vs 18.06 > 18 FAIL, flying CG 26.87 mm, cruise 210.8 s (s8) |
| N-M4 harmonic notch in GM | FIXED (filters only) | BW 40 failed: roll 1.97 at -20 % (`t135_gm.json`, `t135_table.txt`); screen `t135_hscreen.py`; **INS_HNTCH_BW 40 -> 30** (A.param, fu_cage default): GM min 2.03 / 2.06 / 2.09 over the band rows + six D30b rows (`t135_gm_bw30.json`, 432 tasks, `t135_table_bw30.txt`); gen_params gm vectors, CL-A-VIB-GM / -SHIFT how, REQUIREMENTS A-P10 (c), TP-10b 7b parameter check, CHANGE-LOG row (s8) |
| N-M5 below-sweep rpm | FIXED (A.param), write-up in s4 | 2P below 5,000 rpm was overstated (prop_a.prop clamps n at 5,000): corrected `t135_env2.py` -> `t135_env2.txt/.json`; per-mode hand check `t135_handcheck.py`; A.param Q_M_SPIN_MIN 0.15 -> 0.23, Q_M_SPIN_ARM 0.10 explicit; TP-10b 7b parameter check |
| N-M6 bench band | FIXED | TP-10b 7b band; 32 band rows (p3 + `t135_d30b.json`): vib_fc [11.39, 20.06, 12.11, 21.04, 13.21, 25.26], worst 25.26 (D30 zeta 0.07 x1.1 fly), D30b 25.01; GM over the band with HNTCH BW 30: 2.03 / 2.06 / 2.09; gen_params, claims, REQUIREMENTS A-P10, CHANGE-LOG audit-fixes row, E3e trim (31 Hz target) |
| Minors | FIXED where editable (s6); rest listed for the conductor | weigh-in text 1.949 kg / 26.87 mm in make_build_guide_a.py + a_build_steps.py; cruise 215 -> 210.8 s, no editable 218 s source |

## 1. N-C1: pad bond, trim and bond proof
- **Adhesive.** Permatex Clear RTV Silicone Adhesive Sealant 80050 (3 oz tube).
  - Product page (https://www.permatex.com/products/gasketing/gasket-makers/permatex-clear-rtv-silicone-adhesive-sealant/, read 2026-12-05): "seals, bonds, repairs, mends, and secures glass, metal, plastics, fabric, vinyl, weather stripping"; "Clean and dry all surfaces"; "skins and becomes tack free in 1 hour. Allow 24 hours for full cure".
  - Cure type: acetoxy. SDS 80855, same product (https://www.permatex.com/wp-content/uploads/sds/EU%20English/80855_07.pdf, read 2026-12-05): odour "Acetic acid".
  - PETG is not named on the page, so the coupon peel (E3e) and the on-aircraft proof pull are the gate.
  - Price: $7.38 at SkyGeek (https://skygeek.com/permatex-clear-rtv-silicone-adhesive-sealant.html, read 2026-12-05).
  - BOM line **S2**: Amazon ship group ($0), flag U, because the Amazon / Zoro pages returned 404 / 403.
  - Alternative: Smooth-On Sil-Poxy. Its TDS (read 2026-12-05) names only "some plastics (urethane)", says to abrade and solvent-wipe, and gives 24 h full cure. No price was read.
- **BOM** (`python -I bom_a.py`):

  | Figure | Was | Now |
  |---|---|---|
  | Goods | 1,411.45 | 1,418.83 |
  | Spend | 1,634.95 | 1,643.09 |
  | Total | 1,983.42 | **1,991.56** |
  | Margin | 16.58 | **8.44** |

  Unverified lines: 19 of 58.
- **Manufacturing strategy.** `mfg_strategy_build.py` gained S2. The stale S1 row text (eBay / D-272) now says Zoro / D-274. `tools/check_mfg_strategy.py`: PASS (58 lines, goods 1,418.83, 13 scenarios).
- **MANUFACTURING-STRATEGY.md figures that change.** Not hand-edited; for the conductor:

  | Line | Was | Now |
  |---|---|---|
  | l.13 Spend | 1,634.95 | 1,643.09 |
  | l.15 Total / margin | 1,983.42 / 16.58 | 1,991.56 / 8.44 |
  | l.25 MVP goods / with tax and shipping | 947.88 / 1,118.87 | 955.26 / 1,127.00 |
  | l.29 MVP saving | 153.54 (1,634.95 - 1,481.41) | 153.55 (1,643.09 - 1,489.54) |
  | l.37 Second airframe increment | 447.44 / 556.42 | 454.82 / 564.56 |
  | l.77 Reserve margin | 16.58 of 1,983.42 | 8.44 of 1,991.56 |
  | l.110 / l.112 One aircraft, and MVP then finish: money left | 365.05 | 356.91 (348.47 + 8.44) |
  | l.113 / l.115 Two airframes | 2,191.37, over by 191.37 | 2,207.65, over by 207.65 |
  | json `later_lines` | 699.25 | 707.38 |

- **CLAUDE.md figures already stale.** These were stale before this change (D-274 had already moved them); the new values are below:

  | CLAUDE.md says | Now |
  |---|---|
  | BOM $1,997.65, margin $2.35 | 1,991.56 / 8.44 |
  | One aircraft leaves $350.82 | 356.91 |

- **Trim before bonding** (E3e, TP-10b 7b):
  1. Cut the four strips 3.6 mm square.
  2. Trim them on one layer of the stock double-sided foam tape (removable), aiming at 31 Hz. The tape adds compliance, so the bonded mount reads slightly higher.
  3. A coupon peel comes first: the silicone must tear before the bond lets go.
  4. Bond with S2 at the final section and cure 24 h.
  5. Tap once more. **The post-cure tap is the acceptance reading.**
- **Governing acceleration.**
  - FC + carrier: 31.02 g (`electrical.py` SB_MTOT_KG: FC 28 g + carrier 3.02 g).
  - Candidates:
    - Landing: 10.87 g rigid-body peak (`land_d272.txt`) x 2 for a step input on the 31 ms mount period = 213 m/s2.
    - Corrected low-rpm steady peak: 231 m/s2 (s4). With Q_M_SPIN_MIN 0.23 that rpm is only passed through during spin-up, so using it is conservative.
    - Flight limit: 30 m/s2.
  - **Governing value: 231 m/s2.** Load 0.03102 x 231 = 7.17 N; 3 x 7.17 = 21.5 N.
- **SUPERSEDED: the 22 N pull below was replaced (review 1 M2: 7 mm displacement proof; review 2 N1: 3 mm displacement proof per axis, no force criterion); see "Review fixes" at the end.**
- **Bond proof: 22 N, held 60 s.**
  - How: pull straight up from the carrier central plate (G02 load cell, AM-030).
  - When: before the safety loops go on and before first power-up.
  - Pass: no pad-end bond line lifts, and a re-tap reads within 3 % of the acceptance reading.
  - Pad stress at 22 N: 22 / (4 x 2.865^2 mm2) = 0.67 MPa (EST; the sheet's tensile strength was not read).
  - The stretch is large. The linear stiffness k = m w^2 = 0.03102 x (2 pi 32.5)^2 = 1,294 N/m would give about 17 mm, beyond the linear range. So the pull is stopped at 22 N or at the first visible peel.
- **Inspection interval:**
  - every flight day: look at the 8 bond lines and both loops;
  - every 5 flights, and after a hard landing or crash: 7b re-tap;
  - after any re-bond: cure, tap and proof pull again.

## 2. N-M1: FC screws
- E3a now clamps the FC to the carrier only: board, 2 mm spacers, carrier plate, M2 thin nuts under the plate. It states that the screws never reach the wing bosses or posts.
- Added check: "Carrier moves freely on the pads after the screws are tight": press each corner; it springs back and touches nothing; both loops stay slack.
- Other places fixed:
  - `a_assembly_plan.py` E3a caption (was "M2 x 25 ... into the nuts");
  - `electrical.py` HWC-003 label (soft-mount text);
  - AVN-010 print text in `a_build_steps.py` and the `make_build_guide_a.py` note. These said "hex pockets in the FC bosses", but the CAD cuts no pockets with the soft mount (`electrical.py` l.1300: `[] if FC_SOFT`).

## 3. N-C1 (b): secondary retention (tether)
- **Choice: two non-conductive glass-yarn loops.**
  - Each loop is 8 yarns pulled from a style 1080 glass-cloth offcut (BOM T3).
  - Each is closed by a 15 mm overlap wetted with epoxy (T4); the rest stays dry and limp.
  - One loop per diagonal corner (inboard-front and outboard-aft post), round the carrier arm just inboard of its wedge and round the post below its pad.
- **Why not copper (coordinator question).**
  - The first draft used bare tinned strands from a W07 ETFE offcut, only because it was the strongest filament found in the BOM.
  - That puts a bare conductor beside the FC, its pads and the carbon carrier. No stated reason outweighs that short-circuit risk, so it was switched.
  - **The BOM has no lacing cord, thread or Kevlar.** BOM-A.csv was searched for cord, thread, string, Kevlar, aramid and lacing. The only hit is R13, a 0.5 mm silicone cord: about 0.2 mm2 at a few MPa, roughly 1-2 N (EST), too weak.
  - Glass yarn from the T3 offcut is the non-conductive stock that is strong enough.
- **Strength (EST).**
  - Style 1080 yarn is about 11 tex. At about 0.4 N/tex (EST, a generic E-glass yarn tenacity; no data sheet read) that is about 4.5 N per yarn.
  - Per loop: 2 legs x 8 yarns x 4.5 N x 0.5 (edge / abrasion knockdown, EST) = about 36 N.
  - Two loops: about 72 N, about 10 times the 7.17 N governing load.
  - Unverified: the proof pull is not applied to the loops.
- **Slack: 10 mm.** Each loop is tied round a 10 mm spacer.
- **Travel it must clear:**

  | Case | Travel |
  |---|---|
  | Governing point: 231 / (2 pi 36.25)^2 | 4.5 mm |
  | Same load at the 29.3 Hz band floor (bound): 231 / (2 pi 29.3)^2 | 6.8 mm |
  | Landing at 32.5 Hz: 10.87 g x 0.235 mm/g | 2.6 mm quasi-static, 5.1 mm with x2 |
  | Landing at 29.3 Hz | 3.1 mm quasi-static, 6.3 mm with x2 |

  The 10 mm slack is larger than every case (worst 6.8 mm).
- **Cover clearance.** FC envelope top to cover is 6.4 mm (COV_ZH1 45.0 - FC_ENV_TOP 38.6 mm, `electrical.py`). With the old SPIN_MIN, a steady dwell at the 6.8 mm bound could bring the FC to the cover. Moving Q_M_SPIN_MIN (s4) makes that a transient only.
- **No stiffness inside the slack.** Dry glass yarn (filaments about 5-9 um) has negligible bending stiffness, and a slack loop adds no spring until it is taut. A re-tap after fitting must read within 3 % of the acceptance reading (E3e).
- **Mass: about 0.07 g.** That is 16 yarns x 0.1 m x 11 mg/m = 0.018 g, plus about 0.05 g of splice epoxy (EST). It is below the roll-up resolution and is not added to the mass table.
- **Where it is recorded:**
  - Not modelled in CAD: it is not a solid part.
  - Listed in build step E3e.
  - Listed in the `electrical.py` AVN-011 / AVN-007 edge note, with a `retention` entry (item, count 2, proof load, inspection).
  - Not in the wire inventory or EXPOSED-WIRING: it is not a conductor, and it sits under the bay cover.

## 4. N-M5: rotor speeds below the sweep
- **Operating points** (EST motor model, `T133_data/t135_lowrpm.py` -> `t135_lowrpm.txt`; actuator law from AP_MotorsMulticopter, read 2026-12-05):

  | Setting | Source | rpm at 14.8 / 16.8 V |
  |---|---|---|
  | Q_M_SPIN_ARM 0.10 | default (`AP_MOTORS_SPIN_ARM_DEFAULT`); now explicit in A.param | 1,236 / 1,406 |
  | Q_M_SPIN_MIN 0.15 (old) | A.param l.69 (old) | 1,861 / 2,112 |
  | Q_M_SPIN_MIN 0.23 (new) | A.param | 2,842 / 3,217 |
  | FW THR_MIN 10 % through the thrust curve (EXPO 0.55) | A.param | 3,606 / 4,076 at 0.15; 4,378 / 4,941 at 0.23 |
  | Hover throttle_out 0.42 / 0.50 | Q_M_THST_HOVER | 6,995-7,866 / 7,619-8,565 |

- **Sanity check (coordinator item 1): error found.**
  - `prop_a.prop(n)` clamps n to the 5,000 rpm APC row (`prop_a.py` l.21).
  - So `t089_fvib.thrust_static` returns 2.49 N at every rpm below 5,000.
  - The 2P force (0.05 x thrust) was therefore overstated by (5,000 / n)^2: x5.2 at 2,200 rpm, x21 at 1,100 rpm.
- **What that artefact produced, now withdrawn:**
  - the 1,000-1,200 rpm peaks of 125-414 m/s2 in `t135_env.txt`;
  - **the T-133 spin-up figure "88.9-208 m/s2 at 1,025 rpm"** (`T133_screen.md` l.589, `spinup_d30.txt`), which was 2P at 34 Hz on the mount;
  - the audit's "about 92 m/s2".
- **Corrected run.** `t135_env2.py` (thrust x (n/5,000)^2 below 5,000) gives at most **13.9 m/s2 over 1,000-1,275 rpm**.
- **What survives: the 1P unbalance, which is real.** Hand check (`t135_handcheck.py`) at 2,175 rpm, case nominal / al6061 / pad nom / nom, fly stop, D30 zeta 0.035 x1.1 (mount at 35.8 Hz):
  1. Unbalance force m e w^2 = 1e-6 kg m x 227.8^2 = **0.0519 N per rotor** (1.0 g mm, `t089_fvib.UUN`).
  2. Structural mode 8 at **36.34 Hz** (1P is 36.25 Hz): rotor participation g1 4.40 kg^-1 (4 rotors, worst phase). Structural amplification w^2 h = 90 (zeta 0.5 % EST, Q about 100). Base acceleration at the FC post: 7.1 m/s2 (x) + 6.3 m/s2 (z).
  3. Mount transmissibility x13.1 (Q = 1/(2 x 0.035) = 14.3) gives 177 m/s2 at the FC from this mode.
  4. Modes 9 (37.6 Hz), 7 and 6 add 39 + 8 + 4, for a total of **231 m/s2**.
- **How to read it.** It is a double resonance: the 1P line sits on a lightly damped structural mode AND on the mount. It is conservative (four rotors in worst phase, axes summed, 0.5 % structural damping EST; T-089 assumed 0.3-1 %), but it is not an error. On the same row at 1,950 rpm (32.5 Hz) the response is only 14.8 m/s2.
- **Corrected envelope** over the bench-band rows, 4 cases, both stops (`t135_env2.txt`):

  | rpm | Max FC response, m/s2 |
  |---|---|
  | 1,000-1,275 | 13.9 |
  | 1,300-1,500 | 2.4 |
  | 1,600-1,700 | 22.2 |
  | **1,725-2,600** | **231 (at 2,175)** |
  | 2,700-4,800 | 7.7 |
  | 4,350-4,950 | 12.9 |
  | 5,000-6,000 | 25.4 (at 5,250) |

- **Decision (applied to A.param, reason in the comment).**
  - **Q_M_SPIN_MIN 0.15 -> 0.23.** Minimum flight rpm becomes **2,842-3,217**, inside the quiet 2,700-4,800 window, with at most **6.6 m/s2** over 2,825-3,225 rpm. This holds at both voltages and for every bench-band row.
  - **Q_M_SPIN_ARM 0.10**, kept and now written explicitly: 1,236-1,406 rpm, at most **8.0 m/s2** over 1,225-1,425 rpm.
- **Checks on the new value:**
  - ArduPilot range: 0.0-0.25, and SPIN_MIN should be higher than SPIN_ARM (https://ardupilot.org/plane/docs/parameters.html, Q_M_SPIN_MIN, read 2026-12-05). 0.23 is inside the range and 0.13 above SPIN_ARM.
  - Copter guide (https://ardupilot.org/copter/docs/set-motor-range.html, read 2026-12-05): at least 0.03 above SPIN_ARM, and a high value "reduces the lower range of the motors which reduces control".
  - Thrust at spin-min: 4 motors give **3.21-4.12 N = 17-22 % of the 19.0 N weight** (n^2 below the 5,000 rpm row, x0.93).
  - Landing detection: the QuadPlane land detector needs the motors at their lower limit (`motors->limit.throttle_lower`, `motor_at_lower_limit`) and a steady height for the timeout (ArduPlane quadplane.cpp `land_detector`, https://raw.githubusercontent.com/ArduPilot/ardupilot/master/ArduPlane/quadplane.cpp, read 2026-12-05). A floor at 17-22 % of weight is well below hover, so on the ground the throttle still reaches the lower limit and the detector can trigger.
  - Descent authority: the floor still allows a downward acceleration of about 0.8 g.
  - The 1,725-2,600 rpm band is now crossed only during spin-up.
- **SITL was not re-run with 0.23.** The D-274 SITL claims used 0.15; the conductor decides whether to re-run.
- **TP-10b 7b** now lists both parameters as a pre-hover check, with an FFT of the armed-idle and spin-min IMU log.
- **A-P10 (b) coverage (information; the conductor decides).**
  - Not covered by the A-P10 (b) claim as written, because the analysed sweep starts at 6,025 rpm:
    - the 5,000-6,000 rpm band, at most 25.4 m/s2;
    - fixed-wing idle (4,378-4,941 rpm with SPIN_MIN 0.23), at most 12.9 m/s2.
  - Both are below 30 m/s2.
  - Recommendation: start the sweep at armed idle (about 1,200 rpm) with the corrected 2P thrust law, and exclude only the spin-up transit band 1,725-2,600 rpm, which the Q_M_SPIN_MIN rule now keeps out of steady flight.

## 5. N-M2: motor cup print
- **Repo criterion.** Cup utilisation = p1 x factor / 20 MPa must be <= 1.0. Flight cases use factor KP 2.156; the strike case uses 1.0.
  - Sources: `structures/fea_arm.py` l.99 `ALLOW['petg'] = 20.0` and l.803 `u = p1 * fp / ALLOW['petg']`; `T115_cup_fea.md` l.37 and l.124.
  - D-272 accepted the cup at S2 strike utilisation **0.66** (13.28 / 20 MPa), flight F2 0.36.
- **Basis of the allowable.** 20 MPa is `ASM-A-PETG-ALLOW` (`proofs/claims_a0_base.py` l.96): "Printed PETG ... carries 20 MPa in the layer plane". It is EST and UNVERIFIED, with no coupon. **It carries no stated print or infill knockdown, for any print.** The only print-direction allowance is the interlayer value, 9.5 MPa (utilisation 0.63 with the sleeve vertical).
- **Model basis.** `fea_arm.py` l.620 meshes the cup as solid isotropic PETG (`D_iso`, E 2.1 GPa). The result is **valid for a solid print only**; nothing lighter is analysed.
- **Specification.** CGE-003 is printed **SOLID: 100 % infill (rectilinear), 4 perimeters, 0.2 mm layers**, sleeve vertical (D-272 orientation). Each cup is weighed: 14.96 g CAD, reject below 14.2 g.
  - Mass: CAD volume 11,782.25 mm3 x 1.27 g/cm3 = **14.96 g**. Voxel check: 15.04 g (`T135_data/t135_cup_mass.py`). Was 11.58 g on the T-077 class-S basis.
- **Files changed:**
  - `a_build_steps.py` B0i: make, fab, check and callouts;
  - `make_build_guide_a.py`: CGE-003 note;
  - `printed_mass.json`: CGE-003-* 11.58 -> 14.96 g;
  - `wing.py`: label fixed. The 4.3 g there is a placeholder; the roll-up reads printed_mass.json.
- **Roll-up** (`sitl/cad_mass.py`):

  | Figure | Was | Now |
  |---|---|---|
  | Basic mass | 1.68857 kg | 1.70209 kg (+13.52 g) |
  | CG x (CAD) | 23.11 mm | 22.27 mm |
  | CG y | -3.63 mm | -3.60 mm |
  | CG z | 6.90 mm | 6.84 mm |

  Proof-chain consequences: s8.
- **Offsetting subtracts already in the repo.** Listed only, NOT applied. Sources: `T115_mass_options.md` s1 / s2.

  | Candidate | Saving | Condition |
  |---|---|---|
  | O4: cup sleeve and web mouth 25 -> 20 mm | 5.7 g at the 11.6 g basis, about 7.1 g solid (EST x1.30) | needs the cup FEA re-run |
  | O5: web extension cut to a keel | 1.8 g, about 2.3 g solid | needs FEA |
  | O6: sleeve OD 15.8 -> 14.4 mm | about 0.8 g net, about 1.0 g solid | needs FEA |
  | X-mount PRP-006 | 36.8 g ("CALC, aluminium EST") may be double counted with the 67.5 g motor page weight | weigh on arrival |

  - O1 and O2 are already taken (D-272); O3 and O7 were rejected (S2 utilisation 1.29).
  - The lead strips WNG-007 (2 x 10.0 g) are elevon flutter balance, not CG ballast, so they are not a candidate.
  - O4 + O5 + O6 come to about 10.4 g, short of the 13.5 g added.

## 6. Minors
- **BUILD-GUIDE weigh-in source.** The D-272 text was already corrected in source (1.934 kg / 27.76 mm, `make_build_guide_a.py` l.341-342). It is now moved to the T-135 values:
  - mass 1.949 kg;
  - flying CG 26.87 mm;
  - pack shift 4.0 mm.

  Same edit in `a_build_steps.py` l.860 / l.864.
- **Cruise 218 vs 215 s.** The proof chain gives **CL-A-CRUISE-AVAIL 215 s** at HEAD (1.934 kg, CHAIN.md) and **210.8 s** after the solid cups (1.949 kg). No editable source in `redesign/qp/A` says 218 s. It appears only in the following, all for the conductor:
  - CLAUDE.md l.38 ("cruise 218 s vs 201.6 s");
  - README.md l.25;
  - `docs/session-state.md`;
  - audit files.
- **For the conductor (files I must not edit, or status lines that the gates and refresh regenerate):**
  - **CLAUDE.md l.38**, stale figures and their new values:

    | CLAUDE.md says | Now |
    |---|---|
    | predicted 1.934 kg | 1.949 kg |
    | CG about 27.8 mm | 26.87 mm |
    | 1.3 Vs 17.99 | 18.06, FAILS |
    | cruise 218 s | 210.8 s |
    | BOM $1,997.65, margin $2.35 | 1,991.56 / 8.44 |
    | reserve $350.82 | 356.91 |
    | 1 claim FAILS (CL-A-VIB-FC) | CL-A-VIB-FC passes since D-274; CL-A-STALL-PRED now FAILS |

  - **README.md l.25**: same figures.
  - **docs/task-ledger.md**: rows quoting "88.9-208 m/s2" or "about 92 m/s2" (T-133). These are now withdrawn (s4).
  - **"VERIFIED 0 means no physical test yet"** wording: not found in any `redesign/qp/A` source I edit; left to the conductor.

## 7. Offsets for the CL-A-STALL-PRED failure (listed, NOT applied; the conductor decides)
- **What is needed.**
  - 1.3 Vs scales with sqrt(m). To bring 18.06 m/s down to 18.00 m/s, the predicted mass must fall to 1.949 x (18 / 18.06)^2 = **1.936 kg**, i.e. **-13.0 g predicted**.
  - In CAD basic mass that is about -11.7 g. The growth ratio from this change is 15.0 g predicted per 13.52 g basic, x1.11.

| # | Candidate | Basic g (EST) | Source | Cost / what it puts at risk |
|---|---|---|---|---|
| 1 | **Lighter analysed cup print**: back to the T-077 class-S basis (4 perimeters / 5 top-bottom / 40 % infill), 11.58 g | **-13.5** (covers it alone) | `T135_data/t135_cup_mass.py`; `T115_cup_fea.md` | Needs the cup FEA re-run with an infill model (shell plus effective-modulus core, or explicit infill), AND a print / layer knockdown on the 20 MPa allowable from a coupon (tensile and interlayer coupons of the class-S print; no new equipment, G02 lever rig). The solid cup's S2 strike util is 0.66, so a print with a knockdown above about 0.66 could pass. Today there is no data either way. Risk: cup strike / interlayer (CL-A-MS-CUP-*). |
| 2 | Cup geometry trims O4 + O5 + O6: sleeve and web mouth 25 -> 20 mm, web keel, sleeve OD 15.8 -> 14.4 | **-10.4** (7.1 + 2.3 + 1.0 at solid density) | `T115_mass_options.md` s1 (grams there at the 11.6 g basis, x1.30 for solid) | Each needs the cup FEA re-run (`structures/fea_arm.py`, converged 0.08 mm mesh, S2 strike and interlayer). O4 also shortens the bond (CL-A-MS-CUP-BOND MS +1.14). Alone it does not reach 11.7 g. |
| 3 | Partial-infill cup with solid walls only where the FEA peaks (sleeve-to-collar step, plate root) | -3 to -8 (not computed) | — | Needs a region-wise print model and the same FEA plus coupon as row 1 |
| 4 | X-mount PRP-006 possible double count (36.8 g for 4, "CALC, aluminium EST") | 0 to -36.8 | `T115_mass_options.md` s2; T083_report l.192 | Weigh a motor with and without its mount on arrival. Accounting only (no hardware change) and unknown until weighed. |
| 5 | Hardware lump HRD-001 27.87 g (frozen EST) | — | `T115_mass_options.md` s2 | A bottom-up fastener count may move it either way; no grams claimable now |
| 6 | Ballast / lead the 26.87 mm CG no longer needs | **0** | `wing.py` l.384 / l.965 | The only lead is WNG-007 (2 x 10.0 g), elevon flutter balance (D-187 v2, T-077 p8 flutter re-run), not CG ballast. The forward CG shift (27.76 -> 26.87 mm at the aft stop) moves toward the about 26 mm EST forward flying limit, so nothing can come off for CG. |
| 7 | D-272 / D-273 offsets not taken | 0 | CHANGE-LOG D-272 ("Offsets: ... splice 30 -> 20 mm (-1.0 g), bay cover 0.5 -> 0.4 mm"); T115 O3 / O7 | Both D-272 offsets are already taken. O3 (collar OD) and O7 (corner R) were rejected (S2 util 1.29). D-273 retired the mass gate and lists no further candidates. |
| 8 | Phase leads 18 -> 20 AWG; battery path 12 -> 14 AWG | -14.5; -8 | `T115_mass_options.md` s2 | Rejected there: Rm +10 mohm worsens cruise, and the battery pair lands on the FC soft-mount pads |

- **Cruise-speed alternative (A-P6 re-derivation).**
  - 1.3 Vs = 18.06 m/s, so the cruise speed would have to rise to **>= 18.06 m/s**; 18.1 m/s gives margin.
  - Cruise need: `CALC-A-CRUISE-NEED` with the params-A.json mission inputs gives 201.6 s at 18.0, 201.4 s at 18.06 and **201.3 s at 18.1 m/s** (the larger turn radius is offset by the higher speed).
  - Cruise available: the model holds cruise power at the 18 m/s reference (`cruise_w_ref`) and has no speed term. Bounding it by P proportional to V (induced plus parasitic mix) to P proportional to V^3 (parasitic only), both EST:
    - at 18.06 m/s: 210.1-208.7 s;
    - at **18.1 m/s: 209.6-207.3 s**, against 201.3 s.
  - Margin: +3 % to +4 %, from +5 %.
  - Also affected: CL-A-CRUISE-RADIUS (57.2 -> 57.8 m) and the fence bound. The SITL and flutter claims tied to 18 m/s (D-255) would need re-checking.
  - The A-P6 rule (CLmax >= 0.81 by TP-11, D-228) is unchanged by this: the measured stall still gates.

## 8. N-M4: throttle-tracking harmonic notch in the gain margin
- **Tracking law.** Source: `AP_Vehicle::update_throttle_notch` (AP_Vehicle.cpp) and `HarmonicNotchFilter::set_center_frequency`, ArduPilot master, read 2026-12-05.
  - Centre frequency: f = FREQ x sqrt(max(0, throttle_out) / REF).
  - Harmonic n sits at n f, with a floor of n x FREQ x FM_RAT (default 1.0).
  - Below the floor the centre is clamped, and the attenuation fades linearly to none at 0.25 x the floor.
  - Every harmonic uses the same Q, computed from FREQ and BW (NotchFilter `calculate_A_and_Q`).
  - ATT defaults to 40 dB (A.param does not set it).
- **Model.** Coded as `sitl/fu_cage.py` `hntch_bank()`, with `loop(notches=)` cascading the bank after the D-274 fixed notch and filters.
  - Values: Q 2.601 at 115 / 40; 115 / 230 Hz at throttle 0.42; 177.4 / 354.9 Hz at 1.0.
- **Run.** GM over all p3 rows plus the six D30b band rows, at throttle 0.42 / 0.50 / 0.75 / 1.00. Scripts: `T133_data/t135_gm.py` -> `t135_gm.json`, plus the `hntch` part of `t135_d30b.json`; table from `mk_t135.py` -> `t135_table.txt`.
  - The first attempt died of a MemoryError at the end. That was my second 18-worker run exceeding the commit limit. The rerun (3,920 s) writes per task to a `.jsonl`.
- **Result with the A.param values (BW 40, ATT 40, harmonics 1 + 2), over the band rows:**

  | GM vector (kd / nom / hi for pit, rll, yaw) | Values | Minimum |
  |---|---|---|
  | Nominal | [2.30, 2.23, 2.13, 2.41, 2.19, 2.03, 2.30, 2.09, 2.13] | 2.03 |
  | Modes -20 % | [3.59, 3.03, 2.23, 3.32, 2.52, **1.97**, 2.16, 2.30, 2.30] | 1.97 |
  | Modes +20 % | [2.68, 2.72, 3.38, 2.52, 2.44, 2.44, 2.09, 2.37, 2.41] | 2.09 |

  - The 1.97 is **roll, modes -20 %, at throttle 0.42**: D30 fly, lower / petg / pad *, hi, zeta 0.14 x0.9. At throttle 0.50 the same case gives 2.00.
  - Without INS_HNTCH the band minimum was 2.06 / 2.16 / 2.13 (p3).
  - **So the GM claim fails (1.97 < 2.0) once the harmonic notch is modelled.**
- **Filter screen** (filters only, gains unchanged; `t135_hscreen.py` at the limiting case). Roll GM at modes -20 % / nominal:

  | Variant | thr 0.42 | thr 0.50 | thr 1.00 |
  |---|---|---|---|
  | A.param: BW 40, ATT 40, H1+2 | 1.969 / 2.031 | 2.000 / 2.031 | 2.062 / 2.031 |
  | **BW 30** | **2.062 / 2.031** | 2.062 / 2.031 | 2.127 / 2.062 |
  | BW 20 | 2.127 / 2.062 | 2.127 / 2.062 | 2.193 / 2.094 |
  | ATT 30 | 1.969 / 2.031 | 2.000 / 2.031 | 2.094 / 2.031 |
  | ATT 20 | 2.000 / 2.031 | 2.031 / 2.031 | 2.094 / 2.062 |
  | Harmonic 1 only | 2.062 / 2.031 | 2.094 / 2.062 | 2.160 / 2.062 |
  | FREQ 125 | 2.031 / 2.031 | 2.031 / 2.031 | 2.094 / 2.062 |
  | No HNTCH | 2.297 / 2.127 | (same) | (same) |

  - **Chosen: INS_HNTCH_BW 40 -> 30**: the smallest change that clears 2.0 at that case. It is a narrower notch (Q 2.60 -> about 3.5) and still tracks 1P.
  - BW 20 would leave less width for throttle-reference tracking error (MODE 1, no rpm telemetry), so it was not taken.
  - Full re-run with BW 30 over every band row and the six D30b rows: `t135_gm.py` with T135_BW=30 -> `t135_gm_bw30.json`.

- **BW 30 result** (`t135_gm_bw30.json`, 432 tasks, 3,638 s; `t135_table_bw30.txt`). It covers every p3 row plus the six D30b rows, at four throttle points; the band rows and all rows give the same values:

  | GM vector (kd / nom / hi for pit, rll, yaw) | Values | Minimum |
  |---|---|---|
  | Nominal | [2.33, 2.23, 2.13, 2.48, 2.23, 2.03, 2.30, 2.09, 2.13] | **2.03** (roll, D30 x0.9 zeta 0.035, throttle 0.42) |
  | Modes -20 % | [4.39, 3.48, 2.56, 3.65, 2.68, 2.06, 2.19, 2.30, 2.33] | **2.06** |
  | Modes +20 % | [2.64, 2.64, 3.22, 2.52, 2.44, 2.41, 2.09, 2.37, 2.41] | **2.09** |

  - Per throttle: 2.031 at 0.42 and 0.50, 2.062 at 0.75 and 1.00. **All >= 2.0.**
  - Claims re-pointed: CL-A-VIB-GM 2.06 -> 2.03; CL-A-VIB-GM-SHIFT 2.13 -> 2.06.
  - The GM values are on a grid of about 1.5 % steps (2.000, 2.031, 2.062, ...), so 2.03 means the loop is stable at x2.03 and not at the next step.

## 9. Finish checks (2026-12-05)
- `python -I redesign/qp/A/make_build_guide_a.py`: exit 0 (2,774 lines, 77 steps).
- `check_build_guide_stock.py`: PASS.
- CAD fast import (`a_model`, `a_build_steps`): exit 0, 136 parts, cup 14.96 g.
- `tools/check_mfg_strategy.py`: PASS.
- `python -I redesign/qp/A/proofs/run_all.py`: **exit 1**.
  - Strict errors: **CL-A-STALL-PRED FAILS** (18.06 vs <= 18 m/s, margin -0.4 %), and A-P6 CL-A-STALL UNVERIFIED (as before).

**Claim values that changed (HEAD -> now):**

| Claim | HEAD | Now | Cause |
|---|---|---|---|
| CL-A-MASS-PRED | 1.934 kg | 1.949 kg | N-M2 |
| CL-A-MASS-GATE-ROOM / CL-A-WINDOW-MASS margin | +2 % | +1 % | N-M2 |
| CL-A-CG / CG-HI / CG-TRIM-FWD | 23.11 mm | 22.26 mm | N-M2 |
| CL-A-CG-TRIM-AFT (flying) | 27.75 mm | 26.87 mm | N-M2 |
| CL-A-SM | 9.75 % | 10.1 % | N-M2 |
| CL-A-CG-LATERAL | 3.628 mm | 3.599 mm | N-M2 |
| CL-A-TW-FRESH-PRED / TW-SAG-PRED | 2.36 / 1.872 | 2.342 / 1.858 | N-M2 |
| CL-A-WINDOW-PRED | 5.936 % | 5.548 % | N-M2 |
| CL-A-CRUISE-AVAIL | 215 s | 210.8 s | N-M2 |
| **CL-A-STALL-PRED** | 17.99 m/s (pass) | **18.06 m/s (FAILS)** | N-M2 |
| CL-A-VIB-FC | 29.79 | 25.26 m/s2 | N-M6 |
| CL-A-VIB-GM | 2.06 | 2.03 | N-M4 / N-M6 |
| CL-A-VIB-GM-SHIFT | 2.13 | 2.06 | N-M4 / N-M6 |
| CL-A-COST-TOTAL | 1,983 | 1,992 USD | N-C1 |

- **Stale stored values (not recomputed by run_all; conductor).** CL-A-LANDING-STROKE 19.96 mm, CL-A-PITCH-USE 0.55 and the SITL wind / roll claims come from sims at 1.934 kg and a 27.76 mm flying CG with Q_M_SPIN_MIN 0.15 and INS_HNTCH_BW 40.
  - The flying CG is now 26.87 mm, 0.87 mm from the about 26 mm EST forward flying limit, which is set by pitch use and landing stroke.
  - The landing stroke was 19.96 of 20 mm at 27.8 mm. A forward CG moved it toward failure (the forward stop fails), so **the landing stroke may now fail**.
  - Re-running the landing and SITL sims needs the conductor's approval (no sims without approval).
- **Not run (per brief):** tools/refresh.py and the 3-D gates (conductor). The CAD changes are text labels plus the cup mass in printed_mass.json; no geometry changed.

## Review fixes (T-135r, 2026-12-05; review `T135_review.md`)
- M1 (order): `cad/a_build_steps.py` E3e (line, check, fit sub-steps 2-3 and 5, checks), E3a (line, fit); `cad/a_assembly_plan.py` E3e and E3a captions (l.88, l.91); `TEST-PLAN-O4B.md` l.311 (7b "Order" sentence). The FC, spacers and E3a screws go on first; every tap is with the FC on; the final acceptance tap is the one after the E3a screws are in. 77 steps, ids unchanged.
- M2 (proof): `cad/a_build_steps.py` E3e tools, check and proof sub-step; `TEST-PLAN-O4B.md` l.311; `cad/amodel/electrical.py` l.1045 and the load_n of l.1046. 22 N pull replaced by a 7 mm displacement proof (x, y, z, 60 s each, stop at first peel). `REQUIREMENTS-A.md` and `make_build_guide_a.py` had no "22 N" text.
- M3: `proofs/claims_a1_flight.py` l.298 (CL-A-STALL-PRED how: FAILS, 18.06 m/s at 1.949 kg); `proofs/explain_a.py` l.333 same wording fixed.
- m1: `redesign/params/CHANGE-LOG.md` new last row "D-275 review fixes" (CLmax 0.75 correction); existing rows untouched.
- m2: `A.param` l.225 (BW 30) and l.239 (hntch bank is in the GM model); `sitl/fu_cage.py` l.56 same.
- m3: `proofs/gen_params_a.py` l.190-194, STALE prefix on lean_belly_5ms_deg, wind_ge85_s, cn_beta, wind_peak (no values changed).
- m4: "throttle points 0.42-1.00; below 0.42 (down to Q_M_SPIN_MIN 0.23), where the notch fades, is not run" added to `proofs/gen_params_a.py` gm notes, `proofs/claims_a2_struct.py` CL-A-VIB-GM how and `REQUIREMENTS-A.md` A-P10 (c).
- m5: note added in s4 (0.23 rows derived here, not stored).

### Review 2 fixes (T-135r2, 2026-12-05; review `T135_review2.md`)
- N1 / N6: proof 7 mm -> 3 mm per axis (about 4 x the quiet-flight travel 0.8 mm; pad strain about 29 % axial / 41 % shear at 3 mm, EST; 7 mm = 64 % / 90 %); "about 9 N" removed everywhere. `cad/a_build_steps.py` E3e (line, tools, check, proof sub-step), `TEST-PLAN-O4B.md` l.311, `cad/amodel/electrical.py` l.1045-1046; `a_assembly_plan.py` needed no 7 mm text.
- N2: one name, "bench acceptance tap" (post-cure tap with the E3a screws in; E3a repeats it only if a screw is refitted); TP-10b 7b on the finished, wired airframe is the "flight acceptance" and governs. `a_build_steps.py` E3e / E3a, `a_assembly_plan.py` l.88 and l.91, `TEST-PLAN-O4B.md` l.311.
- N3: bench acceptance tap stated as taken before the FC leads are soldered (E3b, E3h), so repeated as the flight acceptance; "as flown" removed from the bench taps (same files).
- N4: `proofs/explain_a.py` l.334 (and its twin) "17 m/s cruise" -> 18 m/s (D-255).
- N5: this section and the superseded pointer in s1. CHANGE-LOG row "D-275 review 2 fixes" appended.
