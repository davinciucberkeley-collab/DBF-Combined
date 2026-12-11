# T-209: team reel, changes after the example reel (AM-237)

Example: nTop, "Designing a carrier-based drone in nTop with AI agents", LinkedIn post (public), 56.9 s, 1280 x 720. Viewed 2026-12-09 in the built-in browser as 19 still frames, one every 3 s (no sound heard, motion between frames not seen).

## What the example does well
1. One story in order: the aircraft, how it was built, how many options were explored (60,000+), the 10 kept, the same test flown by each, the winner, a three-word close, the logo.
2. One short sentence per shot, top left, in plain past-tense words ("10 were chosen for detailed analysis"). The words light up one after another.
3. The picture fills the frame on one constant background; there are no boxes, panels or captions around it.
4. One large number per shot (60,347, counting up), with a small label under it.
5. Limits are said on screen in small print ("low-fidelity sizing tool ... concept estimates, not validated"; "fictional aircraft" in the post).
6. One accent colour, used only for the chosen design; everything else is white and grey.
7. The result is a ranked row chart with the winner marked, not a table of everything.
8. A thin strip at the bottom carries the design's key figures (planform, span, area).
9. Under one minute.

## What changed in ours (redesign/site/reel/, private draft, not committed)
- Every slide now has one headline sentence, a small label over it and at most one supporting line; words light up in order; other items fade in after.
- Dark stage (AM-238, Dillon: "i like the darker theme"). The aircraft is drawn live from the exported model the Explorer uses (`redesign/site/assets/concept-a.opt.glb`, three.js 0.170 from the Explorer's pinned jsDelivr import map; `reel/reel3d.js`), so it needs no light studio background. Tool screenshots use their dark versions. The build-film clip is still on its light background and plays as a framed screen; no film re-render.
- One large number on slides 2, 7, 8, 10, 11 (51 min; 4 to 1; 137; 0 of 114; $1,982.94), counting up to the written value.
- Slide 7 is a ranked chart of the four concept scores (A 71, B 67, D2 59, T 45; redesign/review/QP-1/BOARD.md:18, :80), winner in the accent colour; the K09-L picture pair and four-date timeline are removed, K09-L's cost stays in the small print.
- Slide 10 is a ranked chart of the four thinnest margins named in CLAUDE.md (stall +0.28 %, cruise +0.88 %, cold-servo 2.9 %, gain margin 6.3 % = 2.12696 / 2); the 1.881 kg landing plot (old mass) and hub FE picture are removed. Bar lengths are the margin on a 0 to 8 % scale.
- Limits and sources moved to one small-print line at the bottom left of each slide.
- A bottom strip shows type, span 0.95 m, mass 1.979 kg est., 137 parts on every slide; the controls sit in it.
- New closing slide 13: "Designed by agents. Built by students." with the four credits.
- Play time 184 s before, 137 s now (sum of data-dur; the example is 57 s).
- Stale numbers corrected: 1.963 to 1.979 kg, $1,982.96 to $1,982.94, $365.51 to $365.53, $1,634.49 to $1,634.47, $925.76 to $925.73, stall 17.88 to 17.95 m/s; the "clips rendered at D-272" note removed (clips dated 2026-12-09).
- Slides 2 to 4 (Tristan, Vaibhav, James): the facts they confirmed are unchanged; the words are re-ordered into a headline and the layout changed. Slide 5: the three-item strip (ledger, Hangar viewer, DaVinci) is removed.

## Own visuals and animations (AM-238), all drawn from the CAD model
- Slide 1: the model's edges appear first as a line drawing, then the solid model fades in and turns slowly.
- Slide 6: the model climbs nose-up, pitches over and flies off on its wing, leaving a path line; three phase labels light in turn. It is an illustration with hand-set timing and path, labelled as such on the slide, not a simulation result.
- Slide 9: the airframe is drawn see-through and one subsystem at a time is lit in the accent colour (wiring, linkages, propulsion, avionics, battery, motor frame, landing feet; the model's own subsystem tags); chips pick one.
- Slide 13: a dim line drawing of the model turns behind the closing words.
- Slides 7, 10, 11: the chart bars grow and the large numbers count up to the written values.
- Without WebGL or network access to the three.js CDN the slides fall back to the still renders and the flight clip.

## Checks
- All 13 slides viewed at 1024 x 768 in the browser; console: no messages. `node --check reel.js` passes.
- Dark version: slides 1, 2, 3, 5, 6, 8, 9, 10, 13 viewed at 1024 x 768 after the change; slides 7 and 10 viewed at 375 x 812 (no slide overflows at that size, measured). Console: no messages.
- Not checked: reduced-motion mode, autoplay from start to end, a 1920 x 1080 projector view, the 3-D shots at phone width, the fallback without WebGL, frame rate on a slow laptop.

## Checks 2026-12-10 (AM-242)

- Smallest text: 12 px at 1024 x 768 and at 375 x 812 (was 11.2 px; the earlier readings were on a cached style sheet). At 1920 x 1080 the smallest is 15 px.
- No slide overflows at 1024 x 768, 1920 x 1080 or 375 x 812; the bottom strip does not overflow; no console errors.
- Phone width with the 3-D shots: title, see-through and flight shots viewed. The flight shot draws the aircraft small at the left edge at phone width (not fixed; the reel is meant for a projector).
- No 3-D available: simulated in the page by removing the has3d state (WebGL itself was not switched off). The still pictures of slides 1 and 9 show; the title picture covered the second headline line, fixed (the lift of the picture now applies only with 3-D). The flight clip of slide 6 was not seen playing in this state.
- Reduced motion: read in the code only (reel.js lines 12, 47, 66, 116; reel3d.js; the media rule in reel.css); the browser tool cannot switch it on.
- Full autoplay run: not done.

## Flight shot reworked 2026-12-10 (AM-247, T-212)

- Slide 6, `reel3d.js` shot "fly": the aircraft now lifts off a marked pad, climbs nose-up, pitches over while it gathers speed and flies a banked left-hand circuit over a ground grid. A chase camera follows with a little lag; the four propellers turn about their motor shafts (shaft axis = motor to prop-hub line in the model; UR and LL turn opposite to UL and LR, as in the CAD names) with a faint disc of the 9 in prop diameter; a ground shadow and a short trail show height and path. Loop 14 s.
- It is an illustration: path, speeds, bank angle (0.62 rad) and timing are hand-set, not taken from a simulation. The slide's small print says so (unchanged).
- Viewed in the browser pane (676 x 876): lift-off, pitch-over and cruise frames; slides 1 and 9 still draw correctly after it; no console errors from the final version. Not viewed at 1920 x 1080 or phone width; reduced motion (still frame, no spin) read in the code only.

## Still picture flash on load fixed 2026-12-10 (AM-248, T-212)

- Cause: the still fallback pictures were hidden only once the model had loaded, so slide 1 showed the light render for about a second on each reload.
- Fix: a small script in the page head marks the page while the 3-D shots load (when the browser has WebGL); the still pictures stay hidden in that state. They show if the 3-D load fails, or after 9 s without it.
- Check: the page loaded in a frame and sampled every 60 ms: the slide 1 picture was hidden from the first sample (73 ms) until the 3-D shot took over (1.17 s). The failure path (pictures returning) was not exercised.

## First-slide animation smoothed 2026-12-10 (AM-249, T-212)

- Causes found in the code of shot "hero": (1) the solid model faded in as see-through parts, so parts showed through each other and their draw order changed as the model turned, and depth writing switched on at 98 % opacity, a visible step; (2) faint edge lines stayed on over the solid surfaces; (3) the turn was two formulas joined at 4 s with a change of speed at the join.
- Fix: depth is drawn first and colour second while this shot runs, so the solid model fades in as one body; the edge lines fade out fully; the turn is one continuous formula (settles, then sways).
- Check: frames viewed through the fade and at rest; no console errors from the final version. Smoothness in motion was not measured (the browser tool gives still frames only).

## First slide: outlines kept, jump at the hand-over removed 2026-12-10 (AM-251, AM-252, T-212)

- Cause: in `paint` a face starts writing depth when its opacity passes 98 %. On the first slide the depth-first pass already supplies depth (pushed slightly back). When the faces then wrote their own, nearer depth, the outlines lying on them failed the depth test and dropped out in one frame: the model went from outlined to not outlined.
- Fix: in shot "hero" the faces never write depth (the depth-first pass is the only source), and the outlines stay on at 60 %, turning from light lines to dark outlines as the solid fills in.
- Check: still frames at about 2 s and at rest (about 6 s); outlines present at rest; no console errors. The frames around the former switch (about 3.6 s) were not captured, and motion was not measured.

## Tooling slide pictures and flight-shot glitch 2026-12-10 (AM-254, AM-255, T-212)

- Slide 5 (tooling): the three screenshots filled their frames with `object-fit: cover`, which cut off their right and lower parts. Now each picture is shown whole at its own proportions, aligned to the bottom left of its column (reel.css `.shots .frame`, `.shots img`). Measured at 1024 x 768: 890 x 645 shown at 296 x 215, 700 x 470 at 296 x 199, 960 x 500 at 296 x 155 (same proportions, nothing cropped).
- Slide 6 (flight), three likely causes of the mid-flight glitch found in the code and removed; which one Dillon saw is not known:
  1. the ground, grid, pad ring and shadow lay 2 to 4 mm apart and could flicker against each other far from the camera: now drawn in a fixed order without depth;
  2. the see-through blades and prop discs were depth-sorted with the airframe parts, so their draw order could flip in the turn: now always drawn after the airframe;
  3. the chase camera followed by a fixed fraction per frame, so an uneven frame jerked it: now it follows by elapsed time.
- Check: slides 5 and 6 viewed as still frames at 1024 x 768 (40 frames/s measured in the pane); no console errors. Motion was not measured; the glitch itself was not reproduced before the change.

## Build slide: short cuts in place of the long stage clips 2026-12-10 (AM-256, AM-257, T-212)

- Measured with ffmpeg `freezedetect` (n=0.002, d=0.6 s): the ten stage clips of the build film stand still for 22.4 of 24.9 s (stage 1), 244.0 of 313.5 s (stage 2), 69.4 of 102.1, 32.8 of 42.2, 43.8 of 64.2, 40.5 of 61.9, 21.8 of 37.7, 66.5 of 99.7, 109.2 of 153.8 and 89.0 of 120.0 s.
- New files `redesign/site/reel/clips/stage-02.mp4` to `stage-10.mp4` (960 px wide, 5.7 to 10.5 s each, 3.6 MB together at this cut; 3.2 MB and 4.9 to 9.2 s after the AM-258 recut): up to three stretches where parts move, each at most 3 s plus a short hold, leaving out the title card (first 11 s) and the checkpoint card (last 7 s). Source times per clip: `redesign/site/reel/clips/cuts.json`. The cuts between stretches are hard cuts.
- Stage 1 has under 2 s of movement outside its title and checkpoint cards, so the reel shows its still picture.
- The slide opens on stage 2 and, when a cut ends, plays the next stage (after stage 10 back to stage 2). The build film and the Explorer build page are unchanged.
- Check in the browser on slide 8: stage 2 played to 8.8 s, then stages 3, 4 and 5 followed by themselves; no console errors. The cuts were viewed as contact sheets (one frame per second), not watched at speed; stages 2 and 4 were not viewed after the last recut.

## Build cuts start after the callout text 2026-12-10 (AM-258, T-212)

- Cause: each stretch started 0.1 s before the movement, so the previous step's card and callout labels showed for two or three frames.
- Fix: every stretch now starts 0.3 s after the movement begins (`redesign/site/reel/clips/cuts.json` holds the new source times); clips are 4.9 to 9.2 s.
- Check: the first frame of all 25 stretches viewed on one sheet: none shows the previous step's "secured" bar with its labels. One (stage 6, step C3) opens with a label of its own step. Two open on a checkpoint card (stage 5 and stage 10). Not watched at speed.

## Reel prepared for the hangar 2026-12-10 (AM-262, T-213)

- The hangar's Pages workflow publishes its `viewer/` folder, so the reel is placed at `viewer/reel/` (it would be served at `/dbf-hangar/reel/` once merged). Local branch `std/team-reel` from hangar main d6fd23a, one commit, not pushed.
- Copied: the reel's page, style sheet and two scripts, `img/`, `clips/`, the K09-L frame, and into `assets/` the model (2.6 MB, stored through the hangar's LFS rule for .glb), two renders, the fallback flight clip and its poster. Relative paths rewritten to the local copies; the whole-film link points at the DBF-Combined Pages site (checked: HTTP 200). "Draft" removed from the title and the strip.
- Check: served from the hangar copy on port 8770: every picture, poster and clip address answers, no failed request, 3-D first slide drawn. Slides 2 to 13 were not stepped through on this copy; the hangar's test suite was not run on this branch.

## Review fixes 2026-12-11 (AM-268, docs/audits/2026-12-11-T211-T214-review.md)

- The "stands still" seconds above are the summed freeze durations that ffmpeg reported. They are 0.7 to 1.0 s lower than clip length minus `moving_s` in cuts.json because stretches shorter than 0.4 s between freezes count as neither.
- Bug found by the reviewer and fixed: with stage 1 chosen, leaving slide 8 and coming back played stage 2 under the stage 1 caption (the video's data-src was fixed at stage 2). Now data-src follows the chosen stage and a video without a source is not started. My first edit put a comment in the middle of a line and cut off the caption update; the browser check showed the caption stuck on "Stage 2" and I moved the comment.
- Browser check on slide 8 after the fix: stage 2 plays; chip 1 shows "Stage 1", no source, paused, and stays so after leaving and re-entering; chip 5 shows "Stage 5", keeps playing stage 5 after re-entry, then stage 7 was playing 9 s later (stage 6 in between not observed); no console errors.
- Unused code removed (loop times in the stage list, `seekStart`, an unread trail counter); a half-written comment completed.
- Not fixed: no error handler on the build video; fallback flight clip not started if the 3-D load fails while slide 6 is showing; one tool screenshot shows older Explorer numbers.

## Fallbacks and screenshot 2026-12-11 (AM-271, T-212)

- Slide 5 Explorer screenshot retaken with `redesign/qp/A/mechanism/out/T212_data/shoot_explorer.py` (same page, 1440 x 900 viewport, dark theme and crop as the 9 Dec script): it now shows "predicted 1979 g of 2163 g". "Claims 88" and "Flight parts 139" are what the Explorer shows today: its own counts (claims linked to parts, parts in its model), not the proof chain's 114 claims or the build's 137 placed parts. The review's note that these were stale was wrong on those two.
- A build cut that fails to load is skipped (next stage plays); after three failures in a row it stops. If the 3-D model fails or has not arrived after 9 s, the page sends an event and the slide on screen starts its fallback clip.
- Check (`T212_data/fallback_check.py`, headless Edge, outputs beside it): A, model request never answered, reader on slide 6: clip hidden and stopped at 5 s, visible and playing at 12.5 s. B, stage-03.mp4 aborted: stage 2, then 3 (fails), then 4, 5, 6. Both pass on the source copy and on the hangar copy.
- Seen while retaking the picture and corrected in `redesign/site/app.html` (index.html follows): the aircraft page intro said "0.90 m wing" and the build page intro "0.90 m wing ... now 1.949 kg predicted"; now 0.95 m (D-278) and 1.979 kg (D-286). The screenshot crop starts below that line, so the picture is unaffected.

## Flight slide fade 2026-12-11 (AM-284, T-217)

- Dillon: at first the aircraft on slide 6 shows without its covers for a moment. Cause: at the start and end of the 14 s flight loop the whole aircraft fades (0.42 s in, 0.7 s out) and every part was drawn see-through with no depth, so the wiring and boards showed through the bay cover.
- Fix in `reel3d.js`: while the fade is below 1, the airframe's depth is drawn first (ground, trail, propellers and their discs hidden for that pass), then the colour, as the first slide already does. Outside the fade nothing changes.
- Check: `redesign/qp/A/mechanism/out/T217_data/` (fly_fade_check.py, old_wrap_*.png from the public page before the fix, new_wrap_*.png from the fixed copy, sheet.png). Before: wiring, spar and boards visible through the cover. After: cover visible, no internals. No page errors on the source copy or the hangar copy. Not caught: the first 0.4 s after entering the slide (same fade code). Left as is: during the fade the wing looks slightly brighter than the fins.
