# DaVinci verification layer: plan (queued 2026-12-02, AM-098)

Goal (Dillon): "implement more of the verification we have done into DaVinci to make it more math the work we have done throughout".
Today DaVinci holds design data and geometry; the proof chain (219 parameters, 90 calculations, 111 claims, 23 requirements,
16 tests, 10 assumptions, 22 sources; redesign/qp/A/proofs/out/graph.json) is not there.

1. Parameters: every params-A.json parameter as an `attribute` (value, unit, source, EST flag) in packages by group.
2. Closed-form calculations as live Math.js equations over the parameter attributes (mass prediction, CG trim ends, static
   margin, stall speed, endurance, servo torque factor, pushrod Euler load, ...), so a parameter change in DaVinci recomputes.
3. Numerical analyses (FEA, SITL, landing dynamics, beam-column peak, 3-D gates) as result attributes + a `code` object with the
   Python function + a reference to the evidence file and run date.
4. Claims as `constraint` objects (value <= limit, kind analysis / test) under their requirement, with margin and status.
5. Tests: TP bench / flight tests as `test` objects (criteria); the 3-D gates and SITL rounds as done tests with results;
   assumptions and sources as `reference` objects (URL, date read).
6. Cross-check: read DaVinci's computed values back and compare with the Python results; mismatches reported.
7. A `davinci` target in tools/refresh.py after `proofs`, REST only, no agent prompts ($0 AI spend), new snapshot branch per sync.
Known limits: relationships at creation not available over REST (verifies links kept as text references unless that changed);
Math.js has no numerical search (beam-column peak stays a stored result); probe the equation reference syntax on a scratch
branch before any bulk write. Token in the git-ignored .env, never printed.
