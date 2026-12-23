# Audit fixes, review 4: CAD, build steps, drawings (T-309, 2026-12-22)

`A/` = `redesign/qp/A/`. CALC = worked out here. EST = estimate. State of the files at 21:28, while the conductor's gate and drawing runs were writing.

**Result: 0 BLOCKER, 6 MAJOR, 7 MINOR, 1 NOTE.**
- **The 3-D shapes are right.** No defect in the geometry of `A/cad/amodel`. The gate run does not have to restart for a shape.
- **Fix defects 1 to 4 in the build steps** before a student uses them. They are text only.
- **Rebuild the drawings after defect 5.** The hub sheet made at 21:24 still says 16 mm across flats; the part is 14 mm. Do not machine from it.

## Defects

| # | Severity | Defect and evidence | Exact fix | Changes |
|---|---|---|---|---|
| 1 | MAJOR | **Servo leads come out too short.** The CAD route is now 391 mm right and 241 mm left (`servo_strands`, run here). The stock lead is 240 +-8 mm (`knowledge/order-risk-2026-12-05.md:60`). The right gap is 151 mm, but `a_build_steps.py:766` says 117 mm and a 155 mm extension: after one 15 mm lap that does not reach. The 117 comes from `electrical.py:1978`, which assumes the stock lead ended at the old pad. The left lead now has no slack, and no step says so. `:602` and `:603` still say 110, 350 and 198 mm. | `:602`, `:765`, `:766`: right 151 mm short, 190 mm extension; left no slack, 40 mm extension (gap + 8 tolerance + 15 lap + about 15 slack, CALC, EST). `:603`: 391 and 241 mm. `electrical.py:1978`: stock length 240 mm | text; HRN-001 mass by about 0.5 g (EST) |
| 2 | MAJOR | **A ground wire can land on 8 V.** `:766` sends the ESC ground to "the ground pad beside M1". The pad beside M1 is Vx, the 8 V servo supply. The row runs M (r 8.75), Vx (11.29), G (13.83): knowledge file section 4; `electrical.py` `_fc_grid`. | "the G pad of the M1 row: the third pad, at the leading edge. The middle pad is Vx (8 V): leave it empty in rows M1 to M4" | text |
| 3 | MAJOR | **The core cut list is for an old wing** (`:78`, table below). The servo slot is in the wrong place, and the bridge and centre node do not fit the slots given. This sentence was edited in this round, but its sizes were not. The WNG-001 drawing set has the right sizes. | Delete the sizes. Write: "cut from the WNG-001 drawing set only" | text |
| 4 | MAJOR | **No step fits the USB lead.** Its socket is under the flight board and opens aft at y -69.5. The right servo lead drops past it at x 64.4. T-301b reported this (its finding 5), and no build step mentions USB. TP-2 step 7d needs USB (`TEST-PLAN-O4B.md:48`). | E3e: "plug in the USB extender lead before the servo leads are soldered; leave its end where you can reach it". Its place is `-`: list it in EXPOSED-WIRING as not drawn | text now, CAD later |
| 5 | MAJOR | **Part names and masses on the drawings are old.** They come from `A/cad/model/*/interfaces.json`, last written 2026-12-09. Only `build_a.py` rewrites them, and `tools/refresh.py` never runs it. In the 21:19 run six made parts are old: CGE-001 (16 mm across flats, 38.5 block; the part is 14 and 37.5), CGE-006 (36.3 g), WNG-007 (10 x 0.83 strip), WNG-008 upper and lower, WNG-012 (6 x 0.5 strip). The harness file still says pad S5, so any viewer data built from it will too. | Run `python -I redesign/qp/A/cad/build_a.py`, then drawings (all stages), viewer data and the guide. Add it to `refresh.py` before those steps | generated files; no shape |
| 6 | MAJOR | **The drawing build does not stop when a part fails.** `render_drawings_blender.py:154-160` prints FAILED and goes on. `_work/` is never emptied, so `compose_drawings.py:638` can use the last run's mesh. A failed left or right copy just gets no print file. The volume check compares the files it finds with each other, never with the CAD, so the same fault in all four cups passes. `audit-fixes.md` N-8 says the test stops the build: only partly true. | Empty `_work/` in `jobs()`. Exit 1 on any FAILED part or missing print file. Put T-302's one-time comparison with the CAD solid into the check | drawing code |
| 7 | MINOR | **FIN-005 would be trimmed twice.** The DXF has the 0.5 mm steps already (`cut/README.md`); the sheet says "[trim on assembly]" (`make_drawings_a.py:326`). Step A1 (`:81`) does not name `drawings/cut/`. It asks for holes and slots the DXF already has, and gives both centre bulkheads a servo slot. Only the right one has it; the left has a 4 mm hole at x 109.5, z 3.8. | Sheet: "in the DXF, do not trim again". `:81`: cut from `drawings/cut/T2-nest.dxf`; right slot, left hole | text, drawing code |
| 8 | MINOR | The CGE-001 sheet calls out neighbour lengths as hole depths: (15) "dia 10.00 x 552.5 deep", (17) "dia 8.00 x 289.9 deep". The strut socket is 34 mm deep (row 11). | Cut the depth of an assembly hole to the part's own size | drawing code |
| 9 | MINOR | Pack size at `:794` is 105 x 35 x 29 mm. The CAD has 107 x 33 x 46 (`electrical.py:601`). | 107 x 33 x 46 mm | text |
| 10 | MINOR | Old weights: centre node 36.3 g (`:296`, `:335`), lens caps 3.8 g (`:478`, `:481`, `:485`, `:490`, `:497`), raceways 1.8 g (`:348`, `:351`, `:355`). | 36.8 (cage sum 239.5); 3.50 upper, 3.45 lower; 1.43 | text |
| 11 | MINOR | The airspeed extension of 460 mm is too short: 588 - 150 + two 15 mm laps = 468 mm (CALC) (`:765`, `:766`). | about 490 mm | text |
| 12 | MINOR | `a_assembly_plan.py:97` still solders the GPS and airspeed leads to the FC. They plug in. | "solder the RX lead; plug in GPS and airspeed" | text |
| 13 | MINOR | E3-19 is marked FIXED, but the name of AVN-008 (`electrical.py:1043`) still says 0.6 mm. `COV_T` is 0.4 mm. | Format it from `COV_T` | text in amodel |
| 14 | NOTE | `A.param:342` says the IMU position is not published. It is now SCALED: 2.7 mm toward the arrow, so y -77.7 mm. | Update it when INS_POS is reset (TP-2) | text |

### Defect 3: step A1 against the CAD cuts of WNG-001 (mm)

| Cut | Step A1 | CAD |
|---|---|---|
| Servo slot through the skin | x 83 | x 60.5 to 67.5 (right y 19.5 to 28.5, left y -84 to -76) |
| Servo groove | 5 x 3.2 | 6.0 x 3.2 |
| Bridge slot | y +-6.5 | y +-8.5 (the tube is 16) |
| Pack tray slot | y +-57 | y +-58.5 |
| Centre node | x 29.5 to 71, y +-16.5 | sleeve x 52.1 to 67.9, y +-60; boss x 26.9 to 60, y +-10.6; two flange slits x 19.5 to 120.5 |
| Rib saddle slots | y 349.5 to 410.5 | none |
| Airspeed lead grooves | missing | drawn |

## What was checked

| Item | Result | Evidence |
|---|---|---|
| H1-1 cant, thrust directions | PASS | Own rotation matrices, not `motor_R`; the two agree. Table below |
| H1-1 lean words | PASS | B0i1-4 and E7 (`a_build_steps.py:254`, `:863`), `PREFLIGHT-A.md` A, sheet CGE-003: all say UR and LL right, UL and LR left. Same as the geometry |
| H1-1 "seen from the motor end toward the hub, nose up" | PASS | Looking along the arm to the hub with -x up, your right is the side UR and LL lean to |
| One cup part for four stations | PASS | Bodies identical, five holes identical in the part frame. Section through each new print file: four 3.4 mm holes and one 4.8 mm hole |
| `fea_hub.py` sense | PASS | `:336` uses `CANT * CSENSE`. Not run |
| E4-1 orientation 6 | PASS | ArduPilot's yaw 270 turns the board's forward axis to the aircraft's left. Component side up needs no further turn. The arrow is drawn toward -y |
| Board right side up | PASS | Power board below, flight board above with sockets, IMU and arrow on top, overall 14.6 mm |
| Pad and socket positions | PASS | All used pads match x = 47 - r, y = -75 - a of the knowledge file; BAT-IN is on the aft side |
| Left and right servo | PASS | +y is right. E-HRN-07 ends at MEC-001-R (y +200) from M6; E-HRN-08 at MEC-001-L from M5. `A.param:37-38`: SERVO5 77 left, SERVO6 78 right |
| E4-3 receiver | PASS | R5 and T5; order of the receiver's own pads is EST and marked |
| E3-6 balance strip | PASS | 7.0 x 1.19 x 106 mm x 11.34 = 10.01 g; three layers of 1/64 in = 1.19 mm |
| E3-17 cove strip | PASS | 3 x 1 x 800 mm x 1.55 = 3.72 g; area still 3 mm2 |
| Centre node volume | PASS | Function 13,625 to 13,643 mm3; own random-point check 13,670 +-12; solid 13,632.6. All within 0.3 %. 36.8 g |
| WNG-008 mass | PASS | 2,723.5 and 2,762.8 mm3 x 1.27 = 3.46 and 3.51 g; file 3.45 and 3.50 |
| E3-7 bore size | PASS | Sheet CGE-001 row 6: 16.00, mouth radius in the note |
| Rule for neighbour space | PARTLY | Right on CGE-003 and FIN-003. Round neighbour holes keep the wrong depth (defect 8) |
| Volume test | PARTLY | Passes on the new 37 files. Limits in defect 6 |
| E3-13 FIN-005 trim | PARTLY | Shape right; words wrong (defect 7) |
| E3-3 DXF set | PASS | Units mm. 19 pieces, as the parts table. Smallest gap 1.868 mm, edge 2.0 mm. Hole places match the CAD. Nothing wrongly mirrored: the left-only holes are only in the left files |
| E3b, E3h, E6a routes | PARTLY | Heights, slits and pads match the CAD waypoints. Defects 1, 2, 4, 11 |
| D-289 hub words | PARTLY | Step B0b and the source are right; the sheet title is old (defect 5) |
| CLAUDE.md: CAD like the real part | PASS | SCALED and EST marked. Chips, shunt, SD slot and USB extender are listed as not drawn |
| CLAUDE.md: exposed wire | PARTLY | 0.612 strand-m (T-301b report). USB lead not listed (defect 4) |

Cant, m per N of thrust, + = counter-clockwise from above:

| Station (spin) | Sideways thrust y, z | Cant | Propeller reaction | Same sign |
|---|---|---|---|---|
| UR (clockwise) | +0.165, -0.241 | +0.0808 | +0.0145 | yes |
| UL (counter-clockwise) | -0.165, -0.241 | -0.0808 | -0.0145 | yes |
| LR (counter-clockwise) | +0.165, +0.241 | -0.0808 | -0.0145 | yes |
| LL (clockwise) | -0.165, +0.241 | +0.0808 | +0.0145 | yes |

The sum is 0.0000. With one motor reversed it is 0.16 in size, far over the 0.002 limit. Outputs 1 to 4 are LR, UL, LL, UR (`A.param` quad X, belly = front), which gives these spins.

## Could not check
- The 3-D gates and the proof chain: running in the conductor's session, not started here. `python -I tools/ledger_audit.py`: 0 errors.
- `make_cut_files_a.py` was not re-run, because it writes into the repo. Its one failure (centre node mass) should pass now: 13,632.6 against 36.8 / 2.70 = 13,629.6 mm3.
- Whether a stock SpeedyBee, GPS or airspeed cable has the plug the CAD draws. Look at the parts.
- Hub and soft-mount stress with the new cant and taller board. This needs an FE run.
- The WNG-001 sheets: text read, pictures not looked at.

## Process
`plans/agent-log.jsonl` does not exist, so agents and steps cannot be scored. T-301b finding 5 (USB) was reported and not acted on.

## Non-blocking suggestions
- Solder the four 12 AWG wires to the lower board on the bench, before the stack goes on its soft pads. The gap is 7 mm.
- Steps E3b and E3h both give the receiver wiring. Keep it in E3h only.
- Export one cup file instead of four.
