# Regeneration pipeline profile: tools/refresh.py (T-118)

Date checked: 2026-12-04. Scope: read-only profile. Only `python -I tools/refresh.py --list`, `--check`, `--dry-run` were run. No target was run, no stamp was written. Citations: `R:` = tools/refresh.py line; `S:` = tools/refresh_stamps.json line.

Current state (from `--check`, R:211): one target stale, `bibliography` (inputs changed since 2026-12-03 12:56). `sims` is manual and shows as current because it was accepted by hand (S:67-71).

## 1. Targets

Stated est = `est` in R (minutes). Measured = `how` field in S (seconds, last successful build; R:231). "manual" = R:218 skip. All targets are in `TARGETS` (R:53-110).

| Target | Command(s) (R line) | Declared inputs (R line) | Outputs (from the commands) | Declared deps (`after`) | Stated est | Measured (S line) | Manual |
|---|---|---|---|---|---|---|---|
| cad_mass | `sitl/cad_mass.py` (R:54) | CAD globs (R:39) | `sitl/cad_mass.json` (cad_mass.py:60) | - | 1 min | 13 s (S:15) | no |
| gate_cad | `cad/collide_a.py` (R:55) | CAD | job/report JSON (collide_a.py:60, 82) | - | 18 min | 850 s (S:45) | no |
| gate_build | `cad/a_assembly.py` (R:56-57) | CAD + `cad/a_build_steps.py` | plan JSON (a_assembly.py:30-33) | gate_cad | 35 min | 3519 s (S:40) | no |
| glb | Blender `export_glb.py`, then inline copy + `viewer_data_a.compress` (R:58-61) | CAD | `.refresh_work/glb`, `site/data/assembly.glb`, `site/assets/concept-a.glb` (viewer_data_a.py:32-41) | gate_build | 4 min | 354 s (S:55) | no |
| gate_glb | `cad/collide_glb_a.py` (R:62-63) | `site/assets/concept-a.glb` + CAD | `cad/out/glb` (collide_glb_a.py:52) | glb | 10 min | 836 s (S:50) | no |
| wire_table | `cad/exposed_wire_table.py` (R:64) | CAD | `cad/out/EXPOSED-WIRING.md` (CLAUDE.md, "Limit exposed wiring") | gate_cad | 1 min | 0 s (S:90) | no |
| proofs | `proofs/run_all.py`, `render_readable_a.py`, `site/make_proof_embed.py` (R:81-84) | `proofs/*.py`, params-A.json, A.param, cad_mass.json, REQUIREMENTS-A.md, BOM-A.csv, t109_results.json | `proofs/out/graph.json`; writes `site/app.html` (make_proof_embed.py:113) | cad_mass | 2 min | 3 s (S:60) | no |
| viewer_data | `parts_links_a.py`, `interfaces/merge_check.py`, `viewer_data_a.py` (R:65-70) | CAD + concept-a.glb + mass_budget.json + graph.json | `site/data/*`, `.refresh_work/merge` | glb, proofs | 3 min | 18 s (S:85) | no |
| step | Blender export, `davinci_step_build.py`, 2x decimate, 2x `mesh_to_step.py`, inline copy (R:71-80) | `site/assets/concept-a.glb` only | `.refresh_work/step`, `cad/step/` | gate_glb | 12 min | 148 s (S:80) | no |
| drawings | `drawings/make_drawings_a.py -B`, `site/make_drawing_gallery.py` (R:85-86) | CAD + `drawings/*.py` | `drawings/out/`; writes `site/app.html` (make_drawing_gallery.py:76, 84) | gate_build | 12 min | 400 s (S:20) | no |
| build_guide | `make_build_guide_a.py`, `site/make_build_guide.py` (R:87-89) | CAD + build steps + cad_mass.json + DRAWINGS-A.md | BUILD-GUIDE-A.md; writes `site/app.html` (make_build_guide.py:263) | drawings, cad_mass | 1 min | 6 s (S:10) | no |
| ga_sheet | Blender `render_drawing.py`, `make_sheet_a.py` (R:90-94) | CAD + make_sheet_a.py + params-A.json + CHANGE-LOG.md | showcase drawing; writes `site/app.html` (make_sheet_a.py:294, 298) | gate_build | 2 min | 308 s (S:35) | no |
| film | Blender `render_build_a.py`, `publish_assets.py` (R:95-97) | CAD + a_build_steps.py + render_build_a.py | showcase animation and renders; site assets (publish_assets.py:53-54, 76) | gate_build | 80 min | 6468 s (S:30) | no |
| sims | none (manual) (R:98-100) | A.param, a_plant.py, a_aero.py, run_fwd.py, cad_mass.json, landing_a.py | accepted by hand (S:70) | - | 240 min | no time recorded | **yes** |
| replays | `site/make_sims_view.py` (R:101-102) | sims3d out json, make_replays_view.py, make_sims_view.py, T097_results.json | site sims3d assets (make_replays_view.py:14-15, 93) | sims | 1 min | 1 s (S:65) | no |
| status | `site/sync_status_a.py` (R:103-104) | sync_status_a.py, task-ledger.md, CHANGE-LOG.md | writes `site/app.html` (sync_status_a.py:146) | - | 1 min | 0 s (S:75) | no |
| bibliography | `tools/make_bibliography.py --site` (R:105-106) | tools/make_bibliography.py, CHANGE-LOG.md, `A/**/*.md`, `A/**/*.py`, `docs/**/*.md` (734 files on the current check) | docs/BIBLIOGRAPHY.md; writes `site/app.html` (make_bibliography.py:582, 595) | - | 1 min | 4 s (S:5) | no |
| explorer | `tools/cache_tags.py`, `site/make_index.py` (R:107-109) | app.html, `site/*.css`, `site/*.js`, viewer-data.json | `site/index.html`; cache_tags rewrites the Explorer sources (cache_tags.py:34, 57) | viewer_data, proofs, build_guide, ga_sheet, film, replays, status, bibliography, drawings | 1 min | 45 s (S:25) | no |

Run-level evidence: `refresh_*.log` files under `redesign/qp/A/mechanism/out/` (D272_sims, T109_data, T114_data) have no timestamps. They only list `RUN` lines with the stated "about N min" (R:221). Example: `T109_data/refresh_d269.log:11` shows `drawings` failing with exit 1 and "stopping: nothing downstream is rebuilt" (R:228-230). The `.refresh_work/log_*.txt` files hold the last run per target. Their mtimes match the stamp `at` times (for example log_gate_build.txt 05:00 and S:40 at 05:00; log_film.txt 09:27 and S:30 at 09:27). So `at` is the finish time (R:231).

## 2. How staleness is decided today

- **Content hash, not mtime.** `refresh.py` makes no mtime call. `digest(name)` (R:126-139) hashes `json.dumps([cmds, inputs])` (R:129), then for each file from `files_for(inputs)` it hashes the file name and the SHA-256 of its bytes (R:130-138). The only normalisation is CRLF to LF, and only for `.py .md .html .css .js .json .param .csv .txt` (R:136-137). The result is the first 16 hex chars of SHA-256 (R:139).
- **File set.** `files_for` uses `git ls-files -co --exclude-standard` (R:116), so git-ignored files are not hashed. `*` in a glob is turned into fnmatch with `*` matching across `/` (R:119-121). Paths under `/runs/`, `/__pycache__/`, `/.refresh_work/`, `/out_fea/`, `/_work/`, `/node_modules/` are skipped (R:111). Missing files are skipped (R:132).
- **Stamp store.** `tools/refresh_stamps.json`, read at R:157-158, written at R:161-162. Written after each successful target (R:231-232), and by `--accept` (R:191-195). No output hash or output existence is stored.
- **Stale test.** `stale()` (R:165-174): a target is stale if it has no record (R:170-171) or if its current digest differs from the stored `hash` (R:172-173). It does not look at `after`. Downstream targets are flagged only when their own input files changed.
- **Run.** `todo = stale(st)` is computed once (R:198). The loop skips targets not in `todo` (R:215-216). After the run, all ran targets are re-hashed (R:236-238), and `stale()` is reported (R:239-240). The script returns 0 even if targets are still stale (R:241). `--check` returns 1 if anything is stale (R:211). `--dry-run` returns 0 (R:211).
- **Stop rule.** A non-zero exit not in `ok_codes` stops the run and returns 2 (R:226-230). `ok_codes=(0,1)` applies to `viewer_data` (R:70) and `proofs` (R:84).
- **Order.** `order()` (R:142-154) is a depth-first walk of `after`, used only for run order and `--list`.

Answers to the specific questions:

- **Comment-only change to an input (.py):** re-triggers. Only CRLF is normalised (R:137), so comment and whitespace edits change the hash of every target that lists the file. Example: an edit to `cad/collide_a.py` changes `gate_cad`'s input list only if that file matches one of its globs. `gate_cad` lists CAD (R:55, R:39), which includes `cad/amodel/*.py` and `cad/model/**`.
- **Whitespace-only change (not CRLF):** re-triggers, same mechanism (R:137).
- **BOM price change (BOM-A.csv):** `BOM-A.csv` is an input only of `proofs` (R:82). It does not trigger CAD targets, because the CAD globs (R:39) do not include it. It reaches `viewer_data` only if `proofs/out/graph.json` content changes (R:65). Result: `proofs` is stale, `viewer_data` only if graph.json changes, CAD and film not stale.
- **Colour change:** if the colour is in CAD source under `cad/amodel` or `cad/model`, the CAD targets are stale (R:39): cad_mass, gate_cad, gate_build, glb, gate_glb, wire_table, viewer_data, drawings, build_guide, ga_sheet, film. `sims` is not triggered by the colour itself; it depends only on `sitl/cad_mass.json` content (R:98-99), which colour does not change. This second statement is inferred, not checked against the file content.
- **Doc change (docs/**/*.md):** does not trigger the film. `film` lists CAD, `a_build_steps.py` and `render_build_a.py` only (R:95). Docs under `docs/**/*.md` trigger `bibliography` only (R:105). A doc under `cad/model/**` would trigger CAD targets; none was checked for this.

## 3. Full-run time

Measured sum of the last successful builds (S:5-90, all targets except `sims`): 12,973 s = 216.2 min (computed from the stamp `how` values).

Stated sum (R `est`, non-manual): 185 min. `sims` (240 min, manual) is excluded.

Top 5 contributors (share of 12,973 s):

| Rank | Target | Measured | Share |
|---|---|---|---|
| 1 | film | 6468 s (S:30) | 49.9 % |
| 2 | gate_build | 3519 s (S:40) | 27.1 % |
| 3 | gate_cad | 850 s (S:45) | 6.6 % |
| 4 | gate_glb | 836 s (S:50) | 6.4 % |
| 5 | drawings | 400 s (S:20) | 3.1 % |

Top 5 together: 93.1 %.

Film cross-check: `.refresh_work/log_film.txt:103` says "total 107.7 min", and `log_film.txt:104` gives the TIMING JSON with `"seconds": 6462.3`. An earlier render (`mechanism/out/AM084_data/render_build.log:93`) says "total 81.9 min" for 67 steps, a different design. The first line of `log_film.txt:3` reads "976.9 s (16.3 min)"; what it measures is not stated in the log, so it is not used here.

Stated vs measured (minutes): film 80 vs 107.8; gate_build 35 vs 58.7; gate_cad 18 vs 14.2; gate_glb 10 vs 13.9; glb 4 vs 5.9; drawings 12 vs 6.7; step 12 vs 2.5; ga_sheet 2 vs 5.1; viewer_data 3 vs 0.3. The estimates are not calibrated.

Critical path through `after` (serial lower bound for wall time if everything else is parallel): gate_cad 850 s, gate_build 3519 s, film 6468 s, explorer 45 s = 10,882 s = 181.4 min. This ignores CPU sharing: the film runs 3 workers (`log_film.txt:104`, "workers":3).

## 4. Gaps against the required behaviour

| Required | Status in refresh.py | Gap (cite) | Smallest change inside refresh.py |
|---|---|---|---|
| Content-hash inputs | Present (R:126-139) | Comment and whitespace edits re-trigger (R:136-137). Git-ignored inputs are not hashed (R:116). | Optional: for .py inputs, strip comments with `tokenize` before hashing (stdlib, about 8 lines in `digest`). Git-ignored inputs: none needed unless an input is ignored. |
| Cached results reused when inputs are unchanged | Present for targets (R:214-216) | Outputs are never checked. A deleted or hand-edited output passes `--check`. `--accept` records a hash without checking outputs (R:191-195). | Add `outs=[globs]` per target. In `stale()` (R:165-174), also flag a target when `files_for(outs)` is empty. About 4 lines. |
| Never reuse stale results | Partly | (a) `todo` is a snapshot (R:198, R:215). A target whose input is rewritten by an upstream target in the same run is not run. Evidence: `T109_data/refresh_am098b.log:11` ends "still stale: film, sims". (b) Re-hash after the run (R:236-238) records as current any target whose inputs changed later in the run; the comment at R:234 names the film publish touching app.html, but `publish_assets.py` and `render_build_a.py` contain no app.html reference (grep), so that example is unverified. (c) Exit 0 with stale targets left (R:239-241). (d) `--accept all` includes `sims` (R:192). | In the loop (R:214-216) replace the snapshot by `if digest(n) == st.get(n, {}).get('hash') and n not in todo: continue`, or recompute with `stale(st)` per iteration. Change R:241 to `return 0 if not left else 1`. Restrict `--accept all` to non-manual targets (R:192). |
| Downstream propagation (docstring claim, R:13) | Not met | A CAD edit does not mark `replays`, `status`, `bibliography`, `explorer` or `proofs` stale in the same check, because `stale()` ignores `after` (R:165-174). `replays` lists no CAD input (R:101). | In `stale()`, iterate `order()` and mark `n` stale if any name in `TARGETS[n].get('after', [])` is stale. About 3 lines. This also cures gap (a) for the check, but not the run snapshot. |
| Undeclared input | Found | `step` reads `site/data/viewer-data.json` (R:72) but declares only `concept-a.glb` (R:71) and `after` gate_glb (R:71). Changes to viewer-data.json do not re-run `step`. | Add `SITE + '/data/viewer-data.json'` to `step` inputs (R:71) and `viewer_data` to its `after`. |
| Quick check vs full validation | Partly: `--check` is quick (R:4, R:201-211) | No named subsets. Gates (gate_cad, gate_build, gate_glb) are ordinary targets (R:55-63). | Add `GROUPS = {'gates': [...], 'quick': [...]}` and expand `--only` names through it at R:199-200. About 5 lines. |
| Parallel execution | None: serial loop (R:214-233) | Independent targets are not run together. | Run each wave with `concurrent.futures.ThreadPoolExecutor` (stdlib), with a lock for app.html writers (section 5). About 25 lines. |
| Full-regeneration switch | None | Only `--only` (R:182, R:199-200) and the normal stale run. | `ap.add_argument('--force', action='store_true')`; at R:198 set `todo = {n: (digest(n), 'forced') for n in TARGETS}` when set. Manual targets still skip (R:218). 2 lines. |
| Benchmark mode | None | Only the last `how` value is kept (R:231), with no per-command time. `RUN` prints stated est (R:221). | Time each command in the loop (R:225-226) and append seconds to `how`. Add `--bench` to print `est` against the stored `how` for each target (read-only). About 8 lines. |
| `--only` with unknown name | Code reading | `digest(n)` indexes `TARGETS[n]` (R:129) and R:200 calls it for each name; an unknown name raises KeyError. Not run. | Validate names against `TARGETS` at R:199. 1 line. |

## 5. Parallel safety

Writers of `site/app.html` (verified by grep): proofs (make_proof_embed.py:113), drawings (make_drawing_gallery.py:76, 84), ga_sheet (make_sheet_a.py:294, 298), build_guide (make_build_guide.py:263), status (sync_status_a.py:146), bibliography (make_bibliography.py:582, 595). explorer also rewrites Explorer source files (cache_tags.py:34, 57). The rule that app.html generators must not run in parallel is recorded in `docs/session-state.md:83`; the code above matches it.

Independent of each other given `after` (declared inputs; output paths as found above):

- Wave 1 (no deps): cad_mass (writes sitl/cad_mass.json, cad_mass.py:60); gate_cad (collide_a.py:60, 82).
- Wave 2 (after gate_cad): gate_build; wire_table. Output paths of `a_assembly.py` (30-33) and `exposed_wire_table.py` (68) were not traced to the directory level; confirm before parallel runs.
- Wave 3: glb (after gate_build; writes W/glb, site/data, site/assets/concept-a.glb); film (after gate_build; writes showcase animation and renders, plus site assets). The film is the critical path (section 3).
- Wave 4: gate_glb (after glb); viewer_data (after glb and proofs; writes site/data and W/merge); step (after gate_glb; needs the section 4 fix first).
- Serial lane (all app.html writers, one at a time): proofs, drawings, ga_sheet, build_guide, status, bibliography, explorer last.

Do not run the film in parallel with `render_drawing.py` (ga_sheet), since both use Blender. Not checked: CPU contention on this PC.

## Sources opened (local files only; no URLs used)

- `tools/refresh.py` (full, 246 lines).
- `tools/refresh_stamps.json` (full, 92 lines).
- `docs/reference/agent-standard/LOCAL.md` (full).
- `CLAUDE.md` (in project context; the EXPOSED-WIRING path).
- Command outputs: `python -I tools/refresh.py --list`, `--check` (exit 1, one stale target), `--dry-run` (exit 0).
- Logs: `redesign/.refresh_work/log_film.txt`, `log_gate_build.txt`, `log_drawings.txt` (listed, read in part); `redesign/qp/A/mechanism/out/T109_data/refresh_am098b.log`, `refresh_am099.log`, `refresh_d269.log`, `refresh_run1.log`; `redesign/qp/A/mechanism/out/T114_data/refresh_d271.log`; `D272_sims/refresh_replays.log`, `refresh_accept.log`; `redesign/qp/A/mechanism/out/AM084_data/render_build.log` (lines 3, 93, 95).
- Scripts grepped for write paths and app.html references: `redesign/qp/A/cad/collide_a.py`, `a_assembly.py`, `collide_glb_a.py`, `exposed_wire_table.py`, `viewer_data_a.py`, `parts_links_a.py`; `redesign/qp/A/sitl/cad_mass.py`; `redesign/site/sync_status_a.py`, `make_build_guide.py`, `make_proof_embed.py`, `make_drawing_gallery.py`, `make_index.py`, `make_sims_view.py`, `make_replays_view.py`; `redesign/showcase/concept-a/publish_assets.py`, `make_sheet_a.py`; `tools/make_bibliography.py`, `tools/cache_tags.py`; `tools/refresh.py` `TARGETS` also read.
- `.githooks/pre-push` (warns only, exits 0; runs `--check`).
- `docs/session-state.md:83` (app.html generators rule).
- `.gitignore:164` (`redesign/.refresh_work/` is ignored).


## T-125 benchmark (2026-12-04)

Scope: tools/refresh.py made dependency-aware; tools/test_refresh.py; tools/cad_fingerprint.py (new); tools/refresh_stamps.json migrated. No heavy target was run. Only `fingerprint` (8 s) was built, plus `--check`, `--dry-run`, `--bench`, `--list`.

### Implemented, by part

Part A (all 8 items, tested on toy targets): downstream propagation (`after`, with `soft` for order-only deps); per-target re-evaluation during the run and non-zero exit when a non-manual target is left stale; `outs` globs (filled for 17 real targets; stale if one matches nothing); `--force`, named groups (`quick`, `gates`, `heavy`, `full`) with `--only`, new `--quick`; an unknown `--only` name is exit 2 with a message; `--accept all` skips manual targets; `step` now declares viewer-data.json and follows viewer_data; tokenize-normalised .py hashing (raw bytes if tokenize fails); per-command seconds, last-5 history and `secs` in the stamp, `--bench`, and a predicted wall time for `--jobs 1/2/4` (list scheduling on measured durations); `--jobs N` with an `app_html` lock (proofs, drawings, ga_sheet, build_guide, status, bibliography, explorer) and a `blender` lock (glb, ga_sheet, film, step); a failure stops its downstream only (with `--jobs 1` it stops the whole run, as before). Not modelled: CPU sharing between concurrent targets. The gates also use Blender but are not under the `blender` lock (the brief listed four targets).

Part B (implemented): `tools/cad_fingerprint.py` builds the model once with the stub backend (the call collide_a.py and cad_mass.py make; no Blender): 8-15 s, deterministic across processes (two runs byte-identical, 136 parts). It writes redesign/.refresh_work/fingerprint.json: four digests (geometry, appearance, properties, constants) and per part its geometry / appearance / properties digests, volume_mm3, bbox, centroid and matrix. Two digests were not enough, so there are four, from evidence: drawings read `mass_g` and `material` (compose_drawings.py:598, 713; core_hand.py:457); cad_mass, the build guide, the film and make_sheet_a.py import a_model constants directly; the GLB carries name / material / mass as node extras (export_glb.py:9). No gate script reads rgb, material or mass (grep of collide.py, a_collide_blender.py, a_assembly*.py, collide_glb_a*.py, exposed_wire_table.py). Dependencies now: gate_cad, gate_build, gate_glb, wire_table on geometry only; glb on geometry + appearance + properties; cad_mass, drawings, build_guide on geometry + properties + constants; viewer_data, ga_sheet, film on all four; step on geometry + viewer-data.json. Gate-to-downstream and fingerprint deps are `soft` (a gate produces a verdict, not data a later target reads). Undeclared inputs found on the way: wire_table reads out/wire_inventory.json; glb, film, ga_sheet and drawings now list the exporter and helper scripts they run. `--check` / `--dry-run` compute the fingerprint live (read only, about 15 s) when CAD sources changed and the fingerprint is not rebuilt, so the cutoff shows before anything runs. Known limit: logic of an amodel helper function that no build_* function calls is covered only through the constants digest (values), not its source text; if such a helper appears, add its file to that target's inputs.

Part C (report only, nothing implemented). `render_build_a.py` (lines 3354-3360) deletes all earlier map_*.json on a full render and renders every distinct picture (log_film.txt: 23,444 frames, 10,055 distinct pictures rendered, 107.7 min, 3 workers). Raw frames are kept per picture in `--work`, not per step or stage. `--skip-render` reuses the raw frames in `--work` and redoes only the overlay and encode. An incremental mode already exists: `--changed-from OLD_SHOT_LIST` (film_incremental, line 3132, T-030-N) renders only frames that differ from an earlier film, into new `n_<frame>.png` files, and writes one consolidated map for a later `--skip-render` run. It compares shot lists (camera and step data), which hold no part geometry or colour, so a part edit is not seen. Smallest change that would work (about 40-60 lines, but it cannot be tested without rendering, so not done): store the per-part fingerprint with each film, add a per-step key = sha256(step definition + geometry / appearance digests of every part visible at that step + renderer hash) to the shot list, and run `--changed-from` against the old key table so only steps with a changed key re-render. Visible parts accumulate (every later step shows the earlier parts), so one changed early part invalidates all later steps; the saving is large only for edits to late-placed parts (avionics, harness, fin, landing).

### Test output

`python -I -m unittest tools/test_refresh.py` cannot work: with `-I` the current directory is not on sys.path, so unittest cannot import `tools.test_refresh` ("No module named 'tools'", Python 3.14); this is interpreter behaviour, not fixable in the test file. Working commands: `python -I -m unittest discover -s tools -p test_refresh.py -v` (output below, 5 consecutive green runs) and `python -m unittest tools/test_refresh.py -v` (no -I).

```
test_stale_fingerprint_is_resolved_live_for_check (test_refresh.TestFingerprintTokens.test_stale_fingerprint_is_resolved_live_for_check)
cad.txt moves the fingerprint target's input; the live extractor says only appearance changed -> the gate stays current. ... ok
test_token_input_follows_only_its_own_digest (test_refresh.TestFingerprintTokens.test_token_input_follows_only_its_own_digest) ... ok
test_dependencies_are_respected_with_jobs (test_refresh.TestJobs.test_dependencies_are_respected_with_jobs) ... ok
test_failure_stops_downstream_only (test_refresh.TestJobs.test_failure_stops_downstream_only) ... ok
test_lock_prevents_overlap_and_unlocked_targets_do_overlap (test_refresh.TestJobs.test_lock_prevents_overlap_and_unlocked_targets_do_overlap) ... ok
test_real_targets_declare_the_app_html_and_blender_locks (test_refresh.TestJobs.test_real_targets_declare_the_app_html_and_blender_locks) ... ok
test_single_job_stops_at_the_first_failure (test_refresh.TestJobs.test_single_job_stops_at_the_first_failure) ... ok
test_comment_and_whitespace_edits_do_not_change_the_hash (test_refresh.TestNormalisation.test_comment_and_whitespace_edits_do_not_change_the_hash) ... ok
test_indent_width_is_not_a_change_but_structure_is (test_refresh.TestNormalisation.test_indent_width_is_not_a_change_but_structure_is) ... ok
test_non_python_files_keep_raw_hash_with_crlf_normalised (test_refresh.TestNormalisation.test_non_python_files_keep_raw_hash_with_crlf_normalised) ... ok
test_real_code_change_changes_the_hash (test_refresh.TestNormalisation.test_real_code_change_changes_the_hash) ... ok
test_string_content_is_not_a_comment (test_refresh.TestNormalisation.test_string_content_is_not_a_comment) ... ok
test_tokenize_failure_falls_back_to_raw_bytes (test_refresh.TestNormalisation.test_tokenize_failure_falls_back_to_raw_bytes) ... ok
test_declared_outs_missing_means_stale (test_refresh.TestOuts.test_declared_outs_missing_means_stale) ... ok
test_every_real_target_with_outs_uses_a_string_list (test_refresh.TestOuts.test_every_real_target_with_outs_uses_a_string_list) ... ok
test_outs_are_found_even_when_untracked_or_ignored (test_refresh.TestOuts.test_outs_are_found_even_when_untracked_or_ignored) ... ok
test_downstream_stale_when_after_target_stale (test_refresh.TestPropagation.test_downstream_stale_when_after_target_stale) ... ok
test_soft_dependency_orders_but_does_not_propagate (test_refresh.TestPropagation.test_soft_dependency_orders_but_does_not_propagate) ... ok
test_stale_manual_target_blocks_downstream_run (test_refresh.TestPropagation.test_stale_manual_target_blocks_downstream_run) ... ok
test_clean_run_returns_zero (test_refresh.TestRunLoop.test_clean_run_returns_zero) ... ok
test_exit_non_zero_when_something_is_left_stale (test_refresh.TestRunLoop.test_exit_non_zero_when_something_is_left_stale) ... ok
test_target_whose_input_is_rewritten_upstream_in_the_same_run_is_built (test_refresh.TestRunLoop.test_target_whose_input_is_rewritten_upstream_in_the_same_run_is_built) ... ok
test_accept_all_excludes_manual_targets (test_refresh.TestSelection.test_accept_all_excludes_manual_targets) ... ok
test_docstring_documents_force_quick_and_groups (test_refresh.TestSelection.test_docstring_documents_force_quick_and_groups) ... ok
test_force_rebuilds_everything_non_manual (test_refresh.TestSelection.test_force_rebuilds_everything_non_manual) ... ok
test_only_accepts_a_group_name_and_force_semantics (test_refresh.TestSelection.test_only_accepts_a_group_name_and_force_semantics) ... ok
test_quick_force_rebuilds_the_quick_group (test_refresh.TestSelection.test_quick_force_rebuilds_the_quick_group) ... ok
test_quick_runs_only_the_quick_group (test_refresh.TestSelection.test_quick_runs_only_the_quick_group) ... ok
test_unknown_only_name_is_a_clear_error (test_refresh.TestSelection.test_unknown_only_name_is_a_clear_error) ... ok
test_up_to_date_run_builds_nothing (test_refresh.TestSelection.test_up_to_date_run_builds_nothing) ... ok
test_bench_prints_est_measured_and_predicted_time (test_refresh.TestTiming.test_bench_prints_est_measured_and_predicted_time) ... ok
test_predicted_wall_time_depends_on_jobs_and_locks (test_refresh.TestTiming.test_predicted_wall_time_depends_on_jobs_and_locks) ... ok
test_stamp_stores_command_times_and_a_history_of_five (test_refresh.TestTiming.test_stamp_stores_command_times_and_a_history_of_five) ... ok

----------------------------------------------------------------------
Ran 33 tests in 4.077s

OK
```

### Stamp migration

The old scheme (HEAD code, HEAD stamps) was run first; new hashes were written only for targets it called current, keeping `at` and `how`; stale ones kept their old hash, so they stay stale. At that moment the old scheme said stale: bibliography, build_guide, proofs, status (other agents were editing the build guide generator, claims, params and ledger). All other targets, including gate_cad, gate_build, gate_glb, film and sims, were migrated and are current. `fingerprint` was built (8 s). The first `--check` of this task already showed `status` stale besides `bibliography` (docs/task-ledger.md modified by another agent).

### Before / after, four changes

Method: make the edit, run `--dry-run`, revert (file restored byte for byte; `git diff` afterwards shows nothing of mine in amodel/, model/ or docs/reference/; BOM-A.csv shows only another agent's T-123c note edits, P01 is still 22.99). BEFORE = HEAD refresh.py from a temp copy with HEAD stamps, time = sum of measured seconds of its stale list. AFTER = new refresh.py, from the stamps' measured durations. All times are PREDICTED, not run. Other agents changed inputs during the benchmark (params-A.json, exposed_wire_table.py, BOM notes), so each row lists the targets added by the edit relative to a baseline taken just before it.

| Change | BEFORE: added by the edit (old code) | BEFORE predicted | AFTER: added by the edit (new code) | AFTER predicted, --jobs 1 / 2 |
|---|---|---|---|---|
| 1 part colour (PWR-001 rgb 0.6 to 0.7, electrical.py) | cad_mass, gate_cad, gate_build, glb, gate_glb, wire_table, drawings, film | 213.0 min (whole stale set) | fingerprint, glb, film | 120.2 / 119.7 min (whole stale set; film is 107.8 of it) |
| 2 BOM price (P01 22.99 to 23.99) | none beyond baseline (proofs, viewer_data, build_guide, ga_sheet already stale) | 5.7 min | none beyond baseline (explorer is in the set by propagation) | 6.4 / 6.1 min |
| 3 wing dimension (chord 0.245 to 0.246 m, common.py) | cad_mass, gate_cad, gate_build, glb, gate_glb, wire_table, drawings, film | 213.0 min | fingerprint, cad_mass, gate_cad, gate_build, glb, gate_glb, step, drawings, film (wire_table already stale from another agent) | 216.3 / 195.4 min |
| 4 docs/*.md (REVIEW-STYLE.md, one line) | none beyond baseline (bibliography already stale) | 5.7 min | none beyond baseline | 6.4 / 6.1 min |

Reading: a colour edit no longer re-runs the three 3-D gates (gate_cad 14.2 min, gate_build 58.6 min, gate_glb 13.9 min, 86.7 min together), drawings, cad_mass or step; the 108 min film is the remaining cost (Part C). A dimension edit still stales everything, correctly; `step` is newly included because it follows geometry. Rows 2 and 4 are masked by targets other agents had already made stale, so no added target shows in either scheme.

Full run (all 18 non-manual targets, `--force --dry-run`, measured durations): 216.4 min with `--jobs 1`, 195.4 min with `--jobs 2` (predicted, not run). The critical path fingerprint, gate_cad, gate_build, film, explorer is about 181 min, and the Blender lock serialises glb, ga_sheet, film and step, so two jobs save 21 min.

### Open items

- Current `--check`: wire_table, proofs, viewer_data, build_guide, ga_sheet, status, bibliography, explorer are stale from other agents' legitimate edits (exposed_wire_table.py, claims, make_build_guide_a.py, params-A.json, ledger). gate_cad, gate_build, gate_glb, film, glb, step, drawings, cad_mass are current.
- Part C not implemented (cannot be tested without rendering).
- `--jobs 2` has not been run on real targets.
