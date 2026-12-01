# AM-078: concept A build film audit (2026-11-30)

Reviewer, read-only on design files. Film: `redesign/showcase/concept-a/animation/a-build.mp4` (1280x720, 24 fps, 22,070 frames, 919.6 s, ffprobe), rendered 2026-11-30 15:46. Scratch evidence: `C:\Users\dillo\AppData\Local\Temp\claude\1dc032cbc6faa005\7cb35b0a-c71b-43ed-9be1-fbe0a7ff151f\scratchpad\am078\` (called `am078/` below).

## Result

**FAIL.** 2 critical, 6 major and 6 minor findings.

- The shipped video does not show what the renderer poses for about 385 s of the 920 s. Old frames from the 11-16, 11-17 and 11-24 renders are mixed in (C-1).
- The film and the guide plug the pack in at E4a. They then solder the battery tail in E6 with the pack still mated and the props on (C-2).

| Check | Score | Main reason |
|---|---|---|
| 1. Every step shown, in order, with its card | FAIL | C-1; M-1 (D2a order); M-2 (E-HRN-13 never drawn); M-3 (E4p shows nothing) |
| 2. Physics / collisions on screen | FAIL | C-1 (the motions on screen in the stale ranges are from an old plan); M-1 (D2a/D4 order was never swept) |
| 3. Student-friendliness | FAIL | M-4 (stale and contradicting labels); M-5 (cards cut off with no mark); m-1 to m-4 |
| 4. Tools and steps | FAIL | C-2; M-6 (no safety line on any card, 8 V jumper never shown); m-5, m-6 |

## Validators run

- Pose check: `blender -b --factory-startup -P render_build_a.py -- render --out am078/audit --audit --every 4` ran to the end ("AUDIT done 5518", exit 0, `am078/pose.log`). `audit_film.py am078/audit` printed "FILM-AUDIT.md written; 3 steps with visibility problems".
  - The new output is saved as `am078/FILM-AUDIT-new.md`.
  - The original `redesign/showcase/concept-a/FILM-AUDIT.md` was copied back. Its SHA-256 is unchanged: d6672c07...290b.
- `FILM-AUDIT-new.md` lines 82-84: E5, E6 and E7 FAIL with "gone ['E-HRN-13']". The other 64 steps are OK.
- Gate reports read but not re-run:
  - `redesign/qp/A/cad/out/ASSEMBLY.md` line 3: 67 steps, 129 of 129 parts, 0 blocked, wire order clean.
  - `cad/out/REPORT.md`: PASS, 0 pairs over 0.05 mm.
- Film-order sweep: I ran the `a_assembly_blender.py` sweep on the film's step order with the on-screen travels (`am078/plan_film_main.json`, `plan_film_bench.json`). Results are in `am078/sweep_film_main.json` and `sweep_film_bench.json` (exit 0).
  - Bench run: 16 steps, 0 blocked.
  - Main run: 43 steps, 1 blocked. **D4 is BLOCKED**: MEC-003-R x MEC-008-R and MEC-003-L x MEC-008-L, 0.35 mm deep, 0.5 mm before the seat. This is inside the plan's own 10 mm travel, so the order is wrong, not the longer approach the film adds.
  - Every other on-screen motion, including the film's longer approaches, passed in the film's order.
- Card text check:
  - `am078/cmp_guide.py`: all 67 card lines, tools lists and step numbers equal `BUILD-GUIDE-A.md`, and the guide order equals the film order.
  - `am078/trunc.py`: the text the card actually draws (`am078/truncation.txt`).
- Frames: 213 per-step frames in `am078/frames/`. Contact sheets in `am078/seq/`: 34-56 s, 56-88 s, 200-348 s and 414-604 s (the last one is not reviewed).

## Critical

**C-1. About 42 % of the film shows stale frames from earlier renders.**

- Cause, in `render_build_a.py` lines 2943-2951: the driver loads every `map_*.json` in the work folder (`%TEMP%\a_build_film`), sorted by name, and a later file overwrites an earlier one. The folder still holds 9 maps from 11-16, 11-17 and 11-24 next to the 4 maps of this run (`ls`, `%TEMP%/a_build_film/map_*.json`).
- By sort order, the 3-D picture comes from an old map in three ranges:
  - frames 1080-2077 (45.0-86.5 s): map_1080_2078, 11-17;
  - frames 4811-8318 (200.5-346.6 s): map_4811_9994 (11-16), map_6145_13165 (11-17) and map_8098_15403 (11-24);
  - frames 9994-14468 (416.4-602.8 s): map_9994_14469, 11-16.
- The label anchors come from the same old maps. The card overlay is current.
- The pose check does not see this, because it poses the current schedule and never reads the video. For example, at 46.7-53.3 s it shows only the wing and no labels (`am078/audit/audit_all.json`, frames 1120-1280).
- Seen in the video:
  - 46-53 s, card B0a "Cut two 552.4 mm arm tubes": the picture is the A3 plug close-up, with the label "Plug inside the spar: 9.8 x 20 mm PETG" (`am078/frames/02_B0a_m.png`, `seq/b0a_34_56.png`).
  - 54-79 s, card B0b "Machine the hub": the picture shows plugs going up the spar (labels "y +300", "y -380"). The hub never appears (`seq/s56_88.png`).
  - 79-86 s, card B0c: the wing appears with no hub and no tube. At 87 s (B0d) the picture jumps to the frame with the tube through the hub.
  - 200-346 s:
    - B0j2 carries the label "Rib: CF 14x12, cut 215.5 mm" (the rib is 25x23 now, C1 card).
    - B0k carries "Rib fairing: XPS + tape".
    - B1 carries "Lead strip 15.6 g" (now 10.0 g, C2 card).
    - A2 and A3 carry "Motor MN2212 KV780" (now SunnySky X2216 880KV, D-227).
    - Evidence: `seq/s200_348.png`.
- Effect: steps B0a-B0c, part of B0j-B1, A2-A5, B2a-B2b and stages 4-7 do not show the current plan. They may show motions that `a_assembly.py` never checked.
- Steps 1, B0d-B0i, and everything from 647 s on (D1 to E7, map_15528_22070 wins) come from this run's maps.
- The stage clips `stage-01..10.mp4` are encoded from the same list, so they very probably carry the same defect. **Not checked frame by frame.**
- Fix (renderer, not done here): delete the old `map_*.json` and `raw_*.png` before a full render, or read only the maps listed by this run's workers. Then re-encode.

**C-2. The pack is plugged in during the E6 soldering, with the props on.**

- E4a mates the XT90 to the pack (`a_assembly_plan.py` line 87; guide line 2170; card frame `63_E4a_c.png`).
- E4b says it is "done in E4a" (line 88), and E5 straps the pack down.
- E6 then solders the tail to FC BAT-IN and BAT-OUT to the ESC (line 90). Its own safety line says "Pack stays unplugged until every joint is checked" (guide line 2266).
- No step unplugs the pack between E4a and E6.
- The props have been on since B1. The E6 checkpoint says "Props OFF for every power-up" while the props are on screen (`66_E6_k.png`). This also breaks the whole-build rule "Props OFF whenever the pack is plugged in" (guide line 47).
- Result: a student soldering 12 AWG battery leads to a live 4S pack, in the aircraft, in the Electronics Lab.
- Fix: one of these:
  - E4a dry-fits the XT90 and unplugs it before E5;
  - E4a moves after E6, and the pack goes in last.
  
  Add a "remove props" step before the first power-up.

## Major

**M-1. D2a (keepers) comes before D3 and D4 (horn and pushrod) in the film and the guide.**

- Plan order: D1, D2, D3, D4, D2a, D5 (`a_assembly_plan.py` lines 70-76). Film order: D1, D0, D2, D2a, D3, D4 (`render_build_a.py` line 100; guide line 1598).
- D2a lays the keeper "over the Z-bend" (guide line 1696), but the Z-bend is made in D4. D2 itself says "The screw goes in after the pushrod and keeper (step D2a)" (line 1685).
- On screen the keeper and screw seat at 670 s over an empty arm. The pushrod then comes down through the seated keeper at 697-699 s, a path the swept check never ran (`ASSEMBLY.md` lines 55-56 sweep D4, then D2a).
- The D0 move (before E1 in the plan) is allowed by `THREAD_BEFORE`. The D2a move is not covered by anything.
- Confirmed by the film-order sweep: with the keeper already seated, the D4 pushrod path is BLOCKED by the keeper, 0.35 mm deep, 0.5 mm before the seat, on both sides (`am078/sweep_film_main.json`). The film shows a motion that fails the physics check, and a student who follows the guide order cannot fit the rod without taking the keeper off again.
- Fix: put D2a back after D4, as in the plan.

**M-2. The pack power leads E-HRN-13 are never drawn.**

- The pose check finds E-HRN-13 visible in 0 of 5518 poses (`audit_all.json`). The worker's WIRES list has no E-HRN-13 (`am078/pose.log`).
- The CAD draws it (`amodel/electrical.py` line 1542), and `out/EXPOSED-WIRING.md` line 10 lists it: 0.241 strand-m exposed.
- The E4b card asks the student to tape exactly these leads (`64_E4b_c.png` shows only the balance lead). The film therefore does not match the CAD (CLAUDE.md, CAD-fidelity and exposed-wiring constraints).

**M-3. New step E4p is not shown.**

- The camera stays on the empty tray in a 1.2 m wide shot for 12.4 s, with nothing moving.
- No pack, XT60, XT90 or lead is drawn (`61_E4p_f/m/c.png`).
- The guide says the work is done "away from the aircraft" (line 2121), but the picture is the aircraft. A student cannot see which lead is cut first or how the lap splice looks.

**M-4. Stale or contradicting part names and lengths on screen.**

- From the `SHORT` table (`render_build_a.py` lines 1980-1990) on the stage title cards:
  - Stage 9: "Flight controller Kakute F405" (now H743-Wing, D-256) and "FC screws M2x25", while the E3a card says "stock 8 or 10 mm" (`title_9.png`).
  - Stage 10: "XT60 female + tail" (now XT90, AM-071) (`title_10.png`).
  - Stage 1: "Rib saddle (PETG) FIN-005" (now CF fin-node bulkheads, guide line 129) (`title_1.png`).
  - Stage 8: "Arm screw M2x6" (now M2 x 8, guide line 1705) (`title_8.png`).
  - Stage 2: "V strut, CF 6x4.5" (B0a says 8x6) and "Bridge, CF 16x14, 108 mm" (`title_2.png`).
- The bridge cut length has four values on screen:
  - B0a card: 120 mm;
  - make-it banner: 117.5 mm (`02_B0a_f.png`);
  - fab dimension: 108 mm (`a_build_steps.py` line 162);
  - title card: 108 mm.
  
  The CAD gives BR_X1 - BR_X0 = 51.5 - (-63.0) = 114.5 mm (`amodel/wing.py` lines 84, 87-88; `common.py` lines 42-44). The guide cut list says 115 mm (line 62). A student who cuts 120 mm gets a bridge about 5.5 mm too long.
- Unnamed raw ids on the title cards: "AVN-010 AVN-010", "AVN-009-T AVN-009-T", "CGE-002-B CGE-002-B" and others.

**M-5. Card text is cut off with no mark.**

- `render_build_a.py` lines 2221-2223 keep 2 lines of instruction, 1 line of tools and 2 lines of check, with no ellipsis.
- Lost text (`am078/truncation.txt`):
  - A1 tools: "gauge (laser), knife, 48 mm tape" (the frame ends at "S5010", `01_A1_c.png`);
  - B0b: "first (T-080)." and "(about 61.5 g drawn solid)";
  - A2: "sleeve; bond it.";
  - C5 tools: "acetone".
- The stage title cards keep only 14 tools (lines 2130, 2135):
  - stage 2 drops 12, including gloves, hex key, threadlocker and "tape to mark prop direction";
  - stage 8 drops Z-bend pliers, small pliers, the 7.9 kg weight and tweezers (`am078/stt.py`).

**M-6. No safety text appears in the film.**

- The card draws only the instruction, tools and check (lines 2219-2246). None of the guide's Safety lines reach the screen:
  - the D0 instruction to set the Kakute Vx jumper to 8 V and meter it before any servo is plugged in (guide line 1657, D-262);
  - LiPo fire mat and bag (line 2129);
  - lead handling (C2);
  - ShopBot PPE (A1);
  - carbon dust (B0a, C1).
- A search of every on-screen string for "Vx", "jumper", "8 V", "mask", "fume" and "extraction" finds no hit.
- Epoxy and glass wet lay-up: A1 lists neither glass, epoxy nor gloves, although the A1 plan lays 3 plies of glass skin (plan line 22). Gloves appear only at A2.

## Minor

- **m-1. Reading time.** Cards are up for 182-277 words per minute (`am078/timeline.json`; the renderer's 22 characters per second, line 84):
  - D0: 277 wpm;
  - E4: 271 wpm;
  - C9, C5, B2c and B0k: over 250 wpm.
  
  Technical text with numbers, read while a part moves, needs more time. Raise `READ_CPS` or add a pause cue.
- **m-2. Wide shots.**
  - E6 (soldering) is a 1.19 m wide shot. The pads sit behind the pack and arm, and the three labels crowd one spot (`66_E6_m.png`).
  - E4a and E4b have the prop and arm in front of the work (`63_E4a_c.png`, `64_E4b_c.png`).
- **m-3. Stage 2 title card.** The step list runs off the right edge ("hands-on 13 h 40", `title_2.png`). Tools split inside brackets ("knee mill (bores" / "pins)").
- **m-4. SOLDER chip.** The chip covers the header line "follows qp/A/BUILD-GUIDE-A.md" (`66_E6_m.png`).
- **m-5. E4a tools.** The tools say "soldering (tail to FC after), heat-shrink", but E4a needs no soldering (it is a plug-in).
  - E3b and E6 list no solder, flux, strippers or helping hands.
  - E5 says "none".
- **m-6. E7 weigh-in gate.** The E7 checkpoint shows "Weigh-in: gate 1.47 kg" with no note. The current estimate is 1.918 kg (CLAUDE.md status), so students will see a certain fail with no context.

## Not checked

- Frames from 414 to 604 s: the contact sheet was made but not reviewed.
- Stage clips `stage-01..10.mp4`, frame by frame.
- Visible interpenetration in frames after 647 s, beyond the per-step frames viewed.
- Jig and support needs, part by part.

## Non-blocking suggestions (simpler / remove)

- The stale-map bug goes away if the driver reads only the `map_<range>.json` names its own workers wrote this run. No other change is needed.
- Drop the `SHORT` name table. Use the guide's part names from `a_build_steps.py`, so there is one source for names and lengths.
- Put the guide's Safety line on the card in place of the time stamp when a step has one. Do not add a new overlay element.

## Process

- Agent: reviewer (this run), model Opus 5.5.
- Steps: LOCAL.md read; pose run and `audit_film.py`; frame extraction; card / guide comparison; work-folder inspection.
- `plans/agent-log.jsonl` does not exist in this repo (LOCAL.md maps logs to ledger rows), so no agent-log process check was done.
- The original FILM-AUDIT.md was restored, with the hash checked.

## Fix status (main session, 2026-11-30, D-264)

| Finding | Status | Evidence |
|---|---|---|
| C-1 stale maps | Fixed: a full render deletes old `map_*.json` first (`render_build_a.py`); film re-rendered | `AM078_data/render_build.log`: only 3 maps of this run; frames at B0b, B0j2, A2 show this plan |
| C-2 pack plugged in while soldering | Fixed: E4a dry-fit, unplugged; E6 "pack UNPLUGGED"; E7 first power-up with props removed | `a_build_steps.py` E4a / E6 / E7; `a_assembly_plan.py` E4a / E4b captions |
| M-1 D2a before D4 | Fixed: film and guide order D3, D4, D2a (plan order, swept by a_assembly) | `render_build_a.py` STAGES; BUILD-GUIDE-A.md |
| M-2 E-HRN-13 not drawn | Fixed in `blender_backend.wire_material` (gauge '-' raised); also missing from the GLB: re-exported, collide_glb_a PASS 0 / 0 / 0 | `AM078_data/glb_gate.log`; pose check sees E-HRN-13 from E4b |
| M-3 E4p shows nothing | Partly: BENCH banner for the whole step, tighter frame; the pack itself is still not drawn before E4 | `a_build_steps.py` E4p chip |
| M-4 stale names, bridge length | Fixed: SHORT table, id grouping; bridge 114.5 mm on every card | `render_build_a.py` SHORT; `a_build_steps.py` B0a / B0f |
| M-5 silent truncation | Fixed: ellipsis, 2 tool lines, "+ N more" on stage cards | `render_build_a.py` clip() |
| M-6 no safety text | Fixed: SAFETY line on every card with a safety note; D0 card: Vx jumper to 8 V | `render_build_a.py` card_safety() |
| m-1 reading time | Fixed: 18 characters/s (film 19.1 min) | READ_CPS |
| m-2 wide shots | E6 closer; E4a / E4b unchanged | MARKER_FOCUS |
| m-3, m-4 title card, banner | Fixed | test frames |
| m-5 tools | Fixed: E4a, E3b, E5, E6, A1 | `a_build_steps.py` |
| m-6 E7 weigh-in | Fixed: 1.918 kg EST noted, CG 19-25.5 mm | `a_build_steps.py` E7 |

Pose check after the fixes: 0 steps with visibility problems on 6,864 poses (`AM078_data/FILM-AUDIT-AM078-after.md`).
