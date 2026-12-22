# Session state — persistent checkpoint

Update at every milestone and before any handoff. Never treat a compaction summary as authoritative; this file,
the ledger and the spec are.

## Recovery procedure (spec 1.5)
1. Project-root `CLAUDE.md` (auto-loaded). 2. Spec at `docs/MASTER_PROJECT_SPEC.md` (+ `spec-amendments.md`).
3. Read the spec sections for the active tasks' parent requirements; read the full spec (and all amendments) in a new
   session, after compaction, at milestones and before final verification. Rows without a section number (e.g. R-GEN-02)
   trace to the amendment named in their requirements.md row: read that amendment.
4. `docs/requirements.md`. 5. `docs/task-ledger.md` (rows are in ID order: `grep -E "IN PROGRESS|BLOCKED|FAILED"` first). 6. `docs/execution-plan.md`.
7. This file. 8. Active task + unfinished deps. 9. Compare plan vs requirements (`python -I tools/ledger_audit.py`).
10. Note any lost/changed instruction under "Reconciliation" below. 11. Resume "Next action".

## CHECKPOINT — 2026-12-22 (AM-435 to AM-442: hangar rows settled, cleanup batch 4; supersedes the checkpoints below)
- Amendments run to AM-442. Ledger: 126 requirements, 283 tasks (214 verified), audit 0 errors. Design state D-288 unchanged.
- Done: hangar rows answered by Dillon (T-243, T-244, T-251, T-253, T-254, T-255 verified; T-233, T-258 explicitly deferred; T-261 cause of the red checks read, row still open); cleanup batch 4 (`docs/repository-audit.md`).
- Pushed: `redesign/v1` at 9441f416 (AM-441). Not pushed: the AM-442 cleanup commit. Hangar pull requests 24 and 25 wait on Tristan.
- Waiting on Dillon: Order 1 (early January); delete the preview repository at his laptop (AM-440); the 196 raw simulator logs dated 2026-12-05 to 12-09 (2.15 GB, not in his approval); hand-offs.
- **Next action on resume:** nothing is running; act only on a new instruction.

## CHECKPOINT — 2026-12-21 late (AM-414: four next steps; supersedes the checkpoints below)
- Amendments run to AM-414. Ledger: 126 requirements, 279 tasks (208 verified), audit 0 errors. Design state D-288 unchanged.
- Done: review R10 (`docs/audits/2026-12-21-R10-review.md`; 2 major, both corrected: program report said 5 blocked objectives, it is 6; T-236 and T-258 put back to ready for review), T-246 to T-250 closed; DEMO-INDEX sections 5, 7, 8 rewritten; transmitter variant read (GetFPV ELRS $84.49 out of stock; RadioMaster store $71.50 marked available); hangar fix for T-237 on branch std/dillon-home-load-message (worktree ../dbf-hangar-homefix, commit 614199f, local, no pull request).
- Pushed (AM-413): `redesign/v1` at cac01d21; hangar 3c3df4d in pull request 24. Not pushed: the AM-414 commit on `redesign/v1`; hangar branch std/dillon-home-load-message.
- Waiting on Dillon: Order 1 and transmitter seller; DaVinci sign-in for the topic 3 screenshot; the kept hangar rows (list in ledger row T-280); pushes.
- **Next action on resume:** nothing is running; act only on a new instruction.

## CHECKPOINT — 2026-12-21 night (AM-412: five next steps; supersedes the checkpoints below)
- Amendments run to AM-412. Ledger: 126 requirements, 278 tasks (205 verified), audit 0 errors. Design state D-288: 0 of 114 failing, cruise 231.6 vs 201.6 s, BOM $1,983.71.
- Done today: review R8 of T-276 / T-278 (0 major), transmitter lookup T-277 (`knowledge/2026-12-21-transmitter-second-source.md`), closure check R9 (10 hangar rows promoted, 20 kept), demo visuals for topics 4 and 9 (highlights s13 to s15), program report `docs/audits/2026-12-21-AM111-report.md` (T-279).
- Not pushed: today's commits on `redesign/v1`; hangar local commit on std/dillon-sims-dark-plots (reel footer date). Each push needs Dillon's go.
- Waiting on Dillon: Order 1 and the transmitter seller; DaVinci sign-in in the browser pane for the topic 3 screenshot; hand-offs; R9 kept rows (fix or accept). Waiting on Tristan: pull request 24, mass formula (T-266).
- **Next action on resume:** nothing is running; act only on a new instruction. Candidates: fresh review of T-246 to T-250, T-277, T-279; DEMO-INDEX sections 5, 7, 8 rewrite.

## Older checkpoints
Checkpoints from 2026-11-24 to 2026-12-20 are in `docs/archive/session-state-history-2026-11-24-to-12-20.md` (moved 2026-12-22, AM-442; text unchanged).

## Approval gate (T-054, R-GEN-02)
Irreversible or costly actions: date, approval wording, sub-actions. No history rewritten, no purchase made, no DaVinci AI spend seen (usage unchanged; not proof, asOf 2026-11-09). Pushes are listed below.
| Date | Action | Approval (exact wording) | Sub-actions |
|---|---|---|---|
| 2026-11-18 | Cleanup batch 1 | Dillon in chat: "approved, remove the two clean merged worktrees" | `git worktree remove` of `agent-a3ad648c…` and `agent-ab6e7d18…`; branches kept (recoverable); ≈ 2.17 GB disk |
| 2026-11-19 | Cleanup batch 2 (commit 8d15f419) | AM-002: "if something is unused let it go" (full text in `docs/spec-amendments.md`) | (1) `git worktree remove` of 3 clean merged worktrees (`structures-d9x`, `worktree-agent-a77bd…`, `worktree-agent-a7a16…`; branches kept; ignored files deleted with them); (2) `git rm --cached` of 52 tracked SITL `.BIN` (447.2 MB); (3) deleted all 232 `.BIN` on disk (2,848.4 MB; every run keeps `case.csv` + `result.json`); (4) `git rm` of 23 K09-L site copies (55.5 MB), `showcase/pages/overview-full.png`, `Inventory-Overview.html`, `analysis/cfd3d/out/viz/cfd3d_viz.json`; (5) rebuilt `VTOL-Review.html` without the old-hybrid CFD panel. Detail: `docs/repository-audit.md` batch 2 |
| 2026-11-19 | FFmpeg install (standalone executable) | Dillon: "Okay go ahead with that", after the ffmpeg explanation | `winget install Gyan.FFmpeg` (user scope), FFmpeg 9.0.2; used for the full decode of the four films (251702a2) |
| 2026-11-19 | Reproducibility reruns (landing_a.py, D-209 FEA, one SITL transition case Z5_gb0), an exception to the "no new sims until final" rule | Dillon: "Yes, rerun them", answering "Rerun the landing, FEA and one SITL case to confirm reproducibility?" | T-057, T-058; outputs to new names, committed results not overwritten |
| 2026-11-19 | Manual `/compact` (00:51 and 03:23) | typed by Dillon (his own action) | T-007 tests 1 and 2 |
| 2026-11-23 | Cleanup batch 3 | AM-029: "Yes, remove them" | 3 line-ending-only worktrees removed with --force, branches kept, about 3.55 GB (`docs/repository-audit.md` s3 batch 3) |
| 2026-11-23 | git push redesign/v1 (c6d027b6) | AM-032 "Yeah, push it"; AM-033 ("make sure to have the results available in the explored and GitHub") | CI + Pages green |
| 2026-11-24 | git push redesign/v1 (c6d027b6..71cab7a2: T-099..T-105, T-015, T-037, layout cleanup) | AM-041 ("cleaning up the file layout in the local folder and the github"), read by the conductor as covering this push; confirmation from Dillon requested for the non-layout commits | CI + Pages green, live #sims checked |
| 2026-11-24 | DaVinci writes to the org project API Test (scratch and snapshot branches, 367 objects, GLB, 129 + 76 STEP geometries; 836 MB of org storage) | AM-046 "Yes, use API Test and start the research", AM-047, AM-048 "Do all three", AM-049 | token in git-ignored .env; no agent prompts; branch deletion pending with Dillon (AM-050) |
| 2026-11-24 | git push redesign/v1 (71cab7a2..7cbaa3f9: T-047 / T-049 / T-059 final verification, Impeccable replay fixes, film card) | AM-041 and AM-036 ("keep working until you achieve this"), read by the conductor as covering it; confirmation from Dillon requested | CI and Pages checked after push |
| Pending | DaVinci access and spend; branch deletion | AM-003: no spend; AM-050: branch deletion is Dillon's | T-037 IN PROGRESS |
| Pending | Purchases | none before early Dec 2026 (ordering timeline) | none made |
| 2026-11-19..21 | Board choice O1-O6 for concept A mass/wing (D-216, T-072) | AM-005, AM-006, AM-009 | O4 then O4b |
| 2026-11-21 | Motor swap to SunnySky X2216 880KV (T-083) | AM-018: "I approve the swap and follow the definition of the reserve" | no purchase before early December; reserve by definition (`T082_data/bom_t082.py`) |
| 2026-11-21 | Drop the spare fifth motor | AM-019: "Go ahead with that" | 4 X2216 V3 short-shaft motors in Order 1, no BOM spare; reserve covers one replacement |
| 2026-11-23 | Test equipment | AM-030: "Keep what we have now, ..." | no press rig / testing machine bought; TP-4 / TP-12..14 use a borrowed force frame, else the T-082 lever rig |

**Approval-gate notes (re-check 2026-11-19, `docs/audits/2026-11-19-recheck-docs.md`):** the reflog entries `reset: moving to HEAD` (2026-11-09, -15, -17, -18 at 164c815a) are no-op resets written by `git stash` / `git reset` without a target, at 338e214a (11-09), 55815dba (11-15), 0a574ec1 (11-17) and 164c815a (11-18): HEAD did not move and no commit was lost (each entry's hash equals the entry before it; checked 2026-11-19). Other tracked edits in batch 2 (8d15f419), besides the deletions: rebuilt `build-manual.html`, `test-plan.html`, `VTOL-Review.html`; `redesign/site/app.html`, `redesign/site/index.html` (captions repointed); `docs/task-ledger.md`, `docs/repository-audit.md`; `docs/spec-amendments.md` (append only, AM-002/AM-003) and `docs/spec-integrity.sha256` (seal line for spec-amendments.md rewritten af2e3817… -> cebeca6b…; the spec's own line unchanged). 2026-11-19 01:58 local: `git checkout --` on 39 regenerated PDFs in `redesign/qp/A/drawings/out` (all except MEC-004.pdf, MEC-008.pdf, DRAWINGS-A.*): the discarded changes were the conductor's own `make_drawings_a.py --compose` output of minutes earlier, whose content should equal HEAD (the only composer change was the MEC-004/MEC-008 notes; the diff was not inspected before the checkout, so this is inferred, not shown); no one else's work; regenerable by the same command. Uncommitted tracked edits seen during the check were the in-flight agent edits of this program, committed in c62c1ea1 and 94a3a48a; none is irreversible. Held worktrees (pending Dillon): `.claude/worktrees/agent-a952e3335f2d57495`, `.claude/worktrees/morph-chart-bc71a6`, `.claude/worktrees/proof-chain-readable-c5026d` (only change: line endings of `tools/opencae-studio/launch_opencae.bat`). Kept, not held: `.claude/worktrees/agent-a738e3f4799ad7786` (branch `ui-redesign-survey`, unmerged; listed "kept" in `docs/repository-audit.md`).

## Reconciliation
- 2026-11-18: registry built from the full spec + AM-001; independent haiku check pending (T-011).
- 2026-11-22..23: AM-023 and AM-026 pauses (pause = stop agents, save partial work, checkpoint, commit); AM-024, AM-025, AM-027 resume / continue; AM-028 standing rule: do not ask "continue?" between steps, move to the next queue item, prompt Dillon only for a team decision or a problem. None lost; all in spec-amendments.md.
- 2026-11-23: T-008 recovery test (`docs/audits/2026-11-23-recovery-test.md`) found 8 procedure gaps; fixed in this file (steps 3 and 5, counts, header, pause state, this section, dependency gaps).
- 2026-11-23: AM-029 (batch 3 approved and executed, T-042) and AM-030 (keep current equipment; continue every doable task per AM-028) recorded; none lost.
- 2026-11-23: AM-004 (Opus consults replace Dillon while away 8+ h) lapsed; not a standing rule, no R-id needed.
- 2026-11-23: spec-amendments.md header names `tools/spec_guard.py`; the file does not exist, the seal check is `tools/ledger_audit.py` (0 errors). The header is inside the append-only region and was not edited (milestone audit F-12).
- 2026-11-23: milestone audit `docs/audits/2026-11-23-milestone-audit.md` (T-048 / T-055, full spec read) fixes applied: requirements roll-up, new rows R-GEN-05..R-GEN-08, T-094, status corrections, execution-plan T-064..T-094, change list `docs/audits/2026-11-23-milestone-fixes.md`.
