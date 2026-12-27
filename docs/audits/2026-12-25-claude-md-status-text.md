# Proposed status paragraph for CLAUDE.md (T-330, 2026-12-25)

Not applied. It would replace the text of CLAUDE.md from "**2026-11-19 (AM-008)" up to "**History (superseded". That file belongs to Dillon, so the change waits for a yes. Facts only, no rule is changed.

One number further down in CLAUDE.md is old too: the exposed wire is 0.520 strand-m now, not 0.612 (`redesign/qp/A/cad/out/EXPOSED-WIRING.md`).

---

**2026-11-19 (AM-008): the aircraft must be designed by Claude and built by the students; no commercial kit airframe
(the ZOHD Altus lifeboat is withdrawn; D-218 reversed).** Concept A continues as **O4b** (AM-009, D-219): 9x4.5 props,
SunnySky X2216 880KV motors (D-227), Kakute H743-Wing FC, 4S 2,800 mAh pack, glass wing skin, span 0.95 m with fixed
trailing-edge strips (wing area 0.2262 m2), arms 10x8, solid-printed motor cups (D-275), FC on four RTV-bonded silicone pads
(D-274), 2-ply glass elevons (D-271). All numbers below are EST until measured. Full table with every limit, miss and thin
margin: `docs/audits/2026-12-24-decision-fixes.md` (T-330, D-290 to D-312, answers of Dillon in AM-458).
- **Mass and balance:** predicted 1.981 kg (D-292); flying CG 27.06 mm, allowed in flight 24.0 to 30.35 mm (D-293), hard aft
  limit 30.75 mm, neutral point 45.9 mm (D-280). Heaviest aircraft that meets the flight limits in the simulator: 2.02 kg on a
  fresh pack, 39 g over the prediction (D-297). The old 2.163 kg was a calculation and does not hold. Over
  1.99 kg and before the stall test TP-11 has passed the transition is flown in still air only (D-300); 1.3 Vs is 17.96 against the cruise speed of 18.5 m/s.
- **Three scripts must run, else no flight** (`sitl/lua/`): `spin_cap.lua` (D-277), `landing.lua` (D-294, D-301, D-309: landing in wind,
  way home as a hover, wrong airspeed sensor, hover after a lost GPS) and `entry.lua` (D-307, D-310, D-312: the change to forward flight, and the landing on mode position 2).
- **Flight limits of the card:** wind read by hand at 2 m over 60 s: 2.0 m/s for a flight with a transition, 1.0 m/s for the first level flight (D-308), 2.5 m/s for hover only
  (D-300; the wind grows with height, x 1.77 at 50 m EST); cruise 18.5 m/s, bank 25 deg, laps at 45 m, 75 m legs, fence 215 m, a circle
  of 350 m kept clear; THR_MAX 70 on the first level flight, then the throttle reading + 4, 75 at most; entry thrust 1.30 to 1.44 x weight flown, set at 1.37 by the script `entry.lua` from the hover throttle it measures (D-307), 3 deg pitch trim, wind within 20 deg of the
  heading, first turn into the wind (D-295 to D-301). Not cured: GPS and radio lost together; a hand landing without GPS can fall over.
- **Simulator, round FN7b on the settled files:** 809 flights, 786 count, 734 keep every line, 52 miss one, each named in the report. Pitch use 0.573 of 0.60, a motor at 0.85 or more for 0.65 s at worst against a limit of 0.5 (named misses),
  hard landing stroke 21.45 of 22 mm, gain margin 2.16 (yaw, the lowest) against 2.0, FC vibration 25.36 of 30 m/s2.
- **Cruise:** 170.8 s available at the audited drag, 139.1 s with high drag and mass +3 %, 132.3 s needed (D-290).
- **Proof chain:** 134 claims, 4 failing (`proofs/out/CHAIN.md`). 3-D gates: all three pass on the final CAD (25 December 2026): 0 overlaps over 0.05 mm, 78 build steps, 0 blocked, 0 loose wire ends.
- **Money:** parts list $1,999.54 of $2,000 (margin $0.46), nothing borrowed (AM-458). First order (bench set) $699.76,
  main order $995.50 after the motor test TP-1 (D-291). **Nothing is bought; the orders wait for Dillon** (AM-140); no fabrication
  before Jacobs reopens (AM-037). The flight plan needs 5 booked mornings a week = 51 to 61 team hours (EST; 40 is a minimum, AM-467); with 4 it ends 11 days late with one crash, open (T-439, SCHEDULE-A.md); go / no-go Fri 2027-01-29 (D-248).

