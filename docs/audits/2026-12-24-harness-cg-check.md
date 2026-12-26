# Harness mass position and the CG: independent check (T-318, part of T-311)

Reviewer, 2026-12-24. Source checked: commit 1f5dd3ea, read-only checkout. File paths are relative to `redesign/qp/A/` unless they start with `docs/`.

## Verdict: CORRECTED

The error is real. The size in the claim is close, but slightly low.

- The harness is one lump at x 42.8 mm. More than half of it (45.2 g of 87.0 g) is motor wire centred at x -40.5 mm.
- Put each wire on its own drawn route and the flying CG drops from **27.51 mm to 25.6 mm** (range 25.4 to 25.8, EST).
- That is ahead of the 26.0 mm forward flying limit (EST), with the pack already at its aft stop. No pack travel is left.
- **No claim changes status**, because no claim tests the flying CG against 26.0 mm. That is a gap in the proof chain. A claim for it would fail.
- About 2.3 g of lead in the fin tubes (x 294 mm) brings the drawn aircraft back to 26.0 mm. The test plan already allows this (`TEST-PLAN-O4B.md:259`).

## Old and new

All masses and wire weights per metre are EST. "Claimed" is the figure under test.

| Quantity | Now in source | Claimed | This check (range) | Limit | Result |
|---|---|---|---|---|---|
| Harness centroid x, y, z (mm) | 42.8, -1.4, 9.7 | 8.8, -9.7, 11.9 | 5.8, -12.8, 12.5 (x 1.0 to 8.9) | none | |
| CG as drawn, pack forward (mm) | 22.88 | 21.15 | **21.0** (20.8 to 21.2) | 19.0 to 30.35 | pass |
| Flying CG, pack at 29 mm aft stop (mm) | 27.51 | 25.8 | **25.6** (25.4 to 25.8) | at least 26.0 (EST) | **outside** |
| Same, hard aft limit (mm) | 27.51 | 25.8 | 25.6 | at most 30.75 | pass |
| Side offset (mm) | 3.62 | 4.04 | **4.2** (4.16 to 4.25) | at most 5.0 | pass |
| Static margin (% chord) | 7.51 | | 8.27 | at least 5 | pass |
| Ixx, roll (kg m2, drawn) | 0.09251 | | 0.0934, +1.0 % (0.9 to 1.1) | | |
| Iyy, pitch (kg m2, drawn) | 0.03558 | | 0.0362, +1.7 % (1.6 to 1.9) | | |
| Izz, yaw (kg m2, drawn) | 0.10429 | | 0.1054, +1.0 % (1.0 to 1.2) | | |

The range comes from one row: 5.0 g of "sleeves, ties, foam tape, solder" has no drawn route. I tried it at the motor cups and hub holes (its name says so), at the old lump, in the bay, and at the mean of the other rows (used as best value). For the flying CG to reach 26.0 mm that row would have to sit at x 133 mm. So the conclusion does not depend on it.

The claimed 25.8 mm is the top of my range.

## 1. How the harness mass gets into the CG

- It is one lump. `cad/amodel/electrical.py:2006-2008` draws a 2 mm proxy cylinder. Its position is a mix of two points: the 12 AWG battery pairs at their own centroid (72.3, -4.8, 21.3), and everything else typed at (31, 0, 5).
- `sitl/cad_mass.py:15-20` takes that centroid and the 87.0 g as one point mass. I reproduced 1,713.72 g, 22.879 mm, -3.622 mm and all three inertias exactly.
- `proofs/gen_params_a.py:165-166` copies the CG into `params-A.json`. The CG claims in `proofs/claims_a1_flight.py:117-159` read it.
- Likely cause: the typed point is older than the motor change. The old motors had 400 mm leads and needed 7.8 to 17.5 g of extension (`MASS-GATE.md:135, 151`). The X2216 has 100 mm leads, so the extension grew to 45.2 g. The position was not updated.

**Is the wire counted twice?** No.
- The motor mass is 67.5 g "with 100 mm leads" (`cad/amodel/propulsion.py:144`, EST that the page mass includes them).
- The extension row starts 80 mm along the route: 100 mm of stock lead less a 20 mm splice overlap (`electrical.py:1953-1956`). 5.26 m x 8.6 g/m = 45.2 g.
- The correct centroid therefore uses only the route after the first 80 mm. Using the whole route would be wrong: it gives 25.2 mm.
- The ESC line (20 g, 7.2 g board plus "leads, caps", `MASS-GATE.md:41`) does not include motor wire.

## 2. Where the wires run

Route of the motor wires from `phase_route()` (`electrical.py:1730-1756`), confirmed by build steps B0k and B2c (`BUILD-GUIDE-A.md:694-717, 1208-1222`): motor, cup, arm tube bore, 4.8 mm hole beside the hub, hub conduit, raceway under the pack tray, ditch, bay, ESC pads.

- Each route is 501 to 535 mm. Each extension is 421 to 455 mm, and 315 to 337 mm of it is ahead of the leading edge.
- UR and LL run in arm tube A (x -84.5 mm). UL and LR run in arm tube B (x -71.5 mm).
- The ESC is behind the leading edge (x 67 to 102 mm). The routes end exactly on its motor pads (x 70 and 82 mm), so the wires must be this long.

| Row of `HRN_ITEMS` | Mass (g) | Centroid x, y, z (mm) |
|---|---|---|
| Phase extensions | 45.2 | -40.5, 0.0, 5.8 |
| 12 splices | 1.8 | -79.0, 0.0, 0.0 |
| 12 AWG battery pairs | 23.8 | 71.1, -5.2, 21.5 |
| 8 power joints | 2.4 | 68.1, -9.4, 23.4 |
| ESC signal | 1.2 | 66.4, -26.3, 36.3 |
| Receiver and GPS leads | 1.9 | 46.7, -15.2, 30.6 |
| Airspeed lead to the left tip | 3.8 | 82.2, -206.9, 12.5 |
| Groove ties | 0.2 | 70.8, -11.0, 16.0 |
| Servo lead extensions | 1.7 | 59.6, -32.9, 28.0 |
| Sleeves, ties, tape, solder | 5.0 | no route (see range above) |

## 3. Claims and limits

I put the fix in a scratch copy and ran `cad_mass.py` and the full `run_all.py` on it. Base run first: 113 claims, 0 fails. With the fix: 113 claims, 0 fails, same status counts, flying CG 25.65 mm (one lump, positions rounded to 0.1 mm).

**These claims compute from the CG:**

| Claim | Limit | Now | Corrected | Status |
|---|---|---|---|---|
| CL-A-CG | at least 19 mm | 22.88 | 21.03 | pass, margin 20 % to 11 % |
| CL-A-CG-HI | at most 30.35 mm | 22.88 | 21.03 | pass |
| CL-A-CG-TRIM-FWD | at least 19 mm | 22.88 | 21.03 | pass, margin 20 % to 11 % |
| CL-A-CG-TRIM-AFT | at most 30.75 mm | 27.51 | 25.65 | pass |
| CL-A-SM | at least 5 % | 7.51 | 8.26 | pass |
| CL-A-CG-LATERAL | at most 5 mm | 3.62 | 4.18 | pass, margin 28 % to 16 % |
| CL-A-CG-ADDED-LO | none | 16.2 mm | 28.3 mm | information |
| CL-A-CG-ADDED-HI | none | 81.7 mm | 93.8 mm | information |

The last two rows change the shop rule in `TEST-PLAN-O4B.md:260`. "17 to 48 mm, or up to 78 mm with the pack moved" becomes about 29 to 60 mm, or up to 90 mm.

**These claims store results made with the old CG or inertia.** They do not move by themselves. Corrected values are EST: read between the stored runs at 22.96 and 27.53 mm, or a formula. No simulation was run.

| Claim | Limit | Now | At 25.6 mm (EST) | Status |
|---|---|---|---|---|
| CL-A-PITCH-USE | at most 0.60 | 0.50 | 0.56 from the D-286 runs; 0.604 on the older D-272 line that set the 26 mm limit | pass on D-286, thin; just over on D-272 |
| CL-A-LANDING-STROKE | at most 22 mm | 20.52 | 20.7 | pass |
| CL-A-MS-RIB | at least 0 | 0.028 | between 0.028 and 0.060 | pass, thin |
| CL-A-MS-BOND | at least 0 | 0.11 | 0.11 at both CGs | pass |
| CL-A-TIPOVER | at least 30 deg | 30.77 | 30.70 pack forward, 31.06 flying | pass, thin |
| CL-A-CNBETA | at least 0.03 | 0.1765 | 0.1788 (script run at 25.65 mm) | pass |
| CL-A-VIB-GM, -SHIFT | at least 2.0 | 2.13 | inertia is 1 to 2 % higher; +0.8 % gave +0.8 % in D-286 | pass, not re-run |
| CL-A-WIND-LEAN, -OUTPUT, -CAP | 40 deg, 0.5 s, 0 s | 28.5, 0, 0 | no run at a forward CG | not known |
| CL-A-ROLL-141, -GATE | 44.8 deg/s, 1.7 s | 61.8, 1.47 | no run at a forward CG; Ixx +1 % | not re-run, wide margins |

- CL-A-MS-SPAR, CL-A-GUST-N, CL-A-MS-FIN and the vibration-band claims also cite `cad_mass.json`. I did not recompute them. Their margins are wide.
- Cruise trim elevon goes from 6.4 to 7.3 deg (`sitl/latdir_a.py`, EST). No claim limits it.
- Not a claim, but thin: the hardest transition case (RQ4) peaks at 18.8 deg of elevon at 27.53 mm and hits the 20 deg stop at 22.96 mm. At 25.6 mm it is at least 19.3 deg.

**What this does not say.** 25.6 mm is the drawn aircraft at 1.714 kg. The predicted aircraft is 1.978 kg. If the extra 264 g is centred aft of about 28 mm (it was 16 mm), the real CG is still behind 26 mm. Where that mass will sit is not known. The balance check decides.

## 4. Other masses in the wrong place

CG shifts are on the as-drawn aircraft. None of them moves the flying CG back above 26.0 mm.

| Item | What is wrong | Shift in CG x |
|---|---|---|
| HRD-001, 26.87 g of epoxy, screws, paint | Typed at x 100 mm (`electrical.py:2113`). The 107 epoxy joints in the CAD average x 63 mm by count, 88 mm by contact area | -0.6 to -0.2 mm (EST, mass per joint not known) |
| PRP-003 ESC, 20 g | 12.8 g of it is "leads, caps". The battery wires and signal lead are now also in HRN-001. Possible double count; the capacitor is real | 0 to -0.46 mm (upper bound) |
| PWR-001 pack, 273.4 g | About 9.8 g of pack leads is counted at the pack body. Connector and half the leads do not slide with the pack | +0.20 drawn, +0.04 flying; side offset 0.3 mm better |
| Motor stock leads, 8.5 to 10.3 g in all | Counted at the motor centre, not along the arm | +0.13 to +0.16 mm (gauge not published) |
| Servo stock leads, 1.4 g each | Counted at the servo | -0.11 mm in all |

- Inertia, same file: `cad_mass.py` gives no own inertia to the glass skins (WNG-011, -012, -014) or the fin ribs (FIN-002). By simple boxes this is about +2.3 % Ixx, +1.2 % Iyy, +2.3 % Izz. That is as large as the harness error.
- Checked and fine: the receiver (error at most 0.04 mm), and the GPS, flight controller and bay cover, which sit at their drawn places.

## 5. Smallest correct fix (not made)

1. `cad/amodel/electrical.py`, `build_harness()`, lines 2007-2008: replace the typed point (31, 0, 5) with the mass centroid of the `HRN_ITEMS` rows, each on its own route. Start the phase row 80 mm along the route. Then run `sitl/cad_mass.py` and `proofs/run_all.py`. I tested this in a scratch copy.
2. That fixes the CG only. Iyy stays 1.7 % low, because one lump has no spread. Add the harness own inertia in `sitl/cad_mass.py` (about +0.9, +0.6 and +1.1 x 10^-3 kg m2 for Ixx, Iyy, Izz), or split HRN-001 into located parts. The split is already asked for in `docs/audits/2026-12-22-audit-H1-hangar-validate.md:153`.
3. Add a claim in `proofs/claims_a1_flight.py`: flying CG at least `cg_fly_fwd_mm`. It fails today at 25.6 mm, so the team must choose: ballast, moving a part aft, or a measured limit.

## Scorecard

| Criterion | Score | Reason |
|---|---|---|
| A-P4 band 19 to 30.35 mm, hard aft 30.75 mm | PASS | 21.0 to 25.6 mm |
| A-P4 static margin, side offset | PASS | 8.3 %; 4.2 mm |
| A-P4 forward flying limit 26 mm (EST) | FAIL as drawn | 25.6 mm at the aft stop; needs ballast or growth centred aft of 28 mm |
| `CLAUDE.md`: every number cites its source | FAIL | (31, 0, 5) and x 100 mm have no source in `electrical.py` |
| `CLAUDE.md`: estimates labelled | PASS | wire weights and limits are marked EST |

**Blocking:** fix 1, before the next simulation round. The current rounds use 27.53 mm.
**Non-blocking:** fixes 2 and 3; the HRD-001 position; the ESC mass split. Simpler: once HRN-001 is split into located parts, the proxy lump and `BAT_PATH_CG` can be deleted.

## Process

- Validators: `run_all.py` on the scratch copy, 0 fails before and after. `tools/ledger_audit.py` on the clean checkout gives 19 errors, all evidence files that are not in that commit. None concerns the CG.
- Not run: the 3-D collision gates and the simulations.
- This repo keeps no `plans/agent-log.jsonl`, so there is no agent log to score.
- Nothing was changed in either checkout except this report.
