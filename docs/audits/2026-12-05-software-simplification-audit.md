# T-131b: software and simplification audit, AM-111 program (2026-12-05)

Reviewer (fresh, opus). Read-only except this file. Scope: software changed since `3fdc4c1b`
(`git diff --stat 3fdc4c1b..HEAD -- tools redesign/qp/A/*.py redesign/qp/A/proofs redesign/qp/A/sitl/fu_cage.py`)
plus uncommitted changes. `tools/ledger_audit.py` has not changed since `3fdc4c1b` (empty diff), so it is out of scope.

**Verdict: FAIL for `tools/refresh.py`.** Two critical defects let it report a stale output, or a gate that was never
run on the current geometry, as current. That breaks AM-111 s7: "Never reuse stale simulation results when relevant
inputs have changed." The other files PASS with minor findings. The simplification audit found about 60 lines that can
go with low risk. The larger gains come from fixing the target table, not from deleting code.

Criteria (LOCAL.md maps `standards/` to these):
- AM-111 s14 (`docs/spec-amendments.md`). Software audit: "architecture, bugs, redundancy, performance, integration,
  and maintainability". Simplification audit: "whether anything newly generated can be removed, consolidated, or simplified".
- AM-111 s7 (regeneration): dependency tracking, input hashing, "never reuse stale ... results", a complete
  regeneration kept, quick checks kept separate.
- AM-111 s8 (cleanup): duplicates, generated artifacts, "do not add an elaborate cleanup framework".
- CLAUDE.md hard constraints (the 3-D gates).
- The standing rule on film re-render (AM-111 relation line, `docs/spec-amendments.md`:1597).

## 1. Automated validators (run first)

| Validator | Result |
|---|---|
| `cd tools && python -I test_refresh.py` | `Ran 33 tests in 4.566s OK` |
| `python -I -m unittest tools/test_refresh.py` (the command in the test file's docstring) | **ERROR**: `ModuleNotFoundError: No module named 'tools'` (finding m1) |
| `python -I tools/refresh.py --check` (read only) | 14 stale, including `film` (107.8 min) and `sims` (manual) after the uncommitted `wing.py` edit; exit 1 |
| `python -I tools/ledger_audit.py`, `run_all.py`, the 3-D gates | **not run**, by the brief: a `refresh.py --jobs 2 --only ...` run with the gates was in progress (PID 40852; `a_assembly.py` and Blender were running) |

These findings were reproduced with throwaway tests in the session scratchpad, not in the repo. The tests use the
repo's own `test_refresh.Base` toy harness:

| Test | Scenario | Observed |
|---|---|---|
| A | `ok_codes=(0, 1)`; the second command writes `out.txt`, then raises (a traceback exits 1) | `rc 0`, stamped, `--check` exit 0 |
| B | The command copies `in.txt` (v1) to `out.txt`, then `in.txt` is edited to v2 during the run | `out=v1 in=v2`, `--check` exit 0 |
| C | `sims` (manual) is stale and `explorer`'s own input also changed | explorer not run: "a target it follows failed or was not run" |
| D | Every `save()` write raises `OSError 22` | stamps file left at **0 bytes** |

## 2. Findings

### Critical

**C1. `ok_codes` accepts a crash in any command of the target, not only the expected exit 1.** Test A reproduces it.
- Where: `tools/refresh.py:143` (proofs) and `:125` (viewer_data); applied per command at `:456`.
- What the code does: `ok_codes=(0, 1)` is meant for two commands, `run_all.py` (strict FAILs) and `merge_check.py`
  (mass-gate miss). It is checked against every command of the target.
- Why exit 1 is a problem: Python exits 1 on any uncaught exception.
- Failing scenario: `render_readable_a.py` or `make_proof_embed.py` raises after a partial write. Proofs is then stamped
  current, and READABLE.md and the Explorer proof cards are stale but reported current. The same holds for
  `parts_links_a.py` and `viewer_data_a.py` in viewer_data.
- Fix: put the exit codes on the command, for example `cmds=[(py(run_all), (0, 1)), py(render), py(embed)]`. Better:
  have `run_all.py` and `merge_check.py` exit with a dedicated code (for example 3) for a "reported FAIL", and accept
  only that.
- Related: the merge_check justification ("known mass-gate miss") no longer applies, because mass is not a gate
  (AM-103, D-273). Check whether merge_check still exits 1 at all.

**C2. The stamp hash is taken after the run, so an input edited during a run is recorded as built or passed.** Test B
reproduces it.
- Where: `tools/refresh.py:459-463`. `digest(n, st)` is computed after the commands finish, including the live
  fingerprint (`fp_digests`, `:263-273`).
- Failing scenario: a CAD file (`amodel/*.py`) is edited during the 34-minute `gate_build`. The gate checked the old
  geometry, but the stamp holds the new geometry digest, so `--check` reports the gate current for a geometry it never
  saw.
- This is live today. T-134 is editing CGE-003 cup geometry in Blender (process list, 2026-12-05) while the gate
  refresh runs, and `amodel/wing.py` is modified and uncommitted.
- The same race applies with `--jobs 2` between targets that write each other's inputs without an `after` edge. For
  example, `wire_table` (no app_html lock) writes `EXPOSED-WIRING.md`, which is an input of `bibliography` through
  `A/**/*.md`.
- Fix: compute the digest before the commands run and stamp that value. Today the hash is taken afterwards so that
  targets that rewrite their own inputs can settle (`explorer`: `app.html` through `cache_tags.py`; `bibliography`:
  `docs/BIBLIOGRAPHY.md` sits inside `docs/**/*.md`). Handle those cases instead by taking each target's own `outs`
  out of its input set. If you keep the post-run hash, compare the two digests and do not stamp when they differ.
  Either way, add a test.

### Major

**M1. `replays` writes `site/app.html` but does not hold the `app_html` lock.**
- Where: `tools/refresh.py:189`. `redesign/site/make_sims_view.py:1-7,288` injects the Simulations view into `app.html`.
- Failing scenario: with `--jobs 2`, `replays` and `status` (or `proofs`) read and rewrite `app.html` at the same time.
  One block is lost, but both targets are stamped.
- The test `test_real_targets_declare_the_app_html_and_blender_locks` lists only the known writers, so it does not
  catch this.
- Fix: add `replays` to `LOCKS['app_html']`. Better: build the lock list by grepping the scripts that write `app.html`
  (the writer list is in section 3).

**M2. The film is not a manual target, so the default run renders it (about 108 minutes).**
- Where: `tools/refresh.py:159-163`. The docstring (`:5`) says the default run includes the film, and the pre-push
  hook (`.githooks/pre-push`) tells the user to run `python -I tools/refresh.py`.
- The standing rule is no film re-render until Dillon says go (`docs/spec-amendments.md`:1597, memory "film fix queue").
- `--check` reports the film stale right now, so a plain `refresh.py` would render it. The current refresh avoided
  this only because the conductor listed targets by hand with `--only`.
- Fix: set `manual=True` on the film, as for `sims`, or add a `film` opt-in flag. Keep `--only film` as the
  deliberate path.

**M3. Inputs the film and the build guide read are not declared, so their outputs can be reported current after those
inputs change.**
- `build_guide` (`:147-148`) does not declare `BOM-A.csv`, which `make_build_guide_a.py:29` reads for ship_group, item
  and qty (T-123b made the tube sizes and quantities come from it). It also does not declare
  `drawings/out/links.json` (`:197`).
  - Failing scenario: change a BOM qty or tube item. `--check` says the build guide is current while it prints the old
    quantity.
- `film` (`:159-160`) does not declare these files, which `render_build_a.py` reads: `params-A.json` (`:332`),
  `sitl/cad_mass.json` (`:551`), `cad/out/wire_inventory.json` (`:179`), `mechanism/out/linkage_kinematics.csv`
  (`:458`), `T101_results.json` (`:661`), the SITL `case.fwd.csv` (`:542`), `structures/fea_arm.py` read as text
  (`:609`), and `secure_a.py` (imported at `:213`; build_guide lists it, the film does not).
- Fix: declare them. Add one test that runs each real generator with an audit hook (`sys.addaudithook` on `open`) or
  greps its `open(` and `import` calls, and asserts that each file read is covered by the target's inputs.

**M4. Comment-insensitive hashing hides citation edits from the bibliography.**
- Where: `tools/refresh.py:249-251` and `:171`.
- `make_bibliography.py` scans `.py` files for URLs line by line (`TEXT_EXT` includes `.py`, `:16`), so a citation
  written in a comment is an input.
- Failing scenario: add `# https://vendor/datasheet` to `amodel/wing.py`. The bibliography target hash does not move,
  so `docs/BIBLIOGRAPHY.md` is reported current without the new source.
- Fix: a per-target `raw=True` option that hashes raw bytes. It is about 3 lines, and bibliography is the only user.
- The bibliography also has undeclared inputs. `make_bibliography.py:79-95` (`in_scope`) also reads:
  - `redesign/qp/A/**/claims*.json` and `params*.json` (the proof outputs and `params-A.json`);
  - `redesign/site/*.py` and `redesign/site/app.html`;
  - every text extension under `docs/`, for example `.py`, `.txt`, `.html` and `.yml`.

  None of these is in the target's inputs (`refresh.py:171`). Declare them.
- The same applies to `render_build_a.py:609`, which reads `fea_arm.py` as text, if that function parses comments
  (not checked).

**M5. The digest includes machine-specific absolute paths.**
- Where: `tools/refresh.py:283`. It hashes `t['cmds']`, which contain `sys.executable`, `BLENDER` (default
  `C:/Users/dillo/...`, `:65`), the absolute `W` work path (`:70`) and `os.path.join(ROOT, ...)` (ga_sheet, `:156`).
- Failing scenario: a teammate's clone at another path, or another interpreter, makes every target stale. Two
  interpreters were seen running today: the WindowsApps launcher `python.exe` and `pythoncore-3.14`. The tracked
  `tools/refresh_stamps.json` is then useless off this PC, and the pre-push hook always warns.
- Fix: before hashing, replace `PY`, `BLENDER`, `ROOT` and `WORK` with placeholders.

**M6. A stale manual target blocks a downstream target whose own inputs changed.** Test C reproduces it.
- Where: `tools/refresh.py:503-517`. `explorer` follows `replays` (hard), and `replays` follows `sims` (manual).
- `sims` lists `sitl/cad_mass.json` as an input (`:164`), so every mass change makes it stale.
- Failing scenario: any mass change, then a full run. It never rebuilds `index.html` from the new `app.html`, and it
  prints a misleading reason ("a target it follows failed or was not run").
- Fix: block only when the target's own reason is `downstream of stale <manual>`. If its own inputs changed, run it.
  Alternatively, make `explorer`'s edge to `replays` soft.

**M7. `save()` truncates the stamps file before writing, and a failure leaves an empty file.** Test D reproduces it.
- Where: `tools/refresh.py:318-329`. `open(STAMPS, 'w')` truncates, then `write` fails.
- After 6 attempts the file is 0 bytes and the next `load()` raises `JSONDecodeError`. Every invocation then crashes,
  including `--check` and the pre-push hook, and after a reset every stamp is lost (an 80+ minute rebuild).
- The exception also escapes `run_target` in a worker thread, so `fu.result()` (`:532`) aborts the whole run with a
  traceback.
- Fix: write to `STAMPS + '.tmp'`, then `os.replace` inside the retry loop. Catch errors in `run_target` and report a
  FAIL.

### Minor

- **m1.** `tools/test_refresh.py:3` documents `python -I -m unittest tools/test_refresh.py`, which fails
  (`ModuleNotFoundError`). `cd tools && python -I test_refresh.py` works. Fix the docstring.
- **m2.** `refresh.py:205` ignores the `git ls-files` return code. If git fails (for example the safe.directory error),
  the file list is empty and digests silently cover no files. Today this fails safe, because everything goes stale.
  After an `--accept all` in that state, later edits would be invisible. Raise when the return code is not 0.
- **m3.** `outs` only checks that the output exists (`:342-344`). A command that exits 0 without writing is stamped.
  This is acceptable as a documented limit; consider comparing the output's mtime with the run start.
- **m4.** `refresh.py:271`: when the live fingerprint fails, its stderr is discarded. `--check` then shows "inputs
  changed" with no reason. Print the first error line.
- **m5.** `--only` runs a target without the gates it follows (`:605-606`), contrary to the docstring's "nothing is
  published from a design that fails it" (`:21`). This is documented as forced, but say plainly in the docstring that
  `--only drawings` skips the gates.
- **m6.** `sitl/fu_cage.py:32-36`: `ap_notch_q` has no branch for `f <= bw/2` (ArduPilot `NotchFilter.cpp` sets
  `Q = 0`). With such a value Python raises a math domain error or `ZeroDivisionError`. The current values
  (120 / 40) do not hit it.
  - The formula itself is correct. Q(120, 40) = 2.727, which matches "firmware Q 2.73". The analog notch form at `:118`
    with depth A² = 10^(−ATT/20) matches the ArduPilot biquad (traced by hand; I did not re-fetch the URL).
- **m7.** `fu_cage.py:38-42`: `A_PARAM_D191` now holds the D-274 values and `A_PARAM_D274` is an alias of the same
  dict. `t133_filt.py:45,73` `.clear()`s and `.update()`s it in place, which also changes `A_PARAM_D274` in that
  process. Readers of the record correctly use `A_PARAM_D191_ORIG` (`t089_gm.py:69`, `t091_lib.py:134`,
  `t115_lib.py:119`). The names mislead; see simplification S5.
- **m8.** `make_build_guide_a.py`:
  - Lines 369-374 (`pins`, `PINC_L`, `cage`, `cm`, `cage_txt`) are computed and never used.
  - The `FIX` loop (`:375-381`) runs over an empty list.
  - The generated text hard-codes values that drift. The weigh-in item says "1.934 kg EST", but the CG item two lines
    later still says "270 g pack in a 1.918 kg aircraft; predicted CG 26.87 mm". CLAUDE.md gives the flying CG as
    about 27.8 mm.
  - Neither the generator nor `check_build_guide_stock.py` catches this. Engineering content: hand to the engineering
    audit.
- **m9.** `check_build_guide_stock.py`:
  - Line 31 exempts `'16x14'` with no reason given.
  - Line 29 tests membership in `str(list)`.
  - `int(r['qty'])` (`:15,43`) would raise on a fractional BOM qty. All are integers today (checked).
  - Since T-123b the guide derives sizes from the same CAD constants and BOM, so checks (a), (c) and (d) mostly
    re-verify the generator against its own source.
  - The checker is not run by refresh, a hook or any test (grep found no caller).
- **m10.** `mfg_strategy_build.py` and `check_mfg_strategy.py`:
  - They are not a refresh target, so `out/mfg_strategy.json` does not follow a BOM edit until someone runs them by hand.
  - The event costs (`:89-95`: 9.40, 14.50, 27.46, 45.00, 6.46, 20.20, 12.26) duplicate BOM unit prices as literals.
    They all match BOM-A.csv today (checked), but they will drift.
  - The checker validates the JSON's totals and fields against the BOM but not the literal event prices.
- **m11.** `davinci_native_probe.py:54-65`: `FIVE` is written and never read. `call()` already stops after 3 attempts.
- **m12.** `refresh.py:408,432`: `done` in `predict()` is never read. `dur()` (`:395-400`) still parses the legacy
  `how='built N s'` text.

## 3. Answers to the brief's specific questions (refresh.py)

| Question | Answer |
|---|---|
| Input hash before vs after a long run | After (C2): a mid-run edit is stamped current. |
| Comment-insensitive hashing hiding a string change | No for code: STRING tokens, docstrings and f-string parts are kept (`:239`; `test_string_content_is_not_a_comment`). Yes for consumers that read comments as data (M4). |
| Fingerprint early cutoff hiding a text-only change | Through the fingerprint, no: names and notes go to `@properties`, and `a_model` constants go to `@constants`. Text the film and guide read from undeclared files is hidden (M3). |
| `--only` skipping a dependency | Yes, by design. Downstream staleness is still caught by input hashes, but the gates are skipped (m5). |
| Failure of one target leaving stamps for its dependents | Not through `after` edges (`:487`). It can happen through undeclared reads, in combination with C1 (a crash counted as success). |
| `save()` retry loop | Truncate-then-write; can leave an empty file (M7). |
| Parallel jobs and locks | `replays` is missing from `app_html` (M1). Locks are taken in sorted order, so no deadlock. The scheduler's `held` set and the `threading` locks are redundant (S2). |
| Manual targets run implicitly | `sims`: never (`:496-502`; forced excludes manual). `film`: yes, in every default or `--force` run (M2). |
| `--force` still complete | Yes for every non-manual target, film included (`:607-608`). `sims` is never run; that is documented. |

The `app_html` writers found by grep: `make_build_guide.py`, `make_drawing_gallery.py`, `make_index.py` (reads only),
`make_proof_embed.py`, `make_sims_view.py`, `sync_status_a.py`, `cache_tags.py`, `make_bibliography.py`,
`make_sheet_a.py`, `sync_bom_a.py` and `sync_bom_tab.py`. There is no BOM target at all: a BOM price edit refreshes
nothing in the BOM tab, which is partly against the AM-111 s7 example.

## 4. Other files

**DaVinci probe secrets (`tools/davinci_native_probe.py`): PASS.**
- The token comes from `davinci_import_a.load_key()`, which reads `DAVINCI_API_KEY` or the git-ignored `.env`
  (`davinci_import_a.py:24-26`), and is never printed.
- `LOG` stores only step, http and err (`davinci_import_a.py:58`).
- The data-plane token is used only in the request header (`:139`) and is not stored in `rec`. A grep for "token" in
  `docs/integration/davinci-native-probe.json` found 0 hits.
- Writes go only to the `native-probe-2026-12-04` scratch branch, which the script creates from main (`:91-93`). The
  snapshot branch is only read.
- No agent-message route is called. `tools/invoke` runs the Geometries tools directly, and `build` is a preview.
- Remaining risk: `:145` prints 400 characters of each server response. That is acceptable, since a build response
  carries no credential (not proven).

Windows paths and encoding:
- `refresh.py` opens files and runs git with `utf-8` and writes with `newline='\n'`. It normalises CRLF before
  hashing. OK.
- `mk_p3.py:4` opens the JSON without `encoding`, so on Python 3.14 Windows it uses the locale codec. That is safe
  only because `json.dump` writes ASCII. The same pattern is in `render_build_a.py:179,193,332` (outside scope).

**T-133 scripts (sample).**
- `t133_s13.py` documents and fixes the two T-123a model defects: the pack move counted twice, and the A_FC_SOFT mass
  counted twice (`MOUNT_LUMP` gate).
- The original `T115_data/t115_s13.py` still has both defects. It is a record, so do not edit it, but a rerun
  reproduces the bug (see S6).
- `mk_p3.py` computes the worst cases with max/min over both variants and both stops, as its docstring states.
- `t133_filt.py:18` keeps the old q = f/BW behind `T133_NOTCH_Q=fbw`, so the earlier records stay reproducible. Good.

## 5. Test gaps (33 tests, all pass in 4.5 s)

Most tests assert behaviour: run order, traces, exit codes, stamps, outs and locks overlapping in time. Three are
weak:
- `test_every_real_target_with_outs_uses_a_string_list` checks a type only.
- `test_docstring_documents_force_quick_and_groups` checks that words appear in the docstring.
- `test_real_targets_declare_the_app_html_and_blender_locks` checks a hand list that misses `replays`.

Untested:
1. `ok_codes`: a crash in the second command must fail (C1).
2. An input edited during a run must leave the target stale (C2).
3. `save()` failure: an atomic write, and the stamps file is still readable afterwards (M7).
4. A target whose own inputs are stale is not blocked by a stale manual upstream (M6).
5. Digest portability: the same tree with another `sys.executable` or ROOT gives the same digest (M5).
6. The real target table: every `after`, `soft` and lock name exists; the graph has no cycle; each generator's file
   reads are declared (M3); every `app.html` writer holds `app_html` (M1).
7. The film is not run by a default or `--force` run (M2, once fixed).
8. `--accept <group>` expands the group.
9. `--jobs 2` with a failure in a target that another target reads without an `after` edge.
10. `fp_digests` with a real failing `FP_CMD` (the tests set `FP_CMD=None`, so the live-compute subprocess path is
    tested only through a toy).
11. `ap_notch_q` against the firmware values (120 / 40 gives 2.727) and the `f <= bw/2` edge.
12. `check_build_guide_stock.py`, `check_mfg_strategy.py` and `mfg_strategy_build.py` have no tests and no caller.

## 6. Simplification (ranked by value)

| # | Proposal | Lines saved | Risk |
|---|---|---|---|
| S1 | Make the digest portable (M5), and either stop tracking `tools/refresh_stamps.json` or move its per-run noise (`at`, `secs`, `cmd_secs`, `history`) to an untracked file. The stamps were 261 changed lines in the program and are rewritten by every run. | ~260 lines of diff churn per run; 0 code | Low. Teammates keep valid stamps only after the M5 fix. |
| S2 | Remove one of the two lock mechanisms. The main-thread `held` set already stops two holders of a lock from starting together, so the `threading` locks in `run_target` (`:444-446,466-468`, `locks_rt` at `:476-479`) are redundant. | ~10 | Low. `test_lock_prevents_overlap...` covers it. |
| S3 | Delete the dead code in `make_build_guide_a.py:369-381` (`pins`, `PINC_L`, `cage`, `cm`, `cage_txt`, the empty `FIX` loop). | ~12 | None (git keeps it). |
| S4 | Fold `--bench` into `--dry-run`: both predict wall time and list the stale set. Drop the unused `done` set and the legacy `how` parsing in `dur()`. | ~20 | Low. Two tests to merge. |
| S5 | `fu_cage.py`: keep two names, `A_PARAM_D191` (the record) and `A_PARAM` (the current flight set). Drop `A_PARAM_D191_ORIG` and the `A_PARAM_D274` alias. The record readers (`t089_*`, `t091_lib`, `t115_lib`) and `t133_filt` need a one-word edit. | ~2, plus clarity | Medium: it touches record scripts. Skip if records must stay byte-identical. |
| S6 | Do not delete `T115_data/t115_s13.py` (a record). Add one header line saying it has the two T-123a defects and that `T133_data/t133_s13.py` is the fixed copy. | +1 | None |
| S7 | Replace the literal event prices in `mfg_strategy_build.py:89-95` with `L[i]['unit_cost']` multiples. Make `mfg` (build + check) one refresh target with inputs `BOM-A.csv`, `bom_a.py` and the two scripts, so there is one way to regenerate. | ~0; removes drift | Low |
| S8 | `check_build_guide_stock.py`: after T-123b, (a), (c) and (d) re-verify the generator against its own source. Keep only (b) and the hand-text checks, and run it as the last command of `build_guide`. Otherwise delete it. | ~25-61 | Low. It currently has no caller, so nothing depends on it. |
| S9 | `davinci_native_probe.py`: remove the `FIVE` dict. | ~4 | None. The probe is a T-124 record; keep the rest. |
| S10 | Bring the 45-line `refresh.py` docstring in line with its behaviour rather than shortening it. It is the only user documentation, and it is accurate except for the film (M2) and `--only` (m5). | 0 | None |

Do NOT simplify these:
- The tokenize-based comment-insensitive hashing. It keeps comment and doc edits from triggering a 34-minute gate,
  and it is tested. Exempt bibliography from it (M4); do not remove it.
- The fingerprint early cutoff (`@geometry` / `@appearance`). This is what AM-111 s7's "a colour change must not rerun
  physics" requires.
- `sims` as a manual target, the serial stop at the first failure, and `--force`.
- The T-133 evidence scripts. The four 18-line runners `t133_run*.py` are near copies, but they are the record of what
  was run (AM-111 s8: "do not delete historical engineering evidence").
- `A_PARAM_D191_ORIG` as a value (only its name, S5).
- The decimal arithmetic in `check_mfg_strategy.py`.

## 7. Verdict per file

| File | Verdict | Reason (criterion) |
|---|---|---|
| `tools/refresh.py` | **FAIL** | C1, C2: a stale output is reported current (AM-111 s7 "never reuse stale"). M1-M7. |
| `tools/test_refresh.py` | PASS with gaps | Tests assert behaviour, but none covers C1, C2 or M1-M7 (section 5). The documented run command is broken (m1). |
| `tools/cad_fingerprint.py` | PASS | Digests are order-stable, floats are rounded to 1e-9, the geometry/appearance/properties/constants split matches s7. Limit: `@constants` covers only `a_model`'s namespace. |
| `tools/davinci_native_probe.py` | PASS | Secrets are handled correctly, it writes only to a scratch branch, and no agent route is called. m11. |
| `tools/check_mfg_strategy.py` | PASS | Correct decimal reconciliation. No caller (m10). |
| `redesign/qp/A/mfg_strategy_build.py` | PASS (minor) | Literal prices duplicate the BOM; not a refresh target (m10, S7). |
| `redesign/qp/A/make_build_guide_a.py` | PASS (minor) | Dead code and drifting literal numbers (m8). |
| `redesign/qp/A/check_build_guide_stock.py` | PASS (minor) | Mostly circular now, and no caller (m9, S8). |
| `redesign/qp/A/sitl/fu_cage.py` (notch) | PASS | The firmware Q formula and notch form are correct. Edge case (m6) and naming (m7). |
| `T133_data` (`t133_s13`, `t133_filt`, `mk_p3`) | PASS | Defect fixes documented; the old q is reproducible behind an environment switch. |
| `tools/ledger_audit.py` | N/A | Unchanged since `3fdc4c1b`. |

## 8. Process (agents.md)

`plans/agent-log.jsonl` is not kept in this repo: LOCAL.md "Not adopted" lists the agent-log hook, and ledger T-ids
stand in for it. So which agents and models ran which steps cannot be scored from a log; this row is N/A. This review
is T-131b, by a fresh reviewer on opus.

One process miss, under the standing rule (`docs/spec-amendments.md`:1597): the regeneration tool's default path and
the pre-push hook advice would re-render the film (M2). It was avoided today only by hand, with an `--only` list.
