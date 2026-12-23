# Scaled quad tailsitter VTOL (concept A) — student project

## Master program (mandatory, 2026-11-18)
- Canonical spec: `docs/MASTER_PROJECT_SPEC.md` (verbatim; never edit, summarise or delete it). Later user
  instructions go verbatim, append-only, into `docs/spec-amendments.md`.
- State lives on disk, not in the conversation: `docs/requirements.md` (R-ids), `docs/task-ledger.md` (T-ids,
  never delete rows), `docs/execution-plan.md` (phases, model routing, task protocol), `docs/session-state.md`
  (checkpoint + recovery procedure), `docs/engineering-decisions.md`, `docs/verification-report.md`.
- After compaction, restart or handoff: follow `docs/session-state.md` "Recovery procedure" before any work;
  a compaction summary is not authoritative. Read the full spec at milestones, after compaction and before
  final verification. `python -I tools/ledger_audit.py` must pass.
- Only VERIFIED COMPLETE counts, with independently checked evidence. Before stopping, reconcile the ledger
  and name every unfinished requirement.
- **All work in this repo follows the team Agent Standard v0.2 (AM-040, mandatory):** read
  `docs/reference/agent-standard/agents-v0.2.md` and `LOCAL.md` (repo mapping) before any multi-agent work. Use only
  the roles in `.claude/agents/`: builder, scout, tactician, auditor, reviewer (a fresh one per batch), advisor.
  Cheapest tier first, one tier up after two failures; subtract before adding; scout before picking an approach.
  Superpowers skills run inside those roles (AM-052; mapping in `LOCAL.md`): log the skill used per phase (R-GEN-01).

## Communication (AM-001)
- Work quietly: no narration of routine actions, no restating the plan or ledger, no long progress summaries,
  no repeating what files or earlier messages already say. Decide within permissions instead of asking.
- Message only for: a direct question (answer fully, no length cap), a milestone (1–3 sentences), a critical
  engineering issue, a decision or authorization only the user can give, a real blocker, a significant
  failure, or project end. Never pause execution just to report.
- Subagents return one line: Task ID | Outcome | Verification | Evidence path | Blocker; details go in files.
- Brevity never reduces the work: tests, docs, warnings and error reports stay complete.
- Standing rules: AM-028 (no 'continue?' prompts), AM-030 (no new test equipment) — see docs/spec-amendments.md.

**2026-11-19 (AM-008): the aircraft must be designed by Claude and built by the students; no commercial kit airframe
(the ZOHD Altus lifeboat is withdrawn; D-218 reversed).** Concept A failed its mass gate (T-067/T-070) and
its O4 resize (D-217). Re-sit (AM-009, D-219): concept A continues as **O4b** (9x4.5 props, Kakute
H743-Wing FC with a voltage-scheduled motor spin cap Lua (D-277; static fallback Q_M_SPIN_MAX 0.94), 4S 2,800 mAh pack, glass wing skin, mass recovery; wing span 0.95 m with fixed trailing-edge strips (D-278 / D-279, AM-119; drawn wing area 0.2262 m2), predicted 1.978 kg EST (1.9782 since D-289, simulated at 1.9788; build overrun 3.2 % of predicted mass, D-286 / AM-230, was 3.2 % of the retired 1.47 kg gate, which gave 1.963 kg; flying limit 2.163 kg with the script, CL-A-WINDOW-MASS; mass is not a gate, AM-103 / D-273) with SunnySky X2216
880KV motors (D-227), arms 10x8, solid-printed motor cups (D-275), FC on four silicone 30A pads bonded with RTV and trimmed to a 29.3-32.5 Hz bench band plus a fixed 120 Hz gyro notch and roll D filter 20 Hz (D-274, T-133, T-135), 2-ply glass elevons (D-271), DuBro 2-56 pushrods (D-269);
33 mm foot pads with 22 mm usable stroke (D-277, EST until TP-3);
proof chain: 113 claims, 0 fail at predicted mass (run_all 2026-12-22 after D-289, the pre-order audit fixes, T-296; every simulation below is older than D-289: the corrected motor tilt and lower pitch inertia are not simulated, and the lowest pitch gain margin could be about 1.96-1.98 vs 2.0 EST, `docs/audits/2026-12-22-WP5-simulation-plan.md`; flight, hover, roll, landing, lateral and gain-margin runs re-run at 1.9788 kg 2026-12-09, all pass (AM-232, T-207, `redesign/qp/A/mechanism/out/D286_sims/REPORT.md`, review `docs/audits/2026-12-10-T207-T210-review.md`); FE / vibration sweep not re-run; refined gain-margin scan re-run 2026-12-09, 2.119 vs 2.0 on the four worst roll cases (AM-240, T-210, same review));
stall 1.3 Vs 17.95 vs 18 m/s (thin, +0.28 %; fails from mass +1 %; 18.22 at mass +3 %) is not robust (for the stall claim Dillon chose to measure CLmax first: D-281, AM-122; TEST-PLAN-O4B TP-11: needs 0.746 nominal, 0.768 at mass +3 %, D-286; was one line at 0.81), and cruise time is 231.8 s against 201.6 s (+15.0 %) after D-289; with mass +3 % and thrust -3 % together it is 207.5 s (+2.9 %, under the 5 % thin line), and that case fails if the hold at 50 m runs about 4 s over the 15 s limit (5.9 s margin at 1.41 s per hover second); the 15 s hold is an EST flight-procedure limit, not flown; the nominal case fails from growth factor +6.2 %, prop derate -9.2 % (sweep re-run 2026-12-21, `docs/audits/2026-12-21-sensitivity.md`; was "fails from mass +1 %, growth factor +0.4 %, prop derate -0.6 %" at 203.4 s); the span stays 0.95 m (1.00 m comparison in `redesign/qp/A/mechanism/out/T143_report.md`, not taken); before D-278 the analyses assumed 0.22 m2 while the drawn 0.90 m wing was 0.2034 m2;
neutral point 45.9 mm EST (D-280, re-based on the drawn planform; was 47), hard aft CG limit 30.75 mm, flying CG 27.51 mm (D-289); weigh the motors and X-mounts on arrival (D-276, TEST-PLAN-O4B W-1, T-137);
sims current: `redesign/qp/A/mechanism/out/D286_sims/` at 1.9788 kg (flight with the notch filters and the D-282 roll gains: pitch use 0.50 of 0.60, elevon peak 18.8 vs 20 deg, hover wind lean 28.5 deg, roll 61.8 deg/s and 1.47 s; landing 20.52 vs 22 mm, fin-rib factor 1.028 vs 1.0 thin; Cn_beta 0.1765 since D-289, was 0.18762; side by side with the earlier rounds `D282_sims/`, `D280_sims/`, `D279_sims/` (1.9625 kg: landing 20.35 mm, rib margin +0.025)), review `docs/audits/2026-12-06-T143-T145-review.md`; the SITL runner loads INS_HNTCH_* with NOTCH1=1 and the Lua bad-reading branch was entered and the schedule resumed after recovery (D281_sims; the poll cannot tell a hold from a schedule value of 1.0; a wrong reading inside the plausible band is not detected); roll rate gains x 0.95 (D-282, D282_sims: roll 61.6 deg/s, 1.47 s against 1.7 s; hover, transition and pitch runs re-run with them); hinge damper fluid 40,000 cSt, Flash Point FPR040000 (D-283);
FC vibration worst 25.11 vs 30 m/s2 over the bench band (sweep not re-run at 1.9788 kg), gain margin 2.13 (300-point grid value, the same at 1.9788 kg, D286_sims/gm_d286.json; the grid step is 1.55 %, larger than the +0.83 % mass effect, so the grid cannot show the change; refined 2.119 on the four worst roll tasks at 1.9788 kg, D286_sims/t152_rollgain_d286_stdout.txt; was 2.10 at 1.9625 kg, T151D_data/t152_rollgain_stdout.txt; at the old roll gains the refined value is 2.014 at 1.9788 kg) vs 2.0 (D-282: roll rate gains x 0.95; at the old gains the re-run at 1.9625 kg gave 1.99988, a fail by 0.0001; `redesign/qp/A/mechanism/out/T151D_report.md`, `T156_report.md`) (re-run on the 0.95 m wing at 1.9625 kg, T-145D / T-151D, review `docs/audits/2026-12-06-T145D-review.md`; thin and not robust: pad stiffness and damping are EST, gated by bench test TP-10b 7b); fly only with the pack at the 29 mm aft stop (forward flying limit about 26 mm EST);
cruise 231.8 s vs 201.6 s (CL-A-CRUISE-AVAIL, +15.0 %, proofs/out/CHAIN.md, run_all 2026-12-22, with the drag input the audit calls too low, decision D1: about 180 s with the audit's middle drag figure; hover budget 141.7 s after D-288 / AM-404: the hold at 50 m before the transition 35 s -> 15 s, a flight-procedure limit, EST until flown, a derived budget not a requirement, was 161.7 s; was 203.4 s before D-288 and 207.7 s before D-286), cold-servo torque factor 1.544 vs 1.5 with the 40,000 cSt fluid (thin, +2.9 %; sensitivity `docs/audits/2026-12-21-sensitivity.md` at 1.9788 kg and 141.7 s hover: 11 claims under 5 % margin, 0 failing), schedule slack +2 d without and -11 d with the 48 h (EST) of coupon tests (D16 of the audit, open); 3-D gates re-run on the final files 2026-12-22 / 23, all pass (T-308): CAD 137 parts, 3 elevon poses, 0 overlaps over 0.05 mm, 0 loose wire ends; build order 77 steps, 0 blocked; exported model largest contact 0.034 mm;
BOM $1,991.90 of $2,000 (margin $8.10; 57 lines, 17 unverified, all allowances; re-priced 2026-12-22, T-306, D-289; one aircraft leaves $355.07 reserve, 2,000 - spend 1,644.93, `bom_a.py`; missing lines found by the audit are not in it, decision D3), two airframes do not fit:
`redesign/qp/A/MANUFACTURING-STRATEGY.md`); Order 1 $937.70 ON HOLD by Dillon (AM-140, 2026-12-08; T-093; `ORDER-1.csv` 2026-12-22); no fabrication before Jacobs reopens (AM-037),
go/no-go Fri 2027-01-29 (D-248). Current audit: `docs/audits/2026-12-22-preorder-audit.md` (not ready to order; decisions D1-D16 open), fixes `docs/audits/2026-12-22-audit-fixes.md` (T-296). Active program: AM-111 (R-DEC rows, T-117+).

**History (superseded by the O4b status above): configuration changed 2026-11-14 (D-182, J6 board, `redesign/review/QP-1/BOARD.md`):**
K09-L could not be built new within the $2,000 limit (cheapest workable build
about $2,577, `redesign/review/CLOSURE-ROUND-2026-11-14/DESIGN-TO-COST.md`).
After sizing four concepts to the same depth (`redesign/review/QP-1/`), the board
chose **concept A, a scaled-down quad tailsitter**: about 1.23 kg, 0.90 m wing,
T-Motor MN2212 KV780 on 4S, 4S 2000 mAh packs, one-piece in the car box,
about $1,499 (margin about +$501, estimate). Fallback: B, the small quadplane,
after re-pricing; lifeboat withdrawn (AM-008). D-181 (quadplane, provisional) is reversed.

Previous design K09-L (quad tailsitter flying wing, mass gate 2.6 kg, kept as record): see `redesign/CONFIGURATION.md`.

## Hard constraints
- $2,000 total physical budget (hardware, spares, batteries, test gear,
  shipping, tax). The Jacobs Hall Makers Pass is paid outside this budget.
- Built and flight-tested by the end of April 2027.
- Portable: a team of 4 moves it routinely; hard cap under 25 kg (55 lb).
  It need not travel in one piece (user, 2026-11-14), but the packed aircraft
  must fit in one standard car trunk, two at most. (K09-L travelled in one
  piece in a ~1.25 × 0.55 × 0.45 m box.)
- Passes a 3-D physics simulation: every build step and the assembled
  aircraft (`redesign/showcase/animation/assembly_check.py`, collision
  `redesign/collision/collide.py --glb`) with no part interpenetration, no
  open wire ends and no exemptions; flight cases in the 3-D sims (C5 landing,
  SITL) pass against their limits. Concept A runs these as `redesign/qp/A/cad/a_assembly.py`,
  `collide_a.py` (CAD) and `collide_glb_a.py` (exported GLB); its wire-entry test is the D-247
  pad / termination-proximity rule (team decision, the user may veto).
- The CAD looks exactly like the physical aircraft (user, 2026-11-15): every
  part modelled to its real shape and dimensions from the vendor drawing or
  data sheet (props with real blades, motors, servos, connectors, boards,
  fasteners), no stand-in disks or boxes. Where a dimension is unknown, say so
  and mark the part, never invent it.
- Limit exposed wiring (user, 2026-11-15): route wires inside the arm tubes,
  wing-core channels, fairings or covers. Any wire left exposed outside the
  skin (e.g. the last few mm at a motor or connector) is listed with its
  length and the reason it cannot be enclosed, and kept to the minimum. The
  current per-wire table (0.612 strand-m exposed, D-289 CAD) is generated by
  `redesign/qp/A/cad/exposed_wire_table.py` into `redesign/qp/A/cad/out/EXPOSED-WIRING.md`.

Within these constraints the engineering agents (`redesign/TEAM.md`) make the
design decisions, including mass, mission and performance trade-offs; log
each one with its reasoning in `redesign/params/CHANGE-LOG.md`.

## Where things are
- README.md is the front door: directory map, status, how to view the pages.
- The 3-D gates (`collide.py`, `assembly_check.py`) are interference checks (static, plus straight-line swept insertion); mechanism physics is in docs/analysis-records.md (AR-001 kinematics, AR-002 rigid-body dynamics, AR-003 swept interference).
- archive/c0/DECISIONS.md lists the open design-parameter conflicts (C0 era). Do not pick a side
  silently; `archive/c0/analysis/` + `archive/c0/cad/` are the 11-02 resize, while
  `archive/c0/inventory/`, `archive/c0/fusion/`, `archive/c0/concepts/variants/` are still on v0.3.1.
  Old path to new path: docs/archive-path-map.md (T-104 layout cleanup).
- PROVENANCE.md says which source repo and commit each area came from.
- redesign/README.md is the concept A entry page; the K09-L entry page is redesign/README-K09L.md.

## Working rules
- Scope is the real, physical aircraft. Ignore any browser flight-sim code.
- Every number cites its source: a repo file, a shown formula, or a URL with
  the date checked. Look up prices and specs; don't recall them.
- Label estimates as estimates. Unknowns are "—", never invented.
- Reports follow docs/reference/REVIEW-STYLE.md.
- Never commit secrets (API keys, tokens, passwords), including the team's
  Claude API key: keep it in an environment variable or a git-ignored `.env`.

## Team (commit attribution)
The repo lives at davinciucberkeley-collab/DBF-Combined (consolidated 2026-11-08 from
DBF-VTOL, DillonVTOL, TiltWing and OpenCAEModel; see PROVENANCE.md). Claude sessions push from a
shared account, so ask who is working (or use the name they give) and credit them
with `git commit --author "<Name> <email>"`. Use `Co-Authored-By: <Name> <email>`
trailers for work done together. Use these GitHub no-reply emails, never personal
addresses.

| Name | GitHub | Commit email |
|---|---|---|
| Tristan Hottier | TristanHottier | 185231225+TristanHottier@users.noreply.github.com |
| Dillon Alcouffe | Dalcouffe1 | 130024709+Dalcouffe1@users.noreply.github.com |
| James Guymon | JamesRop | 55683057+JamesRop@users.noreply.github.com |
| Vaibhav Bagrodia | vaibhav1301-arch | 336305533+vaibhav1301-arch@users.noreply.github.com |

## Key files
- docs/VTOL-REVIEW-PROMPT.md — the design-review task.
- docs/reference/REVIEW-STYLE.md — house style for reviews.
- docs/reference/lift-cruise-reference.png — BETA Alia and 8-lift reference
  configurations.
