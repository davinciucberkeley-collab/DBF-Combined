# Build film fixes: Dillon's audit (queue, 2026-12-02)

Fixes Dillon asks for while auditing the build film. They are stored here and applied together; **no re-render until Dillon gives the go-ahead** (AM-095).
When he does: apply every OPEN item below, then `python -I tools/refresh.py --only film`, check each fixed step by frame grabs, and mark the items DONE with the evidence.

Also pending for the same render: step E2 card wording for the AVN-010 carriers (D-268; `tools/refresh.py --check` lists the film stale).

| # | Step | Dillon's note (verbatim) | What is wrong (diagnosis) | Planned fix | Status |
|---|---|---|---|---|---|
| F1 | B1 (step 20/67, film 3:12-3:33) | "in this step, it is hard to see what is happening" | One step and one wide, oblique shot cover four actions: motor to X-mount, mount to cup, props on, and the whole cage docking from below (42 parts). The motors are small in frame; six callouts and their leaders overlap (the "Strut clamp" leader runs through its own label); the make-it banner is two lines of text over the picture; the dock motion is 1.7 s, then the shot holds. | Split B1 into short beats, each with its own close camera: (a) one motor onto its X-mount and the mount onto its cup, close-up on one arm tip, the other three appear done; (b) the props, close-up showing the MRP / MR rotation arrows; (c) the cage unit docks from below, a wider view with the motion slowed. Fewer callouts per beat (3 at most), leaders kept clear of labels, the banner at one line. Card text stays as in the written guide. | OPEN |
