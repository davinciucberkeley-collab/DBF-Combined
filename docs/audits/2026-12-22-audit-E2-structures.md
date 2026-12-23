# Audit lane E2: structures, landing, vibration, mechanisms, elevon load path (T-290)

Date 2026-12-22. Reviewer: Opus, fresh. Design state D-288 (1.9788 kg, 0.95 m wing, 141.7 s hover budget).
Audit only: no design, CAD, BOM, parameter or claim file was changed. Paths are from the repo root; `A/` = `redesign/qp/A/`, `E2/` = `redesign/qp/A/mechanism/out/T286_data/E2/`.
EST = estimate. CALC = my own arithmetic. "-" = unknown.

**Result: 1 BLOCKER, 8 MAJOR, 11 MINOR, 4 NOTE.** The four things to settle first: the foot pad foam (E2-1), the balance-strip tabs (E2-2), the hinge damper pass line (E2-3) and the hub bore sizes in the build guide (E2-4).

Severity: BLOCKER = settle before parts are ordered. MAJOR = settle before that part is made, or before flight. MINOR = wrong or stale, no change to the design expected. NOTE = information.

## 1. Checks run

| Check | Result | Raw output |
|---|---|---|
| `python -I tools/ledger_audit.py` | 126 requirements, 294 tasks, 0 errors | console |
| `python -I redesign/proofs/build_graph.py --root redesign/qp/A --out E2/proofs --dataset concept-a --strict` (the call `run_all.py` wraps, sent to my folder so no tracked file changed) | exit 0; "fails 0"; 266 UNVERIFIED, 20 PROPOSED, 319 CHECKED, **0 VERIFIED**; "every stored number re-computes"; body of CHAIN.md identical to the committed one | `E2/build_graph.txt`, `E2/proofs/` |
| `python -I redesign/qp/A/bom_a.py` | total 1,983.71, margin 16.29; with +30 % on unverified lines the margin is -57.68 | console |
| Elevon flutter, least damping that keeps 28.8 m/s, repo model `structures/fixes2_run.py` imported unchanged, 12.4 g elevon | c_min 8.85e-4 N m s/rad with the 10.0 g lead (kd corner) | `E2/flutter_c.py`, `.txt` |
| Same with the lead strip removed | c_min 1.36e-3 (kd), 1.19e-3 (nom), 1.39e-3 (hi) | `E2/flutter_nolead.py`, `flutter_nolead2.py`, `.txt` |
| Hand checks: arms, spar, stop tabs, lead mode, foam energy, servo rail, rib torsion, wind tip-over, strap, gyro, cup screws | in the findings | `E2/hand.py`, `hand.txt` |
| Read: `linkage_loads_check.json`, D286 landing and load-path rows, T151B flutter, T083b rows, T115 cup FE, T151D vibration | in the findings | files named in the findings |

Not run, by instruction: SITL, landing, FE, vibration. Not run: the CAD gates `collide_a.py`, `collide_glb_a.py`, `a_assembly.py` (`A/cad/out/report.json` was already deleted and `_job.json` already modified in the working tree before I started; I left both alone).

## 2. Open items: where each stands

| Row | State | What is unproven | What closes it |
|---|---|---|---|
| T-076 | VERIFIED COMPLETE; test items moved to T-100 | nothing here | closed |
| T-100 | BLOCKED on bench | pad foam, 6061 / CF bond, airframe modes, stall CLmax | TP-3 (after E2-1), TP-4, TP-10b, TP-11. Only TP-3 can and should move earlier |
| T-114 | Analysis done: every current row in `linkage_loads_check.json` passes | three EST allowables: glass shear 25 MPa, strap bond 5 MPa, CF cheek bearing 220 MPa | TP-15 to TP-18, but only after they are rewritten (E2-5): as written they test the old elevon |
| T-135 | Findings fixed in source. The row still says blocked on a decision | its stall, stroke and re-run reasons were overtaken by D-277 to D-288 | edit the row text; the bonded-pad proof text needs its third review |
| T-137 | BLOCKED | motor and X-mount mass | weigh on arrival (W-1) |

The four "proposed, not verified" claims (HORN-RIB-COUPON, HORN-STALL-STEP, ELEVON-TORSION-COUPON, HORN-STALL-BENCH) are tests with no value yet. **No analysis can close them. They must stay proposed until the coupons are run.** The hangar should show them as "awaiting test", not as failures and not as passes.

## 3. Findings

### E2-1 No foam that meets the landing pad specification has been identified
- **Severity** BLOCKER. **Status** extends KNOWN OPEN T-100 (new: data-sheet numbers).
- **Evidence.**
  - TP-3 accepts only a crush force of 37.5-39.0 N per foot, damping zeta 0.02-0.05 and 22 mm of stroke (`A/TEST-PLAN-O4B.md` l.86, l.88). That is +-2 % on force.
  - On the 12 x 15 mm pad, 37.5 N is a flat 208 kPa (CALC).
  - `A/structures/landing_a.py` l.96 and l.112 model an elastic ramp to a flat plateau. Closed-cell foam does not do this: it gets stiffer all the way.
  - Published compression, read today at foamorder.com/material-safety/closed-cell-foam: cross-linked PE 2 / 3 / 4 lb: 9 / 15 / 17 psi at 25 % and 18 / 28 / 30 psi at 50 %. EVA 2 / 3 / 4 lb: 5 / 9 / 10 psi and 13 / 21 / 24 psi. (The page does not label the two tables; matched by order.)
  - A curve through those points gives, at 22 mm on our pad, 82 % of the energy the model needs for the best grade (PE 4 lb) and 31-59 % for EVA (`E2/hand.txt` row 8). Matching the energy with a bigger pad raises the end force to about 75-100 N, against the 41-56 N peak the frame was checked for (TEST-PLAN l.88).
  - BOM T7 / T8 ($23.79, $24.69) link to an Amazon **search page**, with no grade or compression data.
- **Cause.** The foam was specified from the simulation, then never matched to a real foam.
- **Effect.** The 20.52 / 22 mm stroke, 2.72 / 3 deg tilt and fin rib 1.028 all rest on this idealised pad.
- **Fix.**
  1. Do not buy T7 / T8 from the search links. Replace each with a product whose data sheet states compression at 25 % and 50 %.
  2. Add a third candidate at $0: **crushable XPS** cut from the wing-core offcut (BOM R01). A crushable foam has a near-flat plateau, which is what the model assumes. Size the area from a measured crush stress: area (mm2) = 37,500 / stress (kPa); 150-250 kPa gives 250-150 mm2. It is single-use: carry spare pads. My pick, EST until tested.
  3. Add a measured force-stroke table as an option in `landing_a.py` (replace the ramp and plateau at l.96 / l.112 when a table is given). Lane S1 then re-runs the 10 cases.
  4. Rewrite the pass line of TP-3 from "Fp and zeta inside a box" to "the measured curve, put in `landing_a.py`, passes stroke <= 22 mm, n <= 12 g, tilt <= 3 deg, rib RF >= 1.0 and the x2.23 load-path rows".
  5. Test the foam before the pads and feet are made. A static crush test needs only a scale and caliper.
- **Pass check.** All 10 cases pass with the measured curve.
- **Cost.** XPS $0; about 0 g; one day of testing. **Owner** source edit, then bench test TP-3. **Confidence** high that no candidate is identified; medium on XPS.

### E2-2 The balance-strip tabs are the elevon stops, and they cannot carry the stop load
- **Severity** MAJOR. **Status** NEW. FIXES.md l.39 and l.167 already list the bond strength as unmeasured.
- **Evidence.**
  - `A/cad/amodel/wing.py` l.429-433 and l.500: two PETG / CF strips 6 x 1.2 mm per elevon hold the lead **and** touch the stop bosses at +-21 deg.
  - Their only joint is a butt bond of 6 x 1.2 = 7.2 mm2 on the elevon nose, 0.4 mm glue gap (`A/cad/a_build_steps.py` l.458).
  - Servo stall against the stop: 0.521 N m, 22.7 N per tab, **175 MPa** at the root, 251 MPa with the 1.4375 factor (`E2/hand.txt` row 4). Repo allowables: PETG 20 MPa, epoxy 2.0 MPa EST. TP-18 deliberately applies this load, so the test would break the part.
  - At a 3.4 g gust the lead alone gives about 2.3 MPa in the butt joint (5 g x 3.4 g x 19.6 mm / 1.44 mm3, CALC), already above 2.0 MPa before any factor.
  - The lead on its tab resonates at 61-132 Hz for a tab modulus of 2.1-10 GPa (row 5). The propeller 1P is 116-137 Hz in hover and 124 Hz in cruise (`A/structures/structures_run.md` s4).
  - `linkage_loads_check.py` takes the whole stall torque into "the outboard stop", but no claim checks the stop or the tab. The WNG-007 parts appear in CHAIN.md only under flutter and collision.
- **Cause.** The part was sized for mass balance (D-187). FIXES2 later gave it a second job without a strength check.
- **Consequence if one comes off.** Loose lead in the hinge area. The damper alone still prevents flutter in the model (E2-3).
- **Options.**
  - A (my pick, smallest change): replace each tab by a **CF plate on edge**, 4.0 mm deep x 1.0 mm (two layers of BOM T2 0.5 mm sheet), and run it at least 15 mm into a slot in the elevon, bonded and tied to the glass skin like the horn rib. Root stress 94 MPa, 136 factored, vs 350 EST; lead mode about 800 Hz. $0, about +0.2 g per elevon. Needs CAD (`BAL_ARM_W`, `BAL_ARM_T`, `bal_arm_loop`, `boss_loop`, cap clearance), the 3-D gates, and a new claim. Local crushing at the boss and the PETG cap wall (22.7 N on a 0.6 mm wall) must be checked in the same step.
  - B (simplest part count): delete the lead, tabs and four caps. The damped elevon is still stable at the design damping: c_min 1.39e-3 vs 1.98e-3 hot. Saves about 21 g of balance parts plus the caps. It loses the half-full damper case (9.9e-4) and the mechanical stops, so new stops are needed. It moves the CG forward. A real alternative, but too large a change for January without a trade.
- **Re-run** collision, assembly, `run_all`, flutter with the new tab mass. **Pass** a new claim "stop tab at stall x 1.4375, MS >= 0", and TP-18 with no crack.
- **Owner** source. **Confidence** high on the load; the tab modulus is unknown.

### E2-3 A hinge damper that meets the written pass line can still flutter
- **Severity** MAJOR (flight safety). **Status** NEW.
- **Evidence.**
  - Written pass line: c >= 7.1e-4 N m s/rad at 25 C and >= 4.0e-4 at 50 C (`A/proofs/claims_a2_struct.py` l.38; `A/proofs/claims_a0_base.py` l.150).
  - With today's 12.4 g elevon and 10.0 g lead the model needs **8.85e-4 at the operating temperature**. At 7.1e-4 and at 4.0e-4 it is unstable below 28.8 m/s, for hinge stiffness 0.11-0.58 and 0.01-0.75 N m/rad (`E2/flutter_c.txt`).
  - With no damping at all it is already unstable below 18 m/s, the cruise speed, in part of the stiffness range.
  - The design damper (3.295e-3 at 25 C, about 1.98e-3 hot) passes with margin. The half-full case (9.9e-4) passes by 12 %.
  - `A/TEST-PLAN-O4B.md` has no damper test. `A/cad/a_build_steps.py` l.403 says the damping is "not testable by hand".
- **Cause.** The line was set for the 9.6 g elevon and 15.6 g lead and never updated at T-077 p8 or D-271.
- **Fix.**
  1. In both claim files replace the two values with: **c between 2.0e-3 and 3.6e-3 at 25 C, and c >= 1.2e-3 at 50 C**. The lower values are 8.85e-4 x 1.35, with the repo's 0.6 hot factor. The upper value keeps the cold servo claim at 1.5 (damper torque may rise 11 %, CALC).
  2. Add test **TP-21 hinge damper** to TEST-PLAN: elevon and damper fitted, servo rod off, **hinge line vertical** so weight does not act. Pull with a thread over a smooth rod at a 50 mm radius with 2 g, then 4 g. Film at 60 fps or more. c = (difference in torque) / (difference in speed); using two weights cancels friction. Expect about 0.3 and 0.6 rad/s at 3.3e-3. Do it at room temperature and warm (about 50 C). Test each elevon.
  3. Replace "not testable by hand" in `a_build_steps.py` l.403 with a pointer to TP-21. Add a preflight check: each elevon, rod off or servo unpowered as built allows, moves with even drag.
- **Pass** both elevons inside the range before the first flight in forward transition. **Cost** $0, half a day. **Owner** source + bench. **Confidence** high.

### E2-4 The build guide tells the shop to bore the hub 2 mm too large
- **Severity** MAJOR (would scrap the hub). **Status** NEW.
- **Evidence.** `A/cad/a_build_steps.py` l.188 and l.192: "tube bores 12.0 mm, doubler counterbore 14.0 mm", sleeves "16 mm across flats". The arm tube is 10x8 and the doubler 12x10 since D-272 (`wing.py` l.691-698: sleeve 14 mm across flats). The drawing's feature table gives 10.00 and 12.00 mm bores, but its title text and features 1 and 12 still say 16 mm and 14 mm (`A/drawings/out/CGE-001.png`). l.188 also says about 61.5 g; the CAD part is 43.3 g.
- **Also stale.** `a_build_steps.py` l.336 weighs 4 cups at 46.3 g; the solid cups are 59.8 g, so the cage sum should be 238.9 g, not 225.4. TP-4 and TP-5 specimens (TEST-PLAN l.25-26) are 12x10 tube; the arm is now 10x8.
- **Drawing question.** Feature 6 lists the bridge bore as 17.00 mm; the text and the tube say 16. Check whether 17 is the chamfer envelope and label it.
- **Fix.** l.188: "10 mm (12 mm over s 11..32) ... 14 mm across flats ... 43.3 g". l.191: "14 mm across flats". l.192: "tube bores 10.0 mm, doubler counterbore 12.0 mm". l.336: cups 59.8, total 238.9. Correct the part names in `wing.py` l.1049 and the feature labels. Rebuild the drawings and `make_build_guide_a.py`. Change TP-4 / TP-5 specimens to 10x8 tube with a 12x10 doubler, and recompute their push-out loads.
- **Pass** `grep` finds no "12.0 mm tube bore", "14 mm counterbore" or "16 mm across flats" for CGE-001. **Owner** source. **Confidence** high.

### E2-5 The elevon tests TP-15 to TP-18 describe the old elevon and miss the stall torque
- **Severity** MAJOR. **Status** extends KNOWN OPEN T-114.
- **Evidence.** TEST-PLAN l.336-339 and `claims_a2_struct.py` l.182-186, l.225-240 specify a **tape-skinned** elevon with a plain PETG horn. The design is 2-ply glass, rib straps and CF cheeks (D-271). TP-15 quotes 1.28 deg; the current value is 0.863. TP-17 stops at 0.161 N m, from the old hinge moment. The skin claim CL-A-ELEVON-SKIN-STALL covers the full stall torque, which no coupon applies. The 1.2 mm pin gauge does not suit the 1.067 mm hole.
- **Fix.** In both files:
  - Specimen: "2-ply 1080 glass / 635 epoxy closed cell, horn with 0.5 mm CF cheeks, rib strapped, as built (D-271)".
  - TP-15: 1.28 -> 0.863 deg budget.
  - TP-17 and CL-A-ELEVON-TORSION-COUPON: step 1 **0.166 N m** for 30 s; step 2 **0.521 N m** (56.9 N at 9.155 mm) for 5 s; step 3, one specimen only, 0.75 N m (x 1.4375). Update the 0.161 in the claim title and in "value = held / 0.161".
  - Gauge: a 1.17 mm pin must not enter (= 0.1 mm growth on 1.067). If no such pin is available, measure under a microscope or with calipers on a photo with a scale.
  - The "Local result" remark stays.
- **Re-run** `run_all.py`. The claims stay PROPOSED until tested. **Owner** source, then bench. **Confidence** high.

### E2-6 The lead strip is specified at two different masses
- **Severity** MAJOR (wrong part built, two weights in one step). **Status** NEW.
- **Evidence.** `a_build_steps.py`: l.452-455 and l.465 say 10 x 0.83 x 106 mm = 10.0 g; l.458 says 1.3 mm sheet, 15.6 g +- 0.3 g, total 16.1 g; l.463 says 16.1 g. CAD, mass table and flutter use 10.0 g (`wing.py` l.430). BOM R11 buys 1.3 mm sheet, so 0.83 mm cannot be cut from it.
- **Fix.** Keep the 1.3 mm sheet and cut the strip **6.4 mm x 106 mm** (10.0 g, CALC), centred at the same 20 mm. In `wing.py` set `BAL_L = 0.0064`, `BAL_T = 0.0013`; correct l.458 (10.0 g +- 0.3 g, total 10.5 g) and l.463. The strip is 0.47 mm thicker, so the 0.5 mm cap clearance must be re-checked by the collision gate at +-21 deg. Do this with E2-2.
- **Pass** collision 0 at the stops, CAD mass 10.5 g. **Cost** $0. **Owner** source. **Confidence** high.

### E2-7 Four motor-cup claims judge a joint that is no longer in the aircraft
- **Severity** MAJOR (claims pass on the wrong model). **Status** NEW.
- **Evidence.** CL-A-MS-CUP-HEADPULL, -STRIKE, -PLATE, -HOLE (`claims_a2_struct.py` l.83-86) read `A/structures/arm_cup_checks.md`, which models M2.5 screws on a 19 x 16 mm pattern. The CAD has the X-mount on four M3 with nyloc at radius 17 mm (`wing.py` l.32).
- **The real joint looks sound.** The FE of the present cup gives a worst utilisation of 0.70 (`A/mechanism/out/T115_cup_fea.md`). My blade-stop check: 35 N per screw, 2.4 MPa bearing (`E2/hand.txt` row 16).
- **Fix.** Point CUP-STRIKE and CUP-PLATE at the T115 cup FE result. Recompute CUP-HEADPULL and CUP-HOLE for M3 with its washer or head diameter, in `arm_cup_checks.py`. The T115 load set already has the strike (row S2, 0.56-0.70 of 20 MPa).
- **Same class.** CL-A-MS-FATIGUE-HUBWALL (l.89) still uses PETG allowables; the hub is 6061. Re-base it on the T-076c hub FE.
- **Pass** all five MS >= 0 on the present geometry. **Owner** source. **Confidence** high.

### E2-8 The arm acceptance tests would reject good arms
- **Severity** MAJOR (stops the build at the tap test). **Status** NEW.
- **Evidence.** BUILD-GUIDE-A.md l.2739 and `arm_cup_checks.md` l.73 accept 32-50 Hz and say "below 32 Hz stop". That was for an 88 g tip and the old arm. With the present 10x8 arm and 108-123 g at the tip, a **perfectly rigid** root gives 27-35 Hz (`E2/hand.txt` row 7); the present FE arm modes are 23-34 Hz (`structures_run.md` s4, l.66-101). The static test asks 2.9-3.8 mm at 8.8 N, but 8.8 N gives 1.7-2.5 mm on a rigid root; the window belongs to 11.7 N. The same line also calls anything over 1.6 mm soft.
- **Fix.** In `arm_cup_checks.py` section 4 and the source of BUILD s14 step 5: tap window **23-35 Hz**, four arms within 8 %; static test **1.19 kg (11.7 N): 2.9-3.8 mm**; delete the 1.6 mm sentence.
- **Owner** source. **Confidence** high.

### E2-9 The tape hinge holds the elevon on, and it has no product, claim or test
- **Severity** MAJOR. **Status** NEW.
- **Evidence.** `a_build_steps.py` / BUILD l.156: hinge tape "product and thickness -". BOM R05 is a $10 lump shared with epoxy and 16 screws. CHAIN.md has no hinge claim. The rod pushes 17.1 N in normal hold and 56.9 N at stall, and the hinge must react it.
- **Size of the load.** Spread over the 310 mm elevon, 0.18 N/mm at stall. That is low for a reinforced tape, but it is concentrated near the horn, and tape on tape-covered foam fails by peel, creep and heat.
- **Fix.** Name a product and width in a separate BOM line. Prefer bonding the hinge to the glass skins. Add a claim with a test value and add to TP-16: pull the horn at 56.9 N for 5 s with the real hinge, no lift at the tape edges; then 30 min at about 50 C at 17 N. Add "hinge tape edges down" to preflight.
- **Cost** about $5-10, which matters against $16.29. **Owner** source + bench. **Confidence** high that it is not covered.

### E2-10 Thread locker is called for on printed PETG
- **Severity** MINOR. **Status** NEW.
- **Evidence.** The Loctite 243 data sheet (datasheets.tdx.henkel.com/LOCTITE-243-SG-en_GL.pdf, p.3, opened today): "not normally recommended for use on plastics (particularly thermoplastic materials where stress cracking of the plastic could result)". It is applied at the keeper (`a_build_steps.py` l.621-627) and on the X-mount-to-cup screws together with nyloc (l.304-310).
- **Fix.** Cup screws: delete the thread locker; the nyloc and paint mark are enough. Keeper: a dry screw with a paint mark and a preflight check, or a tiny amount on the shaft thread only, kept off the print. Keep thread locker for motor-to-X-mount screws, which are metal to metal.
- **Owner** source. **Confidence** high.

### E2-11 The motor-base temperature test has no limit
- **Severity** MINOR. **Status** known gap, no id. TEST-PLAN l.60 says "PETG heat-deflection temperature less 10 deg C (HDT not read)".
- **Fix.** Read the HDT from the data sheet of the filament actually bought and write the number in. Until then use **55 C**, EST. I could not open a data sheet for plain PETG; search results showed only other grades.
- **Owner** source + TP-1. **Confidence** medium.

### E2-12 The fin rib torsion strength is an estimate with no test
- **Severity** MINOR, but it governs the thinnest landing row. **Status** NEW.
- **Evidence.** The allowable 30 MPa is EST. TP-12 twists the old 14x12 tube; the part is 25x23. 30 MPa equals 26 N m on this tube (CALC).
- **Fix.** Add to TP-12: twist a piece of the R15 offcut (about 0.57 m left) to 26 N m, end plugs bonded, with a lever and the 10 kg scale. Pass: no crack or permanent twist. $0.
- **Owner** bench. **Confidence** high.

### E2-13 Clevis details are unknown
- **Severity** MINOR. **Status** partly known (pin diameter "-").
- **Evidence.** `a_build_steps.py` l.656 presses a separate "1.0 x 4.4 mm clevis pin". The bought part is a DuBro Kwik-Link; the seller page gives no pin size or strength and says link guards are included for the clevis-only pack. No step fits a keeper on the clevis or checks thread engagement.
- **Fix.** Rewrite D5: "snap the Kwik-Link pin through the horn; fit the keeper (or a slice of fuel tube) over the cheeks; at least 6 mm of thread in the clevis". Measure the pin before drilling the horn, as l.637 already says. Add to the rod receipt test: load rod **and clevis** to 99 N.
- **Owner** source + bench. **Confidence** medium.

### E2-14 Two pack straps are used and none is spare
- **Severity** MINOR. BOM W08 says "1 on the aircraft + 1 spare"; step E5 fits two (BUILD l.2618, l.2634). Fix the BOM text to "2 on the aircraft, 0 spare", or buy a second pack at $1.99.
- **Related, not covered.** Nothing mechanical stops the pack sliding forward from the 29 mm aft stop: only strap friction and the anti-slip pad. 12 g on the pack is 32 N (CALC). A full 29 mm slip moves the CG about 4 mm forward, past the 26 mm forward flying limit. **Fix:** a removable foam or printed block in the 29 mm gap ahead of the pack ($0, about 1-2 g), and a pull test at 32 N. **Confidence** high on the load; I did not check the tray lip geometry in CAD.

### E2-15 Servo count in the build guide
- **Severity** MINOR. `a_build_steps.py` l.590 needs "3 x ES3054HV (2 + 1 spare)". The BOM has 2. Change it to 2, or decide on a spare: a servo failure on a two-elevon aircraft stops flying.

### E2-16 Foam checks use old loads
- **Severity** MINOR. `A/structures/foam_103.md` uses 0.397 N m stall and 1.50 kg. At 0.440 N m (CALC) the servo pocket margin goes 0.73 -> 0.55 and the cap peel 0.37 -> 0.24: both still pass, but the skin is now glass. CL-A-FOAM-SPAR-BOND fails if its old bridge moment is updated (MS -0.04), yet `structures_run.md` says that path is not a load path since D-226. **Fix:** retire the spar-bond claim, or re-base it on the centre-node bond; update the two loads; re-run `foam_103.py`.

### E2-17 Stale flutter note
- **Severity** MINOR. The note of CL-A-FLUTTER-HALF (`claims_a2_struct.py`, `stored("CL-A-FLUTTER-HALF"...)`) says 28.5 m/s, below the line. The stored value is 30.0 with the 40,000 cSt fluid. Replace the note and give the claim the 28.8 limit, since it now passes.

### E2-18 Bond and tube coupons may not be runnable
- **Severity** MINOR. **Status** KNOWN OPEN (TEST-PLAN l.25, l.129, l.213). TP-4, TP-5 and TP-14 need 2.6-3.5 kN and a frame the team does not have; AM-030 bars new test equipment. **Fix:** ask Jacobs or a mechanical-engineering lab now for one hour on a test frame. If refused, use shorter bonds (load scales with length) on the T10 lever rig. With 10 mm tubes the load at equal stress already falls by about 17 %.

### E2-19 No check for wind tipping the parked aircraft
- **Severity** MINOR. **Status** NEW. Standing on its fins with the wing flat to the wind it tips at about **7.5 m/s** (Cd 2.0) to 9.7 m/s (Cd 1.2) (`E2/hand.txt` row 12). The operating gust limit is 6.4 m/s and the survival gust 8 m/s (A-P8). **Fix:** add a claim at the 6.4 m/s gust (moment ratio about 1.4 at Cd 2.0), and a rule to both the build guide and flight card: park edge-on to the wind; hold or tie down above 5 m/s. $0.

### E2-20 Transport has no design
- **Severity** MINOR. `structures_run.md` s2 leaves the cradle undesigned. Elevons, pitot, caps and pads can be damaged in a trunk. **Fix:** a cradle from core offcuts that carries the spar and hub only, plus elevon locks. $0. Before the first field trip.

### E2-21 The cold-servo margin is better than it looks, but it needs the 8 V rail
- **Severity** NOTE. The claim multiplies the load by 1.5 and then asks for a factor of 1.5, so real torque is 2.3 times the cold load. No change is needed for strength. At 7.77 V the claim reads 1.500, at 7.6 V 1.468 (`E2/hand.txt` row 9). **Do:** measure the rail under load in TP-2 or D5b, pass >= 7.8 V; state the double factor in the claim's "how".

### E2-22 Fin fitting bond peel is excluded from the pass list
- **Severity** NOTE. Peel rows 0.15-0.16 (FIN-003, T083b) and 0.54 (C3p) are "bond integrity" rows, outside the minimum (T-069 F-3). The plug is 31 mm inside the rib, so shear carries the load, but there is no mechanical lock. **Suggestion:** one 3 mm carbon pin (BOM R14, about 0.9 m is spare) through rib and plug. $0, about 0.2 g. The hole's effect on the rib (RF 1.028) must be checked, so put it on the low-stress side or skip it. Re-run the T083b rows at 1.9788 kg.

### E2-23 FC vibration rests on two unmeasured pad properties
- **Severity** NOTE. **Status** KNOWN OPEN (TP-10b step 7b). 25.11 / 30 m/s2 does not depend on mass (T151D). Not re-run at 1.9788 kg: lane S1's call; the result is not expected to change. Pad stiffness and damping are EST; nothing but the bench test can close it. Margin can be raised only after measuring, for example by trimming the pads.
- `structures_run.md` s4 (l.74, l.89) still prints FAIL for a spar mode at 197-211 Hz inside the 96-328 Hz band (strong-mode rule). Its own forced response is 0.09 of 30 m/s2 and TP-10b decides it (D-233 / D-237), so I do not count it as a design failure. It must stay on the TP-10b sheet.

### E2-24 There is no fatigue check for the fin rib or the bonds
- **Severity** NOTE. Hard landings are few; normal landings are far below the 1.2 m/s case. **Do:** tap and look at the rib ends after every landing above 1 m/s, and retire a rib after any bottomed pad.

## 4. Thin margins: are they robust?

| Margin | Robust? | What would make it so |
|---|---|---|
| Landing stroke 20.52 / 22 mm | **No.** Depends on a foam that is not chosen | E2-1. A 36 mm pad is the recorded fallback; it costs tip-over angle (about -0.08 deg per mm, A-P9) |
| Fin rib 1.028 | Fair. 1.028 is at zeta 0.10, outside the accepted pad region; inside it the row is about 1.10 (`D286_sims/path_d286_fly_z005.txt`, `..._z002005010.txt`) | E2-12 proof test ($0). State both values in the claim |
| Inside the accepted region, other rows | N4a strap 1.11, C3 flange bond 1.14, B1 1.15, C1 1.17, all on EST bond strengths | TP-4 |
| Cold servo 1.544 / 1.5 | Yes, factor counted twice | E2-21 |
| FC vibration 25.11 / 30 | Unknown until measured | TP-10b 7b |

At zeta 0.10 four row groups fall below 1.0 (B1 0.89, K1 0.90, N4a 0.94, P15 0.95). Damping above 0.05 is therefore a real rejection reason for a foam.

## 5. Failure modes and their cover

| Mode | Cover |
|---|---|
| Prop strike on the arm | hand check: 169 MPa at 30 N vs 350 EST, sound; cup claims need E2-7 |
| Arm torsion / gyro | gyro moment about 0.11 N m at 180 deg/s vs 2.9 N m of thrust bending: negligible |
| Hub pins, sleeve bond | T-076c FE + TP-4 |
| Cup softening with heat | TP-1 H-1, no limit (E2-11) |
| Screw loosening | nyloc, paint marks; E2-10 |
| Bond peel | excluded rows (E2-22) |
| Hinge, damper | nothing / wrong line (E2-9, E2-3) |
| Elevon stop, balance strip | nothing (E2-2) |
| Wing skin buckling | not checked by me |
| Transport, wind when parked | nothing (E2-20, E2-19) |
| Pack in a crash | bridge claim passes (MS 5.24); sliding not covered (E2-14) |
| Rib fatigue | nothing (E2-24) |

## 6. Analyses at an older state

| Analysis | State used | Matters? |
|---|---|---|
| Fin fitting T083b | 1.873 kg | slightly: scale about +6 %; lowest 6061 row 1.21 stays above 1. Re-run |
| CL-A-GUST-N | 1.9625 kg | no: heavier lowers gust n |
| `arm_cup_checks` | old screws, 88 g tip | yes (E2-7, E2-8) |
| `foam_103` | 1.50 kg, 0.397 N m | small (E2-16) |
| TP-3 region | 1.881 kg, 30 mm pad | yes (E2-1) |
| Vibration sweep | 1.9625 kg | no (mass independent); lane S1 decides |
| `linkage_loads_check_stdout.txt` | 0.397 N m, 1.28 deg | file is stale; the `.json` is current. Regenerate it |

## 7. Checked and found sound
- Servo stall 0.440 N m and 56.9 N rod force: reproduced from the arm ratio.
- Pushrod 1.83 mm, horn, keeper, straps, skins: every current row passes; the weakest is the keeper, 16.2 / 20 MPa EST.
- Damped flutter with the design fluid: hot, nominal, cold and half-full all above 28.8 m/s.
- Landing at 1.9788 kg: 8 of 8 corners pass on the idealised pad.
- Spar 12x10 at 3.4 g, ellipse, no relief: 131 MPa with 1.725, against 350 EST.
- Arm at the thrust cap: 86 MPa factored.
- Cup screw bearing in a blade stop: 2.4 MPa.

## 8. Could it be simpler? (non-blocking)
- Trade the balance strip, tabs and four caps against "damper only plus two plain stops" (E2-2 option B). It removes 10 parts.
- One foam for wing and pads (XPS) removes BOM T7 and T8, about $53 with tax. That would pay for a hinge tape line, straps and a servo.
- Cup screws: nyloc only.
- Retire the claims that describe removed parts instead of re-computing them (E2-7, E2-16).

## 9. Process
- No `plans/agent-log.jsonl` exists, so agents, models and steps cannot be reported from a log. Process miss against the agent standard.
- `run_all.py` itself was not run, to avoid rewriting tracked outputs while other lanes work; its graph builder was run to a private folder.
- Criteria used: `docs/requirements.md` R-PHY-08 / -09 / -10, `A/REQUIREMENTS-A.md` A-P5, A-P8, A-P9, A-P13, and CLAUDE.md hard constraints (budget, CAD fidelity).
- No tracked file was changed by my runs, so nothing was restored.

## 10. Not covered
- SITL, landing, FE and vibration re-runs (lane S1). CAD gates.
- Wing skin buckling, spar-to-core joint detail, tray lip geometry, wear of the servo arm hole.
- The DuBro maker page (refused, 429) and a plain PETG data sheet (not found).
- Prices and stock (seller-page lane).
- The T115 cup FE loads and mesh were read, not re-derived.
- XPS crush stress in E2-1 (150-250 kPa) is my estimate, not a data-sheet value.
