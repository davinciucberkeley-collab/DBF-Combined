# Audit lane H2a: hangar claims, calculations and importer (T-288, AM-450)

Date 2026-12-22. Reviewer: Opus 5.6. Nothing was fixed. No simulation was run. No git state was changed.
M = hangar main 378d740 (`dbf-hangar-audit`). R = the uncommitted D-286 re-import (`dbf-hangar-reimport`). Raw outputs are in `redesign/qp/A/mechanism/out/T286_data/H2a/` (called `H2a/` below). DBF-Combined source read at cf3d1e3b (D-288).

**Verdict: FAIL today, and the fix is small and was tried.** One hangar formula is out of date (`mass_pred`). The other 35 of our 36 computed calculations give the same numbers in the hangar. I applied the fixes to a scratch copy. The claim check then gave 0 FAIL, 0 WARN and 4 SKIP, and all 4 SKIPs name the coupon test they wait for. The re-import needed no design edits by hand (one typo in my trial code was corrected in its output, see H2a-8).

Two limits on that result:
- A hangar PASS is weaker than it looks. 58 claims are only read from stored results, and 10 more that are counted as "recomputed" only pick the smallest or largest stored number (H2a-5, H2a-6).
- `plane claim check` still exits 1 while the 4 coupon tests are not done. That is honest and should stay.

## 1. Checks run

`plane.sh M|R <args>` in `H2a/` sets the folder and PYTHONPATH and prints `hangar.__file__`. The path was right on every run.

| Check | Result | Output |
|---|---|---|
| `plane claim check designs/concept-a-reborn` on M | 0 FAIL, 12 WARN, 5 SKIP, 98 PASS (40 computed, 58 read), exit 1 | `claimcheck_M.txt` |
| same on R | 3 FAIL, 5 WARN, 9 SKIP, 98 PASS (40 computed, 58 read), exit 1 | `claimcheck_R.txt` |
| Every claim with value, limit and margin, M and R | 115 rows each | `claims_M.txt`, `claims_R.txt` |
| Our 36 computed calculation nodes against the hangar function of the same name: at the source inputs, then 40 random +-3 % changes of the plain decimal inputs (lists and whole numbers held fixed) | 35 the same to 1e-9, `mass_pred` TypeError; same result on M and R | `compare_calcs_M.txt`, `compare_calcs_R.txt` |
| Claim, calculation and parameter nodes: ours (D-288) against M and R | differences listed in H2a-9 | `compare_claims.txt` |
| `plane design validate` on R | 51 FAIL, 8 WARN, 250 not checked (48 FAIL on 2026-12-21; the extra rows are BOM lines passing 30 days) | `validate_R.txt` |
| Scratch copy with the patch: full `plane import dbf` from D-288 | finished, 22 min 33 s on a busy laptop | `trial_import.txt`, `trial_diff_to_main.txt` |
| Scratch copy: claim import and claim check with the source fix of H2a-2 and H2a-3 | 0 FAIL, 0 WARN, 4 SKIP, 38 PASS computed, 68 read | `trial_claimcheck_final.txt` |
| Scratch copy: `pytest` on the 4 test files the patch touches | 132 passed, 7 skipped | `trial_pytest.txt` |
| Scratch copy: 2 selected tests of `test_build_index_design.py`, including the one that failed in T-266 | 2 passed | console only |

## 2. Findings

### H2a-1  The hangar mass formula is the old one; it causes all 3 FAILs and 5 of the 9 SKIPs on R
- Severity: MAJOR. Status: KNOWN OPEN (T-266).
- Evidence: hangar `core/hangar/calcs/concept_a.py:93` is `mass_pred(basic, gf, over, gate)` returning `basic * gf + over * gate`. Ours is `claims_a1_flight.py`, `mass_pred(basic, gf, over)` returning `basic * gf / (1 - over)`.
  - FAIL on R: CL-A-MASS-PRED, CL-A-MASS-GATE-ROOM, CL-A-MASS-USER.
  - SKIP on R because the mass has no value: CL-A-TW-FRESH-PRED, CL-A-TW-SAG-PRED, CL-A-WINDOW-PRED, CL-A-CRUISE-AVAIL, CL-A-STALL-PRED.
- Cause: D-286 changed our formula. The hangar was not changed.
- M hides this. Main recomputes 1.978820 kg because it puts 1.979 kg where the old 1.47 kg gate belongs (H2a-2). The right value is 1.978814 kg. The match is a coincidence.
- Fix (pull request 1): keep the old form for the older designs. `concept-a`, `concept-a-param` and `concept-a-test-refactor` have a claims file that uses it.
  ```python
  def mass_pred(basic, gf, over, gate=None):
      """D-286: the build-overrun allowance is a fraction of the predicted mass. `gate` given: the pre-D-286 formula, kept for the frozen concept-a designs."""
      if gate is None:
          return basic * gf / (1 - over)
      return basic * gf + over * gate
  ```
  No caller changes. New test in `tests/test_calcs_concept_a.py`: `(1.71424, 1.1174, 0.032)` gives 1.978813818, and with `1.47` added gives 1.962531776.
- Pass check: claim check on R has 0 FAIL and the five cascade SKIPs become PASS.
- Owner: hangar core (pull request for Tristan). Confidence: high, tried (`trial_patched_core_old_claims.txt`). The three older designs still show 93 PASS.

### H2a-2  Four WARNs: the importer swaps the retired 1.47 kg for today's 1.979 kg
- Severity: MAJOR. Status: NEW cause (T-266 listed the rows only).
- Evidence: `core/hangar/importers/dbf_claims.py:25` maps `P:req.mass_gate_kg` to `requirements.mtow_g` x 0.001.

| Claim | Stored (ours, at 1.47 kg) | Hangar (at 1.979 kg) |
|---|---|---|
| CL-A-TW-FRESH-GATE | 3.0608 | 2.2735 |
| CL-A-TW-SAG-GATE | 2.7033 | 2.0080 |
| CL-A-WINDOW-GATE | 23.84 % | 9.41 % |
| CL-A-STALL | 15.47 m/s | 17.95 m/s |

- Which side is right: our stored value matches the claim title ("at the 1.47 kg reference mass"). The hangar computes a different case under that title. Neither helps the design, because D-273 retired 1.47 kg and four claims at the predicted mass already exist.
- Fix, in order:
  1. **Remove (DBF-Combined).** Retire CL-A-TW-FRESH-GATE, CL-A-TW-SAG-GATE, CL-A-WINDOW-GATE and CL-A-STALL, with CALC-A-TW-GATE and CALC-A-STALL.
     - `claims_a1_flight.py`: delete the CALC-A-TW-GATE call (line 173), the claims at 178, 180 and 189, the `@kit.calc("CALC-A-STALL", ...)` decorator (line 305) and the claim at 313. Keep the plain function `stall`, because CALC-A-STALL-PRED uses it. Add "A-P1" to `verifies` of CL-A-TW-FRESH-PRED and CL-A-TW-SAG-PRED.
     - `claims_a0_base.py`: line 143, change the two `-GATE` ids to `-PRED`; line 170, drop "CL-A-STALL"; line 172, drop "CL-A-WINDOW-GATE".
     - `explain_a.py`: remove the entries at 192, 193, 206, 332, 460, 461, 465 and 476.
     - `tools/davinci_verify_a.py`: remove the CALC-A-STALL block (50-52) and "CL-A-WINDOW-GATE" at 108.
     - Keep `req.mass_gate_kg` in `gen_params_a.py:94` until pull request 2 is merged. Hangar main reads it at `dbf.py:502` and would stop with a KeyError.
  2. **Remove (hangar, pull request 1).** Delete the `P:req.mass_gate_kg` line from `PDL_MAP`, and the same line in `tests/test_import_dbf_v2.py:166`.
- Side effect: changing `mtow_g` in the hangar then no longer moves any claim. The claims take the mass from our parameters.
- Pass check: `python -I redesign/qp/A/proofs/run_all.py` exits 0 with 110 claims and 0 failing. The four WARNs are gone from the hangar.
- Owner: both. Confidence: high for the hangar side (tried). The `run_all.py` edit was imitated on copies of the claim files, not run.

### H2a-3  WARN on CL-A-CG-TRIM-AFT: our pack mass is wrong, the hangar is right
- Severity: MINOR. Status: NEW cause.
- Evidence: `gen_params_a.py:145` has `pack_g` 270.0 (bare pack from the listing). The CAD pack is 273.4 g with the XT90 connector (`cad/amodel/electrical.py:979`), and the 1.71424 kg aircraft mass is built from the CAD parts. The aft CG becomes 27.587 mm, not 27.530 mm. Limit 30.75 mm, so it still passes.
- Fix: `gen_params_a.py:145`, value 273.4, note "CAD PWR-001: 270 g listing + 3.4 g EST XT90 conversion". Run `run_all.py`. The "27.53 mm" in the simulation records stays, because that is the CG those runs used.
- Pass check: CL-A-CG-TRIM-AFT = 27.587 in `CHAIN.md`; no WARN in the hangar.
- Owner: DBF-Combined source. Confidence: high. Not checked: whether the 0.06 mm matters to any simulation (it is 2 % of the 3.2 mm margin).

### H2a-4  A claim whose limit cannot be computed is shown as PASS
- Severity: MAJOR. Status: NEW.
- Evidence: on R, CL-A-WINDOW-MASS is PASS with "computed, no limit" (`claims_R.txt`). It does have a limit: it must be at least CL-A-MASS-PRED, which had failed. The code is `core/hangar/claims/graph.py`, `_evaluate`: when the limit reference has no value, `limit` stays None and the claim falls through to PASS.
- Effect: a broken input removes a check without any sign of it.
- Fix (pull request 1), after the `elif unconfirmed:` branch:
  ```python
        elif lim is not None and is_number(now) and limit is None:
            status, msg = "PROPOSED", f"limit {lim.get('ref')} has no confirmed value"
  ```
  Test: `test_a_claim_whose_limit_has_no_value_is_not_a_pass` in the patch.
- Pass check: the new test passes. The three older designs still give 93 PASS (tried).
- Owner: hangar core. Confidence: high.

### H2a-5  Ten claims are counted as "recomputed" but only read stored simulation results
- Severity: MAJOR. Status: NEW.
- Evidence: `lowest`, `highest`, `wing_flutter_lowest` and `gm_shifted` return the smallest or largest of a stored list. Only `read_value` carries the `stored_result` mark (`core/hangar/calcs/__init__.py:13`).
- Claims affected: CL-A-FLUTTER-ELEVON-NOM, -HOT and -COLD, CL-A-FLUTTER-WING, CL-A-REVERSAL, CL-A-VIB-LOW, CL-A-VIB-HIGH, CL-A-VIB-FC, CL-A-VIB-GM, CL-A-VIB-GM-SHIFT.
- Fix (pull request 1), just above `CALCS = {` in `concept_a.py`:
  ```python
  for _f in (lowest, highest, wing_flutter_lowest, gm_shifted):
      _f.stored_result = True
  ```
- Pass check: the note line reads "38 PASS recomputed, 68 PASS read from source" after the full recipe.
- Owner: hangar core. Confidence: high (tried).

### H2a-6  58 of our 114 claims are only read; some of the read values are old
- Severity: MAJOR. Status: the old values are also reported by lane E1 (E1-9). The rest is NEW.
- Count: 114 claims of ours. 52 have a calculation the hangar can run, 58 are read, 4 have no calculation. After H2a-5 the honest split is 42 / 68 / 4. The hangar's 115th claim is a unit conversion it adds itself.
- Old values: the claims still store the D-279 / D-282 rounds, not the D-286 round (`mechanism/out/D286_sims/REPORT.md` lines 12-31).
  - Landing stroke 20.35 mm, current 20.52 mm. The old value is on the unsafe side (margin 7.5 % against 6.7 %).
  - Rib margin 0.025 against 0.028, lean 28.6 against 28.5 deg, roll 61.6 against 61.8 deg/s. These three are on the safe side.
  - Fix: in `gen_params_a.py` set `landing_stroke_mm` (line 268), `ms_rib_torsion`, `lean_belly_5ms_deg` (209) and `roll_a1_peak_degs` (203) from the newest reviewed round. That is lane S1's re-run (T-293) if it is accepted, otherwise D-286. The hangar cannot see this kind of error.
- Important claims that are only read, and what each would need:

| Claims | Margin today | Calculation needed |
|---|---|---|
| CL-A-MS-RIB | +0.025 | port the fin-rib R1 / R2 formula of the load-path script, with landing foot loads as inputs |
| CL-A-TIPOVER | +2.6 % | `tipover(edge_y, edge_z, cg_z, cg_x, x_ground)`, one arctangent; the geometry is in the CAD |
| CL-A-LANDING-STROKE | +7.5 % (6.7 %) | time simulation; keep as read, store run id and input mass beside it |
| CL-A-MS-BOND, -ARM, -ARM-BLADE, CL-A-MS-CUP-* | from +0.11 | `margin_of_safety(load, factor, area_or_section, allowable)` with load and section as parameters |
| CL-A-ROD-*, CL-A-HORN-*, CL-A-ELEVON-SKIN-*, CL-A-KEEPER-* | from 0.19 | closed formulas in `mechanism/linkage_loads_check.py`; port the bearing, shear-out, skin q = T / 2A and strap lines. The rib foam rows are a beam model: keep as read |
| CL-A-CG, CL-A-CG-HI, CL-A-CG-LATERAL | from 0.21 | the hangar already computes a CG from its parts; compare it with this value instead of reading ours |
| CL-A-ROLL-*, CL-A-PITCH-USE, CL-A-WIND-*, CL-A-CNBETA, CL-A-DIVERGENCE | from 0.13 | simulation results; keep as read |
| CL-A-COLL-*, CL-A-WIRE-*, CL-A-ASSY-* | 0 | gate outputs; keep as read |

- Recommendation: do not port these before ordering. Fix the old values. If one is ported, take CL-A-TIPOVER first (thin and one line).
- Owner: DBF-Combined source for the values; hangar core for ports, later. Confidence: high on the counts; the porting column is from reading the scripts, not tried.

### H2a-7  18 "sourced" joint ratings in the hangar describe a different joint
- Severity: MAJOR. Status: NEW.
- Evidence: `core/hangar/importers/dbf_ratings.py:128-153` holds ratings by edge id, written for the pre-D-202 aircraft. The ids now belong to other joints. Examples from M's `import-report.json` and our `interfaces.json`:

| Edge | Joint today | Rating used |
|---|---|---|
| E-MEC-08 | servo glued in its foam pocket | "pushrod buckling" 73 N |
| E-FIN-12 | foam fin fairing glued with CA | "rib saddle on spar" 2262 N |
| E-FIN-10 | lower rib fairing, foam-safe CA | "rib tube in fin root block" 5278 N |
| E-PRP-03 | propeller on its adapter nut | "motor screws in PETG" 744 N |
| E-CGE-14 | doubler on the arm tube | "V strut saddle" 377 N |

  Full list: E-CGE-05, -07, -09, -13, -14, -16, -17, -18; E-FIN-03, -04, -09, -10, -11, -12; E-MEC-08; E-PRP-01, -03, -07. There are 29 ratings of this kind in total.
- Effect: the rows `T2.joint_load`, `T2.joint_rf` and `T2.sim_drop_loads` for these joints PASS on a number for another part. The loads are small (0.1 to 28 N in the rows I read), so a real failure is unlikely. The evidence is still wrong, and it is labelled "sourced".
- Fix (pull request 2): delete the 18 ids from `DOC`. The importer's existing rules then give each joint a "derived" or "placeholder" rating from its own type and area. Add a guard so this cannot recur: store the part pair with each remaining `DOC` entry, and stop the import when the edge's parts do not match. Re-check the 11 that stay: arm sockets E-CGE-01 and -03 quote a 12x10 tube in a printed socket, and the arm is now 10x8 in a 6061 hub.
- Pass check: after a re-import, no `rating_basis: sourced` row names a part that is not in the joint; T2 rows still PASS.
- Owner: hangar core. Confidence: high on the mismatch (part pairs compared with our interface notes). The fix is NOT in the tried patch, so the new T2 results are not known.

### H2a-8  Importer gaps: cause and fix for each hand edit of T-266
- Severity: MAJOR. Status: KNOWN OPEN (T-266 step 3); causes NEW.

| Hand edit in T-266 | Cause | Side to change | Fix (pull request 2) |
|---|---|---|---|
| BOM r09 with qty 0 | `dbf_blocks.py` `bom_block` writes every row. R09 is a retired line kept for the record | hangar | skip rows with qty 0 |
| mtow_g 1470 | `dbf.py:502-506` writes the retired gate | hangar | `mass_pred(basic, growth, overrun)` from `params-A.json`: 1979 |
| max_thrust_n 8.81 | `dbf.py:573-575` is a typed number for the old motor | hangar | compute with `_full(...)` x derate from `params-A.json`: 11.54 N |
| four prices | the import overwrites a newer vendor read | both | importer keeps the hangar record when its date is newer than `BOM-A.csv`, and prints a line; we update `BOM-A.csv` (H2a-10) |
| "verified" records on 22 lines | same | hangar | same rule: price, url and record are kept together |
| stage notes and tools | `_dbf_dump.py:59` reads only the plan caption. The text is in `cad/a_build_steps.py` | hangar | read `title`, `line`, `check` and `tools` from `a_build_steps.BY_ID` |
| description | `dbf.py:490-493` is fixed text for the MN2212 aircraft | hangar | build it from the parameters, without margins that go out of date |
| (not listed) wing span 900 mm | `dbf.py:564` is a typed number; the CAD span is 950 | hangar | use the CAD constant `B` |
| (not listed) BOM ids with one digit | see H2a-11 | hangar | see H2a-11 |

- The value 11.7 N on main is also old. It is the thrust at the fixed 0.94 cap (11.70 N). With the D-277 schedule it is 11.54 N (`thrust.txt`), the basis of CL-A-TW-FRESH-PRED.
- Exact code: `H2a/hangar_trial.patch` (10 files, tests included). `git apply --check --ignore-whitespace` accepts it on 378d740. Two notes on the patch:
  - The full import ran before two small late edits: a brace typo in the planform line (I corrected the output file by hand) and the BOM id pattern of H2a-11. Both are in the patch. The full import was not repeated after them.
  - It drops the "before this step" text for 13 steps that place no part, because main does not carry it either. The hangar build view therefore does not show B0a, B0m, B0k, B1a, B1b, B2c, D0, E3b, E3h, E4p, E4b, E6a and E6 (cutting, threading and soldering), nor the 16 bench steps. The build guide does.
- Result of the tried import against main: the only differences are the description, thrust, span, commit strings, the b03 url and the BOM record dates (`trial_diff_to_main.txt`). The assembly block is identical to main (`trial_blocks.txt`).
- For lane H1: a 950 mm span does not clear the `T3.planform_matches_geometry` WARN. The declared rectangle is 0.2328 m2 and the hangar measures 0.2108 m2.
- Owner: hangar core. Confidence: high.

### H2a-9  The re-import R is at D-286, not D-288
- Severity: MAJOR. Status: KNOWN (R was made before D-288).
- Evidence (`compare_claims.txt`): R holds `mission.hover_s` 161.7 (ours 141.7), CL-A-CRUISE-AVAIL 203.36 s (ours 231.62 s, limit 201.6 s) and CL-A-COST-TOTAL $1,982.94 (ours $1,983.71). These are the only claim values that differ.
- Fix: do not commit R. Throw it away and re-import from the DBF-Combined commit that holds the source fixes. That import must carry `hover_s` 141.7, cruise 231.6 s, the V02 price and date, requirement A-D2's D-288 text, and any value changed by the other audit lanes (E1-1 may change the cruise claim).
- Pass check: first line of `claims.yaml` names the new commit; CL-A-CRUISE-AVAIL reads 231.62 s, or the value in `CHAIN.md` that day.
- Owner: hangar designs data. Confidence: high.

### H2a-10  The hangar had newer prices than our BOM
- Severity: MAJOR (budget). Status: NEW here; lane P1 confirms two of the three today.
- Evidence: hangar main holds vendor reads of 2026-12-18: W02 $68.33 (ours 63.34), V03 $134.17 (ours 129.01), S2 $7.38 at SkyGeek (ours 5.37 at Amazon). `docs/audits/2026-12-22-seller-pages-1.md` read the same W02 and V03 prices today and puts the total at $1,994.90, margin $5.10.
- With S2 at $7.38 as well, the total is $1,997.11 and the margin $2.89 (`thrust.txt`), before any SkyGeek shipping.
- Fix: update W02 and V03 in `BOM-A.csv` with date 2026-12-22. S2: Dillon picks the seller; the Amazon page was not readable today. Then run `bom_a.py` and `run_all.py`.
- Pass check: the import prints no "kept; update BOM-A.csv" line.
- Owner: DBF-Combined source, with lane P1. Confidence: high on the arithmetic; I did not open the seller pages.

### H2a-11  "avn-007 / avn-012 has no BOM line" is an importer pattern error
- Severity: MINOR. Status: the rows are known (T-266); cause NEW.
- Evidence: `dbf_blocks.py:21` and `dbf.py:80` look for `BOM ([A-Z]\d{2})`, a letter and two digits. Our ids S1, T1, T2, T3, T5 and T7 have one digit. 20 parts lose their BOM link. Two of them are bought parts, so they FAIL: `T8.bom.line.avn-007` and `T8.bom.line.avn-012`. `parts-a.csv` says "BOM S1 Zoro" for both.
- Fix (pull request 2, in the patch): `BOM ([A-Z]\d{1,2})\b` in both places. Test: `test_bom_block_links_one_digit_bom_ids`.
- Pass check: the two rows PASS after a re-import.
- Owner: hangar core. Confidence: high on the cause and the unit test; `validate` was not run on a fresh import with it.

### H2a-12  "wng-002 ... duplicated" in the assembly comes from the import too
- Severity: MINOR. Status: row known; cause NEW. Lane H1 owns the row.
- Evidence: `_dbf_dump.py:59` leaves out the plan's `BENCH` steps but not its second bench run, `SPAR_BENCH = ('A2b','A3','A4','A5')` (`a_assembly_plan.py:113`). The spar and its plugs are placed on the bench and again when the spar goes into the wing. `T7.assembly.once` fails.
- Fix: in `assembly_block`, add a part only the first time it is placed. Step A2 would then place nothing, and `tests/test_build_index_design.py:293-294` needs parts on every stage. So Tristan must choose: leave out `SPAR_BENCH` like `BENCH`, or let a stage have no new part.
- Owner: hangar core. Confidence: medium, not tried.

### H2a-13  The four coupon claims: keep the SKIP and say what it waits for
- Severity: NOTE. Status: KNOWN.
- Evidence: CL-A-HORN-RIB-COUPON, CL-A-HORN-STALL-STEP, CL-A-ELEVON-TORSION-COUPON and CL-A-HORN-STALL-BENCH have the value "-". They are the results of the planned test T-A-HORN-RIB.
- Fix (pull request 1): the SKIP text names the test, "awaits planned test T-A-HORN-RIB". The code is in the patch (`graph.py`).
- Do not remove the claims to get a clean screen. They are open tests.
- Owner: hangar core; bench test for the result. Confidence: high (tried).

### H2a-14  The hangar tests that compare with our source never run
- Severity: MINOR. Status: NEW.
- Evidence: the DBF-Combined path is typed as `C:/Users/trist/DBF-Combined` in `tests/test_import_dbf_reimport.py:40`. It is the default in `tests/test_calcs_concept_a.py:13` and `tests/test_import_dbf_v2.py:16`, which can also read the `DBF_COMBINED` variable. The 7 tests skipped here include them. Their expected numbers are old (93 claims, 43 steps). This is why the D-286 formula change was not noticed.
- Fix (later pull request, not needed for ordering): read the path from the `DBF_COMBINED` variable in `test_import_dbf_reimport.py` too. Compare `concept_a.py` with our claim files function by function, as `H2a/compare_calcs.py` does, instead of with a frozen count.
- Owner: hangar core. Confidence: high on the skip; the tests were not run against our folder.

### H2a-15  Small items
- NOTE: `import dbf --id` reads and writes `plane.yaml` in the Windows default encoding (`cli.py`, `import_dbf_cmd`). Today's file is plain ASCII, so nothing breaks. Fix: `encoding="utf-8"` on both calls.
- NOTE: `mass_itemised` and `pitch_use` are registered in the hangar, and our proofs no longer use them. The older designs do. Leave them.

## 3. Calculation comparison

"Same" means the same numbers to 1e-9 at our inputs and at 40 changed input sets. Inputs are read from our parameters unless noted. Limits and directions are the same on both sides for every claim, except that CL-A-STALL and CL-A-STALL-PRED read the cruise speed from the design (18 m/s on both sides).

| Function | Our calculation | Result | Input note |
|---|---|---|---|
| mass_pred | CALC-A-MASS-PRED | **DIFFERENT** | H2a-1 |
| cg_trim | CALC-A-CG-TRIM | Same | pack mass from the part, 273.4 g against 270 g (H2a-3) |
| static_margin | CALC-A-SM | Same | chord from the design, 245 mm both |
| tw_at | CALC-A-TW-GATE | Same | mass swapped (H2a-2) |
| tw_at | CALC-A-TW-PRED | Same | - |
| stall | CALC-A-STALL | Same | mass swapped (H2a-2) |
| stall | CALC-A-STALL-PRED | Same | registered as `stall_pred` in M's old claims file, so it SKIPs on M; fixed on our side (AM-147) |
| window_mass | CALC-A-WINDOW-MASS | Same | - |
| window_mass_static | CALC-A-WINDOW-MASS-STATIC | Same | - |
| motor_current_capped | CALC-A-MOTOR-I | Same | - |
| esc_required | CALC-A-ESC-REQ | Same | - |
| cruise_need | CALC-A-CRUISE-NEED | Same | cruise speed from the design, 18 both |
| endurance | CALC-A-ENDURANCE | Same | hover_s old on R (H2a-9). Rpm bracket 12,000 in the hangar, 14,000 in ours; no effect at hover |
| fence_bound | CALC-A-FENCE | Same | - |
| yaw_authority | CALC-A-YAW | Same | - |
| cuts_required | CALC-A-CUTS | Same | no claim uses it |
| structure_mass | CALC-A-STRUCT | Same | - |
| flutter_line | CALC-A-FLUTTER-LINE | Same | - |
| lowest | FLUTTER-ELEVON x3, REVERSAL, VIB-HIGH, VIB-GM | Same | stored data only (H2a-5) |
| highest | VIB-LOW, VIB-FC | Same | stored data only |
| wing_flutter_lowest | FLUTTER-WING | Same | stored data only |
| gm_shifted | VIB-GM-SHIFT | Same | stored data only |
| bridge_tau | BRIDGE-TAU-F2, -S2 | Same | - |
| vib_low_limit, vib_high_limit | VIB-LOW-LIMIT, VIB-HIGH-LIMIT | Same | - |
| servo_factors | CALC-A-SERVO | Same | - |
| bom_cost | CALC-A-COST | Same | rows old on R (H2a-9) |
| schedule | CALC-A-SCHED | Same | - |
| box_fit | CALC-A-BOX | Same | - |
| read_value | 58 `-READ` calculations | Same | returns the stored value |
| scale_value | hangar only | - | unit conversion; unused after H2a-2 |
| mass_itemised, pitch_use, sum_values | hangar only | - | not used by our proofs |

Why each WARN on M appears:
- CL-A-MASS-PRED, -GATE-ROOM and -USER, CL-A-TW-FRESH-PRED, CL-A-TW-SAG-PRED, CL-A-WINDOW-PRED, CL-A-CRUISE-AVAIL (7): main's claims file is the D-283 snapshot (a77e7de4, 1.9625 kg) and the hangar computes at 1.9788 kg. A D-288 import clears them.
- CL-A-TW-FRESH-GATE, CL-A-TW-SAG-GATE, CL-A-WINDOW-GATE, CL-A-STALL (4): H2a-2.
- CL-A-CG-TRIM-AFT (1): H2a-3.

## 4. Recipe: from today's main to a clean claim check

`plane` means the command form in the T-266 report, with PYTHONPATH on the branch's own `core`.

1. **DBF-Combined commit.** H2a-3 (pack mass), H2a-2 step 1 (retire four claims), H2a-10 (prices), H2a-6 (stored values), then the accepted fixes of the other lanes.
   - Prove: `python -I redesign/qp/A/proofs/run_all.py` exits 0, 110 claims, 0 failing; `python -I redesign/qp/A/bom_a.py` total at or under $2,000.
2. **Pull request 1 to Tristan, claims core.** `calcs/concept_a.py`, `claims/graph.py`, the one line in `importers/dbf_claims.py`, and the tests in `test_calcs_concept_a.py`, `test_claims.py`, `test_import_dbf_v2.py`. About 15 lines of code.
   - Prove: `pytest tests/test_calcs_concept_a.py tests/test_claims.py tests/test_import_dbf_v2.py` passes. Claim check on main shows the same 12 WARN and 5 SKIP as today and 0 FAIL (tried).
3. **Pull request 2 to Tristan, importer.** `importers/dbf.py`, `dbf_blocks.py`, `_dbf_dump.py`, `dbf_ratings.py` (H2a-7) and `test_import_dbf_reimport.py`.
   - Everything except H2a-7 and H2a-12 is in `hangar_trial.patch`. Needs pull request 1, because it calls the new `mass_pred`.
   - Prove: `pytest tests/test_import_dbf_reimport.py` passes.
4. **Pull request 3, designs data only.** Start from the new main, not from R. Order matters: the plane import reads the BOM records it must keep from the existing `plane.yaml`.
   - `plane import dbf --dbf-root <DBF-Combined> --concept A --id concept-a-reborn`
   - `plane claim import-dbf <DBF-Combined> A designs/concept-a-reborn`
   - Prove: no "kept; update BOM-A.csv" line, and no `plane design set` needed.
   - Prove: `plane claim check designs/concept-a-reborn` prints exactly this, exit 1:
     ```
     T9 SKIP
     T9.claim.CL-A-HORN-RIB-COUPON SKIP: awaits planned test T-A-HORN-RIB
     T9.claim.CL-A-HORN-STALL-STEP SKIP: awaits planned test T-A-HORN-RIB
     T9.claim.CL-A-ELEVON-TORSION-COUPON SKIP: awaits planned test T-A-HORN-RIB
     T9.claim.CL-A-HORN-STALL-BENCH SKIP: awaits planned test T-A-HORN-RIB
     note: 38 PASS recomputed, 68 PASS read from source (...)
     ```
   - Prove: `pytest tests/test_build_index_design.py` passes.
   - Refresh `baseline.json` only after lane H1's rows are settled, so that no new failure is recorded as known.
5. **After the coupon tests (TP-16 to TP-18).** Give the four claims their measured values and set the test node to done. Only then can the claim check exit 0. A claim without a calculation always shows SKIP in the hangar today, so this needs either a `read_value` parameter on our side (the simplest) or one more core change.

## 5. Checked and found sound

- 35 of 36 computed calculations match ours, including the propulsion model, endurance, cost and schedule.
- No claim is missing in the hangar, and there are no extra ones apart from the unit conversion. No limit direction differs.
- The hangar's part masses add up to 1714.24 g, equal to our `mass.basic_cad_kg`.
- Stage notes and tools on M and R equal `a_build_steps.py` for all 48 steps (`stepcheck.txt`).
- `core/` and `tests/` are the same on M and R. Only the four files T-266 named differ.
- The T-266 counts and error texts for the claim check are confirmed. One correction to its text: 115 is our 114 claims plus the hangar's own unit conversion.

## 6. Not covered

- The validate and baseline rows (lane H1), except H2a-11 and H2a-12, whose cause is in the importer.
- The hangar viewer (lane H2b). The full hangar test suite was not run on the patch, only the files named in section 1.
- A full import with the final version of the patch (see H2a-8), and any import with the H2a-7 change.
- `run_all.py` with the source edits of H2a-2 and H2a-3. They were imitated on copies of the output files.
- Whether the stored simulation results are right. Seller pages. MCP and other import paths.

## Process

- Role: one reviewer (Opus 5.6), launched by the conductor for T-288. No agents were launched.
- Criteria used: the T-288 acceptance text ("every FAIL, STALE and SKIP claim has a cause, fix and owner": PASS for the claims part of the lane); CLAUDE.md working rules; `docs/reference/REVIEW-STYLE.md`; hangar `standards/claims.yaml#recompute_rel_tol`.
- `plans/agent-log.jsonl` does not exist in this repo (`LOCAL.md`: the hooks are not adopted), so there is no agent log to score.
- Scratch copy of the hangar: `the session scratch folder (`scratchpad/hg`)`. It can be deleted. The patch is kept in `H2a/`.
