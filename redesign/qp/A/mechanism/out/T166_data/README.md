# T-166 read-back plan
1. GET /usage before and after (GET only, 1 s sleep, 429 wait 60 s once, 5xx stop route).
2. Branch native-probe-2026-12-04: GET material 4395d28c and geometry 440ec1d6; list density-like keys; check mass.
3. Branch native-parts-2026-12-09: GET 39 ids; compiled flag, volume, bbox.
4. Compare with preview volumes (T164_summary / T158 / T161 / T154 data); write T166_report.md.
5. Scan outputs for the token.
