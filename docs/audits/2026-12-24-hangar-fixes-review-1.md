# Review 1, 2026-12-24: hangar branch H-1 (T-313, `std/concept-a-claims-core`)

**Verdict: CHANGES REQUIRED.** The rule "a limit with no confirmed value is never a PASS" still has holes, and one of them is new. Everything else on the branch holds.

- Blocking: 3 major findings, all in `core/hangar/claims/graph.py`. One small change closes all three (section 3). It was tried on a scratch copy.
- The four designs show no wrong status today because of F1 and F3. F2 has one live case, CL-A-WINDOW-MASS.
- The mass formula, the read count, the baseline rename and the import map are right.

Reviewed: commits 6558bd8b and 6cb33665 on hangar main 8dfc801, checkout `../dbf-hangar-h1`. Reference: `../dbf-hangar-audit` (8dfc801). Fresh reviewer, wrote none of it. Nothing was edited, committed or pushed in either checkout. "Reviewer probe" means a small claims graph built for this review and run on both cores.

## 1. Criteria

| # | Criterion | Result | Reason |
|---|---|---|---|
| 1 | A limit with no confirmed value is never PASS; a real FAIL stays FAIL | **FAIL** | F1, F2, F3, F4. Direct cases are right: no value, null, proposed claim, failed calculation, unknown reference, requirement. FAIL stays FAIL |
| 2 | No status change in the four designs; read count honest | PASS | Row by row, 115 + 3 x 93 claims: 0 status, value, limit or margin changes. 4 texts and 10 read flags per design changed. 40 + 58 became 30 + 68 |
| 3 | `mass_pred` | PASS | 1.978813818 without `gate`; 1.962531776 with `gate` 1.47. The three frozen designs: 93 PASS each |
| 4 | Baseline is a rename only | PASS | 296 entries before and after, 4 differ, only in that text. `baseline check` passes: 0 regressions |
| 5 | Tests pass and each new test proves its change; separation check | PASS with a gap | 190 passed, 7 skipped. One change has no test (F7). `check_separation.py --base 8dfc801` exits 0 |
| 6 | No path, e-mail or secret; trailers; honest message | PASS with a remark | No leak found. Trailers as the hangar CLAUDE.md asks. The message claims more than the code does (F8) |
| 7 | Nothing still needs the `P:req.mass_gate_kg` map | PASS | Re-import of both concept-a sources works without it (section 4). One ordering risk (F9) |

## 2. Findings

| Id | Severity | Finding | Evidence | Fix |
|---|---|---|---|---|
| F1 | MAJOR | **A limit of a limit still gives PASS.** X >= R and R >= S, with S only proposed: R is PROPOSED, X is PASS against R. `_limit_open` was added so R can feed other claims as an input, but `lookup` also uses it when R is a limit. | `../dbf-hangar-h1/core/hangar/claims/graph.py:212`, `:271`. Reviewer probe, all node orders. On a fresh import of our current claims with CL-A-MASS-PRED set to proposed: CL-A-WINDOW-MASS is PROPOSED, yet CL-A-MASS-GATE-ROOM is PASS, +8.5 %, against it | Section 3 |
| F2 | MAJOR | **A limit from a claim that is FAIL or STALE gives PASS.** Same as main, so not a regression, but criterion 1 names both cases. Live case in concept-a-reborn: CL-A-WINDOW-MASS is PASS against CL-A-MASS-PRED, which is STALE. | `graph.py:212` accepts "PASS", "FAIL", "STALE". Reviewer probe and `plane claim check` | Section 3. Decision needed: see the note under the fix |
| F3 | MAJOR | **New false PASS (regression).** A claim its author marked `status: PROPOSED`, whose own limit is also open, now counts as a confirmed input. Y, which uses it, is PASS. On main Y is PROPOSED. | `graph.py:288-290` adds the claim to `_limit_open` without looking at its own status; `graph.py:212`. Reviewer probe on both cores. No claim in the four designs has this mark today | Section 3 |
| F4 | MINOR | **A limit that is not a number gives PASS, "no limit".** Parameter value "1.0 kg", true, a list or NaN; assumption "about 1"; a claim whose calculation returns text. The schema allows any parameter value. | `graph.py:272` tests only the confirmed flag; `schema/claims.schema.json`, parameter `"value": {}`. All limit parameters in the four designs are numbers | `lim_open = not lim_ok or not is_number(lv)` |
| F5 | MINOR | **An open limit hides STALE.** Stored 9.0, recomputes to 1.0, open limit: WARN on main, SKIP on the branch. The drift message is lost. | `graph.py:288` stands before the STALE test at `:295` | Test STALE first, then the open limit |
| F6 | MINOR | **Limits that point at each other give a result that depends on the order in the file.** A >= B and B <= A: one is PASS and the other PROPOSED, and they swap with the order. Three in a ring: 3 different results. Main gives one result. The comment "guard, never read" is no longer true. | `graph.py:221`; `_check_cycles` (`graph.py:166-185`) follows calculation inputs only. No design has such a ring | Section 3 fixes rings made of limits only. For a limit that is computed from the claim itself, also let `_check_cycles` follow `limit.ref` |
| F7 | MINOR | **The coupon text has no test.** With "awaits planned test" removed on a scratch copy, no additional test fails. | `graph.py:298-299`; no match for "awaits planned" in `tests/` | One test: a claim with no calculation and a planned test shows the test id; with the test in state `run` it does not |
| F8 | MINOR | **Text says more than the code does.** (a) The message says a limit with "a value that is only proposed" is not PASS; F1 shows it can be. (b) It says feeding inputs is "unchanged"; F3 shows a change. (c) "gate kept for the frozen designs": concept-a-reborn also still uses the old form until its claims are imported again. (d) `PROVENANCE.md:34` has no entry for the D-286 formula. The D-277 port was recorded there. | Commit 6558bd8b; `calcs/concept_a.py:94`; `designs/concept-a-reborn/claims.yaml:3083-3092` | Correct the message with the fix; docstring "kept for claims files that still pass `gate`"; add D-286 to the PROVENANCE row |
| F9 | NOTE | **`mtow_g` must not change before the claims are imported again.** concept-a-reborn's claims file still reads it as the gate. With 2,163 g the hangar would compute 1.98471 kg instead of 1.97881 kg. Removing the map changes only the next import. | `designs/concept-a-reborn/claims.yaml:2287-2303`, `:3092`; formula run with gate 2.163 | T-314 / H-3: change `mtow_g` and `claims.yaml` in the same commit |
| F10 | NOTE | **Same hole on the value side, older than this branch.** A calculation that returns nothing, text or NaN gives PASS "computed, no limit", even with a numeric limit. | `graph.py:267`, `:301-302`; reviewer probe, same on main | Same place, same pull request if wanted: a claim with a limit and no number is not PASS |
| F11 | NOTE | **"Confirmed" only means "not empty" for parameters and assumptions.** 17 limits in concept-a-reborn come from parameters labelled UNVERIFIED and pass. Inputs follow the same rule. | `graph.py:200-215`; count over `claims.yaml` | None here. Tristan and Dillon may want the label shown |
| F12 | NOTE | **The deck line is now old.** It says 53 recomputed + 40 read for concept-a; the command now says 43 + 50. The line is dated 11-24. | `../dbf-hangar-h1/docs/deck/index.html:150-152` | Update when the deck is next touched |

## 3. Suggested fix for F1 to F5 (tried)

It also removes the shared state `_limit_open`, so the class gets simpler.

1. Delete the `self._limit_open` line and the `.add(cid)` line.
2. `def lookup(ref, as_limit=False)`, and for a claim:
   ```python
   recomputed = "calc" in n and unconf is None and (res.status == "PASS" if as_limit else not (res.status == n.get("status") == "PROPOSED"))
   ```
3. At the limit:
   ```python
   lim_ok, lv = lookup(lim["ref"], as_limit=True)
   lim_open = not lim_ok or not is_number(lv)
   ```
4. Move the `elif lim_open and is_number(now)` branch into the `else:` block, directly after the STALE test.

Result on a scratch copy:
- F1 to F5 closed. Rings made only of limits give one result.
- The branch's own tests pass, including the one that lets an open claim feed inputs.
- Fresh import of our current claims: same 105 PASS and 8 PROPOSED as without the fix.
- Across the four designs, one status changes: CL-A-WINDOW-MASS in concept-a-reborn, PASS to PROPOSED (SKIP).

**Decision for the conductor (F2).** That one change conflicts with criterion 2, and the row is not in `baseline.json`, so `plane baseline check` should then report it (expected, not run). It clears itself once the claims are imported again.
- Recommended: take the strict rule and land it together with the new import, or accept that one row by name.
- Alternative: use `res.status != "PROPOSED"` for limits. No design changes, and F1, F3 and F4 close (tried); F5 needs step 4 as well. F2 stays open. Then say so in the commit message.

New tests to add: limit of a limit, a STALE limit claim, an author-proposed claim with an open limit as input, a text limit, STALE with an open limit, the coupon text.

## 4. Checks run

| Check | Result |
|---|---|
| `plane claim check`, 4 designs, both checkouts | Frozen three: PASS, note line 53 + 40 became 43 + 50. concept-a-reborn: SKIP on both, 12 WARN and 5 SKIP on both, 4 texts changed, 40 + 58 became 30 + 68 |
| Read count | Right. The 10 claims per design use `lowest`, `highest`, `wing_flutter_lowest` or `gm_shifted`. Each function is only a `min` or `max` over a stored list (`calcs/concept_a.py:203-233`) |
| `recompute()` twice on one graph | Same result, 4 designs and all probes. The state is cleared at each call. It is not safe if two threads share one graph; no such use was found |
| `plane baseline check designs/concept-a-reborn` | pass. Known 296 (FAIL 50, SKIP 246), unchanged 296, regressions 0, improvements 0 |
| Same with `--base-ref 8dfc801` | pass. Lists 4 rows added ("awaits planned test T-A-HORN-RIB") and the same 4 check ids removed ("no calculation: proposed, not verified"), all SKIP. The text is part of the key, so a rename shows as one added and one removed. No failure is absorbed |
| Tests: calcs, claims, both import files, build index, baseline | 190 passed, 7 skipped ("DBF-Combined clone not present") |
| Tests, wider set: gates, validate, claim detail, viewer checks and static, tools, baseline, fidelity | 117 passed |
| Tests with one file set back to main, scratch copy | `graph.py`: 3 of the 4 new limit tests fail. `concept_a.py`: both new tests fail. `dbf_claims.py`: the map test fails. `_limit_open` taken out: the input test fails |
| The fourth limit test | `test_negative_margin_is_fail_even_when_the_limit_is_unconfirmed` also passes on main. It guards old behaviour; the builder said so |
| Import of the concept-a source (DBF-Combined a93f14da) without the map | 92 claims, all PASS. The helper claim CL-PDL-REQ-MASS-GATE-KG is gone; 1.47 kg is now a plain parameter |
| Import of our current source (DBF-Combined HEAD) | Branch: 0 FAIL, 105 PASS, 8 PROPOSED. Main: 3 FAIL, 13 PROPOSED, 97 PASS. The branch does its job |
| Other users of the map | None. The frozen designs and the test fixture carry their own copy in `claims.yaml`. `importers/dbf.py:502-506` still reads `req.mass_gate_kg` for `mtow_g`; that is T-314 |

On the scratch copies, 2 more tests fail on every run, with or without a change: they need the folder `designs/example-tailsitter-wing`, which was not copied. They pass in the real checkout.

For T-314 / H-3: 4 of the 8 PROPOSED claims in the fresh import are the coupons. The other 4 need the calculations `cg_added_mass` and `battery_wire`, which the hangar does not have yet.

## 5. Not covered

- The full hangar test run (`pytest -q -m ""`). CI must run it.
- `plane import dbf` end to end, and the viewer pages.
- The physics of the claims. Only the hangar's handling was reviewed.

## 6. Non-blocking suggestions

- **Simpler:** the fix in section 3 needs no shared state.
- **Remove:** with the map line gone, no entry of `PDL_MAP` uses a scale. The scaled path in `dbf_claims.py` (about 20 lines) serves only a test now. `scale_value` must stay, because the frozen designs use it. Decide with T-314.
- The hangar has its own task for this work, T210 in `../dbf-hangar-h1/ledger/items.yaml`. Name it in the pull request; "T-313" is our number and means nothing there.

## 7. Process

- One builder, per ledger row T-313 (tier H). Its report was read after the checks and agrees with them on tests, status and read flags.
- The report names commits fedac0d and 167d3ee. The branch has 6558bd8b and 6cb33665. The files are identical; only the messages changed.
- The builder reports it ran on Haiku 5.5. The trailer says Claude Opus 5.6, as the brief ordered. Correct it if the trailer should name the model that wrote the code.
- There is no agent log to check: the hooks are not used in this repo (`docs/reference/agent-standard/LOCAL.md`).
- The brief set the order that causes F5 and did not mention a limit of a limit (F1). These are gaps in the brief, not builder errors.
