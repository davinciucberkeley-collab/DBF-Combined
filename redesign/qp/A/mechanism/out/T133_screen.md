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
| subtract | subtract | No subtract lever exists for the FC path. The mount cannot be removed (hard mount: transmissibility 1, about 5x worse). Earlier subtract rows (T115_report s2-3: R1 / R2 struts / bridge, arms 9x7, C2) failed the sweep at 51.6-72.9 m/s2 even before the pack moved aft. | - | - | not re-run | not re-run | fail (T-115) |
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
