# Scripts of concept A

**On the SD card (`APM/scripts/`) go exactly three files:** `spin_cap.lua` (motor cap over the pack voltage, D-277), `landing.lua` (automatic landings, way home as a hover, airspeed guard, GPS lost; D-294, D-301, D-309) and `entry.lua` (the change to forward flight and an early break-off; D-307, D-310).

Every other file here is a trial version. The flight records under `../../mechanism/out/` name them, so they stay. **Never put one of them on the card.** A trial version beside the real one would write the same parameters.

After any change: `python -B ../../mechanism/out/T353_table/test_entry_run.py`, then the bench steps of `../../TEST-PLAN-O4B.md` 2.0b.
