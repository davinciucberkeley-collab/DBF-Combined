# T-190 evidence (local draft, nothing pushed)

Repo: dbf-hangar, branch std/dillon-bom-verified (from origin/main 7343caf).
- commits.txt: the two commits
- totals_origin_main.txt / totals_branch.txt: summarize() on the real concept-a-reborn and c172-rc BOM, origin/main code (worktree) vs branch code; totals identical, branch adds counts
- node_check.txt: node --check on edited JS
- browser_check.py / browser_check_output.txt: headless Edge, own http.server on port 8791 (stopped), serving a COPY of viewer/ with data built into a temp folder from this branch
- bom_1500.png: screenshot at 1500 px
- test_output_*.txt, fast_suite_branch.txt: pytest runs
- T190_report.md: the report (in the parent folder)
