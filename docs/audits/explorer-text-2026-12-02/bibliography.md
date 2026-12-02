# Bibliography generator: counts and samples (2026-12-02)

Tool: `python -I tools/make_bibliography.py` (exit 0). Outputs: `docs/BIBLIOGRAPHY.md`, `redesign/site/data/bibliography.html` (not yet wired into app.html; another agent owns it).

| Category | Sources |
|---|---|
| Research papers and reports | 44 |
| Standards and regulations | 22 |
| Airfoil and aero data | 20 |
| Autopilot and ArduPilot docs | 28 |
| Component data sheets and vendor specs | 24 |
| Suppliers and prices | 143 |
| Tools and services | 38 |
| **Total** | **319** |

Checks: P1 pass; P2 319 >= 150 (492 files scanned, 475 raw URL strings; filtering explained in the MD); P3 NACA Report 819, AIAA 2019-1331 and MIL-F-8785C present; P4 no own-repo, localhost or claude.ai entries; P5 html.parser balanced, no `<script`.

Known limits: titles are the repo's own surrounding words (some are clumsy); a few domains default to the vendor group (apcprop, servodatabase, china-amass, components101, lindinger, markforged, celedon, charlesriverrc); author-name entries (Ribner, Raymer, Drela, Selig) are citation entries with no URL; the Checked date is "-" for most entries.

## Sample entries

- | https://aero.us.es/adesign/Slides/Extra/Stability/Design_Control_Surface/Chapter%2012.%20Desig%20of%20Control%20Surfaces%20%28Aileron%29.pdf | aero.us.es/adesign/Slides/Extra/Stability/Design_Control_Surface/Chapter%2012.%20Desi
- | AIAA 2019-1331 | AIAA 2019-1331: force of Ribner NACA Rep 819 and Leng et al. AIAA 2019-1331 at the prop plane x -121 mm gives 46-51 mm (AM084  | - | `redesign/qp/A/proofs/out/graph.js`, `redesign/params/CHANGE-LOG.md`, `redesig
- | NACA Report 819 | NACA Report 819: with the propeller normal force of Ribner NACA Rep 819 and Leng et al. AIAA 2019-1331 at the prop plane x -121 | - | `redesign/qp/A/proofs/out/graph.js`, `redesign/params/CHANGE-LOG.md`, `redes
- | https://dept.aem.umn.edu/~SeilerControl/Papers/2016/KrauseEtAl_16TR_SingleControlSurfaceUAV.pdf | Opened but unusable | - | `docs/audits/2026-11-23-T101-scout-trim.md` |
- | MIL-F-8785C | MIL-F-8785C: per second: a 60 degree bank change in 1.7 s (MIL-F-8785C Class I Level 1 Category B, A-P11 as re-derived in D | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md`, `re
- | https://m-selig.ae.illinois.edu/ads/coord/mh60.dat | m-selig.ae.illinois.edu/ads/coord/mh60.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md` |
- | https://ardupilot.org/plane/docs/tecs-total-energy-control-system-for-speed-height-tuning-guide.html | ardupilot.org/plane/docs/tecs-total-energy-control-system-for-speed-height-tuning-guide.html | - | `redesign/params/CHANGE-LO
- | https://docs.holybro.com/autopilot/kakute-h743-wing/overview.md | docs.holybro.com/autopilot/kakute-h743-wing/overview.md | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `docs/audits/2026-11-24-fc-scout.md` |
- | https://readymaderc.com/products/details/86873-speedybee-bls-35a-mini-v2-20x20-4-in-1-esc | 7.2 g board) propulsion | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
- | https://rotorama.com/product/xt90-konektor-par | drawings): pair 20 x 15 x 8 mm, 5 mm connector diameter, 45 A cont/90 A short, EUR 3.29 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md` |
