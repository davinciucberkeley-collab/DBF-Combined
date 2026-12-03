# Review: T-114 (D-271) and T-115 (D-272), fresh reviewer, 2026-12-02

Scope: working tree on redesign/v1. Not run (per brief): collide_a, a_assembly, collide_glb_a, refresh.py. `run_all.py` skipped: it rewrites tracked claims.*.json / out/ files.
Criteria: CLAUDE.md hard constraints and working rules; docs/spec-amendments.md AM-102..AM-107; docs/reference/agent-standard/LOCAL.md (no `standards/` folder exists in this repo; LOCAL.md maps it to CLAUDE.md, docs/requirements.md, REQUIREMENTS-A.md, REVIEW-STYLE.md).

## Validators run
- `python -I tools/ledger_audit.py`: 113 requirements, 116 tasks, 0 errors.
- `python -I redesign/qp/A/bom_a.py` (read-only): Goods 1,416.24; tax 145.16; shipping 82.78; FAA 5.00; spend 1,649.18; crash reserve 348.47; **Total 1,997.65; Margin 2.35**. +30 % on unverified: 2,110.14 (margin -110.14), G7 FAIL (pre-existing, unchanged by this batch).
- Not run: run_all, 3-D gates (brief).

## Verdict
No blocker. 4 major, 7 minor. The cup FEA "all rows pass" conclusion is not demonstrated (M1). The remaining majors are one stale source line, one buildability/fidelity problem and one set of stale design records.

## Findings

### Major
**M1. Cup FEA conclusion over-reaches its own ladder** (`T115_cup_fea.md` FINAL section; `structures/fea_arm.py`)
- The sleeve-to-collar step spot (-4.4, 3.5, 7.7) rises monotonically: F1 2.4 / 2.5 / 2.8 / 3.4 and S2 9.7 / 10.0 / 11.2 / 14.0 MPa at cells 0.30 / 0.20 / 0.12 / 0.08. The 0.12 -> 0.08 step is +21-25 % for a 1.5x refinement, i.e. about h^-0.5. That is the same growth the same note gives for the web-end ladder (S3 26.8 -> 33.6, +25 %), which it classes as SINGULAR ("a peak there has no meaning; the geometry must be fixed"). The step is called "a mild inside corner ... margin covers it". The two cases get different treatment with identical evidence.
- Extrapolating at h^-0.5 puts S2 at about 28 MPa at a 0.02 mm cell, i.e. utilisation 1.4. The 0.56 / 0.70 figures hold only because the cell was stopped at 0.12 / 0.08 mm.
- "Even a doubling of the F1/S2 peak stays under 1.0" is false for S2: 0.56 x 2 = 1.12 and 0.70 x 2 = 1.40 (F1 0.37 x 2 = 0.74 is fine).
- The arithmetic itself checks out: F1 2.8 x 2.156 / 20 = 0.30; 3.4 -> 0.37; S2 11.2 / 20 = 0.56; 14.0 / 20 = 0.70; S3 7.1 / 20 = 0.36. Allowable 20 MPa is unchanged (ALLOW['petg']).
- Required: either (a) blend the step (a fillet or taper is a one-number CAD change like the web-end fix) and re-ladder, or (b) state the stress at a physical length scale (printed corner radius is at least 0.2 mm, nozzle 0.4 mm) and say so, and delete the "doubling" sentence. Until then the cup rows should read "pass on mesh <= 0.12 mm, step spot not converged".
- The first-listed neck hot spot (CAD-faithful 1 mm ladder) is correctly judged NOT singular (13.9 / 14.6 / 12.8 / 13.6 / 14.0 over a 4x cell range). The singular web-end finding and fix are sound.

**M2. Print orientation is not consistent in `a_build_steps.py`** (`cad/a_build_steps.py:258`)
- Line 256 says "sleeve (arm axis) vertical, motor plate standing as a wall (D-272 ... interlayer 0.63)". Line 258, in the same step, still has `orient='plate flat, shaft axis up (ARMS.md)'`. That field drives the film "make-it" beat (docstring line 21), so the film will show the orientation that fails the 9.5 MPa interlayer check at the neck peak (S2 1.06 plate-flat).
- `make_build_guide_a.py:164` and `structures/arm_cup_checks.py:120` are correct (sleeve vertical / "sleeve-up (D-272)").
- Generated `BUILD-GUIDE-A.md:516` still reads "Print CGE-003 (4.3 g each, plate flat on the bed, shaft axis up, ARMS.md)" and line 79 lists 9.0 g (printed basis is now 11.57 g). It must be regenerated after fixing line 258. `a_build_steps.py:254` also still says "Cup 4.3 g".
- Interlayer arithmetic is right: sleeve-up S2 6.0 / 9.5 = 0.63; plate-flat 10.1 / 9.5 = 1.06. Caveats: 6.0 MPa is the 0.12 mm value at the neck peak; the +25 % seen at 0.08 mm for the step gives about 7.5 / 9.5 = 0.79, still under 1.0. Also the allowable 9.5 MPa and the 30 N strike load are EST (stated in the note, no coupon).

**M3. Damper grade is recorded two ways (35,000 vs 50,000 cSt)** (brief item 3 said 50,000)
- Code and CHANGE-LOG D-271 are consistent at 35,000 cSt: `wing.py:571` DMP_MU 34.09 (x2.8), `wing.py:947`, `gen_params_a.py:208` damper_slew_nm 0.02744, `a_build_steps.py:400`, BOM R12 title. That is the intended final.
- Stale 50,000 / x4 records still in the tree: `mechanism/out/T114_design.md` Addendum ("Chosen ... 50,000 cSt, DMP_C x4 ... slew 0.0392"; no addendum recording the move to x2.8); `proofs/claims_a0_base.py` SRC-A-D195FL text "damper c x4 (4.12e-3 ...)" while its title says 35,000 cSt; `mechanism/linkage_loads_check.py:85` comment "DMP_C x4"; BOM R12 note "price of the 50,000 cSt grade". A source-record that cites x4 under a 35,000 title is a traceability fault (R-GEN-01).
- The 35,000 design rests on EST (c proportional to viscosity; cold factor 1.71 from the Dow PMX-0210 data sheet). Flutter lowest onset 30.0 vs 28.8 m/s (+4 %) and servo factor 1.644 / cold 1.596 are thin on EST inputs. D-271 says so; just keep TP checks.

**M4. Doubler bore drawn at 10.2 mm, stock is 10.0 mm nominal** (`wing.py` DBL_RI = TUBE_RO + 0.0001; BOM R08)
- The hub doublers are cut from RMRC 12x10 stock (ID 10.0 nominal, vendor ID tolerance "-" per the wing.py comment) to slide over a 10.0 mm arm OD. The CAD draws a 10.2 mm bore (0.1 mm epoxy gap) that the stock tube does not have; a zero-clearance slide fit on CF is not buildable without reaming, and reaming a CF tube ID thins its 1.0 mm wall to about 0.9 mm. The comment ("reamed / sanded ... check on arrival") shows the team knows, but the CAD, mass and the hub-sleeve geometry (doubler OD 12 -> sleeve bore) assume the 10.2 mm bore, and no strength row covers the reamed doubler.
- Required (CAD-fidelity rule: unknown dims marked; no invented part): mark the doubler bore as "—/needs measurement on arrival" in the parts table and add a fallback (10.5 / 11 mm CF stock is not in the BOM; or bond the doubler as a pre-wrapped CF sleeve). It also affects BOM R08 qty 2 (4 x 36 mm doublers from the second tube: fits, 144 mm of 1 m).

### Minor
- m1. Cup fillet prism names still say "fillet 1 mm" and the web name says "y -16.5..+3.5" (`wing.py` ~1353-1363) after CUP_FIL = 2 mm and CUP_WEB_Y0 = -25 mm. Names appear in parts reports; update.
- m2. Mass offsets are a thin-margin pass. CL-A-STALL-PRED passes at 17.999 vs 18.00 (CHANGE-LOG D-272: "about 0 %"). O1 (splice allowance 30 -> 20 mm) lowers the predicted wire mass, not necessarily the wire used (T115_mass_options O1 says so); O2 (cover 0.5 -> 0.4 mm) has no sheet source ("not found") and no panel-mode check, and the cover encloses the soft-mount node. The claim limit is NOT relaxed (claims_a1_flight.py diff shows no change to CL-A-STALL-PRED). Treat the pass as "not failing", decided at TP-11 / weigh-in. Simpler: no change recommended unless the weigh-in disagrees; the mass chosen is honestly stated.
- m3. D-272 deviates from what AM-107 literally approved: pack 8 mm not 10 (10 mm collides with the hub conduits), Sorbothane 30 duro in 4 mm inclined strips not 50 duro on an X plate. CHANGE-LOG gives reasons, but the deviation should be reported to the user as a decision the user may veto. Also FC sweep margin is 1.3 % (29.6 vs 30): the CHANGE-LOG states any mass or stiffness change at the FC node needs a re-run; Sorbothane properties come from Data Sheet 101 via `knowledge/fc-soft-mount-2026-12-02.md` (sourced), kz (Gent, "not re-read") and G = E/3 are EST.
- m4. CL-A-VIB-IN-BAND limit removed (`claims_a2_struct.py`, `limit=("<=", 0)` deleted) and A-P10 rewritten. Authorised by AM-106 ("Use forced response"), the forced-response limits (FC <= 30 m/s2, GM >= 2.0, 72 cases) are kept, so this is not a silent relaxation. But `docs/task-ledger.md` T-115 acceptance still says "limits unchanged"; update it to cite AM-106.
- m5. Ledger mapping: T-116 is the mass-gate row (D-273), not the cup FEA / offsets; D-272 carries both. CL-A-MASS-PRED limit (1.470 kg -> 20 kg), CL-A-CUTS-REQUIRED retirement and mass-gate rewrite are D-273 under AM-103 (user amendment, "mass is not a hard constraint"), outside this batch's scope but present in the diff; not scored.
- m6. M3 bolt centre to plate edge 4.48 mm = 1.3 d (< 2 d, 6 mm guideline); unchanged since D-197 and now documented in the cup note. Printed horizontal holes (lead hole 4.8 mm, M3 pattern) with the sleeve-vertical orientation need bridging / supports; the build step does not mention them.
- m7. BOM prices from snippets: S1 Sorbothane $14.98 + $8.95 ship (eBay page 403), V07 microSD $21.30 (third-party price 2026-10-04; Amazon-sold $6.49-11.99 out of stock), R16 10x8 tube $14.50 (page not re-opened, URL a category page). All are labelled U / EST in the CSV, so criterion (1) is met. Margin $2.35 cannot absorb a price error; the next order sheet should re-read S1 and R16 first.

## Judged criteria (scorecard)
| # | Criterion | Result | Reason |
|---|---|---|---|
| 1 | Every number cites a source or is labelled EST / "—" (CLAUDE.md working rules) | PASS | Glass shear 25, strap bond 5, CF bearing 220, shear-out 30, G_skin 3.0 GPa, Sorbothane kz, interlayer 9.5, pad dims are all labelled EST; sourced values cite knowledge/*.md and Data Sheet 101. M3 notes the stale x4 record. |
| 2 | Limits never relaxed (claim limits before / after in the diff) | PASS with notes | No numeric limit loosened: CL-A-STALL-PRED 18.00, flutter 28.8, linkage allowables (foam 85.8 kPa, PETG 20, skin 25, strap 5 EST) unchanged; PETG 20 -> CF 220 bearing allowable follows the material change and is EST. CL-A-VIB-IN-BAND limit dropped per AM-106 (m4). Mass-gate limit changes are D-273 / AM-103 (m5). |
| 3 | CHANGE-LOG D-271 / D-272 match the code | PASS with notes | Verified: pack DX -0.008 (common.py), TRIM_FWD 0, arm 10x8 (wing.py ARM_OD/ID), cup bore 10.2, CUP_R 6 and CUP_COL_RO 7.0 (trials reverted), CUP_FIL 2 mm, CUP_WEB_Y0 -25 mm, COV_T 0.0004, splice 20 mm, doubler hole z0 4.0 (1.1 mm inside 5.1 bore), hub hole 5.0 (1.0 inside 6.0), HORN_HOLE_D 1.067, ARM_HOLE_D 1.90, damper 35,000 cSt / mu 34.09. The brief's "50,000 cSt" is the stale T114_design.md addendum (M3). Sorbothane 30 duro 4 mm x 6.35 mm at 35.26 deg matches electrical.py SB_S / SB_PHI. |
| 4 | FEA conclusion follows from the ladder | FAIL | M1 (step spot unconverged, treated inconsistently with the web end; "doubling" claim false for S2). Utilisation arithmetic PASS; interlayer arithmetic PASS; sleeve-up orientation inconsistent in a_build_steps.py (M2). |
| 5 | BOM total / margin consistent | PASS | bom_a.py output 1,997.65 / 2.35 equals the CHANGE-LOG row; spend 1,649.18 + reserve 348.47 = 1,997.65; margin 2,000 - 1,997.65 = 2.35. SparkFun group is gone with V07 so the $8.00 shipping drop is valid. CLAUDE.md still shows the old $1,992.19 / $7.81 (conductor-owned, update on the next status edit). |
| 6 | CAD-fidelity rule (no stand-ins; unknown dims marked) | FAIL (M4) | Spacers AVN-012, carrier AVN-011, wedges AVN-013 are marked EST with vendor part "-". The doubler bore (10.2 mm) is drawn where the real stock is 10.0 mm. |

## Process
`plans/agent-log.jsonl` does not exist in this repo (LOCAL.md maps process records to the ledger and docs/session-state.md). Agents, models and steps for T-114 / T-115 / T-116 could not be read from a log; the notes name conductor decisions (sub-decisions A, C, D, E, O1-O3, O7) and builder / scout sessions (T115_mass_options.md is a scout record) but not models or step ids. Process miss: the log needed for the Process section is missing, so the standard's per-agent record cannot be checked. Also the ledger row T-115 is still IN PROGRESS and T-114's evidence field is not closed.

## Non-blocking suggestions (simpler / removable)
- Fix the step in M1 with the same device as the web end (one constant, same prisms); it is simpler than arguing the margin.
- Delete the superseded 1 mm ladder and the earlier fillet-trial table once M1 is resolved; the FINAL section is the record and the file is long.
- Delete the stale x4 / 50,000 cSt records (M3) instead of keeping both.
- The FC carrier, spacers and wedges (AVN-011/012/013, 3.02 + 0.08 + 0.35 g) add parts; if the sweep margin allows after a re-run, test whether the wedges can be merged into the carrier print.
- Splice allowance 20 mm and cover 0.4 mm were taken as mass paper cuts; if the weigh-in shows no stall problem, revert O1 to the honest 30 mm.

## Files
- C:\Users\dillo\Downloads\Berkeley\Fall\Capstone\DBF-Combined\redesign\qp\A\mechanism\out\T115_review.md (this file)
