# Judging the simulated flights (T-438)

These scripts decide whether a simulated flight of concept A keeps every limit. Results of the last round: `final_FN7b.md` here, explained in `docs/audits/2026-12-24-decision-fixes.md`. Everything is simulation; nothing was tried on hardware.

**What you can do with a fresh clone:** run the tests. With the simulator folder from Dillon also: fly new flights and judge them. **What you cannot do:** judge our 809 original flights again. The logs of the last rounds (`sitl/runs/`) are too large for the repository. With the simulator you can fly the lists again.

All commands run in Git Bash (Git for Windows in its default folder), in this folder unless noted. Clone into a folder without spaces in its path. The same goes for the folder of the simulator. `python` needs `numpy`. The Lua tests need `texlua` (part of MiKTeX) or `lua` 5.3 or newer; without it they are skipped. **Every flight needs `texluac` too** (MiKTeX or TeX Live, `../../../sitl/TOOLCHAIN.md`).

## 1. Run the tests (no simulator needed)

```
tar --skip-old-files -xf test_flights.tar.xz -C ../../..
for t in test_*.py; do python -B $t; done
```

The first line unpacks the 192 files (69 MB) of recorded flights the tests read into `sitl/runs/`, which git ignores. It leaves flights you already have as they are.

4 and a half minutes one after the other (measured 2026-12-26), 3 of them for `test_t414`, which prints the plan of a whole round several times. (`test_ctrl430.py`, a check of our own supplement list, is not here.)

## 2. Fly

1. **Get the simulator. It is not in the repository, and we have no build steps.** Ask Dillon for these parts of the folder `tools/ardupilot-sitl` (about 20 MB): `sitl/`, `src/quadplane.parm`, `requirements-venv.txt`. Put them in `tools/ardupilot-sitl` in your home folder (another place: `export SCR=C:/your/folder`). Version and fingerprint (SHA-256) of the program: `redesign/qp/A/sitl/TOOLCHAIN.md`. Then make its Python there (version 3.14):

   ```
   python -m venv venv
   venv/Scripts/python.exe -m pip install -r requirements-venv.txt
   ```

2. Put the two flight scripts of the round in place (table below), here for T-436:

   ```
   L=../../../sitl/lua
   cp $L/landing_t436.lua $L/landing.lua
   cp $L/entry_t435.lua $L/entry.lua
   ```

   Restore them afterwards: `git checkout -- $L/landing.lua $L/entry.lua`. The run script stops with "final scripts not installed" or "files not installed" if they do not match (the full round checks only `landing.lua`).
3. Start the round in `../T352_tip`.

| Round | Flights | `landing.lua` is a copy of | `entry.lua` is a copy of | Start |
|---|---|---|---|---|
| T-436, way home by the lever | 25 | `landing_t436.lua` | `entry_t435.lua` | `SUF=h N=8 bash run_t436.sh` |
| T-436, stall test | 19 | `landing_t436.lua` | `entry_t435.lua` | `SUF=f N=8 bash run_t436.sh` |
| T-430, supplement of FN7 | 223 | `landing_t428.lua` | `entry_t430.lua` | `N=8 bash run_t430.sh` |
| the full round, the cases of FN7 | 682 | `landing_t435.lua` | `entry_t435.lua` | `RUN=FN8 HOV=2.5 RL=1.30 RM=1.37 RH=1.44 RT=14 FP=15.65 ENTRY=script N=8 bash run_fn7.sh` |

`N` is the number of flights at the same time; keep it under the number of processor cores. A flight takes about 5 minutes (991 flights in our logs, up to 19 at a time: 1 to 13 minutes), so the full round with `N=8` takes about 7 hours (EST). To check without flying: `DRY=1` in front for T-430 and T-436, `CHECK=1` for the full round (2 minutes; it starts a new log of the name in `RUN`). The logs go to `../T336_sims/sitl_<round>.log`, the flights to `redesign/qp/A/sitl/runs/`. **A new start overwrites the log of the same name.** That is why the full round has its own name here (`RUN=FN8`; judge it with `final_t353.py FN8`). T-430 and T-436 have fixed names: `git checkout -- ../T336_sims` brings our logs back.

- **No flight comes out exactly the same twice.** Three flights flown five times each: in two of them the time with a motor over 0.85 moved by up to 0.15 s and the lean by up to 6 deg. The third kept every limit in 4 of 5 and tipped back to 74 deg (limit 40) in the fifth. So one clean flight is no proof (`docs/audits/2026-12-25-T435-landing-lever-stall-test.md`).
- **FN7 cannot be flown again as it was.** It had older versions of both scripts (`landing.lua` e2498397, `entry.lua` e9c34b3e), before the part for a lost GPS was added; those two are not in the repository. T-430 flew again what that change touches (223 flights). 21 of them we flew a second time with `run_t430r.sh`, because the list carries line-end characters that `run_t430.sh` did not remove then; it does now. FN7 and T-430 together are "FN7b". The command above flies the same 682 cases with the scripts of T-435.

## 3. Judge

| Command | Gives |
|---|---|
| `python -B -I results_t353.py <name> "<run pattern>"` | every flight against every limit: `results_<name>.json` and a table |
| `python -B -I final_t353.py <round>` | the table of a whole round: which flights count, worst case per limit |
| `python -B -I final_supplement.py FN7 --add=T430h_ --swap=T430v_ --name=FN7b` | the same for FN7 with its supplement |
| `python -B -I ../T352_tip/stall435.py <flight> [...]` | the lift coefficient read from a stall test, and its error (give the names of the flights) |

The limits stand in `LIM` in `results_t353.py`, each with its source. The fence radius is read from `A.param`.

## 4. The other files

- `start_*.py`, `before432_*.py`: the judging rules as they were at the start and before the last change. `rulediff_t353.py` and `rulediff_t432.py` judge the same flights with old and new rules, so that a changed rule cannot hide a miss (`docs/audits/2026-12-24-judging-rule-changes.md`).
- `../T336_sims/sitl_*.log`: our round logs. "judge" and "files" are fingerprints (md5, first 8 characters) of the scripts a round was judged with and of everything it flew. "judge" is the same on every computer. "files" of our logs has older versions of `env.sh`, `run_fn7.sh` and `run_t430.sh` (changed in T-438: paths, line ends, an error message). It also changes with the line endings, so on a Windows clone it differs from ours although the content is the same. `A.param`, `params-A.json`, `run_fwd.py` and `a_plant.py` were changed after FN7 and T-430 (lever for the landing, stall test, D-312), so a new start of those two rounds flies today's versions. `landing_t428.lua` is 01809aa3; the dde7d24b named in D-312 is the same code with one comment line changed.
- `expected_FN7.txt`: the names of all flights planned for FN7, written before the first one flew.
