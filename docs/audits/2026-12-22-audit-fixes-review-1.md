# Review of the audit fixes, batch 1: T-297, T-298, T-299 (T-309, 2026-12-22)

Reviewer: Opus 5.6, separate from the builders. I fixed nothing. `A/` = `redesign/qp/A/`. "steps" = `A/cad/a_build_steps.py`, "generator" = `A/make_build_guide_a.py`, "new guide" = generator output in scratch.
Criteria: the double-check reports V1 to V4 (they win over E1 to E4), the three briefs, and the `CLAUDE.md` hard constraints (`LOCAL.md` maps `standards/` there).

**Result, 35 rows: 24 PASS, 9 PARTLY, 2 FAIL.** Defects: 0 BLOCKER, 7 MAJOR, 12 MINOR, 6 NOTE. `A.param` and `spin_cap.lua` can be accepted as they are. The build steps and the generator need one more edit before the guide is regenerated.

## 1. Checks run

| Check | Result |
|---|---|
| `tools/ledger_audit.py` | exit 0, 0 errors |
| Parameters, HEAD against now | only AHRS_ORIENTATION, SERIAL5 / 6_PROTOCOL, SERVO5 / 6 MIN / MAX, SERVO_DSHOT_ESC differ; no duplicates |
| `prop_a.full` at the caps | 61.2 A fresh, 64.9 A at 15.64 V, 60.1 A at 14.92 V, all under 72 A: the comment is right |
| Lua, my own Python model, 7 cases | step after a 2.5 s bad reading: 0.0324 -> 0.0080 up, 0.0342 -> 0.0103 down. First pass after boot, boot on USB and normal discharge: identical to HEAD. Armed hold and disarmed fallback still work |
| Steps | 77 steps, same ids and order; same part ids in callouts, fab and ghost; times, cures and holds unchanged; forbidden strings 0 hits |
| Generator into scratch | exit 0, 2,806 lines, no empty bullets or format leftovers. `BUILD-GUIDE-A.md` restored, hash identical |
| Stock check | PASS on the new guide; exit 1 on the committed guide (spar 900 against 950), as intended |
| Parts map | 139 parts, 0 unmapped; a fake hidden entry and a fake R09 entry both stop it |

**Directions, traced from ArduPilot source (master, read 2026-12-22) and `A/sitl/a_plant.py`:**
- `ROTATION_YAW_270` = 6 sends the board's forward axis to body left (`vector3.cpp:60`). Value 6 is right for an arrow to the left tip.
- SERIAL5 is UART5 with DMA; R6 is the timer input (`KakuteH7-Wing/hwdef.dat:94-120`).
- Motor table: quad X is 1 front right CCW, 2 rear left CCW, 3 front left CW, 4 rear right CW, test order 1, 4, 2, 3 (`AP_MotorsMatrix.cpp:593`). With the belly as hover front that is LR, UL, LL, UR. The simulator has the same table (`a_plant.py:91-94`). The steps are right.
- Elevons: positive output is trailing edge up (`servos.cpp:179`). Nose raised: both go down. Right wing dropped: **right elevon down, left elevon up**. `a_plant.py:65` agrees with the REVERSED values in `A.param`.

## 2. Findings

| Finding | Verdict | Evidence |
|---|---|---|
| E4-1 (A.param) | PASS | `A.param` AHRS_ORIENTATION 6, comment lists 0 / 2 / 4 / 6 correctly |
| E4-1 (steps) | **FAIL** | Arrow text right in all six places. The tilt test gives a wrong instruction, steps:779. Defect 1 |
| E4-3 (A.param) | PASS | SERIAL5 23, SERIAL6 -1 |
| E4-3 (steps) | PASS | steps:767, 778 name R5 and T5 |
| E4-9 | PASS | Notes at the three parameters; T-293 text matches `T293_report.md` |
| E4-10 (A.param) | PASS | 1280 / 1720; 19.9 deg of elevon at the fast servo rate (CALC) |
| E4-10 (steps) | PARTLY | steps:669: right numbers, wrong order. Defect 9 |
| E4-12 | PARTLY | `A.param` header done. Guide step still says "Not covered here", steps:715. Defect 15 |
| E4-15 | PASS | SERVO_DSHOT_ESC 2 |
| E4-16 | PASS | `spin_cap.lua:64`; no other logic changed |
| E4-18 | PASS | Capacitor steps:842; motor table steps:852. See defect 17 |
| V3-7 | PASS | Numbers reproduced |
| E1-14 (A.param) | PASS | 13.81 and 17.95 match `CHAIN.md:1571`; ratios 1.23, 1.16 and 12.1 kg/m2 re-computed |
| E3-4 = E2-4, D-289 | PARTLY | steps:190-192 match V4; 12.2 + 2.0 = 14.2 gives a 1.0 mm wall. Defects 5 and 10 |
| E3-6 = E2-6 | PASS | 7.0 x 1.19 x 106 mm = 10.01 g (CALC); no old size left in C2 |
| E3-8 | PARTLY | Skin order right. Bare-core weight wrong. Defect 8 |
| E3-9 | PASS | 110 mm and about 500 mm, steps:603, 766, 767 |
| E3-10 = E4-11 | PASS | All connector words in the steps agree. The plan captions do not: defect 6 |
| E3-11 | PASS | Dry-fit in B1b, final fit in E7 after the motor test. Leftover: defect 18 |
| E3-14 | PASS | 14x12 text gone |
| E3-20 | PASS | Wood dowel, 600 mm or longer |
| E3-21 | PARTLY | Weights and most sums right. Other items of the finding not done: defects 12 and 13 |
| E3-22 | PASS | steps:715, before E3b, FC alone |
| E3-23 | PASS | Dry-mark in A2b, B0a, C1, C6; 889 mm right |
| E2-5 | **FAIL** | steps:670 still drives the elevon into its stop. Not named in the report. Defect 2 |
| E2-10 | PASS | Cups and keeper dry; metal to metal kept |
| E2-13 | PARTLY | Clevis text right. The clevis is not in the 99 N test. Defect 16 |
| E2-15 | PASS | 2 servos |
| S1-2 (A2 text) | PASS | 58 kPa claim gone |
| S1-4 (CG) | PARTLY | Steps right (26 to 30.35 mm; 16 / 52 / 81 mm). Section 14 of the guide says the opposite. Defect 3 |
| H1-1, V1-C | PASS | B0i1-4 and E7 agree: UR and LL lean right, UL and LR left. Checked again from the reaction-torque rule |
| E3-5 | PASS | New guide 950 mm; new check catches 900 |
| V4-M5 | PARTLY | Fixed in the generator; same words left at steps:176. Defect 11 |
| E3-12 | PASS | All five map corrections and the hub box size in |
| E3-19 | PARTLY | 0.4 mm from `COV_T`. "State one process" not done, steps:863. Defect 13 |

## 3. Defects and the exact fix

### MAJOR
1. **Tilt test, steps:779 (E3h).** Three faults:
   - No flight mode is named. The aircraft boots in QSTABILIZE (`A.param:29`, `:315`). There the horizon is drawn for hover (`GCS_MAVLink_Plane.cpp:146`), so a level wing shows about 90 deg nose down and the test cannot pass. E4-1 said "In FBWA"; the brief and the step lost it.
   - "If either is wrong, change AHRS_ORIENTATION" also covers the elevons. A wrong elevon with a right horizon is a servo direction. The student would then break a correct orientation.
   - (b) does not say which elevon goes which way.
   - **Fix:** "Switch to FBWA, props off. (a) Raise the leading edge: horizon nose up, both elevons trailing edge down. (b) Drop the right wing: horizon right roll, right elevon down, left elevon up. Horizon wrong: change AHRS_ORIENTATION. Horizon right but an elevon wrong: change SERVO5_REVERSED (left) or SERVO6_REVERSED (right). Never change the wiring." The sentence came from the T-298 brief, item 14.
2. **Stall test, steps:670 (D5b).** It orders "set the endpoint past the stop and drive each elevon into its +21 deg stop for 5 s". V2 (E2-2, E2-5): the tabs see about 181 MPa against 20 MPa and break. `TEST-PLAN-O4B.md:133` now says the opposite. It also needs the Kakute 8 V rail, which is set up one stage later (E3e). **Fix:** replace the bullet with "Built stall test: TEST-PLAN-O4B TP-18, against a fixture on the horn, never against the stop. Do it after E3b (8 V)."
3. **CG text, generator:348.** Section 14 still says "band 19-30.35 mm" and "Flying position: the pack at the aft end of the tray, 29 mm aft". Step E7 says to place the pack for 26 to 30.35 mm. **Fix:** replace item 2 with the E7 rule and the 16 / 52 / 81 mm sentence; delete the history.
4. **Arm tap test, generator:351.** Still "32-50 Hz ... Below 32 Hz stop". This is E2-8, which names this guide line: good arms are at 23 to 35 Hz and would be rejected. `TEST-PLAN-O4B.md:81` is already changed. No brief gave this line to anyone. **Fix:** "23 to 35 Hz, four arms within 8 %; 0.90 kg at the motor, 2.9 mm or less; below 1.6 mm re-check the clamp".
5. **Bridge bond length, steps:250, 252 (B0h).** "Coat the first 9 mm of the bridge (the bore depth)". The bore is 30 mm long (steps:188; `wing.py:710`, D-220 needs 30 mm bonded). Older text, but it now contradicts B0b. **Fix:** 9 -> 30 mm in both places.
6. **Plan captions, `A/cad/a_assembly_plan.py:99, 101, 102` (no owner in any brief).** The guide prints them above the step text: "XT60 to XT90 male" on the packs, directly over "solder the sockets (female)". Lines 48 and 49 still put the props on before docking. **Fix:** same words as steps E4p, E4a, B1b, B1. Captions only.
7. **Cup print file, steps:259 (B0i1) names `CGE-003-LL.stl`.** The file still has no bolt holes and no wire hole: 12,092.9 mm3 against 11,801.5 for the other three (measured today; V1-A). **Fix:** export it again, or write "print CGE-003-UR.stl four times" until then.

### MINOR
8. **Core weight, steps:86, 92 (A1) and 165 (A2).** The bare core has no tape at all, because the tips are taped after the cure. It weighs 105.7 - 25.5 = **80.2 g**, not 84.2. 84.2 g is right only with the tips taped (line 83 is right). In A2 the wing cannot be weighed: the cage is already docked and the skin is on. A wrong reference here hides 4 g of glue. **Fix:** 80.2 g at :86 and :92; delete the A2 weigh check and the 165.3 g at :158.
9. **D5b order, steps:669.** "Snap the pin" comes first and "pushrods OFF" second. A servo tester ignores the 1280 / 1720 limits. **Fix:** put the endpoint bullet first, with "both clevis pins off". Tester: turn slowly, stop at 20 deg.
10. **B0b check card, steps:188.** Asks for 10, 12 and 14 mm. A hub made to D-289 has 10.2, 12.2 and 14.2 and fails its own card. **Fix:** "bores = measured tube OD + 0.2 mm, flats = ream + 2.0 mm (drawn 10 / 12 / 14)".
11. **steps:176.** Delete "price not found" (R14 is $2.30).
12. **Old sizes that contradict the cut list or the CAD part table:**
    - pins: :214 15 -> 12.5; :233 29 -> 37.5 and 16 -> 13; masses :210 0.17 -> 0.14 g, :230 0.33 -> 0.42 g and 0.18 -> 0.15 g
    - doublers: :239 1.4 -> 1.7 g
    - tray floor: :386 1.5 -> 1.2 mm (`TRAY_PLATE_T`; the print list now says 1.2)
    - fin fairing: :508 "14 mm rib" -> 25 mm rib, 28 mm groove (`wing.py:1364`); C4 :517, :520 8.4 -> 9.0 g
13. **Rest of E3-21 and E3-19:** :554 tools "PETG" -> Onyx; :577 "no separate foam line" -> T7; :863 delete "vacuum-formed", keep printed; generator:398, 403, 408 delete the solved open items; generator:256 "saddle" -> centre node.
14. **Pads, steps:767 and 762.** The text says S5 / S6 on the "aft edge". With the arrow to the left tip the real pads are M5 / M6 on the leading-edge side (`knowledge/2026-12-22-kakute-h743-wing-layout.md`, section 4 and "Mounted"). **Fix:** correct with T-301b. Until then add "measure the route before cutting the 110 mm extension".
15. **Firmware, steps:715.** Replace "Not covered here" with the procedure from the `A.param` header (version, load, reboot, load, reboot, read back).
16. **Receipt test in D4, steps:649.** Load the rod **and clevis** to 99 N (E2-13).
17. **Wrong motor turns, steps:864 (E7).** The step only covers a wrong direction. Add: "If the wrong station turns, correct the signal wire order, not the phase leads."
18. **B1 `need`, steps:331.** Still lists the props (P02), which are not used in this step. Delete.
19. **"Hard-mounted" left** at steps:695 (E2) and `parts_links_a.py:31`. It is on silicone pads (D-274).

### NOTE
20. B1 cage sum: the printed parts add to 238.9 g; the text says 239.0 (V4 rounding). Harmless.
21. D-289 is cited in the steps but is not in `redesign/params/CHANGE-LOG.md` or `docs/` yet.
22. `check_map()` stops the generator when BOM line T8 is dropped, because GER-002 names it. That is right, but change both in one edit.
23. The Yaapu telemetry step from E4-3 is not in the steps, the test plan or `A/flight/`. The go/no-go needs the "spin_cap" text on a ground station or by USB. Reported openly by T-298.
24. Two board revisions exist (RC02, RC04) with different small-pad names. Add "read R5 and T5 on the board you received" to E3h.
25. The parts tables still say "XT90 female" and "XT90 male" from `electrical.py`; T-301a has that.

## 4. Simpler, or can be removed (not blocking)
- Do the first power-up, tilt tests and motor test before the cover goes on. E7 now closes the cover first, then may ask to swap soldered leads under it.
- Section 14 of the guide repeats E7 (weight, CG, power-up). Replace items 1, 2 and 4 with "see E7". That removes the source of defect 3.
- Print one cup file four times instead of four files.

## 5. Not checked
- No gate, simulation, CAD build or film. `lua` is not installed, so there was no syntax check by the real interpreter; I read the one changed line.
- ArduPilot source was read on master, not on 4.7.3 or 4.7.4.
- The lean against the corrected CAD (the conductor did that; T-301a was not in the tree when I looked).
- Real servo direction, endpoints and pad names: only the bench can show them.
- Process: `plans/agent-log.jsonl` does not exist in this repo, so agents, models and steps cannot be scored. T-298's report says "All 21 items done" but does not mention E2-5, which its brief lists.
