# AM-084-TRAY: how far aft can the pack travel (feasibility memo, 2026-12-01)

Read-only study. No CAD edited, no gate run, no builder launched. All x in mm aft of the wing LE as in the CAD (common.py), CAD state of
commit 7e148154 plus the working tree. Numbers marked EST are not drawn or measured.

## Basis
- CG per mm of pack: 273.4 g / 1,918 g = 0.1426 mm/mm (the basis you gave). The proof claim CALC-A-CG-TRIM uses 270 g / 1,674.7 g basic CAD
  mass = 0.1612 mm/mm (proofs/claims_a1_flight.py:117-120, gen_params_a.py:106,115), so the claim will read about 0.5 mm further aft than
  the 1,918 g figures below. Pick one basis before the claim is re-limited.
- Nominal (drawn) CG 22.73 mm (sitl/cad_mass.json cg_x_m 0.022732; basic 1.67468 kg). Today: forward end 21.87 (6 mm), aft end 24.16 (10 mm) on the 1,918 g basis.
- Pack drawn x -45.5..-12.5 (common.py:50). Aft end today: pack aft face -2.5.

## Q1. Extra aft travel inside the existing slot, nothing else moved
The hard stop is the end of the core tray slot, x 22.5: wing.py:1117 (cut x -10..22.5, |y| <= 58.5), the same x as the raceway end
(common.py:145 RW_X1 0.0225), the cover roof start (electrical.py:265 COV_X0 0.0225) and the foam ditch 22.5..32 (common.py:149). Everything
printed that sits aft of the pack must fit before x 22.5. Stack aft of the pack face today (all are printed or webbing parts, none is the FC, cover, ESC or raceway):

| item | x today | cite | limit on aft travel |
|---|---|---|---|
| pack aft face at +10 trim | -2.5 | common.py:50, 52 | moves |
| rear end wall / lip tab, 2.0 mm | -2.5..-0.5 (wx1 = pack aft + TRIM) | wing.py:880, 887 | printed, follows TRIM |
| tray plate (CGE-008) aft end | +0.2 (2.7 beyond the pack face) | common.py:57 TRAY_X1; wing.py:858, 862 | printed, lengthen it |
| strap PWR-002 aft leg, inner / outer face | +0.5 / +2.1 (0.3 gap + 1.6 thick) | electrical.py:592, 594, 978-981 | webbing; legs at |y| 25..45, inside the slot |y| <= 58.5 |
| slot end | 22.5 | wing.py:1117 | HARD |

The stack is 2.5 + 2.1 = 4.6 mm behind the pack face, so the largest face position with 0.4 mm left to the slot end is
22.5 - 0.4 - 4.6 = 17.5 mm, i.e. 30 mm aft of drawn (20 mm more than today). CG there = 22.73 + 30 x 0.1426 = **27.0 mm** (1,918 g basis; 27.6 on the claim basis).
A tolerance-safe value is 28 mm travel (2.4 mm gap to the slot end): CG **26.7 mm** (27.2 on the claim basis).

Other items checked, none binding:
- Strap length: each strap is 300 mm (electrical.py:776, BOM W08); loop = 2 x (x span + z span) + 30 mm overlap (electrical.py:774-775). Today 213.8 + 30 = 244 mm. Plate +20 mm gives 254 + 30 = 284 mm (+0.7 g EST), under 300. The strap would stop binding only at about +28 mm of plate.
- Balance lead: leaves the pack end face at BAL_X (electrical.py:586, 1545-1549), runs on the pack top inboard to a plug at y 2..17, under the strap top run (z 58, y 25..45): moves with the pack, no clash with the aft leg.
- Power leads E-HRN-13 (electrical.py:587, 1529-1543): exit at pack aft - 5 mm, then down to the skin and aft on fixed skin waypoints x 3..57 to the XT90 male at x 64..79 (electrical.py:590, 1538). The CAD route is drawn for the drawn pack, so it does not change. Physically the route from the pack to x 64 shortens by the travel (28 mm of slack at the aft end, 34 mm against the forward end). That slack must be taped as an S-bend on the skin outboard of the end wall (|y| 56..69); it is a build instruction, not a CAD re-route. At 28 mm travel the exit x is 10.5, still forward of the x 15 waypoint, so the drawn waypoint order never reverses. Beyond about 33 mm of travel it would.
- XT90 pair (x 64..94, |y| 58..69) and E-HRN-12 (electrical.py:1425-1429, in the cover at x >= 94): 40+ mm clear.
- Bridge tube under the plate (|y| <= 8, ends x 51.5, wing.py:1116) and its socket boss (mouth x 27.5, top z 8.05, wing.py:109, 1121): the plate stops at about 18-20 mm, 7-9 mm short of the boss mouth. Centre rib (|y| 1) stays tangent to the bridge top (wing.py:864).
- Hub / centre node: the hub is at x about -78..-54 (forward of the tray), the node bulkheads are at |y| >= 60 (wing.py:104) and the node plate at x 31.5..71 (wing.py:128). Not in reach.
- FC x 32..62 at y -97.5..-52.5 (electrical.py:598-603), ESC, GPS: all at x >= 32, 14 mm clear of the slot end.
- Phase-lead raceway bonded under the plate x -59..22.5 (common.py:142-145, wing.py:850): the longer plate only adds bond area.
- Pack height: the pack top is z 55, the upper skin is at z 6.5 (x 17.5) to 7.9 (x 22.5), so at +30 the 46 mm pack stands over the wing's forward 17 mm instead of ahead of it. The CAD is the pack as a bluff body in any case; drag and NP effect of the changed pack position is NOT estimated here (the aero model would need a look).
- Anti-slip pad PWR-003 (electrical.py:975) sits at the drawn pack footprint only and already covers just part of the +10 travel; at +28 the pack would sit on bare plate. Straps hold it (not friction). Optional: lengthen the pad (EST +4 g).

Unit result: **max aft travel 30 mm from drawn (20 mm more than today), CG 27.0 mm; 28 mm with tolerance, CG 26.7 mm.**

## Q2. What it takes for CG about 27 and about 31
**About 27 mm: pack only, no parts moved** except printed CGE-008 and the strap length. Changes: TRIM 0.010 -> 0.028 (or 0.030), TRAY_X1 follows the pack (the relation today is TRAY_X1 = PACK_X[1] + TRIM + 0.0027, see common.py:50-57). Mass: plate/walls +about 4 g EST (volume of 20 mm of windowed plate plus two longer end walls, x about 10 mm, so the CG effect is under 0.05 mm), straps +0.7 g EST. Gates: see Q4.

**About 31 mm: not reachable by the pack alone.** It needs pack aft face at x = -12.5 + (31 - 22.73) / 0.1426 = +45.5 mm (58 mm of travel). The slot ends at 22.5, the ditch is 22.5..32 (common.py:149), the cover roof starts at 22.5 (electrical.py:265), the FC starts at 32 and spans the pack's y at its edge (electrical.py:598-603), the node plate starts at 31.5 (wing.py:128), and the pack would stand 45 mm above a wing about 10 mm thick. Moving all of that is outside "do not move FC, cover, ESC, raceways". Two ways to get the missing CG:
1. Ballast with the pack at the aft stop (27.0): m = 3.99 mm x 1,918 g / (300 - 31 mm) = **about 28 g** at the fin / foot end (x about 300; shoe cups are at x 298.1, T-084 t084_tipover.py:19). From today's 24.16 aft end it would be about 49 g. This adds mass to a build that already misses the mass gate (1.918 kg EST), and raises the landing stroke demand; it fails "remove before add".
2. Move the whole cage (hub, arms, motors, props, tray, pack) aft: common.py:43 CAGE_DX / T083_DX. EST only: the cage-plus-pack mass fraction was not computed here; at 0.35-0.4 of the aircraft, about 10-11 mm of cage shift would give +4 mm of CG. It also moves the prop plane aft, so it moves the NP (the NP rule in ADVICE-NP.md puts the prop normal force at the prop disk): the gain on NP - CG is reduced, and may be zero. A T-077 p4 class change (collide, bridge/strut lengths, arm and pin FEA, all hub documents). Not recommended without a measured NP.

## Q3. Do the CG-band claims or landing cases move?
Band claims (values: gen_params_a.py:73-74 cg_lo 19.0, cg_hi 25.5, cg_hard_aft 25.9 = NP 38.2 - 0.05 x 245 mm; band text claims_a0_base.py:117 and 157):
- CL-A-CG (nominal, claims_a1_flight.py:129) and CL-A-CG-HI (:132) read the nominal cad_mass.json CG (22.73): **unchanged by the trim travel** (nominal CG does not move with TRIM).
- CL-A-CG-TRIM-AFT (:134) reads TRIM (gen_params_a.py:116 pack_trim_mm, from common.py:52 via sitl/cad_mass.py:59): the aft end rises from 24.3 to 27.2 (28 mm, claim basis) and **goes FAIL against 25.9** (and the claim count of 13 would become 14). To keep it green cg_hard_aft must be re-derived at the NP the conductor adopts (D-265): NP_prop-disk 33.7 / 34.9 gives hard aft 21.5 / 22.7, which is already below today's nominal CG; so a longer travel only helps if NP is accepted at 38 mm or more. Alternatively redefine the claim as slot capability and let the measured NP at M5 / M6 set the flight limit (conductor decision; the A-P4 text, explain_a.py:179 and the report text then change).
- CL-A-CG-TRIM-FWD (:136): unchanged (forward travel 6 mm unchanged).
- Usefulness to your two limits: with NP uncertain at 33.7..51.1 the pack covers (static margin >= 12.25 mm and NP - CG <= 19.7 mm) NP from 34.1 to 43.9 today (CG 21.87..24.16); at 28 mm travel to 34.1..46.4; to 30 mm: 46.7. Covering NP 51.1 needs CG 31.4, which is the ballast / cage case above.

Landing and tip-over:
- A-P9 tip-over (t084_tipover.py:11-33; landing_a.py:181-191) is atan(pad width / h) with h = ground plane 337.5 - CG: an aft CG lowers h, so the angle goes up (>= 31.0 deg today at both ends; claims_a0_base.py:56). Re-running the arithmetic script with trim 28 or 30 is needed to update the evidence (no sim). It is favourable, not a risk.
- C5 landing (landing_a.py:22-45; run_case.py:46) takes CG x from cad_mass.json (nominal, unchanged) or from the LAND_CG_X_MM override. The stroke numbers (17.53 / 19.91 mm) do not change with the nominal. Flying landing at the aft-end CG is only a sensitivity; run it with LAND_CG_X_MM = 26.7 only if you want the aft-end case recorded. It is a simulation, so it needs your approval (no-sims-until-final rule, AM-033).
- The four forward-flight SITL cases (T074, Z5, RQ4, RQ5) only need re-running if you adopt a flight CG above the current band; these are your D-265 decision, not caused by the geometry.

## Q4. Brief for the cheapest option (pack to 28 mm aft, CG 26.7 mm, zero re-route)
Recommendation: hold it. The geometry is cheap, but it buys nothing until D-265 adopts an NP at or above about 38 mm, and it puts one more claim into
FAIL until cg_hard_aft is re-derived. If the conductor wants it now, this is builder-ready. (Do not launch without the conductor's go.)

**BRIEF AM-084-TRAY-B1 (builder, sonnet).**
Output: edited files (a) redesign/qp/A/cad/amodel/common.py lines 52 and 57; (b) regenerated redesign/qp/A/sitl/cad_mass.json; (c) redesign/qp/A/mechanism/out/AM084_data/TRAY-B1-RESULT.md with the numbers below.
Inputs: this memo; common.py; wing.py:858-891; electrical.py:592-596, 774-776.
Steps (subtract before adding; report which of removing / modifying / consolidating you used and why any mass was added):
1. common.py:52: `TRIM = 0.010` -> `TRIM = 0.028`. Keep the comment, add "AM-084-TRAY: 28 mm aft, slot end 22.5".
2. common.py:57: `TRAY_X1 = -0.0028 + T083_DX` -> `TRAY_X1 = PACK_X[1] + TRIM + 0.0027` (value 0.0182; unchanged at TRIM 0.010). No other constant is edited: the end wall (wing.py:880), rear lip (:887), centre rib / plate windows (:862-878) and the strap inner faces (electrical.py:594) all derive from TRIM and TRAY_X1. TRAY_X0 and TRIM_FWD are untouched.
3. Do not touch the FC, the bay cover, the ESC, the raceways, wing.py:1117, the power / balance lead waypoints (electrical.py:1538, 1547), PACK_X, the pad PWR-003 or the claim limits.
4. Regenerate cad_mass.json with the repo's own script (redesign/qp/A/sitl/cad_mass.py); do not hand-edit.
Pass checks (all mechanical; STOP and report on the first failure, do not try more than two fixes):
- P1: `python -I -c "import sys;sys.path.insert(0,'redesign/qp/A/cad');from amodel import common as c,electrical as e;print(c.TRAY_X1*1e3,(e.STRAP_XI[1]+e.STRAP_T)*1e3,e.STRAP_NEED*1e3)"` prints 18.2, 20.1 (outer strap face <= 22.1 = slot end 22.5 - 0.4) and a strap need <= 300.
- P2: cad_mass.json has trim_m 0.028, trim_fwd_m 0.006, and |cg_x_m - 0.022732| <= 0.0003 (nominal CG within 0.3 mm of before; expected change under 0.05 mm).
- P3: `python -I redesign/qp/A/cad/collide_a.py` PASS and `python -I redesign/qp/A/cad/a_assembly.py` PASS (the assembly CAD gates; the rear strap leg must not clash with the bay cover ramp at x 22.5).
- P4: `python -I tools/ledger_audit.py` passes.
- Not part of this brief (conductor decides first): GLB export + collide_glb_a.py, STEP files, run_all, gen_params_a.py cg limits, a_build_steps.py:330 text ("6 mm forward to 10 mm aft"), explain_a.py:179 text, t084_tipover.py re-run, SITL, C5 landing.
Stop rule: if P1 shows the strap need above 300 mm or the strap outer face past 22.1 mm, reduce TRIM to 0.025 and report; if P3 fails twice, stop and report to the conductor.

## Evidence
Files read: redesign/qp/A/cad/amodel/{common.py,wing.py,electrical.py}; redesign/qp/A/proofs/{gen_params_a.py,claims_a1_flight.py,claims_a0_base.py}; redesign/qp/A/structures/landing_a.py; redesign/qp/A/sitl/{cad_mass.json,run_case.py}; mechanism/out/T084_data/t084_tipover.py; AM084_data/ADVICE-NP.md. One short read-only Python call evaluated zu(x) from amodel.common.
Open (not verified): the slot-floor / strap bottom-run overlap (strap bottom run z 4.3..5.9 against slot floor z 5.5, wing.py:1117, electrical.py:595) is passed by the existing gate, so it is not new; the STRIX strap's real buckle overlap (the 30 mm is EST, electrical.py:775); the drag / NP effect of the pack standing over the wing.
