# T-115 / D-272 motor-cup FEA hot spot (STATUS FINAL, 2026-12-02)

Status: FINAL (2026-12-02). Web-end fix CUP_WEB_Y0 -0.025 applied in wing.py; converged result and print-orientation note in section FINAL below.

## Finding so far
1. fea_arm.py (`_cup`) does NOT draw the cup the way wing.py does. Differences found by reading both:
   - Plate: FEA has one plate x -12..-7, y -16.5..+16.5 (5 mm everywhere). CAD: web x -12..-7.8 (4.2 mm) over y -16.5..+3.5, cantilever x -12..-7 over y +3.5..+22.5.
   - Fillets: FEA calls `W.cup_fillet_loops()` with defaults (xf -7 mm, ro 9.6 mm: the stale typed radius), so the fillet prisms float 1.7 mm off the real 7.9 mm sleeve. CAD uses `cup_fillet_loops(xf=CUP_WEB_X, ro=CUP_RO)` (xf -7.8, ro 7.9, rho CUP_FIL 1 mm).
   - Collar: FEA collar y 3.5..8.0 (COL_L 4.5); CAD collar to y 20.5 plus 0.8 cap; FEA plate ends y +16.5, so the lead hole at y 18 cuts nothing.
   - The sleeve crest (x -7.9) is only 0.1 mm into the web face (x -7.8): in the CAD the sleeve joins the web through a near-tangent neck plus 1 mm fillets.
2. Mesh evidence the reported hot spot is a geometry artefact: at the old hot spot (-4.26, 279.73, 6.71; r 7.95, sleeve end y = R_M + 3.5) the elements have minimum edge 0.05 mm = the `e` = 0.05 mm overlap stub of the D-198 fillet prisms (sliver at the fillet tangent line). In the T115 mesh the local average edge is 0.456 mm and p99 stress is only 1.6 MPa against a 24.2 MPa peak (F1): a single-point spike.
3. CAD-faithful geometry (new script `structures/fea_arm_t115cup.py`, env `T115_GEOM=cad`, level 0, base mesh, 10x8 arm, same loads): cup PETG max principal F1 13.9, F2 14.4, S2 58.1, S3 22.0, S1 7.2 MPa (p99 1.3 / 1.4 / 6.0 / 3.8 / 0.8), at (-7.91, 279.75, -2.54): the neck under the sleeve end, in the web 0.5 mm below the web face, again min edge 0.028 mm. Utilisation at fea_arm's 20 MPa allowable x KP 2.156: F1 1.50, S2 2.90. Still above 1 on the base mesh; convergence not yet established.
   Old (as-run) geometry: F1 24.2, S2 116.8.
4. Result files: `structures/out_fea/*cupcad_base*`, earlier `*t115*`.

## Refinement ladder, CAD-faithful geometry (`T115_GEOM=cad`, level 0, hot-spot box on the neck; cup PETG max principal, MPa)
| Hot-spot cell (mm) | Elements | F1 | F2 | S2 | S3 |
|---|---|---|---|---|---|
| 0.45 (base) | 178,258 | 13.9 | 14.4 | 58.1 | 22.0 |
| 0.30 | 180,496 | 14.6 | 15.0 | 60.8 | 23.5 |
| 0.20 | 189,052 | 12.8 | 13.2 | 55.6 | 20.9 |
| 0.12 | 229,694 | 13.6 | 14.0 | 59.2 | 21.5 |
| 0.08 | 348,493 | 14.0 | 14.4 | 60.9 | 23.7 |

Verdict: NOT singular. The peak stays at about 14 MPa (F1) / 60 MPa (S2), scatter about 8 %, over a 4-fold change in cell size (a singular edge would roughly double per halving). It is a real concentration at the two ends of the sleeve-to-web neck (sleeve-end plane y = R_M + 3.5; (-7.91, -2.54) and (-5.14, 6.53) in z). The 99th-percentile stress is 1.3 -> 2.1 MPa. The 24 / 117 MPa of the as-run FEA came from the wrong geometry (item 1), not from refinement. The sliver (0.03-0.05 mm edges) is the D-198 e = 0.05 mm overlap of the fillet prisms; it did not set the converged value. Method for (a): Gauss-point exclusion profile (`structures/fea_arm_t115cup_post.py`, 0.12 mm mesh, hot spot (-5.14, 279.75, 6.53)): peak with points within R of the hot spot excluded, F1 13.6 (R 0), 12.3 (R 0.25 to 2.0 mm, flat: the other end of the neck, (-7.91, -2.54), carries the same level); S2 59.2 -> 51.4 flat. Peak outside a 2 mm sphere is within 10 % of the peak, i.e. a plateau, no 1/r^lambda growth towards the edge. Profile file `structures/out_fea/profile_cupcad_h0.12.json`.
Utilisation at fea_arm's rule (p1 x KP 2.156 / 20 MPa flight; strike x 1.0): F1 1.5, S2 2.9 (S3 1.2). FAIL with the real geometry and the 1 mm fillet.

## Modification trials (FEA copy only, base mesh 0.45 mm, scatter about 8 %; baseline F1 13.9 / S2 58.1 / S3 22.0)
| Trial | F1 | S2 | S3 | util F1 / S2 / S3 |
|---|---|---|---|---|
| CAD: fillet 1 mm, web face x -7.8 | 13.9 | 58.1 | 22.0 | 1.50 / 2.91 / 1.10 |
| fillet 1.5 mm | 4.0 | 16.4 | 16.2 | 0.43 / 0.82 / 0.81 |
| fillet 2 mm (`T115_FILR=2`) | 3.2 | 13.0 | 13.4 | 0.35 / 0.65 / 0.67 |
| fillet 3 mm | 2.2 | 10.4 | 11.5 | 0.24 / 0.52 / 0.58 |
| web face x -7.0 (4.2 -> 5.0 mm web, crest 0.9 mm into the web), fillet 1 mm | 3.2 | 16.6 | 14.5 | 0.35 / 0.83 / 0.73 |
| web face -7.0 + fillet 2 mm | 2.1 | 10.6 | 11.6 | 0.23 / 0.53 / 0.58 |
(util = p1 x factor / 20 MPa, factor 2.156 flight, 1.0 strike; 20 MPa = fea_arm ALLOW['petg'], not relaxed. The interlayer 9.5 MPa is not applied by fea_arm.)

Proposal (not applied; CAD untouched): the smallest tested change that passes everything is the sleeve-to-plate fillet 1 mm -> 2 mm (`wing.py CUP_FIL` 0.001 -> 0.002; `cup_fillet_loops`, `cup_chord_loop`, `cup_web_loop` all default to it), with no change to the web, wall or mass-critical dimensions. Fillet 1.5 mm also passes (S2 0.82, S3 0.81, about 18 % margin, the smallest value tested that passes; 1.0-1.5 mm not scanned finer); 2 mm gives more margin (S2 0.65) and is the proposal. Alternative with no fillet change: web face to x -7.0 (CUP_WEB_X -0.0078 -> -0.0070), passes with S2 0.83 (less margin) and adds about 0.8 mm x 33 x 20 mm of PETG (about 0.7 g per cup, EST). Caution: a fillet of 2 mm needs geometry checks in CAD (fillet prisms reach 2 mm onto plate and sleeve; check the lead-collar web and the M2.5/M3 bolt clearance at r 17 diagonals) and a rerun of fea_arm.py with the CAD fillet radius and the web/cantilever geometry above (the shipped fea_arm.py `_cup` must itself be corrected: plate, collar length, fillet arguments).

## Caveats
FEA copy keeps the old bolt pattern (M2.5 on 19x16, RBE3 at base r 13); the CAD now has an X-mount M3 pattern at r 17. Trials are single base-mesh runs. No limit was relaxed, no CAD file edited.


## Update 2 (after CUP_FIL 0.002 applied in wing.py and the CAD cup ported into structures/fea_arm.py)
fea_arm.py `_cup` now draws the cup as wing.py does (web, cantilever, collar, fillet prisms with CUP_FIL, X-mount M3 holes at r 17, X-mount bars 7 x 41 mm as the front load path, nyloc nut annuli behind); new options `--hsc x,y,z,half[;...] --hsv cell` for the hot-spot cell. Tags `_d272base`, `_d272`, `_d272s*` in out_fea.
Base mesh with CUP_FIL 2 mm: cup p1 F1 3.9, S2 15.6, S3 12.9 MPa (util .42 / .78 / .64); whole arm max util F1 .61, F2 .67, S1 .85, S2 .90.
SECOND hot spot, found when the base-mesh S3 spot was refined: the web END at y = R_M - 16.5, where the web end face meets the sleeve (a sharp inside corner; the fillet prisms stop flat at that face; the CAD has the same junction). Ladder (single 1.2 mm box at (-4.0, -16.5, 6.9), peak of the whole cup, MPa):
| cell (mm) | elements | F1 | S2 | S3 |
|---|---|---|---|---|
| 0.45 (base) | 189,553 | 3.9 (other spot) | 15.6 (other spot) | 12.9 |
| 0.30 | 190,917 | 3.6 | 16.2 | 18.0 |
| 0.20 | 195,136 | 3.6 | 15.6 | 21.6 |
| 0.12 | 215,279 | 4.4 | 21.1 | 26.8 |
| 0.08 | 271,958 | 5.4 | 26.0 | 33.6 |
| 0.05 | not run (RAM exhausted, stopped) | | | |
Monotone, no convergence (S3 grows about as h^-0.5, the 90 degree inside-corner order): SINGULAR. A peak there has no meaning; the geometry must be fixed (web-end blend), not the limit. Record kept as the singular-corner ladder.
Next: web-end fix in wing.py + mirrored in fea_arm.py, converged at 0.3 / 0.2 / 0.12 mm, interlayer check, run_all.


## FINAL: web-end fix and converged result
Fix (applied in `cad/amodel/wing.py`, new constant `CUP_WEB_Y0 = -0.025`, was an implicit -0.0165): the cup web and its two arm-side fillet prisms now run to the sleeve mouth (y -25), so the web end face is flush with the sleeve end face and the sharp web-end inside corner (singular, ladder above) is gone. Chosen because it needs no new feature type (one number, same prisms, same fillet CUP_FIL = 2 mm). `fea_arm.py` reads the same constant (`CUPW_Y0`; `--web-y0` trial override). Mass: print-basis (T-077 method, `T115_impl_data/t115_printed_mass.py CGE-003`) 11.57 g per cup against the listed 10.48 g: +1.09 g per cup, +4.4 g for four (includes the 2 mm fillet). `printed_mass.json`, `cad_mass.json` and the BOM mass were NOT updated by me (not my files; the conductor should regenerate).
Not tested: narrower keel, a taper (the flush extension passed, so the smaller-change search stopped).

Converged ladder with the web to y -25 (cup PETG max principal, MPa, whole cup; second box at the sleeve-end step):
| cell (mm) | elements | F1 | F2 | S2 | S3 | S1 |
|---|---|---|---|---|---|---|
| 0.30 | 200,167 | 2.4 | 2.5 | 9.7 | 7.4 | 1.7 |
| 0.20 | 212,284 | 2.5 | 2.5 | 10.0 | 6.9 | 1.8 |
| 0.12 | 272,538 | 2.8 | 2.8 | 11.2 | 7.1 | 1.8 |
| 0.08 (single box at the step) | 274,440 | 3.4 | 3.5 | 14.0 | 7.4 | 1.9 |
Convergence: 0.2 -> 0.12 mm changes F1 and S2 by +12 %, S3 by +3 % (criterion 10 %: F1/S2 just miss it). The growing spot is the sleeve-to-collar step at y = R_M + 3.5 ((-4.4, 3.5, 7.7), 0.9 mm step from r 7.9 to 7.0, a mild inside corner, still rising at 0.08 mm: F1 3.4, S2 14.0). Reported honestly as NOT strictly converged there; the margin covers it (utilisation below).
Utilisation (20 MPa; flight cases x KP 2.156, strike x 1.0), at 0.12 mm / at 0.08 mm:
| case | 0.12 mm | 0.08 mm |
|---|---|---|
| F1 | 0.30 | 0.37 |
| F2 | 0.30 | 0.38 |
| S2 (strike, ground) | 0.56 | 0.70 |
| S3 (blade stop, ground) | 0.36 | 0.37 |
| S1 | 0.09 | 0.10 |
All cup rows pass; even a doubling of the F1/S2 peak stays under 1.0. Whole-arm utilisation (base mesh with the 2 mm fillet, web at -16.5, before the web fix): F1 0.61, F2 0.67, S1 0.85, S2 0.90 (CFRP tube root, unchanged by the cup change). Equilibrium error below 2e-10, solver residual about 1e-8 on every run.

Interlayer 9.5 MPa (information; `structures/fea_arm_cup_ilay.py`, 0.12 mm mesh, corrected Voigt order, peak principal reproduces 2.76 / 11.2 / 7.09 MPa): the peak principal direction is 20 degrees from the plate normal and 70 degrees from the arm axis. Normal stress on the plate-normal axis (layer normal if printed plate-flat, the "shaft axis up" orientation of arm_cup_checks.md): flight F1 2.5 MPa (x 2.156 = 5.3), S2 10.1 MPa at the neck peak (7.5 outside a 1 mm sphere), S3 4.2 MPa. Normal stress on the arm axis (layer normal if the cup is printed sleeve-up): F1 1.5, S2 6.0, S3 4.7 MPa. So plate-flat printing gives S2 10.1 / 9.5 = 1.06 at the neck peak (0.79 outside 1 mm), flight 0.55: a print-orientation note IS needed: print the cup with the arm (sleeve) axis vertical, or accept a 6 % interlayer shortfall in the 30 N ground strike S2 (EST load and EST allowable, no coupon yet). Sleeve-up gives S2 0.63. Not a flight-case issue.

Other consumers: params / claims (`gen_params_a.py`, `claims_a0_base.py`, `claims_a2_struct.py`) read only the ALLOW constants from fea_arm.py (unchanged), not its results, so nothing there needed an update. `python -I redesign/qp/A/proofs/run_all.py`: exit 0, fails 0 (same four non-numeric-limit warnings as before; the stored cad_mass.json was not regenerated, so the +4.4 g cup mass is not in it). `fea_arm.py` outputs regenerated under tags `_d272*` (out_fea); the Explorer figure script (`fea_arm_figs.py --tag current_d272wA0.12`) was not run. The old 24 / 117 MPa and the earlier fillet-trial table above are superseded by this section.

Files: structures/fea_arm.py (ported cup, --hsc/--hsv/--web-y0), structures/fea_arm_t115cup.py and _post.py (study copies, superseded), structures/fea_arm_cup_ilay.py, structures/out_fea/*d272*, *cupcad*, cad/amodel/wing.py (CUP_WEB_Y0). Caveats: the M3 X-mount load path is modelled as two 7 x 41 mm bars bearing on the front face plus nut annuli (r 2.75, EST); loads, factors and allowables unchanged; no limit relaxed.

Conductor decision (D-272): print orientation changed to sleeve (arm axis) vertical, motor plate standing as a wall: interlayer S2 0.63 (was 1.06 plate-flat), $0, no mass. Sources edited: cad/a_build_steps.py, make_build_guide_a.py, structures/arm_cup_checks.py (punching row already uses the worst-case interlayer allowable). Cup mass +4.4 g goes into cad_mass via tools/refresh.py.


## D-272 mass subtraction (O1+O3+O7), 2026-12-02

Edits: `electrical.py hrn_items()` splice allowance 30 -> 20 mm per strand (O1); `wing.py` new `CUP_COL_RO = 0.0062` (collar OD 14 -> 12.4 mm, 1.0 mm wall on the 10.2 mm bore; used by the collar tube, its end cap and the `cup_web_loop` rc default) (O3); `CUP_R` 6 -> 9 mm for the +y cantilever corners, new `CUP_R_WEB = 0.006` keeps the -y web corners at 6 mm (O7); `fea_arm.py` mirrors them (`COL_RO = W.CUP_COL_RO`, +y fillet edges `CUP_RC` = 9, web -y edges `CUP_RC_WEB` = 6). The CUP_FIL prisms, collar and lead hole still build (printed-mass voxelising and both FEA meshes built).
Edge distance (O7 check): bolt centres at r 17 on the diagonals = (12.02, 12.02) mm. The plate half-width is 16.5 mm, so the centre-to-edge distance is 4.48 mm on the straight z edge, for R = 6 and R = 9 alike (the bolt at y 12.02 is outside the corner zone y > 22.5 - R = 13.5; the corner arc centre (13.5, 7.5) lies 4.76 mm from the bolt, nearest-boundary point is the straight edge). So the 6 mm (2 d) criterion is NOT met (4.48 mm = 1.3 d), but it was not met before and R = 9 does not change it; no radius changes it (that distance is set by the 16.5 mm half-width and the r 17 circle). R = 9 kept. Flagged for the conductor.

Mass: `t115_printed_mass.py CGE-003` 11.57 -> 10.90 g per cup (-0.67 g, -2.68 g for four) written to `printed_mass.json`. `refresh.py --only cad_mass`: mass_basic_kg 1.693578 -> 1.689798 (-3.78 g incl. O1 about 1.0 g). Requirement (<= 1.68905 kg) NOT met: 0.75 g short (needs -4.53 g).

Cup FEA (level 0, variant current, 0.12 mm cell; max principal in the cup, MPa; whole cup = two 0.12 mm boxes at the web end/sleeve mouth `-4.0,-25,6.9,1.5` and at the step `-4.5,3.46,7.9,1.5`, tag `_d272bW`; step run = one box `-4.37,3.46,7.72,1.2`, tag `_d272bS`):
| run | F1 | F2 | S2 | S3 | S1 | util F1 / S2 / S3 (20 MPa; F x 2.156) |
|---|---|---|---|---|---|---|
| FINAL 0.12 (before) | 2.8 | 2.8 | 11.2 | 7.1 | 1.8 | 0.30 / 0.56 / 0.36 |
| whole cup, `_d272bW` | 6.21 | 6.39 | 25.7 | 8.78 | 3.80 | 0.67 / 1.29 / 0.44 |
| step box, `_d272bS` | 6.20 | 6.37 | 25.65 | 11.98 | 3.79 | 0.67 / 1.28 / 0.60 |
Result: FAIL. S2 utilisation 1.28-1.29 (> 1.0) and the F1 / S2 peaks grew +120 % (limit 15 %). The peak is no longer the spot at (-4.4, 3.5, 7.7): it sits at (-8.63, y_rel 3.5, -4.15) (F1, F2, S2, S1), on the y = +3.5 plane where the cantilever plate meets the web end / collar start, outside both 0.12 mm boxes, so it was solved on the coarse base cell and is not converged (a refinement there was not run; not tuned, per brief). S3 peak moved to (-4.55..-4.61, 3.5, 6.6) (8.8 / 12.0 MPa). Whole-arm utilisation unchanged: F1 0.67, F2 0.69, S1 0.85 (CFRP root); S2 whole-arm figure is the cup 1.28-1.29.

Cup checks: `arm_cup_checks.py` exit 0, 33 PASS rows, rest INFO/FLAG (the existing screw-head FLAG), no FAIL. (It does not read the FEA.)
Proofs: `run_all.py` exit 1; CL-A-STALL-PRED 18 m/s, margin +0%; the only failure is CL-A-ASSY-PARTS 131 vs >= 134 (stale count, expected). First run_all attempt failed on a missing `cad/out/report.json` while another session was running collide_a.py; rerun after it appeared.
Not run: 3-D gates, refresh beyond cad_mass. printed_mass.json and cad_mass.json are updated; arm_cup_checks.md was rewritten by its script.

## Conductor decision after the O1+O3+O7 trial (D-272)
O3 (collar OD 14 -> 12.4) and/or O7 (corner R 9) raised S2 to util 1.29 at the step: both REVERTED (wing.py CUP_COL_RO 0.0070, CUP_R 0.006), so the cup is the FINAL geometry above (fea_arm.py reads the same constants). Kept O1 (splice allowance 20 mm, -1.0 g). Added O2: bay cover AVN-008 COV_T 0.5 -> 0.4 mm (electrical.py), printed mass 18.27 -> 14.60 g (t115_printed_mass.py). Basic CAD mass 1.688808 kg -> predicted 1.9351 kg -> 1.3 Vs 17.999 m/s vs 18.00 (pass, margin about 0 %, as before E2: 17.996). O7 edge-distance note stands for the existing cup: M3 bolt centre to plate edge 4.48 mm (< 2D = 6 mm guideline), unchanged since D-197; bolt pull-through / bearing rows in arm_cup_checks pass.

## Review M1 response: sleeve-to-collar transition (2026-12-03, conductor; supersedes the "step" convergence text and the "doubling" sentence above)
Reviewer (T115_review.md M1) was right: the step spot grew about h^-0.5 (S2 11.2 -> 14.0 MPa at 0.12 -> 0.08 mm), the same evidence that marks the web end as singular. Located by rotating the peak back through the 17 deg cant: cup-frame (x -5.95, z 5.73, y 3.5), on the 2 mm collar-web fillet surface where the end face of the sleeve-side fillet prisms (sized for r 7.9 and the web face x -7.8) meets the collar-side web fillet (sized for r 7.0 and the plate face x -7.0): a 90 deg re-entrant edge along the whole web profile. A first trial, a 0.8 mm ring fillet round the collar only (tag `_d272f*`), missed it (S2 11.0 / 13.2 at 0.12 / 0.08 mm, still growing): not kept.
Fix (wing.py `CUP_STEP_L = 0.0015`, `cup_step_loft_sections()`, `cup_step_cone_profile()`; fea_arm.py `_cup` uses the same functions): a 1.5 mm ruled loft from the sleeve-side web section to the collar-side web section plus a solid cone ring r 7.9 -> 7.0 under it, so the change of section is a 31 deg slope with no re-entrant edge. Mass +0.01 g per cup (t115_printed_mass.py CGE-003: 11.58 g; printed_mass.json updated).
Ladder (level 0, current variant, max principal in the cup, MPa; boxes `-4.0,-25,6.9,1.5` (web end) and `-4.5,4.2,7.6,1.8`; 0.08 = one box `-4.5,4.2,7.6,1.6`; tags `_d272gW20`, `_d272gW12`, `_d272gS08`):
| cell (mm) | elements | F1 | F2 | S2 | S3 | S1 |
|---|---|---|---|---|---|---|
| 0.20 | 221,227 | 3.38 | 3.51 | 13.09 | 10.32 | 1.82 |
| 0.12 | 315,178 | 3.47 | 3.57 | 14.33 | 7.16 | 1.87 |
| 0.08 | 403,236 | 3.22 | 3.32 | 13.28 | 6.56 | 1.79 |
Convergence: 0.12 -> 0.08 mm: S2 -7 %, F1 -7 % (criterion 10 %), no longer growing; peak at (-4.45, y 3.47, 7.82), the convex start of the slope. (S3 at 0.20 peaked at the slope on the coarse base cell; 7.2 / 6.6 at the finer cells, at the sleeve mouth.)
Utilisation (20 MPa; flight x KP 2.156, strike x 1.0), at 0.08 mm: F1 3.22 x 2.156 / 20 = 0.35; F2 0.36; S2 13.28 / 20 = 0.66; S3 0.36 (0.12 mm value 7.16); S1 0.09. All cup rows pass on a converged peak. Whole-arm utilisation unchanged (F1 0.61, F2 0.67, S1 0.85, S2 0.90, CFRP root).
Interlayer (sleeve-up print, arm-axis normal): not re-run with the loft; scaled from the earlier 6.0 MPa at S2 11.2 by the peak ratio 13.28 / 11.2: about 7.1 MPa / 9.5 = 0.75 (EST). Plate-flat stays excluded.
The sentence "even a doubling of the F1/S2 peak stays under 1.0" above is withdrawn (false for S2, M1).
