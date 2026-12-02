# Bibliography: external sources used for concept A

Generated 2026-12-01 from commit `eae7809b` by `python -I tools/make_bibliography.py`. Do not edit by hand; regenerate.

**323 distinct sources** in 7 groups.

| Category | Sources |
|---|---|
| Research papers and reports | 44 |
| Standards and regulations | 23 |
| Airfoil and aero data | 21 |
| Autopilot and ArduPilot docs | 28 |
| Component data sheets and vendor specs | 24 |
| Suppliers and prices | 143 |
| Tools and services | 40 |
| **Total** | **323** |

## How the list was built

- Scanned 498 git-tracked text files: `redesign/qp/A` (no `runs/`, `*_data/`, logs or CSV dumps; JSON only for claims and params), `redesign/params/CHANGE-LOG.md`, `docs/` (not `docs/archive`, not `MASTER_PROJECT_SPEC.md`), `redesign/site/*.py` and `app.html`. `archive/` and K09-L-only folders are not scanned.
- Found 696 distinct raw http(s) URL strings. Merging http/https/www variants and trailing-slash variants, stripping trailing punctuation, fragments and tracking queries, and dropping links to our own repo (`github.com/davinciucberkeley-collab/*`), localhost, 127.0.0.1, claude.ai and placeholders (example.com, templated or truncated URLs; 717 occurrences dropped) leaves the URL entries in the groups above. The raw count is higher than the entry count because many URLs differ only by those variants, and because only the scoped files are counted here.
- Formal citations without a URL are added as their own entries: NACA reports and TNs, AIAA papers, MIL standards, ASTM, ISO, FAA, 14 CFR, and the author names Ribner, Leng et al., Raymer, Drela and Selig (a citation entry shows the repo's wording around the first most common mention).
- Title: the link text or the words before the URL on the same line; if none, the domain plus path. Nothing was fetched from the web, so titles are the repo's own wording.
- Checked: the latest date the repo states next to the source (read / checked / V ... read ...); `-` if none.
- Category comes from the domain and context. A domain not on the known lists defaults to component data sheets and vendor specs, so check those by eye (10 such domains).
- Tools and services holds the DaVinci API docs and similar tooling; they support the build, not the design research.

## Research papers and reports (44)

| Source | Title | Checked | Used in |
|---|---|---|---|
| https://repository.tudelft.nl/file/File_b3334c3a-c07d-4dbe-99ee-0313c1d61960 | 6, June 2025 (TU Delft repository copy, DOI 10.1109/LRA.2025.3563821) | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://cambridge.org/core/journals/design-science/article/optimization-of-load-introduction-points-in-sandwich-structures-with-additively-manufactured-cores/F17A4E995673EFA7F8556E45A69FF90C | 6, online 1 June 2020 (Hamburg University of Technology), DOI 10.1017/dsj.2020.10 | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://aero.us.es/adesign/Slides/Extra/Stability/Design_Control_Surface/Chapter%2012.%20Desig%20of%20Control%20Surfaces%20%28Aileron%29.pdf | aero.us.es/adesign/Slides/Extra/Stability/Design_Control_Surface/Chapter%2012.%20Desig%20of%20Control%20Surfaces%20%28Aileron%29.pdf | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html` |
| AIAA 2019-1331 | AIAA 2019-1331 (Leng et al.) | - | `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/qp/A/proofs/out/graph.js`, `redesign/site/app.html`, `redesign/params/CHANGE-LOG.md`, `redesign/qp/A/params-A.json` (+6 more) |
| https://kitplanes.com/design-process-roll-control | alignment unconfirmed), FAR 23.157 30-deg reversal in 4 s (landing) / 5 s (takeoff) | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://en.wikipedia.org/wiki/6061_aluminium_alloy | Alloy (read page): Wikipedia, "6061 aluminium alloy | 2026-11-20 | `docs/audits/2026-11-20-T080-manufacturing.md`, `redesign/qp/A/mechanism/out/T076c_hub_al.md`, `redesign/qp/A/mechanism/out/T077_cad.md`, `redesign/site/app.html` |
| https://ar5iv.labs.arxiv.org/html/1905.09954 | ar5iv.labs.arxiv.org/html/1905.09954 | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html` |
| https://saemobilus.sae.org/papers/design-multi-faceted-validation-uav-arm-clamps-landing-gear-motor-mounts-via-generative-design-autodesk-fusion-360-2026-26-0734 | Bansal, SAE Technical Paper 2026-26-0734, 1 Jun 2026 (abstract page read 2026-11-23 | 2026-11-23 | `docs/audits/2026-11-23-T050-close.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://repository.tudelft.nl/file/File_7fa28bf9-0946-402f-87bc-bd1703234cf6 | Benedictus, ECCM18, Athens, June 2018 (TU Delft repository, PDF text read 2026-11-23 | 2026-11-23 | `docs/audits/2026-11-23-T050-close.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://degruyterbrill.com/document/doi/10.1515/secm-2020-0037/html | CFRP: notched or impact-damaged carbon/epoxy fatigue limit about 55 % of UTS at 1e6 cycles | - | `redesign/qp/A/structures/arm_cup_checks.md`, `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/site/app.html` |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC10385341 | Crushing Behavior of EVA Copolymer Foam Based on Energy Method, MDPI Polymers 2023 | 2026-11-23 | `docs/audits/2026-11-23-T098-landing-ladder.md`, `docs/engineering-decisions.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://engineeringtoolbox.com/friction-coefficients-d_778.html | Engineering ToolBox "Friction and coefficients of friction | 2026-11-23 | `docs/audits/2026-11-23-T050-close.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://scinapse.io/papers/3012459098 | Epoxy bond: lap-joint fatigue strength about 50 % of static at 1e6 cycles (SMC adherend study | - | `redesign/qp/A/structures/arm_cup_checks.md`, `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/site/app.html` |
| https://apps.dtic.mil/sti/pdfs/ADA119421.pdf | Failed or unusable | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html` |
| https://repository.tudelft.nl/file/File_b5b35b1d-36fb-408f-b792-879c810979b5 | fatigue limit about 55 % of UTS at 1e6 cycles ( and the TU Delft AS4/8552 thesis | - | `redesign/qp/A/structures/arm_cup_checks.md`, `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/site/app.html` |
| https://ntrs.nasa.gov/api/citations/20040070719/downloads/20040070719.pdf | finite element analysis of bonded single-lap joints", AIAA / NASA Langley paper, 2004 | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5082204 | image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5082204 | - | `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/site/app.html` |
| https://jacobsinstitute.berkeley.edu/our-spaces-at-a-glance/labs-and-equipment | jacobsinstitute.berkeley.edu/our-spaces-at-a-glance/labs-and-equipment | 2026-11-20 | `docs/reference/jacobs-equipment.md`, `redesign/site/app.html` |
| Leng et al. (author citation) | Leng et al. (author citation) | - | `redesign/site/app.html`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/qp/A/proofs/out/graph.js`, `redesign/params/CHANGE-LOG.md`, `redesign/qp/A/params-A.json` (+6 more) |
| https://library.modelaviation.com/article/if-it-flies-200908 | library.modelaviation.com/article/if-it-flies-200908 | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://m-selig.web.engr.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V1.pdf | m-selig.web.engr.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V1.pdf | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.web.engr.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V2.pdf | m-selig.web.engr.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V2.pdf | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://mdpi.com/2504-477X/5/3/76 | MDPI PETG S-N paper | - | `redesign/qp/A/structures/arm_cup_checks.md`, `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/site/app.html` |
| https://modelaviation.com/node/1891 | Model Aviation "Control Linkage Roundup | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://modelaviation.com/node/145 | modelaviation.com/node/145 | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://mrsdprojects.ri.cmu.edu/2025teamb/wp-content/uploads/sites/84/2025/05/xt60.pdf | mrsdprojects.ri.cmu.edu/2025teamb/wp-content/uploads/sites/84/2025/05/xt60.pdf | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| NACA Report 819 | NACA Report 819 (Ribner) | - | `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/qp/A/proofs/out/graph.js`, `redesign/site/app.html`, `redesign/params/CHANGE-LOG.md`, `redesign/qp/A/params-A.json` (+6 more) |
| https://nepp.nasa.gov/npsl/wire/22759/22759_18.htm | nepp.nasa.gov/npsl/wire/22759/22759_18.htm | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://dept.aem.umn.edu/~SeilerControl/Papers/2016/KrauseEtAl_16TR_SingleControlSurfaceUAV.pdf | Opened but unusable | - | `docs/audits/2026-11-23-T101-scout-trim.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html` |
| https://ntrs.nasa.gov/api/citations/19890011628/downloads/19890011628.pdf | Opened but unusable | - | `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/site/app.html` |
| https://repository.tudelft.nl/file/File_b1553ac9-d6db-45e5-8f86-e4a6c34ada3e | Opened but unusable | - | `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/site/app.html` |
| Raymer (author citation) | Raymer (author citation) | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html` |
| https://library.modelaviation.com/article/radio-control-scale-aerobatics-201002 | read 2026-11-18 | 2026-11-18 | `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://reference-global.com/download/article/10.1515/kbo-2017-0165.pdf | reference-global.com/download/article/10.1515/kbo-2017-0165.pdf | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html` |
| Ribner (author citation) | Ribner (author citation) | - | `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html`, `docs/audits/2026-12-01-review-AM084.md`, `redesign/qp/A/proofs/out/graph.js`, `redesign/params/CHANGE-LOG.md` (+7 more) |
| https://arxiv.org/abs/2509.09024v1 | Single-Tow Architected Composites", arXiv:2509.09024 v1, 10 Sep 2025 (abstract page read) | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://repository.tudelft.nl/file/File_5ffe54c7-e211-46e4-94e9-200a3a8e21b1?preview=1 | Swart, TU Delft MSc thesis, 26 Nov 2024 | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://www2.coe.pku.edu.cn/tpic/2011971042474.pdf | Table IXa, Class I time to bank 1.3 / 1.7 / 2.5 s classes (angle alignment unconfirmed) | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://arxiv.org/abs/2511.04251 | Tailsitter wing-folding study (U06) | - | `redesign/site/app.html` |
| https://arxiv.org/abs/2406.17313 | Tailsitter wing-folding study (U06) · Free-pivot wing, Colibri (U09) | - | `redesign/site/app.html` |
| https://archive.aoe.vt.edu/mason/Mason_f/VPI-Aero-200.pdf | the estimation of the size of the margin requires further research | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://en.wikibooks.org/wiki/RC_Airplane/Control_surfaces_and_linkages | Wikibooks, "RC Airplane/Control surfaces and linkages | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://ndbc.noaa.gov/station_page.php?station=rcmc1 | Wind data | - | `redesign/site/app.html` |
| https://ndbc.noaa.gov/station_page.php?station=aamc1 | Wind data · | - | `redesign/site/app.html` |

## Standards and regulations (23)

| Source | Title | Checked | Used in |
|---|---|---|---|
| 14 CFR 25.341 | 14 CFR 25.341 | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html`, `docs/audits/2026-11-24-T101-reserve-part1.md`, `docs/audits/2026-11-24-T101-reserve.md`, `redesign/params/CHANGE-LOG.md` |
| https://ecfr.gov/api/versioner/v1/full/2024-12-01/title-14.xml?part=25&section=25.341 | 14 CFR 25.341 1-cos gust form, gradient H 30 ft minimum (transport-category, form only) | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md` |
| 14 CFR 25.625 | 14 CFR 25.625 | - | `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| ASTM A228 | ASTM A228 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html`, `docs/audits/2026-11-18-D212-review.md`, `docs/audits/2026-11-23-T101-chord.md`, `redesign/qp/A/BUILD-GUIDE-A.md` (+7 more) |
| ASTM B221 | ASTM B221 | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| ASTM B927 | ASTM B927 | - | `redesign/site/app.html`, `docs/audits/2026-11-23-T101-linkage-scout.md` |
| ASTM D1621 | ASTM D1621 | 2026-11-19 | `redesign/qp/A/mechanism/out/T069_phase1.md`, `redesign/qp/A/proofs/claims.a0_base.json`, `redesign/qp/A/proofs/claims_a0_base.py`, `redesign/qp/A/proofs/out/CHAIN.md`, `redesign/qp/A/proofs/out/graph.js` (+3 more) |
| ASTM F3298 | ASTM F3298 | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html` |
| https://ecfr.gov/api/versioner/v1/full/2024-12-01/title-14.xml?part=25&amp%3Bsection=25.341 | ecfr.gov/api/versioner/v1/full/2024-12-01/title-14.xml?part=25&amp%3Bsection=25.341 | - | `redesign/site/app.html` |
| ISO 10511 | ISO 10511 | - | `redesign/qp/A/cad/amodel/propulsion.py`, `redesign/site/app.html`, `redesign/qp/A/BUILD-GUIDE-A.md`, `redesign/qp/A/cad/parts_links_a.py`, `redesign/qp/A/mechanism/out/T083_report.md` |
| ISO 1183 | ISO 1183 | - | `redesign/qp/A/mechanism/out/T067_mass_audit.md`, `redesign/site/app.html` |
| ISO 178 | ISO 178 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| ISO 179 | ISO 179 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| ISO 21940 | ISO 21940 | - | `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| ISO 273 | ISO 273 | - | `redesign/qp/A/cad/amodel/wing.py`, `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/site/app.html` |
| ISO 4035 | ISO 4035 | - | `redesign/qp/A/cad/amodel/electrical.py`, `redesign/site/app.html` |
| ISO 4762 | ISO 4762 | - | `redesign/params/CHANGE-LOG.md`, `redesign/qp/A/cad/amodel/propulsion.py`, `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/qp/A/structures/fea_arm.py`, `redesign/site/app.html` |
| ISO 527 | ISO 527 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| ISO 898 | ISO 898 | - | `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/site/app.html` |
| https://law.cornell.edu/cfr/text/14/23.333 | law.cornell.edu/cfr/text/14/23.333 | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html` |
| MIL-F-8785C | MIL-F-8785C | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/params/CHANGE-LOG.md`, `redesign/qp/A/proofs/out/READABLE.md`, `redesign/qp/A/proofs/out/readable.js` (+10 more) |
| MIL-HDBK-17 | MIL-HDBK-17 | - | `docs/audits/2026-11-19-T025-retro.md`, `redesign/site/app.html` |
| MIL-HDBK-1797 | MIL-HDBK-1797 | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html` |

## Airfoil and aero data (21)

| Source | Title | Checked | Used in |
|---|---|---|---|
| https://airfoiltools.com/airfoil/details?airfoil=mh45-il | airfoiltools.com/airfoil/details?airfoil=mh45-il | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| Drela (author citation) | Drela (author citation) | - | `docs/audits/explorer-text-2026-12-02/bibliography.md` |
| https://airfoiltools.com/polar/text?polar=xf- | Fetched as text from | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord | m-selig.ae.illinois.edu/ads/coord | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/e182.dat | m-selig.ae.illinois.edu/ads/coord/e182.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/e184.dat | m-selig.ae.illinois.edu/ads/coord/e184.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/e186.dat | m-selig.ae.illinois.edu/ads/coord/e186.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/e230.dat | m-selig.ae.illinois.edu/ads/coord/e230.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/mh45.dat | m-selig.ae.illinois.edu/ads/coord/mh45.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/mh60.dat | m-selig.ae.illinois.edu/ads/coord/mh60.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/mh61.dat | m-selig.ae.illinois.edu/ads/coord/mh61.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/mh62.dat | m-selig.ae.illinois.edu/ads/coord/mh62.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/mh64.dat | m-selig.ae.illinois.edu/ads/coord/mh64.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/mh81.dat | m-selig.ae.illinois.edu/ads/coord/mh81.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/s5010.dat | m-selig.ae.illinois.edu/ads/coord/s5010.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/ads/coord/s5020.dat | m-selig.ae.illinois.edu/ads/coord/s5020.dat | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://m-selig.ae.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data.html | m-selig.ae.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data.html | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://mh-aerotools.de/airfoils/foil_flyingwings.htm | mh-aerotools.de/airfoils/foil_flyingwings.htm | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://mh-aerotools.de/airfoils/index.htm | mh-aerotools.de/airfoils/index.htm | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| https://mh-aerotools.de/airfoils/flywing1.htm | opened | 2026-11-23 | `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/params/CHANGE-LOG.md`, `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html` |
| Selig (author citation) | Selig (author citation) | - | `docs/audits/2026-11-24-T101-reflex-scout.md`, `redesign/site/app.html`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/params/CHANGE-LOG.md`, `redesign/qp/A/BUILD-GUIDE-A.md` (+4 more) |

## Autopilot and ArduPilot docs (28)

| Source | Title | Checked | Used in |
|---|---|---|---|
| https://ardupilot.org/plane/docs/guide-elevon-plane.html | above 0.5 the surfaces saturate when both inputs are on | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://ardupilot.org/copter/docs/common-limited-firmware.html | ArduPilot limited-firmware page | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |
| https://firmware.ardupilot.org/Copter/latest/KakuteH7-Wing/features.txt | ArduPilot Lua support on H7 targets (KakuteH7-Wing, MatekH743) is from T-074 features.txt read 2026-11-19 | 2026-11-19 | `redesign/qp/A/mechanism/out/T079_cost_closure.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/common-mounting-the-flight-controller.html | ArduPilot Plane docs, "Mounting the Autopilot | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/common-vibration-damping.html | ArduPilot Plane docs, "Vibration Damping | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/common-lua-scripts.html | ArduPilot scripting page | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/guide-tailsitter.html | ArduPilot tailsitter guide (DOC) | 2026-11-23 | `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/site/app.html`, `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md` |
| https://ardupilot.org/plane/docs/tailsitter-tuning-guide.html | ArduPilot tailsitter guide (DOC) | - | `redesign/site/app.html`, `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/params/CHANGE-LOG.md` |
| https://ardupilot.org/copter/docs/common-kakuteh7wing.html | ardupilot.org/copter/docs/common-kakuteh7wing.html | - | `docs/audits/2026-11-20-T082-budget.md`, `redesign/site/app.html` |
| https://ardupilot.org/copter/docs/common-speedybeef405wing.html | ardupilot.org/copter/docs/common-speedybeef405wing.html | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://ardupilot.org/copter/docs/common-tbs-lucid-h7-wing.html | ardupilot.org/copter/docs/common-tbs-lucid-h7-wing.html | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/common-KakuteF4-Wing.html | ardupilot.org/plane/docs/common-KakuteF4-Wing.html | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/common-matekf405-wing.html | ardupilot.org/plane/docs/common-matekf405-wing.html | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/common-speedybeef405wing.html | ardupilot.org/plane/docs/common-speedybeef405wing.html | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/tecs-total-energy-control-system-for-speed-height-tuning-guide.html | ardupilot.org/plane/docs/tecs-total-energy-control-system-for-speed-height-tuning-guide.html | - | `redesign/params/CHANGE-LOG.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/quadplane-building.html | Box Kite foam-board quad tailsitter (the twin) | - | `redesign/site/app.html` |
| https://discuss.ardupilot.org/t/box-kite-copter-tailsitter-build-instructions | Box Kite foam-board quad tailsitter (the twin) | - | `redesign/site/app.html` |
| https://discuss.ardupilot.org/t/dual-motor-tailsitters/15302?page=66 | discuss.ardupilot.org/t/dual-motor-tailsitters/15302?page=66 | - | `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://firmware.ardupilot.org/Copter/latest/KakuteF4-Wing/features.txt | Firmware server feature list for the same target, Copter latest | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |
| https://firmware.ardupilot.org/Plane/stable | firmware.ardupilot.org/Plane/stable | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://ardupilot.org/copter/docs/common-measuring-vibration.html | Guidance: VIBE < 30 m/s2, source | 2026-11-15 | `redesign/qp/A/structures/iter3_run.md`, `redesign/qp/A/structures/iter3_run.py`, `redesign/site/app.html` |
| https://discuss.ardupilot.org/t/quad-x-motor-tailsitter-without-control-surfaces-h-wing/68833 | Motor-only quad tailsitter threads (FORUM) | - | `redesign/site/app.html` |
| https://discuss.ardupilot.org/t/3d-printed-cygnet-vtol-build-motor-only-no-control-surfaces-petg-version/142979 | Motor-only quad tailsitter threads (FORUM) · | - | `redesign/site/app.html` |
| https://discuss.ardupilot.org/t/crash-with-tailsitter-after-transition-handoff/145514 | Motor-only quad tailsitter threads (FORUM) · · | - | `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/parameters.html | opened | - | `docs/audits/2026-11-23-T101-scout-trim.md`, `docs/audits/2026-11-24-T101-reserve-scout.md`, `docs/audits/2026-11-21-config-study.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://ardupilot.org/plane/docs/qland-mode.html | QLAND mode | - | `docs/audits/2026-11-21-config-study.md`, `redesign/site/app.html` |
| https://discuss.ardupilot.org/t/mini-talon-quadplane-conversion/19763 | Quadplane precedent (FORUM) | - | `redesign/site/app.html` |
| https://discuss.ardupilot.org/t/skywalker-x8-quadplane-build-4/42083 | Quadplane precedent (FORUM) · | - | `redesign/site/app.html` |

## Component data sheets and vendor specs (24)

| Source | Title | Checked | Used in |
|---|---|---|---|
| https://docs.holybro.com/autopilot/kakute-h743-wing/overview | 2 MB flash, 1 MB RAM | 2026-11-29 | `docs/audits/2026-11-29-fable-design-audit.md`, `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |
| https://lindinger.at/media/3b/d6/8e/1683097402/9795722_EN_TH_Manual_proXy_v01a_T05.pdf | and Lindinger proXy manual: horn test-fitted in its slot, front flush with the hinge cut | - | `docs/engineering-decisions.md`, `redesign/site/app.html` |
| https://apcprop.com/technical-information/rpm-limits | APC limit for MR props: 105,000 / diameter in inches = 11,667 rpm at 9 in | 2026-11-29 | `docs/audits/2026-11-29-fable-design-audit.md`, `redesign/qp/A/mechanism/out/T083_report.md`, `redesign/site/app.html` |
| https://apcprop.com/technical-information/file-downloads | apcprop.com/technical-information/file-downloads | - | `redesign/qp/A/cad/vendor/apc/SOURCE.md`, `redesign/site/app.html` |
| https://apcprop.com/wp-content/uploads/2026/02/PE0-FILES_WEB-202602.zipx | apcprop.com/wp-content/uploads/2026/02/PE0-FILES_WEB-202602.zipx | - | `redesign/qp/A/cad/vendor/apc/SOURCE.md`, `redesign/site/app.html` |
| https://docs.holybro.com/autopilot/kakute-h743-wing/power-monitor-and-scale.md | BATT VOLT MULT 11.05 - 18.18 and BATT AMP PERVLT 64 - 36.36 (the Kakute H743-Wing scales | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://celedon.solutions/pricing | celedon.solutions/pricing | 2026-11-23 | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://china-amass.net/uploads/XT90-2+2-F-SPEC.pdf | china-amass.net/uploads/XT90-2+2-F-SPEC.pdf | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://components101.com/connectors/xt90-battery-connector | components101 "up to 90 A", 8 AWG | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://cdn.rocketryforum.com/attach/184/184170-635-thin-Epoxy-all-hardeners.pdf | data sheet (snippet) | - | `docs/audits/2026-11-20-T082-budget.md`, `redesign/site/app.html` |
| https://docs.holybro.com/autopilot/kakute-h743-wing/ardupilot-mapping.md | docs.holybro.com/autopilot/kakute-h743-wing/ardupilot-mapping.md | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://docs.holybro.com/autopilot/kakute-h743-wing/overview.md | docs.holybro.com/autopilot/kakute-h743-wing/overview.md | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `docs/audits/2026-11-24-fc-scout.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html` |
| https://docs.holybro.com/autopilot/kakute-h743-wing/pinout.md | docs.holybro.com/autopilot/kakute-h743-wing/pinout.md | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://docs.holybro.com/power-module-and-pdb/power-module/connector-and-wire-rating | docs.holybro.com/power-module-and-pdb/power-module/connector-and-wire-rating | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://charlesriverrc.org/articles/on-line-plans/albatross-asfwpp/trim-attitude-selection | Evidence is design rules plus the repo plant', cited and | 2026-11-23 | `docs/audits/2026-11-23-T101-scout-trim.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://static.markforged.com/downloads/composites-data-sheet.pdf | Markforged "Material Datasheet: Composites", REV 5.0 - 08/01/2021 | 2026-11-20 | `docs/audits/2026-11-20-T080-manufacturing.md`, `redesign/site/app.html` |
| https://servodatabase.com/servo/agfrc/a20cls | No US vendor page for either could be opened (HTTP 429 from the shops)', sources | - | `redesign/params/CHANGE-LOG.md`, `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://servodatabase.com/servo/kst/x10-mini | No US vendor page for either could be opened (HTTP 429 from the shops)', sources and | - | `redesign/params/CHANGE-LOG.md`, `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2024/02/SpeedyBee-f405-mini-stack-Manual-en.pdf | robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2024/02/SpeedyBee-f405-mini-stack-Manual-en.pdf | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://servodatabase.com/servo/savox/sv1250mg | servodatabase.com/servo/savox/sv1250mg | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://apcprop.com/files/PER3_9x45MR.dat | static rows | 2026-11-14 | `redesign/qp/A/bench/bench_analysis.py`, `redesign/qp/A/prop_a.py`, `redesign/qp/A/sitl/a_apc_data.py`, `redesign/site/app.html` |
| https://apcprop.com/files/PER3_10x45MR.dat | table thrust equal (both x 0.93): APC PER3 10x45MR.dat static rows read 2026-11-19 | 2026-11-19 | `redesign/qp/A/mechanism/out/T073_o4_checks.md`, `redesign/site/app.html` |
| https://docs.holybro.com/autopilot/kakute-h743-wing/pinout | The Kakute H743-Wing power board has BAT-IN (battery +), BAT-OUT (ESC +) and GND terminals | 2026-11-29 | `docs/audits/2026-11-29-fable-design-audit.md`, `redesign/site/app.html` |
| https://docs.holybro.com/autopilot/kakute-f405-wing-mini/overview | The Wing Mini is an STM32F405 with 1 MB flash (Holybro docs | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |

## Suppliers and prices (143)

| Source | Title | Checked | Used in |
|---|---|---|---|
| https://readymaderc.com/collections/airplanes/build-and-repair-parts/glue-and-epoxy | $10.00 EST main — R07 Mercury thin CA M5T 1 oz + gap-filling CA M1100G 1 oz airframe | - | `redesign/site/app.html` |
| https://wicksaircraft.com/shop/deck-cloth-1080 | $15.98 V main 2026-11-20 T3 Glass cloth style 1080 1.45 oz/yd2 50 in, 3 yd airframe | 2026-11-20 | `redesign/site/app.html`, `docs/audits/2026-11-20-T082-budget.md` |
| https://amazon.com/s?k=arduino+nano+clone+atmega328p+usb-c | $24.69 V main 2026-11-20 T9 Nano V3 clone ATmega328P USB-C (HX711 logger) ground test | 2026-11-20 | `redesign/site/app.html` |
| https://readymaderc.com/collections/airplanes/build-and-repair-parts/control-horns-hinges-linkages | $5.49, in stock (collection page | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-strips | 1 $20.20 $20.20 V main 2026-11-20 T5 CF strip 3 x 1 mm 1 m (cove strip) airframe | 2026-11-20 | `redesign/site/app.html`, `redesign/qp/A/TEST-PLAN-O4B.md` |
| https://readymaderc.com/products/details/86593-xt90-male-female-adapters-with-12awg-10cm-leads | 1.25 x 72 A = 90 A power | - | `redesign/site/app.html`, `redesign/qp/A/mechanism/out/T083_report.md` |
| https://18650batterystore.com/products/molicel-p28a | 18650batterystore.com/products/molicel-p28a | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/collections/airplanes/build-and-repair-parts/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes | 2026-11-17 R10 RMRC carbon tube 8x6 mm 1 m (V struts, T-077 p7 / D-225 resize) airframe | - | `redesign/site/app.html` |
| https://amazon.com/s?k=EVA+foam+sheet+12x12+1%2F2+inch+high+density | 2026-11-20 T8 Closed-cell PE foam roll 1/2 x 13 x 60 in (pad candidate 2) ground test | - | `redesign/site/app.html` |
| https://farnell.com/datasheets/5438.pdf | 27 and 29 | 2026-11-12 | `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://motionrc.com/products/du-bro-mini-4-8mm-0-18-e-z-connectors-2-pack-dub845 | 4.8 mm long, 3.2 mm diameter, 0.25 g, "press-fit into a Mini Servo Arm" (read 2026-11-18 | 2026-11-18 | `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/strix-battery-strap-20-300-mm-2pcs | 5.5 g each) power | - | `redesign/site/app.html` |
| https://readymaderc.com/products/details/86873-speedybee-bls-35a-mini-v2-20x20-4-in-1-esc | 7.2 g board) propulsion | - | `redesign/site/app.html`, `docs/audits/2026-11-29-AM071-vendor-scout.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md` |
| https://adafruit.com/product/5374 | adafruit.com/product/5374 | - | `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/site/app.html` |
| https://aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf | Aerospace Specification Metals 6061-T6 / T651 data sheet, MatWeb data, typical, e/D 2.0 | 2026-11-21 | `redesign/qp/A/mechanism/out/T077_cad.md`, `redesign/site/app.html` |
| https://aircraftspruce.com/catalog/pnpages/1080-50.php | aircraftspruce.com/catalog/pnpages/1080-50.php | - | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/site/app.html` |
| https://aircraftspruce.com/pdf/2026Individual/Cat26640.pdf | aircraftspruce.com/pdf/2026Individual/Cat26640.pdf | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://alcobrametals.com/shipping-policy | Alcobra ship policy | 2026-11-22 | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://alcobrametals.com/product/1-3-4-x-2-1-2-6061t6511 | alcobrametals.com/product/1-3-4-x-2-1-2-6061t6511 | - | `docs/audits/2026-11-20-T082-budget.md`, `redesign/site/app.html` |
| https://alcobrametals.com/product/1-x-4-6061t6511 | alcobrametals.com/product/1-x-4-6061t6511 | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://alcobrametals.com/product/2-x-2-1-2-6061t6511 | alcobrametals.com/product/2-x-2-1-2-6061t6511 | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://amainhobbies.com/kst-ds215mg-v3-micro-digital-metal-gear-servo-kstds215mgv3/p486910 | amainhobbies.com/kst-ds215mg-v3-micro-digital-metal-gear-servo-kstds215mgv3/p486910 | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://amainhobbies.com/sullivan-pushrods-36-cable-1-16-w-clevis-sul515/p105741 | amainhobbies.com/sullivan-pushrods-36-cable-1-16-w-clevis-sul515/p105741 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://awcwire.com/product/m22759_16-18 | awcwire.com/product/m22759_16-18 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://awcwire.com/product/m22759_32-18 | awcwire.com/product/m22759_32-18 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://concast.com/files/C26000.pdf | Brass allowable (rod/bar, ASTM B927/B927M-23, C26000, from the Wieland Concast reference) | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://tapplastics.com/image/pdf/Pultruded_Carbon_Rods__Tubes.pdf | Carbon Tube Minimum Properties", Tap Plastics pultruded carbon rods and tubes sheet | 2026-11-18 | `docs/engineering-decisions.md`, `redesign/site/app.html` |
| https://acpcomposites.com/wp-content/uploads/2024/05/Mechanical-Properties-of-Carbon-Fiber-Composite-Materials.pdf | CF plate source: ACP Composites PDS Dec 2014 | 2026-11-19 | `redesign/qp/A/mechanism/out/T071_wing_skin.md`, `redesign/qp/A/mechanism/out/T071b_centre_nodes.md`, `redesign/qp/A/structures/landing_path_a.py`, `redesign/site/app.html` |
| https://machining-custom.com/blog/cnc-drone-uav-parts.html | CNC Drone (UAV) Parts: A Comprehensive Guide for Manufacturers", machining-custom.com, 7 Jan 2026 | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://crcibernetica.com/ds215mg-digital-metal-gear-micro-servo | crcibernetica.com/ds215mg-digital-metal-gear-micro-servo | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/carbon-fiber-tube-14mm-x-12mm-1m-long | D-202: 4 hub doublers 4 x 21 mm = 84 mm from the same tube) airframe | - | `redesign/site/app.html` |
| https://readymaderc.com/products/details/86475-carbon-fiber-tube-16mm-x-14mm-1m-long | D-206: bridge 0.1145 m… airframe | 2026-11-15 | `redesign/site/app.html`, `redesign/qp/A/mechanism/out/T084_report.md` |
| https://readymaderc.com/products/details/carbon-fiber-tube-12mm-x-10mm-1m-long | D-206: the bridge is now 16x14… airframe | - | `redesign/site/app.html` |
| https://digikey.it/en/products/detail/te-connectivity-aerospace-defense-and-marine/22759-32-18-9/2399870 | digikey.it/en/products/detail/te-connectivity-aerospace-defense-and-marine/22759-32-18-9/2399870 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://dragonplate.com/carbon-fiber-roll-wrapped-twill-tube-0875-id-x-24-gloss-finish | dragonplate.com/carbon-fiber-roll-wrapped-twill-tube-0875-id-x-24-gloss-finish | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://dragonplate.com/carbon-fiber-roll-wrapped-twill-tube-0875-id-x-96-thin-wall-gloss-finish | dragonplate.com/carbon-fiber-roll-wrapped-twill-tube-0875-id-x-96-thin-wall-gloss-finish | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://dragonplate.com/carbon-fiber-roll-wrapped-twill-tube-1-id-x-24-gloss-finish | dragonplate.com/carbon-fiber-roll-wrapped-twill-tube-1-id-x-24-gloss-finish | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://rotorama.com/product/xt90-konektor-par | drawings): pair 20 x 15 x 8 mm, 5 mm connector diameter, 45 A cont/90 A short, EUR 3.29 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `docs/audits/explorer-text-2026-12-02/bibliography.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/sunny-sky-x2216-brushless-motor-short-shaft-880kv | each with X-mount + screws… propulsion | 2026-11-21 | `redesign/site/app.html`, `redesign/qp/A/mechanism/out/T083_report.md`, `redesign/qp/A/mechanism/out/T088_stock_2026-11-22.md`, `redesign/qp/A/prop_a.py` |
| https://easycomposites.us/25mm-23mm-woven-finish-carbon-fiber-tube | Easy Composites US page | 2026-11-23 | `redesign/qp/A/mechanism/out/T088_stock_2026-11-22.md`, `redesign/qp/A/mechanism/out/T092_report.md`, `redesign/site/app.html` |
| https://ebay.com/itm/324236157445 | ebay.com/itm/324236157445 | - | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/site/app.html` |
| https://amazon.com/dp/B0F52QCK3T | EST main — B03 1 kgf bar cell + HX711 (+K-type probes) for the yaw-torque arm ground test | - | `redesign/site/app.html` |
| https://easycomposites.co.uk/6mm-pultruded-carbon-fibre-tube | Existence of the tube: a 6 mm OD x 4 mm ID x 1 m pultruded CF tube (1 mm wall) is listed by Easy Composites | - | `redesign/qp/A/mechanism/out/T071_wing_skin.md`, `redesign/site/app.html` |
| https://fiberglasssupply.com/style-1080-1-4-oz-x-38in-plain-weave-e-glass | fiberglasssupply.com/style-1080-1-4-oz-x-38in-plain-weave-e-glass | - | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/site/app.html` |
| https://readymaderc.com/collections/hardware/build-hardware/carbon-fiber-strips-tubes-spars/carbon-fiber-tubes | fibre rod 3 mm solid, 1 m (D-202 hub pins: 4 x 15-16 mm + 1 x 29 mm = 93 mm) airframe | - | `redesign/site/app.html` |
| https://extremeflightrc.com/products/savox-sv1250mg-servo | fit the pocket and break the $2,000 limit at the opened prices', ($44.99, Back Order) and | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://flyrc.com?p=1324 | flyrc.com?p=1324 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://store.flitetest.com/ft-control-horn-20-pieces | foam control surface and glued, FT Control Horn "long base with tabs" (search snippet of | - | `docs/engineering-decisions.md`, `redesign/site/app.html` |
| https://forum.digikey.com/t/xt30-xt60-xt90-deans-connector-comparison/34551 | forum.digikey.com/t/xt30-xt60-xt90-deans-connector-comparison/34551 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://gibbswire.com/wp-content/uploads/2025/08/Gibbs-Datasheet-Wire-10-Type-Corrostan-Music-Wire.pdf | Gibbs Interwire, Type Corrostan Music Wire datasheet | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://glassit.co/price-history/home-depot/owens-corning-foamular-ngx-f-150-1-in-x-4-ft-x-8-ft-sse-r-5-xps-rigid-foam-board-insulation/1693187031 | glassit.co/price-history/home-depot/owens-corning-foamular-ngx-f-150-1-in-x-4-ft-x-8-ft-sse-r-5-xps-rigid-foam-board-insulation/1693187031 | - | `docs/audits/2026-11-20-T082-budget.md`, `redesign/site/app.html` |
| https://horizonhobby.com/product/hs-5070mh-micro-digital-hv-ultra-torque-metal-gear-feather-servo/HRC35070.html | horizonhobby.com/product/hs-5070mh-micro-digital-hv-ultra-torque-metal-gear-feather-servo/HRC35070.html | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://horizonhobby.com/product/hs-5087mh-micro-digital-hv-metal-gear-servo/HRC35087S.html | horizonhobby.com/product/hs-5087mh-micro-digital-hv-metal-gear-servo/HRC35087S.html | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://alcobrametals.com/product/1-x-2-1-2-6061t6511 | in 6061-T6511 is listed at "$29.70 – $237.60" over 12-94 in, no per-length price shown | 2026-11-21 | `redesign/qp/A/mechanism/out/T083b_report.md`, `redesign/site/app.html` |
| https://kiwiquads.co.nz/product/gnb-battery-14-8v-100c-2800mah-4s | in stock , read 2026-11-19 ( KiwiQuads (NZ) page read 2026-11-19: $74.99, out of stock | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |
| https://defiancerc.com/products/heewing-t-1-ranger-vtol-pnp-kit | Kits and files | - | `redesign/site/app.html` |
| https://flightory.com/wp-content/uploads/2025/02/STALLION-MANUAL-VTOL-V2.pdf | Kits and files · | - | `redesign/site/app.html` |
| https://store.fimi.com/products/fimi-manta-vtol-fixed-wing | Kits and files · · | - | `redesign/site/app.html` |
| https://readymaderc.com/products/details/-059-piano-wire-6-pcs-with-z-bends | Linkage scout docs/audits/2026-11-23-T101-linkage-scout.md | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://sunnyskyusa.com/products/sunnysky-x2216 | linked from | 2026-11-21 | `redesign/qp/A/cad/amodel/propulsion.py`, `redesign/qp/A/mechanism/out/T083_report.md`, `redesign/qp/A/prop_a.py`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/tbs-lipo-battery-bag | M6AC charger power RMRC 1 $63.71 $63.71 V Order 1 2026-11-14 W03 TBS LiPo bag power | - | `redesign/site/app.html` |
| https://media.digikey.com/pdf/Data%20Sheets/CNC%20Tech%20PDFs/3122-18-1-0500-0xx-1-TS.pdf | media.digikey.com/pdf/Data%20Sheets/CNC%20Tech%20PDFs/3122-18-1-0500-0xx-1-TS.pdf | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://servocity.com/male-xt90-connector | metal connector 4.5 mm, 8 AWG max, "90A+ continuous" (marketing) | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://wiremasters.com/m22759-32-18-4 | mm, 20.4 mohm/m, 150 C): phase-lead extensions 12 strands = 5.03 m (2 x 0.419 m… power | - | `redesign/site/app.html` |
| https://store.tmotor.com/goods.php?id=388 | MN2212 V2.0 (KV780/920 data, $46.90) | - | `docs/audits/2026-11-21-config-study.md`, `redesign/site/app.html` |
| https://motionrc.com/eu/products/du-bro-long-arm-micro-clevis-1-2mm-047-black-2-pack-dub974 | motionrc.com/eu/products/du-bro-long-arm-micro-clevis-1-2mm-047-black-2-pack-dub974 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://motionrc.com/products/du-bro-pushrod-062-x-12-dub976 | motionrc.com/products/du-bro-pushrod-062-x-12-dub976 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://motionrc.com/products/freewing-1-5mm-clevises-8-pack-n213 | motionrc.com/products/freewing-1-5mm-clevises-8-pack-n213 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/rmrc-10pc-pushrod-linkage-set-control-horn | NO: the M02 page gives "Control Horn Height: 20mm" only (read 2026-11-18 | 2026-11-18 | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html`, `docs/engineering-decisions.md` |
| https://racedayquads.com/products/rdq-series-11-1v-4s-2800mah-100c-lipo-battery-xt60 | O4b) power | 2026-11-19 | `redesign/site/app.html`, `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/qp/A/mechanism/out/T079_cost_closure.md` |
| https://readymaderc.com/products/details/86179-toolkitrc-m6ac-charger | O4b) power RDQ 2 $54.99 $109.98 V Order 1 2026-11-19 W02 ToolkitRC M6AC charger power | - | `redesign/site/app.html` |
| https://store.tmotor.com/product/polish-carbon-fiber-12x4-prop.html | P12x4 prop pair $38.90, 14.5 g | - | `docs/audits/2026-11-21-config-study.md`, `redesign/site/app.html` |
| https://rotorama.com/product/gnb-2800mah-4s-100c | Page read 2026-11-19 | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/qp/A/mechanism/out/T079_cost_closure.md`, `redesign/site/app.html` |
| https://amainhobbies.com/kst-x10-micro-digital-metal-gear-glider-servo-kstx10/p700410 | pass easily but do not fit the pocket and break the $2,000 limit at the opened prices | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://harborfreight.com/30-cal-metal-ammo-can-57767.html | power RMRC 2 $7.61 $15.22 V Order 1 2026-11-14 W04 Metal ammo can (pack storage) power | - | `redesign/site/app.html` |
| https://amazon.com/s?k=PETG+filament+1.75mm+1kg+black | printed cage, mounts, foot pads) airframe | - | `redesign/site/app.html` |
| https://printedsolid.com/blogs/news/37036739-3d-printing-design-tips-part-1-stress-concentrations | Printed Solid, "3D Printing Design Tips - Part 1: Stress Concentrations | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://3dprintergear.com.au/assets/files/technical-data-sheet%20(1 | Prusament PETG technical data sheet v1.1 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://rcuniverse.com/forum/aerodynamics/3467431-delta-static-margin-print.html | RCU Forums, "Delta static margin", thread of 18 Oct 2005 | - | `docs/audits/2026-11-23-T050-benchmarks.md`, `redesign/site/app.html` |
| https://rcuniverse.com/forum/questions-answers-154/9089570-how-does-one-determine-control-horn-location.html | RCUniverse thread "How does one determine control horn location" (read 2026-11-18 | 2026-11-18 | `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://alcobrametals.com?p=52854 | read (range low end, length not shown, $25 cut fee not added: Jacobs bandsaw) | - | `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/site/app.html` |
| https://readymaderc.com/collections/airplanes/electronics/flight-controllers-osd?size=36 | readymaderc.com/collections/airplanes/electronics/flight-controllers-osd?size=36 | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/collections/electronics-and-wiring/wire-cables/wire?brand=RMRC | readymaderc.com/collections/electronics-and-wiring/wire-cables/wire?brand=RMRC | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/pages/shipping-returns | readymaderc.com/pages/shipping-returns | - | `docs/audits/2026-11-20-T082-budget.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/18650-li-ion-cell-3200mah | readymaderc.com/products/details/18650-li-ion-cell-3200mah | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/85786-speedybee-f405-wing-app-fixed-wing-flight-controller | readymaderc.com/products/details/85786-speedybee-f405-wing-app-fixed-wing-flight-controller | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/85973-emax-es08ma-ii-hv-high-voltage-12g-metal-gear-servo | readymaderc.com/products/details/85973-emax-es08ma-ii-hv-high-voltage-12g-metal-gear-servo | - | `docs/audits/2026-11-24-T101-servo-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/86401-gens-ace-3300mah-4s-45c-14-8v-g-tech-lipo-battery-pack-with-ec3 | readymaderc.com/products/details/86401-gens-ace-3300mah-4s-45c-14-8v-g-tech-lipo-battery-pack-with-ec3 | - | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/86458-tbs-lucid-h7-wing-flight-controller | readymaderc.com/products/details/86458-tbs-lucid-h7-wing-flight-controller | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/86830-xt60-power-connectors-5-pair | readymaderc.com/products/details/86830-xt60-power-connectors-5-pair | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/87174-corewing-f405-wing-mini-fixed-wing-flight-controller | readymaderc.com/products/details/87174-corewing-f405-wing-mini-fixed-wing-flight-controller | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/87184-holybro-kakute-f405-wing-mini-flight-controller | readymaderc.com/products/details/87184-holybro-kakute-f405-wing-mini-flight-controller | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/carbon-fiber-solid-rod-3mm-1m-long | readymaderc.com/products/details/carbon-fiber-solid-rod-3mm-1m-long | - | `docs/audits/2026-11-20-T082-budget.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/matek-flight-controller-f405-wmn | readymaderc.com/products/details/matek-flight-controller-f405-wmn | - | `docs/audits/2026-11-24-fc-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/premium-silicone-wire-12ga-black-1m | readymaderc.com/products/details/premium-silicone-wire-12ga-black-1m | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/premium-silicone-wire-18ga-black-1m | readymaderc.com/products/details/premium-silicone-wire-18ga-black-1m | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/premium-silicone-wire-20ga-red-1m | readymaderc.com/products/details/premium-silicone-wire-20ga-red-1m | - | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/site/app.html` |
| https://readymaderc.com/search?q=18650 | readymaderc.com/search?q=18650 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/search?q=micro+sd | readymaderc.com/search?q=micro+sd | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/search?q=silicone+wire | readymaderc.com/search?q=silicone+wire | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://readymaderc.com/search?q=xt90 | readymaderc.com/search?q=xt90 | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://amazon.com/500kg-Type-Load-Cell-Applications/dp/B0GLF8HRLB | replaces a bought frame (cheapest 500 kg S-type cell found $68.21, read | - | `docs/audits/2026-11-20-T082-budget.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/86501-tbs-m10q-gps-receiver-with-glonass | replaces Foxeer M10Q-250, backordered at RMRC) avionics | - | `redesign/site/app.html` |
| https://carbonwebshop.com/carbon-fiber-tubes/high-performance-tubes/high-performance-tube-25x23x1000mm | replaces the 14x12 rib use of R09, which… airframe | - | `redesign/site/app.html`, `redesign/qp/A/mechanism/out/T088_stock_2026-11-22.md` |
| https://readymaderc.com/products/details/87185-holybro-kakute-h743-wing-flight-controller | RMRC $141.44, In stock | 2026-11-19 | `redesign/site/app.html`, `docs/audits/2026-11-24-fc-scout.md`, `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/qp/A/mechanism/out/T079_cost_closure.md` |
| https://readymaderc.com/products/details/toolkitrc-wm150-watt-meter | RMRC 1 $13.98 $13.98 V main 2026-11-15 G01 ToolkitRC WM150 watt meter ground test | 2026-11-15 | `redesign/site/app.html` |
| https://readymaderc.com/products/details/rmrc-digital-air-speed-sensor-pixhawk-ii-2 | RMRC 1 $19.76 $19.76 V Order 1 2026-11-15 V05 RMRC MS4525 airspeed + pitot avionics | - | `redesign/site/app.html` |
| https://amazon.com/s?k=APT+UHMW+tape+1+inch+5+yds+10+mil | RMRC 1 $2.02 $2.02 V main 2026-11-20 T6 APT UHMW tape 1 in x 5 yd 10 mil ground test | 2026-11-20 | `redesign/site/app.html` |
| https://readymaderc.com/products/details/85670-radiomaster-rp3-expresslrs-2-4ghz-nano-receiver-v2 | RMRC 1 $76.99 $76.99 V Order 1 2026-11-14 V02 Radiomaster RP3 V2 ELRS RX avionics | 2026-11-15 | `redesign/site/app.html`, `docs/audits/2026-11-19-T022-decisions.md` |
| https://rockwestcomposites.com/t-rnd-197-l12.html | Rock West states unidirectional pultruded tubes are "not good for torque transfer | 2026-11-18 | `docs/engineering-decisions.md`, `redesign/site/app.html` |
| https://rockwestcomposites.com/45355.html | rockwestcomposites.com/45355.html | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://rotorama.com/doprava-a-platba | Rotorama "Payment and Delivery" page read 2026-11-19 | 2026-11-19 | `redesign/qp/A/mechanism/out/T079_cost_closure.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/86771-apc-multirotor-9x4-5-2-blade-4-pack-with-adapter-rings | seen from the thrust side MR turns CCW and MRP turns… propulsion | - | `redesign/site/app.html` |
| https://readymaderc.com/products/details/premium-silicone-wire-12ga-red-1m | silicone, 1 m red + 1 m black (aircraft XT90 tail to FC BAT-IN, FC BAT-OUT to ESC) power | - | `redesign/site/app.html` |
| https://fiberglasssupply.com/epoxy/west-system/west-system-105-epoxy-resin/west-system-kits-105-epoxy-with-205-fast-hardener | snippet | - | `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/site/app.html` |
| https://zoro.com/zoro-select-foam-sheet-water-resistant-closed-cell-12-in-w-12-in-l-12-in-thick-black-zusa-eva-4/i/G7273578 | snippet | - | `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/site/app.html` |
| https://clcboats.com/products/fiberglass-cloth-2oz-39 | snippet (429 today) | - | `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/site/app.html` |
| https://rockwestcomposites.com/121709762.html | snippet (Rockwest page I read shows no price) | - | `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/site/app.html` |
| https://docs.rs-online.com/6cee/0900766b814ddd69.pdf | spec sheet pdf text (via RS datasheet | - | `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/site/app.html` |
| https://speedymetals.com/p-2363-2-x-2-12-6061-t6511-aluminum-extruded.aspx | speedymetals.com/p-2363-2-x-2-12-6061-t6511-aluminum-extruded.aspx | - | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://store.hobbyetc.com/parts/view/172747 | store.hobbyetc.com/parts/view/172747 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://store.tmotor.com/product/mn4110-motor-navigator-type.html | store.tmotor.com/product/mn4110-motor-navigator-type.html | - | `docs/audits/2026-11-21-config-study.md`, `redesign/site/app.html` |
| https://cdn.shopify.com/s/files/1/2024/0305/files/X2216.jpg | SunnySky drawing X2216 | - | `redesign/qp/A/cad/amodel/propulsion.py`, `redesign/qp/A/mechanism/out/T083_report.md`, `redesign/site/app.html` |
| https://sunwardhobbies.ca/055-pack-of-3-music-wire-36-long-ks-engineering-503 | sunwardhobbies.ca/055-pack-of-3-music-wire-36-long-ks-engineering-503 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://sunwardhobbies.ca/062-pack-of-3-music-wire-36-long-ks-engineering-504 | sunwardhobbies.ca/062-pack-of-3-music-wire-36-long-ks-engineering-504 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://sunwardhobbies.ca/1-16-pack-of-1-round-brass-tube-0-14-wall-36-long-ks-engineering-1143 | sunwardhobbies.ca/1-16-pack-of-1-round-brass-tube-0-14-wall-36-long-ks-engineering-1143 | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/site/app.html` |
| https://docs.rs-online.com/d240/A700000009631396.pdf | Supplementary: RS Components / "Precision Brand Music Wire" datasheet | - | `docs/audits/2026-11-23-T101-linkage-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://zoro.com/zoro-select-flat-bar-stock-aluminum-4-in-over-w-61f1x4-12/i/G0792933 | T-077 p8 / D-226 centre node CGE-006 bbox 100.0 x 119.6 x 20.1 mm:… airframe | - | `redesign/site/app.html`, `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/qp/A/mechanism/out/T088_stock_2026-11-22.md` |
| https://store.tmotor.com/goods.php?id=334 | T-Motor MN3110 (KV470/700/780 data, $61.90) | - | `docs/audits/2026-11-21-config-study.md`, `redesign/site/app.html` |
| https://carbonwebshop.com/shipping | Their shipping page | - | `redesign/qp/A/mechanism/out/T088_stock_2026-11-22.md`, `redesign/site/app.html` |
| https://zoro.com/zoro-select-flat-bar-stock-aluminum-25-in-over-w-61f2x25-12/i/G0529051 | thickness 50.8 -0.61 mm = 50.19… airframe | - | `redesign/site/app.html`, `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/qp/A/mechanism/out/T088_stock_2026-11-22.md` |
| https://readymaderc.com/products/details/85660-radiomaster-pocket-radio-controller-expresslrs-elrs-2-4ghz-charcoal-mode-2 | tray floor) power Amazon 1 $2.00 $2.00 EST main — V01 Radiomaster Pocket ELRS TX avionics | - | `redesign/site/app.html` |
| https://trivantage.com/itemfiles/pdfs/tds/VELCRO_Velstick_Specifications.pdf | trivantage.com/itemfiles/pdfs/tds/VELCRO_Velstick_Specifications.pdf | 2026-11-13 | `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://uscomposites.com/prices.html | US Composites has no 1080 (lightest 3 oz) | - | `redesign/site/app.html`, `redesign/qp/A/mechanism/out/T086_report.md`, `docs/audits/2026-11-20-T082-budget.md` |
| https://usplastic.com/catalog/item.aspx?itemid=26497 | usplastic.com/catalog/item.aspx?itemid=26497 | - | `redesign/qp/A/TEST-PLAN-O4B.md`, `redesign/site/app.html` |
| https://amazon.com/cncarbonfiber-200x300mm-Carbon-Laminate-Finish/dp/B07GCXX45Y | V main 2026-11-22 T2 CF sheet 0.5 mm 200 x 300 twill (FIN-005 plates, N2, C-4) airframe | 2026-11-22 | `redesign/site/app.html`, `docs/audits/2026-11-20-T082-budget.md` |
| https://readymaderc.com/products/details/premium-silicone-wire-14ga-red-1m | V Order 1 2026-11-14 W05 Heat-shrink kit 500 pc (bench stand and harness joints) power | - | `redesign/site/app.html` |
| https://readymaderc.com/products/details/85810-sunnysky-x2216-brushless-motors-long-shaft-version-880kv | V, max continuous 320 W, 2-4S, ESC 30 A, stator 22 x 16 mm, rotor 27.5 mm, shaft 3.175 mm | - | `docs/audits/2026-11-21-config-study.md`, `redesign/qp/A/mechanism/out/T083_report.md`, `redesign/site/app.html` |
| https://sparkfun.com/microsd-card-32gb-class-10.html | V07 microSD card 32 GB Class 10 for the Kakute H743-Wing log (TP-3 1 kHz log) avionics | - | `redesign/site/app.html` |
| https://zoro.com/cart | zoro.com/cart | - | `redesign/qp/A/mechanism/out/T087_report.md`, `redesign/site/app.html` |
| https://zoro.com/zoro-select-flat-al-6061-2-x-2-12-in-1-ft-61f2x25-12/i/G0529051 | zoro.com/zoro-select-flat-al-6061-2-x-2-12-in-1-ft-61f2x25-12/i/G0529051 | 2026-11-22 | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/site/app.html` |
| https://zoro.com/zoro-select-flat-stock-al-6061-1-x-4-in-1-ft-61f1x4-12/i/G0792933 | zoro.com/zoro-select-flat-stock-al-6061-1-x-4-in-1-ft-61f1x4-12/i/G0792933 | 2026-11-22 | `redesign/qp/A/mechanism/out/T086_report.md`, `redesign/site/app.html` |
| https://readymaderc.com/products/details/85975-emax-es3054-hv-high-voltage-17g-metal-gear-digital-servo | … mechanisms | - | `redesign/site/app.html`, `docs/audits/2026-11-29-AM071-vendor-scout.md`, `redesign/qp/A/mechanism/out/T086_report.md` |

## Tools and services (40)

| Source | Title | Checked | Used in |
|---|---|---|---|
| https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site | 3.1 GitHub Pages URL dependencies (live site | - | `docs/audits/2026-11-23-T104-layout-plan.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/modeling/common/relationships.md | base set | - | `docs/integration/davinci-mapping.md`, `redesign/site/app.html` |
| https://davinci-app.com/api/v2 | Base URL | - | `docs/integration/davinci-findings.md`, `redesign/site/app.html` |
| https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Scripting/docs/docs.lua | battery:healthy(instance) , battery:voltage(instance) , param:set(name, value) in | - | `redesign/qp/A/mechanism/out/T076_o4b_analysis.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/editor/pages.md | Click-steps for Dillon (from | - | `docs/integration/davinci-import-2026-11-23.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/getting-started/plans.md | cover "generating model objects, chatting with the design agent, and uploading files | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/editor/project-settings/mcp.md | DaVinci as MCP server for Claude Code: not found. The MCP page | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/integrations/overview.md | DaVinci as MCP server for Claude Code: not found. The MCP page ( and Integrations Overview | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/assets/animation/build/a-build.mp4?v=20261202a | davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/assets/animation/build/a-build.mp4?v=20261202a | - | `redesign/site/app.html` |
| https://docs.davinci-app.com/api-reference/content/add-objects.md | docs.davinci-app.com/api-reference/content/add-objects.md | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/llms.txt | docs.davinci-app.com/llms.txt | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/openapi/davinci-public.v2.yaml | docs.davinci-app.com/openapi/davinci-public.v2.yaml | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/api/personal-access-tokens | docs.davinci-app.com/pages/api/personal-access-tokens | - | `docs/integration/davinci-findings.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/api/simulation-results | docs.davinci-app.com/pages/api/simulation-results | - | `docs/integration/davinci-findings.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/browser/usage-plans-billing/overview.md | docs.davinci-app.com/pages/browser/usage-plans-billing/overview.md | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/modeling/common/units.md | docs.davinci-app.com/pages/modeling/common/units.md | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/modeling/python-database-api.md | docs.davinci-app.com/pages/modeling/python-database-api.md | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://fonts.googleapis.com | fonts.googleapis.com | - | `redesign/site/app.html` |
| https://fonts.googleapis.com/css2?family=IBM+Plex+Mono%3Awght%40400%3B500&amp%3Bfamily=IBM+Plex+Sans%3Awght%40400%3B500%3B600&amp%3Bfamily=Newsreader%3Aopsz%2Cwght%406..72%2C400%3B6..72%2C500%3B6..72%2C600&amp%3Bdisplay=swap | fonts.googleapis.com/css2?family=IBM+Plex+Mono%3Awght%40400%3B500&amp%3Bfamily=IBM+Plex+Sans%3Awght%40400%3B500%3B600&amp%3Bfamily=Newsreader%3Aopsz%2Cwght%406..72%2C400%3B6..72%2C500%3B6..72%2C600&amp%3Bdisplay=swap | - | `redesign/site/app.html` |
| https://fonts.googleapis.com/css2?family=IBM+Plex+Mono%3Awght%40400%3B500&family=IBM+Plex+Sans%3Awght%40400%3B500%3B600&family=Newsreader%3Aopsz%2Cwght%406..72%2C400%3B6..72%2C500%3B6..72%2C600&display=swap | fonts.googleapis.com/css2?family=IBM+Plex+Mono%3Awght%40400%3B500&family=IBM+Plex+Sans%3Awght%40400%3B500%3B600&family=Newsreader%3Aopsz%2Cwght%406..72%2C400%3B6..72%2C500%3B6..72%2C600&display=swap | - | `redesign/site/app.html` |
| https://fonts.googleapis.com/css2?family=IBM+Plex+Sans%3Awght%40400%3B500%3B600&amp%3Bfamily=IBM+Plex+Mono%3Awght%40400%3B500&amp%3Bdisplay=swap | fonts.googleapis.com/css2?family=IBM+Plex+Sans%3Awght%40400%3B500%3B600&amp%3Bfamily=IBM+Plex+Mono%3Awght%40400%3B500&amp%3Bdisplay=swap | - | `redesign/site/app.html` |
| https://fonts.googleapis.com/css2?family=IBM+Plex+Sans%3Awght%40400%3B500%3B600&family=IBM+Plex+Mono%3Awght%40400%3B500&display=swap | fonts.googleapis.com/css2?family=IBM+Plex+Sans%3Awght%40400%3B500%3B600&family=IBM+Plex+Mono%3Awght%40400%3B500&display=swap | - | `docs/status/weekly-2026-11-23.html` |
| https://docs.davinci-app.com/pages/api/introduction | Here is a link to the Davinci API instructions | - | `docs/integration/davinci-findings.md`, `docs/integration/davinci-research.md`, `docs/spec-amendments.md`, `redesign/site/app.html` |
| https://mathworks.com/help/aeroblks/drydenwindturbulencemodelcontinuous.html | in 4 s (landing) / 5 s (takeoff), Dryden sigma w = 0.1 x W20 (light 15 kt, 0.77 m/s) | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/params/CHANGE-LOG.md`, `redesign/site/app.html` |
| https://github.com/ArduPilot/ardupilot/tree/master/libraries/AP_HAL_ChibiOS/hwdef/KakuteF4-Wing | include ../include/minimize fpv osd.inc ("minimal drivers to reduce flash usage") | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |
| https://github.com/ArduPilot/ardupilot/blob/master/libraries/AP_Motors/AP_MotorsMulticopter.cpp | MotorsMulticopter.cpp and AP Motors Thrust Linearization.cpp , master, read 2026-11-19 | 2026-11-19 | `redesign/qp/A/mechanism/out/T074_checks12.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/api-reference/tools/invoke-one-of-the-agents-tools-directly.md | page says it does not enumerate toolboxes or tools, only Core / ReadObject are shown | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/user-guide/views/simulation.md | Physics supported | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://api.crossref.org/works/10.3390/polym18020302 | Printed polymers: fatigue limits 7-25 % of static strength for ASA, PC, Nylon 12 | - | `redesign/qp/A/structures/arm_cup_checks.md`, `redesign/qp/A/structures/arm_cup_checks.py`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/modeling/objects/code.md | Python code objects (run our own scripts). Source | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Motors/AP_MotorsMulticopter.cpp | range 0.9-1.0 , BAT CURR MAX 0-200 A "0 = Disabled", BAT VOLT MAX / BAT VOLT MIN in | - | `redesign/qp/A/mechanism/out/T076_o4b_analysis.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/modeling/objects/objects.md | The docs schema page | - | `docs/integration/davinci-mapping.md`, `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/admin/usage-and-billing.md | The Usage and Costs page | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm | three/addons/ | - | `redesign/site/app.html` |
| https://docs.davinci-app.com/pages/editor/agent/agent-tools.md | Tools (agent toolboxes). Source | - | `docs/integration/davinci-research.md`, `redesign/site/app.html` |
| https://uwarg-docs.atlassian.net/wiki/x/GYCCnQ | uwarg-docs.atlassian.net/wiki/x/GYCCnQ | - | `docs/audits/2026-11-24-T101-reserve-scout.md`, `redesign/site/app.html` |
| https://raw.githubusercontent.com/ArduPilot/ardupilot/master/libraries/AP_Scripting/AP_Scripting.cpp | VOLT MIN in SCR ENABLE (default 0), SCR VM I COUNT 10000, SCR HEAP SIZE 200 KB on SITL in | - | `redesign/qp/A/mechanism/out/T076_o4b_analysis.md`, `redesign/site/app.html` |
| https://w3.org/1999/xlink | w3.org/1999/xlink | - | `redesign/site/app.html` |
| https://w3.org/2000/svg | w3.org/2000/svg | - | `redesign/site/app.html`, `redesign/site/make_index.py` |
| https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js | { "imports": { "three | - | `redesign/site/app.html` |
