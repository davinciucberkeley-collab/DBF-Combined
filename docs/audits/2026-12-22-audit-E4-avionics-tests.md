# Audit lane E4: avionics, power, firmware, test plan, schedule (T-292, AM-450, 2026-12-22)

Reviewer lane, design state D-288. Nothing was fixed, ordered or simulated. "RAW" = `redesign/qp/A/mechanism/out/T286_data/E4/`. "A.param", "TEST-PLAN", "SCHEDULE", "REQ" = `redesign/qp/A/A.param`, `TEST-PLAN-O4B.md`, `SCHEDULE-A.md`, `REQUIREMENTS-A.md`. "Guide" = `redesign/qp/A/BUILD-GUIDE-A.md`, which is generated: edit `cad/a_build_steps.py` or `make_build_guide_a.py`, then run `make_build_guide_a.py`. All web pages were read on 2026-12-22.

**Sign-off: not yet.** Two items must be settled before the order: E4-1 (flight controller direction) and E4-2 (parts missing from the BOM). Most other fixes cost $0.

## 1. Checks run

| Check | Result | Where |
|---|---|---|
| `python -I tools/ledger_audit.py` | 126 requirements, 294 tasks, 0 errors | RAW `ledger_audit.txt` |
| `python -I redesign/qp/A/bom_a.py` | total 1,983.71, margin 16.29, 11 unverified lines (stored prices) | RAW `bom_a.txt` |
| `python -I redesign/qp/A/schedule_a.py` | slack +2 d; p 0.60 -13 d; hours x1.25 -2 d; latest safe F01 18 Feb | RAW `schedule_a.txt` |
| `python -I redesign/qp/A/bench/bench_analysis.py --selftest` | exit 1; limits are still MN2212 at 1.47 kg (E4-4) | RAW `bench_selftest.txt` |
| `python -I redesign/qp/A/proofs/run_all.py` | **not run**: it rewrites tracked files. Stored `proofs/out/CHAIN.md` was read | - |
| All 177 A.param names against the current ArduPlane parameter list | all exist, no duplicates | https://ardupilot.org/plane/docs/parameters.html |
| A.param against what four D286 SITL runs loaded | 28 flown parameters never loaded, some values differ (E4-9) | RAW `param_diff.txt` |
| Board definition, parameter storage, notch, DShot and CRSF code at Plane 4.7.3 | read | github.com/ArduPilot/ardupilot commit d9c5097c |
| Vendor pages for motor, ESC, FC, servo, RX, TX, GPS, airspeed, charger, watt meter | read | readymaderc.com, docs.holybro.com |
| Jacobs dates | access ended 18 Dec, resumes 19 Jan 2027; spring training dates TBD | https://jacobsinstitute.berkeley.edu/making-at-jacobs/ |

No tracked file was changed by these checks (git status compared before and after `ledger_audit` and `bom_a`).

## 2. Findings

### E4-1 The build guide mounts the flight controller backwards for the parameter it loads
- **Severity:** BLOCKER (flight safety; $0 to fix). **Status:** NEW
- **Evidence:** Guide:2284 "Arrow on the FC points aft (AHRS_ORIENTATION 0, CAD note)"; also Guide:2239 and 2270; source `cad/a_build_steps.py:725` and nearby lines 710, 717, 728, 783. A.param:330 is `AHRS_ORIENTATION,0`. A.param:332 defines body x forward as the leading-edge side. In ArduPilot, 0 means the arrow points to the nose, and 4 is yaw 180 (`libraries/AP_Math/rotations.h:28,32`, commit d9c5097c).
- **Cause:** "aft" in the CAD frame was paired with the default value. The simulations cannot see it: `sitl/run_case.py:24` and `sitl/run_fwd.py:28` skip this parameter.
- **Effect:** with the arrow aft and value 0, measured roll and pitch have the wrong sign. The controller then drives the aircraft away from level at first lift-off.
- **Fix, pick one:**
  - **A (my pick, no CAD change):** keep the arrow aft. A.param:330 -> `AHRS_ORIENTATION,4`. In `a_build_steps.py:725` change "(AHRS_ORIENTATION 0, CAD note)" to "(AHRS_ORIENTATION 4 = yaw 180)". Regenerate the guide. INS_POS1 stays, because it is in body axes.
  - B: turn the board so the arrow points to the leading edge and keep 0. Then every "arrow aft" text changes and the wire routes to the board pads must be re-checked in the CAD.
  - With either: add a step to Guide section 14 before "Power-up, props OFF" is signed. In FBWA with props off, raise the leading edge: the horizon must show nose up and both elevons must move trailing edge down. Drop the right wing: the horizon must show right roll and the elevons must oppose it.
- **Pass check:** text and parameter agree; the two hand tests are recorded with a photo.
- **Owner:** DBF-Combined source, then bench test.
- **Confidence:** high on the conflict. Not checked: which board edge the real pads face against the CAD routes (`cad/amodel/electrical.py:627` says "orientation mine").

### E4-2 Parts the avionics build needs are not in the BOM, and the margin left is about $5
- **Severity:** BLOCKER (changes what is bought). **Status:** NEW
- **Evidence:**
  1. **Signal wire.** The harness uses 26/28 AWG wire for the ESC signals (5 x 0.134 m), receiver (4 x 0.061 m), GPS (6 x 0.150 m), airspeed (4 x 0.621 m) and a servo extension (`cad/amodel/electrical.py:1750-1756`). BOM-A.csv has only W07 (18 AWG) and W11 (12 AWG). The airspeed kit cable is 15 cm.
  2. **GPS lead.** The V04 page states no connector. The H743-Wing uses JST-GH plugs. A search excerpt of the Pyrodrone page lists only the module in the package (page itself not read, HTTP 429).
  3. **XT60 half for the bench.** The WM150 watt meter is XT60. The packs become XT90. W05 dropped its XT60 pair (ORDER-1.csv O1-08). The two XT60s cut off the packs are both the same gender, so an opposite half is probably missing. W10 (3 male + 3 female) is fully used by tail, 2 packs, charge lead and WM150 in/out, with no spare.
  4. **Heat-shrink link.** W05 `source_url` opens 14 AWG wire (`docs/audits/2026-12-22-seller-pages-1.md` finding 6).
  5. **Margin.** The same file puts today's margin at $5.10 (FC +5.16, charger +4.99, before tax), not $16.29.
- **Cause:** the harness is one lump in the mass table (HRN-001) and never became purchase lines.
- **Fix, in this order:** (a) ask the team and the Jacobs Electronics Lab for about 6 m of 28 AWG silicone wire, JST-GH leads and one XT60 pair: $0, my pick; record the answer in BOM-A.csv as a $0 line named "team/Jacobs stock, confirmed by <name, date>". (b) If not available, add one line "28 AWG silicone wire + JST-GH pigtails + XT60 pair" to BOM-A.csv and ORDER-1.csv. Price not checked; it must fit under $5.10 or another line must go. A candidate is T7/T8 (E4-6). (c) Correct the W05 URL.
- **Pass check:** `bom_a.py` margin >= 0 at today's prices, and every wire in `EXPOSED-WIRING.md` has a BOM line.
- **Owner:** DBF-Combined source; Dillon decision if money is needed.
- **Confidence:** high on the wire. Medium on XT60 gender (pages do not state it). GPS lead: not confirmed.

### E4-3 The receiver is wired to a pad that is not a normal serial port, so no telemetry reaches the pilot
- **Severity:** MAJOR. **Status:** NEW
- **Evidence:** A.param:283 `SERIAL6_PROTOCOL,23`. On this board R6 is a pulse-timer input by default; it becomes a UART only with `BRD_ALT_CONFIG 1` (Kakute H743-Wing `hwdef.dat` lines 113-120 and README line 44). A.param has no `BRD_ALT_CONFIG`. ArduPilot's CRSF and ELRS pages ask for a full UART including TX. No build step names the receiver pad (Guide E3h, line 2436). The pre-flight go/no-go needs the "spin_cap" text (`sitl/lua/spin_cap.lua:10`, TEST-PLAN:45), and that text can only arrive by telemetry or USB. The Yaapu telemetry screen is named only in the K09-L file `redesign/team/F5/RC-LINK.md:55`.
- **Effect:** stick control may work, but telemetry and the script message will not.
- **Fix:** wire the receiver to R5/T5 (UART5, SERIAL5, DMA on, README line 43). A.param:283 -> `SERIAL5_PROTOCOL,23` and add `SERIAL6_PROTOCOL,-1`. Name the pads in `a_build_steps.py` steps E3b and E3h. Add a step "install the Yaapu script on the Pocket, confirm that spin_cap text appears". Alternative: keep R6/T6 and add `BRD_ALT_CONFIG,1` (no DMA on that port).
- **Pass check:** bench, props off: stick input, link quality and "spin_cap V .. cap .." all show on the Pocket.
- **Owner:** DBF-Combined source, then TP-2. **Confidence:** high (board files). The pad position in the CAD was not checked.

### E4-4 The go/no-go tool judges the wrong motor and the wrong mass
- **Severity:** MAJOR (it decides 29 Jan). **Status:** NEW
- **Evidence:** `bench/bench_analysis.py` has `GATE_KG = 1.47`, `MN_I_MAX = 13.0`, `T_HOVER = 396.0` and a `MAKER` table for Kv 780. TEST-PLAN steps 6-7 and the T-083c re-spec (line 244) still tell the team to run it. The design is an X2216 880KV at 1.9788 kg. My arithmetic: hover is 533 gf per motor (1978.8 / (4 cos 17 x 0.97)); the fresh T/W 2.0 line is 1,035 gf, not 769; the sag 1.6 line is 828 gf, not 615.
- **Effect:** too little thrust can print PASS, and a healthy X2216 (model 18.65 A) prints FAIL against 13 A.
- **Fix:** in `bench_analysis.py`, take mass and motor limits from `params-A.json`: mass 1.9788, current limit 24.94 A phase (32 A for 30 s maker), and the MAKER rows and hover power regenerated with `prop_a.py` for the X2216. Remove the MN2212 and X2212 groups. Update TEST-PLAN:57 and 244. Re-run `--selftest`.
- **Pass check:** the self-test exits 0 on synthetic X2216 data and exits 1 when thrust is set 20 % low.
- **Owner:** DBF-Combined source. **Confidence:** high; file read and run.

### E4-5 The TP-1 pass line is stale and would reopen the design by mistake
- **Severity:** MAJOR. **Status:** NEW
- **Evidence:** TEST-PLAN:12, 22 and 247 set derate >= 0.889, computed at 1.913 kg and a 204.6 s cruise need. At D-288 the first claim to fail is CL-A-WINDOW-MASS at derate -8.6 %, then cruise time at -9.2 % (`docs/audits/2026-12-21-sensitivity.md` section 2c). So the real line is about 0.93 x 0.914 = **0.850**. A result between 0.850 and 0.889 would trigger "failure reopens the configuration" with every claim passing.
- **Fix:** recompute with `prop_a.py` at 1.9788 kg, 141.7 s hover and 0.106 ohm motor resistance. Then set: pass >= 0.889 (keeps margin); 0.850-0.889 = pass on nominal, team review; < 0.850 = fail. Recompute the reference rpm (10,343) and thrust (1,185 gf) in the same run. Change TEST-PLAN:12, 22, 244-248.
- **Pass check:** a run of the claim chain at derate 0.850 shows 0 failing claims, and at 0.840 at least one.
- **Owner:** DBF-Combined source; Dillon agrees to the middle band. **Confidence:** the break-evens are one-at-a-time values. The combined case with +3 % mass was not checked.

### E4-6 Coupon tests have no time in the schedule, and some have no equipment
- **Severity:** MAJOR. **Status:** NEW (the missing force frame is KNOWN OPEN, TEST-PLAN section 3)
- **Evidence:** `schedule_a.py:15-17` counts 12 h of bench time for TP-1/TP-2 only. SCHEDULE's plan table has no row for TP-3 to TP-9 or TP-13 to TP-18. TEST-PLAN's own durations add up to about 7.5 days for TP-3 (2), TP-4 (1), TP-5 (1), TP-7 (1.5), TP-8 (1.5) and TP-9 (0.5), before cures. The slack is 2 days. TP-4, TP-5, TP-7 and TP-8 need a force frame or the wooden lever rig. TP-15 needs a dial gauge that is not in the BOM.
- **Fix:**
  1. Remove tests that no longer decide anything: TP-6 (withdrawn), TP-12 (its 14x12 tube, BOM R09, is quantity 0 and the drawn rib stays either way), TP-5 as written (14x12 doubler; the hub doublers are now 12x10 and the arms 10x8, so re-specify or drop). Drop TP-10b steps 2-6: they need the FC unsoldered and taped to each motor, and AM-106 made that result information only. Keep steps 1, 7 and 7b.
  2. For what stays, add rows with hours and a "must pass before" step: TP-3 before the feet are bonded; TP-4, TP-13 and TP-14 before the cage bonds; TP-7 and TP-8 before first cut of the parts they judge; TP-15 to TP-18 at step D5b.
  3. Ask a Berkeley lab for a force-frame loan now, not in January.
- **Pass check:** `schedule_a.py` with the coupon hours added still gives slack >= 0, or Dillon accepts the number.
- **Owner:** DBF-Combined source; Dillon decision. **Confidence:** high that the hours are missing. Durations are the plan's EST.

### E4-7 The order plan still assumes a December order
- **Severity:** MAJOR. **Status:** KNOWN OPEN (AM-140, T-093, T-276, T-277)
- **Evidence:** SCHEDULE rows O1, O1b and O2 say 1-11 Dec and 7-22 Dec. Nothing was ordered. RMRC lead is 5-7 d (EST). Today at RMRC: Pocket TX, GPS, 18650 cells and LiPo bags are on backorder (estimates: January 2027; bags December 2026). RMRC holds a whole order until every line is in stock (`2026-12-22-seller-pages-1.md` finding 1). The +2 d slack needs parts on hand on 19 Jan.
- **Critical path now:** order date -> parts by about 15 Jan -> Jacobs 19 Jan -> stand and solder 19-22 Jan -> TP-1/TP-2 25-28 Jan -> go/no-go 29 Jan -> B1/B2/B3 -> F01 16 Feb.
- **Fix:**
  - Set a last order date of about **Fri 8 Jan** (7 d lead, EST) in SCHEDULE O1.
  - Order first, in a separate in-stock RMRC order: P01 motors (all 4), P02 props, P04 ESC, V03 FC, W02 charger, G01 watt meter, V02 receiver, W10, W11, W05, V05, M01, plus W01 packs (RDQ), V07 card, G02, B03 and T9 (Amazon). These are TP-1/TP-2 and long-lead items.
  - Radio: use the in-stock Pocket variant found by the seller lane, and find cells and LiPo bags in stock elsewhere. No pack may be charged before the bags arrive.
  - GPS second: the first flight needs it, TP-1/TP-2 do not.
  - Order with it, because B1 starts 26 Jan: R15 tube (EU, stock not confirmed), R12 fluid (back order), foam, tubes, glass and epoxy.
- **Pass check:** SCHEDULE shows real dates; every TP-1/TP-2 line has a seller marked in stock on the order day.
- **Owner:** Dillon decision, then DBF-Combined source. **Confidence:** stock read today; delivery times are EST.

### E4-8 No concept A flight card, preflight checklist or battery sheet, and no legal step is recorded as done
- **Severity:** MAJOR. **Status:** KNOWN OPEN for the flight card (Guide section 15); NEW for the rest

| Item | State today | File |
|---|---|---|
| FAA registration and marking | to do; $5 is in `bom_a.py`; the label position is for K09-L | `redesign/team/H3/COMPLIANCE.md` section 2 |
| TRUST for each pilot | to do | same, row 6 |
| Pilot named, hours | not named; 0 of 10 h logged | `redesign/team/H2/PILOT-LOG.md` |
| $1M liability cover | not confirmed; AMA costs $89 per pilot and is not in the BOM | COMPLIANCE section 4 |
| RFS permission, FRIA map check, UC Drone Program | all "to do" or "-"; the request takes >= 7 business days | COMPLIANCE sections 2, 3, 5 |
| Remote ID if RFS is not a FRIA | module X06 at $44.09, not in the BOM | COMPLIANCE row 9 |
| Flight card and preflight checklist | K09-L only: it asks for SPIN_MAX 0.81, a 17.4 V LiHV pack, 5 m/s wind | `redesign/team/H3/FLIGHT-CARD.md` |
| Battery procedure | K09-L only: tells the team to charge to **4.35 V per cell (LiHV)** | `redesign/team/H3/BATTERY-PROCEDURE.md` section 4 |
| Kill switch and radio-loss bench test | no step in TEST-PLAN; ORDER-1.csv O1-13 and SCHEDULE only say TP-2 will do it; requirement is <= 1 s (REQ:57) | TEST-PLAN section TP-2 |
| Crash and LiPo fire plan | partly: bucket of sand, no BOM line; no crash step for a damaged pack | BATTERY-PROCEDURE section 1 |

- **Danger:** the concept A RDQ pack is a normal LiPo (4.20 V per cell, 16.8 V). REQ:62 points to a procedure that would overcharge it. Put a stop line at the top of that file first.
- **Fix:** (1) today: add to the top of `BATTERY-PROCEDURE.md` "K09-L LiHV pack only. Concept A pack: LiPo mode, 4.20 V per cell, 16.8 V maximum". (2) Write one two-page concept A flight card from the K09-L one: limits (wind 4 m/s, REQ:40; pack at the 29 mm aft stop; weighed mass <= 2.163 kg), spin_cap text seen, 0.94 read back with the script removed, power up lying level (ArduPilot's tailsitter guide warns of a DCM error otherwise), motor test, arm switch, kill switch, radio-loss check, fire and crash steps. Add the kill-switch and radio-loss steps to TP-2 as well. (3) File TRUST, FAA and the UC and RFS requests in January. (4) Confirm RFS on the FAA FRIA map before ordering: if it is not one, $44.09 is needed and the budget fails.
- **Pass check:** COMPLIANCE section 5 has evidence in every row before F01. Motor stop <= 1 s and radio loss -> QLAND shown on the bench, props off.
- **Owner:** Dillon decision (people, liability) and DBF-Combined source. **Confidence:** files read; FAA site and map not checked today.

### E4-9 Failsafes were never simulated on this aircraft, and the current limiter is untested
- **Severity:** MAJOR. **Status:** NEW
- **Evidence:** the radio-loss, battery and motor-out runs in `sitl/runs/` (`Fa_battC`, `Fa_battH`, `Fa_moC` and others) date from 2026-11-15 at 1.38-1.50 kg with the MN2212-era model. None is at 1.979 kg. A fence breach was never run. RAW `param_diff.txt`: the D286 runs without the Lua script set `BATT_MONITOR 0`, `THR_FAILSAFE 0` and `FENCE_ENABLE 0`, so the 72 A limiter and all failsafes were off. Radio loss in cruise circles at `WP_LOITER_RAD 40`: at 18 m/s that is 39.5 degrees of bank and a stall near 15.7 m/s (my arithmetic, v^2/(g R); Vs 13.8).
- **Fix:** ask Dillon for one simulation round: radio loss in cruise and in hover, low and critical battery in both, fence breach in both, with BATT_MONITOR, THR_FAILSAFE and FENCE as flown. Pass: no stall, no ground contact except QLAND, stays inside 240 m. Limiter: needs four motors, so move that line of TP-2 from "before 29 Jan" to the tethered aircraft; the 29 Jan test then checks one motor and the sensor calibration only.
- **Owner:** Dillon decision (sims need approval), DBF-Combined source, TP-2. **Confidence:** run dates and parameters read from files.

### E4-10 First power-up can drive the servos into the elevon stops
- **Severity:** MAJOR. **Status:** KNOWN OPEN (A.param:32 says bench-set), start values NEW
- **Evidence:** A.param:46-51 has 1003/1976 and 1024/1997, carried from K09-L. The EMAX ES3054HV turns 90 +/- 8 degrees per 1000 us (RMRC page), so these give about +/-44 degrees at the arm. The elevon needs +/-20 and the hard stop is at 21. With an 8.5 mm arm and a 9.155 mm horn, 20 degrees needs about +/-240 us (EST).
- **Fix:** A.param SERVO5 and SERVO6: MIN 1260, MAX 1740 until calibrated. Add to step D5b: disconnect the rod for the first power-up, centre, connect, then widen to a measured +/-20 degrees and write the values back to A.param.
- **Pass check:** +/-20 degrees by protractor, no contact with the stop, servo not buzzing. **Owner:** DBF-Combined source, then bench. **Confidence:** medium; linkage taken as nearly linear.

### E4-11 The battery connector is specified with the pins on the pack side
- **Severity:** MAJOR (short circuit risk, $0). **Status:** NEW
- **Evidence:** Guide:2502 and `a_build_steps.py:804-820` put the XT90 **male** on each pack and the female on the aircraft; so do BOM W10 and the CAD part PWR-001. The usual practice is the shrouded female on the battery, because the pack is always live.
- **Fix:** swap them: female on both packs and on the watt-meter output; male on the aircraft tail, charge lead and watt-meter input. The count stays 3 + 3. Change `a_build_steps.py:804-820`, W10, ORDER-1.csv O1-11, and the names in `cad/amodel/electrical.py:979,1119`. CAD envelopes are already EST for both halves. If the team means "male" by housing and not by pins, write "pins recessed" instead.
- **Pass check:** no bare pin can be touched on an unplugged pack. **Owner:** DBF-Combined source. **Confidence:** medium: the convention is from general practice, no vendor page was found that states it.

### E4-12 Firmware is not pinned, and in 4.7.3 the second notch can load wrong
- **Severity:** MAJOR. **Status:** NEW
- **Evidence:** TEST-PLAN:66 says only "Flash ArduPlane"; the guide says "Not covered here" (line 2265). Stable for this board is 4.7.3, beta is 4.7.4-beta1 (firmware.ardupilot.org, git-version.txt). In 4.7.3 `Parameters.cpp:1481-1491` gives the second notch run-time defaults while it is off, and a value equal to the default is not saved. After the first load and a reboot, `INS_HNTC2_MODE 0` and `HMNCS 1` can come back as 1 and 3 (fixed in 4.7.4-beta1, PR 34251). An added notch at 240 Hz is not in the gain-margin model, which has 2.119 against 2.0.
- **Fix:** write in TOOLCHAIN.md and the guide: firmware = ArduPlane 4.7.4 for KakuteH7-Wing if stable by the flash day, else 4.7.3. Add `INS_HNTC2_REF,0` to A.param. Procedure: load, reboot, load again, reboot, read back every line.
- **Pass check:** read-back diff against A.param is empty; HNTC2 shows MODE 0, FREQ 120, HMNCS 1. **Owner:** DBF-Combined source, then FC0 bench step. **Confidence:** from source code; not reproduced on hardware.

### E4-13 Tests for two thin claims are missing: hover yaw and cold damper torque
- **Severity:** MAJOR. **Status:** NEW
- **Evidence:** CL-A-YAW-MODEL has 3.8 % margin (0.363 against 0.35 N m). REQ:39 calls for a "hanging yaw test" and the BOM buys its parts (G03, G04, B03), but TEST-PLAN has no sheet, number or date. CL-A-SERVO-COLD has 2.9 % margin (1.544 against 1.5) and rests on an EST cold fluid torque of 0.0536 N m. No test measures it: "damper" and "fluid" do not appear in TEST-PLAN.
- **Fix:** add two short sheets with no new equipment.
  - **TP-21 yaw:** aircraft or stand frame hung on a cord, B03 cell at a measured arm, +/-0.10 throttle difference. Pass >= 0.35 N m; 0.30-0.35 lowers the wind limit; < 0.30 stops free hover. Before F01.
  - **TP-22 damper:** one filled damper at room temperature and after a night at about 0 C. A known weight on a known arm; time the 40 degree sweep. Pass: torque <= 0.0536 N m at the design slew rate. If it fails, use a thinner fluid grade and re-check the cold flutter claim. Before the elevons are closed.
- **Owner:** DBF-Combined source, then bench. **Confidence:** high that the sheets are missing (text search of TEST-PLAN).

### E4-14 The TP-11 stall line does not match the requirement
- **Severity:** MINOR. **Status:** NEW (test itself KNOWN OPEN, D-281)
- **Evidence:** TEST-PLAN TP-11 fails anything under CLmax 0.81 and "reopens the configuration". The chain needs 0.746 at 1.979 kg and 0.768 at mass +3 %. TP-11 flies in March, too late to change the wing.
- **Fix:** pass >= CLmax needed at the weighed mass (formula already in TP-11) x 1.04 for a 2 % speed margin. Between 1.00 and 1.04: pass, thin. Below: raise the cruise speed, using the +14.9 % cruise-time margin, before any redesign. Work out that trade now: at CLmax 0.70, 1.3 Vs is about 18.6 m/s (17.95 x sqrt(0.75/0.70)).
- **Owner:** DBF-Combined source; Dillon decision. **Confidence:** arithmetic only.

### E4-15 ESC type parameter is wrong for this ESC
- **Severity:** MINOR. **Status:** NEW
- **Evidence:** A.param:43 `SERVO_DSHOT_ESC,1` = BLHeli32/Kiss/AM32. The ESC runs BLHeli_S J-H-40 (RMRC page), which is value 2 (parameter list). ArduPilot uses other pulse widths for type 2 (`RCOutput.cpp:581-592,1154-1160`).
- **Fix:** A.param:43 -> `2`. **Pass check:** all four motors start and stop cleanly through the motor test, props off. **Owner:** DBF-Combined source. **Confidence:** high.

### E4-16 The spin-cap script can step the cap after a long bad reading
- **Severity:** MINOR. **Status:** NEW
- **Evidence:** `sitl/lua/spin_cap.lua:54-56` returns before `last_ms` is updated (line 64). The next good reading gets a `dt` equal to the whole hold, so the 0.02 per second limit and the 2 s filter are bypassed. A 2.5 s hold allows the full 0.049 step from 0.931 to 0.980. The header promises "no step in flight".
- **Fix:** line 63: `local dt = last_ms and math.min((now - last_ms) * 0.001, 0.5) or 0.0`. Repeat step 7c with a 10 s hold. Pass: cap moves <= 0.02 per second.
- **Line-by-line result, other points:**
  - Schedule, clamps and write throttle match D-277. Failed writes (line 44) are silent; add one warning text.
  - A dead current sensor removes the sag correction, so the voltage reads low and the cap goes high. Worst case is 1.0 on a fresh pack: one motor about 12,285 rpm against 11,667 (+5 %, A.param:58). Motor and ESC current stay in limits. TP-2's sensor calibration covers it.
  - A wrong reading inside 12.0-17.2 V is not detected (already stated in the design record).
  - "Save all parameters" from a ground station while the script runs stores the live value and destroys the 0.94 fallback. Add to the checklist: read 0.94 with the script removed.
- **Owner:** DBF-Combined source. **Confidence:** code read, arithmetic only; not run.

### E4-17 TEST-PLAN contradicts itself on the script and on settings
- **Severity:** MINOR. **Status:** NEW
- **Evidence:** the TP-2 re-spec has "`Q_M_SPIN_MAX` 1.0 (no script)", "reads 1.0", "0.94 (not 1.0)" and "script is back" in adjacent paragraphs. SCHEDULE rows FC0 and TP still say "no Lua script, D-256". TP-2 step 7d asks for a bench supply that is not in the BOM. ORDER-1.csv O1-22 says K-type probes; the item has none. TP-1 step 2 needs them.
- **Fix:** move sections 2.1, 2.2, 2.6 and all struck text to a record file. Keep one current TP-1 and one TP-2 with the 0.931 / 0.978 / 1.0 / 0.94 table. Do 7d with a fresh and a part-used pack. Use the G02 IR thermometer for the motor base and correct O1-22. Fix the two SCHEDULE rows.
- **Pass check:** `grep -n "SPIN_MAX.*1.0\|D-256"` finds nothing in the current sections. **Owner:** DBF-Combined source. **Confidence:** high.

### E4-18 The build guide lacks the ESC capacitor and the motor-to-output table
- **Severity:** MINOR. **Status:** NEW
- **Evidence:** the ESC kit includes a 35 V 470 uF capacitor (RMRC page). No guide step or CAD part places it. The guide checks motor direction (line 2738) but never says which motor goes to which output.
- **Fix:** add a step to solder the capacitor at the ESC battery pads, check that it fits under the bay cover, and weigh it. Add this table (from A.param:20 and ArduPilot quad X, belly = hover front; rotation agrees with the guide): output 1 = LR, MR, counter-clockwise; 2 = UL, MR, counter-clockwise; 3 = LL, MRP, clockwise; 4 = UR, MRP, clockwise. Note that the ESC's own M1-M4 numbers may differ.
- **Pass check:** motor test A, B, C, D turns outputs 1, 4, 2, 3 in that order (A.param:20), that is LR, UR, UL, LL. **Owner:** DBF-Combined source, then bench. **Confidence:** table derived from code and CAD, not tested on hardware.

### E4-19 Requirement rows carry old values, and 22 rows have no claim behind them
- **Severity:** MINOR. **Status:** NEW
- **Evidence:** stale values: A-U1 (total $1,760.76, REQ:10), A-D1 (pack), A-P8 and A-P16 (0.90 cap, MN2212), A-P8a (`Q_WVANE_ENABLE` 3; A.param has 0), A-P11 (servo ES3352HV), A-P17 (105 Hz, BW 40; A.param 115, 30), A-P25 (FC hard-mounted, roll 0.20/0.003; now soft mount, 0.19/0.00285). A.param comments at lines 32, 55-57 and 117-118 are stale too.
- **Rows with no claim in CHAIN.md:** A-U6, A-U7, A-D1, A-D4, A-D5, A-D6, A-P8a, A-P12, A-P14, A-P17, A-P18, A-P19, A-P20, A-P21, A-P22, A-P23, A-P25, A-D7, A-D9, A-D10, A-D11, A-D12. Some are covered elsewhere (A-U7 by EXPOSED-WIRING.md, A-P21 by this audit's name check). **No evidence found anywhere:** A-P12, A-P14, A-P18, A-P19, A-P23, A-D9, A-D10, A-D12.
- **Fix:** one pass over the table: put the D-288 value first and move old text to the change log. Add an "evidence" column: claim id, test id or "none". Pass check: every row has one of the three.
- **Owner:** DBF-Combined source. **Confidence:** row match by id text; a claim that covers a row without naming it would be missed.

### E4-20 Small items
- **Severity:** NOTE. **Status:** NEW
- `SERVO_BLH_BDMASK` 15 "after M4" (A.param:39): stock BLHeli_S has no bidirectional DShot, and the board README says only outputs 5-8 support it while `hwdef.dat:138-144` tags 1, 3, 5, 7. The motors are on 1-4. Drop the plan; the throttle-based notch is what was analysed.
- `BATT_AMP_PERVLT` 36.36 (Holybro) against 36.6 in the ArduPilot board file: 0.7 %, removed by the TP-2 calibration.
- The M6AC can discharge by itself at about 15 W (search excerpt of its manual), so reaching 14.9 V takes one to two hours per pack. Use the thrust stand instead.
- The Vx jumper must be at 8 V before servos are plugged in. It is in A.param:33 but should also be a tick box in Guide section 14.

## 3. Test coverage: estimated inputs and claims under 5 % margin

"Gear" = available without buying. Nothing below has been run.

| Input or claim (margin) | Test | Numeric line | Gear | If it fails |
|---|---|---|---|---|
| CL-A-BOX-FIT (0 %) | measure the built aircraft | in 1.2 x 0.5 x 0.4 m; trunk not measured | yes | remove props; $0 |
| CL-A-STALL-PRED (0.3 %), CLmax 0.75 | TP-11, in March | 0.81, does not match need 0.746 (E4-14) | yes | faster cruise; $0 |
| CL-A-COST-TOTAL (0.8 %; about 0.3 % at today's prices) | re-read pages on order day | $2,000 | yes | drop lines |
| CL-A-PROP-RPM (1.2 %) | TP-1 step 7b, audio | <= 11,667 | yes, phone | lower V_LIMIT in the script; $0 |
| CL-A-STRUCT-MASS (2.1 %), growth factor | W-1, weigh-in | <= 2.163 kg flying | yes | cut mass; do not fly above the limit |
| CL-A-TIPOVER (2.6 %) | none found | 30 degrees | yes: tilt board and phone | add a tilt test; land in less wind |
| CL-A-SERVO-COLD (2.9 %), fluid torque | **none** (E4-13) | none | yes | thinner fluid |
| Servo torque at 8 V | TP-18 | 56.9 N for 5 s | yes, on the built part | larger servo; cost not checked |
| CL-A-YAW-MODEL (3.8 %) | **no sheet** (E4-13) | 0.35 / 0.30 N m in REQ:39 | yes, B03 | lower wind limit; $0 |
| CL-A-CRUISE-NEED (4.0 %), 15 s hold | TP-20, flight log | 201.6 s; hold <= 15 s | yes | shorter hold or fewer laps |
| CL-A-ASSY-STEPS / PARTS (0 %, counts) | 3-D gates | exact count | yes | fix CAD |
| Rib margin (0.025), pad force and damping | TP-3 | Fp 37.5-39.0 N, damping 0.02-0.05, stroke >= 22 mm | yes, FC as logger; +/-16 g may clip | other foam (T7/T8 are bought) |
| Prop derate 0.93, motor resistance, idle current | TP-1 | 0.889, stale (E4-5) | yes, tool stale (E4-4) | config reopens |
| Pack resistance 30 mohm, ESC efficiency 0.98 | TP-1 log | **no pass line** | yes, WM150 | re-run model |
| FC mount pads, gain margin 2.119 | TP-10b step 7b | 29.3-32.5 Hz, damping 0.035-0.14 | yes | trim pads; $0 |
| Neutral point 45.9 mm | trim slope at two pack positions, F03 | no pass number | yes | move pack |
| Epoxy, PETG, tube, skin allowables | TP-4, 7, 8, 13, 14 | set | **no force frame**; lever rig fallback | longer bond or extra ply |
| Horn, linkage, free play | TP-15 to TP-18 | set | dial gauge missing for TP-15; borrow | larger horn |
| Current limiter 72 A | TP-2 | <= 72 A | needs 4 motors: tether only | lower current limit |
| Wind, flyable fraction 0.72 | WN1, 3 mornings | none | G05 anemometer | 5 mornings a week: +12 d |

**Order against purchase.** The Order 1 split is right in kind: it buys everything TP-1/TP-2 need except the items in E4-2. Two tests that could change a purchase come late: TP-1 (props, motors) on 25-28 Jan, and TP-11 (wing) in March. Only TP-1 can still change the order. Cutting foam on 26 Jan, before the 29 Jan decision, is an accepted risk in SCHEDULE.

## 4. Checked and found sound (against REQ rows A-P16, A-P18, A-P19, A-P21 and vendor data)

- Input voltage: the FC takes 3-8S, the ESC 3-6S, the pack is 4S.
- Current: ESC 35 A per channel (45 A for 5 s) against 18.65 A model; motor 32 A for 30 s; FC sensor 90 A continuous and 220 A peak against the 72 A limit; XT90 90 A.
- Servo rail: Vx 8 V, 6 A against two servos at about 1.3 A maximum; the servos accept 6.0-8.4 V.
- Outputs: motors on 1-4 (one timer), servos on 5-6 (another timer), so DShot and PWM do not conflict.
- Airspeed: MS4525 type, I2C, 5 V; `ARSPD_BUS 2` matches the board's I2C2.
- GPS serial default, microSD logging, FC hole pattern 25 x 25 mm.
- Motor directions and prop hands in the guide agree with ArduPilot quad X.
- Frame, tailsitter motor mask, Q_OPTIONS, battery failsafe actions 6/4, arm switch (RC5 153) and emergency stop (RC9 31) mean what the comments say. Arming checks are on.
- Rates, both notches, SPIN_MIN 0.23 and the D-282 roll gains in A.param are the ones the D286 runs loaded.
- Script heap 100,000 bytes loaded in SITL; the free heap on the board is a TP-2 check.
- Jacobs reopening on 19 Jan is now published. SCHEDULE can change "assumed" to "confirmed 2026-12-22".

## 5. Not covered

- `run_all.py` was not run. No simulation was run.
- FAA, FRIA and UC pages were not re-read; that status is from COMPLIANCE.md (2026-11-13).
- No ArduPilot wiki page for this board was reachable; the board README and hwdef were used.
- CAD position of each FC pad against the real board.
- GPS connector and cable; XT60/XT90 gender as delivered; M6AC manual (PDF not readable).
- Prices and stock outside RMRC (other lanes).

## 6. Process and non-blocking suggestions

- Process: `plans/agent-log.jsonl` does not exist in this repo, so agent steps could not be checked against `agents-v0.2.md`. This lane was one fresh reviewer and launched no agents.
- Could be simpler: TEST-PLAN is mostly superseded text; a current-only version would cut errors like E4-4, E4-5 and E4-17.
- Can be removed: TP-6, TP-12, TP-10b steps 2-6, the bidirectional DShot plan, BOM line R09 (quantity 0).
