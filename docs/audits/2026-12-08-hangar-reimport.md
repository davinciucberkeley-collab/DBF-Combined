# T-162 hangar re-import at a77e7de4 (D-283), LOCAL ONLY (2026-12-08)

Result: DONE locally, same 10 hangar-side claim FAILs as T-147 left visible on purpose, plus 2 SKIPs that read differently from T-147 (below). One commit on `design/concept-a-reborn/reimport-d283`, created from the T-147 tip d93185f. Nothing pushed, no PR, no network write, main untouched. Importer, core/ and calc code untouched. `plane baseline update` NOT run, baseline.json NOT committed. Raw output: `redesign/qp/A/mechanism/out/T162_data/`.

## Commands (dbf-hangar, `plane` = `.venv/Scripts/plane.exe`)
| Command | Exit |
|---|---|
| `git switch -c design/concept-a-reborn/reimport-d283 d93185f` (tree clean first) | 0 |
| `plane import dbf --dbf-root ../DBF-Combined --concept A --id concept-a-reborn` (5 m 23 s; 137 meshes) | 0 |
| `plane design set ... "bom.items[r09]" --kind remove --why ...` (zero-qty line, same deviation as 2026-12-05 / 12-06) | 0 |
| `plane claim import-dbf ../DBF-Combined A designs/concept-a-reborn` (115 claims, 209 parameters, 519 nodes) | 0 |
| `plane design set` max_thrust_n 11.7 on prp-001-ll/lr/ul/ur; `plane design set description` (D-283 text) | 0 x5 |
| `plane design validate designs/concept-a-reborn` | 1: 14 FAIL, 191 WARN, 91 not checked, 4 n/a, 819 PASS |
| `plane claim check designs/concept-a-reborn` | 1: 10 FAIL (all TypeError), 6 SKIP; 40 PASS recomputed, 58 PASS read from source |
| `plane baseline check designs/concept-a-reborn` (baseline.json is main's, not refreshed) | 1: Known 105 (FAIL 14, SKIP 91), Unchanged 72, Regressions 33, Improvements 29 |
| `plane bom cost designs/concept-a-reborn` | 0: $1408.12, 57 lines costed, 11 unverified |

## Commit (author Dillon Alcouffe, trailer Co-Authored-By: Claude Fable 5.2)
87f188d design re-import (CHANGELOG, claims, import-report, plane.yaml) plus the PROVENANCE.md row (source sha a77e7de4). `git status` clean; `git diff --stat d93185f..HEAD`: 5 files, +454 -346. No mesh file changed (137 meshes identical to T-147).

## Claim-check differences against T-147
Same 10 FAILs, all `TypeError ... unexpected keyword argument 'v_limit'` (hangar core lacks the D-277 inputs): CL-A-TW-FRESH-GATE, CL-A-TW-SAG-GATE, CL-A-WINDOW-GATE (tw_at); CL-A-TW-FRESH-PRED, CL-A-TW-SAG-PRED, CL-A-WINDOW-PRED (tw_at); CL-A-WINDOW-MASS (window_mass); CL-A-MOTOR-I, CL-A-PROP-RPM (motor_current_capped); CL-A-ESC-I (esc_required). No fewer, none new. Fix still needs Tristan's core change (see the 12-06 record).
Differences in SKIPs: T-147 recorded 3 SKIP and said CL-A-STALL-PRED passed in the hangar. Now 6 SKIP: CL-A-WINDOW-MASS-STATIC (`window_mass_static` not registered, a claim added at D-277) and CL-A-STALL-PRED (`stall_pred` not registered) plus 4 "no calculation: proposed, not verified" (CL-A-HORN-RIB-COUPON, CL-A-HORN-STALL-STEP, CL-A-ELEVON-TORSION-COUPON, CL-A-HORN-STALL-BENCH). The CL-A-STALL-PRED claim and calc text in claims.yaml are unchanged since T-147 and core is unchanged, so I could not explain why T-147 saw a pass; I did not re-run T-147's state to find out. Treat the STALL-PRED SKIP as the current fact (unrecomputed in the hangar, team value 17.88 vs 18 m/s).

## Validate FAILs (14)
T1.point_mass_location x2 (hrn-001 87.1 g = 5.1%, limit 3%; total 115.0 g = 6.7%, limit 5%), T3.mass (1714 g vs MTOW 1470 g), T3.static_margin (16.4% vs 5-15%; NP x 59 mm, CG x 22 mm) = the same 4 known categories as T-147, plus the 10 TypeError claims. WARN count 199 -> 191, PASS 811 -> 819. Baseline: T1.attachment_contact E-PWR-04 FAIL "no longer present" (improvement); the 33 regressions are the 10 TypeError FAILs, the window_mass_static SKIP and SKIP rows with changed text.

## What changed in the data since T-147 (48c039a0 to a77e7de4; D-281 to D-283), from the claims.yaml / plane.yaml diff
- Roll rate gains x 0.95 (D-282): roll rate 61.8 -> 61.6 deg/s, roll time 1.5 -> 1.47 s; pitch use 0.51 -> 0.50 (of 0.60).
- FC vibration gain margin 2.03 -> 2.13 (two claims); a related margin value 1.414 -> 1.385.
- Hinge damper fluid 35,000 -> 40,000 cSt (D-283): flutter claim title and the WNG-009-L/R descriptions; cold-servo factor values 28.5 -> 30.0 and 39.0 -> 40.0 / 35.5 -> 36.5 / 41.5 -> 42.0 in the flutter rows.
- BOM prices: a cost claim 1991.56 -> 1982.74 USD (team BOM $1,982.74), margin -104.91 -> -56.71 and 2104.91 -> 2056.71 on the related cost rows (as stored in the claims file; I did not interpret those rows). Hangar `plane bom cost` $1408.12 (was $1418.83, hangar roll-up counts only the imported lines; not the team total).
- Description refreshed to the D-283 text (gain margin 2.13, pitch use 0.50, roll gains x 0.95, 40,000 cSt). Source sha strings in plane.yaml and import-report now a77e7de4.
- Counts unchanged: 137 meshes, 115 claims, 209 parameters, 519 nodes.

## Deviations
1. r09 zero-qty BOM line removed with `plane design set --kind remove` (importer still emits qty 0; max_thrust_n 8.81 still re-applied to 11.7 by hand).
2. Hangar mass 1714 g and static margin differ from the team EST by the hangar's own method (unchanged from T-147).
3. Branch made from the T-147 tip (not origin/main), as instructed, so the commit chain is d93185f then 87f188d.

## Not carried by the importer
Same list as the 12-06 record (STEP, A.param, drawings, film, Explorer, sim replays, knowledge files, audits, proof sources, ledger docs).

## For Dillon to run (not run by me)
```
cd C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/dbf-hangar
git switch design/concept-a-reborn/reimport-d283
git push -u origin design/concept-a-reborn/reimport-d283
```
Then a PR as in the 12-06 record (change branch and sha to a77e7de4 / D-283).

## T-163 follow-up: the SKIP difference and the BOM figure (read-only in ../dbf-hangar; nothing run there, nothing edited)

SKIP cause, as far as the files show. Cause of the CL-A-STALL-PRED SKIP now: `CALC-A-STALL-PRED` has `function: stall_pred` (`designs/concept-a-reborn/claims.yaml:4324`) and the hangar calc table `core/hangar/calcs/concept_a.py` (CALCS, lines 270-300) registers `stall` but no `stall_pred` (same for `window_mass_static`); `core/hangar/claims/graph.py:246-247` turns an unregistered function into "unconfirmed", reported as SKIP (PROPOSED). `core/hangar/calcs/concept_a.py` was last changed by 40f2fc2 (2026-11-24, `git log` on that file), before T-147; I did not check the rest of `core/`.
Why T-147 differed: not found. What I compared: (1) `git show d93185f:designs/concept-a-reborn/claims.yaml` (the T-147 tip) and `87f188d`: both have `function: stall_pred` and `function: window_mass_static`, the same four `calc`-less horn / coupon claims (value '-'), and 115 claims; (2) `git diff 48c039a0 -- redesign/qp/A/proofs/` in this repo: `claims_a1_flight.py` (where `stall_pred` is defined, line 320) and the stall claim values are unchanged (`CALC-A-STALL-PRED` k_vs_ms 17.8758718014417 at both commits); (3) `graph.py:_evaluate`: with an unregistered function the claim uses its stored value for the margin (so a stored 18.063 gives FAIL, as on 2026-12-05, and a stored 17.876 gives margin positive then SKIP), which means a PASS for CL-A-STALL-PRED could not have been recomputed at T-147; the 2026-12-06 sentence "passes in the hangar now" most likely read the stored value 17.88 against 18, not a claim-check PASS. By the same files the six SKIPs (window_mass_static, stall_pred, four horn / coupon claims) should also have appeared on 2026-12-06, so the "3 SKIP" in that record is not reproduced by anything stored (the raw 2026-12-06 claim-check output was not kept under `mechanism/out/`: there is no T147_data). Treat 6 SKIP as the current fact; the 2026-12-06 count of 3 and the "passes" statement are unverified.
BOM figure: the hangar `plane bom cost` $1408.12 is goods only (57 lines costed; the importer line r09 with qty 0 is removed). `python -I redesign/qp/A/bom_a.py` prints Goods 1,408.12 (58 lines in the team BOM), then Tax 10.25 % 144.33, Shipping (EST) 76.82, FAA 5.00, Spend 1,634.27, Crash reserve 348.47, Total 1,982.74. Same number, different scope; the hangar figure leaves out tax, shipping, FAA and the reserve.


## Stall claim SKIP: comparison of the two calculations (AM-145, 2026-12-09, read-only)

- Ours: `redesign/qp/A/proofs/claims_a1_flight.py:320` `stall_pred(m, g, rho, s, cl, k)`: `vs = sqrt(2 m g / (rho s cl))`, returns `vs_ms` and `k_vs_ms = k vs`. It is the same body as `stall` (line 307); only the mass input differs (CL-A-MASS-PRED instead of the reference mass).
- Hangar: `core/hangar/calcs/concept_a.py:147` `stall(m, g, rho, s, cl, k)`: the same formula and the same two outputs. The table `CALCS` (line 271 on) registers `"stall"` and has no `"stall_pred"`.
- Hangar data: `designs/concept-a-reborn/claims.yaml` CALC-A-STALL-PRED has `function: stall_pred` with inputs m = CL-A-MASS-PRED, g, rho, s, cl = ASM-A-CLMAX, k: the same six inputs `stall` takes. `core/hangar/claims/graph.py:247` reports an unregistered function as unconfirmed, hence SKIP.
- History: the SKIP is not new. `plans/2026-11-20-standardization/u4.40/dryrun-log.md` lines 21 and 68 already list "SKIP: stall_pred (no calc registered)", and the claims.yaml at the T-147 commit d93185f has the same `function: stall_pred`. So the 2026-12-06 record's statement that CL-A-STALL-PRED passed in the hangar was wrong or was a stored-value read; it cannot have been recomputed.
- Conclusion: the two calculations are the same. The claim is skipped only because of the function name. Two ways to close it: (1) one line in the hangar table, `"stall_pred": stall` (hangar calc code, Tristan's); (2) on our side, register CALC-A-STALL-PRED on the `stall` function so the export says `function: stall` (data and our proof-chain source only; numbers unchanged). Neither done here.

## Stall claim: change made on our side and confirmed (AM-147, 2026-12-09)

- Our side: `redesign/qp/A/proofs/claims_a1_flight.py` registers CALC-A-STALL-PRED on the shared `stall` function. `python -I redesign/qp/A/proofs/run_all.py` on 2026-12-09: fails 0 of 114, CL-A-STALL-PRED 17.88 m/s against 18 m/s (unchanged), export `function: stall` (`redesign/qp/A/mechanism/out/T163_data/run_all_2026-12-09.txt`).
- Hangar trial, local and not kept: on branch `design/concept-a-reborn/reimport-d283` the one field in `designs/concept-a-reborn/claims.yaml` was changed to `function: stall`, `plane claim check designs/concept-a-reborn` was run, and the file was restored with `git checkout` (working tree clean, nothing committed, nothing pushed). Result: SKIP 6 to 5 (CL-A-STALL-PRED is no longer skipped), 41 PASS recomputed (was 40), the same 10 TypeError FAILs. Output: `redesign/qp/A/mechanism/out/T163_data/hangar_claim_check_stall_2026-12-09.txt`.
- Not done: the hangar branch still carries `function: stall_pred`; the next re-import brings the new name. CL-A-WINDOW-MASS-STATIC stays skipped (`window_mass_static` needs Tristan's calc table).

## Pushed and pull request opened (AM-160, AM-161, 2026-12-09)

Dillon pushed `design/concept-a-reborn/reimport-d283` (87f188d) as the shared account; on his instruction the pull request was opened against main: https://github.com/davinciucberkeley-collab/dbf-hangar/pull/16 (data only; 10 claim FAILs and the un-refreshed baseline are stated in its description). Not merged; merge is Tristan's / Dillon's.
