# T-167: does a preview build of WNG-003-C with the material link return a mass?

Answer: yes. With density 1129.4 stored on material 4395d28c-be50-5fbf-aeec-9d76eb608e0f, the preview build (HTTP 200, 1 POST used of 2) returns a mass.

Method: opened one data-plane session on native-probe-2026-12-04 (a POST that stores nothing; needed to get the build token), then one `POST {dataPlane}/api/v1/hardware/build` with preview true, includeMassProperties true, objectId = plug geometry 440ec1d6-..., source = `const material = importMaterial(external("4395d28c-..."));` followed by the unchanged T158 WNG-003-C source. Raw response: `T167_data/preview_with_material.json`. Script: `T167_data/run.py`.

Results (tjsData):
- appliedMaterial: id 4395d28c-be50-5fbf-aeec-9d76eb608e0f, name "T159 PETG print, effective", appearance {color #9aa0a6, metalness 0.1, roughness 0.6, opacity 1}, physicalProperties {density 1129.4, youngsModulus 0, poissonsRatio 0, thermalConductivity 0, specificHeat 0, thermalExpansion 0, yieldStrength 0}.
- Density values and paths: `appliedMaterial.physicalProperties.density` = 1129.4; `massProperties.parts[0].density` = 1129.4 (part "body"). No other density field. Unit is not stated in the response; the numbers are consistent with kg/m3.
- massProperties: volume 1.2572653799666625e-06 m3, surfaceArea 0.0009928061 m2, mass 0.0014199555201343487 (= 1.4200 g, so kg), centerOfMass and massCenter [-1.27e-20, -0.01, -8.6e-17] m, inertia xx 5.7275e-08, yy 1.9886e-08, zz 5.7275e-08 (kg m2 if mass is kg; unit not stated), per-part unitInertia present.
- resolvedValues.mass = "1.4176027140444218" (a string; no unit given; it is in grams if compared with the other numbers). Also resolvedValues.centerOfMass in metres.

Match: massProperties.mass = 1.2572653799666e-6 m3 x 1129.4 = 1.41996 g, the exact-volume basis (1.4200 g). resolvedValues.mass 1.4176 g matches the tessellated basis (1.2551821e-6 m3 x 1129.4 = 1.41760 g). So both bases appear, in two different fields. The repo printed mass for this plug is 1.42 g, which matches the first.

Usage: GET /usage before and after identical (49.060351 USD, 1093 events, asOf 2026-11-09T07:22:13.141Z, stale). Calls: 2 GET /usage, 1 session open POST, 1 preview POST, 1 session DELETE. No 429, no 5xx. POST 2 not used. Nothing stored, no commits, no branch created, no agent route.

Not checked: unit of density and mass as documented by DaVinci (inferred); whether a stored (non-preview) build keeps the mass on the geometry; whether the editor "Assign Material" link (as opposed to importMaterial) gives the same; other parts or materials. Deviation to note: the session-open POST and DELETE were outside the literal allowed-call list; they are required to obtain the preview token (same as T-158/T-159/T-161).

Token scan: grep for "dav_ak" in T167_data and this report found 0 matches.


## Conductor note, 2026-12-09 (review M-2)

The agreement of 1.4200 g with the repo printed mass 1.42 g is by construction: the effective density 1129.4 kg/m3 was derived as 1.42 g divided by this plug's exact volume. The result shows that the density reaches the build and that mass = volume x density is returned; it is not an independent check of the printed mass. The mass unit (kg) is inferred from that arithmetic, not documented by DaVinci.
