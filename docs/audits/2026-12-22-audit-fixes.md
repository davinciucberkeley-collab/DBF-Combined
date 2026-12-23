# Pre-order audit: state of every finding after the fix pass (T-296)

Date 2026-12-22. Source of the findings: `docs/audits/2026-12-22-preorder-audit.md` section 5; where a lane report and its double-check (V1 to V4) differ, the double-check was used. `A/` = `redesign/qp/A/`. Committed and pushed 2026-12-23 (AM-453, AM-454); nothing is bought. The raw outputs `A/mechanism/out/T286_data/` and `T293_sims/` that the audit reports cite stay on the laptop only.

**States.** FIXED = changed in this pass, with the file and the check. PARTLY = part changed, the rest named. DECISION Dn = waits for that decision of the audit's section 2 (D16 is new, see 2). HANGAR = belongs to the hangar repo, steps H-1 to H-6, not part of this pass. TEST = only a bench or flight test can close it; the test is written. NOT STARTED = named, not done. NONE NEEDED = the audit asks for no change.

**Result (2026-12-23).**

| Check | Result |
|---|---|
| `A/proofs/run_all.py` | exit 0, 113 claims, 0 failing |
| `collide_a.py` (CAD) | PASS: 711 bodies in 137 parts, 3 elevon poses, 0 overlaps over 0.05 mm, 0 loose wire ends |
| `a_assembly.py` (build order) | PASS: 77 steps, 137 of 137 parts, 0 blocked, 0 without support |
| `collide_glb_a.py` (exported model) | PASS: 137 bodies, 45 wire strands, largest contact 0.034 mm against 0.05 |
| Drawings, print and cut files | 54 of 54 drawings, 73 sheets, 0 outside the frame; 37 of 37 print files match the CAD solid within 0.5 %; cut files 0 checks failed |
| Stock, strategy and ledger checks | pass, 0 errors |
| `tools/refresh.py --check` | five targets listed, all on purpose: `sims`, `design_checks`, `film`, and `replays` and `explorer`, which follow them (section 10) |

**The three gates were run again on the final CAD files; they were not accepted on a comparison.** One correction: a failed file write at 22:37 had left `A/cad/model/*/interfaces.json` without the centers of gravity while the gates ran. The files were rebuilt afterwards. Checks on this: only `cg_xyz_m` differs; the input of the build-order gate made from the final files is byte-identical to the one used (`python -I redesign/qp/A/cad/collide_a.py --job-only --no-sweep`, then the SHA-1 of `A/cad/out/_job.json` is `8eb1d0dc3841139678b78e406884aaf720286bc4`); the overlap input has 0 differences in value; the exported model was exported again and is byte-identical. The cause of the failed write is not known (Windows error 22; a drawing file failed the same way at 22:50 and passed on the second run).

## 1. Reviews

Five fresh reviewers, one per batch, none of them an author of the work. Every defect went back to the author and was fixed, unless this report names it as open.

| Review | Batch | Result |
|---|---|---|
| `2026-12-22-audit-fixes-review-1.md` | parameters, shop text, guide generator, bench tool | 7 major, all fixed |
| `2026-12-22-audit-fixes-review-2.md` | test plan, schedule, flight documents, BOM and order files | 1 blocker (damper test, N-3), 5 major, all fixed |
| `2026-12-22-audit-fixes-review-3.md` | proof chain, requirements, scripts | 6 major, all fixed |
| `2026-12-22-audit-fixes-review-4.md` | CAD, build steps against the CAD, drawings, cut files | 6 major, none in the shapes; all fixed |
| `2026-12-22-audit-fixes-review-5.md` | drawing build and carriers, refresh tool, records | 1 major (the build guide had not been rebuilt yet), 12 minor, 7 notes; all fixed or named here |

## 2. New in this pass

| Id | What was found | State |
|---|---|---|
| N-1 | Left and right servo leads were swapped: the CAD and the guide put the right servo on output 5, `A.param` puts the left elevon there. The elevons would have moved the wrong way in roll | FIXED: left = M5 / SERVO5, right = M6 / SERVO6 in `A/cad/amodel/electrical.py` and `A/cad/a_build_steps.py` (D5b, E3b); tilt test in E7 checks it |
| N-2 | The mass of the centre node CGE-006 came from a volume of 13,444.4 mm3; the drawn solid is 13,632.6 mm3 | FIXED: 36.8 g (was 36.3); the volume function is within 0.1 % of the solid |
| N-3 | The damper bench method proposed in the double-check passed an almost empty damper | FIXED: TP-22 uses three weights and a step ratio (`A/TEST-PLAN-O4B.md`), found and re-run in review 2 |
| N-4 | With 48 h (EST) of coupon tests in the plan, the schedule slack is -11 days, not +2 | DECISION D16. 28 team hours a week with 5 booked mornings gives +9 days (0 at weather chance 0.60). `python -I redesign/qp/A/schedule_a.py` |
| N-5 | The corrected motor tilt lowers the pitch inertia by 2.6 %. The lowest pitch gain margin, 2.014 against 2.0, could become about 1.96 to 1.98 (EST, not run) | DECISION D9. Written into the simulation plan with 5 % lower pitch rate gains (`docs/audits/2026-12-22-WP5-simulation-plan.md`) |
| N-6 | The half-filled damper case is unstable from 28.5 to 29.0 m/s; the line is 28.8. "29.0" was only the first unstable step of a 0.5 m/s grid | FIXED as text in the claim (no limit added); the wing twist test decides |
| N-7 | Printed parts were exported without the cuts marked "on assembly": tray notches and conduit floors were missing from the print files | FIXED: every print file has all cuts of its part and is compared with the CAD solid (limit 0.5 %). The old spar-plug files CGE-007 had no strut socket and no spar bore: do not print them |
| N-8 | The cup print fault (V1-A) came from an open mesh union, not from the CAD part. The first version of the test compared the four files only with each other | FIXED: `A/drawings/render_drawings_blender.py`; the drawing build stops on a failed part, a missing print file or a volume off the CAD solid |
| N-10 | The flight-controller redraw moved the servo pads: the stock leads (240 mm) are 151 mm short on the right and have no slack on the left | FIXED in the steps and the CAD mass: 190 and 40 mm extensions. Not in the BOM: D3 |
| N-11 | The build step sent the ESC ground to the pad beside M1; that pad is Vx (8 V) | FIXED, found in review 4 |
| N-12 | Step A1 listed core cuts of an older wing | FIXED: sizes deleted, the WNG-001 drawing set is the only source |
| N-13 | Part names and masses on the drawings came from model files last written on 9 December | FIXED: `tools/refresh.py` now rebuilds them first (target `model`) |
| N-14 | The carrier print file of the flight controller (AVN-010) held 13 loose pieces | FIXED: 4 solids whose rails follow the pads of the CAD; a wrong piece count now stops the drawing build. The thin rails were never test printed and could snap (EST) |
| N-15 | The stored masses of four printed parts are lower than drawn volume x 1.27 g/cm3: AVN-010 1.27 against 1.96 g, CGE-007 6.34 against 7.57, AVN-013 0.35 against 0.41, WNG-003 1.42 against 1.59 | NOT STARTED: found in review 5, the basis of the stored masses was not checked, nothing changed. The weigh-in on arrival decides |
| N-16 | The views on the bulkhead sheets FIN-005 and WNG-013 do not show the 12 mm spar hole; the feature table lists it as already in the cut file | NOT STARTED: the cut files (`A/drawings/cut/`) have the hole and are what the shop gets |
| N-9 | Five claims passed without saying which known worse case fails (fence 242.4 m, cruise about 180 s, entry window about 2.8 %, gain margin 2.014, N-6) | FIXED as text; the limits and inputs wait for D1, D8, D9 |

## 3. E1 flight physics

| Id | State | Where and check |
|---|---|---|
| E1-1 | DECISION D1 | Drag input untouched. Claim CL-A-CRUISE-AVAIL now says it fails at the double-check's drag (about 180 s against 201.6 s) |
| E1-2 | DECISION D2 | Thrust factor 0.93 untouched. TP-1 now measures the factor and the watts at 533 and 549 gf |
| E1-3, E1-4 | DECISION D9 | Simulator plant; written in the simulation plan, not changed |
| E1-5 | PARTLY | CG rule in TP plan, guide step E7 and two new claims. Tray travel waits for D9 / tray design; weights need the scale |
| E1-6 | FIXED | CL-A-SM uses the flown CG: 7.51 % |
| E1-7 | DECISION D1 | THR_MAX untouched |
| E1-8 | FIXED | `A/TEST-PLAN-O4B.md` TP-1, `A/bench/bench_analysis.py` |
| E1-9 | FIXED | `A/proofs/gen_params_a.py`: landing 20.52 mm, roll 61.8 deg/s, lean 28.5 deg, output 0.802; each compared with its report in review 3 |
| E1-10 | FIXED | TP-11 cites the UIUC section data (0.75 to 0.91 for the wing); 0.75 kept until the test |
| E1-11 | FIXED | `A/sitl/latdir_a.py`: Cn_beta 0.1765 (was 0.1876) |
| E1-12 | PARTLY | The two sets of constants are recorded side by side; making them one changes the simulator, so it goes with D9 |
| E1-13 | FIXED | `A/prop_a.py`, table rows from the vendor file |
| E1-14 | FIXED | README, DEMO-INDEX, CLAUDE.md, REQUIREMENTS-A, MISSION, Explorer page |
| E1-15 | FIXED | Mission part deleted from `A/mission_gate_a.py` |
| E1-16 | FIXED | No-fly item in `A/flight/FLIGHT-CARD-A.md` and `PREFLIGHT-A.md` |
| E1-17 | DECISION D1 | After the drag |

## 4. E2 structures

| Id | State | Where and check |
|---|---|---|
| E2-1 | PARTLY | TP-3 measures the force-stroke curve. `landing_a.py` cannot read a measured curve yet: NOT STARTED. Foam purchase: D3 |
| E2-2 | PARTLY | Servo endpoints 1280 / 1720 and the TP-18 fixture are in. The carbon stop tab is a design change: DECISION (with D9, new part) |
| E2-3 | FIXED | Damping band 2.0e-3 to 3.6e-3 N m s/rad at 25 C; TP-22; claims |
| E2-4 | FIXED | Step B0b and part texts; final ream = measured tube + 0.2 mm, flats milled last to ream + 2.0 mm (D-289) |
| E2-5 | FIXED | TP-15 to TP-18 rewritten |
| E2-6 | FIXED | Strip 7.0 x 1.19 x 106 mm, 10.01 g, in the CAD, guide and BOM text |
| E2-7 | FIXED | Cup claims on the M3 and nyloc joint: 0.33, 7.33, 14.45 |
| E2-8 | FIXED | Arm acceptance 23 to 35 Hz in the plan, guide and bench tool |
| E2-9 | PARTLY | Pull test written. No product in stock is named: D3 |
| E2-10 | FIXED | Steps B1a, B1, D2a |
| E2-11 | FIXED | 55 C stop (EST) in TP-1 and the bench tool |
| E2-12 | FIXED | TP-12 on the 25x23 tube |
| E2-13 | TEST | Measure-on-arrival table |
| E2-14 | PARTLY | Strap count corrected (2 used, 0 spare); block against sliding is part of the tray change, not started |
| E2-15 | DECISION D14 | Guide and BOM both say 2 now |
| E2-16 | FIXED | Bond claim retired; servo-stall 0.51, cap peel 0.19 |
| E2-17 | FIXED | Note and case corrected; see N-6. The 28.8 limit was not added |
| E2-18 | DECISION D13 | The plan names the loads and the 15 January check |
| E2-19 | FIXED | Parking rule in `PREFLIGHT-A.md` |
| E2-20 | FIXED | Cradle from core offcuts in the test plan, $0; not drawn |
| E2-21 | NONE NEEDED | |
| E2-22 | NOT STARTED | Note only, not checked by the audit |
| E2-23 | TEST | TP-10b step 7b |
| E2-24 | FIXED | After-landing check on the flight card |

## 5. E3 CAD, build guide, BOM

| Id | State | Where and check |
|---|---|---|
| E3-1 | DECISION D7 | Requirement A-U3 says the fit is not shown |
| E3-2 | DECISION D3 | No priced line added or removed |
| E3-3 | FIXED | `A/drawings/cut/`: 9 outlines and one sheet with all 19 pieces, smallest gap 1.87 mm. Coupons need another laminate (TP-13) |
| E3-4 | FIXED | = E2-4 |
| E3-5 | FIXED | Spar row from the CAD (950 mm); the stock check now fails on a short spar |
| E3-6 | FIXED | = E2-6; one weight in step C2 |
| E3-7 | FIXED | CGE-001 shows 16.00 with R 0.5 at the mouth |
| E3-8 | PARTLY | Build text fixed (glass on bare foam). The tape mass stays in the CAD until the tray change, about 21.5 g too heavy |
| E3-9 | PARTLY | Lengths corrected in the steps (right servo 190 mm, left 40 mm, airspeed 490 mm); the extensions are not in the BOM: D3 |
| E3-10 | FIXED (D11 to confirm) | Sockets on the packs, pins on the aircraft: CAD names, steps, BOM text |
| E3-11 | FIXED | Dry fit in B1b, final fit in E7 |
| E3-12 | FIXED | `A/cad/parts_links_a.py`; a check stops on a missing or zero-quantity line |
| E3-13 | PARTLY | Bore labels, cut outlines, FIN-005 trim, closed solids for all 54 drawn meshes and a true solid for CGE-006 (`A/cad/step/parts/CGE-006-solid.step`). In the faceted STEP export two motor cups (CGE-003-LL and -UR) and 8 other parts are still open meshes, listed in `A/cad/step/README.md`: print from the STL files. NOT STARTED: true solids for the other open parts (FIN-003 first) and tolerances on the bonded bores |
| E3-14 | FIXED | R09 deleted, TP-12 kept |
| E3-15 | DECISION D3 | Text says the $0 shipping is assumed |
| E3-16 | FIXED | Links corrected; `bom_a.py` stops on a verified line without a product link. Six lines moved to unverified |
| E3-17 | FIXED | Cove strip drawn 3 x 1 mm; measure-on-arrival table |
| E3-18 | FIXED | `A/MANUFACTURING-STRATEGY.md`; `tools/check_mfg_strategy.py` passes |
| E3-19, E3-20, E3-22 | FIXED | Steps E7, A3, E3e; cover name in the CAD now reads its 0.4 mm |
| E3-21 | FIXED | Weights from the part table |
| E3-23 | PARTLY | Dry-mark before each cut; spares are a purchase: D3 |
| E3-24 | FIXED | `tools/refresh.py` runs the wire inventory before the wire table |
| E3-25 | FIXED | `A/cad/step/README.md` says which state the files are |
| E3-26 | DECISION D13 | |
| E3-27 | DECISION D3 | |

## 6. E4 avionics, tests, schedule

| Id | State | Where and check |
|---|---|---|
| E4-1 | FIXED on paper, TEST | `AHRS_ORIENTATION` 6; CAD, step E3h; the two tilt tests decide |
| E4-2 | DECISION D3 | Missing parts listed, not added |
| E4-3 | FIXED | Receiver on R5 / T5, `SERIAL5_PROTOCOL` 23 |
| E4-4, E4-5 | FIXED | `A/bench/bench_analysis.py` self-test passes; pass lines 0.889 and 0.855 |
| E4-6 | FIXED, opens D16 | Hours are in `schedule_a.py`; see N-4 |
| E4-7 | FIXED | Order dates to 8 January 2027 |
| E4-8 | PARTLY | Flight card, checklist, battery sheet written. Legal steps: D12 |
| E4-9 | DECISION D9 | Flight values are stated in `A.param`; fence breach and combined failsafes not simulated |
| E4-10 | FIXED | 1280 / 1720 as start values, pushrods off at first power-up |
| E4-11 | FIXED (D11 to confirm) | = E3-10 |
| E4-12 | FIXED | Firmware pinned, read-back after the second load |
| E4-13 | FIXED | TP-21 and TP-22 |
| E4-14 | FIXED | 0.746, or 0.768 at mass +3 % |
| E4-15 | FIXED | `SERVO_DSHOT_ESC` 2 |
| E4-16 | FIXED | `A/sitl/lua/spin_cap.lua`; checked with a Python model, not with a Lua interpreter |
| E4-17 | FIXED | Plan rewritten, 384 to 276 lines |
| E4-18 | FIXED | Steps E6a and E6 |
| E4-19 | FIXED | `A/REQUIREMENTS-A.md`; two dropped conditions put back after review 3 |
| E4-20 | PARTLY | Items that touch files of this pass; the telemetry script is not in the steps |

## 7. S1 simulations re-run at 1.9788 kg

| Id | State | Where and check |
|---|---|---|
| S1-1 | DECISION D8 | Flight card: no transition until decided; requirement A-P3 has the 100 m line |
| S1-2 | FIXED | Claim retired |
| S1-3 | FIXED, TEST | Flutter with the CAD wing mass and the calculated skin: 91.1 m/s. Without the skin 25.9 m/s, below the 28.8 line, so the wing twist test decides |
| S1-4 | FIXED, TEST | CG rule; pack goes where the balance reads 26 to 30.35 mm |
| S1-5 | DECISION D9 | Claim says 2.014; see N-5 |
| S1-6 | DECISION D9 | Card limits drift to 0.5 m/s |
| S1-7 | FIXED | 26.7 of 30 MPa |
| S1-8 | FIXED | New manual target `design_checks` |
| S1-9 | DECISION D8 | Claim says it fails at 242.4 m with the simulated run-out |

## 8. Seller pages and items added by the double-check

| Id | State | Where and check |
|---|---|---|
| V03, W02, R15 prices | FIXED | Total $1,991.90, margin $8.10 (`bom_a.py`) |
| W01 pack | DECISION D4 | |
| V01 radio | DECISION D5 | |
| R12 fluid | DECISION D6 | |
| P01, W08, W11, V04, V06, W03, R07 | FIXED | Stock states written in the BOM notes |
| R05, R11, R13, W09, G02 amounts | DECISION D3 | |
| Product links | FIXED | = E3-16 |
| Amazon and Zoro lines | NOT STARTED | Need a hand read by Dillon (audit section 6) |
| V1-A | FIXED | See N-8; one cup file is printed four times |
| V1-B | NOT STARTED | Pack tray change, with E2-14 and the tape mass; waits for a go |
| V1-C | FIXED | Direction check in steps B0i, E7 and `PREFLIGHT-A.md` |
| V2-1 | FIXED | Two 45 x 30 x 1.6 mm boards, 14.6 mm in all, real pads and sockets from the Holybro drawing (`knowledge/2026-12-22-kakute-h743-wing-layout.md`). Chips, current shunt, card slot and the USB lead are not drawn: no size is published |
| V2-2 | FIXED | TP-18 loads a fixture on the horn |
| V2-3 | FIXED | TP-21 yaw, TP-22 damper |
| V4-M1, V4-M2 | DECISION D8 | Stated in the claim and the card |
| V4-M3 | DECISION D4 | |
| V4-M4 | NONE NEEDED | |
| V4-M5 | FIXED | |
| V4-M6 | FIXED | `A/structures/structures_a.py` 11.70 N; script not run |

## 9. Hangar findings

| Id | State |
|---|---|
| H1-1 | FIXED in the CAD: UR and LL flipped, sum of the yaw moments 0. New claim checks the sum and each motor's direction |
| H1-4 | Source side: prices and links corrected; the 30-day re-read belongs to the order week |
| H1-6, H2a-2 | FIXED here (four claims retired); hangar side H-1 |
| H1-12 | FIXED here (props parked before packing); hangar side H-3 |
| H2a-3, H2a-6, H2a-10 | FIXED here (pack 273.4 g, stored values, prices) |
| H2b-5, H2b-12 | HANGAR H-5: path in `make_hangar_sections.py` and four dates in the Explorer page, not touched |
| V3-2 | FIXED: two wire claims. Hover 22 A of 44 A; the 65 A peak is above the steady rating and is information only, no short-time rating was found |
| V3-7 | FIXED: comment corrected. The 72 A limiter does not cut in (worst case 64.9 A, EST) |
| H1-2, H1-3, H1-5, H1-7, H1-8, H1-9, H1-10, H1-11, H1-13, H1-14, H1-15 | HANGAR |
| H2a-1, H2a-4, H2a-5, H2a-7, H2a-8, H2a-9, H2a-11, H2a-12, H2a-13, H2a-14, H2a-15 | HANGAR |
| H2b-1, H2b-2, H2b-3, H2b-4, H2b-6, H2b-7, H2b-8, H2b-10, H2b-11, H2b-13, H2b-14 | HANGAR |
| H2b-9 | DECISION D10 |
| V3-1, V3-3, V3-4, V3-5, V3-6, V3-8 | HANGAR |

## 10. Not verified

- No simulation, finite-element or flutter run was made (rule: ask first). The hub stress with the corrected motor tilt, the soft mount with the taller flight controller and N-5 wait for D9; the plan is `docs/audits/2026-12-22-WP5-simulation-plan.md`.
- `tools/refresh.py --check` still lists five targets as stale, on purpose. `sims` (flight, hover and landing runs), `design_checks` (structure, flutter and linkage scripts) and `film` are run by hand only and were not run or accepted: their stored results belong to D-286 to D-288, and the flight controller, the center of gravity and the inertia changed since. `replays` and `explorer` stay stale only because they follow `sims` and `film`. A new simulation round is decision D9; the film waits for Dillon's go and still shows the old flight controller, motor tilt and wire routes.
- `spin_cap.lua` was checked with a Python copy of its logic; no Lua interpreter is installed.
- `structures_a.py` was corrected but not run. `davinci_verify_a.py` was not run against DaVinci.
- The 12 AWG wire rating (44 A) comes from the hangar's table; nobody opened a data sheet.
- The printed length of the flight documents (likely two pages each) was not checked.
- Everything measured on arrival or on the bench: orientation, damper, foam, wing twist, coupons, thrust.
