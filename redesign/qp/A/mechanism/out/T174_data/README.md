# T-174 working notes (build sequence panel, stage 2)

Plan: A = exporter in DBF-Combined; B = hangar branch design/concept-a-reborn/build-sequence-mode (data, core, viewer commits).
Facts found: assembly.json holds only the 44 main-run steps; bench runs are in assembly_bench.json (16) and assembly_spar.json (4); a_build_steps.BY_ID holds titles (pure data).
Design: step.run = main | d202-bench | spar-bench; kind = main|bench|marker (bench = the 16 D-202 steps; the 4 spar-plug steps stay kind main, bench true, run spar-bench).

## Status
- Part A: DONE. export_build_sequence.py exit 0; counts 77/48 main/16 bench/13 marker, 137 unique, 0 ids missing from plane.yaml, 64 steps have gate result (44+16+4).
- Part B: DONE. Commits 14bb0bf (data), 984d315 (core), e1c8195 (viewer + tests). pytest 16 passed; node ok; build-index 77 steps; full build-index restored (3 designs); browser check ALL MATCH, 0 page errors (browser_check.out).
