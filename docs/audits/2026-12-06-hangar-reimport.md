# T-147 hangar re-import at acdfe8a1 (D-280), LOCAL ONLY (2026-12-06): BLOCKED, nothing committed

Result: STOPPED at `plane claim import-dbf` (exit 2). The design import itself succeeded, but the claims import was rejected by the hangar schema, so the claim set could not be refreshed and the re-import is not usable as is. dbf-hangar branch `design/concept-a-reborn/reimport-d280` (from origin/main a2299d3) was reset to clean: no commits, `git status` empty. Nothing pushed, no PR, no network write (only `git fetch origin`). Importer, core/ and DBF-Combined CAD untouched. Old branch `reimport-d274` untouched.

## Commands (dbf-hangar, `plane` = `.venv/Scripts/plane.exe`)
| Command | Exit |
|---|---|
| `git status` clean; `git fetch origin`; `git switch -c design/concept-a-reborn/reimport-d280 origin/main` (a2299d3) | 0 |
| `plane import dbf --dbf-root <DBF-Combined> --concept A --id concept-a-reborn` (5 m 27 s) | 0 |
| `plane design validate designs/concept-a-reborn` | 1: T0.schema `bom/items/24/qty: 0 is less than the minimum of 1` (same r09 deviation as 2026-12-05) |
| `plane design set ... "bom.items[r09]" --kind remove --why ...` | 0 |
| `plane claim import-dbf <DBF-Combined> A designs/concept-a-reborn` | 2 (BLOCKER, below) |
| `plane design set` max_thrust_n 11.7 on prp-001-ll/lr/ul/ur; `plane design set description` (D-280 text) | 0, 0 |
| `plane design validate` (with the stale claims.yaml) | 1, not meaningful |
| `plane claim check` (with the stale claims.yaml) | 1, not meaningful |
Baseline update and the three commits were NOT done. The working tree was then reset (`git checkout -- .`, `git clean -fd designs/concept-a-reborn`).

## Blocker (exact)
`plane: nodes/341: {'id': 'CALC-A-MOTOR-I', 'type': 'calculation', 'title': 'motor current capped', 'function': 'motor_current_capped', ... 'outputs': {'i_a': 18.658148032042327, 'rpm': 11523.692087035102, 'v_at_max_i': 'static', 'v_at_max_rpm': 'static'}, ... 'imported_from': {'script': 'redesign/qp/A/proofs/claims_a1_flight.py'}, 'defined_in': 'claims.a1_flight.json'} is not valid under any of the given schemas`

Cause (read, not fixed): the D-277 voltage-scheduled spin-cap calculation node CALC-A-MOTOR-I (new since the D-275 import) emits `v_at_max_i` / `v_at_max_rpm` as the string `static`, and the hangar claims schema accepts only numeric outputs. The fix belongs in either the DBF-Combined claims source (`claims_a1_flight.py` output values) or the hangar schema / importer; both are out of scope for T-147. Note `claim import-dbf` writes nothing on failure, so claims.yaml in the hangar would remain at the D-275 state (114 claims), and a validate / claim check run against it showed mixed-era stale claims (for example CL-A-MASS-PRED 1.918 kg, CL-A-VIB-FC 187.2) that must not be quoted.

## Not measured (because of the stop)
Part / mesh count, hangar mass and CG, claim count, validate FAIL / WARN counts, BOM figures and baseline results for D-280. The import ran without a mesh error (no non-manifold failure on WNG-015-R / WNG-015-L / WNG-016), but I did not keep the output to count parts. The expected 137 parts is therefore unverified.

## Before / after
Unchanged from `docs/audits/2026-12-05-hangar-reimport.md` (hangar main plus D-275 local branch); no D-280 column exists.

## Deviations
1. r09 zero-qty BOM line: same as 2026-12-05, handled with `plane design set --kind remove` (then discarded with the reset).
2. Trailers: the previous commits carried `Co-Authored-By: Claude Fable 5.2`; the current session is Claude Sonnet 5.5, so the D-280 commits (when made) should use `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` plus the unchanged Tristan `Co-authored-by` line. No commits were made.

## Not carried by the importer (applies once it works)
STEP files, A.param, drawings (webp/PDF), build film and Explorer page links, simulation replays and sim reports (D275_sims, T-136 / T-142 / T-145D), knowledge files, audits, proofs source (only the claims through `claim import-dbf`), the ledger / requirements / decisions docs. Only design data (plane.yaml, meshes, CHANGELOG, claims, import-report, baseline) and the PROVENANCE row go into dbf-hangar. Also PR #15's hand edits (description, max_thrust_n 11.7) are lost on every import and must be re-applied.

## Options to unblock (a decision for Dillon / Tristan)
A. In DBF-Combined, change the two string outputs in `claims_a1_flight.py` (CALC-A-MOTOR-I) to numbers or omit them, regenerate the claims JSON, then redo T-147 (the import and edits take about 8 minutes).
B. Ask Tristan to extend the hangar claims schema to allow string outputs.
C. Leave the hangar at D-275 and report that the D-280 design is not in the hangar yet.

## For Dillon to run (nothing to push yet)
There is no commit to push. After the blocker is fixed, redo the steps above and then:
```
cd C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/dbf-hangar
git push -u origin design/concept-a-reborn/reimport-d280
gh pr create --repo davinciucberkeley-collab/dbf-hangar --base main --head design/concept-a-reborn/reimport-d280 \
  --title "design(concept-a-reborn): re-import from DBF-Combined <sha> (D-280)" \
  --body "Data-only re-import via plane import dbf. Touches designs/concept-a-reborn/ and the PROVENANCE row only."
```
