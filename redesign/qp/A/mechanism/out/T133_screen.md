# T-133 phase 1: FC vibration fix screen at both buildable pack positions (AM-113). 2026-12-04

Category: FEA-lite beam frame + linear control analysis + modal forced response (T-115 fin13 tooling, T-123a setup). EST inputs as fin13 (pad stiffness, mount zeta, bound groups). Limits unchanged: A-P10 (b) FC acceleration <= 30 m/s2, sweep 6,000-11,415 rpm, structural zeta 1 % / 0.5 %, the 72 bound cases. No CAD, params, claims or TEST-PLAN edits. Scripts and results: `T133_data/`.

STATUS: phase 1 done. **Recommended change: K6, a modify-rung change.** Keep the drawn fin13 FC mount geometry and replace the Sorbothane 30 pads with a low-loss soft elastomer (target 31 / 32 / 31 Hz, zeta 0.15-0.20). Over the full 72 cases it passes A-P10 (b) and (c) at both buildable pack positions:
- flying (x -8 mm): sweep 12.64 / **24.15** m/s2, GM 2.44 / 2.19 / 2.16;
- forward stop (x -37 mm): sweep 6.39 / 10.81 m/s2, GM 2.64 / 2.37 / 2.19.

**Main risk:** the pad damping and frequency are EST, and the passing window is narrow.
- zeta 0.30 fails the sweep (39.72 m/s2).
- zeta 0.10 fails pitch GM (1.97).
- A frequency x0.9 fails pitch GM (1.94).

Phase 2 must source a material with a known loss factor and confirm it on the bench (s4).

## 0. Model setting used by every T-133 run (step 4)
- Fix 1, pack move double count: `T133_data/t133_s13.py` (copy of `t115_s13.py`) now places the pack at `X.T.XP` (CAD forward stop, -37.0 mm) and defines `X_FLY = X.T.XP + TRIM` (-8.0 mm). The old `X.T.XP - 8e-3` (-45 mm) is gone. Printed by every run: `XP -0.0370 X_FLY -0.0080`.
- Fix 2, mount mass double count: `mod_all` adds the `mount_net_g` lump (3.34 g at the FC node) only when the CAD is read with `A_FC_SOFT=0` (`MOUNT_LUMP = A_FC_SOFT == '0'`). With the CAD default `A_FC_SOFT=1` the drawn mount is already in `avionics_g`, and no lump is added. **All T-133 runs use `A_FC_SOFT=0` + lump** (the fin13 / T-123a method; printed `MOUNT_LUMP True`), so they compare like for like with T-123a.

## 1. Diagnosis (step 1)
Script `T133_data/t133_diag.py`, output `diag.txt` / `diag.json`: per-mode share of the FC sweep peak (zeta 0.5 %, fin13 mount). The 13 flying-position failures are two separate mode families:

1. **Family A, rigid+rot pack (7 cases, 30.6-66.3 m/s2 at 10,425-11,350 rpm), 1P.** The worst case (lower / petg / rigid+rot / hi) at 11,325 rpm is carried 87 % by one mode at 188.8 Hz, hit by 1P (188.75 Hz). At the forward stop the same family is a spar-torsion mode (193.3 Hz, FC rotation about x 14.2, pack KE 3 %, motor 1P participation g1 0.59). Moving the pack aft lowers the pack-yaw-on-hub mode (pack y motion, hub joint 28-35 % of strain energy; 231 Hz at -37 mm) onto the spar-torsion mode. The two couple at 188.8 Hz: pack KE 26 %, g1 1.49 (2.5x), FC z 1.10 / y 0.31. nominal / petg / rigid+rot / kd shows the same pattern: 181.6 Hz, g1 0.77, 32.5 m/s2 at -37 mm, becomes 176.3 Hz, g1 1.62, 60.0 m/s2 at -8 mm.
2. **Family B, nominal cell / 6061 hub, hi stiffness bound (6 cases, 56.3-62.4 m/s2 at 6,000-6,025 rpm), 1P at the bottom of the sweep.** A hub-pitch / spar-bending mode carries 95 % of the response: hub z -1.30, FC z 0.86, FC rotation about y -7.7, pack x / z -0.36 / -0.33. In the hi bound it sits at 96.8 Hz with the pack at -37 mm, below the 100 Hz sweep start, and gives 10.0 m/s2. With the pack at -8 mm it rises to 100.3 Hz: the aft pack is closer to the spar, so the pitch inertia about the bridge falls. The mode then lands on 1P at 6,025 rpm (100.4 Hz) and gives 61.2 m/s2. In the nom / kd bounds it stays at 94.3 / 91.3 Hz, below the band, and gives 14.5 / 13.8 m/s2.
3. **The mount is not the cause.** FC-mount transmissibility is the same at both positions: 0.176-0.19 at 176-189 Hz and 0.384 at 100 Hz (39 Hz mount, zeta 0.40). With zeta 0.40 the high-frequency isolation is capped near 2 zeta / r, so the 0.40 Sorbothane damping itself limits how far a softer pad can help.
4. **Cause of the pack-aft rise:** both families are modal-amplitude / frequency-coincidence effects of the pack lever arm about the hub (A: pack-yaw mode drops about 40 Hz into 1P coincidence with spar torsion, motor participation x2.1-2.5; B: hub-pitch mode rises 3.5 Hz into the sweep start). Neither is mount transmissibility.

Rotor range (step 2 check, report only): the 11,415 rpm sweep end is `PA.full(16.8, 1.0)`, all four motors at duty 1.0 on a fresh pack (T-083, structures_a_pre_t084.py line 162). A.param `Q_M_SPIN_MAX 0.94` (AM-071) exists so that a single saturated motor stays under the APC limit of 11,667 rpm. A single motor can therefore exceed 11,415 rpm, and the sweep top is not conservative against that limit. Cutting the top of the range is not an available lever. The rule was not changed.

## 2. Candidates (step 2) and screen (step 3)
Screen set, 8 of the 72 cases: the nominal group (nominal / 6061 / pad nom, tray 24 / kd, nom, hi) plus the governing case of each failing family (nominal / 6061 / pad stiff, tray 24 / hi; nominal / 6061 / rigid+rot / hi; nominal / petg / rigid+rot / kd and nom; lower / petg / rigid+rot / hi). The nominal group alone does not contain the 66.34 case, so this set was used instead. Values are the worst over the 8 cases.
Sources: `T133_data/t133_cands.py`, `scr.json`, `scr_table.txt`, `scr.log` (160 tasks, 572 s).

Mass and cost deltas are EST. "Pass" means the 8-case set at both positions: sweep <= 30 at zeta 1 % and 0.5 %, and GM >= 2.0 at x1.0, x0.8 and x1.2.

| id | rung | change (buildable form) | mass / cost delta (EST) | touches | fwd -37 mm: sweep 1 / 0.5 %, GM pit / rll / yaw | fly -8 mm: sweep 1 / 0.5 %, GM pit / rll / yaw | screen |
|---|---|---|---|---|---|---|---|
| K0 | baseline | fin13: Sorbothane 30, 4.0 x 4.0 x 6.35 mm, 39 Hz, zeta 0.40, FC at s+0.075 | 0 | - | 19.22 / 32.46, 6.45 / 2.68 / 2.37 | 37.54 / 66.34, 6.25 / 2.48 / 2.16 | fail |
| subtract | subtract | No subtract lever exists for the FC path. The mount cannot be removed (hard mount: transmissibility 1, against 0.18-0.19 for family A, about 5x worse, and 0.384 for family B, about 2.6x worse; s1). Earlier subtract rows (T115_report s2-3: R1 / R2 struts / bridge, arms 9x7, C2) failed the sweep at 51.6-72.9 m/s2 even before the pack moved aft. | - | - | not re-run | not re-run | fail (T-115) |
| K1 | rearrange | FC on the spar centre s+0.000 (needs a new FC bay at the hub / bridge root; space not checked) | 0 / about 0 | harness, CAD bay, CG y | 9.82 / 10.09, 2.60 / 2.64 / 2.41 | 33.35 / **64.06**, 2.72 / 2.44 / 2.16 | fail (family B: the hub-pitch mode moves the centre node too) |
| K2 | rearrange | FC at s+0.150 | 0 / about 0 | harness +75 mm, wing-core bay | 26.48 / 45.69 | 49.98 / **88.37** | fail (worse) |
| K3 | modify | Sorbothane 30 pads 3.35 mm square (mount x0.8: 31 / 32 / 31 Hz), zeta 0.40 | -0.1 g / 0 | TP-10b 7b band | 15.02 / 25.37, 5.12 / 2.41 / 2.37 | 29.39 / **51.92**, 4.74 / 2.23 / 2.16 | fail |
| K4 | modify | Sorbothane 30 pads 3.0 mm square (x0.7: 27 / 28 / 27 Hz), zeta 0.40 | -0.2 g / 0 | same | 13.02 / 21.98, 4.12 / 2.19 / 2.37 | 25.48 / **45.02**, 3.94 / 2.03 / 2.16 | fail: Sorbothane's own damping caps the high-frequency isolation near 2 zeta / r |
| K5 | modify | low-loss elastomer, same 39 Hz, zeta 0.15 (EST) | about 0 / see s4 | same | 8.66 / 14.65, 6.35 / 2.72 / 2.37 | 19.02 / **36.36**, 5.97 / 2.52 / 2.16 | fail (family B, 6,025 rpm) |
| K9 | modify | low-loss elastomer, x0.9 (35 / 36 / 35 Hz), zeta 0.15 | about 0 / see s4 | same | 7.48 / 12.64, 4.67 / 2.60 / 2.37 | 15.58 / 29.77, 4.32 / 2.41 / 2.16 | pass with 0.8 % margin only |
| **K6** | modify | **low-loss elastomer, x0.8 (31 / 32 / 31 Hz), zeta 0.15** | about 0 / see s4 | same | 6.39 / **10.81**, 3.22 / 2.37 / 2.37 | 12.64 / **24.15**, 2.98 / 2.23 / 2.16 | **pass** |
| K7 | modify | low-loss elastomer, x0.8, zeta 0.20 | about 0 / see s4 | same | 8.05 / 13.59, 3.94 / 2.37 / 2.37 | 15.68 / 28.20, 3.32 / 2.23 / 2.16 | pass (6 % margin) |
| K8 | modify | low-loss elastomer, x0.7, zeta 0.20 | about 0 | same | 6.87 / 11.60, 2.60 / 2.09 / 2.37 | 13.40 / 23.68, 2.41 / **1.97** / 2.16 | fail (GM roll) |

Not screened, with the reason:
- Pack restraint stiffness (straps or pad). The governing family A cases are `rigid+rot`, which is already the rigid bound, so a stiffer restraint cannot move them. Family B also appears with rigid+rot.
- Tray stiffness or span. Same reason: the rigid bound fails.
- Shifting CG aft by other means so the pack can fly forward. Even the full forward stop fails (32.46, K0 fwd), and K6 passes at both stops, so this lever is not needed. The pitch-use / landing CG need was not re-derived.
- Trimming the top of the rpm range. Not a real limit (s1), so not used.
- Add mass. Not reached: the modify rung passes.

## 3. Full 72-case tables for the finalists (step 3)
Sources: `T133_data/fin72.json`, `fin72_table.txt`, `fin72_detail.txt`, `fin72.log`. 144 tasks (72 per position, 6 cfgs each) in 894 s. Model setting as s0 (A_FC_SOFT=0 + lump, `XP -0.0370 X_FLY -0.0080`), mass 1.9305 kg. The fin13 mount geometry has frequencies scaled by `ft_scale` (all six mount modes) and the mount damping set to zeta. GM is the minimum over the 72 cases. "x0.8 / x1.2" is the all-flexible-modes shift (GM.SCALES).

| design | pack | sweep 1 / 0.5 % | window 1 / 0.5 % | worst sweep case | cases > 30 | GM x1.0 pit / rll / yaw | GM x0.8 | GM x1.2 | A-P10 (b) / (c) |
|---|---|---|---|---|---|---|---|---|---|
| K6: x0.8 (31 / 32 / 31 Hz; rot 76 / 124 / 76), zeta 0.15 | fwd -37 | 6.39 / 10.81 | 1.65 / 1.76 | nominal petg rigid+rot kd, 10,900 rpm | 0 | 4.25 / 2.44 / 2.44 | 6.35 / 3.65 / 2.19 | 2.64 / 2.37 / 2.44 | pass / pass |
| K6 | fly -8 | 12.64 / **24.15** | 2.22 / 2.34 | nominal 6061 pad stiff hi, 6,025 rpm | 0 | 3.54 / 2.23 / 2.16 | 6.06 / 3.22 / 2.37 | 2.44 / 2.19 / 2.16 | pass / pass |
| K7: x0.8, zeta 0.20 | fwd -37 | 8.05 / 13.59 | 2.02 / 2.17 | nominal petg rigid+rot kd, 10,900 rpm | 0 | 4.25 / 2.41 / 2.44 | 6.35 / 3.59 / 2.19 | 3.03 / 2.37 / 2.44 | pass / pass |
| K7 | fly -8 | 15.68 / **28.20** | 2.66 / 2.83 | nominal 6061 pad stiff hi, 6,025 rpm | 0 | 3.54 / 2.23 / 2.16 | 6.06 / 3.22 / 2.37 | 2.94 / 2.23 / 2.16 | pass / pass |

Risk rows on K6 (pad properties off from the EST):

| K6 row | pack | sweep 1 / 0.5 % | worst case | cases > 30 | GM x1.0 | GM x0.8 | GM x1.2 | verdict |
|---|---|---|---|---|---|---|---|---|
| zeta 0.30 (more damping than assumed) | fwd | 11.51 / 19.43 | nominal petg rigid+rot kd | 0 | 4.39 / 2.41 / 2.44 | 6.35 / 3.48 / 2.19 | 3.82 / 2.44 / 2.44 | pass |
| zeta 0.30 | fly | 22.48 / **39.72** | lower petg rigid+rot hi, 11,325 rpm | 10 | 3.65 / 2.23 / 2.16 | 6.06 / 3.13 / 2.37 | 3.76 / 2.26 / 2.16 | **FAIL sweep** |
| f x0.9 (28 / 29 / 28 Hz, rot 68 / 112 / 68) | fwd | 5.59 / 9.44 | nominal petg rigid+rot kd | 0 | 2.60 / 2.26 / 2.44 | 6.25 / 3.43 / 2.19 | **2.00** / 2.13 / 2.44 | marginal (pitch GM 2.00) |
| f x0.9 | fly | 10.87 / 20.25 | nominal 6061 pad stiff hi | 0 | 2.19 / 2.06 / 2.16 | 6.06 / 3.08 / 2.37 | **1.94** / 2.00 / 2.16 | **FAIL GM pitch** |
| f x1.1 (34 / 35 / 34 Hz, rot 83 / 137 / 83) | fwd | 7.25 / 12.26 | nominal petg rigid+rot kd | 0 | 5.97 / 2.56 / 2.44 | 6.35 / 3.76 / 2.19 | 3.76 / 2.56 / 2.44 | pass |
| f x1.1 | fly | 14.95 / 28.57 | nominal 6061 pad stiff hi | 0 | 5.04 / 2.37 / 2.16 | 6.06 / 3.38 / 2.37 | 3.38 / 2.37 / 2.16 | pass (4.8 % margin) |
| zeta 0.10 (less damping) | fwd | 4.87 / 8.24 | nominal petg rigid+rot kd | 0 | 4.45 / 2.44 / 2.44 | 6.25 / 3.65 / 2.19 | 2.33 / 2.37 / 2.44 | pass |
| zeta 0.10 | fly | 10.84 / 20.72 | nominal 6061 pad stiff hi | 0 | 3.59 / 2.26 / 2.16 | 6.06 / 3.27 / 2.37 | **1.97** / 2.19 / 2.16 | **FAIL GM pitch** |

Analysed pass region (flying position governs every row):
- Mount damping zeta 0.15-0.20. Fails at 0.10 (GM) and at 0.30 (sweep).
- Translational mount frequency x0.8-x1.1 of fin13, i.e. 31-34 Hz with rotations 76-83 / 124-137 Hz. Fails at x0.9 of K6 (28 Hz, GM pitch).

Points between these were not run. The pitch GM limit on the soft / low-damping side comes from the pitch rotational filter (about y) in the +20 % structural-mode shift.

D-185 (a), information only: 28 of 72 flags at the forward stop and 42 of 72 at the flying position, the same as T-123a. The structure is unchanged.

## 4. Recommendation (for phase 2 to draw)
**K6, rung 2 (modify): material change of the four FC-mount pads only.** No subtract or rearrange lever passes (s2). Add-mass is not needed.
- **Geometry: unchanged from the drawn E2 / fin13 mount.**
  - Four pads 4.0 x 4.0 x 6.35 mm, inclined 35.26 deg toward the pad centroid.
  - Posts at (27 / 107, -35 / -115) mm.
  - Carrier AVN-011 and wedges AVN-013 as drawn.
  - FC CG (47, -75) mm, FC node s+0.075.
  - CAD shapes, collision envelopes and harness lengths therefore do not change.
- **Material (EST): silicone rubber sheet, Shore 10A, 0.25 in (6.35 mm), low-loss grade.** Required properties:
  - Modulus: E 0.41 MPa by Gent's Shore-A relation (EST). `T133_data/t133_pad.py` at E 0.42 MPa gives translations 31.4 / 31.9 / 31.4 Hz and rotations 79 / 134 / 79 Hz with the drawn 4.0 mm pads, matching the K6 assumption (31 / 32 / 31, 76 / 124 / 76).
  - Loss factor: tan delta 0.30-0.40, so zeta 0.15-0.20. The value is not known: "-". It must come from a data sheet or a sample tap test.
  - Fallback if only a stiffer grade is available: Shore 20A (E 0.73 MPa EST) cut to about 3.0 mm square at the same 6.35 mm thickness (scaling of the t133_pad.py scan; run the scan at the real modulus before drawing).
- **Mass and cost.**
  - Mass delta: about -0.1 g (EST; pad volume 406 mm3, density 1.1 vs 1.3 g/cm3, EST). CG unchanged.
  - Cost: BOM line S1 (Sorbothane 30 sheet, $14.98, U) is replaced. The new sheet must cost no more than $17.33 delivered to keep the $2,000 cap (margin $2.35). The price has not been looked up: "-".
- **Phase 2 knock-on checks.**
  1. BOM S1 line: source, price (URL + date) and `bom_a.py`.
  2. `electrical.py` pad material label and mass, and the `printed_mass.json` / AVN-007 entry.
  3. Re-run this 72-case set with the measured or datasheet modulus and loss factor (scripts in `T133_data/`, A_FC_SOFT=0).
  4. gen_params vib_fc / gm_* re-pointed to `fin72.json`, K6 rows: vib_fc flying 0.5 % 24.15, GM min 2.16.
  5. TP-10b step 7b pass band rewritten. Translations 31-34 Hz (the analysed pass region; x0.9 = 28 Hz fails), rotations about x / z 76-83 Hz and about y 124-137 Hz, measured zeta 0.15-0.20. The step-1 flying-position text of T123_vib_flying.md s6 stays.
  6. Pad creep / static sag under the 31 g FC at 1 g and at landing load. A softer pad sags 1.6x more than Sorbothane at the same section (k x0.64). Check FC envelope clearance to the cover (FC top z 38.6, ASSUMED).
  7. CG, pitch use, landing stroke, collision gates (collide_a, collide_glb_a, a_assembly) and harness: no change expected because geometry and mass are unchanged. Run them once at the end as the routine refresh.
- **Risk if the EST pad properties are off.**
  - zeta 0.30: flying sweep 39.72 m/s2, FAIL.
  - Frequency x0.9: pitch GM 1.94, FAIL.
  - zeta 0.10: pitch GM 1.97, FAIL.
  - Frequency x1.1: passes at 28.57 m/s2.
  - So the pad must be measured before flight (TP-10b 7b on a sample carrier). If the measured values fall outside the region, re-run with the measured values and adjust the pad section, which moves frequency only. Damping is fixed by the material choice, so the material must be chosen for tan delta 0.30-0.40.

## 5. Model defects (step 4)
Both are fixed in `T133_data/t133_s13.py` (s0). `T115_data` and `T123_data` are untouched. Phase 2 should import `t133_s13.py`, not `t115_s13.py`.

## 6. Files (`redesign/qp/A/mechanism/out/T133_data/`)
- Scripts:
  - `t133_s13.py`: fixed fin13 setup.
  - `t133_cands.py`: candidates and finalists.
  - `t133_run.py`: runner.
  - `t133_diag.py`: mode diagnosis.
  - `t133_pad.py`: pad section vs modulus.
  - `mk_t133.py`: tables.
- Inputs: `scr_names.txt`, `scr_cases.txt`, `fin_names.txt`.
- Results:
  - `diag.txt`, `diag.json`
  - `scr.json`, `scr.log`, `scr_table.txt`
  - `fin72.json`, `fin72.log`, `fin72_table.txt`, `fin72_detail.txt`

Not run:
- K6 / K7 with the default soft-mount CAD (`A_FC_SOFT=1` without the lump).
- Intermediate zeta (0.12, 0.25) or frequency (x0.85) points.
- Combined levers.
- Any SITL or rigid-body check.

# Phase 1b: structural detuning (conductor review, 2026-12-05)
STATUS: done. The conductor did not accept K6 alone, because its window is too narrow for EST pad properties. Phase 1b screens structural levers that remove the two pack-aft coincidences (s1), first with the existing Sorbothane mount (K0), then with K6 / K7. Scripts: `T133_data/t133_tie.py`, runner `t133_run1b.py`.

## 1b.1 Lever models (EST)
- **Tie, "bridge saddle".** A translational spring (`fe_a` `Frame.spring`, global axes, group `tie`) between two nodes:
  - node `tieP` at the pack's aft edge (pack x + 16.5 mm, y 0, z 7.4 mm, the tray mid-plane), joined by a stiff link (`fe_a._link`) to the pack carrier (`pack` node for the rigid bounds, tray node `trc` for the pad bounds);
  - the nearest bridge-tube node (bridge hub to spar centre, y 0, z 0, 8 mm CF tube directly under the tray).
  - Physical part: a printed PETG or CF saddle under the tray that clips onto the bridge tube. ky = lateral (yaw) restraint, kz = vertical, kx = 0, so the pack can still slide fore and aft for trim.
  - Stiffness EST: a PETG saddle (E about 2 GPa) with about 20 mm2 load path over about 10 mm gives EA / L about 4e6 N/m. Wall bending makes it softer, so 1e6 N/m is taken as achievable. It is not designed.
- **Hub-joint yaw / all axes.** Hub superelement stiffness x3 (a stiffer hub block; EST, not designed).

## 1b.2 Fast scan (forced response only, K0 Sorbothane mount, zeta 0.5 %)
Source: `T133_data/t133_tiescan.py`, `tiescan.txt`. Cells give the sweep in m/s2 at rpm [governing mode, its share].

**Model defect found and fixed in this phase.** The first tie model joined non-coincident nodes with `Frame.spring`, which has no offset. That spring resisted rigid-body rotation and gave GM 1.0 everywhere. It is now joined at coincident nodes `tieP` / `tieB`, each linked rigidly to its own side. Checks after the fix:
- elastic modes are as in the base;
- GM yaw is 2.16 on the check case.

The defective outputs are kept as `*_offsetbug*` and are not used.

| lever | lower petg rigid+rot hi (A) | nominal petg rigid+rot kd (A) | nominal 6061 pad stiff hi (B) | nominal 6061 rigid+rot hi (B) |
|---|---|---|---|---|
| fly, none | 66.3 [188.8 Hz, 87 %] | 60.0 [176.3] | 62.1 [100.4] | 60.8 [100.3] |
| fly, ky 3e5 / 1e6 / 1e7 | 29.3 / 20.9 / 18.2 | 48.6 / 40.6 / 36.3 | 61.9 / 61.9 / 61.8 | 60.9 / 61.0 / 61.2 |
| fly, **ky = kz 3e5 / 1e6** / 3e6 / 1e7 | 18.0 / **13.1** / 11.8 / 11.4 | 39.5 / **32.4** / 29.5 / 28.7 | 60.8 / **60.7** / 60.4 / 60.3 | 61.4 / **61.6** / 58.8 / 62.4 |
| fly, kz 1e6 / 1e7 only | 50.8 / 50.2 | 50.8 / 50.4 | 60.9 / 60.6 | 61.3 / 62.2 |
| fly, kx = ky = kz 1e7 (rigid tie) | 11.4 | 28.7 | 60.3 | 62.4 |
| fly, hub joint x3 | 28.2 [99.0] | 25.4 | **63.3 [108.2]** | **62.8 [108.0]** |
| fwd, none | 11.8 | 32.5 [181.6] | 10.1 [96.8] | 9.9 |
| fwd, ky = kz 1e6 / 1e7 | 10.8 / 10.6 | 29.6 / 28.3 | 10.1 / 8.1 | 9.7 / 9.8 |
| fwd, hub joint x3 | 10.2 | 21.4 | **52.7 [104.3]** | **55.1 [102.5]** |

**Family A (partly fixed by structure).**
- A lateral + vertical tie removes the pack-yaw coincidence in the lower-cell case: 66.3 to 13.1 m/s2 at 1e6 N/m.
- The coupled mode stays at 192-193 Hz but loses pack participation (share 87 % to 57 %).
- The nominal / petg / rigid+rot / kd case falls only from 60.0 to 32.4 (1e6) and 28.7 (rigid tie). Its 181 Hz mode is antisymmetric spar bending: zero at the spar centre, 1.33 at s+0.075 (`t133_shape.py`). A tie at the centre cannot reach it.
- "At least 10 % above 190 Hz" is not achievable: even a rigid tie leaves the A modes at 181-193 Hz. The tie works by removing pack participation, not by frequency separation.
- Stiffening the hub joint x3 cuts family A (25.4) but raises family B to 102-108 Hz, inside the band: 52.7-63.3 at both positions, including the forward stop, which passes now. **Rejected.**

**Family B (no structural detuning found; it must be isolated).**
- The hub-bounce / wing-bending mode sits at 91-100 Hz across kd / nom / hi.
- Every tie variant leaves it at 100.0-101.7 Hz (60-62 m/s2). The hub joint x3 moves it up into the band.
- T-115 bridge z-bending x0.5 / x0.25 (T115_report s2, M1) moved the same family only about 2-3 Hz down.
- Lowering it 10 % below 100 Hz in the hi bound would need softer bridge / strut supports (strength rows D-206 / D-225 / landing) or more pitch inertia (add mass, last rung). Neither was found within the ladder.
- The mode is symmetric, with the largest amplitude at the spar centre (1.01) and decaying outward (s+0.380: 0.27). No FC station inside the wing core avoids it.
- **So family B is set by the 100 Hz sweep start and must be handled by the FC mount: transmissibility at 100 Hz <= about 0.16 for a 15 % margin from the K0 level of 62 m/s2.**

## 1b.3 Full 72 cases, best structural change (tie ky = kz 1e6 N/m) (step C)
Sources: `T133_data/c72.json`, `c72_table.txt`, `c72.log` (288 tasks, 1,464 s, A_FC_SOFT=0 + lump, XP -0.0370 / X_FLY -0.0080). The pass rule is sweep <= 30 at 1 % and 0.5 % with GM >= 2.0. The "15 % margin" rule is sweep <= 25.5 with GM >= 2.0. Within the budget, the robustness rows were run at the flying position, which governs every phase-1 row. The forward stop has K0 and K6 only.

| tie 1e6 + mount | pack | sweep 1 / 0.5 % | window 0.5 % | worst case | GM x1.0 / x0.8 / x1.2 (pit/rll/yaw) | min GM | pass | 15 % margin |
|---|---|---|---|---|---|---|---|---|
| K0 Sorbothane (39 Hz, zeta 0.40) | fly | 32.03 / **61.59** | 5.53 | nominal 6061 rigid+rot hi, 6,075 rpm (family B) | 5.79/2.89/2.09, 6.35/4.32/2.37, 5.70/3.03/2.16 | 2.09 | no | no |
| K0 | fwd | 25.31 / **47.75** | **47.75** | nominal 6061 pad soft hi, 7,150 rpm | 7.64/3.03/2.44, 6.45/4.74/2.19, 5.88/3.08/2.44 | 2.19 | no (worse than untied 32.46; new resonance inside the hover window) | no |
| **K6 (x0.8, zeta 0.15)** | fly | 12.35 / **23.77** | 1.99 | nominal 6061 rigid+rot hi, 6,075 rpm | 3.32/2.64/2.09, 6.35/4.12/2.37, 2.41/2.56/2.16 | 2.09 | YES | YES (23.77 vs 25.5) |
| K6 | fwd | 9.28 / 17.52 | 17.52 | nominal 6061 pad soft hi, 7,150 rpm | 4.32/2.76/2.44, 6.45/4.52/2.19, 2.60/2.64/2.44 | 2.19 | YES | YES |

Robustness rows on tie + K6 (flying position):

| row | sweep 1 / 0.5 % | min GM (limiting) | pass | 15 % margin |
|---|---|---|---|---|
| mount zeta 0.10 | 10.58 / 20.36 | **1.88** (pitch, x1.2) | no | no |
| mount zeta 0.15 (K6) | 12.35 / 23.77 | 2.09 | YES | YES |
| mount zeta 0.20 | 14.45 / 27.79 | 2.09 | YES | no |
| mount zeta 0.30 | 19.08 / **36.69** | 2.09 | no | no |
| mount zeta 0.40 | 23.89 / **45.92** | 2.09 | no | no |
| mount f x0.9 (28 Hz) | 10.37 / 19.94 | **1.94** (pitch, x1.2) | no | no |
| mount f x1.1 (34 Hz) | 14.60 / 28.10 | 2.09 | YES | no |
| tie x0.5 (5e5 N/m) | 12.28 / 23.61 | 2.09 | YES | YES |
| tie x2 (2e6 N/m) | 12.26 / 23.65 | 2.09 | YES | YES |

**Verdict (step C): no robust window exists.**
- With the tie, the governing case is family B at every mount setting: nominal / 6061 / rigid+rot or pad stiff / hi, at 6,000-6,075 rpm (the 100 Hz hub-bounce mode at the sweep start).
- The tie leaves family B unchanged, so the mount window is the same as without it:
  - plain pass: zeta 0.15-0.20 and f x0.8-x1.1 (no tie: zeta 0.15-0.20, f x0.8-x1.1, s3);
  - with the 15 % sweep margin: only the single point zeta 0.15 / x0.8 (23.77). The ± rows fail on GM pitch (soft / low-damping side) or on the sweep (high-damping side).
- The tie is insensitive to its own stiffness (x0.5 / x2: 23.61 / 23.65).
- Costs of the tie:
  - it lowers GM yaw from 2.16 to 2.09;
  - with the Sorbothane mount it makes the forward stop worse: 47.75 m/s2, with a new resonance inside the hover window.
- **The tie does not earn its place and is not recommended.**

## 1b.4 Knock-ons of the tie (step D; listed, not run, and moot since it is not recommended)
- Mass and cost: printed PETG saddle about 2-3 g (EST), $0 from stock (R03). Not in the BOM.
- CG trim: the saddle model is free in x, so the pack can slide between stops if the saddle rides on the bridge tube. A clip-on version would only engage at the aft stop. The FE assumed it acts at both stops.
- Collision / assembly:
  - the saddle sits between the tray underside (z about 6.8 mm) and the 8 mm bridge tube (top z 4 mm): about 2.8 mm gap, so a 2.8 mm saddle wall is the upper limit (EST from the FE coordinates, not CAD-checked);
  - the strap paths and the hub conduits must be checked.
- Gain margins: yaw 2.16 to 2.09 (c72).

## 1b.5 Recommendation table

| design | what is drawn | pass margins (72 cases, both stops) | robustness window (analysed) | open risks | bench measurement |
|---|---|---|---|---|---|
| **K6, no tie (phase-1 design, still the best found)** | Mount geometry unchanged (four 4.0 x 4.0 x 6.35 mm inclined pads). Pad material: low-loss silicone, Shore 10A (E 0.41 MPa EST), tan delta 0.30-0.40 | fly 24.15 (19.5 % margin), fwd 10.81; GM min 2.16 | pass: zeta 0.15-0.20, translational f 31-34 Hz (x0.8-x1.1). 15 % margin only at zeta 0.15 / 31 Hz | Pad damping and modulus are EST. zeta 0.10 or 28 Hz fails GM pitch; zeta 0.30 fails the sweep. Material price "-" (cap $17.33). Pad sag 1.6x | TP-10b 7b on a sample carrier before ordering the sheet, then on the aircraft. Translations 31-34 Hz, rotations x / z 76-83 Hz and y 124-137 Hz, measured zeta 0.15-0.20 (record pass); 15 % margin needs zeta <= 0.17 and f 31-32 Hz |
| K6 + bridge tie (1e6 N/m) | as above + a PETG saddle tray-to-bridge | fly 23.77, fwd 17.52; GM min 2.09 | same as above | adds a part; GM yaw -0.07; K0 forward stop worse (47.75) | - (not recommended) |
| K0 + any structural lever screened | - | fly >= 61.59 | none | family B unchanged | - |

**Plain statement:** within the ladder (subtract, modify, rearrange), no design passes the 72 cases at both stops with 15 % margin across zeta 0.10-0.40 and frequency x0.9 / x1.1. The best achieved is K6: 24.15 / 23.77 m/s2, a single-point 15 % margin.

What blocks it is family B: the 91-100 Hz hub-bounce / wing-bending mode sits at the 100 Hz (6,000 rpm) start of the fixed sweep, and the aft pack raises it from 96.8 to 100.3 Hz in the hi bound. No tie, hub-joint or FC-station lever moves it out. Only two moves are left:
1. a support redesign that drops it below about 91 Hz in every bound: softer bridge / strut z-support, with strength rows D-206 / D-225 / landing to re-run;
2. pitch inertia (add-mass rung).

Either needs a conductor decision. Otherwise the K6 mount is accepted with a bench-measured damping gate.

# Phase 1c: mount geometry for ordinary low-damping silicone (conductor, 2026-12-05)
STATUS: done (verdict s1c.4: acceptance not met; widest window s1c.4). The question is whether ordinary silicone pads (zeta 0.035-0.14, the purchasable range per `knowledge/fc-mount-pad-material-2026-12-05.md`) can pass if the mount geometry is changed so that pitch GM no longer limits.
- Geometry levers on the drawn four-pad inclined mount: post spacing in x, pad inclination, pad section.
- Mixed set: 2 Sorbothane 30 + 2 silicone pads.
- Scripts: `T133_data/t133_geo.py` (six mount frequencies from `t115_inc12.model_inc`), `t133_geo_cands.py`, runner `t133_run1c.py`.

## 1c.1 Geometry options (EST moduli: silicone Shore 20A E 0.73 MPa by Gent; pads sized for 31 Hz translation)
Source: `T133_data/t133_geo.py` and `t133_geo_cands.py` (`model_inc`: rigid FC, carrier beam FE, four inclined pads, FC CG (47, -75) mm).
- Pad centroid x is 67 mm, pad y rows at -35 / -115 (unchanged), pads 6.35 mm thick.
- Rotations are scaled to the fin13 layout-json basis: rx, rz x 0.969; ry x 0.935.

| id | post x spacing (posts at x) | inclination | silicone 20A pad section | trans x / y / z Hz | rot rx / ry / rz Hz | carrier g (model) | fits the drawn bay? |
|---|---|---|---|---|---|---|---|
| (drawn geometry, 20A) | 80 mm (27 / 107) | 35.26 deg | 3.24 mm | 31.0 / 31.3 / 31.0 | 74.0 / 127.5 / 74.0 | 2.76 | yes (as drawn) |
| - | 100 mm (17 / 117) | 35.26 | 3.13 | 31.0 / 29.2 / 31.0 | 73.3 / 133.4 / 73.3 | 3.01 | no: forward post inside the core-tray slot limit (x 22.5 + 6 mm post, common / electrical.py line 632); aft post past the cover aft wall x 114.5 |
| **G1** | **120 mm (7 / 127)** | **35.26** | **3.07** | 31.0 / 27.4 / 31.0 | 73.5 / 137.5 / 73.5 | 3.28 | **no**: needs the forward row moved ahead of the core-tray slot, or the pad centroid moved aft, plus the cover / annex aft wall extended to about x 131. Not CAD-checked |
| G5 | 120 mm | 42 | 3.16 | 31.0 / 27.0 / 43.7 | 105.2 / 159.1 / 77.7 | 3.30 | as G1 |
| G3 | 120 mm | 50 | 3.33 | 31.0 / 27.4 / 49.7 | 123.1 / 188.3 / 83.6 | 3.32 | as G1 |
| G6 | 140 mm (-3 / 137) | 35.26 | 3.04 | 31.0 / 26.0 / 31.0 | 90.5 / 139.1 / 73.7 | 3.67 | no (as G1, worse) |
| MIX | G3 geometry: 2 Sorbothane 30 at 3.33 x sqrt(0.73 / 0.658) = 3.51 mm + 2 silicone 20A at 3.33 mm, on diagonal posts, equal stiffness | 50 | - | as G3 | as G3 | - | as G1 |

MIX effective damping is the stiffness-weighted loss: zeta = (eta_sor 0.8 + eta_sil) / 4, which gives 0.22 (eta_sil 0.07) or 0.24 (0.15).

Pitch rotation (ry) rises with post spacing only up to about 120 mm: 127 to 137 to 139 Hz at 80 / 120 / 140 mm. Beyond that the carrier arm flexibility limits it. Steeper inclination raises ry and rx much more, but it also raises the z translation (44-50 Hz).

## 1c.2 Fast screen (12 cases x 2 stops)
Sources: `T133_data/a1c.json`, `a1c_table.txt`, `a1c.log` (96 tasks, 464 s). Values are the worst over the 12 cases.

| id | stop | sweep 0.5 % at zeta 0.035 / 0.07 / 0.10 / 0.14 | min GM (all zeta) | pitch GM at x1.2 | 15 % margin at all four zeta |
|---|---|---|---|---|---|
| **G1** dx 120, phi 35 | fly | 17.40 / 18.63 / 20.21 / 22.87 | 2.16 (yaw) | 3.27-3.38 | **YES** |
| G1 | fwd | 5.51 / 6.64 / 7.93 / 9.92 | 2.19 | 3.82-4.12 | YES |
| G5 dx 120, phi 42 | fly | 35.11 / 36.44 / 38.19 / 41.23 | 2.16 | 5.28-5.61 | no (f_z 43.7 Hz) |
| G3 dx 120, phi 50 | fly | 47.54 / 48.90 / 50.69 / 53.81 | 2.16 | 7.18-7.52 | no (f_z 49.7 Hz) |
| G3 / G5 | fwd | 10.07-18.29 | 2.19 | - | yes |
| MIX (G3) | fly | 61.76 (zeta 0.22) / 63.96 (0.24) | 2.16 | 7.07 | no |
| MIX | fwd | 24.33 / 25.94 | 2.19 | - | 0.22 yes, 0.24 no |

**Reading.**
- The low-damping failure is pitch GM at the x1.2 shift. In phase 1 it set in at ry 124 Hz (K6, 1.97 at zeta 0.10). At ry 137.5 Hz (G1) pitch GM is 3.27-3.38 at every zeta down to 0.035.
- The sweep falls as damping falls (17.40 at zeta 0.035), as expected for an isolator.
- The FC sweep is dominated by z, so the z translation must stay near 31 Hz: inclination changes are rejected.
- The mixed set fails because Sorbothane brings zeta back to about 0.23 and steep pads raise f_z. It was screened on G3 only.

## 1c.3 Full 72 and robustness (G1 dx 120 and G6 dx 140, phi 35.26, silicone 20A, 31 Hz)
Sources: `T133_data/b1c.json`, `b1c_table.txt`, `b1c.log` (288 tasks, 1,821 s, A_FC_SOFT=0 + lump, XP -0.0370 / X_FLY -0.0080). Values are the worst over 72 cases. GM is the minimum over x1.0 / 0.8 / 1.2. The frequency rows scale all six mount frequencies; x0.9 is run at zeta 0.035 (worst for GM) and x1.1 at zeta 0.14 (worst for the sweep).

| design / row | fly sweep 1 / 0.5 % | fly min GM (limiting) | fwd sweep 1 / 0.5 % | fwd min GM | 15 % margin both stops |
|---|---|---|---|---|---|
| G1 zeta 0.035 | 9.08 / 17.40 | 2.16 (yaw) | 3.24 / 5.51 | 2.19 | YES |
| G1 zeta 0.07 | 9.73 / 18.63 | 2.16 | 3.91 / 6.64 | 2.19 | YES |
| G1 zeta 0.10 | 10.56 / 20.21 | 2.16 | 4.68 / 7.93 | 2.19 | YES |
| G1 zeta 0.14 | 11.95 / 22.87 | 2.16 | 5.85 / 9.92 | 2.19 | YES |
| G1 zeta 0.20 | 15.06 / 27.62 | 2.16 | 7.78 / 13.17 | 2.19 | no (passes 30) |
| G1 f x0.9, zeta 0.035 | 7.25 / 13.90 | **1.03** (pitch, x1.2 shift) | 2.66 / 4.52 | **1.61** (pitch) | **no (GM)** |
| G1 f x1.1, zeta 0.14 | 14.17 / 27.12 | 2.16 | 6.65 / 11.27 | 2.19 | no (passes 30) |
| G6 zeta 0.035 / 0.07 / 0.10 / 0.14 | 17.36 / 18.59 / 20.17 / 22.83 (0.5 %) | 2.16 | 5.46-9.84 | 2.19 | YES |
| G6 zeta 0.20 | 14.91 / 27.58 | 2.16 | 7.72 / 13.08 | 2.19 | no (passes 30) |
| G6 f x0.9, zeta 0.035 | 7.23 / 13.87 | **1.18** (pitch) | 2.63 / 4.47 | **1.88** | **no (GM)** |
| G6 f x1.1, zeta 0.14 | 14.14 / 27.07 | 2.16 | 6.59 / 11.19 | 2.19 | no (passes 30) |

The flying worst case is always nominal / 6061 / pad stiff / hi at 6,025 rpm (family B). The forward stop worst case is nominal / petg / rigid+rot / kd at 10,900 rpm.

**Mount resonance during spin-up (information only; `t133_spinup.py`, `spinup.txt`, 600-6,000 rpm, same formula, 4 cases).** The peak FC response below the sweep is at 825-1,200 rpm:

| design | stop | peak |
|---|---|---|
| G1, zeta 0.035 | fly | 56.9-115.5 m/s2 |
| G1, zeta 0.035 | fwd | 59.6-115.9 m/s2 |
| G1, zeta 0.14 | fly | 35.9-73.7 m/s2 |
| G1, zeta 0.14 | fwd | 37.8-73.6 m/s2 |
| G6, zeta 0.035 | fly / fwd | 85.0-115.7 m/s2 |

These are steady-state values at rpm the motors only pass through during spin-up. They lie outside the prop table's measured range: `thrust_static` is extrapolated (EST). The same metric was not run for the drawn Sorbothane mount, so no comparison is claimed.

## 1c.4 Acceptance verdict (C)
**Not met.** No design passes sweep <= 25.5 with every GM >= 2.0 across both zeta 0.035-0.14 and mount frequency ± 10 %.

Widest window found: **G1 (or G6) at the nominal frequency (31 Hz translation, ry 137.5 Hz), zeta 0.035-0.14, both stops.** Here the sweep is at most 22.87 (fly) and GM at least 2.16.
- **+10 % (34 Hz):** the limit passes (27.12) but the 15 % margin does not.
- **-10 % (28 Hz, ry 124 Hz):** pitch GM collapses at the x1.2 structural shift. At zeta 0.035 it is 1.03 (G1) or 1.18 (G6). The x0.9 row at higher zeta was not run.

The frequency window is therefore about 31-34 Hz (-0 % / +10 %), which needs the pad modulus held to about -0 % / +20 % (EST: f grows as sqrt(E)).

Geometry fit: G1 needs post rows at x 7 and 127 mm, against the drawn 27 / 107.
- The forward row falls inside the core-tray slot limit.
- The aft row sits past the cover aft wall at x 114.5 (electrical.py line 632 / AN_XE).
- So it needs a carrier AVN-011 redraw, an annex / cover extension and a core-tray check, none of them done.
- Wider than 120 mm (G6) adds nothing: ry saturates at 139 Hz because of carrier arm flexibility.

## 1c.5 Support softening (D, sizing only; `t133_soft.py`, `soft.txt`)
Bending stiffness (EIy, EIz) of every bridge-group element (bridge tube + V struts) scaled by f, at the flying stop; family-B mode = largest hub-z mode in 60-135 Hz.

| EI factor | family B, nominal 6061 pad stiff hi: f_B / K0 sweep / G1 zeta 0.14 sweep | nominal 6061 rigid+rot hi | lower petg rigid+rot kd (family A, info) |
|---|---|---|---|
| 1.00 | 100.4 Hz / 62.1 / 22.8 | 100.3 / 60.8 / 22.3 | 81.8 / 51.8 / 15.5 |
| 0.70 | 99.0 / 30.6 / 11.2 | 98.9 / 27.2 / 10.0 | 80.5 / 51.8 / 15.6 |
| 0.50 | 97.7 / 15.4 / 5.6 | 97.5 / 14.0 / 5.1 | 79.2 / 51.6 / 15.6 |
| 0.35 | 96.1 / 10.4 / 3.8 | 96.0 / 14.5 / 4.3 | 77.8 / 55.0 / 17.0 |
| 0.25 | 94.6 / 8.0 / 2.9 | 94.4 / 15.7 / 4.7 | 76.4 / 59.1 / 18.2 |
| 0.15 | 92.1 / 7.6 / 2.2 | 91.9 / 16.4 / 4.9 | 74.3 / 59.1 / 18.3 |

**Reading.**
- No bridge / strut bending factor reaches the 88 Hz target. Even x0.15 leaves family B at 92 Hz, because most of its stiffness is in the hub joint / arms, not the bridge bending.
- Softening still pays off steeply, because the mode sits just at the 100 Hz edge. At x0.7 (98.9-99.0 Hz) the K0 family-B sweep halves to 27-31 and the G1 zeta 0.14 row falls to 10-11. That is an edge effect of about 1-1.5 Hz, not a robust separation.
- Bridge / strut stiffness is a strength item. Any factor needs strength re-runs (D-206 bridge, D-225 strut buckling, landing D-243). None were run.
- Family A (rigid+rot, not the mount-governed case here) is unaffected.

## 1c.6 Status
STATUS (1c): done. Acceptance C not met. Best design: G1, ordinary silicone 20A pads 3.07 mm square x 6.35 mm at 35.26 deg, post rows 120 mm apart in x (7 / 127 mm), not CAD-fitted.
- It passes with 15 % margin at zeta 0.035-0.14 at the nominal 31 Hz at both stops.
- It fails pitch GM if the mount comes out 10 % soft.
- Next lever, not run: size the pads for about 34 Hz nominal so that -10 % lands at the passing 31 Hz, and combine with bridge / strut EI x0.7 to keep the +10 % (37 Hz) sweep under 25.5. That needs strength re-runs and a 72-case confirmation.

# Phase 1d: close the pitch gain-margin cliff with flight-controller filters (conductor, 2026-12-05)
STATUS: done (verdict s1d.5). Steps: diagnose the pitch-GM crossing; screen ArduPilot filter parameters in the GM model; run the full 72 for design (1), drawn posts with silicone at 32.5 Hz, on 9 rows (zeta 0.035 / 0.07 / 0.14 x f x0.9 / 1.0 / 1.1) at both stops. Scripts: `T133_data/t133_filt.py`.

## 1d.1 Diagnosis (A)
1. The pitch-GM failures are set at the **+20 % structural-mode shift (x1.2)**. The limiting closed-loop pole (`lim`, t115_lib.gm_node) is at 106-121 Hz:
   - G1 x0.9 zeta 0.035 fly: 120.4 Hz, GM 1.03, nominal / 6061 / rigid+rot / hi;
   - G1 x0.9 fwd: 116.2 Hz, GM 1.61;
   - K6 zeta 0.10: 113.3 Hz, GM 1.97, lower / 6061 / pad nom / hi;
   - K6 x0.9: 106.0 Hz, GM 1.94.
2. That pole is the family-B hub-pitch / wing-bending structural mode (88-100 Hz nominal, x1.2 = 106-121 Hz) coinciding with the mount's pitch-rotation resonance about y. The resonance is 124 Hz on G1 x0.9, 112-124 Hz on K6, and 119.5 Hz on D1 x0.9. The gyro sees the structural mode amplified by the lightly damped rotational transmissibility (Q = 1 / (2 zeta)).
3. So the cliff opens when the mount ry falls to the x1.2-shifted structural pitch mode. It closes when ry is well above it (G1 nominal 137.5 Hz: GM 3.3) or when the gyro path is attenuated near 105-125 Hz.
4. Mount translation does not enter the GM model (only the rotation filter does), and the mount-rotation mode alone is not the pole.
5. Filters in the GM model now (sitl/fu_cage.py loop() via FC.A_PARAM_D191, "A.param lines 103-113, 189 (D-191)"):
   - pitch: gyro LPF 60 Hz (A.param line 213 `INS_GYRO_FILTER,60`), D filter 60 Hz (line 112 `Q_A_RAT_PIT_FLTD,60`), P 0.12 (line 109), D 0.0012 (line 111);
   - roll: FLTD 32 (line 108), P 0.20, D 0.003;
   - yaw: P 0.37, FLTD 32.
6. The harmonic notch in A.param (lines 216-222: `INS_HNTCH_ENABLE 1`, MODE 1 throttle-referenced, FREQ 115, BW 40, HMNCS 3) is **not in the GM model** (loop() notch=None). It tracks throttle, so it is not a fixed attenuation at the problem frequency.

## 1d.2 Filter screen (B; GM-only, `t133_filt.py`, `filt_screen.txt` / `filt_screen.json`)
Design D1: drawn posts 27 / 107 mm, silicone 20A pads 3.35 mm square x 6.35 mm, 35.26 deg, sized for 32.5 Hz (translation 32.5 / 32.9 / 32.5, rotation 77.8 / 132.8 / 77.8 Hz).
- Flying stop, worst over 4 GM-critical cases (nominal 6061 rigid+rot hi; lower 6061 pad nom hi; lower 6061 rigid+rot nom; nominal 6061 pad soft kd), each over x1.0 / 0.8 / 1.2.
- Notch model: fu_cage `(f, q = FREQ / BW, depth = 10^(-ATT / 20))` on every axis, i.e. a fixed gyro notch.
- Rigid-body phase margin and crossover from the rigid loop (nominal thrust).

| set | ArduPilot change | GM pit / rll / yaw at f x0.9, zeta 0.035 | GM pit / rll / yaw at f x1.0, zeta 0.07 | rigid PM pit / rll / yaw (deg), pitch crossover |
|---|---|---|---|---|
| F0 | none (current) | **1.00** / 7.88 / 2.16 | 2.64 / 8.00 / 2.16 | 51.5 / 63.8 / 34.9, 2.61 Hz |
| F1 | INS_HNTC2 fixed notch 120 Hz, BW 50, ATT 40 | 2.33 / 8.12 / 2.13 | 3.08 / 8.25 / 2.13 | 51.0 / 63.5 / 34.6 |
| **F2** | **INS_HNTC2 fixed notch 120 Hz, BW 80, ATT 30** | **2.76 / 8.25 / 2.09** | 3.54 / 8.38 / 2.09 | 50.7 / 63.2 / 34.5, 2.61 Hz |
| F3 | INS_HNTC2 fixed notch 115 Hz, BW 60, ATT 40 | 2.68 / 8.25 / 2.13 | 3.43 / 8.25 / 2.13 | 50.8 / 63.3 / 34.5 |
| F4 | INS_GYRO_FILTER 60 -> 45 | 1.66 / 8.25 / 2.09 | 4.25 / 8.38 / 2.09 | 50.3 / 63.0 / 34.2 |
| F5 | Q_A_RAT_PIT_FLTD 60 -> 30 | 1.45 / 7.88 / 2.16 | 3.76 / 8.00 / 2.16 | 51.4 / 63.8 / 34.9 |
| F6 | Q_A_RAT_PIT_P 0.12 -> 0.10, D 0.0012 -> 0.001 | 1.20 / 7.88 / 2.16 | 3.17 / 8.00 / 2.16 | 52.1 / 63.8 / 34.9, 2.26 Hz |

**Pick: F2**, a second fixed gyro notch. It is the only kind of change that lifts the x0.9 / low-damping pitch GM above 2.0. Costs:
- yaw GM 2.16 to 2.09, still >= 2.0;
- rigid PM loses 0.3-0.8 deg on every axis;
- crossover unchanged.

Changes that would alter existing SITL / handling claims:
- F2 adds about 0.4-0.8 deg of phase at the 2.6 Hz crossover. It does not change gains, so the SITL tuning claims (D-191 PID set) stand. The SITL runner skips INS_HNTCH lines (A.param line 3) and presumably INS_HNTC2 too (not checked), so the SITL record would not see it.
- F4 / F5 / F6 change the D-191 tuning basis and would need the SITL / handling claims re-run. Not chosen.

## 1d.3 Design (1) with F2: full 72, nine rows (`T133_data/d1d.json`, `d1d_table.txt`, `d1d.log`: 144 tasks, 1,041 s)
| row (zeta, f) | fly sweep 1 / 0.5 % | fly GM min (pit / rll / yaw) | fwd sweep 0.5 % | fwd GM min | plain pass | 15 % margin |
|---|---|---|---|---|---|---|
| 0.035 x0.9 | 8.08 / 15.47 | **rll 1.91** (pit 2.76, yaw 2.09) | 5.09 | 2.06 | no | no |
| 0.035 x1.0 | 10.15 / 19.41 | 2.03 | 6.22 | 2.16 | yes | yes |
| 0.035 x1.1 | 12.54 / 23.98 | 2.09 | 7.49 | 2.16 | yes | yes |
| 0.07 x0.9 | 8.72 / 16.68 | **rll 1.91** | 6.20 | 2.06 | no | no |
| 0.07 x1.0 | 10.80 / 20.66 | 2.03 | 7.37 | 2.16 | yes | yes |
| 0.07 x1.1 | 13.21 / 25.27 | 2.09 | 8.68 | 2.16 | yes | yes |
| 0.14 x0.9 | 10.89 / 20.81 | **rll 1.88** | 9.39 | 2.03 | no | no |
| 0.14 x1.0 | 13.09 / 25.00 | 2.03 | 10.79 | 2.16 | yes | yes |
| 0.14 x1.1 | 15.59 / **29.79** | 2.09 | 12.31 | 2.16 | yes | **no** (6 cases > 25.5) |

The notch fixed pitch (worst 2.76), but **roll became the limit**: lim 34.9 Hz, lower / petg / pad * / hi, at x1.0 structural scale. A roll structural mode at about 35 Hz is seen through the mount's roll-rotation filter (rx 70-78 Hz), and the 120 Hz notch's phase lag at 35 Hz cost about 0.15 of roll GM.

Roll-side screen (`t133_filt2.py`, `filt_screen2.txt`, `filt_screen3.txt`; D1, flying stop, f x0.9, zeta 0.035 / 0.14; 5 GM-critical cases incl. lower / petg / pad soft / hi):

| set | change | GM pit / rll / yaw (worst of the two zeta) | rigid PM pit / rll / yaw deg |
|---|---|---|---|
| F0 | none | 1.00 / 2.03 / 2.16 | 51.5 / 63.8 / 34.9 |
| F2 | notch 120/80/30 | 2.76 / 1.88 / 2.09 | 50.7 / 63.2 / 34.5 |
| F7 | notch 125/60/30 | 2.37 / 1.94 / 2.13 | 51.0 / 63.4 / 34.6 |
| F8 / F9 | F2 + Q_A_RAT_RLL_FLTD 60 / 45 | 2.76 / 1.80 / 2.09 ; 2.76 / 1.85 / 2.09 | - |
| F11 | notch 120/40/30 | 2.30 / 1.97 / 2.13 | 51.1 / 63.5 / 34.7 |
| F12 | notch 118/50/30 | 2.41 / 1.94 / 2.13 | 51.0 / 63.4 / 34.6 |
| F13 | F2 + Q_A_RAT_RLL_FLTD 32 -> 20 | 2.76 / 2.06 / 2.09 | 50.7 / 63.1 / 34.5 |
| **F14** | **notch 120/40/30 + Q_A_RAT_RLL_FLTD 32 -> 20** | **2.30 / 2.13 / 2.13** | 51.1 / 63.4 / 34.7 |
| F15 | notch 120/40/30 + Q_A_RAT_RLL_D 0.003 -> 0.0025 (gain change, last resort) | 2.30 / 2.19 / 2.13 | 51.1 / 61.9 / 34.7 |

F14 is picked: filters only, best minimum.

**Claims note:** Q_A_RAT_RLL_FLTD is part of the D-191 roll tuning basis (A.param line 108). F14 therefore needs the SITL / handling claims re-run before it is adopted. The rigid roll PM moves 63.8 to 63.4 deg and the crossover is unchanged (1.82-1.83 Hz), so a large change is not expected (EST).

**G1, design (2), not run:** its roll rotation is lower than D1's (rx 73.5 vs 77.8 Hz), and in 1c its x0.9 roll GM was already 1.91 without any notch (`b1c_table.txt`). The notch only lowers roll, so G1 cannot do better on the roll side.

The x1.1 / zeta 0.14 sweep row (29.79 on D1, 27.12 on G1 in 1c) depends only on the mount transmissibility, not on filters. **So the 15 % margin cannot be met on all nine rows by any filter set.**

## 1d.4 Design (1) with F14: full 72, nine rows (`T133_data/d1e.json`, `d1e_table.txt`, `d1e.log`: 144 tasks, 1,036 s, A_FC_SOFT=0 + lump)
F14 = fixed gyro notch INS_HNTC2 120 Hz / BW 40 / ATT 30 dB + Q_A_RAT_RLL_FLTD 32 -> 20. D1 = drawn posts 27 / 107 mm, silicone 20A 3.35 mm square x 6.35 mm at 35.26 deg (32.5 Hz).

| row (zeta, f) | fly sweep 1 / 0.5 % | fly min GM (pit / rll / yaw at limiting scale) | fwd sweep 0.5 % | fwd min GM | plain pass (both stops) | 15 % margin (both stops) |
|---|---|---|---|---|---|---|
| 0.035 x0.9 | 8.08 / 15.47 | 2.13 | 5.09 | 2.16 | YES | YES |
| 0.035 x1.0 | 10.15 / 19.41 | 2.13 | 6.22 | 2.16 | YES | YES |
| 0.035 x1.1 | 12.54 / 23.98 | 2.13 | 7.49 | 2.16 | YES | YES |
| 0.07 x0.9 | 8.72 / 16.68 | 2.13 | 6.20 | 2.16 | YES | YES |
| 0.07 x1.0 | 10.80 / 20.66 | 2.13 | 7.37 | 2.16 | YES | YES |
| 0.07 x1.1 | 13.21 / 25.27 | 2.13 | 8.68 | 2.16 | YES | YES |
| 0.14 x0.9 | 10.89 / 20.81 | 2.13 | 9.39 | 2.16 | YES | YES |
| 0.14 x1.0 | 13.09 / 25.00 | 2.13 | 10.79 | 2.16 | YES | YES |
| 0.14 x1.1 | 15.59 / **29.79** | 2.13 | 12.31 | 2.16 | YES | **no** (6 of 72 cases > 25.5; worst nominal / 6061 / pad stiff / hi, 6,025 rpm) |

GM detail (flying stop, worst row zeta 0.035 x0.9):
- pitch 2.30 / 5.70 / 2.44 at x1.0 / 0.8 / 1.2;
- roll 2.13 / 2.26 / 2.41;
- yaw 2.13 / 2.33 / 2.13.

The lowest GM anywhere is 2.13 (yaw and roll, flying stop).

## 1d.5 Verdict (E)
**Acceptance not met on all nine rows.** The widest window found is D1 (drawn posts, silicone 20A 3.35 x 3.35 x 6.35 mm, 32.5 Hz) with F14 (INS_HNTC2 fixed notch 120 Hz / BW 40 / ATT 30 + Q_A_RAT_RLL_FLTD 20):
- every GM is at least 2.13 and the sweep stays within the 15 % margin (at most 25.27) for zeta 0.035-0.14 at mount frequency x0.9-x1.0, and for zeta 0.035-0.07 at x1.1, at both stops;
- the single row zeta 0.14 x1.1 passes the 30 m/s2 limit (29.79) but not the margin.

Stopped here per the brief: no further lever started, no phase-2 table written.

STATUS (1d): done. Acceptance C not met: 17 of 18 stop-rows pass the 15 % margin and all 18 plain-pass. F14 changes A.param roll FLTD (D-191 tuning basis, line 108) and adds an INS_HNTC2 notch, so the SITL / handling claims must be re-run before adoption.

# Phase 2: D1 + F14 adopted (D-274 / AM-114), 2026-12-05
STATUS: done. Re-run p2 (`T133_data/p2.json`, `p2_table.txt`, `p2.log`: 144 tasks, 1,042 s, A_FC_SOFT=0 + lump; extractor `mk_p2.py`).

## 2.1 Pad re-size for Shore 30A (step 1; EST)
- Modulus by Gent: E = 0.0981 (56 + 7.62336 S) / (0.137505 (254 - 2.54 S)) MPa. This gives 20A 0.73, **30A 1.142**, 40A 1.69 MPa.
- Pad section for f_trans 32.5 Hz on the drawn posts (27 / 107 mm, 6.35 mm thick, 35.26 deg; `t133_geo_cands.f6`):
  - 30A: **2.865 mm square**, which meets the 2.5 mm minimum;
  - references: 20A 3.35 mm (D1), 40A 2.51 mm.
- Six frequencies, 30A:
  - translations x / y / z 32.50 / 32.74 / 32.50 Hz;
  - rotations rx / ry / rz 76.17 / 137.26 / 76.17 Hz (fin13 basis).
- Against D1 (77.78 / 132.78 Hz) the rotations move -2.07 % / +3.4 %, more than 2 %, so the nine-row 72-case set was re-run as p2.
- Static sag at 1 g (SDOF): g / (2 pi 32.5)^2 = **0.235 mm** (EST).
- Cover clearance (CAD constants, `a_model`, A_FC_SOFT default):
  - from the FC envelope top (board underside + 13.5 mm, ASSUMED height) to the annex roof inner face: **6.01 mm**;
  - from the carrier cap top to the low roof inner face: **6.40 mm**.
  - Pad heights and posts are unchanged, so both clearances are unchanged from D-272.

## 2.2 p2 results (D30 = D1 geometry with Shore 30A 2.865 mm pads + F14)
| row (zeta, f) | fly sweep 1 / 0.5 % | fly min GM | fwd sweep 0.5 % | fwd min GM | plain pass | 15 % margin |
|---|---|---|---|---|---|---|
| 0.035 x0.9 | 8.08 / 15.46 | 2.09 | 5.08 | 2.16 | YES | YES |
| 0.035 x1.0 | 10.14 / 19.41 | 2.13 | 6.21 | 2.16 | YES | YES |
| 0.035 x1.1 | 12.53 / 23.98 | 2.13 | 7.48 | 2.16 | YES | YES |
| 0.07 x0.9 | 8.72 / 16.68 | 2.09 | 6.19 | 2.16 | YES | YES |
| 0.07 x1.0 | 10.80 / 20.66 | 2.13 | 7.36 | 2.16 | YES | YES |
| 0.07 x1.1 | 13.21 / 25.26 | 2.13 | 8.67 | 2.16 | YES | YES |
| 0.14 x0.9 | 10.89 / 20.81 | 2.09 | 9.38 | 2.16 | YES | YES |
| 0.14 x1.0 | 13.08 / 25.00 | 2.13 | 10.78 | 2.16 | YES | YES |
| 0.14 x1.1 | 15.58 / **29.79** | 2.13 | 12.30 | 2.16 | YES | no (6 of 72 > 25.5) |

- All 18 stop-rows pass A-P10 (b) (<= 30 m/s2) and (c) (GM >= 2.0).
- Worst case: 29.79 m/s2 (nominal cell / 6061 hub / stiff pack pad, hi, 6,025 rpm, flying stop).
- Lowest GM: 2.09 (roll, mount f x0.9, 1.0 scale). With 20A it was 2.13: the x0.9 roll-rotation mode moves lower.

## 2.3 Phase 2 specification
| Item | Value | Source |
|---|---|---|
| Pad material | Solid silicone sheet, Shore 30A, 1/4 in (6.35 mm), E-James 2830-1/4P (Zoro G7934115); E uncertain 0.73 MPa (BS 903) to 1.14 MPa (Gent, outside its valid range below 40A), EST (review fixes R.2); zeta 0.07 design, 0.035-0.14 analysed (EST) | BOM-A.csv S1; s2.1 |
| Pad section | 4 pads, 6.35 mm thick, inclined 35.26 deg (wedges unchanged); **cut 3.6 mm square and trimmed to the bench band**: 2.87 mm at 1.14 MPa, 3.35 mm at 0.73 MPa (review fixes R.2); CAD carries 2.865 mm | `cad/amodel/electrical.py` SB_S, SB_E, SB_FT |
| Posts | Drawn carrier posts x 27 / 107 mm, y -35 / -115 mm (unchanged from D-272) | `electrical.py` |
| Mount design frequencies | Translations 32.5 / 32.7 / 32.5 Hz; rotations 76.2 / 137.3 / 76.2 Hz | s2.1 |
| A.param | `INS_HNTC2_ENABLE 1`, `INS_HNTC2_MODE 0` (Fixed), `INS_HNTC2_FREQ 120`, `INS_HNTC2_BW 40`, `INS_HNTC2_ATT 30`, `INS_HNTC2_HMNCS 1`, `INS_HNTC2_OPTS 0`; `Q_A_RAT_RLL_FLTD 20` (was 32) | ardupilot.org/plane/docs/parameters.html, read 2026-12-05 |
| TP-10b 7b bench band | Translations **29.3-35.8 Hz**; rotations **68.6-83.8 Hz** about x and z, **123.5-151.0 Hz** about y (x0.9-x1.1); damping **0.035 <= zeta <= 0.14** on every fitted mount mode (rotations: gyro ring-down, or assumed equal to the translational value), log decrement delta = 2 pi zeta / sqrt(1 - zeta^2), **0.22-0.89** (review fixes R.3) | p2 rows |
| Action if outside the band | Frequency high: trim the pad section (f scales with the side at fixed thickness). Frequency low: re-cut larger pads from the same sheet. Damping > 0.14: use a lower-loss material. Then re-run the nine-row set (`t133_filt.py reg_c`) with the measured values before any flight | TEST-PLAN-O4B.md TP-10b 7b |
| Claim values (gen_params_a.py, SRC-A-T133) | Superseded by run p3 (review fixes R.4): vib_fc_ms2 [13.03, 22.96, 13.82, 24.02, 15.59, **29.79**]; gm_nominal min **2.06**; gm_shifted min 2.16; gm_shifted_up min 2.13. p2 record: vib_fc [13.01, 22.92, 13.80, 23.98, 15.58, 29.79], gm_nominal min 2.09 | `mk_p3.py` on p3.json (p2: `mk_p2.py`) |
| Costs | GM yaw 2.16 to 2.09, roll 2.06 at x0.9 (p3); rigid PM -0.4 / -0.4 / -0.2 deg; BOM total $1,983.42, margin $16.58 | CHANGE-LOG D-274 |
| Not modelled | INS_HNTCH (throttle-tracking notch) in fu_cage.py | `sitl/fu_cage.py` |

# Review fixes (T133_review.md M1-M4), 2026-12-05
STATUS: done. Run **p3** (`T133_data/p3.json`, `p3_table.txt`, `p3.log`: 288 tasks, 1,797 s, A_FC_SOFT=0 + lump; extractor `mk_p3.py`). p2 is kept as the record.

## R.1 Notch Q (M1)
- Firmware formula, from `libraries/Filter/NotchFilter.cpp` `calculate_A_and_Q` (https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/Filter/NotchFilter.cpp, read 2026-12-05):
  - A = 10^(-ATT/40);
  - octaves = 2 log2(f / (f - BW/2));
  - Q = sqrt(2^oct) / (2^oct - 1);
  - filter b0 = 1 + alpha A^2, a0 = 1 + alpha, alpha = sin(omega) / (2Q).
- For 120 / 40 this gives **Q 2.727**; p2 used 3.0. The centre depth A^2 = 10^(-ATT/20) was already right.
- Code:
  - `sitl/fu_cage.py`: `ap_notch_q`, `NOTCH_D274`, and the name `A_PARAM_D274` for the flight set;
  - `t133_filt.nt` now uses the firmware Q (`T133_NOTCH_Q=fbw` reproduces the p2-and-earlier records).
- p3 result for the Gent variant: min GM nominal 2.06 (p2 2.09), roll, x0.9, zeta 0.14. Min with modes shifted -20 % / +20 %: 2.16 / 2.13 (unchanged). The sweep values are unchanged: the notch acts only in the loop.
- Every GM is still >= 2.0, so BW and ATT are unchanged.

## R.2 Pad modulus (M3)
Shore 30A by three relations (Wikipedia "Shore durometer", read 2026-12-05):

| Relation | E (MPa) | Note |
|---|---|---|
| Gent | 1.142 | "departs from experimental data for S < 40" |
| BS 903, S = 100 erf(3.186e-4 sqrt(E Pa)) | **0.731** | |
| Qi log-linear | 1.161 | |

A ±5 point durometer tolerance spans 0.92-1.40 MPa (Gent 25A-35A).

Pad side (mm) from `t133_geo.size_for` on the drawn posts:

| E (MPa) | 2.865 mm pad gives f_x (Hz) | side for 32.5 Hz | side for 29.3-35.8 Hz |
|---|---|---|---|
| 0.731 (BS 903) | 26.1 | **3.349** | 3.107-3.598 |
| 0.923 (Gent 25A) | 29.3 | 3.084 | 2.867-3.307 |
| 1.142 (Gent 30A) | 32.5 | 2.865 | 2.668-3.068 |
| 1.395 (Gent 35A) | 35.8 | 2.679 | 2.498-2.864 |
| 1.161 (Qi) | 32.7 | 2.850 | 2.654-3.051 |

- The section at 0.73 MPa is 3.35 mm, not the 3.58 mm of the f ∝ side x sqrt(E) estimate: in this model the pad stiffness does not scale with the side squared. 3.6 mm is the side that puts 0.73 MPa at the 35.8 Hz ceiling (corrected after review 2, n2), so every modulus estimate starts at or above the band.
- Build rule:
  - cut 3.6 mm oversize, tap, and trim all four pads equally to the band (2.87 mm at 1.14 MPa, 3.35 mm at 0.73 MPa);
  - a side under 2.5 mm would be needed only above about 1.40 MPa (harder than 35A): stop and re-source a softer sheet.
- BS 903 variant D30b (3.349 mm, 0.731 MPa), six frequencies: 32.50 / 32.90 / 32.50 Hz; rotations 77.78 / 132.77 / 77.78 Hz. Against D30 (76.17 / 137.26 Hz) the rotations differ by +2.1 % / -3.3 %, more than 2 %, so D30b was added to p3 on rows zeta 0.035 x0.9, 0.07 x1.0 and 0.14 x1.1 at both stops.
- D30b results:
  - worst sweep 29.79 (zeta 0.14 x1.1, fly);
  - min GM nominal 2.09 (yaw), with pitch 2.30 at x0.9 zeta 0.035;
  - +20 %: 2.13; -20 %: 2.16.
- The claims take the worst over both variants (gen_params; values in R.4).

## R.3 Bench band (M2)
- TP-10b 7b (TEST-PLAN-O4B.md) now passes only if **0.035 <= zeta <= 0.14** on every fitted mount mode. In log decrement that is **0.22 <= delta <= 0.89**, with delta = 2 pi zeta / sqrt(1 - zeta^2).
- Rotational modes:
  - excited by a corner tap and fitted from the gyro ring-down in the same batch log;
  - if a gyro ring-down cannot be fitted, its damping is ASSUMED equal to the translational value, because the same pads carry both and the analysed rows set rotational damping = translational damping.
- The six modes move together with the one pad cut. A set with translations and rotations at opposite ends of their ranges is outside the analysed rows and gets a re-run before flight.
- No new equipment (AM-030).

## R.4 Claim values (p3, worst over D30 nine rows + D30b three rows, both stops)
- vib_fc_ms2: [13.03, 22.96, 13.82, 24.02, 15.59, **29.79**]. Gent nominal row: 20.66.
- gm_nominal: [3.27, 2.89, 2.30, 2.60, 2.30, **2.06**, 2.33, 2.09, 2.13].
- gm_shifted: [7.76, 8.91, 4.67, 4.06, 2.89, 2.19, **2.16**, 2.33, 2.33].
- gm_shifted_up: [2.60, 2.56, 2.81, 2.52, 2.41, 2.37, **2.13**, 2.37, 2.44].
- Worst case: 29.79 at 6,025 rpm (nominal cell / 6061 hub / stiff pack pad / hi, flying stop). That is family B, the hub-pitch / wing-bending mode at about 100 Hz, at the sweep start.

## R.5 Spin-up through the mount resonance (M4 b; information only, `T133_data/t133_spinup_d30.py`, `spinup_d30.txt`)
Steady-state FC acceleration below 6,000 rpm (1P + 2P, structural zeta 0.5 %), four cases, both stops:

| Variant | zeta 0.035 | zeta 0.07 | zeta 0.14 |
|---|---|---|---|
| D30 | max 208.19 m/s2 at 1,025 rpm (nominal / petg / rigid+rot / kd, fwd) | 148.83 | 88.83 |
| D30b | 208.49 | 148.92 | 88.85 |

- The peaks sit at 900-1,200 rpm (zeta 0.14 fwd: 2,250-2,375 rpm on two cases).
- This is a steady-state bound: the motors only pass through on spin-up. It is not judged against the 30 m/s2 limit and is not a claim.
