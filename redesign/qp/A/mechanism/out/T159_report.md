# T-159 report: material assignment through the API

Outcome: PARTIAL. A material object can be created with a density; a generic Reference relationship from geometry to material can be created. No confirmed "assign material" route and no mass readout. Details, quotes and ids: docs/integration/davinci-native-rebuild.md section 9.10; raw data in redesign/qp/A/mechanism/out/T159_data/.

Found: type `material` with `properties` object; `properties.density` must be a number (unit not stated). Geometry has no material field (6 spellings refused: `not a field of type "geometry"`). `references: {<material id>: "Reference"}` on the geometry produced `relationship.in.reference.<geometry id>` on the material.
Not found: whether that link is the editor's Assign Material; any mass (expected 1.42 g) on read-back; the `relationship` write shape (3 x HTTP 500 INTERNAL_ERROR in a row, then stopped; two further POSTs ran after the third 500 because the script did not break, both HTTP 201).
Next try (needs a session): in the editor assign the material to the geometry by hand, then GET the geometry and material to read the exact stored link shape, and rebuild non-preview to see if mass appears.
Objects created: 2 (material 4395d28c-be50-5fbf-aeec-9d76eb608e0f, geometry 440ec1d6-db49-5431-9893-4a0298ebad2b). Usage before and after identical (49.060351 USD, 1093 events, stale asOf). Token scan of T159_data: 0 files match.

## Part 2 (editor assignment check)
GET of both objects after Dillon's editor assignment: material unchanged (same modifiedAt, no new link, density 1129.4). Geometry only compiled (modifiedAt changed, children = OD/ID/L attributes, resolvedValues volume 1.25518e-06 m3, no mass, no density, no material field; references {} and relationship.out.uses {}). Conclusion: the assignment is not visible through the API on native-probe-2026-12-04 (not added, uncommitted editor state, or another branch). Stopped per instruction; no POSTs, no new objects. Usage 49.060351 USD / 1093 events at the start. Data: T159_data/part2_step1.json. Token scan: see below.

## Part 3 (importMaterial)
`const material = importMaterial(external("<material uuid>"));` as line 1 builds (preview HTTP 200) and the response carries `appliedMaterial` (id, name, appearance, physicalProperties) and `materials[].userData.materialId`. `physicalProperties.density` is 0 (my `properties.density` is not the key read), so no mass; `massProperties` has volume 1.25727e-06 m3 only. Three material overwrite attempts then gave HTTP 500 in a row (stopped). Remaining unknown: the stored density key/unit; needs the material edited by hand in the editor, then GET. See docs/integration/davinci-native-rebuild.md 9.10 part 3. Usage unchanged. Token scan done (0 matches).
