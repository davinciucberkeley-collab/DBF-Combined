# Flight card: concept A

Status `PROPOSED`. Nothing flown, card not signed. `EST` = estimate, `-` = unknown, `OPEN` = not decided.
**No transition flight until D8 is settled** (transition start height; the simulated entry can cross the 110 m fence). Source keys are at the bottom.

## Limits (any one "no" = no-go; anyone may call it)

| OK | Limit | Value | Source |
|---|---|---|---|
| [ ] | Weighed mass, spin-cap script running | <= 2.163 kg (predicted 1.979 kg EST) | CHAIN |
| [ ] | Script seen on ground station: "spin_cap.lua loaded" and "spin_cap V .. cap .." every 10 s. **Without it: no-fly** (static cap allows only 1.971 kg) | 1.971 kg | CHAIN, LUA |
| [ ] | CG aft of the leading edge, measured with the pack in | 26 to 30.35 mm (hard aft limit 30.75 mm) EST | TPL |
| [ ] | Wind at the field, hand anemometer: mean / gust | <= 4 m/s / <= 6.4 m/s (8 m/s: land at once) | REQ |
| [ ] | Airspeed: cruise / never exceed | 18 m/s / 24 m/s | PAR, CHAIN |
| [ ] | Stall margin speed 1.3 Vs (thin, EST; stall not yet measured) | 17.95 m/s | CHAIN |
| [ ] | Fence radius / height | 240 m / 110 m | PAR |
| [ ] | Sight distance / height above ground | <= 500 m / <= 400 ft | REQ |
| [ ] | Hover budget per flight | 141.7 s EST | CHAIN |

## Mission and time budget (EST)

| Phase | Mode | Time |
|---|---|---|
| Climb to 50 m | QHOVER / QLOITER | 25 s |
| Hold at 50 m. **Start the transition within 15 s** | QLOITER | 15 s |
| Transition: FBWA; after "Transition FW done" wait 1.0 s, then CRUISE | FBWA, CRUISE | - |
| Racetrack at 18 m/s: settle, 2 laps, go-around lap, run-in | CRUISE | about 201.6 s needed, 231.6 s available |
| Back-transition into wind, descend, land (36.7 + 20 + 5 s) | QHOVER, QLAND | 61.7 s |
| One hover go-around (only one) | QLOITER | 40 s |

**OPEN:** transition height (50 m today, D8); racetrack leg (150 m today, D8; low-battery run-out in wind can pass the fence); thrust and watts (TP-1); cruise time (D1).

Abort the transition to QHOVER if airspeed passes 20 m/s, pitch passes +-15 deg or pitch rate passes 18 deg/s (EST). Heading in hover: wing edge into wind, within 10 deg, by pilot yaw. Take off and land edge-on. Side drift at touchdown <= 0.5 m/s.

## Crew

[ ] Pilot: -  [ ] Spotter (sky and fence only): -  [ ] Ground station (script, volts, mAh): -  [ ] Safety and battery lead: -

## Before the day

[ ] Site, FRIA, flight request (7 business days), registration, TRUST, insurance: see `redesign/team/H3/COMPLIANCE.md` (all open).
[ ] `PREFLIGHT-A.md` and `BATTERY-SHEET-A.md` done.

## Failsafes (from `A.param`)

Simulated at 1.979 kg: low battery and radio loss. A height breach during the transition was also simulated: RTL, mode change refused, pitch use over the limit (up to 0.84 against 0.60). **Not simulated: radius breach, breach in hover, several failsafes at once, the 72 A current limiter** (E4-9; `../mechanism/out/T293_report.md`).

| Event | Aircraft does | Pilot does |
|---|---|---|
| Low battery: 790 mAh left or 14.4 V | Cruise: circles down to 50 m where it is, then QLAND. Hover: QLAND at once. It does not come home | Clear the landing area. No go-around |
| Critical: 420 mAh left or 14.0 V | QLAND where it is | Clear the area below |
| Radio lost (after 1 s) | Hover: QLAND. Cruise: circles, after 5 s RTL | Call "link lost"; watch; do not approach a spinning aircraft |
| Fence breach | RTL. In hover this starts a forward transition, and a mode switch is refused during recovery | Keep clear of the path; stay well inside the fence |
| Doubt in any phase | - | QHOVER |
| Out of control, people at risk | Motor kill switch stops the motors | Use it |

Modes on the switch: QSTABILIZE, FBWA, CRUISE, QHOVER, RTL, QLOITER (positions 1 to 6).

## After each landing

[ ] Disarm, unplug, then approach the props.
[ ] Look at all 4 foot pads (33 mm, not flattened or torn).
[ ] Landing harder than 1 m/s: tap and look at both fin-rib ends. A bottomed pad: retire that rib.
[ ] Z-bend keepers snug and uncracked. No damper fluid. Props and arms sound.
[ ] Log: time, mAh used, pack volts, wind, anything odd.

## Sign (one per flying day)

Date - | Wind - | Mass - | CG - | Pack ids - | Go / no-go - | Pilot - | Safety lead -

**Sources:** CHAIN = `../proofs/out/CHAIN.md`; PAR = `../A.param`; REQ = `../REQUIREMENTS-A.md`; TPL = `../TEST-PLAN-O4B.md` (flight settings, TP-19); LUA = `../sitl/lua/spin_cap.lua`. Time budget: `../params-A.json` (`hover_s`).
