# T-194 report: claim detail in the inspector (A) and design links (B). Local drafts, nothing pushed

Repo dbf-hangar, both branches from origin/main 7343caf, in separate branches (B is not built on A). Evidence: `T194_data/` (README.md lists it). Author on every commit: Dillon Alcouffe (no-reply email); every message ends with the two required trailers (commits.txt). No commit touches designs/; each commit touches only core+tests, viewer+tests, or schema+tests(+ the generated docs/pdl/reference.md, see B).

## Feature A: `std/dillon-claim-detail`

Commits: a195f35 (core + test), f597060 (viewer + test + README).

What it does: the part inspector's claim rows now show `value 1.918 kg | limit <= 1.47 kg | margin -30.5%` under each claim, next to the title and the status the inspector already shows. Existing test ids kept; new id `part-claim-numbers`.

Data contract (`<id>.claims.json`, claims[]): the old `id, title, status, parts` plus `value`, `limit` (`{op, value}`), `margin`, `margin_abs`, `unit`, copied from `ClaimGraph.recompute()` results unchanged (null when the claim has no result; no rounding, no new computation in core); `unit` is the claim node's `unit` ("" when none). Margin as the graph defines it (calc.py `margin`): signed fraction of the limit, negative fails; when the limit is 0 it is a plain signed distance (`margin_abs` true). The viewer labels these the way `margin_text` does: `-30.5%`, or `+2 mm abs`. Formatting is in `viewer/lib.js` `claimNumbers` (4 significant figures for the value).

Files: core/hangar/index.py; tests/test_build_index_design.py (new `test_claims_json_carries_graph_numbers`; the existing MINI claims test was loosened from whole-dict equality to field checks because the dict gained keys); tests/test_claim_detail_js.py; viewer/lib.js; viewer/ui/inspector.js; viewer/README.md.

Look first: index.py `claims_json` (the recompute call is wrapped so a graph error leaves the numbers null, as before), then the `claimCells` function at the end of inspector.js.

Finding the reviewer should know: in concept-a-reborn the stored claim `status` is None for every claim, so the inspector shows no status text, only the new numbers (the real PASS/FAIL is in recompute, which I did not export because the task said only value, limit, margin). A failing claim therefore shows a negative margin with no FAIL word. Exporting the recomputed status would be a one-line follow-up; the owner should decide.

Screenshot read: `claims_1500.png` (pwr-001, 10 claims, each with its numbers; the inspector was scrolled to the claims; layout fine, long titles wrap). Edge check: `browser_check_A.py` / `_output.txt`: 10 claims listed, 10 number cells, first row text as above, c172-rc still loads, 0 page errors.

## Feature B: `std/dillon-design-links`

Commits: 78c3de2 (schema), b46d49d (core), a480976 (viewer).

Schema decision (R50, subtract first): nothing existing fits. The top-level schema is closed (`additionalProperties: false`). `files.drawings` / `files.photos` are `{path, note}` with `path` a relative path inside the design folder (no URLs, by design); `notes` and `description` are free text with no structure; `bom` items have a `url` but are per part. So one optional top-level field was added: `links: [{label, url}]`, `url` must match `^https://`, `label` min length 1, `maxItems` 8 (the schema uses no maxLength anywhere, so no string length limit was added; maxItems is my addition to keep the header short). No `schema_version` bump (that would need a migration and a new version row; links are not gated on a version). The generated `docs/pdl/reference.md` was regenerated in the schema commit because `test_reference_doc_is_current` requires it.

Data contract: `index.json` design entries gain `links`: the design's list exactly as written, or null (error entries: null). Viewer (`designLinks` in lib.js, render in modes/designs.js under the design id line, test id `design-links`): http(s) urls become `<a target="_blank" rel="noopener" data-testid="design-link">`; anything else is shown as text (`design-link-text`). Because the schema only allows https, the text branch only matters for hand-built or old indexes.

Files: schema/plane.schema.json, docs/pdl/reference.md, tests/test_pdl.py (`test_links_field_takes_https_label_url_pairs_only`); core/hangar/index.py, tests/test_build_index_design.py (`test_design_links_exported_unchanged_or_none`); viewer/lib.js, viewer/modes/designs.js, viewer/README.md, tests/test_design_links_js.py.

Look first: the schema block (about 20 lines) and its test, then `designLinks`.

Screenshot read: `links_1500.png`. Edge check `browser_check_B.py` / `_output.txt`: one real link with the https href, target `_blank`, rel `noopener`; a `javascript:` entry shown as text with no anchor; c172-rc has no links row; 0 page errors. Caveat: no design carries links yet (no designs/ change allowed), so the Edge check serves an index built from this branch for concept-a-reborn and c172-rc and then patches `links` into the concept-a-reborn entry of the temp index.json. The core export path is covered by the core test, not by the browser run.

### Proposed designs-only PR (not made): concept-a-reborn `plane.yaml`
```yaml
links:
- label: Explorer (build film, drawings sheet, simulation replays and FEA maps are sections of it)
  url: https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/
```
It needs the schema PR merged first, and per CLAUDE.md a designs PR must not touch core/.

## Verification
Per branch, outputs in T194_data/:
- New tests: A `A_core_tests.txt` (test_build_index_design.py + test_claim_detail_js.py: 17 passed); B `B_tests.txt` (test_pdl.py + test_build_index_design.py + test_design_links_js.py: 71 passed). Each new test failed before its change (core: missing key; js: missing export; schema: field refused).
- Fast suite (`-m "not slow"` is in pytest.ini): A 13 failed, 1972 passed, 17 skipped (`A_fast_suite.txt`); B 13 failed, 1973 passed, 17 skipped (`B_fast_suite.txt`). The failing ids (`A_failing_ids.txt`, `B_failing_ids.txt`) are identical to the 13 pre-existing ids in T190_data/failing_ids_on_origin_main.txt (diff empty); none new.
- node --check: `A_node_check.txt` (lib.js, inspector.js), `B_node_check.txt` (lib.js, designs.js).
- Edge: `browser_check_A_output.txt`, `browser_check_B_output.txt`, screenshots `claims_1500.png`, `links_1500.png` (both read). Servers on ports 8794 and 8795 were started by PID and killed; no listener left. B's suite ran from a temporary worktree (now removed) with PYTHONPATH set to its core. Working tree clean on std/dillon-claim-detail.

## Agree with the repo owner (Tristan) before a PR
- B adds a schema field. The team guide's full path (item 9 in docs/team-guide.md) says anything touching schema goes through a ledger task, your own tests, a PR, and a fresh reviewer run by Tristan. I did not read of a separate schema-owner sign-off beyond that, but treat it as needing his agreement. Points to settle: top-level name `links`; https only; maxItems 8; no `schema_version` bump; whether generated reference.md belongs in the schema commit.
- A: whether to also export the recomputed status (see finding), and the wording `margin` (+ `abs` when the limit is 0).
- Both: the 13 pre-existing failures on main.

## Not checked
- Dark theme and narrow widths.
- The repo's playwright viewer tests (slow, marked) were not run.
- Whether the Pages build (public) wants these claim numbers published.
- B's test runs used PYTHONPATH pointing at a temporary worktree (removed at the end) because the venv imports core from the main checkout.
