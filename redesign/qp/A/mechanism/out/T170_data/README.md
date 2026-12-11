# T-170 plan and status (resume from here)
Repo: dbf-hangar, branch design/concept-a-reborn/bom-budget-mode (from reimport-d283 87f188d). Edit only viewer/.
Home chosen: existing BOM tab (viewer/ui/bom.js), no new mode.
Finding so far: plane.yaml bom.items (price, qty, supplier, component_ids, verified) is NOT written to viewer/data
(core/hangar/index.py design_entry writes glb/scorecard/rows/mass/parts only). What arrives: T8 scorecard rows
(T8.bom.verified.<id>: id, parts, sentence; T8.budget sentence) via rows.json.
Status: DONE. Branch design/concept-a-reborn/bom-budget-mode, commits 6345bf9 and c324da0. See T170_report.md. Evidence here: check_real_data.mjs/.out, browser_check.py/.out.
