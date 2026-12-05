# T-123a: FC vibration and gain margins with the pack at the flying (aft-stop) position (AM-112, audit C1 / M9). 2026-12-04

Category: FEA-lite beam frame + linear control analysis + modal forced response (the T-115 fin13 tooling, imported unchanged). Inputs are EST as in fin13 (pad stiffness, zeta 0.40, bound groups). No limit relaxed. Nothing outside `T123_data/` and this file was edited; gen_params, claims, TEST-PLAN and CAD are untouched.

## 0. Verdict
- **A-P10 (b) at the flying position: FAIL.** The worst FC acceleration over the 72 cases is **66.34 m/s2** (sweep, zeta 0.5 %; 37.54 at 1 %) against the 30 m/s2 limit. 13 of 72 cases exceed 30. The operating window passes (6.05 / 6.52 m/s2).
- **A-P10 (c) at the flying position: PASS.** Minimum gain margin is 2.16 (yaw) at nominal and at +/-20 % mode shift, against >= 2.0. Pitch is 5.79 and roll 2.44.
- **New finding: the D-272 pass was not computed at the CAD forward stop either.** `t115_s13.py` sets `pack=dict(x=X.T.XP - 8e-3)`, but `X.T.XP` is read at import from the CAD `PACK_X`, which already contains `T115_PACK_DX = -0.008` (common.py:50-51). So fin13 placed the pack centre at CAD x -45 mm, 8 mm forward of the real forward stop (-37 mm). At -45 mm the pack front would be at -61.5 mm, inside the hub conduits (rear face -54.1, common.py:50). At the real forward stop (-37 mm) the same 72 cases give **sweep 32.46 m/s2: FAIL** (GM 2.19 pass).
- The worse of the two buildable positions is the flying one for every vibration entry (section 5).

## 1. Pack position (CAD constants, `redesign/qp/A/cad/amodel/common.py`)
- Line 50: `T115_PACK_DX = -0.008`. Line 51: `PACK_X = (-0.0485 + T083_DX + T115_PACK_DX, -0.0155 + T083_DX + T115_PACK_DX)`, with `T083_DX = 0.003` (line 42), so PACK_X = (-53.5, -20.5) mm.
- Line 53: `TRIM = 0.029` (aft travel). Line 54: `TRIM_FWD = 0.0` (the pack sits at its forward stop).
- FE x = CAD x (`T085_data/t085_modes.py` line 24: `XP = 0.5*(m.PACK_X[0]+m.PACK_X[1])`), so XP = -37.0 mm, printed by the runner as `XP -0.0370`.
- **Flying (aft stop): pack CG x = XP + TRIM = -8.0 mm** (`X_FLY -0.0080` in `T123_data/t123_72.log`). The pack z, mass and inertia are unchanged.
- Model treatment is the same as the T-115 pack-move rows (`t115_lib.py` M3, `pack=dict(x=...)`): the tray cantilever and the four plate pads follow the pack. The hub-collar pad patch stays at its drawn x and area (collar_x -42.5 mm, 456 mm2). At -8 mm the real pack no longer overlaps the collar (collar top x -54..-33 mm), so this is an EST. It cannot affect the `rigid+rot` cases, which carry no pads, and 8 of the 13 failing cases are `rigid+rot` (section 3).

## 2. Setup match (reproduction of fin13)
Scripts: `T123_data/t123_setup.py` imports `t115_s13.py` unchanged, so the fin13 candidate, mount (`fc_layout_fin13.json`), `mod_all` and the three cfgs are identical. `t123_run.py` is `t115_run13.py` plus a case filter. Comparison: `cmp_repro.py`.

- Four fin13 worst cases (sweep, pitch, roll and yaw GM) at fin13's literal pack x (-45 mm):
  - With the current default CAD (`A_FC_SOFT=1`), `repro_compare.txt`: worst sweep 29.30 vs 29.56.
  - With `A_FC_SOFT=0`, `repro0_compare.txt`: **17.59 / 29.36 vs 17.71 / 29.56 m/s2**, window 4.14 vs 4.19, GM pitch 6.55 vs 6.65, roll 3.59 vs 3.48, yaw 2.37 vs 2.37, mass 1.9305 vs 1.9305.
- The full 72 at -45 mm (`t123_72_table.txt` section F13) give 17.59 / 29.36 sweep, window 4.42 / 4.46, GM 5.97 / 2.72 / 2.37, against fin13's 17.71 / 29.56, 4.44 / 4.48, 5.97 / 2.68 / 2.37. D-185 (a) flags 30 of 72, identical. The worst-case identities are identical.
- **Match: within 0.7 % on the sweep and 1.5 % on GM, not to rounding.**
  - Cause, identified: the FE reads part masses live from the CAD (`T084_data/t084_modes_probe.py` lines 9-14, `fekw`: `avionics_g`, `wing_g` and so on from `a_model.PARTS`). common.py, electrical.py, wing.py and printed_mass.json were all edited after fin13.json was written (2026-12-02 16:53; the E2 CAD drawing, cover +3.7 g, the RX move and the wire re-route). The low modes now sit 0.3-0.5 % lower (14.33 vs 14.38 Hz, 26.96 vs 27.09 Hz; nominal / petg / rigid+rot kd).
  - The fin13-era CAD state was never committed (it went into 3310868a together with later edits), so it cannot be restored exactly.
- **Second cause, found in the check:** with the default `A_FC_SOFT=1` the CAD `avionics_g` already contains the drawn soft mount (215.71 g vs 212.43 g hard mount, +3.28 g), and `mod_all` adds `mount_net_g` 3.34 g at the FC node again. That double-counts the mount mass. Every run here uses `A_FC_SOFT=0`, the fin13 method (CAD without the mount, plus the lump).
- Because of the residual, all three positions were run in one job on the same code. The forward / flying comparison is like for like. The extractor `mk_t123.py` reproduces the stored gen_params vectors exactly from `fin13.json` (`check_fin13_extract.txt`).

## 3. 72-case results (zeta 0.40 mount, f_trans 39 / 40 / 39 Hz, f_rot 95 / 155 / 95 Hz, FC at s+0.075, mass 1.931 kg)
Source: `T123_data/t123_72.json`, `t123_72_table.txt`, log `t123_72.log`. Each row is 72 cases (24 bound groups x kd / nom / hi).

| pack CG x (CAD) | GM pit / rll / yaw (min over x1.0 / 0.8 / 1.2) | FC window 1 / 0.5 % | FC sweep 1 / 0.5 % | worst sweep case | A-P10 (b) | A-P10 (c) |
|---|---|---|---|---|---|---|
| -45 mm (fin13 as run, not buildable) | 5.97 / 2.72 / 2.37 | 4.42 / 4.46 | 17.59 / 29.36 | nominal, petg, rigid+rot, kd, 10,925 rpm | pass | pass |
| **-37 mm, CAD forward stop** | 5.97 / 2.68 / 2.19 | 4.71 / 5.10 | 19.22 / **32.46** | nominal, petg, rigid+rot, kd, 10,900 rpm | **FAIL** | pass |
| **-8 mm, flying (aft stop)** | 5.79 / 2.44 / **2.16** | 6.05 / 6.52 | 37.54 / **66.34** | lower, petg, rigid+rot, hi, 11,325 rpm | **FAIL** | pass |

Sensitivity rows at the flying position (same 72 cases):
- zeta 0.30: sweep 29.02 / 51.52 (FAIL), GM 5.36 / 2.48 / 2.16.
- All mount frequencies x0.9: sweep 33.40 / 59.02 (FAIL), GM 5.12 / 2.37 / 2.16.

Failing flying cases (sweep > 30 at either zeta): 13 of 72. By pack bound: rigid+rot 8, pad stiff 2, pad soft 1, pad nom 2. By cell / hub: nominal / 6061 8, lower / petg 3, nominal / petg 2.

Worst GM cases at the flying position:
- pitch 5.79 (lower, 6061, pad nom, hi, x1.2)
- roll 2.44 (lower, petg, pad soft, hi, x1.0)
- yaw 2.16 (nominal, 6061, pad soft, kd, x1.2)

**D-185 (a), information only (AM-106).**
- Band 95.6-325.2 Hz (in the 1.931 kg model).
- Cases that flag a strong mode in the band: -45 mm 30 of 72; forward stop 28 of 72; flying 42 of 72.
- Against the old fixed 94-321 Hz band: 30, 28 and 50 of 72.

**Run time.**
- fin13: 72 tasks in 360 s (`T115_data/fin13.log`, real 6 m 09 s).
- This job: 216 tasks (3 positions x 72) in 1,133 s (real 18 m 58 s). That is 3.1x fin13 wall time for 3x the cases, or 378 s per 72 cases (1.05x).
- The single job exceeds 2x fin13. The per-72 rate does not. Reproduction runs: 51 s and 25 s. Lever screen: 70 s.

## 4. Lever screen (FAIL path; SCREEN ONLY, nominal group = nominal cell, 6061 hub, 50A pad / tray 24, kd / nom / hi; flying position)
Levers come from T115_report.md, have no added mass (AM-104) and are not designed. Script: `T123_data/t123_levers.py`. Results: `lev.json`, `lev_table.txt`, `lev.log`. Values are the worst of kd / nom / hi.

| lever (catalogue ref) | FC sweep 1 / 0.5 % | window | GM pit / rll / yaw | screen result |
|---|---|---|---|---|
| L0 flying baseline (nominal group) | 32.54 / 61.22 | 5.86 | 6.86 / 8.12 / 2.16 | fail |
| L1 modify: FC mount all frequencies x0.8, smaller pad section (T115_report 5.3; T115_impl E1 sensitivity family) | 24.24 / 45.60 | 4.44 | 4.81 / 8.00 / 2.16 | fail (-26 %) |
| L2 rearrange: FC at node s+0.150 (T115_report 5.4 FC station sweep) | 29.24 / 54.45 | 5.85 | 9.62 / 8.12 / 2.16 | fail (-11 %) |
| L3 rearrange: pack on the opposite tray face, z mirrored (T115_report M4) | 32.45 / 59.98 | 6.16 | 6.65 / 8.12 / 2.23 | fail (-2 %) |

No screened lever brings the 0.5 % sweep under 30 on the nominal group alone; the governing 72-case row (66.34) sits in another group. The failure is set by the pack position: the same mount passes at -45 mm (29.4), fails at -37 mm (32.5) and fails 2.2x over at -8 mm (66.3). This matches the pre-E2 screen trend (T115_report.md lines 37-39: window 20.1 / 26.5 / 34.4 at pack -10 / +10 / +22.5 mm). Per the brief, no redesign was done. A-P4 (pitch use and landing need the aft pack) and A-P10 (vibration) now conflict, and the failure-resolution ladder applies (audit C1). Not run: any 72-case lever confirmation, combined levers, and the audit's option of fixing the pack at the aft stop (that is the flying row above, so it does not help).

## 5. gen_params_a.py vibration entries: exact replacement values (worse of the two buildable positions per entry, CAD forward stop -37 mm vs flying -8 mm; not applied)
Element-wise worst, in the existing order:
- vib_fc: kd 1 % / kd 0.5 % / nom 1 % / nom 0.5 % / hi 1 % / hi 0.5 %, max of sweep and window over the cases of that kind.
- gm_*: pit / rll / yaw x kd / nom / hi, min over the cases.
- Flying position vectors (`t123_72_table.txt`): vib_fc [34.07, 59.97, 36.53, 63.43, 37.54, 66.34]; gm_nominal [9.77, 8.38, 6.16, 3.82, 3.03, 2.44, 2.37, 2.16, 2.16]; gm_shifted [6.16, 7.29, 9.48, 5.28, 6.06, 3.43, 2.37, 2.37, 2.37]; gm_shifted_up [6.25, 5.97, 5.79, 2.98, 2.72, 2.6, 2.16, 2.37, 2.48].
- Forward stop vectors: vib_fc [19.22, 32.46, 19.06, 31.72, 11.08, 13.38]; gm_nominal [9.92, 10.08, 7.52, 4.45, 3.38, 2.68, 2.44, 2.44, 2.44]; gm_shifted [6.35, 7.64, 9.77, 5.36, 6.16, 3.82, 2.19, 2.41, 2.41]; gm_shifted_up [6.75, 6.25, 5.97, 3.32, 2.98, 2.81, 2.44, 2.44, 2.48].

Replacement lines (source id stays SRC-A-T115 until a T-123 source is registered in claims_a0_base.py: the owner's action):

```
"vib_fc_ms2": V([34.07, 59.97, 36.53, 63.43, 37.54, 66.34], "m/s2", "SRC-A-T115", "Forced response at the FC, worst over the 72 cases and over the two buildable pack positions (CAD forward stop x -37 mm and flying aft stop x -8 mm; the flying position governs every element), order kd 1 % / kd 0.5 % / nom 1 % / nom 0.5 % / hi 1 % / hi 0.5 % (sweep 6,000-11,415 rpm; worst 66.34 at zeta 0.5 %, lower cell / PETG hub / rigid+rot pack, hi, 11,325 rpm; window 6.05 / 6.52 m/s2); forward stop alone 32.46. T-123a (AM-112, audit C1): fin13 re-run at the real pack positions (fin13 itself had the pack at x -45 mm, the -8 mm move counted twice: t115_s13.py XP - 8e-3 with XP already from PACK_X incl. T115_PACK_DX), same mount (inclined Sorbothane 30 pads 4.0 x 4.0 x 6.35 mm, 39 / 40 / 39 Hz, rotations 95 / 155 / 95 Hz, zeta 0.40), FC at s+0.075, arms 10x8, D-271 elevons, cups / doublers, mass 1.931 kg, CAD read with A_FC_SOFT=0 + mount lump (mechanism/out/T123_data/t123_72.json, t123_72_table.txt; T123_vib_flying.md). EST: pad stiffness, zeta, collar patch kept at the drawn x. FAILS the 30 m/s2 limit at both positions", est=True),
"gm_nominal": V([9.77, 8.38, 6.16, 3.82, 3.03, 2.44, 2.37, 2.16, 2.16], "-", "SRC-A-T115", "Minimum gain margin over the 72 cases at the nominal mode frequencies and over the two buildable pack positions (forward stop x -37 mm, flying aft stop x -8 mm; flying governs every element), order pit / rll / yaw x kd, nom, hi (min pit 6.16, roll 2.44, yaw 2.16). T-123a (AM-112): fin13 mount and model at the real pack positions (mechanism/out/T123_data/t123_72.json, t123_72_table.txt; T123_vib_flying.md). EST as fin13", est=True),
"gm_shifted": V([6.16, 7.29, 9.48, 5.28, 6.06, 3.43, 2.19, 2.37, 2.37], "-", "SRC-A-T115", "Same, all flexible modes shifted -20 % (FE scale 0.8), worse of forward stop (x -37 mm) and flying (x -8 mm) per element (yaw kd 2.19 from the forward stop, the rest from the flying position). T-123a (mechanism/out/T123_data/t123_72_table.txt; T123_vib_flying.md)", est=True),
"gm_shifted_up": V([6.25, 5.97, 5.79, 2.98, 2.72, 2.6, 2.16, 2.37, 2.48], "-", "SRC-A-T115", "Same, all flexible modes shifted +20 % (FE scale 1.2), worse of forward stop (x -37 mm) and flying (x -8 mm) per element (flying governs). T-123a (mechanism/out/T123_data/t123_72_table.txt; T123_vib_flying.md)", est=True),
```

Claim effect (by the existing calc rules, not run):
- CL-A-VIB-FC 66.34 vs <= 30: **FAIL**.
- CL-A-VIB-GM 2.16 vs >= 2.0: pass (+8 %).
- CL-A-VIB-GM-SHIFT min(2.19, 2.16) = 2.16: pass.

## 6. TP-10b text (for TEST-PLAN-O4B.md; not applied)
**Step 1 replacement wording (exact):**
"1 Setup | Fully assembled airframe as flown (4 motors with props and nuts, ESC, FC on its soft mount (carrier, 4 inclined Sorbothane pads), wiring, pack on the tray with both straps and the pad, fins), **with the pack at the flying position: slid to its aft stop, the full 29 mm aft travel (common.py TRIM; pack CG CAD x -8 mm), the position flight is allowed in (TEST-PLAN-O4B.md lines 350-352)**. Weigh it (G02 scale) and mark the pack position on the tray. Repeat the motor-station driving-point sets of step 4 with the pack at its forward stop (CAD x -37 mm) only if the flying-position result passes, for the record. Hang it free-free from two soft elastic cords (bungee loops, 0.6 m or longer) round the spar at |y| 0.15 m, level, nose up not required: the rigid-body hang modes must be < 2 Hz (check by one tap and the FFT; if not, lengthen the cords). The FE is free-free. |"

**FC mount mode pass band (M9), new row after step 7 (exact):**
"7b FC mount | Tap the FC carrier (not the board) in x, y and z with the FC IMU logging on the mount as flown. Pass: the three translational mount modes lie within 35-40 Hz (model 39 / 40 / 39 Hz; 35 Hz = the x0.9 sensitivity row, the lowest analysed over 72 cases), the rotational modes within 85-95 Hz about x and z and 140-155 Hz about y, and the measured damping zeta >= 0.30 (model 0.40). A translational mode above 40 Hz fails: the FC sweep rises with mount stiffness (T115_impl.md fin12d, record of fin13). On a fail, the pad section is re-sized and the T-123 72-case set re-run with the measured frequencies before any flight. **This band is provisional: at the flying pack position no analysed mount frequency passes A-P10 (b) (T123_vib_flying.md: 66.3 m/s2 at x1.0, 59.0 at x0.9, 45.6 at x0.8 on the nominal group), so the band must be re-derived from the design that closes C1.** |"

## 7. Files (all new, `redesign/qp/A/mechanism/out/T123_data/`)
- Scripts:
  - `t123_setup.py`: registration, pack x from the CAD.
  - `t123_run.py`: runner.
  - `t123_run_lev.py`: lever runner.
  - `t123_levers.py`: lever registration.
  - `cmp_repro.py`: reproduction check.
  - `mk_t123.py`: tables and params.
- Inputs: `t123_names.txt`, `repro_names.txt`, `repro0_names.txt`, `repro_cases.txt`, `lev_names.txt`, `lev_cases.txt`.
- Results:
  - `t123_72.json`, `t123_72_table.txt`, `t123_72.log` (216 cases: -45 / -37 / -8 mm)
  - `repro.json`, `repro.log`, `repro_compare.txt`
  - `repro0.json`, `repro0.log`, `repro0_compare.txt`
  - `check_fin13_extract.txt`
  - `lev.json`, `lev.log`, `lev_table.txt`

Not run: 72-case lever confirmation; the default soft-mount CAD (`A_FC_SOFT=1`) without the double count; any SITL or rigid-body check.
