import os, json, re
os.chdir('C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined')
T = 'redesign/qp/A/mechanism/out/T158_data/'
rows = json.load(open(T + 'cmp_b2.json'))
# effective density note into the plug sources (comment only)
for p in ('WNG-003-C', 'WNG-004-R', 'WNG-004-L', 'WNG-005-R', 'WNG-005-L'):
    f = T + 'native/' + p + '.cadl.txt'
    s = open(f).read()
    if 'effective density' not in s:
        s = ('// effective density, print with infill: 1.42 g (repo printed mass, redesign/qp/A/cad/amodel/printed_mass.json via common.py:202-208) / 1257.27 mm3 = 1.1294 g/cm3 (PETG solid is 1.27 g/cm3, wing.py:502). The API route to set it was not found (T158 report, material probes).\n' + s)
        open(f, 'w').write(s)
lines = []
for r in rows:
    k = r['part'].replace('_hole', ' (with exit hole)')
    src = r['part'].replace('_hole', '_with_hole')
    lines.append(f"| {k} | {r['V']:.2f} | {r['Vrepo']:.2f} | {r['vd']:+.3f} % | {r['native_ext']} vs STEP {r['step_ext']} | {r['dstep']:.3f} | {r['res']} | `native/{src}.cadl.txt` |")
tab = "| Part | Native exact V (mm3) | Repo V (mm3, from the constructor dimensions) | V diff | Extents native vs STEP (mm, sorted by role) | Max extent diff vs STEP (mm) | Result | Source |\n|---|---|---|---|---|---|---|---|\n" + '\n'.join(lines)
mat = """| Spelling tried on the plug source | Response (HTTP 500 compile errors, not server faults) |
|---|---|
| `{ ..., material: "PETG" }` in Extrude options | `CAD_INVALID_FEATURE_CONTRACT: Extrude option "material" is not supported; use operation, target, direction, and optionally suppressed/tags.` |
| `{ ..., density: 1129.4 }` in Extrude options | same message for "density" |
| `const m = material("PETG", { density: 1129.4 });` | `CAD_BUILD_ERROR: m: Expected a solid for material solid, got string.` (`material` exists as a callable that expects a solid, meaning unclear) |
| `setMaterial(body, {...});` and `body.material = "PETG";` | `CAD_NON_CANONICAL_STATEMENT: Only colorOverride({...});, instance.fix();, and instance.place({...}); expression statements are allowed at the top level.` |
| `colorOverride({ color: "#00ff00", density: 1129.4 });` | `CAD_BUILD_ERROR: colorOverride: unknown appearance option "density".` |
| `new Material({...})` | `CAD_UNKNOWN_FEATURE_CLASS: Unknown feature class "Material".` |
| `const density = parameter(1129.4, 1, 20000, 1);` | builds (HTTP 200) but nothing reads it; the response `massProperties` holds volume, surfaceArea, centerOfMass, unitInertia per part, no mass or density field |

Docs: `docs.davinci-app.com/llms.txt` has no Material page. The v5.0.0 release note says "Added Material objects with a dedicated materials editor, PBR properties, and nested material libraries" (separate objects, not a source-level option), and the Geometry page says mass is stored in grams only for Onshape-linked geometry. The preview route has no way to set a material or density, so a printed part cannot report its printed mass natively; the effective density is recorded in each plug source header and here: plugs 1.42 g / 1257.27 mm3 = 1.1294 g/cm3 (effective density, print with infill; repo mass `redesign/qp/A/cad/amodel/printed_mass.json`, loaded at `common.py:202-208`). Native mass would then be volume x 1.1294 g/cm3 = 1.42 g. Stator/rotor repo masses are PETG 1.27 g/cm3 x volume (wing.py:640, 642), so their effective density is 1.27."""
doubler = """Doubler exit hole (fix 1). Repo: radius HOLE_R 2.4 mm at s = +-HOLE_S 18 mm (wing.py:714), cylinder along the tube-frame Z from 4.0 to 7.5 mm on side SIG (wing.py:1434-1435, common.py:90). Native: a revolve (taper) then a cut Extrude of a circle on `right_plane` at axial 29.0 mm (LL) or 7.0 mm (UR), distance 7.5, direction `reverse` (LL, sig -1) or `forward` (UR), `target: body`; it starts at the axis plane because the bore is empty there. Native exact volume 1049.73 mm3 (both) = 1066.43 - 16.70, the removed volume from a quadrature of the repo hole geometry (the STEP volume itself cannot be read without a CAD kernel; the STEP has 72 points on the hole, 4.8 mm wide in axial, on the SIG side). `reverse` on a cut works here as in b1."""
verd = """Classification verdicts found wrong or incomplete: (1) FIN-006 and FIN-010 are NATIVE as constructed (native extents equal the constructor, 0.000 mm), but their STEP files are trimmed by `ctx.seat` cuts against other parts (STEP extents 27.61 x 12.53 mm for FIN-006 and 21.73 x 5.24 mm for FIN-010 against 27.78 x 13.40 from the constructor), so they MISS the STEP pass line; they are NATIVE-EFFORT in practice (the seat cuts come from the wing core and clamshell, which stay STEP). (2) WNG-013-L/R were not built: the STEP is cut by the seat to the spar (12 mm hole), the servo-lead slot (R only, electrical.py:1866) and an I2C hole whose position was not read; whether the STEP carries them is not known, so the plate was skipped, not guessed. (3) The `material` callable exists but its meaning is undocumented."""
rep_add = f"""

# Batch 2 (T-158, 2026-12-08, later)

Same method: preview builds only, nothing stored, no agent route, sources `{T}native/`, responses `{T}build_b2_out.json`, scripts `mk_b2.py`, `cmp_b2.py`, `mk_report2.py`. 21 part builds (HTTP 200) and 8 material probes (7 compile errors, HTTP 500 `CAD_*`, the 8th built). `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical. Extents for axis-aligned parts are compared sorted by size (the native axis order differs from the world axes); the doublers in the tube frame (inverse CAD pose, as batch 1).

## Fix 1: doubler exit hole

{doubler}

## Fix 2: printed-part mass (material route)

{mat}

## Parts

{tab}

Result: 17 of 21 builds PASS (the doublers with hole, CGE-010-LR/UL/UR, CGE-004, GER-002 x4, WNG-009 L/R, WNG-010 L/R, WNG-015 L/R, WNG-016), 4 MISS (FIN-006-R/L, FIN-010-R/L, native equals the constructor but not the seat-trimmed STEP). Volumes equal the constructor volumes (0.000 %); the volume reference is the constructor geometry, not a STEP solid volume. Skipped: WNG-013-L/R (see below). FIN-001-L/R are the T-154 tube (identical about its own origin) and were not rebuilt.

{verd}

Running total of native parts validated (bbox <= 0.1 mm to STEP, volume <= 1 %): 17 before this batch (4 in T-154, 13 in batch 1) + 15 new in this batch (CGE-010-LR/UL/UR, CGE-004, GER-002 x4, WNG-009 L/R, WNG-010 L/R, WNG-015 L/R, WNG-016) = 32. The two doublers (LL, UR) were already counted and are now also validated with the hole. Not validated: FIN-006/010 (4 parts, built, MISS vs STEP) and WNG-013 (2 parts, skipped).
"""
open('redesign/qp/A/mechanism/out/T158_report.md', 'a').write(rep_add)
sec = f"""
### 9.9 Batch 2 (T-158)

Preview builds only, no agent route, nothing stored; full text in `redesign/qp/A/mechanism/out/T158_report.md` (Batch 2) and sources in `redesign/qp/A/mechanism/out/T158_data/native/`. `GET /usage` before and after: usd 49.060351, 1093 events, asOf 2026-11-09T07:22:13.141Z, identical.

{doubler}

Material / density: no source-level route found. {mat}

{tab}

17 of 21 PASS; the 4 misses are FIN-006/010 (STEP trimmed by seat cuts). Running total of validated native parts: 17 + 15 = 32.

{verd}

New grammar facts: `right_plane` sketch (x, y) maps to world (y, z) with forward = +x; a cut `reverse`/`forward` on `right_plane` works with `target`; a revolve profile about native z built stators and rotors as one polygon; polygons of 25 to 37 points and a revolve with 10 points build; `parameter()` named density is accepted but unused.
"""
open('docs/integration/davinci-native-rebuild.md', 'a').write(sec)
open(T + 'README.md', 'a').write("\nBatch 2 done 2026-12-08: 17/21 PASS (4 FIN-006/010 MISS vs seat-trimmed STEP), doubler hole built, material route not found, WNG-013 skipped. Files: mk_b2.py, cmp_b2.py, mk_report2.py, build_b2(.json,_out.json), exp_b2.json, cmp_b2.json.\n")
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
