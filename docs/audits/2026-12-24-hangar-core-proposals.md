# Proposals for the hangar's core checks (T-315, step H-3)

For Tristan. Date 2026-12-24. Each proposal is one decision. Nothing here is on a branch and nothing was changed in the hangar.
Lines are in `dbf-hangar` main 8dfc801. The row changes marked "measured" come from running the hangar's own functions on the fresh import of `designs/concept-a-reborn` (branch `design/concept-a-reborn/reimport-d289`, source DBF-Combined 1f5dd3ea), with the change made in memory only. Mass, CG and wire numbers move once more when our T-330 work is imported.

Rule kept for all of them: no row is cleared by adding it to `baseline.json`, by an exemption, or by raising a tolerance.

## Summary

| Id | Decision for you | Row it changes | Expected result |
|---|---|---|---|
| P1 | Count mass growth and build overrun, together with the full wing outline | `T3.stall`, `T3.mass`, `T3.hover_tw` | Stall PASS by 0.3 %, on the real mass |
| P2 | Propeller term in the neutral point | `T3.static_margin` | 12 to 14 % PASS with the pack where it flies. At the drawn forward stop 14 to 16 %, which can still FAIL |
| P3 | Closed cover counts as enclosed; test the wire, not the way to the part's centre | `T7.wiring`, 15 rows | 13 of 15 FAIL to PASS. One more passes when we correct our source |
| P4 | Turn free propellers for the transport box | `T7.transport` | FAIL to PASS |
| P5 | A "seated, not bonded" relation | `T7.assembly.touch` | FAIL to PASS |
| P6 | A wind model and a limit for hover yaw | `T3.control_authority` yaw | FAIL 1.44 against 1.5 today, 1.19 on the real mass; your model decides |
| P7 | Tax, shipping and spares in the budget view | `T8.budget`, BOM page | Page shows the real total |
| P8 | How the nightly check treats price reads older than 30 days | `T8.bom.verified` | Nightly run stops failing by date alone |
| P9 | Mesh wings in the spar and dynamic-mode checks | `T3.spar_bending`, `T3.dynamic_modes` | "Not checked" becomes a result |
| P10 | A current per harness | `T7.electrical_rating` | The real battery wires get tested |
| P11 | The elevon linkage in the import | `T6.undriven`, `T1.kinematic_link` | 2 WARN and 10 "not checked" become results |
| P12 | A claim with a limit but no number | `T9.claim` | No row changes today |

P1 has a trap: the mass change alone turns `T3.stall` red. Both halves must land in one pull request.

## P1 Mass with growth and overrun, and the full wing outline

- **Now:** the weight checks use 1,714 g, the sum of the drawn parts. The aircraft is predicted at 1,978.2 g: 1.71372 kg x 1.1174 growth / (1 - 0.032 overrun) (`redesign/qp/A/proofs/claims_a1_flight.py`, `mass_pred`).
- **Now:** the wing is measured without its skin (WNG-011) and without the fixed trailing strips (WNG-015-L, WNG-015-R, WNG-016). At strip y = 23 mm the front 60 mm of the core is dropped, because a 7 mm slot for the centre node cuts it off.
- **Proposal:** two optional fields, `requirements.mass_growth_factor` and `requirements.mass_overrun_frac`. Every weight check uses drawn mass x growth / (1 - overrun). The CG does not move. In the same change, a planform may name the fixed parts that belong to its outline.
- **Do not** raise `strip_gap_tolerance_mm`. Every design shares it.

| Case (measured) | Mass g | Wing mm2 | Stall m/s, limit 13.85 | `T3.stall` |
|---|---|---|---|---|
| Today | 1,714 | 210,846 | 13.3 | PASS, on the wrong mass |
| Mass only | 1,978 | 210,846 | 14.3 | FAIL |
| Mass and full outline | 1,978 | 225,952 | 13.8 | PASS |

- Hover thrust to weight goes from 2.63 to 2.28 (limit 1.5).
- The planform WARN goes from -9.4 % to -2.9 %, not away: the declared outline is 950 x 245 mm. The gap at the elevon ends cannot be described by a rectangle. That is a limit of the format, not of the wing.

## P2 Propeller term in the neutral point

- **Now:** the neutral point counts lifting surfaces only (`core/hangar/checks.py:1196-1210`): 59 mm. Ours is 45.9 mm (D-280).
- **Why it matters:** four propellers ahead of the wing move the neutral point forward. Leaving them out makes the aircraft look more stable than it is. That is the unsafe direction.
- **The 13.3 mm difference:** 3.9 mm wing method, 3.3 mm viscous shift, about 6.1 mm propellers (V3, section 3.2).
- **Proposal:** an optional value per propeller, the in-plane force slope a_p in m2 with its source, added to the sum at the propeller plane (x = -121 mm). Ribner's method gives 0.0027 to 0.0042 m2 per propeller. With our own estimates for wing upwash and thrust tilt it is up to 0.0084 m2 (EST, low confidence). Source: `redesign/qp/A/mechanism/out/AM084_data/SCOUT-PROP-NORMAL-FORCE.md`. Keep the 5 to 15 % band.

| Case (measured, real mass and full outline) | Margin |
|---|---|
| Pack at the forward stop, no propeller term (as imported) | 16.6 %, FAIL |
| Pack at the forward stop, propeller term 0.0027 to 0.0084 m2 | 15.7 to 13.8 %, FAIL to PASS |
| Pack 29 mm aft (where it flies), no propeller term | 14.7 %, PASS but on the wrong method |
| Pack 29 mm aft, propeller term 0.0027 to 0.0084 m2 | 13.8 to 11.9 %, PASS |

- The CG in these rows is the hangar's own, with the motor wires on the arms: 21.0 mm drawn, 25.6 mm with the pack aft.
- Our own margin is 7.5 % (8.3 % with the wires in the right place). The hangar's wing method reads about 7 mm further aft. The row should say so. Do not tune it to match ours.
- The import keeps the pack at its drawn position. We did not move it to clear the row: that would pass without the missing physics.

## P3 Wiring inside a closed cover

- **Now:** only a `fuselage_loft` counts as closed (`core/hangar/gates/integration.py`, D121). Our bay cover is a mesh shell, so a wire under it is "outside".
- **Now:** a routed wire is tested from the centre of the first part to the centre of the last part (`core/hangar/geom/wires.py`, `control_points`). For a large part, that first straight piece is not wire.
- **Proposal a:** a component can be marked as a closed cover. A wire inside its closed outer volume counts as enclosed.
- **Proposal b:** when a harness has waypoints, test from the first to the last waypoint. Require the first and last waypoint to lie on the named parts, so that this cannot hide a wire that starts in mid-air.
- **Proposal c:** `exposed_ok` gets a `max_length_mm`. Today it accepts any length and any distance. This only makes the rule stricter. We do not ask to use it for any of our wires.

**Measured on the fresh import.** Largest distance in mm between the wire and the parts it runs through. The limit is 5 mm; bold is over it.

| Wire | From, to | Today | a: closed cover | b: first to last waypoint | a and b |
|---|---|---|---|---|---|
| E-HRN-01 | PWR-001 to HRN-002 | **39.0** | **17.8** | 0.0 | 0.0 |
| E-HRN-12 | HRN-002 to AVN-002 | **10.6** | 3.9 | **10.6** | 3.9 |
| E-HRN-15 | AVN-002 to PRP-003 | **12.5** | 0.0 | **12.5** | 0.0 |
| HRN-BAT | PWR-001 to HRN-002 | **22.8** | **22.8** | **17.9** | **17.9** |
| E-HRN-14 | PWR-001 to HRN-002 | **36.9** | **31.8** | 2.2, **but it ends 101 mm from HRN-002** | the same: stays FAIL |
| E-HRN-02 | PRP-003 to PRP-001-UR | **9.6** | 4.4 | **9.6** | 4.4 |
| E-HRN-03 | PRP-003 to PRP-001-UL | **12.0** | 4.2 | **12.0** | 4.2 |
| E-HRN-04 | PRP-003 to PRP-001-LR | **5.8** | 4.4 | **5.8** | 4.4 |
| E-HRN-05 | PRP-003 to PRP-001-LL | **10.2** | 4.4 | **10.2** | 4.4 |
| E-HRN-06 | PRP-003 to AVN-002 | **6.1** | 0.0 | **6.1** | 0.0 |
| E-HRN-07 | AVN-002 to MEC-001-R | **13.8** | 2.4 | **13.8** | 2.4 |
| E-HRN-08 | AVN-002 to MEC-001-L | **5.5** | 2.4 | **5.5** | 2.4 |
| E-HRN-09 | AVN-002 to AVN-003 | **6.0** | 0.0 | **6.0** | 0.0 |
| E-HRN-10 | AVN-002 to AVN-004 | **7.1** | 0.3 | **7.1** | 0.1 |
| E-HRN-11 | AVN-002 to AVN-005 | **24.2** | 2.2 | **24.2** | 2.2 |

- Rows within the limit: **0 of 15 today, 12 with the closed cover, 1 with the end points, 13 with both.**
- **E-HRN-14 is our error, not the check's.** The wire is the pack's balance lead. It starts and ends on the pack (PWR-001), but our source names HRN-002 as its end (`redesign/qp/A/cad/amodel/electrical.py:1181`). With PWR-001 as the end it passes the check as it is today. We correct it in the source. Then the total is 14.
- "Closed cover" here is the convex outer volume of AVN-008. A real version should use the cover's own closed shape, which is smaller.
- HRN-BAT stays red with both. It also ends 103 mm from its named part, so rule b would refuse it too. That is honest: these are the vendor's pack leads, taped to the skin outside the cover, and our own list of exposed wires has them (E-HRN-13, 0.129 m per strand, `redesign/qp/A/cad/out/EXPOSED-WIRING.md`). It stays red until you decide how a wire that is exposed on purpose should be shown.

## P4 Transport box with propellers turned

- **Now:** the packed aircraft measures 411 x 492 x 950 mm against a box of 1200 x 500 x 400 mm: FAIL. The 411 mm comes from propellers drawn at one angle. (It was 438 mm before the motor tilt fix.)
- **Proposal:** a transport group may turn free propellers about their own motor axis, or carry a stated park angle per propeller.
- **Measured:** 393.4 x 497.2 x 950.0 mm, fits. Each propeller is turned 32 degrees (LL, UR) or 148 degrees (UL, LR) from the drawn angle.
- **Caution:** the 497 mm side has 3 mm left. Trunk size is a separate question (T-330).

## P5 Seated, not bonded

- **Now:** a part must have an attachment to something already built (`integration.py`, `_assembly`). The damper rotor (WNG-010-L, -R) goes into its stator at step 10 of the imported order and gets bonded only later, to the elevon.
- **Proposal:** a `seated_in` relation: contact, no load, no joint rating. The touch check accepts it. The importer can fill it from our contact edges E-WNG-6R and E-WNG-6L, which are marked "not bonded" (`redesign/qp/A/cad/model/wing/interfaces.json`).
- **Do not** move the rotor to a later step. That is not how it is built.

## P6 Hover yaw: a wind model and a limit

This is the row to leave red until you decide.

- **After our fixes:** control moment 1.493 N m, wind moment 1.036 N m, ratio **1.44 against 1.5: FAIL**.
- **On the predicted mass (after P1):** control moment 1.237 N m, ratio **1.19: FAIL**. More thrust goes into holding the aircraft up, so less is left for yaw. Our audit gave 1.24 on that mass, with the older thrust value.
- It was "not checked" before, because the import had no propeller spin or torque data. The import now carries both.
- **The low yaw authority is real.** Our own check (`CL-A-YAW-MODEL`) passes by 3.8 % on a separate 0.35 N m limit, and test TP-21 measures it.
- **The wind moment is not a yaw moment.** The gate uses the pitch and roll moment for yaw and says so in its own message ("conservative"): force on the wing x 25 % of the frame height.
- **What a yaw wind moment could be.** Wind force on the broadside at 5 m/s: 0.5 x 1.225 x 25 x 1.2 x 0.2702 m2 = 4.97 N (silhouette measured from the meshes).

| Side offset of the wind force (EST, no source yet) | Yaw moment N m | Ratio on the predicted mass | Row |
|---|---|---|---|
| The measured offset of the area, 2.4 mm | 0.012 | over 100 | PASS |
| 5 % of span | 0.236 | 5.2 | PASS |
| 10 % of span | 0.472 | 2.6 | PASS |
| 25 % of span, a plate at a small angle to the wind | 1.179 | 1.05 | FAIL |

- **So the answer depends on the offset.** The first line is not safe: an oblique wind moves the force well off centre. The last line uses full drag at a small angle, which overstates it.
- **Proposal:** agree the model from a published flat-plate yaw moment, then the limit. We can look up the source if you agree. Until then the FAIL stays visible.
- The equal-thrust yaw moment should also be judged. It was 1.42 N m in the row when all four motors leaned the same way (1.64 N m on the predicted mass, H1-1), and the gate only printed it.

## P7 Budget view

- **Now:** the page adds goods only, then shows "Left under cap" and "Build attempts" (`core/hangar/budget.py:35-79`, `viewer/modes/bom.js:22-23`). That reads as if several hundred dollars were left.
- **Ours:** $1,991.90 of $2,000 with tax, shipping and the crash reserve (`redesign/qp/A/bom_a.py`, 1f5dd3ea). Two aircraft do not fit.
- **Proposal:** optional `requirements` fields for tax rate, shipping and fees, and reserve; compute what is left from the full total.
- **Until then:** our viewer branch changes the labels only, so the page says what it counts.

## P8 Price reads older than 30 days

- **Now:** a price read fails after 30 days (`standards/gate-thresholds.yaml`, `bom_verified_max_age_days`). Main goes red every night by date alone. Your plan (D172, T218) adds the expired lines to the baseline.
- **Our view:** the rule is right, and the failure is honest. The baseline is the wrong place for it, because it then hides lines that really are old.
- **Proposal:** `plane baseline check` reports a row that changed only because time passed as a warning, and `validate` keeps it as FAIL. `tests/test_concept_a_param.py` already filters these rows the same way.
- The lines are read again in the week the order is placed.

## P9 Mesh wings in two checks

- **Now:** `T3.dynamic_modes` stops at "no main wing found among declared lifting_surface components" (`core/hangar/gates/dynamics.py`), and `T3.spar_bending` needs a generated wing and a generated tube. Our wing is a mesh with a `planform`.
- **Proposal:** both accept `component.planform`, measured as tier 3 already does. The spar check also needs a declared spar section.
- **Expect** new results, not automatic passes. A tail-less wing with four propellers is outside what the dynamic-mode method was written for, so say which modes it covers.

## P10 A current per harness

- **Now:** only harnesses that touch the pack are tested, each at the full motor current (`core/hangar/gates/discipline.py:443-445`). Our two 12 AWG battery runs (E-HRN-12, E-HRN-15) are never tested. The thin balance lead (E-HRN-14) would be tested at full current, which is wrong.
- **Proposal:** a `current_a` per harness, steady and peak.
- **Expect a FAIL for 12 AWG on peak current:** 55 A x 0.8 = 44 A allowed. Our source has two wire claims since D-289: hover takes 22 A, which passes; the worst peak of all four motors is 65 A (EST), above the steady rating. Peaks are short, so the check needs a short-time limit too. Nobody has opened a data sheet for it yet.
- **For now** the import gives no maximum motor current, because we only have a calculated value and the field asks for a data sheet or a bench value. The row stays "not checked".

## P11 The elevon linkage

- **Now:** the two elevon joints have no drive in the import, so `T6.undriven` warns twice and ten linkage parts are "not checked".
- **Proposal:** the importer writes two four-bar entries from the servo arm, pushrod and horn. The schema has `four_bar` already. This is importer work and we can do it next. It was left out of the importer pull request because it is likely to bring up new rows, and those need their own review.

## P12 A claim with a limit but no number

- **Now:** if a calculation gives no number (nothing, a text, NaN), the claim shows PASS with "computed, no limit", also when it has a limit (`core/hangar/claims/graph.py`, `_evaluate`). Found by the reviewer of the claims branch.
- **Proposal:** a claim with a limit and no number is a FAIL ("no number to compare").
- **Rows:** none in the four concept A designs.

## Not proposed

- A rating for foam tape, gel pads or straps. They need data sheets or pull tests.
- Hiding the "rejected" badge. By the present rule it needs zero "not checked" rows, and that waits for the coupon tests (TP-16 to TP-18).
