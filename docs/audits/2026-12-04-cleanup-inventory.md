# Cleanup inventory (dry run, T-120)

Date 2026-12-04, branch `redesign/v1`, HEAD `3fdc4c1b`. DRY RUN: nothing was deleted, moved or edited. Earlier cleanup batches 1 to 3 and the T-104 layout move are in `docs/repository-audit.md` s3, s7, s13 and are not repeated here. The working tree is dirty with other agents' uncommitted work (`M docs/*.md`, `?? redesign/qp/A/out/`, `?? tools/davinci_native_probe.py` and others); those paths are excluded from every batch.

Risk classes: SAFE = generated or exact duplicate, regenerable, with no reader outside its own folder. CHECK = referenced only by reports or history, or the owner must decide. KEEP = engineering evidence, validated design version, K09-L record, or another team member's area (tools/opencae-studio, OpenCAE, hangar, DaVinci integration).

Evidence method: `git grep -l -F -- <basename>` over all tracked files, counting hits outside the file's own folder; "0" means no hit. Duplicates: blob ids from `git ls-tree -r -l HEAD`. Ignored files: `git ls-files --others --ignored --exclude-standard`, sized with `du -cb --files0-from`.

## 1. Baseline

| Metric | Value | Command |
|---|---|---|
| Tracked files | 16,572 | `git ls-files \| wc -l` |
| Tracked blob bytes | 1,195,409,923 (1,195 MB) | `git ls-tree -r -l HEAD` summed |
| Tracked size by top dir (MB) | showcase 357.1 (335 files), team 212.2 (9,922), qp 167.1 (3,190), site 153.1 (395), archive 75.9 (1,495), config-study 63.9 (72), review 47.7 (159), docs 41.9 (346), blender 32.5 (70), proofs 28.4 (30), tools 6.0 (162), manual-kit 2.6, manufacturing 1.7, subsystems 1.6, viewer 1.4 | `git ls-tree` grouped by path |
| Disk by top dir (du -sm, incl. untracked) | redesign 6,610; archive 315; docs 47; tools 7; knowledge 1; .claude/worktrees 250 | `du -sm <dir>` |
| Ignored/untracked bytes (apparent) | 5,974.8 MB total: redesign/qp 4,937 (sitl 2,570 of which 212 BIN = 2,344 MB; drawings 124); redesign/team 851; redesign/.refresh_work 123; .claude/worktrees 234 (250 on disk); archive 21; docs 8.7; tools 6.2 | `du -cb --files0-from` |
| Top 30 tracked files (bytes) | 28,439,002 film-main-1080p60.mp4; 28,083,195 k09l-build.mp4; 26,532,350 a-build.mp4 (x2 copies); 22,760,084 k09l-assembly.stl; 16,398,661 T071b_data/demand_series.npz; 15,122,532 T073_data/t073_traces.pkl; 14,383,900 qp/A/cad/out/_job.json; 12,523,628 site/assets/concept-a.glb; 10,817,571 docs/audits/2026-11-24-T101-D250-revert.patch.gz; 10,732,378 stage-02.mp4 (x2); 10,489,684 wing.stl; 9,880,005 proofs/out/graph.js; 9,879,910 graph.json; 9,718,351 k09l-how-it-flies.gif; 9,005,986 stage-09.mp4 (x2); 8,964,336 blender/out/.../assembly.glb; 8,360,606 stage-10.mp4 (x2); 7,778,867 / 7,774,684 / 7,730,006 / 7,701,971 / 7,624,986 / 7,607,987 / 7,471,372 / 7,072,385 config-study wind/data/*.txt (8 files); 6,871,237 showcase/animation/build/stage-05.mp4 | `git ls-tree -r -l HEAD`, sorted |
| Python scripts tracked | 915 `.py` | `git ls-files \| grep -c '\.py$'` |
| Test files (name pattern) | 28 (tools/opencae-studio 15, archive/c0 5, redesign/team 3, others 5); not run | pattern `test_*.py`, `*_test.py`, `*.test.js`, `tests/` dirs |
| Tracked `__pycache__` | 0 | `git ls-files \| grep __pycache__` |
| Untracked `__pycache__` on disk | 33 dirs, 2,958,085 B | `find . -path ./.git -prune -o -type d -name __pycache__ -print` |
| Tracked `.log` files | 263, 3.33 MB (sim/team folders 63+56+27+10 etc.) | `git ls-files \| grep -Ei '\.log$'` |
| `.git` size | 3.7 GB (`git count-objects`: 0 prunable, 0 garbage) | `du -sh .git` |

## 2. Candidates

### 2a. SAFE, tracked: exact duplicates (zero external references)

| Path | Bytes | Duplicate of (kept) | Evidence |
|---|---|---|---|
| docs/audits/2026-11-24-T101-revert-logs/_before_claims_a2_struct.json | 77,239 | `_before_claims_a2.json` (same blob) | basename grep: 0 |
| redesign/qp/A/mechanism/out/T083_data/spin_cap.lua.p8_backup | 2,812 | T076_data/spin_cap_final_copy.lua | basename grep: 0 |
| redesign/qp/A/mechanism/out/T084_data/a_assembly_plan_pre_t084.py | 15,607 | T092_data/pre/cad/a_assembly_plan.py | basename grep: 0 |
| redesign/qp/A/mechanism/out/T084_data/electrical_pre_t084.py | 114,446 | T092_data/pre/cad/amodel/electrical.py (T092_report.md cites the pre folder) | basename grep: 0 |
| redesign/qp/A/mechanism/out/T084_data/printed_mass_pre_t084.json | 687 | T092_data/pre/cad/amodel/printed_mass.json | basename grep: 0 |
| redesign/qp/A/mechanism/out/T085_data/structures_a_pre_t085.py | 45,082 | T087_data/structures_a_pre_t087.py | basename grep: 0 |
| redesign/qp/A/mechanism/out/T089_data/claims_a0_base_pre_t089.py | 21,395 | T092_data/pre/proofs/claims_a0_base.py | basename grep: 0 |
| redesign/showcase/_work/hero-iso.png | 2,341,619 | redesign/showcase/renders/hero-iso.png (cited by README.md, BUILD-GUIDE) | `_work/hero-iso` grep: 1 hit, docs/repository-audit.md only. `render_showcase.py` writes `_work/<id>.png`, so regenerable |

Subtotal 8 files, 2,618,887 B. Each pair was confirmed by blob id equality (`git ls-tree`).

### 2b. SAFE, untracked (generated, regenerable, git-ignored)

| Path | Size | Evidence |
|---|---|---|
| 33 `__pycache__/` dirs | 2,958,085 B | `.gitignore` line `__pycache__/`; no tracked copies |
| redesign/.refresh_work/ (303 files: GLB export, STEP meshes, merged interfaces) | 122,715,862 B | `.gitignore` line 164 and `tools/refresh.py:63` define it as scratch; rebuild on the design PC is slow (CLAUDE.md heavy targets) |

### 2c. CHECK

| Path or group | Size | Evidence and reason |
|---|---|---|
| redesign/qp/A/mechanism/out/T087_data/proofs_out_pre_t087/shots/*.png (12 files) | ~2.9 MB | identical to proofs/out/shots; path cited only by T087_report.md |
| T087_data/bom_a_pre_t087.py (5,837 B) | — | identical to T086_data/bom_a.py; cited by T087_report.md (1 hit) |
| T089_data/t089_gm_prev.json (236,340) and t089_fvib_prev.json (106,148) | 342 KB | identical to the non-prev files; cited only in T089_report.md (1 hit each) |
| T077p4_data/step3_d1.json (707,387) and T076d_data/step3_d1.json | 707 KB | identical; 3 hits (DAF-ruling.md, T076d docs, scripts) |
| T092_data/pre/cad/wire_inventory.py (6,639) | — | identical to qp/A/cad/wire_inventory.py; pre folder cited by T092_report.md |
| T101_data/chord/pre/cad_mass.json (850) | — | identical to sims3d/T098_cad_mass.json; cited by review-round-13 |
| T101_data/chord/pre/linkage_sweep_collision{,_zhi,_zlo}.json | ~326 KB | identical to mechanism/out top-level copies; cited by revert-status.txt |
| redesign/site/assets/animation/** (12 film copies of showcase/concept-a/animation) | 86.1 MB extra | identical; Explorer serves the site copy; `publish_assets.py` is the only writer (audit s5: keep until a CI publish step exists) |
| redesign/site/assets/sims3d/*.json (copies of qp/A/sims3d/out) | 5.2 MB extra | identical; served by Explorer |
| renders/fea/sims PNG copies (site/assets vs showcase/renders, structures/fig) | 13.1 MB extra | identical; served by Explorer |
| redesign/proofs/viewer/vendor + qp/A/proofs/out graph.js/readable.js vs site/proofs | 5.4 MB extra | identical; `build_graph.py` writes proofs/viewer, `check_viewer.js` reads it |
| blender/out/examples/glb/assembly.glb vs viewer/data/examples/assembly.glb | 158 KB | identical; viewer/build_data.py and viewer-data.js reference both |
| 54 of 266 mechanism/out `.py` scripts | — | no reference outside their own folder (T083 9, T084 8, T114 6, T089 6, T115 4, T091 4, T085 4, T092 3, T081 3, others 7). They are the only record of how results were produced; not SAFE |
| tracked BIN, redesign/qp/A/mechanism/out/T076_data/s4b_failed_sleep/*/logs (3 files) | 19.3 MB | cited by audit and T076_o4b_analysis.md; audit s10 says `git rm --cached` needs approval |
| redesign/qp/A/sitl/runs/*/logs/*.BIN (212 ignored files, 211 run dirs) | 2,344 MB | every run dir keeps case.csv or result.json (0 without). BUT redesign/team/F5/transition_sitl.py:221 globs `logs/*.BIN` (F5 is another member's area) |
| .claude/worktrees/agent-a738e3f4799ad7786 | 250 MB | no `.git` pointer, not in `git worktree list`, branch worktree-agent-a738e3f4799ad7786 is merged into main. Branch ui-redesign-survey (e50522cf) is NOT an ancestor of main. Compare the folder with e50522cf before removal |
| qp/A/cad/out/_job.json | 14.4 MB | tracked generated job file; 29 hits, mostly docs and `.gitignore` |
| mechanism/out/T071b_data/demand_series.npz | 16.4 MB | 5 hits (T071b_centre_nodes.md, T076_data scripts) |
| mechanism/out/T073_data/t073_traces.pkl | 15.1 MB | 3 hits (T073 scripts, T073_o4_checks.md) |
| docs/audits/2026-11-24-T101-D250-revert.patch.gz | 10.8 MB | 5 hits (revert docs); can be regenerated from git history |
| sync_bom_tab.py (K09-L BOM tab) | ~ | 2 hits, both docs/audits (T038 explorer refresh, repository-audit); no caller in code. Archive candidate |
| analysis-records.md AR-014/015 and others cite 1.881 kg | — | historical records; contradicts CLAUDE.md status (1.920 kg EST). Team decision, not deletion |
| verification-report.md:123 ($1,939.17) and :132 (1,641 g) | — | stale vs CLAUDE.md ($1,997.65 BOM, 1,676 g CAD). File is protected; team decision |

### 2d. KEEP

| Path | Reason |
|---|---|
| redesign/qp/A/proofs/out/shots, mechanism/out results (non-duplicate) | verified analysis outputs (CLAUDE.md protected list) |
| tools/davinci_*.py (13 scripts) | active DaVinci integration (AM-047 to AM-101). Not duplicates: probe (4 hits, read-only) vs probe2 (3 hits, write probe); `davinci_status` imports `davinci_probe2`; `davinci_step_test` imports `davinci_import_a_3d` (2 hits); `davinci_import_a` 11 hits; `davinci_geometry_a` (AM-080) vs `davinci_cad_rebuild_a` (AM-101) are different salts and both referenced |
| redesign/showcase/stl/k09l-assembly.stl, wing.stl; showcase/animation K09-L films | K09-L record (SHOWCASE.md, README, export_stl.py) |
| archive/c0 (1,495 files, 75.9 MB) | historical, spec 9.2; already archived |
| tools/opencae-studio, redesign/hangar-related | another team member's area |
| root HTML stubs (Concept-Models, VTOL-Review, build-manual, flight-software, templates, test-plan, index) | redirect stubs; CI diffs them in `.github/workflows/regenerate-check.yml` |
| redesign/collision/collide.py and the K09-L Blender gates | imported by A gates (6 to 20 hits) |

### 2e. Duplicate implementations (report only)

- Collision gates: `redesign/collision/collide.py` (K09-L engine), `qp/A/cad/collide_a.py`, `collide_glb_a.py`, `collide_glb_a_blender.py` (6 hits), `a_collide_blender.py` (13), `proxy_collide.py` (3). Different inputs; not merged.
- BOM generators: `qp/A/bom_a.py` (15 copies under `mechanism/out/*_data` as snapshots), `site/sync_bom_a.py` (13), `site/sync_bom_tab.py` (2, see 2c), `qp/cost/bom_qp1.py` (4), `docs/audits/.../cs_bom.py` (1), `team/I1/build_bom.py` (17), `team/I1/make_bom_xlsx.py` (2).
- Status: `site/sync_status_a.py` (23 hits); `tools/davinci_status.py` is a different check.

### 2f. Duplicate hash groups (all tracked blobs > 100 kB)

93 groups; 111,457,359 B in extra copies: animation 86.1 MB, renders/fea/sims PNG 13.1 MB, sims3d JSON 5.2 MB, proofs vendor/data 5.4 MB, other 1.6 MB. The 8 SAFE items in 2a are part of the set.

### 2g. Third-party imports and requirements

No root requirements file for the redesign tree. Only `tools/opencae-studio/requirements.txt` and `pyproject.toml` exist (KEEP, other team). Import counts (`git grep -l "^import X"`): numpy 276 files, scipy 58, matplotlib 27, bpy 19 (Blender-internal), PIL 10, pymavlink 7, openpyxl 2, pyvista 2 (opencae UI), cadquery 1 (archive/c0 tiltwing), gmsh (structures, cfd3d), PySide6 (opencae). Unused-dependency check against a manifest: NOT CHECKED (no manifest for concept A).

### 2h. Other items

- Root: 17 visible entries, no stray files; `.env` is git-ignored (not read, not listed).
- Logs: 263 tracked, 3.3 MB, mostly team sim folders. NOT CHECKED individually.
- `knowledge/` (4 files, 2026-12-02): NOT CHECKED.
- `redesign/team/**` duplicate small outputs (685 extra copies, audit s14): NOT CHECKED.

## 3. Agent-instruction weight

| File | Lines | Bytes |
|---|---|---|
| CLAUDE.md | 119 | 9,644 |
| docs/session-state.md | 254 | 39,151 |
| .claude/agents/*.md (6 files) | 176 | 9,715 |
| .claude/hooks/recovery.py | 80 | 3,521 |
| .claude/settings.json | 14 | 596 |
| .githooks/pre-push | 9 | 463 |
| docs/reference/agent-standard/agents-v0.2.md | 188 | 16,809 |
| docs/reference/agent-standard/LOCAL.md | 64 | 4,693 |
| docs/session-log.md | 92 | 6,870 |
| docs/execution-plan.md | — | 12,721 |
| docs/task-ledger.md | — | 108,015 |

session-state.md structure: lines 1-14 recovery procedure (828 B, KEEP); lines 15-19 newest checkpoint (2026-12-04, KEEP); lines 20-223 are 2026-12-03 down to 2026-11-24 checkpoints and pause checkpoints (about 30 KB, superseded). Proposal: move lines 20-223 to `docs/archive/session-state-history-2026-11.md` and keep a one-line pointer. Lines 224-254 (Approval gate, Reconciliation, 8.5 KB) must stay (R-GEN-02). Note: `docs/execution-plan.md:55` and `:67` cite a "Failed attempts" section in session-state.md; no such heading exists. The `recovery.py` hook reads and snapshots session-state.md by filename, so the file name must stay.

## 4. Proposed SAFE batches (dry run; not executed)

| Batch | Paths | Expected saving | Verification after |
|---|---|---|---|
| B1 tracked duplicates | the 8 files in 2a (`git rm`) | 2,618,887 B tracked | `git ls-files \| wc -l` expect 16,564; `git grep -l -F -e _before_claims_a2_struct -e spin_cap.lua.p8_backup -e a_assembly_plan_pre_t084 -e electrical_pre_t084 -e printed_mass_pre_t084 -e structures_a_pre_t085 -e claims_a0_base_pre_t089 -e _work/hero-iso` expect no output; `python -I tools/ledger_audit.py` rc 0; `python -I redesign/qp/A/bom_a.py` rc 0. Do NOT use run_all.py as a check: it rewrites cad interfaces.json (audit s13.3) |
| B2 ignored generated | 33 `__pycache__/` dirs; redesign/.refresh_work/ | 125.7 MB disk | capture `python -I tools/refresh.py --check` output before and after; `python -I tools/ledger_audit.py` rc 0. Rebuild cost for .refresh_work is heavy (design PC) |

Not in any batch: everything in 2c and 2d, the 2.34 GB BIN set, `.claude/worktrees` (needs the e50522cf comparison first), and the session-state move (needs Dillon's OK per spec 9.3).

## Sources opened

- docs/repository-audit.md (full, s1 to s14): earlier cleanup batches and T-104 layout, redundancy audit.
- docs/reference/agent-standard/LOCAL.md: repo path and validator mapping.
- CLAUDE.md (project instructions, status and protected rules).
- docs/session-state.md: recovery procedure, checkpoint headings, approval gate lines 224-254.
- .claude/settings.json, .claude/hooks/recovery.py, .githooks/pre-push, .gitignore (ignore rules).
- tools/davinci_probe.py, davinci_probe2.py, davinci_import_a.py, davinci_import_a_3d.py, davinci_geometry_a.py, davinci_cad_rebuild_a.py: headers and imports (read only).
- Git objects (via git ls-tree, git grep, git ls-files, git worktree list, git branch) and disk sizes (du). No file contents outside these were changed.
