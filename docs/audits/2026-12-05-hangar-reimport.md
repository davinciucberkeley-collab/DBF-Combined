# T-126 hangar re-import at 392e0638 (D-275), LOCAL ONLY (2026-12-05)

Result: DONE locally. Nothing pushed, no PR, no network writes. Importer and core/ untouched.
Attempt history: 1st try (31fb9fc6) and 2nd try (03dccaaf) failed on CGE-003-LL (`input is not manifold`; GLB fallback not watertight). The 3rd try (392e0638, solid motor cups) imported cleanly.

## Commands (all in dbf-hangar, `plane` = `.venv/Scripts/plane.exe`)
| Command | Exit |
|---|---|
| `git switch -c design/concept-a-reborn/reimport-d274 origin/main` (origin/main a2299d3) | 0 |
| `plane import dbf --dbf-root <DBF-Combined> --concept A --id concept-a-reborn` (about 4 min) | 0 |
| `plane design validate designs/concept-a-reborn` (first) | 1: `T0.schema` bom/items/24/qty: 0 is less than the minimum of 1 |
| `plane design set ... "bom.items[r09]" --kind remove --why ...` | 0 |
| `plane claim import-dbf <DBF-Combined> A designs/concept-a-reborn` (the importer does not rewrite claims.yaml) | 0 (114 claims, 208 parameters, 512 nodes) |
| `plane design set` x2: four motor `max_thrust_n` 11.7, and `description` | 0 |
| `plane design validate designs/concept-a-reborn` | 1: 5 FAIL, 198 WARN, 89 not checked, 4 n/a, 807 PASS |
| `plane claim check designs/concept-a-reborn` | 1: T9 FAIL on CL-A-STALL-PRED only (18.063 vs <= 18 m/s) |
| `plane baseline check` (before update) | 1: 23 "regressions", all SKIP rows whose text changed (new mec-009 / E-AVN ids); 0 new FAIL |
| `plane baseline update designs/concept-a-reborn` | 0 (94 known) |
| `plane baseline check designs/concept-a-reborn` | 0: pass, 94 unchanged, 0 regressions |
`plane build-index` was not run (it writes outside the allowed paths).

## Validate: the 5 FAIL (all known pre-existing categories, now in baseline.json)
T1.point_mass_location x2 (hrn-001 87.1 g = 5.1% of 1702 g, limit 3%; screws plus harness 6.8%, limit 5%); T3.mass (1702 g vs MTOW 1470 g); T3.static_margin (16.6% vs band 5-15%); T9.claim.CL-A-STALL-PRED (-0.4%, the one failing claim the team expects at D-275).
Claim WARNs (recompute differs from stored, not failures): CL-A-CG-TRIM-AFT, CL-A-PROP-RPM (stored 11523.7 vs recomputed 18.66, a unit mismatch in the hangar calc), CL-A-ESC-I.

## Before / after
| Item | Before (hangar main, 990bce6e era file at 559a54f8) | After (392e0638) |
|---|---|---|
| Meshes / components | 129 / 131 incl. point masses | 134 / 136 incl. point masses |
| Mass (hangar model, `plane mass`) | 1674.68 g | 1702.09 g (hangar model; the team's EST is 1.949 kg, the difference is the hangar model's own mass roll-up) |
| CG x (mm) | 21.88 | 21.43 |
| Claims | 111 | 114 (1 failing: CL-A-STALL-PRED 18.063 m/s) |
| CL-A-VIB-FC | not stored in main | 25.26 m/s2 PASS (+15.8%); NOT 29.79 (that was D-274, now D-275) |
| CL-A-COST-TOTAL | -- | 1991.56 USD PASS (+0.4%); NOT about 1,983 (D-274 figure) |
| BOM (`plane bom cost`) | $1418.74, 55 lines, 15 unverified | $1418.83, 57 lines, 19 unverified (hangar sums only costed lines; the team BOM $1,991.56 includes items outside it) |
| Baseline known | 94-era file | 94 (5 FAIL, 89 SKIP) |
The expectations in the brief (134 parts, 1.949 kg) hold for the part count; the 1.949 kg is the team's own claim value, not the hangar model's `plane mass`.

## The PR #15 hand edits
Both were lost (importer rewrites plane.yaml) and re-applied with `plane design set` and CHANGELOG `why`: description (text updated to D-275, 1.949 kg EST) and `max_thrust_n` 11.7 on prp-001-ll/lr/ul/ur. The importer still emits 8.81 N.

## Deviation (one)
The importer wrote BOM line r09 (RMRC 14x12 tube) with `qty: 0` (retired at T-115 / D-272), which fails the PDL schema (qty >= 1). I removed that line with `plane design set --kind remove` (CHANGELOG `why` records it; cost 0 USD so the total is unchanged). Not an importer patch. The importer will fail validation again at every future import until it skips zero-qty lines or DBF-Combined BOM-A.csv drops the row. Also: the importer moved cge-009-* component_ids from r09 to another BOM line (correct per source).

## Not carried by the importer (data-only scope)
STEP files, A.param, drawings (webp/PDF), build film and Explorer page links, simulation replays: not in plane.yaml (migration audit section 5 steps 4-6, hold for Tristan). Nothing else dropped that I could see.

## Commits on `design/concept-a-reborn/reimport-d274` (author Dillon Alcouffe, trailers Tristan co-author and Claude Fable 5.2)
1. 31e5540 design re-import (CHANGELOG, claims, import-report, plane.yaml, 53 meshes changed or added)
2. c9f38c1 baseline.json refresh
3. b6bc240 PROVENANCE.md row (source sha 392e0638)
`git status` clean. `git diff --stat origin/main..HEAD`: 59 files, +2072 -1464; only `designs/concept-a-reborn/` and `PROVENANCE.md`. LFS: 53 STL files changed or added, 3,872,852 bytes (3.7 MB) total (all 134 meshes in the folder are LFS-tracked).

## For Dillon to run (not run by me)
```
cd C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/dbf-hangar
git switch design/concept-a-reborn/reimport-d274
git push -u origin design/concept-a-reborn/reimport-d274
gh pr create --repo davinciucberkeley-collab/dbf-hangar --base main --head design/concept-a-reborn/reimport-d274 \
  --title "design(concept-a-reborn): re-import from DBF-Combined 392e0638 (D-275)" \
  --body "Data-only re-import via plane import dbf (134 parts). Touches designs/concept-a-reborn/ and the PROVENANCE row only. Known failures baselined (5 FAIL: point-mass share x2, MTOW, static margin, CL-A-STALL-PRED). PR #15 hand edits re-applied; zero-qty BOM line r09 removed for the schema."
```
Mention to Tristan: the importer emits qty 0 for retired BOM lines, and still emits max_thrust_n 8.81.
