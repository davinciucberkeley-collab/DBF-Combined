# T-438 review: scripts that let a clone run, test and judge the simulated flights

2026-12-26, fresh reviewer. Paths below are relative to `redesign/qp/A/` unless they start with `docs/`; `out/` means `mechanism/out/`.

## Verdict

**NOT PASS: 1 blocking, 2 major, 8 minor.** Testing works from a clean copy in a folder without spaces: 192 files unpack and every test file exits 0. Judging fingerprints match. **Flying new flights does not work for a teammate**: the simulator cannot be installed from what the repository holds (F1). Re-flying FN7, the base of FN7b, has no start command (F2).

## Findings

| Id | Severity | File, line | What is wrong | Evidence | Proposed fix | Criterion |
|---|---|---|---|---|---|---|
| F1 | blocking | `out/T353_table/README.md` step 2.1; `sitl/TOOLCHAIN.md` (25 lines) | A teammate cannot install the simulator. TOOLCHAIN records where Dillon's copy came from. It gives no download or build steps. | TOOLCHAIN.md says "Neither is in the repo". `git ls-files` shows no `ArduPlane.elf`, `quadplane.parm` or `requirements-venv.txt`; all are in `~/tools/ardupilot-sitl` on this laptop. | Share that folder (with a SHA-256, or build steps from commit bf693f31 plus the patched `src/`) and say how to get it. Or remove "fly new flights" from the README and say it needs Dillon's folder. | brief item 5; `docs/reference/REVIEW-STYLE.md` "Flags unknowns" |
| F2 | major | `README.md` section 2; `out/T352_tip/run_fn7.sh` line 5 | FN7 cannot be started by following the README. `run_fn7.sh` stops without `HOV, RL, RM, RH, RT, ENTRY`, and FN7b was flown with `FP` too. `final_supplement.py FN7 ...` needs those flights on disk, and they are not in the clone. So the README's "Fly the lists again" cannot reproduce FN7b. | Line 5 `${HOV:?...}` etc. Values are in the card line of `out/T336_sims/sitl_FN7.log`: `HOV=2.5 HW=2.0 LO=1.30 HI=1.44 MF=2.02 RM=1.37 FP=15.65 RT=14 ENT=1`. | Add the line `HOV=2.5 RL=1.30 RM=1.37 RH=1.44 RT=14 FP=15.65 ENTRY=script N=8 bash run_fn7.sh`, its flight count, and that the `.lua` files must be today's or the FN7 ones. Run it with `CHECK=1` before publishing (not checked here). | brief item 5 |
| F3 | major | `out/T336_sims/env.sh` lines 13, 18, 22-23; `run_fn7.sh`, `run_t430.sh`, `run_t430r.sh`, `run_t436.sh` lines 4-6 | A space in a path breaks flights. (a) Home folder with a space (`C:\Users\First Last`): `SCR` now comes from home and `$PY` is unquoted. (b) Clone folder with a space: `cd $T3`, `cd $A` and `$R7` are unquoted. | (a) With such a `HOME`, `$PY -V` gives `.../home: No such file or directory`, rc 127. (b) `DRY=1 bash run_t430.sh` gives `cd: too many arguments`, an empty `judge` line and a `files` line without any source file. `test_t410.py` fails there (the only failing test). | Quote `"$PY"`, `"$SCR"`, `"$T3"`, `"$A"`, `"$R7"`, `"$LIST"`. If the flight scripts may not change now, state "no spaces in the home or clone path" in the README. | brief item 1 |
| F4 | minor | `README.md` table, T-430 row | "244 flights" with `run_t430.sh`. The command flies 223. 244 counts 21 flights flown a second time with `run_t430r.sh`. | `prep/t430_list.txt` 223 lines, `t430r_list.txt` 21; `sitl_T430.log` has 244 exit lines, 223 distinct names; `DRY=1` prints 223. | "223 flights (21 flown again with `run_t430r.sh`)". | CLAUDE.md "Every number cites its source" |
| F5 | minor | `README.md` section 4 | "`A.param` and `run_fwd.py` were extended after FN7 and T-430". `sitl/a_plant.py` and `params-A.json` differ too. | T430 log: `a_plant.py:f22a3085`, `params-A.json:36b231e3`; today and T436 logs: `ad481d18`, `31d47f5c`. | Add the two names. | same |
| F6 | minor | `out/T352_tip/stall435.py` line 26 | Without arguments it reads `prep/t435_list.txt`, which is not in the set. | Code read; the list is not in `judge_list.txt`. The README's form with flight names is not affected. | Add the list, or require an argument. | brief item 6 |
| F7 | minor | `README.md` section 1 | The slow tests are `test_t414` (155 s alone) and `test_t421`, which also prints the plan (129 to 140 s under load). `t407` and `t408` took 38 to 52 s under load. | Timed runs below. The sequential total of "about 4 minutes" was not measured. | Name `t414` and `t421`; time one sequential loop. | CLAUDE.md "Label estimates" |
| F8 | minor | `out/T336_sims/env.sh` line 21 | Not the same effect on this laptop: the `NPDIR` default moved to `$SCR/npdir`, which does not exist here. It only matters when `sitl/planform_a.json` is stale. | Old and new `env.sh` sourced: same `M, CG, CGF, SCR, PY`, folder and `LOG`; `NPDIR` differs; `ls ~/tools/ardupilot-sitl/npdir` fails. | Create the folder as line 20 of `env.sh` describes. | brief item 1 |
| F9 | minor | `.gitignore` line 93; five `sitl_*.log` in the set | `*.log` is ignored. A plain `git add` leaves them out, and `test_t432.py` and the run scripts need `sitl_FN7.log`. | `git check-ignore -v` on the five files. | `git add -f` for the five; check with `git ls-files` after the commit. | brief item 6 |
| F10 | minor | `out/T353_table/test_t410.py` line 34 | Fixed path `C:\Program Files\Git\bin\bash.exe`. Other tests call plain `bash`, which on a PC with WSL may start the WSL one (not checked). | Path search of the 49 text files; this is the only fixed install path. | `shutil.which` with that path as fallback, or note "Git in its default folder". | brief item 1 |
| F11 | minor | `out/T353_table/test_t421.py` line 23 | The new assertion does not catch a broken "stall test only once" rule. `test_entry_run.py` does, but it is skipped without Lua. | Mutation: removing `STALL = false` leaves this assertion OK, `test_entry_run` fails. | Also assert the `STALL = false` line. | brief item 2 |

## Scorecard

`standards/review-scorecard.md` does not exist in this repository (`docs/reference/agent-standard/LOCAL.md` maps criteria to CLAUDE.md, requirements and REVIEW-STYLE).

| Item | Result | Criterion and reason |
|---|---|---|
| `env.sh` paths | FAIL | brief item 1: works from other folders and relative source, also in a folder with a space; fails with a space in home (F3). No absolute path left. |
| `test_t421.py` against D-312 | PASS | `redesign/params/CHANGE-LOG.md` D-312 (2): armed gives QLOITER or QLAND, disarmed FBWA, FBWA once in the stall test. The assertion matches `sitl/lua/entry.lua`; three of four mutations fail it (F11). |
| `.gitattributes` | PASS | brief item 3: `git check-attr` gives `eol=lf` on the `.sh`, `.py` and `expected_` files and `-text` on the lists and the archive. The three tracked files under those folders match no pattern, so none changes. Lua files are not covered; the README says so. |
| Archive content | PASS | brief item 4: 192 files, 70,531,052 bytes; 77 identical to the originals, 115 differ only in `cfg/out` and `cfg/cmd_file`; no owner names, no unsafe member names. |
| Paths, names, addresses, keys | PASS | CLAUDE.md "Never commit secrets": no hit in the archive or the 49 text files apart from F10 and a `%LOCALAPPDATA%` variable. |
| README statements | FAIL | brief item 5: F1, F2, F4, F5, F7. |
| Completeness | PASS with F6, F9 | brief item 6: the tests and `DRY=1` of `run_t430.sh` and `run_t436.sh` need nothing outside the set and tracked files. |
| Judge scripts unchanged | PASS | md5 first 8: `results_t353.py` 6f470147, `final_t353.py` 7d07b9f8, `hover_t353.py` 89af2daf. `git status -uno` lists only files under `docs/`, no script. |
| 3-D, physics, BOM gates | N/A | CLAUDE.md hard constraints: no geometry, part or price is in this set. |

### README statements that held

- 192 files, about 69 MB; `--skip-old-files` form unpacks into `sitl/runs/`, which `.gitignore` line 126 ignores.
- 809 flights (`final_FN7b.md` line 1). 25 way-home and 19 stall flights (list lengths). 991 flights in the five logs, 64 to 763 s, median 299 s.
- Lua copies per round match the log fingerprints: T-430 01809aa3 and 2b17fba2, T-436 2ded3064 and 890b8e56. FN7's e2498397 and e9c34b3e are as logged.
- "judge" lines of T430, T430r, T436h, T436f equal today's scripts; FN7 has the earlier ones, as `final_supplement.py` expects.
- `landing_t428.lua` and the dde7d24b copy differ in one comment line.
- "files" differs on a Windows clone for Lua and `A.param` (CRLF). `common.py` hashes the same, so no numpy is needed for the flights.
- No em dash in the README.

## Simpler or removable (non-blocking)

- One line in the README could replace the T-436 and T-430 table rows' copy step: a small script that installs the two Lua copies of a round and restores them.
- `test_t410.py` could take `bash` the same way the other tests do, once F10 is settled.
- Nothing in the 50 files was found to be unneeded: `run_t409.sh`, `run_fn6x.sh`, `run_fn7c.sh` and the older rule copies are read by tests or comparisons.

## Process

`plans/agent-log.jsonl` does not exist here (hooks not adopted, `LOCAL.md` "Not adopted"). Which agents made this set, their models and steps: not checked. This review: one fresh reviewer, no agent launched.

## What was checked, and how

Validators: `python -I tools/ledger_audit.py`:

```
126 requirements, 424 tasks, {'VERIFIED COMPLETE': 234, 'BLOCKED': 17, 'EXPLICITLY DEFERRED': 8, 'NOT STARTED': 1, 'IN PROGRESS': 10, 'READY FOR REVIEW': 154}; 0 errors
```

Not run: `proofs/run_all.py`, the CAD gates and `bom_a.py` (they concern no file in this set and some write into the shared checkout). No simulator or flight was started.

Commands, all on copies under the session scratchpad:

- `tar --skip-old-files -xf test_flights.tar.xz -C ../../..`, then `python -B test_*.py`, all in parallel, in two copies of the clean clone (`redesign/` whole). No space in path: 13 of 13 test files exit 0. Space in path: only `test_t410` fails.
- `test_t421.py` and `test_entry_run.py` with four edits to `entry.lua`.
- `DRY=1 bash run_t430.sh`, `SUF=h DRY=1 bash run_t436.sh`.
- Old and new `env.sh` sourced from `/tmp`, from `T352_tip`, in a folder with a space, with a `HOME` with a space.
- A Python comparison of every archive member with `sitl/runs`; `grep` for paths, names, addresses and key words.
- `git ls-files`, `check-attr`, `check-ignore`, `status`, `diff`; `md5sum`.

Limits:

- The clean copy at `scratchpad/clean2` changed while it was in use (a flight runs there): its `t436h_list.txt` was shortened at times, and its README is older than the checkout's. The README judged is the checkout's, md5 862c2fe7.
- Not checked: a real flight; `final_t353.py`, `final_supplement.py`, `rulediff_*.py` on newly flown rounds; `run_fn7.sh` start checks; the sources named in `LIM`; PowerShell or WSL; Linux or macOS.

## Closed after the review (2026-12-26, by the author of the set, not by the reviewer)

| Id | What was done |
|---|---|
| F1 | README step 2.1 says it plainly: the simulator is not in the repository, there are no build steps, ask Dillon for three named parts of the folder (about 20 MB); fingerprint in TOOLCHAIN.md (equal to the file on the laptop); commands for its Python. A teammate still depends on that folder: **open, needs Dillon**. |
| F2 | Start command, flight count and Lua copies of FN7 are in the README. `CHECK=1` in the clean copy: start checks passed, card line equal to ours, the same 682 flights. `run_fn7.sh` also needs `out/T352_tip/prep/landing_final.lua`, which this review did not name as missing: added to the set. The README says that FN7 cannot be flown again as it was, because its two Lua versions are not in the repository. |
| F3 | `env.sh` stops with a clear message when the clone or simulator folder has a space in its path; the README says so too. The run scripts were not requoted: their fingerprints stand in the round logs. |
| F4, F5, F7 | Numbers corrected: 223 flights; `params-A.json` and `a_plant.py` named; the sequential run measured: 266 s, 175 s of them `test_t414`. |
| F6 | README: `stall435.py` needs the names of the flights. |
| F8 | Not changed. `NPDIR` is used only when the CAD is newer than `sitl/planform_a.json`; the comment in `env.sh` says how to make the folder. |
| F9 | The five logs are added with `git add -f`; the list for the commit names them. |
| F10 | README: Git for Windows in its default folder. |
| F11 | `test_t421.py` also asserts the "one stall per start" line. |

Flown in the clean copy after the review started: three flights of T-436, five times each. Result in `docs/audits/2026-12-25-T435-landing-lever-stall-test.md`.

## Second look (T-438, new reviewer)

2026-12-26, a second fresh reviewer. Paths are relative to `redesign/qp/A/mechanism/out/` unless they start with `docs/`.

### Verdict

**NOT PASS: 1 blocking, 3 major, 2 minor.** The 51-file set is what it should be, and on a clone without spaces the tests and start checks run. But the spread of the repeated flights is stated far too small in two places, and three things a teammate can do with the README damage or spoil a round.

| Id | Severity | File and line | What is wrong | Evidence | Fix |
|---|---|---|---|---|---|
| S1 | blocking | `docs/audits/2026-12-24-decision-fixes.md` line 339; `T353_table/README.md` section 2, "No flight comes out exactly the same twice" | "Time with a motor over 0.85 moves by 0.15 s (0.40 to 0.55 s), hover lean by up to 6 deg" is false for the three flights. Those figures come from two of them. The third moves far more. "A flight close to a line can change sides" also understates it: that flight was not close to any of these lines. | `results_t353.py` on the 15 runs: `T436_home_lbd_calm_h1` has lean 29.7 to 30.2 deg and 0 s in 4 runs, and in `rep2` lean 74.2 deg (line 40), motor over 0.85 for 0.60 s (line 0.5), motor at full 0.30 s. `T436_home_snx_h15` 0.40 to 0.55 s. `T436_same_snx_rtl_w` lean 30.2 to 35.7 deg. The T-435 report itself says 74 deg. | Say: in two of the three flights the motor time moved by up to 0.15 s and the lean by up to 6 deg; the third went from clean (0 s, 30 deg) to 0.6 s and 74 deg in 1 of 5. A flight that kept every line with room to spare can still miss. |
| S2 | major | `T353_table/README.md` table, row "T-430" and the FN7 bullet; `T352_tip/run_t430.sh`; `T352_tip/prep/t430_list.txt` | The README command flies the faulty list again. All 223 lines still end in a carriage return and `run_t430.sh` does not remove it. 19 flights would not take off and 2 would turn at the wrong place. The README says the fault was in "our list" and does not tell the teammate to run `run_t430r.sh`. (Missed by the first review too.) | The committed list has CR on 223 of 223 lines and is kept by `-text`; md5 c4092073 as in `sitl_T430.log`, so it is the list as first flown. `run_t430r.sh`, `run_t436.sh` strip CR, `run_t430.sh` does not. Last arguments of the 21 flights of `t430r_list.txt` in that list: 17 `drag=high`, 2 `drag=low`, 2 `trig=turn`. Effect: table in `docs/audits/2026-12-25-T430-supplement.md`, "Fault in my list". No flight was started here. | In the README row: run `N=8 bash run_t430.sh`, then `N=8 bash run_t430r.sh`; the first run gives 21 bad flights that the second replaces. Keep the list and script as they are (their fingerprints are in the log). The supplement report's "The list and the runner are corrected" is not true of these two files. |
| S3 | major | `T353_table/README.md` section 2, "To check without flying ... `CHECK=1` for FN7"; `T352_tip/run_fn7.sh` lines 14 to 19 | `CHECK=1` is not harmless. It writes the round log, `planned_FN7.txt` and `expected_FN7.txt` before it stops. Our 682 flight lines are lost and the old "judge" line is replaced by today's. The README warns only that "a new start" overwrites logs. | Run in a scratch copy with the README's FN7 line plus `CHECK=1`: "start checks passed", exit 0, `sitl_FN7.log` went from 682 exit lines to 0 (3 lines in total). | Say next to `CHECK=1`: it empties `sitl_FN7.log`; run `git checkout -- ../T336_sims/sitl_FN7.log` afterwards. |
| S4 | major | `T336_sims/env.sh` line 17 (the space check); `T352_tip/run_fn7.sh` line 6; closure F3 | For FN7 the new message is not seen. Line 6 reads `SCR` in a subshell with messages hidden, so `exit` ends only the subshell. The closure's "stops with a clear message" is not true for `run_fn7.sh`. | (a) Clone folder with a space: two `grep: ... No such file or directory` lines, then "files not installed". (b) Simulator folder with a space: `md5sum` errors, then "no complete list of the planned flights", exit 4, and by then `sitl_FN7.log` and `expected_FN7.txt` are empty (682 to 0 lines each, in a scratch copy, `CHECK=1`). Nothing flew. `run_t436.sh` shows the message correctly. | `run_fn7.sh` may change only if its fingerprint may; otherwise say in the README that with a space FN7 gives these two misleading messages and needs `git checkout` of the log and the list. Or add to `run_fn7.sh`, before line 6, `. ../T336_sims/env.sh` in a subshell without hidden messages, stopping on failure. |
| S5 | minor | `T353_table/README.md`, FN7 bullet, last sentence | "flies the same 682 cases on today's scripts" is not right. The table row installs `landing_t435.lua` and `entry_t435.lua`. The repository's `landing.lua` and `entry.lua` of today are the T-437 ones. | md5: `landing.lua` 141c78c1 = `landing_t437.lua`, `entry.lua` c986ac13 = `entry_t437.lua`; t435 copies are dde7d24b and 890b8e56. | "on the T-435 scripts". |
| S6 | minor | `T353_table/README.md` section 2, step 2 | No copy command, and `git checkout -- landing.lua entry.lua` works only in `redesign/qp/A/sitl/lua/`, while the page says commands run in `T353_table` unless noted. | Read of the text. | Give the two `cp` lines and the checkout with the path `../../../sitl/lua/`. |

### What held

- Set: `git diff-tree HEAD 5820886e` gives 51 lines, all `A`, the same names as `judge_full.txt`. All 51 have the same content in the checkout.
- Missing files: in a copy of the tree, `run_t436.sh` (`SUF=h` and `f`) and `run_t430.sh` with `DRY=1` and `run_fn7.sh` with `CHECK=1` passed. No missing file was seen.
- Tests: in a copy of the tree all 13 test files exit 0. `test_t407`, `test_t408` and `test_t421` failed at first only because my partial copy lacked `redesign/fusion` and `redesign/subsystems`.
- `test_t421.py` now asserts the "one stall per start" line, and that line is in `sitl/lua/entry.lua` (line 105). No mutation run repeated.
- F1: the SHA-256 in `TOOLCHAIN.md` equals the file on the laptop; its md5 and that of `quadplane.parm` equal the FN7 log; `sitl/` is 19 MB. F2: the card line and start checks pass. F4, F5, F6, F9, F10: the text or files are as the closure says (F4 see S2).
- Space check: it did not stop anything on a path without spaces.

### Not checked

No simulator or flight was started. The counts 786 and 734 and "most were flown once". The full run time of the tests. `final_supplement.py` and `rulediff_*.py` on new flights. PowerShell, WSL, Linux. The 15 repeated runs were read from the clean copy; how they were flown was not checked.

Work was done in scratch copies (`s2_copy`, `s2_chk`, `s2 space` in the session scratchpad). In the shared checkout only this section was added.

## Closed after the second look (2026-12-26, by the author of the set, not by the reviewer)

| Id | What was done |
|---|---|
| S1 | Both texts rewritten: two flights moved by up to 0.15 s and 6 deg, the third tipped back to 74 deg in 1 of 5; one clean flight is no proof. |
| S2 | `run_t430.sh` removes the line-end character now, as `run_t430r.sh` and `run_t436.sh` do. The list stays as it was flown. The supplement report says so. |
| S3 | The full round has its own name in the README (`RUN=FN8`), so neither a check nor a start touches `sitl_FN7.log`. |
| S4 | `run_fn7.sh` line 6 no longer hides the message and stops before anything is written. This also corrects the closure of F3 above. |
| S5, S6 | "With the scripts of T-435"; the `cp` lines and the full path for `git checkout` are in the README. |

The fingerprints of `env.sh`, `run_fn7.sh` and `run_t430.sh` therefore differ from the "files" lines of the round logs; the README says so. The three judging scripts are unchanged.

## Third look (T-438, new reviewer)

2026-12-26, a third fresh reviewer, narrow scope: the closures of S1 to S6 and one read of the README.

### Verdict

**PASS: 0 blocking, 0 major, 0 minor.** All six closures are true, and I found no breakage from the fixes. No table, since nothing is still wrong. Criteria: CLAUDE.md working rules (every number cites a source, estimates are labelled) and `docs/reference/REVIEW-STYLE.md`.

`python -I tools/ledger_audit.py`: `126 requirements, 424 tasks, {'VERIFIED COMPLETE': 234, 'BLOCKED': 17, 'EXPLICITLY DEFERRED': 8, 'NOT STARTED': 1, 'IN PROGRESS': 10, 'READY FOR REVIEW': 154}; 0 errors`

### What was checked

- S1: the 15 runs judged again in `clean2`. Motor at 0.85 or more: `home_snx_h15` 0.40 to 0.55 s; `same_snx_rtl_w` 0.45 s each time, lean 29.8 to 35.7 deg; `home_lbd_calm_h1` 0 s and no miss in 4 runs, 0.60 s and 74.2 deg in 1. Both texts agree with this.
- S2: the only change in `run_t430.sh` against the old copy is the removal of the line-end character. The supplement report says so.
- S3: with `DRY=1`, `RUN=FN7` and `RUN=FN8` give the same flight lines apart from the name. The round scripts take the name from `RUN`; I saw no rule in `final_t353.py`, `results_t353.py` or `hover_t353.py` that a full round needs to be called FN7 (the `FN6_` rule in `pick` applies to supplements only).
- S4: `run_fn7.sh` with a space in the simulator folder and `CHECK=1` printed the message, returned 2 and wrote no log or list. The clone-folder case was read in the code, not run.
- S5, S6: the script copies named in the table match the checks in the run scripts (`prep/landing_final.lua` is `landing_t435.lua`, `prep/entry_final.lua` is `entry_t430.lua`), and the `cp` paths are right from `T353_table`.
- README read once: nothing false or misleading seen. The test archive holds 192 files, as it says.
- `bash -n` passes on `run_t430.sh`, `run_fn7.sh` and `env.sh`.

### Optional, not findings

- README, "No flight comes out exactly the same twice": it does not say that the first two flights have misses of their own (`home_snx_h15` over 0.5 s in 2 of 5, `same_snx_rtl_w` motor at full, 0.05 to 0.25 s, in 5 of 5). Nothing there is false. A half sentence would stop a reader taking them for clean.
- Nothing further to remove or simplify within this scope.
- For whoever commits: tree `5820886e` still holds the README, `run_t430.sh` and `run_fn7.sh` from before these fixes. Commit the working copies.

### Process

`plans/agent-log.jsonl` does not exist in this repository, so there is no record here of models or steps to report. This look: one reviewer, no agents launched.

### Not checked

No simulator or flight was started. The tests were not run again, and neither was the full-round `CHECK=1` on a correct path. The flight counts (786, 734, 809, 991), the run times and the mutation runs. PowerShell, WSL, Linux. In the shared checkout only this section was added; judging wrote `results_tl_*.json` in the `clean2` copy.
