# Explorer staleness audit (read-only), 2026-12-01

Scope: redesign/site (app.html, index.html, data/, proofs/, assets/, scripts). GA sheet (FIG A1-01) excluded as briefed.
Method: grep of the old values listed in the brief across app.html, generators, data files; mtimes compared; sources opened: cad_mass.json (1.67608 kg), viewer-data.json claim CL-A-MASS-PRED (1.9199 kg = 1.920), gen_params_a.py (D-267 notes), claims_a0_base.py A-P4 (19-31.35 / hard 31.75), CHANGE-LOG D-267 row.
Line numbers: app.html is being edited by another agent, so its line numbers move; they were read at about 20:25 on 2026-12-01 and each row also gives a text anchor. Where the HTML is generated, fix the generator.
"Current" for mass: the brief says 1.920 kg; viewer-data.json and CHANGE-LOG D-267 also say 1.920. Every "1.918 kg" below is the D-262/AM-077 value.

## Status (most visible)

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| status | redesign/site/sync_status_a.py:25 (phase 06 row; app.html ~1226) | "14 strict proof FAILs open (run_all 2026-11-23, D-245)" shown as the live phase text, while the lead line of the same page says 13 FAIL | 13 FAIL, run_all 2026-12-01, D-267 | proofs/data/graph.js meta (13 strict errors); CLAUDE.md |
| status | sync_status_a.py:26 (phase 07 row; app.html ~1226) | "exposed wire 0.597 strand-m after D-240" | 0.583 strand-m (D-262 CAD); the issue 1 row on the same page says 0.583 | qp/A/cad/out/EXPOSED-WIRING.md (CLAUDE.md) |
| status | sync_status_a.py:38 (app.html ~1232, issue 3) | "predicted 1,918 g EST (CAD basic 1,674.7 g x 1.1174 + 48 g ...; +37 g from the D-262 audit fixes)" | 1,920 g EST; CAD basic 1,676.1 g | cad_mass.json mass_basic_kg 1.67608; CL-A-MASS-PRED 1.9199 |
| status | sync_status_a.py:46 (issue 7) | "1.3 Vs = 17.92 m/s at 1.918 kg EST" | at 1.920 kg (recompute the figure) | CL-A-MASS-PRED; D-267 |
| status | sync_status_a.py:48 (issue 8) | "Landing stroke passes at 1.918 kg (AM-077, D-264: 17.53 mm of 20 at zeta 0.05, 19.91 mm at zeta 0.02 ...)" presented as current | 17.55 mm at zeta 0.05, 19.90 mm at 0.02, 1.920 kg (D-267 / T-109, land_t109.txt) | gen_params_a.py landing_stroke_mm |
| status | sync_status_a.py:53 (issue 10 source) | "bom_a.py (2026-11-23)" as source stamp for the $1,997.94 budget row | BOM changed at D-262 (2026-11-30); stamp should be the D-262 BOM date | BOM-A.csv / D-262 |
| status | sync_status_a.py:70 (and app.html ~1232 "CG and neutral point" row) | "CAD CG 22.73 mm, NP 47 mm EST ... static margin about 9.9 %" with no flying CG | flying CG 26.87 mm EST (pack 29 mm aft); band 19-31.35, hard aft 31.75 | gen_params_a.py; claims_a0_base.py A-P4; D-267 |
| status | app.html ~1232 (bench table row "13 strict proof FAILs") vs app.html ~1217 | consistent at 13 (OK); listed only so the fixer keeps the three places in step | 13 | graph.js |

## Decision (case page, "Concept A baseline" table and summary)

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| decision | app.html:455 ("Strict proof build" row) | "14 claims FAIL (run_all, 2026-12-01: ... cruise time 194.2 s against 201.6 s ..., and elevon pitch use 0.71 against 0.60 ... 38.2 -> 47 mm EST, D-265, T-109)" | 13 claims FAIL; cruise 193.7 s; elevon pitch use now PASS at 0.58 (D-267) | graph.js; Status issue 5/6 on the same site |
| decision | app.html:458 ("Cruise to battery-low" row) | "194.2 s EST at 1.918 kg" | 193.7 s EST at 1.920 kg | CLAUDE.md brief; run_all |
| decision | app.html:451 ("Take-off mass, current") | "1.918 kg predicted EST (CAD basic 1,674.7 g x 1.1174 + 48 g ...)" | 1.920 kg; CAD basic 1,676.1 g | cad_mass.json; CL-A-MASS-PRED |
| decision | app.html:426 (page summary) and :471 (real-constraints note) | "now 1.918 kg predicted EST"; "current O4b prediction 1.918 kg EST" | 1.920 kg | CL-A-MASS-PRED |
| decision | app.html:466 | "Bench Order 1 (about $1,014 with three elevon servos) is approved for early December" | Order 1 $953.76 (also stated on the BOM and Status pages) | ORDER-1.csv, D-262 |
| decision | app.html:444 (sh-meta of the baseline table) | "current-design rows added 2026-11-23 (D-227 to D-241)" although rows now carry D-262..D-267 values | last edit 2026-12-01 (D-267) | CHANGE-LOG |
| decision | app.html:461 ("3-D interference gates" row) | "a_assembly 2026-11-30, D-262 ... re-run 2026-11-30, D-264", before the D-266 wing-core restoration | gates re-run after D-266 / D-267 (REPORT.md dated 2026-12-01) | qp/A/cad/out/REPORT.md |
| decision | app.html:427 | "Conditions C1-C8 (14 deg cant, 1.50 kg mass gate, SM >= 5 %)" and "SITL by 2026-11-30" | low: reads as the selection-time record; add "(at selection)" to keep it from reading as current (gate is 1.47 kg) | viewer-data.json budget note |

## Subsystems

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| subsystems | app.html:1193 (Power card) | "+-10 mm pack trim for the CG" | pack travel 6 mm forward / 29 mm aft (D-267) | CHANGE-LOG D-267; build text at ~2408 |
| subsystems | app.html:1186 (caption) | "131 parts ... 1,671.3 g basic ... rebuilt 2026-12-02 at D-267" | CAD is 129 parts, 1,676.1 g basic (the caption explains the gap, but the part count differs from every other page; the stamp reads 2026-12-02 while the build date is 2026-12-01 local, 2026-12-02 UTC) | cad_mass.json; viewer-data.json generated "2026-12-02 03:57 UTC" |
| subsystems | app.html:1189-1196 (card bars) | each card says "N % of 1641 g" | denominator should be the current CAD total (about 1,676 g, or the 131-part sum, 1,671 g); 1641 g is a D-240-era total | cad_mass.json; viewer-data.json |
| subsystems | app.html:1186 | "predicted 1.920 kg EST" | OK, but contradicts 1.918 elsewhere (see rows above); keep 1.920 | CL-A-MASS-PRED |

## Build

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| build | qp/A/cad/a_build_steps.py:743 (app.html ~2401, final-weigh-in checklist; BUILD-GUIDE-A.md:2302) | "1.918 kg EST, D-262 ... CG 19-25.5 mm aft of the LE (D-262, hard aft limit 25.9 mm)" | 1.920 kg; CG band 19-31.35 mm, hard aft 31.75 mm. The step text three lines below (~2408) already says 19-31.35, so the page contradicts itself | claims_a0_base.py A-P4 |
| build | qp/A/cad/a_build_steps.py:747 (hold-point cp: "Weigh-in: record it (1.918 kg EST ...)", "CG 19-2...") | same stale values | same | same |
| build | a_build_steps.py (weigh-in step; app.html ~2408) | "the design target is 1.46 kg predicted including growth and overrun" next to "1.918 kg aircraft" | the 1.46 kg target is the earlier design; predicted is 1.920 kg against the 1.47 kg gate | params-A.json; viewer-data.json budget note |
| build | a_build_steps.py (app.html ~2408) | "270 g pack in a 1.918 kg aircraft; predicted CG 26.87 mm" | 1.920 kg | CL-A-MASS-PRED |
| build | app.html:365 (build-guide intro; make_build_guide.py or hand) | "audited and re-rendered 2026-11-30, AM-078" while the film was re-rendered 2026-12-01 (AM-084, 67 steps, 19.1 min; commit 035f7d7a) | re-rendered 2026-12-01 | git log assets/animation/build |

## Simulations (another agent is rewriting; listed for completeness)

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| sims | redesign/site/make_sims_view.py:173-209, 213 (app.html ~2544, 2632, 2650) | AM-077 text "1.918 kg", "17.53 / 19.91 mm", "NP 38.2 mm, flying CG 24.16" | all correctly framed as the earlier round, but "1.918 kg" in the intro of the NP check ("Same cases as AM-077, 1.918 kg") should say it is the AM-077 mass | gen_params_a.py |
| sims | make_sims_view.py:221 (D-255 text: "battery at the aft end of its tray slot (CG 23.49 mm)") | history, labelled D-255 (OK); noted only because pack aft stop is now 29 mm | none | n/a |
| sims | make_sims_view.py:5, :248 (sh-meta "T-097 · 2026-11-23" via t97 generated default) | page meta line date 2026-11-23 for a page whose lead is D-267 2026-12-01 | 2026-12-01 | D-267 |
| sims | redesign/site/assets/sims3d/manifest.json (labels "Current design D-262, hard case T-074 (AM-077)...", default AM077_T074; version 20261130a) | replays labelled "Current design" are the D-262 / AM-077 run (1.918 kg, CG 24.16 mm, pre-D-267 settings); no T-109 (D-267) replay exists | relabel as "D-262 (before D-267)" or add the T109 replays | CHANGE-LOG D-267; mechanism/out/T109_data |
| sims | assets/sims/landing_30N_1881kg.png, sitl_Z5_gb0_1881kg.png (rewritten 2026-12-01 20:20) | 1.881 kg baseline images (T-097 record); fine if captioned record | n/a | n/a |

## Proof (embedded proof chain)

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| proof | redesign/site/proofs/data/readable.js (copy of redesign/qp/A/proofs/out/readable.js; "generated 2026-11-24 21:41 UTC", source dated 2026-11-24 13:41, not regenerated) | plain-English cards still show: mass "predicted 1.881 kg EST at D-240", "FAILS: margin -27.9% (1.881 kg vs <= 1.47 kg)", CG 23.695 mm, A-P4 "CG 19-26 mm ... hard aft limit 28.5 mm", "trim the pack +-10 mm", "CG 20-26 mm" | 1.920 kg (-30.6 %), CG 26.87 mm, band 19-31.35 mm, hard aft 31.75 mm, pack 6 mm fwd / 29 mm aft. graph.js (generated 2026-12-02 02:14 UTC = 2026-12-01 18:17 local) is current, so the cards disagree with the claim graph. Fix: rerun render_readable_a.py, then make_proof_embed.py | claims_a0_base.py:117 A-P4; graph.js |
| proof | redesign/site/proofs/app.js:980 | `readable.js?v=20261118h`: the cache tag will serve the old file after regeneration; graph.js is loaded with no tag at all (app.js:22) | bump the tag (and tag graph.js) | cache-tag rule in the brief |
| proof | redesign/site/proofs/index.html:417 | `app.js?v=20261118h`, `model.js` untagged; files unchanged since 2026-11-18 (OK, noted only) | n/a | file mtime |
| proof | redesign/site/proofs/data/graph.js (claim text for pitch use, cn_beta, etc.) | the "Was ..." fragments (0.71, 24.16, 38.2) are history | OK, not stale | n/a |

## Structures

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| structures | app.html:2432 ("Current design" callout and the hub paragraph) | "T-076c, 2026-11-20, 1.64 kg, old loads" and "Current design, as of 2026-12-01 (AM-084)" | OK; the FEA was re-run at motor loads for 1.918 kg? Not stated: confirm the arm / cup FEA load case mass (the callout cites 0.94 spin cap, which is current) | CHANGE-LOG AM-084 |
| structures | redesign/site/data/fea-hub.js (2026-11-17) and assets/fea/*.png (2026-11-17/18) | printed-PETG hub FEA; the page labels it "EARLIER DESIGN (record)" | OK | n/a |
| structures | redesign/site/data/fea-arm.js (2026-12-01 06:01) | current | OK | n/a |

## Team and Docs

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| team | app.html:1076-1179 (page sh-meta "The case · TEAM.md"; text "A1-R5, the K09-L design frame (2026-11-10)") | whole page is the K09-L role roster, statuses and masses (e.g. "3.57 kg", "1.25 x 0.55 x 0.54 m box", "7 deg cant"); it only points to the Status page for concept A | concept A team and roles (A1..A3, agents per Agent Standard v0.2) or an explicit "K09-L record" banner at the top | CLAUDE.md; redesign/TEAM.md |
| docs | app.html:2778-2915 (docs page: "K09-L programme overview ... revision A1-R5 (2026-11-10)", "Prices ... run 2026-11-09", "Configuration study ... decided 2026-11-09", "motors still show their 7 deg cant") | the doc listing is the K09-L-era set | concept A docs (CHANGE-LOG, qp/A/*, analysis-records, audits) first; K09-L under "record" | CLAUDE.md "Where things are" |
| docs | app.html:2698 | link to docs/audits/2026-11-23-T097-sim-rerun.md as "Full report" | OK as record; add the 2026-11-30 AM-077 and D-267 / T-109 reports | docs/audits |

## Data files, caches and stamps

| page | file:line | what it says | current value | source of truth |
|---|---|---|---|---|
| all | redesign/site/index.html (mtime 2026-12-01 20:15) vs app.html (20:17) | index.html is older than app.html (17 differing lines after stripping cache tags) and still contains 1.918 / 1,674.7 in 10 places; app.html is also still being edited | rerun make_index.py last, after the text agents finish | make_index.py |
| aircraft / subsystems | redesign/site/data/viewer-data.json "sources" (lines 4-6) | glb and interfaces paths point into `../../../../../AppData/Local/Temp/t109_glb` and `t109_merge`: a temp scratch build, not a repo path | repo path of the CAD out / merge dir; viewer data was built from a temp merge, so confirm it matches qp/A/cad/out | viewer.js loads it; provenance field |
| aircraft / viewer | data/viewer-data.json generated "2026-12-02 03:57 UTC"; proofs/data/graph.js "2026-12-02 02:14 UTC"; readable.js "2026-11-24 21:41 UTC" | the two big stamps are current (UTC equals 2026-12-01 evening local); readable.js is a week old (see Proof) | rebuild | n/a |
| viewer | viewer.js:9/774/793 cache tags (`model.js?v=20261116e`, `viewer-data.json?v=20261202a`, `part1.js?v=20261201b`); site.js:5/98/99 (`viewer.js?v=20261201a`, `fea-view.js?v=20261118f`, `replay.js?v=20261201a`); replay.js:13 (`part1.js?v=20261201b`) | assembly.opt.glb.part1.js (mtime 2026-12-01 19:57) and viewer.js (19:57) are newer than the tag `20261201a` that site.js uses for viewer.js (a same-day tag cannot tell a browser the 19:57 build is new); replay.js (18:16) also tagged `20261201a` | bump site.js tags for viewer.js and replay.js (for example 20261202b) | file mtimes |
| sims | assets/sims3d/manifest.json "version": "20261130a" | manifest modified 2026-12-01 18:26, flight JSONs rewritten 18:26; version string older than the files | bump when the manifest changes | file mtime |
| aircraft | assets/concept-a.glb / concept-a.opt.glb (2026-12-01 19:57) | current; renders `assets/renders/a-*.webp` (2026-12-01 10:36) were drawn before D-267 pack travel (pack position not visible, low risk) | none | n/a |
| aircraft | assets/animation/a-how-it-flies.mp4 and a-poster.webp (2026-12-01 10:36); `?v=20261201a` OK | film built at D-266 (before D-267: pack at 29 mm aft in cruise would shift CG; low) | re-render only if the film shows pack position or CG numbers | D-267 |
| aircraft | assets/drawings/*.webp and thumb/*.jpg (58 part drawings, all 2026-11-23 09:54, a few 2026-11-19), created by make_drawing_gallery.py from qp/A/drawings/out | the source out/ folder was regenerated 2026-12-01 20:12 (D-267 drawings with feature dimensions, commit c9495dd5) but the site copies are the 2026-11-23 version (before the D-262 audit fixes and D-266 wing core restoration) | rerun compose_drawings.py then make_drawing_gallery.py | qp/A/drawings/out mtime |
| aircraft | assets/renders/*.png, `assets/plots/*.svg` (K09-L era 2026-11-10 to 11-13, plus fig 2026-11-24) | not referenced from app.html (no `assets/plots` or png references found); dead K09-L files shipped with the site | delete or confirm they are intentionally kept | grep of app.html |
| aircraft | assets/drawing/a-*.webp, sheet.svg | GA sheet, excluded | n/a | n/a |

## Not stale (checked)

Status lead line "13 FAIL, 2026-12-01 (D-267)"; Status item 5/6 (13 FAIL, 193.7 s, 0.58, NP 47, flying CG 26.87, 29 mm aft); Sims lead (D-267) and NP table; BOM header $1,997.94 / margin $2.06; Order 1 $953.76 on the BOM and Status pages; build intro "67 steps, 19 min"; weigh-in step band 19-31.35 / hard 31.75; viewer-data.json budget note and CL-A-MASS-PRED 1.920; graph.js D-267 values; "was ..." fragments labelled as history.
