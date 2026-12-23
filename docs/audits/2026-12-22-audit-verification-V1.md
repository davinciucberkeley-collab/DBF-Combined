# Verification V1: flight physics and the motor cant (T-295, 2026-12-22)

Batch: E1-1 to E1-17 (`2026-12-22-audit-E1-flight-physics.md`) and H1-1 (`2026-12-22-audit-H1-hangar-validate.md`).
Reviewer: separate Opus 5.6 agent. No simulation was run. No design, source, CAD, BOM or hangar file was changed.
Scripts and raw output: `redesign/qp/A/mechanism/out/T286_data/V1/` (called V1/ below). EST = estimate.

**Result: 11 confirmed, 6 confirmed with a correction, 0 wrong, 1 not checked (E1-14).**

What to act on first:

1. **The cant error is real.** Flip cups UR and LL only. The proposed signs are right. No new part is needed.
2. **New defect, not in any audit file I read:** the print file `CGE-003-LL.stl` has no motor bolt holes and no wire hole. Do not print it (section 3, V1-A).
3. **Cruise drag is about four times the repo figure.** My own build-up agrees with E1. Both sets of fairings are needed, and even they do not cover the worst published hover figure.
4. **The E1-3 fix as written makes roll about 30 % too strong.** Roll needs its own arm.

## 1. Checks re-run

| Command | Result |
|---|---|
| `python -I redesign/qp/A/proofs/run_all.py`, live tree, first try 18:43 | **Failed**, exit 1: `cad/out/report.json` was missing (`V1/run_all_livetree_FAILED.txt`). The file was back at 18:45. I did not restore it. Another lane's CAD gate probably deletes it while it runs (`collide_a.py` l.66-68); that is my inference |
| Same, live tree, second try about 19:05 | exit 0, "fails 0", 114 claims, "every stored number re-computes" (`V1/run_all_livetree_run2.txt`). `git status` the same before and after |
| Same, on a scratch export of HEAD | exit 0; `params-A.json`, `CHAIN.md`, `claims.a1_flight.json` identical to HEAD |
| `python -I tools/ledger_audit.py` | 126 requirements, 294 tasks, 0 errors |
| `python -I redesign/qp/A/bom_a.py` | runs; "Over cap: none" |

The chain warns that four claims have a limit but no value: HORN-RIB-COUPON, HORN-STALL-STEP, ELEVON-TORSION-COUPON, HORN-STALL-BENCH. "0 fails" does not cover them.

**A passing chain does not clear any finding below.** It recomputes stored numbers. It cannot see a wrong input or a wrong cant sense.

Criteria: `standards/` does not exist here. `LOCAL.md` l.24 maps it to `REQUIREMENTS-A.md` and the `CLAUDE.md` hard constraints. I used those rows.

## 2. Findings

### H1-1  All four motor cups are canted the same way
- **Verdict:** CONFIRMED.
- **How I tested it:** three independent ways.
  1. **First principles.** A propeller turning counter-clockwise (seen from above in hover) pushes the airframe clockwise. The sideways part of the thrust must push the same way. So the cant sense must alternate with the spin.
  2. **Source.** `cad/amodel/common.py:79-80` uses +17 deg for every station. The simulator (`sitl/a_plant.py:98, 173-177, 221-224`) alternates it. Put into the same axes, the two agree at UL and LR and are opposite at UR and LL.
  3. **Built geometry.** I took the thrust axis from the motor mount and the spin from the blade twist in the viewer model, without using `motor_R` (`V1/cant_from_mesh.txt`).

| Station | Spin, from blade twist | Cant yaw moment, m per N | Reaction wants | As drawn |
|---|---|---|---|---|
| UR | clockwise | -0.0804 | + | **wrong, flip** |
| UL | counter-clockwise | -0.0804 | - | right |
| LR | counter-clockwise | -0.0804 | - | right |
| LL | clockwise | -0.0803 | + | **wrong, flip** |

  Sum as drawn: -0.3215 m per N, which is 1.64 N m in hover. With the whole weight on one diagonal pair, reaction torque gives at most 0.29 N m (`V1/options_v1.txt`; torque ratio 0.0145 m, `a_plant.py:16`). The aircraft would spin and could not stop. Sum after the flip: +0.0010 m per N, about 0.005 N m.
- **Could anything reverse it?** I looked and found nothing.
  - The four cups are one part. UR, UL and LR have the same volume, and the shape is symmetric about its own mid-plane (`V1/cup_symmetry.txt`). The cant comes only from the angle at which the cup is bonded to the round tube.
  - Drawing CGE-003 shows no cant angle or direction.
  - K09-L had the same error and fixed it with `cant_sense_UR = -1` (`redesign/params/CHANGE-LOG.md:294`, D-52).
- **Correction:** none to the finding. In cruise it also gives a steady roll moment of 0.20 N m at the repo drag and 0.62 N m at my middle drag. That costs 1.4 to 4.2 deg of elevon.
- **Fix check:** `CSENSE = {'UR': -1, 'LL': -1, 'UL': 1, 'LR': 1}` in `motor_R` is **right**. Flipping UL and LR instead would be wrong unless every propeller also changed direction.

| What changes when UR and LL flip | Result |
|---|---|
| Swept propeller to nearest other part | 32.4 to 35.5 mm (UR), 32.1 to 35.8 mm (LL): slightly better |
| Upper to lower propeller, same side | **109.3 to 63.7 mm**: smaller, still clear |
| Left to right propeller | 231.4 to 248.5 mm |
| Cup part, print, order | no change |
| Motor wires | the cup turns 34 deg about the tube, so the wire exit turns with it. Needs the collision and wire gates |
| Hub loads | `structures/fea_hub.py:18, 335-345` uses the all-one-way axes. The equal-thrust twist on the bridge goes away, but the sideways pair forces change direction. Re-run it, or write a bound |
| Single-arm FE | mirror case, no new load size expected |
| SITL | already uses the right sense, so its hover results become valid for the CAD; they need no re-run for this alone |

  **Add to the fix:**
  - The build guide says "check the cant with a protractor against the CAD drawing" (`BUILD-GUIDE-A.md:529, 554, 579, 604`), but the drawing does not show it. Put the angle and the lean direction for each station on CGE-003.
  - Words for the guide: seen from outboard along the arm, every propeller leans the way its own reaction pushes the airframe. After the fix UR mirrors UL, and LL mirrors LR.
  - Limit for the new claim: total within +-0.002 m per N, not exactly 0, because the two arm tubes sit 13 mm apart fore and aft.
  - These also use the cant and I did not read them for sign: `structures/structures_a.py`, `fea_arm_cup_ilay.py`, `fea_arm_t115cup.py`, `cad/wire_inventory.py`.
- **Re-run:** `collide_a.py`, `collide_glb_a.py`, `a_assembly.py`, `cad_mass.py`, wire table, `fea_hub.py` (a simulation: ask first), `run_all.py`, hangar import.
- **Severity:** BLOCKER (A-P7 yaw authority).

### E1-1  Cruise drag leaves out most of the bare tubes and boxes
- **Verdict:** CONFIRMED WITH CORRECTION. The conclusion stands.
- **How I tested it:** my own build-up from CAD dimensions by hand, with sourced coefficients where I could find them (`V1/drag_v1.txt`).

| Item | Area, m2 (E1) | Cd low / middle / high | Basis |
|---|---|---|---|
| Arm tubes, 10 mm | 0.0088 (0.0092) | 0.89 / 1.05 / 1.20 | cylinder 1.13 to 1.20 at Re 8,000 [1]; short-tube factor about 0.77 [2]; ours is Re 12,000 |
| Fin tubes, 16 mm, behind a 3 mm plate | 0.0115 (0.0117) | 0.50 / 0.75 / 0.95 | bare tube is the ceiling [1][2]; the plate effect is EST, no source found |
| Pack, tray, cover | 0.0052 (0.0063) | 0.50 / 0.80 / 1.05 | blunt body 0.81 [3] |
| Hub, cups, motors, struts, feet | 0.0116 | 0.4 to 1.2 | EST, bounded by [3] and [4] |
| Wing section, on 0.2262 | - | 0.0097 / 0.0115 / 0.0150 | clean section, then EST for gaps and finish |
| **Drag area, m2** | | **0.0239 / 0.0336 / 0.0419** | E1: 0.0202 / 0.0323 / 0.0421. Repo: **0.0081** |

  The arm tubes alone, at the low coefficient, are 0.0078 m2. That is nearly the whole repo figure.

  Cruise time against the 201.6 s need, by hover power and propeller data:

| Drag | Repo hover 313 W, APC table x 0.93 | Best case: UIUC data for hover and cruise | Worst case: measured hover input 384 W, 10 % extra electrical loss |
|---|---|---|---|
| Repo | 343 s | 399 s | 279 s |
| Low | 222 s (+10 %) | 262 s (+30 %) | 183 s (-9 %) |
| **Middle** | **180 s (-11 %)** | **213 s (+6 %)** | **149 s (-26 %)** |
| High | 154 s (-23 %) | 184 s (-9 %) | 128 s (-37 %) |

- **How sure:** that 0.0081 m2 is too low: very sure, no combination of my ranges reaches it. That cruise time falls short: likely, not certain. With all inputs spread over my ranges, 94 % of cases are short, middle 170 s. Those ranges are partly EST, so 94 % is not a measured chance.
- **Correction:** E1 used the APC table for cruise power. UIUC forward data for the same size gives about 5 % more thrust than x 0.93 and 11 % less power, so cruise power may be about 12 % lower than E1 says. The middle case can then just pass.
- **Fix check:** steps 1 and 2 are right. Step 3 needs these changes.

| Option (my model, middle drag) | Repo hover | Best case | Worst case |
|---|---|---|---|
| None | 180 s | 213 s | 149 s |
| Fin fillets | 197 s | 233 s | 162 s |
| Arm fairings | 208 s | 246 s | 171 s |
| Both | 231 s | 272 s | 188 s |
| Both plus pack nose cover | 238 s | 280 s | **193 s, still short** |

  - "Fin fillets now, arm fairings later" is not enough at the repo hover power (197 s).
  - Side effect E1 missed: arm fairings add area side-on in hover. Wind lean goes from 28.5 deg to about 29.4 (20 mm chord) or 30.3 deg (30 mm), against 40.
  - E1's neutral-point shift of 6 mm for a 20 mm chord is right; I get 6.1. That leaves about 5.0 % static margin against a 5 % floor, so there is nothing to spare. Use 20 mm or less, and move the pack.
  - **Changing the drag input alone will turn CL-A-CRUISE-AVAIL into a FAIL.** Change it together with a design change, or a new need set by Dillon.
- **Re-run:** `run_all.py`, `tools/sensitivity_a.py`; SITL transition, Z5, RQ4 and roll sets after E1-3 (ask first).
- **Severity:** BLOCKER (A-D2 mission time).

### E1-2  Hover thrust assumption (0.93) is higher than published measurements
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** I opened both sources and read the Alabama charts from their vector data (`V1/uah_extract.txt`), then recomputed hover (`V1/thrust_power.txt`).
  - Alabama report [5], APC 9x4.5MR on the 900 kv motor: 0.847 at 6,029 rpm, 0.851 at 6,994, 0.865 at 7,995, 0.890 at 10,125. **0.855 at hover rpm is a fair reading of that source.**
  - The 1100 kv motor in the same report, not used by E1, reads higher: 0.869 at 9,046 to 0.926 at 11,759.
  - UIUC static test [6], APC 9x4.5E: thrust 0.92 of the table, but **power 0.935**.
- **Correction:** E1 lowered thrust and kept power at 1.00. What drains the pack is power per newton. The sources then disagree by more than E1 shows:

| Hover basis | Pack power, W | Cruise time at repo drag | At mass +3 % |
|---|---|---|---|
| Repo, 0.93 | 313 | +15.3 % | not re-run |
| UIUC, thrust and power as measured | 297 | **+20.6 %** | +13.5 % |
| E1, 0.855 with power 1.00 | 354 | +2.6 % | -5.0 % |
| Alabama, measured electrical input | **384** | **-7.0 %** | **-14.5 %** |

  These rows use the repo's 222.7 W cruise power and its 1.10 control margin. The last one needs no torque reading, so it is the most direct evidence. It is for a T-Motor MT2216, not our SunnySky. The report's torque data cannot be trusted: one propeller shows an efficiency above 100 %.
- **Fix check:** 0.855 for hover and 0.89 for full throttle is a fair, safe choice until TP-1. It does not bound the worst case. **The better fix is to judge electrical watts at hover thrust in TP-1** (E1-8), not only the thrust ratio. Ordering one motor and propeller first is sound, and that is Dillon's decision. Two parameters will also change the thrust-window claims.
- **Severity:** BLOCKER for ordering all four motors and the packs. It closes with one bench test.

### E1-3  The elevon model is too weak
- **Verdict:** CONFIRMED WITH CORRECTION. The finding is right; the fix is wrong in roll.
- **How I tested it:** I read `sitl/a_aero.py:41-49`. `EL_S` already contains the 25 % chord, and is then multiplied by the 0.5 flap factor. The chord is counted twice. I then used flap theory and a lifting-line model, which differ from E1's method (`V1/elevon_ll.txt`).

| Per radian | Repo | E1 | Mine | Mine x 0.75 for real flow |
|---|---|---|---|---|
| Pitch about the CG | 0.248 | 0.643 | 0.676 | 0.507 (2.0 x repo) |
| Roll | 0.0668 | 0.254 | 0.271 | 0.203 (3.0 x repo) |

- **Correction to the fix:** E1's new `CLD` with the present arm `EL_Y = 0.195` gives roll 0.267. That is the ideal value with no real-flow loss, so it is **1.3 times too strong**. Set the roll arm to 0.148 m, or add a separate roll coefficient of 0.20. The pitch part of the fix is right: it gives 0.489 against my 0.507.
- **What it breaks:** the forward-flight loops will see 2 to 3 times more elevon effect. The stored pitch-use and roll-rate values become old. The roll and pitch sets must be re-run before first flight, including one run at +25 %.
- **Severity:** MAJOR (A-P11).

### E1-4  Wing-section pitching moment has the wrong sign
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** the camber line alone gives +0.0078, so the repo's +0.008 is the value for ideal flow without friction. Its source [7] gives "+0.0080" and no method. My NeuralFoil runs at cruise lift give -0.0067 to -0.0071 for two Reynolds numbers and two roughness settings. The UIUC file lists -0.0070 at every angle, so that is a nominal entry, not a measurement.
- **Correction:** E1's corrected-elevon trim angles leave out the lift the elevon itself carries.

| Cm0 | Repo model | E1 corrected | Mine |
|---|---|---|---|
| +0.008 | 6.4 deg | 4.6 deg | **3.5 deg** |
| -0.007 | 10.3 deg | 7.4 deg | **5.6 deg** |

  So with both errors fixed, cruise trim is slightly better than today's 6.4 deg.
- **Fix check:** right. Do it **together with E1-3**. On its own it pushes trim to 10.3 deg.
- **Severity:** MAJOR while E1-3 is open, MINOR after.

### E1-5  No CG is calculated for the 1.979 kg aircraft
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** recomputed all cases (`V1/e1_5678.txt`). E1's CG values are right.
- **Correction:** two points.
  - The "estimated parts" case (32.80 mm) **can** be fixed with the pack. It only has to reach the 30.75 mm limit, which takes 15 mm of the 29 mm tray, not 39 mm. The tray can recover growth centred up to 81 mm behind the leading edge.
  - E1's table left out the opposite case, which is in its raw file: growth on harness, avionics and cage gives **22.97 mm. That is ahead of the 26 mm forward limit, and the pack is already at its aft stop, so nothing is left to move.**
- **Fix check:** good, with one change. A claim "CG between 26 and 30.75 mm for each case" would FAIL as written, because growth on the wing and fins alone gives 43.8 mm. Write it as a limit on where the added mass may sit: between 16 and 52 mm with the pack fixed, up to 81 mm with the pack moved. Then use the weigh-in gates. Also give the tray some travel aft of today's stop.
- **Severity:** MAJOR (A-P4).

### E1-6  The static-margin claim uses a CG that is not flown
- **Verdict:** CONFIRMED. 9.36 % at 22.96 mm; at 27.53 mm it is 7.50 %, or 6.31 % at neutral point 43.0.
- **Correction:** the flown CG is already guarded. `CL-A-CG-TRIM-AFT` holds it under 30.75 mm, which is 43.0 mm less 5 % of the chord. This is a wrong number on show, not an unguarded risk.
- **Fix check:** right. No simulation. Do E1-1's fairing first, because it moves the neutral point.
- **Severity:** MINOR.

### E1-7  Top speed at the throttle ceiling was worked out for the old motor
- **Verdict:** CONFIRMED WITH CORRECTION.
- **How I tested it:** own prop, motor and drag model at THR_MAX 68. The rule is 19.2 m/s (24 / 1.25, A-P13). I left out pack and ESC losses, so my speeds read slightly high.

| Drag area, m2 | Level speed |
|---|---|
| Repo 0.0081 | 22.8 m/s (E1: 21.9) |
| Low 0.0239 | 20.4 |
| Middle 0.0336 | 19.4 |
| High 0.0419 | 18.6 |

- **Correction:** the large excess exists only with the drag figure that E1-1 shows is wrong. At real drag it is 0 to 1 m/s. Adding fairings brings it back.
- **Fix check:** right, and the order matters: settle E1-1, choose the fairings, then set THR_MAX. At middle drag 64 gives 18.2 m/s, so there is almost no room between "holds 18" and "stays under 19.2".
- **Severity:** MINOR now, MAJOR if fairings are fitted and THR_MAX is not redone.

### E1-8  TP-1 pass lines are for an older aircraft, and hover is not judged
- **Verdict:** CONFIRMED.
- **How I tested it:** I get 10,208 rpm and 1,150 gf (E1: 10,209 and 1,151). Hover thrust is 517 gf along the motor axis, or 533 gf with the 0.97 wash loss. The 82.3 W line follows from the claim's own energy sum.
- **Fix check:** right. **The watts line depends on cruise power.** With my middle drag (about 281 W cruise) it falls to about 63 W per motor, below what even the repo model needs (71 W). So the line cannot be frozen until E1-1 is closed. Record thrust, volts, amps and rpm at 533 and 549 gf in any case.
- **Severity:** MAJOR.

### Minor findings

| ID | Verdict | How tested | Severity |
|---|---|---|---|
| E1-9 old simulation values | CONFIRMED | `D286_sims/REPORT.md` l.16, 20, 25 give 61.8, 28.5 and 20.52; `gen_params_a.py` l.209 and 268 hold 28.6 and 20.35 | MINOR |
| E1-10 CLmax data exist | CONFIRMED | the UIUC file gives 1.137 at Re 201,500 and 1.165 at 302,300. I read E1's saved copy, not the site. The step to 0.86-0.91 for the wing was not checked | MINOR |
| E1-11 yaw script | CONFIRMED | by hand: hub arm 0.151 m instead of 0.1025 lowers Cn_beta by 0.011, 0.1876 to 0.1765 | MINOR |
| E1-12 different constants | CONFIRMED | resistance 0.089 in `a_aero.py:137`, 0.106 in `prop_a.py:11`; default motor is still the MN2212. Density 1.20 in the claims not re-read | MINOR |
| E1-13 APC table end | CONFIRMED | the saved vendor file goes to 23,000 rpm; at 13,000 it gives 18.507 N and 339.8 W. The repo extension gives 18.43 N, so no claim moves | MINOR |
| E1-14 old numbers in documents | NOT CHECKED | | - |
| E1-15 mission script | CONFIRMED | `mission_gate_a.py` still uses 17 m/s, 180 s and 161 W | MINOR |
| E1-16 flying without the script | CONFIRMED | `README.md:17` gives 1.971 kg against 1.979; limit not recomputed. I would call it a pre-flight **no-go item**, since it is a flight limit | MINOR, not NOTE |
| E1-17 power scaling | CONFIRMED | drag ratio 1.225 against 1.238 for the exponent: 1 % | NOTE |

## 3. What the audit missed

**V1-A (BLOCKER for printing): `CGE-003-LL.stl` has no holes.** The build guide gives this file to students to print (`BUILD-GUIDE-A.md:80`).
- **Evidence:** LL volume is 12,092.9 mm3; UR, UL and LR are 11,801.5. The extra 291 mm3 is the four 3.4 mm motor bolt holes and the 4.8 mm wire hole, all filled in (`V1/cup_LL_diff.txt`). The same faulty file is committed (LFS id 92fa794c...). The viewer model has the right shape, so the collision checks cannot see this.
- **Fix:** export the file again. Add a test that the four cups have equal volume.
- **Until then:** print UR four times. It is the same part.
- **Also worth a look:** `WNG-009` left and right differ by 0.6 %, and the four `HRN-004` conduits differ in volume. I did not check whether that is intended (`V1/stl_pairs.txt`).

**V1-B (MAJOR): no pack travel is left to move the CG aft.** See E1-5.

**V1-C (MINOR): nothing checks the cant direction on the finished aircraft.** Add to the pre-hover check: all props off, look along each arm, and tick the lean direction for each station.

## 4. Process
- `plans/agent-log.jsonl` does not exist here, so agents, models and steps cannot be scored. This was already known (E1 section 7).
- This lane was one agent and launched none.
- I stopped two of my own geometry jobs because they were too slow, after checking by process id that they were mine. Leaner versions gave the results above.

**Non-blocking suggestions:** use one flap model for pitch and roll in `a_aero.py`, with two coefficients in place of `EL_S`, `EL_TAU`, `EL_X` and `EL_Y`. Export one cup file, not four.

## 5. Not checked
- E1-14, and E1 sections 3 to 5 (lists of estimates, thin margins, consistency).
- E1-10's step from section to wing; E1-15's overrun line; E1-16's mass limit.
- The effect of a flat plate just in front of a round tube. I found no usable source. It is the largest open number in the drag total.
- Propeller wash over the arms, and drag between touching parts. I allowed +-15 % in the spread, EST.
- Hub stress, wire clearance and collisions after the cant flip. These need the gates and an FE run.
- Whether the roll or pitch loop oscillates with the stronger elevon. This needs SITL.
- SunnySky's own motor page (it refused the read) and APC's site (refused). I used the repo's copies.
- The hangar core pull request proposed in H1-1.

## Sources opened 2026-12-22
1. Norberg 1987, Table 3: https://lup.lub.lu.se/search/files/137949583/Norberg_Publikation_87_2.pdf
2. NACA TN 2960, figure 8: https://ntrs.nasa.gov/api/citations/19930084018/downloads/19930084018.pdf
3. Cylinder end-on, after Hoerner: https://aerospaceweb.org/question/aerodynamics/q0231.shtml
4. NASA, flat plate 1.28: https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/shape-effects-on-drag/
5. Alabama / Uvionix test report: https://d3if9wubzr0anm.cloudfront.net/manuals/MASMR08X45SG2-3.pdf
6. UIUC static data: https://m-selig.ae.illinois.edu/props/volume-1/data/apce_9x4.5_static_rd0995.txt
7. S5010 table row: https://www.aerodesign.de/english/profile/profile_s.htm
