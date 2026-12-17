# T188 scratch (Explorer features vs hangar origin/main)

No scripts or outputs were needed: every hangar fact was read with `git show`, `git ls-tree`, `git grep`, `git cat-file -p <blob>` against origin/main (7343caf, 2026-12-08 15:05 -0800); no checkout, merge, commit or push. Explorer facts from `du`, `ls` and one `python -I` read of `redesign/site/data/viewer-data.json` (keys and counts only).

Note on tooling: `git show origin/main:.github/...` and `:.gitattributes` fail in this shell (the tool mangles `:.`); those two files were read through `git ls-tree` blob hashes and `git cat-file -p`.

Result file: `knowledge/explorer-features-vs-hangar-main-2026-12-09.md`.
