# Concept A highlight assets (T-128 part, 2026-12-04)

All assets are cut or copied from existing rendered footage and images. Nothing was rendered, no full film was re-encoded. Clips: ffmpeg `-ss/-t`, libx264 crf 27, no audio, 1280x720 (source size; h10 scaled down from 1080p). Folder about 9.5 MB.
Labels: ILLUSTRATIVE ANIMATION = authored CAD render, not a simulation. VALIDATED RESULT = replays or plots a stored simulation run (named).
The build-film clips carry the build-guide text of the render of 2026-12-03 09:27 (design D-272). Some on-screen part strings are stale (arm tube, fin rib naming), see `docs/video/FILM-FINAL-CUT-PLAN.md` section 4. All build-film clips show the design before D-274 (2026-12-05); h06 is the one whose on-screen content changed (silicone 30A pads replace Sorbothane). Frames of each clip were checked on contact sheets; the on-screen text was not checked line by line.

## Clips (mp4)

Source A = `redesign/showcase/concept-a/animation/a-build.mp4` (976.8 s, 1280x720, 24 fps). Source F = `.../animation/a-how-it-flies.mp4` (20 s, 30 fps, authored, rendered 2026-11-30). Source O = `redesign/showcase/concept-a/film/film-main-1080p60.mp4` (119.9 s, 1080p60, older short film at D-252, 1.881 kg).

| File | Source, in-out (s) | Shows | Label |
|---|---|---|---|
| h01-configuration-hover-takeoff.mp4 | F 0-6 | Whole aircraft standing on its fin tips, then vertical take-off as a quadcopter; thrust arrows per motor | ILLUSTRATIVE ANIMATION |
| h02-transition-hover-to-cruise.mp4 | F 6.5-14 | Pitch-over of 90 deg from hover onto the wing, elevons help, then cruise at about 18 m/s | ILLUSTRATIVE ANIMATION (authored keyframes, not a replay) |
| h03-arm-tube-pins-into-hub.mp4 | A 64-78 | Mechanical connection: arm tube B slid through the machined hub sleeve, two 3 mm pins pushed in (steps B0c, B0d) | ILLUSTRATIVE ANIMATION |
| h04-spar-plugs-onto-spar.mp4 | A 285-299 | Spar plugs pushed into the bare spar on the bench with the pusher and tape stops (steps A3, A4) | ILLUSTRATIVE ANIMATION |
| h05-wiring-through-conduit-raceway.mp4 | A 392-404 | Wiring into channels: 12 phase strands fished through hub conduits, raceway and foam ditch (B2c), then pack tray (B3) | ILLUSTRATIVE ANIMATION |
| h06-xray-fc-softmount-avionics.mp4 | A 776-790 | Internal placement: FC soft mount, wedges, Sorbothane pads, carrier, RX, GPS (steps E3e, E3f); wing shown see-through. **Shows the D-272 mount (Sorbothane); D-274 (2026-12-05) changed the pad material to silicone 30A.** Clip kept, not re-rendered | ILLUSTRATIVE ANIMATION (pre-D-274 design) |
| h07-elevon-linkage-keeper-clevis.mp4 | A 705-719 | Elevon linkage: servo arm, Z-bend keeper and M2 screw, clevis pin (steps D2a, D5). The clevis pin is 1.0 x 4.4 mm and about 39 px wide here (open item F16) | ILLUSTRATIVE ANIMATION |
| h08-bay-cover-over-fc.mp4 | A 945-957 | Bay cover with FC annex lowered over the FC and ESC; weigh-in checkpoint card (step E7) | ILLUSTRATIVE ANIMATION |
| h09-final-aircraft-build-complete.mp4 | A 964.8-976.8 | Final assembled aircraft, BUILD COMPLETE card (134 plan parts, 77 steps, 1.934 kg EST) | ILLUSTRATIVE ANIMATION |
| h10-sitl-takeoff-climb-T097Z5-stored-run.mp4 | O 62-74 | Take-off and climb, with the live readout panel. Not frame-checked beyond the contact sheet | VALIDATED RESULT only in the sense that the old film's caption says it replays the stored SITL run T097_Z5 (`redesign/qp/A/mechanism/out/T097_data/sitl_T097_Z5/`, 1.881 kg EST, `a_plant.py` plant model with EST aero). Run predates D-272 (1.934 kg). Not re-verified here |

## Looping GIFs (640 px wide, 10 fps, each under 2 MB)

| File | Cut from | Label |
|---|---|---|
| g01-transition-hover-to-cruise.gif | h02 | ILLUSTRATIVE ANIMATION |
| g02-arm-tube-pins-into-hub.gif | h03 | ILLUSTRATIVE ANIMATION |
| g03-wiring-through-conduit.gif | h05 | ILLUSTRATIVE ANIMATION |

## Stills (copied unchanged)

| File | Source | Shows | Label |
|---|---|---|---|
| s01-hero-iso.webp | `redesign/showcase/concept-a/renders/hero-iso.webp` | Whole aircraft, iso | ILLUSTRATIVE (CAD render) |
| s02-hover-pose.webp | `.../renders/hover-pose.webp` | Hover pose | ILLUSTRATIVE (CAD render) |
| s03-exploded.webp | `.../renders/exploded.webp` | Exploded view, components | ILLUSTRATIVE (CAD render) |
| s04-cutaway-xray.webp | `.../renders/cutaway-xray.webp` | X-ray, internal placement | ILLUSTRATIVE (CAD render) |
| s05-detail-hub.webp | `.../renders/detail-hub.webp` | Hub, arm interface | ILLUSTRATIVE (CAD render) |
| s06-detail-linkage.webp | `.../renders/detail-linkage.webp` | Elevon linkage | ILLUSTRATIVE (CAD render) |
| s07-detail-harness.webp | `.../renders/detail-harness.webp` | Wiring harness | ILLUSTRATIVE (CAD render) |
| s08-detail-avionics.webp | `.../renders/detail-avionics.webp` | Avionics bay | ILLUSTRATIVE (CAD render) |
| s09-fea-hub-margin.png | `redesign/site/assets/fea/fea-hub-margin-light.png` | Hub FEA margins (run current_am084 per `docs/audits/explorer-text-2026-12-02/X1.md`) | VALIDATED RESULT (stored FEA output; analysis, not a test; run date and mass base not re-checked here) |
| s10-landing-d267-1918kg.png | `redesign/site/assets/sims/landing_d267_1918kg-light.png` | Landing sim plot, two of ten cases, 1.918 kg | VALIDATED RESULT (stored run, `mechanism/out/T109_data/land_t109_plot.py`; D-267 mass, predates D-272) |
| s11-sitl-Z5-1881kg.png | `redesign/site/assets/sims/sitl_Z5_gb0_1881kg-light.png` | SITL Z5 flight plot, 1.881 kg | VALIDATED RESULT (stored run T097_Z5; 1.881 kg baseline, predates D-272) |
| s12-fea-arm-along.png | `redesign/site/assets/fea/fea-arm-along-light.png` | Arm FEA along the tube | VALIDATED RESULT (stored FEA output, run current_am084) |
| s13-refresh-measured-times.png | made by `make_s13_refresh_times.py` from `tools/refresh_stamps.json` | Measured rebuild time of 19 refresh targets (2026-12-21) | MEASURED (build times of the tooling, not an aircraft result) |
| s14-hangar-home-concept-a.png | screenshot of https://davinciucberkeley-collab.github.io/dbf-hangar/home.html, 2026-12-21, 1440 x 810 | Hangar home page, concept A | SCREENSHOT (Hangar main; shows cruise 203.4 s, older than D-288) |
| s15-hangar-viewer-concept-a.png | screenshot of .../dbf-hangar/index.html#m=designs, 2026-12-21, 1440 x 810 | Plane Studio Design mode on concept-a-reborn | SCREENSHOT (Hangar main; design data older than D-286, re-import not done) |
| s16-davinci-concept-a-project.jpg | screenshot of the DaVinci Concept A project, branch concept-a-current, 2026-12-21, 1280 x 800 (signed in by Dillon) | DaVinci model tree: verification layer and CAD geometry, 862 objects | SCREENSHOT (branch holds the 129-part import, older than the present 137-part CAD; tree only, no 3-D view) |

"Validated" means a stored simulation or analysis output. No physical test has been run (nothing is built). Sim-based stills are baseline records at older masses; a D-272 sim round exists (`mechanism/out/D272_sims/`) but its plots were not cut here.
