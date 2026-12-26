# T-423: check of the fixes after T-422, before the last round

**Second look, 02:05: PASS for starting the round** (last section; the files read there). The first verdict, 01:47, was:

**REJECT for starting the round, for one reason: F1.** It is two lines in `entry.lua`; the repaired copy is already tried in a script test (below). Everything else can wait or is text.

Reviewer (fresh, no part in T-421 or T-422), 2026-12-25, finished 01:47. `A/` = `redesign/qp/A/`, `src/` = ArduPlane 4.7.3 source copy. EST = estimate, CALC = calculated. Read: `entry.lua` md5 `79f8ab8d`, `landing.lua` `e2498397`, `A.param` `f7aeda80`, `run_fwd.py` `fd7bf656`. No simulator was started. The unchanged `entry.lua` was run in a Lua interpreter against a small stand-in for the autopilot (mode, switch, speed, pack given by hand); "script test" below means that. It shows what the script does, not how the aircraft flies.

## Findings

| Id | Severity | What | Evidence | What to change |
|---|---|---|---|---|
| **F1** | **blocker** | **After forward flight, position 3 stays CRUISE in QLAND and QRTL, and nobody refuses it: a forward transition at about hover thrust.** Two ways: (a) the switch is in position 2 (FBWA) in cruise, a low battery or a lost radio brings the aircraft to its landing hover, the pilot moves **one click** to position 3; (b) RTL from position 5, the aircraft hovers home in QRTL, the pilot goes back to position 3 in under 0.2 s. The script sees CRUISE, says nothing and writes FBWA into position 2 as well. FBWA or CRUISE from the ground station out of QLAND or QRTL is not refused either. | `entry.lua:82` takes away only QSTABILIZE, not CRUISE. `:80` refuses only when the mode before was QSTABILIZE, QHOVER or QLOITER (17 to 19), not QLAND (20) or QRTL (21). Script test: "QLAND, F3=7", then position 3: mode 7, still mode 7 after 0.5 s, thrust value 0.343, no message. The way into these modes: `src/ArduPlane/mode_LoiterAltQLand.cpp` (`switch_qland`), `mode_rtl.cpp` (`navigate`), `A.param:348, 364, 387`. Thrust: `MAX(Q_M_THST_HOVER, last throttle)`, that is about 1.0 to 1.1 x weight (EST); the lowest ever flown, 1.22, stalled in 8 of 9 (T-422). It happens low, in the landing. It contradicts the header (`entry.lua:9`, "from wherever it is commanded, is refused") and the new card text ("In a hover positions 2 and 3 are QLOITER"). The fault is older than the fixes, T-422 did not see it; E3 closed the same hole for position 2 only | Below, "The repair". It blocks because the round takes the fingerprint of `entry.lua` (`sitl_FN7.log`, line "files"): changed afterwards, 4.5 hours of flights belong to another file |
| F2 | major, a decision, text only | **Section 9 has two gaps that would have to be filled after seeing the result.** (1) Over 1.99 kg the answer to a miss is "only in still air". The round also flies laps at 2.02 kg in still air (29 flights, my count of the plan). A miss there has no answer. (2) At 1.99 kg or less: "the highest wind that was flown without a miss" can be read as 2.0 m/s from another side, or as the three flights at 2.8 m/s, although 2.0 m/s had a miss. | Page, section 9; plan of the round (dry run): laps are flown with no wind, 2.0 m/s and three times 2.8 m/s | (1) Add: "a miss over 1.99 kg in still air: the mass limit goes down to 1.99 kg." (2) Write: "the highest wind below the lowest wind that had a miss, with every flight at that wind and below it clean." With this plan that is still air |
| F3 | minor | **A stop because the switch left position 3 gives no message.** If the reading is wrong for one pass, the aircraft goes back to the hover without a word: in the nose-down phase to QLOITER, in the climb second it stays in QSTABILIZE at hover thrust. "FORWARD READY" then comes again 8 s later while the switch still stands in position 3, and nothing happens until it is moved out and back. Safe, but the pilot does not know why. Point (c) of E6 (one message) was not done and the page does not say so. | `entry.lua:73`, `:74`; script test: 20 ms without a reading, QLOITER at once, READY 8.0 s later, second entry works after 6, 3 | One message in both lines, for example "switch left position 3, hover". On the card: "To try again: position 6, then 3" |
| F4 | minor | **READY can live on an old reading.** The 10 s count from the last calm moment, and one pass (0.02 s) is enough; the reading itself is renewed only after 2 s of calm. | `entry.lua:51` against `:53`. Script test: 90 s of gusts with 0.04 s of calm every 9 s, READY stays. The pack is still checked live, so the error is small (up to 5 % over 16.6 to 15.65 V, T-422) | Set `calm` in line 53, where the reading is renewed. READY then runs out 10 s after the last reading |
| F5 | minor | The tube is checked only before READY. If `ARSPD_USE` goes to 0 while READY stands, READY stays. The page says "no READY while `ARSPD_USE` is 0". | `entry.lua:60`, `not r and` | Take out `not r and` |
| F6 | minor | "Without the script positions 2 and 3 never start a transition" is not true for a script that is killed: in forward flight the values stay CRUISE and FBWA; stopped while disarmed, position 2 stays FBWA until the restart. The card line for "STOPPED" / "Script error" (QLOITER only, land, restart) covers the first case. | `prep/cl307.md`; `entry.lua:69`, `:75`, `:83`. Script test: disarmed F2=5, cruise F3=7, F2=5 | Say "a script that was never loaded". In the bench step 4b: stop scripting while **armed**, as the order of the text already suggests |
| F7 | minor | Three words of the table in section 8. (g) The judge lists the roll flight with "landed 0": the log ends in cruise, not mentioned. (c), (e) Next to "hand-over completed 0" it also lists "time to 1.3 Vs". (e) "lowest 24 m on the way down": I cannot find it. From the loss to QLAND the lowest is 42.6, 47.6, 54.6 and 60.5 m. | `T421_rroll`, `T421_rwrong05`, `T421_rradio0` to `3`, `results_t353.one` | Correct the text or say what 24 m means |
| F8 | minor | The seven tests compare text. They notice when a line is taken out, not when the script does the wrong thing: F1 passes all of them. | Next section, question 5 | Not now. Later one test that runs the script against a stand-in, with the cases of this page |

## The repair of F1

Three edits, nothing else. `test_t421.py` line 25 compares the old text of line 82 and has to follow.

```lua
local function vtol(m) return m and m >= 17 and m <= 23 end      -- the hover modes, QLAND (20) and QRTL (21) too
-- line 80:  ... (m == CRUISE or m == FBWA) and vtol(was) then ...
-- line 82:  ... since = nil; if not t0 and (slot == QSTAB or vtol(m)) then set_slot(QLOITER) end end
```

Script test of a copy with these edits (md5 `d47afd0a`): QLAND and QRTL after cruise, position 3 is QLOITER; RTL in forward flight and back to position 3 is still CRUISE; FBWA from the ground station out of QLAND is refused; normal entry and the entry with a pause of 150 ms are the same as before. If QRTL starts while the aircraft still flies forward, position 3 now gives the hover, as position 2 already does.

**To start the round:** put these edits in (and F3 to F5 if wanted, in the same edit), write the test first, fly two flights of the case (position 2 in cruise, low battery, position 3 in QLAND; RTL, position 3 in QRTL) and two normal entries that repeat 1.377 to 1.386, fill the two gaps of section 9, write `sitl_FN7.log` anew. With exactly these edits I see no need for another full review; with F3 to F5 as well, one look at the diff.

## The questions

**1. E1: closed.** The thrust is lowered only after the command that starts the nose-down phase. Script test, pause of 150 ms at 980 ms: the old script gives FBWA with the value already back at 0.343, the new one with 0.476 and lowers it 0.1 s later. The paths of `step()`:

| Path | Result |
|---|---|
| Break-off, failsafe, too long, disarm | `stop()` or `not t0`: values back in the same pass, after a disarm one pass later (0.02 s) |
| Script error, caught | Both values and both positions back, hover |
| Script killed | Values stay until the restart (known, T-422 E4). `landing.lua` now keeps its ground cap: seen in `T421_rhard500_high` |
| `raised` set twice | Right: the second time starts the 0.1 s. It cannot be empty in between, because `lower()` waits for FBWA |
| `kind` empty | Right: the next message comes in any case. "READY" always has a reading (`hov`) |
| `slot2` | Right everywhere: QLOITER in every hover mode, QLAND, QRTL and during the entry; FBWA in forward flight and disarmed |
| `slot` (position 3) | **Wrong in QLAND and QRTL after cruise: F1** |
| `calm` | Works, with F4 |

**2. Stop when the switch leaves position 3: safe.** It fires on one wrong pass, the autopilot itself waits 0.2 s. `get_pwm` gives nothing only for a channel that does not exist (`bindings.desc:434`). Radio lost: the value stays the last one; in `T421_rradio0` to `3` the script reacted to CIRCLE 1.1 to 1.2 s after the loss and not to the switch. A receiver that sends preset values gives the same end earlier: QLOITER. It cannot fire after the wing carries, because the script is in CRUISE by then and no longer looks. What is missing is the message (F3).

**3. READY can end while the switch is moving. Harmless.** The mode is taken 0.2 s after the switch has come to rest. If READY ended before that, position 3 is QLOITER: the aircraft goes on hovering and the message "NOT READY" is there. If it ends after that, the entry flies with a good reading, because the script no longer measures once the mode is QSTABILIZE. There is no state in between (script test). READY that comes back while the switch stands in position 3 starts nothing.

**4. Yes, a changed position value acts only when the switch moves.** `src/RC_Channel.cpp:634` (`debounce_completed`) reports a position once, after 0.2 s at a new place; only then is the parameter read (`src/ArduPlane/control_modes.cpp`, `mode_switch_changed`). It is read again without a movement only at the start (`system.cpp:155`) and by two switch functions (`RC_Channel_Plane.cpp:54, 386`) that `A.param` does not use (`RC5`, `RC6`, `RC9_OPTION` 153, 0, 31). After a lost radio ArduPlane restores the mode from before, not the switch (`events.cpp`, `rc_failsafe_short_off_event`), and only if the script has not changed it. So `FLTMODE2` changes nothing by itself at arming, at the hand-over or on the way back.

**5. Tests and table.** The class `Script` was run against the files from before: all seven new tests fail, and one older one whose text had changed. Against the files of now: 15 of 15; the whole file 22 of 22. They compare text (F8). All 34 flights were judged again and the thrust worked back from the logs:

| Rule | Page | Mine |
|---|---|---|
| (a) new / old script with a pause | 1.377 to 1.386 / the same | 1.386, 1.377, 1.386, 1.378 / 1.385, 1.377, 1.386; no miss |
| (b) pause over the hand-over | all lines kept | no miss (2) |
| (d) script killed | "on the ground" in both | seen in `T421_rhard500_high`; touchdown 0.30 m/s |
| (e) lean after the radio loss, from the first vertical | 8.0 to 19.4 deg | 11.7, 12.2, 8.0, 19.4 deg |
| (f) normal entries | 1.305 / 1.377 to 1.385 / 1.447 to 1.454 | the same, no miss |

Read closely: `T421_rlag980_400` (FBWA 1.4 s after the switch, complete flight), `T421_rhard500_high`, `T421_rwrong05` (QLOITER 0.5 s after the entry), `T421_rradio2`. All as the page says, except F7. The script copies in the flights are the present `entry.lua`, apart from the lines the test keys put in.

**6. Section 9: fair, with the gaps of F2.** The line is not moved, a flight is not repeated, every miss stays in the table. It was written before the flights: no flight of FN7 exists, the page was last changed at 01:37. The formula is right (the margin goes with the square root of CLmax) and asks for more CLmax the lower the miss was. For the known case (1.129) it asks for 0.751 against the assumed 0.75, so it only works together with "still air before TP-11", which the card has.

**7. Lua code.** The file loads, and the branches ran in the script test without a fault, also those that no flight has reached: the timeout (`LONG_MS`), the message for a missing tube, a disarm in the nose-down phase and a caught error in the climb second (values back, hover). `landing.lua`: `HOVER` is set before its first use, `prep/landing_final.lua` is the same file, so the start check of the round finds it. `run_fwd.py`: the changes act only with the keys `entlua`, `entlag`, `entwrong`; `FLTMODE2` is 19 only with `entry=script`. `patch421.py` runs through in a copy; the two scripts it rewrites still parse.

## Scorecard

| Criterion | Score | Reason |
|---|---|---|
| `tools/ledger_audit.py` | PASS | 126 requirements, 409 tasks, 0 errors |
| `test_t421.py` | PASS | 22 tests, OK |
| `run_all.py`, `bom_a.py`, CAD gates | N/A | forbidden by the brief, or no part or price changed |
| CLAUDE.md, flight cases pass against their limits | **FAIL until F1** | a transition at about hover thrust is possible out of a landing |
| CLAUDE.md, every number cites its source | PASS | except "24 m" (F7) |
| Rules written before the flights | PASS | with F2 |
| Plan of the round | PASS | 682 flights in the dry run, as in T-422 |
| Signed judging files | PASS | `results_t353.py`, `final_t353.py`, `hover_t353.py` have the fingerprints signed in T-422 |

**Process.** The agent log of the standard is not used in this repo (`LOCAL.md`). The fixes were written with tests first and flown before this review; the log of FN7 was made at 01:37, before the review was done, and has to be made again.

**Simpler, or removable?** Lines 73 and 74 could be one: whenever the switch leaves position 3, stop and go to QLOITER. That also gives F3 one message instead of two. Not needed before the round.

## Second look (02:05)

**PASS. Nothing in this diff has to stop the round of 682 flights.** It holds for these files and no others:

| File | md5 |
|---|---|
| `A/sitl/lua/entry.lua` | e9c34b3e0b379cbdea13bc132b3cbe16 |
| `A/sitl/lua/landing.lua` | e24983973e4d68f762d03a05bcb5660f |
| `A/A.param` | 3ade96cd35f9b88c7efebb4bc5245c59 |
| `A/sitl/run_fwd.py` | ed6ddd4096ef42589309e50fba8951d0 |

| Checked | Result |
|---|---|
| F1 | As in the repair above. Position 3 is QLOITER in every hover mode, QLAND and QRTL; FBWA and CRUISE are refused out of all of them. Back to CRUISE from RTL and from the circle after a radio loss still works |
| F3, two lines made one | Same order of decisions: another mode first, then the switch, then the time, then the nose. New: in the climb second the script itself goes to QLOITER; the mode of the new position follows 0.2 s later |
| F4, F5 | Right. READY always has a reading and a last reading when they are used |
| New test that runs the script | 48 of 48 on this file. It fails 20 on the version I read first and 31 on the version of T-422, as the page says. `test_t421.py` with it: 23 tests, OK |
| `A.param` | No value changed since my first look: the parameter files of `T421_rcalm` and `T421_ncalm` are the same, and the lines the simulator leaves out are the same as in the older copy, apart from `FLTMODE2` and `FLTMODE3` (19) |
| `run_fwd.py` | Acts only with `late3`. A round flight moves the switch to position 2 or 3 only for the entry and in forward flight, so the F1 lines cannot change its path |
| `prep/landing_final.lua`, signed judging files | Unchanged |

**Flights, judged by me again.** Normal entries and the one with a pause: 1.378, 1.386, 1.377, 1.382, 1.306, 1.454 and 1.385 x weight, no miss, within 0.001 of section 8. Wrong position, RTL and radio: hover and landing, the message comes.

**F1 was real.** Position 3, 12 s after QLAND or QRTL began (2 to 4 m/s, 45 to 49 m high):

| | Present file (`T421_nhov_*`, 4) | Version I read first (`T421_phov_*`, 4) |
|---|---|---|
| Mode after the switch | QLOITER | CRUISE |
| Largest angle of attack over 8 m/s | never that fast | 67 to 70 deg |
| Motor at full, longest | none | 0.70 and 0.75 s after QLAND, 0.05 and 0.15 s after QRTL |
| Lean in the return | inside the limit | 66 deg after QLAND |
| End | landing | landing; after QLAND only because the airspeed guard of `landing.lua` stepped in |

These flights began at 45 m. How it ends from a lower height was not flown.

**Not blocking, no change to a fingerprinted file:**

- All 14 late-switch flights that fly this case (`nlate`, `plate`, `nhov`, `phov`) list "farthest point" 270 to 285 m, old and new version alike. It is the test path (straight out, no laps, until the fence sends the aircraft home), not the script. Name it in the table of section 8b.
- After a break-off the script says "NOT READY, pack 14.8 V" (`T421_nwrong05`, `nwrong3`, `nrtl3`): the pack estimate is under 15.45 V by then. In practice there is no second try in the same flight. The card should say so and not promise one.
- "NOT READY, hover throttle 0.273 not 0.316" is 52 characters with the name in front; the length test only reads the fixed texts. The last digits can be cut off on the radio screen.
- `sitl_FN7.log` still holds the old fingerprints. Start the round without `RESUME`, so that it is written anew.
