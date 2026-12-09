import os
os.chdir('C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined')
T = 'redesign/qp/A/mechanism/out/T158_data/'
tab = open(T + 'table_b1.md').read()
head = "| Part | Native exact V (mm3) | Repo V (mm3, analytic from the CAD dimensions) | V diff | Native mass vs repo mass (g) | Max bbox diff vs STEP (mm) | Result | Source |\n|---|---|---|---|---|---|---|---|\n"
wk = """| Test | Source (all `native/WORKAROUND_*.cadl.txt`) | Result (response) | Analytic | Verdict |
|---|---|---|---|---|
| a1 offset feature by extrude past + cut back | circle r5 extruded 20 forward (new), then rect 30x30 cut 15 forward, `target: boss` | 1 solid, bbox y -20..-15, exact V 392.699 (HTTP 200) | pi 25 x 5 = 392.699 | WORKS |
| a2 same, with a plate in the same document | plate rect 40 x 5 `new`, boss as a1 | 2 solids, V 8392.699, plate untouched (8000 + 392.699), bbox y -20..0 | 8392.699 | WORKS (the cut hits only its `target`) |
| b0 new extrude `reverse` | rect 20x20, 10, `reverse` | bbox y 0..10, V 4000 | 4000 | WORKS: reverse goes toward +y (forward is -y) |
| b1 cut `reverse` | b0 body, circle r3 cut 4 `reverse` | V 3886.903, bbox y 0..10 | 4000 - 113.097 = 3886.903 | WORKS |
| b2 cut `symmetric` | forward body (y -10..0), circle r3 cut 6 `symmetric` | V 3915.177 | 4000 - pi 9 x 3 = 3915.177 (distance 6 = total, +-3; per-side 6 would give 3830.4) | WORKS, distance is the total |
| b3 cut `reverse` on a forward body | tool y 0..4, body y -10..0 | HTTP 500 `CAD_OCCT_ERROR: OCCT difference failed: the cut removed no material: the tool sits clear of the body ... tool spans ... y -0.0 to 4.0` | tool clear of the body | Expected failure, confirms direction; a cut that removes nothing is an error, not silent |
"""
other = """- Extrude direction on `right_plane` (probe `CGE-010-C_rightplane`, V 265.07): bbox x 0..37.5, y +-1.5, z +-1.5, so forward on `right_plane` runs +x and the sketch (x, y) maps to world (y, z). On `front_plane` forward is -y; reverse is +y.
- Revolve (CGE-009): sketch on `front_plane` with x = radius and y = axial, `new Revolve(s, [0,0,1], 360, {...})` revolves about world z; polygon profiles with parameter expressions build (HTTP 200).
"""
usage = "`GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical both times (stale asOf, cannot prove no charge)."
rep = f"""# T-158 report: native batch 1 (2026-12-08)

Method: preview builds only (`preview: true`, nothing stored, no post, no agent route), runner `{T}run.py` (copy of the T-154 runner), sources `{T}native/`, full responses `{T}build_b1_out.json`, analysis `an_b1.py`, `cmp_b1.py`, STEP-vertex script `stepbb.py`. 14 part builds (12 parts, the doubler UR and a right_plane probe) and 6 workaround builds: 20 HTTP 200 and one expected CAD_OCCT_ERROR 500 (b3); never 3 server errors in a row. {usage}

Conventions. Each native part is about its own origin: tubes and rods have one end face centred on the origin and the axis along native -y (`front_plane`, forward); the doublers are revolves about native z, axial 0..36. The repo STEP parts are in world coordinates (the CAD places them with `at` / `rotate`). So the comparison is made on extents with the axes mapped by role (axial, radial, radial); for the tilted struts and doublers the STEP points were first transformed to the part frame by the inverse of the CAD pose (strut: at STRUT_S, rotate Z +-64.68 deg, wing.py:1493; doubler: at TUBE_X[A], rotate X TUBE_PHI[A] = 34.38 deg, wing.py:1430). STEP extents use the CARTESIAN_POINTs of the file (rim seam points, so radial extents of tilted parts are only as good as the seam points; the tapered doubler end radii 5.3 and 6.0 were read from the points). Native bounding boxes are from the mesh (tessellated, 0.004 to 0.016 mm under on round parts). Repo volume is the analytic volume of the CAD dimensions (a formula, not a STEP solid volume), so the volume column checks the dimensions were carried over exactly; the bounding box column is the independent check. Repo mass: CF 1600 kg/m3 (`common.py:217-218` `tube_g`; BUILD-GUIDE-A.md:63-66, 285, 343, 368); plugs PETG 1.27 g/cm3 (wing.py:502) with the repo mass from `printed_mass.json` (1.42 g, print basis).

{head}{tab}

Pass line: bbox within 0.1 mm per axis and volume within 1 %. 13 of 13 PASS; no misses. Notes: (1) the plug mass 1.597 g (density x volume) differs from the repo 1.42 g because the repo value is the print basis (ratio 0.889, `printed_mass.json`), not a geometry difference; volume and bounding box match. (2) CGE-009 taper: built with a Revolve profile (wing.py:728-733), volume 1066.43 equals `dbl_volume_m3()` (1066.43); the 4.8 mm exit hole (wing.py:1432-1436) is NOT modelled, so the native doubler is the uncut tapered sleeve. STEP taper orientation checked: the end with radius 5.3 mm is at part axial -47 for LL and +47 for UR; the native source puts the taper at axial 0 (LL form) or 36 (UR form). (3) FIN-002-L, CGE-005-L, WNG-004-L, WNG-005-L are identical to the R parts about their own origin; the pose differs (mirror), not the body. (4) CGE-005 tilt, FIN-002 axis |y| 383 and the pin positions are placements, not modelled here.

## Workaround tests

{wk}
{other}
## Classification verdicts

No NATIVE verdict was wrong: every NATIVE part tried built and passed. The NATIVE-EFFORT verdict for CGE-009 (taper in a revolve) is confirmed except for the exit hole, which was not tried. The two untested assumptions of the classification (offset by extrude and cut back; negative-direction cuts) hold.

## Not done

CGE-010-LR/UL/UR (same rod, lengths 12.5 / 12.5 / 13.0 mm from PIN_L, wing.py:720), the remainder of batches 2 and 3, any assembly placement.
"""
open('redesign/qp/A/mechanism/out/T158_report.md', 'w').write(rep)
sec = f"""
### 9.8 Batch 1 (T-158, 2026-12-08)

Preview builds only, no agent route, nothing stored. Full report `redesign/qp/A/mechanism/out/T158_report.md`; sources `redesign/qp/A/mechanism/out/T158_data/native/`. Conventions: own-origin parts, tube axis along native -y (front_plane forward); STEP bounding boxes compared by axis role (after the inverse of the CAD pose for the tilted struts and doublers); repo volume is the analytic volume of the CAD dimensions; CF 1600 kg/m3 (common.py:217-218), plugs PETG with the repo print-basis mass.

{head}{tab}

13 of 13 PASS (bbox <= 0.016 mm, volume 0.000 % on the exact field). The plug mass differs (1.597 vs 1.42 g) because the repo value is the print basis; the doubler taper was built with a Revolve profile, its exit hole was not modelled.

Workaround results (responses in `T158_data/build_b1_out.json`):

{wk}
{other}
{usage} No classification verdict was found wrong.
"""
open('docs/integration/davinci-native-rebuild.md', 'a').write(sec)
open(T + 'README.md', 'a').write("\nDone 2026-12-08: 13/13 PASS, workarounds a and b work. See ../T158_report.md and docs/integration/davinci-native-rebuild.md 9.8. Files: mk_b1.py (sources), run.py, an_b1.py, cmp_b1.py, stepbb.py, mk_report.py, build_b1(.json, _out.json), an_b1.json, cmp_b1.json, table_b1.md.\n")
import re
k = open('.env').read()
m = re.search(r'DAVINCI_API_KEY\s*=\s*(\S+)', k).group(1).strip('"\'')
pre = m[:8]
hit = []
for r, _, fs in os.walk(T):
    for f in fs:
        p = os.path.join(r, f)
        if pre in open(p, errors='ignore').read():
            hit.append(p)
for p in ['redesign/qp/A/mechanism/out/T158_report.md', 'docs/integration/davinci-native-rebuild.md']:
    if pre in open(p, errors='ignore').read():
        hit.append(p)
print('token prefix hits:', len(hit))
