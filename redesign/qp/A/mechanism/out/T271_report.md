# T-271 report: repo reel brought to the hangar's current reel (2026-12-21)

## Files changed (nothing staged, committed or pushed; hangar repo only read after `git fetch origin`)
- `redesign/site/reel/index.html`, `reel.css`, `reel3d.js` (CRLF kept). `reel.js` and `clips/cuts.json`: no change needed
  (reel.js identical after line-end normalising; cuts.json differs only by a hangar-only "note" line, kept as in repo).
- No media changed. All 22 shared binaries (stage clips, stage and tool pictures, hangar and OpenCAE pictures) have the same hash in both repos.
  The hangar reel keeps 5 files in `viewer/reel/assets/` that the repo reel has elsewhere (see below); none copied. Nothing added.

## Hangar-only references handled
| Hangar version has | Repo copy now |
|---|---|
| `assets/a-hero-iso.webp`, `assets/a-cutaway-xray.webp` (reel-local copies) | `../assets/renders/...` (repo's own, newer; hashes differ from hangar's) |
| `assets/a-how-it-flies.mp4`, `assets/a-poster.webp` (hash identical to repo's) | `../assets/animation/...` |
| `assets/concept-a.opt.glb` in reel3d.js (hash differs from repo's) | `../assets/concept-a.opt.glb` (repo's kept) |
| "Whole film" link to the public github.io URL | `../assets/animation/build/a-build.mp4` (repo's own) |
| top comment "Source notes ... refer to the DBF-Combined repository" | removed (meaningless here) |
| source comment path `assets/build/` | `../assets/animation/build/` |
| reel.css comment "hangar home page (../home.css)" | reworded, path removed (a comment, not a link) |
| `clips/cuts.json` "note" line | not taken |
Hangar top bar, ../home.html, ../theme.js, ../tools.js: none appear in the hangar reel files, so nothing to remove.
Left as is, flagged: the hangar page loads the Manrope font from `cdn.jsdelivr.net` (external, works, but the old repo copy said "no network fonts"; three.js already came from the same CDN). The footer still shows "Concept A 2026-12-10" (date older than the 2026-12-09 run_all it rests on is fine, but stale as a "date of this reel"); not changed.
Wording of all slides is now the hangar's ("Can an AI design an aircraft that actually flies?" ... "Agent designed, student built, flying by April 2027").

## Job B (slide 10 gain margin)
graph.json CL-A-VIB-GM: value 2.13, limit 2.0, margin 0.065 -> +6.5 % (status UNVERIFIED). Edited: value text +6.5 %, `--v` 78.75 -> 81.25 (same 12.5 per percent scale as the other three bars), aria-label "plus 6.5 percent", source comment (now cites graph.json; notes the refined 2.119 gives +6.0 %, t152_rollgain_d286_stdout.txt). The hangar copy still shows the old +6.3 % / 78.75 (not edited). The CHAIN.md prints it as "+6%".

## Numbers on the slides and sources (checked today)
| Slide | Figure | Source today | OK |
|---|---|---|---|
| 1, footer | 0.95 m span, 1.979 kg est., 137 parts | CLAUDE.md (0.95 m, 1.9788 kg, 137 parts) | yes |
| 7, 8 | 77 steps, 137 parts, 0 blocked | CLAUDE.md (D-279 CAD gates, 2026-12-06) | yes |
| 10 | 114 claims, 0 failing | graph.json: 114 claims with values; CLAUDE.md "0 claims fail" | yes |
| 10 | stall 17.95 vs 18, +0.28 % | graph CL-A-STALL-PRED 17.9499, 18, margin 0.00278 | yes |
| 10 | cruise 203.4 vs 201.6 s, +0.88 % | graph CL-A-CRUISE-AVAIL 203.36, 201.58, 0.00884; CHAIN.md | yes |
| 10 | cold servo 1.544 vs 1.5, +2.9 % | graph CL-A-SERVO-COLD 1.5440, margin 0.0293 | yes |
| 10 | gain margin 2.13 vs 2.0 | graph +6.5 % (fixed, Job B) | yes after fix |
| 10 | "12 claims pass by less than 5 %" | CHAIN.md line 10: 12 claims under 5 % or failing; CLAUDE.md "12 claims under 5 %". (Counting every graph claim with margin < 0.05 gives 17, including duplicates/stored variants; the documented figure is 12.) | as documented |
| 9 | $2,577 (K09-L), 14 Nov 2026 | CLAUDE.md history | yes |
| 11 | $1,982.94 total, $17 / $17.06 margin, 1,634.47 spend, 365.53 reserve, 11 of 58 lines, "second airframe does not fit" | CLAUDE.md status paragraph says the same. `python -I redesign/qp/A/bom_a.py` TODAY prints total 1,983.71, margin 16.29, spend 1,635.24, 11 of 58 lines (another agent's +$0.70 BOM change; slide not edited) | slide = CLAUDE.md; STALE vs bom_a.py |
| 12 | Order 1 $925.73 | CLAUDE.md says 925.73; ORDER-1.csv TOTAL today is 926.51 (T-270, V02 price) | STALE vs csv |
| 12 | go/no-go 29 Jan 2027, end of April 2027 | CLAUDE.md (D-248) | yes |
| 2-4 | Cessna 172 1:10, 0 failing checks (Rehearsal 5), six roles | team-facts sources in slide comments, not re-read here | not rechecked |
Money figures to update by whoever owns the BOM change: slides 11 (headline, stat, bar --v 99.147 / 81.7235 / 18.2765, "$17", aria-labels) and 12 (Order 1).

## Check results
Served `redesign/site` on 127.0.0.1:8771 (and the pre-change copy on 8772), both started and stopped by me. Chrome via Playwright, 13 slides each at 1440x810 and 390x844, stepped with ArrowRight.
- Page errors: 0. Failed requests: 0. One console line "404 (File not found)" at 1440 in BOTH the new and the old copy (identical, no response event listed; most likely /favicon.ico, since redesign/site has none; not traced further). 390 wide: none.
- Screenshots: `redesign/qp/A/mechanism/out/T271_data/slide-01.png` ... `slide-13.png` (1440).
- Looked at: slide 1 = title "Can an AI design an aircraft that actually flies?" with the 3-D tailsitter render (wing, two fins, four arms), caption "Concept A is a quad tailsitter with a 0.95 m wing...", footer Type/Span 0.95 m/Mass 1.979 kg est./Parts 137. Slide 10 = four margin bars: stall +0.28 %, cruise +0.88 %, cold-servo +2.9 %, control gain margin +6.5 % (marker at about 81 % of the track), "0 of 114 claims failing", the warning line about unmeasured items. Slide 13 = "Agent designed, student built, flying by April 2027", "Design Build Fly", wireframe 3-D aircraft on the right.

## Not done
- Money figures not edited (per instruction). Hangar not edited. Not committed. Stale footer date, CDN font, and the 404 source not resolved. Slides 2-4 numbers not re-sourced. Hangar glb/hero/cutaway not compared visually (hashes differ; repo versions kept).
