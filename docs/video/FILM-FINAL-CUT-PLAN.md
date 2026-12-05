# Film final-cut plan (T-128, 2026-12-04). Plan only, nothing built or rendered

## 1. Inventory (ffprobe, 2026-12-04)

| Asset | Path | Duration / size / resolution |
|---|---|---|
| Full build film | `redesign/showcase/concept-a/animation/a-build.mp4` (copy `redesign/site/assets/animation/build/a-build.mp4`) | 976.8 s (16:17), 26.5 MB, 1280x720, 24 fps; 77 steps, 10 stages; rendered 2026-12-03 09:27 (D-272) |
| Stage clips | `.../animation/stage-01..10.mp4` (site copies `a-stage-NN.mp4`) | 24.9 / 308.8 / 100.1 / 42.1 / 63.0 / 61.8 / 37.0 / 99.7 / 114.5 / 118.9 s; 1.2 to 10.7 MB each, 1280x720 |
| How it flies | `.../animation/a-how-it-flies.mp4` | 20 s, 4.8 MB, 1280x720, 30 fps; authored keyframes, 2026-11-30, not a simulation replay |
| Posters | `a-build-poster.webp`, `a-poster.webp`, `stage-NN.webp` | stills |
| Older short film (D-252, 1.881 kg) | `redesign/showcase/concept-a/film/film-main-1080p60.mp4`, `film-highlight-1080p60.mp4` | 119.9 s, 28 MB and 24.2 s, 5.8 MB, 1920x1080, 60 fps. Scenes: wing, hub, control surface, kinematics, SITL playback T097_Z5, FEA, closing card; captions say "SIMULATED" |
| Elevon linkage clips | `.../film/clips/clip-elevon-linkage-3.1...mp4`, `3.2...mp4` | 11.8 s (2.3 MB) and 6.0 s (1.2 MB), 1080p60; design state not checked |
| Renders | `redesign/showcase/concept-a/renders/` (15 webp: hero-iso, hover-pose, exploded, cutaway-xray, detail-hub / -linkage / -harness / -avionics / -propulsion / -wing / -fin / -foot, front / side / top); `redesign/site/assets/renders/` (31 files, 9.1 MB, includes older non-"a-" PNGs from K09-L) | |
| GA sheet and views | `redesign/showcase/concept-a/drawing/` (a-sheet.svg, a-iso / front / side / top webp) | |
| Site assets | `redesign/site/assets/`: fea 9 files (1.7 MB), sims 8 (0.8 MB), sims3d 42 (5.7 MB: 28 flight, 10 landing, linkage.json, manifest.json: stored-run replays played by `replay.js`), drawings 64 (6.8 MB), drawing 11, plots 17, renders 31, GLB 12.5 MB + 2.6 MB | |
| K09-L films (previous design) | `redesign/showcase/animation/k09l-how-it-flies.mp4` (20 s, 1280x720), `k09l-how-it-flies.gif`, `.../animation/build/k09l-build.mp4` (129.2 s, 27 MB, 1280x720), `build/stage-02..11.mp4` (4.8 to 25 s each), `poster.png` | for the evolution story |
| Concepts | `redesign/site/data/concepts.js` (43 concepts, 67 options in the morph chart), sketches drawn by `redesign/site/make_morph_sketches.py` (SVG symbols inside app.html, one per option code, not separate files); captures `redesign/showcase/pages/morph-chart.png`, `concepts-table.png`, `shortlist.png`, `trade-matrix.png`, `decision-hero.png` | |
| Concept choice | `redesign/review/QP-1/` (BOARD.md, COST.md, SIZING-A / -T / .md, REQUIREMENTS.md): text and tables, no visuals | |

## 2. Gap list against the required content

| Required content | What exists | Gap |
|---|---|---|
| Overall configuration | a-how-it-flies 0-6 s, hero-iso, GA sheet | Covered by stills and a short clip. No spec / mass / dimension reveal in the film (PIPELINE-AUDIT, 2026-11-18; not re-checked) |
| Major design iterations | K09-L films, morph-chart and QP-1 text | **Missing as film.** Nothing shows K09-L -> A -> O4b. O4 resize (D-217), O4b (D-219) and later changes have no visuals |
| Evolution toward the current design | text in CLAUDE.md, CHANGE-LOG, BOARD.md | **Missing.** Needs a before / after sequence with the numbers (mass gate, cost, margin) |
| Individual components | `exploded.webp`; film shows each part as it is fitted | Covered in the build film; no component catalogue shot. Small: an exploded-view still with labels |
| Step-by-step assembly | a-build.mp4 and 10 stage clips | Covered. Too long for the demo (16 min): needs a 2-3 min condensed cut (can be cut from existing footage) |
| Mechanical connections and interfaces | B0c / B0d (arm into hub), A3 / A4 (spar plugs), SECURED banners per step (F11 done) | Covered in the film. Open: F16 (clevis pin 39 px / 4 px on screen, B4 20 px, E6 33 px; `FILM-CHECKS.md` 4 size FAILs) |
| Component motion and function | elevon linkage steps D4-D5b; older film S3 kinematics (D-252) | Partial. No clip of the servo-to-elevon motion at current design (the older film's kinematics scene is at D-252 and predates D-269 pushrod; not checked) |
| Internal placement | E3-E7 avionics steps, `cutaway-xray.webp` | Partial. No animated x-ray of the whole layout (stills only) |
| Operating modes | a-how-it-flies (hover, transition, cruise, back-transition, landing) | Covered as ILLUSTRATIVE. Not a replay of a simulation run |
| Verified engineering results | older film S4 SITL (T097_Z5, 1.881 kg) and S5 FEA cards (D-252); stills of landing, SITL, FEA; 3-D replays on the Explorer | **Weak.** No film at D-272. "Verified" must read "simulated" here: no physical test exists and 0 claims are VERIFIED |
| Final aircraft | build-complete end card (h09) | Covered but static; no beauty orbit or hero shot at the end |

Open rows in `docs/audits/2026-12-02-film-fixes.md`: **F16 PARTIAL** (tiny parts, needs camera change and a re-render, about 80 min per T-111 ledger row), **F20 PARTIAL** (E4p bench scene shows the pack alone; cut and soldered leads not drawn). F1-F15, F17-F19, F21-F24 DONE. Ledger T-111: IN PROGRESS, only that size-rule item is open. T-128 (this finalisation) is NOT STARTED apart from the assets here.

## 3. On-screen text that is now wrong or suspect

The film was rendered 2026-12-03 09:27; the build-guide corrections of T-123b (`redesign/qp/A/mechanism/out/T123_data/T123b_report.md`) were made after. T123b changed the guide generator at write time and states that the source strings in `a_build_steps.py`, `parts_links_a.py`, `a_model.py` are still stale, so the renderer still reads stale text. Checked by frame (B0a, C1 contact sheets) and by searching `a-build.json`; other cards not checked line by line.

| Where | On screen | Should read |
|---|---|---|
| B0a card (25-41 s), CHECK line | "Arm tubes 552.4 mm (30.6 g each)" | 25.0 g each (10x8 tube, T123b); the CALC from CAD is 25.0 g |
| B0a banner | "4 doublers 21 mm", "2 struts 291 mm" | Guide text now says doublers 36 mm and struts 290.0 mm (T123b). Not verified against CAD here: check |
| C1a, C1b, C3, C4, C5 SECURED banners (450-583 s) | "Fin rib tube 14x12" (a-build.json `secure` field) | 25x23 (T123b, CAD `wing.py` RIB) |
| Part labels in `render_build_a.py` SHORT table | "Arm tube, CF 12x10, 552.4 mm"; "Arm doubler, CF 14x12" | Arm tube 10x8; doubler 12x10. Where these labels reach the screen: not checked |
| a_build_steps.py B1 weigh check | "38.8 g (CALC, EST; 12x10 was 61.2 g)" | 50.0 g pair. Reaches screen: not checked |
| E7 checkpoint card (about 948-960 s) | "1.934 kg predicted, D-272; **1.47 kg gate missed**" | The 1.47 kg gate was retired by D-273: say "1.934 kg predicted; limit set by physics checks" |
| Spar plug steps | pin lengths and 15-16 / 29 mm pin figures in the guide (T123b: now 12.5-13.0 / 37.5 mm) | Not checked whether the cards show them |
| BUILD COMPLETE card | "1.934 kg EST, CG about 27.8 mm" | Consistent with the audit (27.76 mm); OK |
| Older film (not the build film) | "1.881 kg", "mass gate 1.47 kg", "14 strict proof FAILs" on the closing card (D-252) | Out of date: 0 FAIL now |

Pending render item from the film-fixes file: E2 card wording for the AVN-010 carriers (D-268). The Dec 3 re-render (AM-108) came after it; not checked whether it was applied. `refresh.py --check` today does **not** list the film as stale, because the guide text fixes are not in the film's fingerprint inputs: the check cannot be relied on to find these text errors.

## 4. Smallest additions

| Addition | Method | Time |
|---|---|---|
| Title cards (project, team, the one-line status), chapter cards, "ILLUSTRATIVE ANIMATION" and "SIMULATED, not a test" lower-third bars | ffmpeg drawtext / overlay on a flat colour, no Blender | about 1 h for the set |
| 2-3 min condensed assembly cut: the 8 highlight clips (`redesign/showcase/concept-a/highlights/h03-h09`) joined, with stage cards | ffmpeg concat of existing footage, re-encode only the short result | about 1 h |
| Operating modes chapter (h01, h02) | ffmpeg from a-how-it-flies | done as clips |
| Design evolution chapter: K09-L (k09l-how-it-flies, a K09-L stage clip) then morph-chart still, QP-1 table card, concept A hero | ffmpeg: stills with Ken Burns zoom plus existing clips plus text cards (numbers from BOARD.md) | about 2 h; the numbers must be re-checked against current values |
| Verified-results chapter: landing, SITL and FEA stills (s09-s12) as cards, SITL clip h10 | ffmpeg; labels "SIMULATED (stored run T097_Z5, 1.881 kg), predates D-272" | about 1 h. Honest, but weak: shows older masses |
| Fix the stale on-screen strings (section 3) | **Blender render.** Edit the generator strings, then `refresh.py --only film` (about 108 min for a full render, 10,055 distinct pictures, 3 workers). The `--changed-from` incremental mode exists (T-125 Part C, not tested), so only the changed steps (B0a, B1, C1-C5 banners, E7) could be re-rendered: time unknown | 2 h to 4 h worst case including checks |
| Fix F16 / F20 (tiny parts, E4p leads) | Blender render of steps B4, D5, D5b, E6, E4p | about 80 min (T-111 ledger figure) plus camera changes |
| New x-ray / internal placement animation, beauty orbit of the final aircraft, servo-to-elevon motion at the current design, a D-272 verified-results scene (re-run of the older film's SITL / FEA scenes) | **Blender render**, new shots | render time per scene not measured (see the timing-*.json files in `redesign/showcase/concept-a/film/`, not read); no estimate given |
| Design-iteration visuals (K09-L vs O4b side by side) | Blender render of the K09-L CAD (if its pipeline still runs: not checked) or stills from `redesign/site/assets/renders/` | not estimated |

## 5. Proposed running order (about 6 min, demo version)

| # | Chapter | Content and source | Time |
|---|---|---|---|
| 0 | Title | card (ffmpeg) | 0:05 |
| 1 | Why this design | morph chart still, 43 concepts card, QP-1 table card (A +$501 vs B +$117) | 0:30 |
| 2 | Design iterations | K09-L (2.6 kg, dropped on cost) -> A -> O4b: K09-L clip plus cards with mass, margin | 0:30 |
| 3 | Current configuration | s01 hero, s03 exploded, h01 | 0:25 |
| 4 | Components and internal layout | s04 x-ray, h06 | 0:20 |
| 5 | Assembly, condensed | h03, h04, h05, h07, h08 with stage cards | 1:15 |
| 6 | Connections and function | h03 pins, h07 linkage; secured-joint banners | 0:30 |
| 7 | Operating modes | h01, h02 (ILLUSTRATIVE) | 0:30 |
| 8 | Simulated results | s10, s11, s09 cards and h10; "SIMULATED, no physical test yet"; audit line: 0 FAIL, thin margins, vibration open | 0:50 |
| 9 | Budget and status | BOM card (D-274 values: $1,983.42, margin $16.58, 20 % of goods unverified; `bom_a.py` 2026-12-05; the card must show these, not the D-272 $1,997.65 / $2.35), what is not done | 0:30 |
| 10 | Final aircraft | h09, closing card | 0:20 |
| | Total | | about 6:05 |

Build order if time is short: chapters 0, 1, 3-10 from existing footage (ffmpeg only, about 4-5 h); then chapter 2 with K09-L material; render the text fixes (section 4) only if the full build film is shown. If the full 16-minute film is shown, the stale strings in section 3 should be fixed first.
