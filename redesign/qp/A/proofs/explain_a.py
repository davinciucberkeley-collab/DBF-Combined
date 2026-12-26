"""Plain-English layer for the concept A proof chain (presentation only; no number, limit or pass / fail rule lives here).

Read by render_readable_a.py, which joins it to out/graph.json and writes out/READABLE.md and out/readable.js (the Explorer's
Guide pages). Nothing in this file is read by build_graph.py, so the strict build cannot be affected by it.

Per claim (EXPLAIN[claim id]):
  g        group id (GROUPS)
  why      one plain sentence: what is being checked and why it matters to the aircraft
  formula  the formula in words and symbols
  sym      {symbol: meaning in words}; units come from the inputs table
  steps    [(name, python expression, unit, label)] evaluated in order over the calculation's inputs and outputs
           (the renderer substitutes the real values, shows the arithmetic and compares the last step with the stored value)
  ms       (stress, allowable, unit, load text) for margin-of-safety claims: MS = allowable / stress - 1, numbers copied
           from the cited structures file (not part of the strict chain; the renderer flags any disagreement)
  via      for a stored result (not recomputed here): the analysis that produced it and how to redo it
  real     how a student would check it in the real world
  limit_why  why the limit is what it is
  tab      {input symbol: (column names, row labels or None)} so a list input is shown as a table
Every number is read from the graph at render time, so an edit to a parameter can never leave this text stale.
"""

# ------------------------------------------------------------------ groups (reading order)
GROUPS = [
    ("mass", "Mass", "Will the aircraft weigh what we say it weighs? Every other number (thrust margin, stall speed, loads) is scaled by this one."),
    ("cg", "Balance: centre of gravity and static margin", "Does the aircraft balance in the right place, and will it fly straight (stay pitch-stable) in cruise?"),
    ("hover", "Hover thrust, motors and ESC", "Can four motors lift it with margin, and do the motors and speed controllers stay inside their current ratings?"),
    ("struct", "Structures and loads", "Do the tubes, joints, printed parts and foam survive the loads we expect, with the safety factor on top?"),
    ("cost", "Cost", "Does everything we buy fit inside the $2,000 limit, with room for prices that turn out higher?"),
    ("mission", "Mission, energy and range", "Does the battery last long enough for the mission, and does the aircraft stay inside the flying field?"),
    ("flight", "Flying qualities: stall, yaw, wind, control", "Can it be steered and held steady in hover, in wind, and in fast flight?"),
    ("aeroelastic", "Flutter, divergence and gusts", "Can the wing and elevons shake themselves apart at speed? Is there a safe gap to our top speed?"),
    ("vib", "Vibration", "Do the structure's natural frequencies stay away from the motor frequencies, and does the flight computer feel acceptable vibration?"),
    ("pack", "Packaging and the 3-D model", "Does it fit in a car, and does the CAD model assemble with no parts colliding?"),
    ("sched", "Schedule", "Is the build finished and flown by 30 April 2027?"),
]

# ------------------------------------------------------------------ how to read
INTRO = [
    "This is a checking list for the aircraft. Each card below is one claim: a number the design depends on, written so you can redo it yourself with a calculator.",
    "A claim is a number plus a limit. For example, 'the predicted mass is 1.466 kg and must be at most 1.467 kg'. Every card answers the same six questions, in the same order.",
]
HOWTO = [
    ("What is being checked", "One sentence: what the number is and why the aircraft needs it to be inside a limit."),
    ("The formula", "The rule that turns inputs into the result, with every symbol explained in words and units."),
    ("The inputs", "Each input with its value, unit and where it came from, named as a document, not an id. Inputs marked ESTIMATE have not been measured or confirmed yet. Inputs marked ASSUMPTION are a deliberate guess the team has written down."),
    ("The arithmetic", "The inputs put into the formula, step by step. Redo it on a calculator; you should get the same answer to the digits shown."),
    ("The result and the margin", "The result next to its limit, and how much room is left. A positive margin is a pass. A margin of +5 % means the result has 5 % to spare."),
    ("How to check it in real life", "The test or measurement that would confirm it on a real aircraft. Tests marked 'planned' have not been run: nothing is built yet."),
]
STATUS_WORDS = [
    ("UNVERIFIED", "The arithmetic works and the limit is met, but at least one input is an unconfirmed estimate or an upstream claim is itself unverified. Treat as 'probably fine, not proven'."),
    ("CHECKED", "The arithmetic works, the limit is met, and every input is traced to a repo file or vendor source that was compared on the date shown. Still no physical test."),
    ("VERIFIED", "A physical test has been run and passed. No claim has this status yet: nothing is built."),
    ("PROPOSED", "A value with a written basis but no calculation yet."),
]
STATUS_FAIL_WORDS = "The limit is NOT met: the result is on the wrong side of its limit, so this is a failing check whatever the input status. Inputs marked ESTIMATE can move the number, but a fail is a fail until the design or a measured input changes it."  # AM-102: the UNVERIFIED wording said 'limit is met' on failing cards
NUMBER_RULES = [
    "Results are shown to 5 significant figures and inputs as stored (up to 6), so a calculator should land on the last digit shown give or take 1.",
    "'Stored, not recomputed' means the number comes from a report written by a bigger analysis (finite-element run, simulation, CAD collision check). The card names that report and how to rerun it; this chain does not redo it.",
    "Margins use the project's rule: for a limit that is not zero the margin is the fraction of the limit left over; for a limit of zero (margin of safety, overlap counts) it is the signed distance to zero in the claim's own unit.",
]

GLOSSARY = [
    # (term, meaning, section)
    ("Concept A", "The aircraft being built: a scaled quad tailsitter. About 1.98 kg predicted, 0.95 m wing, four motors in an X, sits on its fin tips, takes off like a quadcopter, pitches 90 degrees and flies like a plane, then pitches back to land.", "Aircraft"),
    ("Tailsitter", "An aircraft that takes off and lands standing on its tail. Here the whole aircraft tips forward to change between hover and wing-borne flight.", "Aircraft"),
    ("Hover mode / cruise mode", "Hover: nose up, the motors hold it up like a quadcopter. Cruise: nose forward, the wing makes the lift, as in an ordinary plane.", "Aircraft"),
    ("Transition", "The few seconds in which the aircraft pitches between hover and cruise. Thrust and control are tight here.", "Aircraft"),
    ("Cage / hub / arms / bridge", "The printed and tube structure that holds the four motors. Arms are the carbon tubes to the motors, the hub joins them, the bridge tube carries the hub load into the wing spar.", "Aircraft"),
    ("Elevon", "A wing flap that works as both elevator (pitch) and aileron (roll). Two of them, one per wing half.", "Aircraft"),
    ("LE / chord", "LE is the wing's leading edge. Chord is the front-to-back width of the wing (245 mm here); positions are measured aft of the LE.", "Aircraft"),
    ("CG", "Centre of gravity: the point where the aircraft balances. Measured in mm aft of the leading edge. Too far aft makes it unstable; too far forward makes it hard to pitch.", "Balance"),
    ("NP", "Neutral point: the position of the CG at which the aircraft is exactly neutrally stable in pitch. The CG must sit ahead of it.", "Balance"),
    ("SM / static margin", "Static margin = (NP - CG) / chord, as a percent. It measures how far ahead of the neutral point the CG sits. At least 5 % chord is required.", "Balance"),
    ("T/W", "Thrust-to-weight ratio: total thrust of the four motors divided by the aircraft's weight. Above 1 it can lift off; the team requires 2.0 with a fresh pack and 1.6 with a worn one.", "Propulsion"),
    ("Fresh / sag", "Fresh pack: fully charged, 16.8 V for four cells. Sag: the pack nearly empty (20 % left) with its voltage dropping under load (14.92 V at rest in the model); thrust is lower.", "Propulsion"),
    ("Spin cap / duty", "Duty is the fraction of full throttle. A script on the flight controller sets the highest duty from the battery voltage (0.93 on a full pack, 1.0 on a low one), so the propeller stays under its rpm limit; 0.94 applies if the script is not running.", "Propulsion"),
    ("Derate", "A knock-down multiplier (0.93) applied to the published propeller thrust table because real thrust is usually lower than a vendor table.", "Propulsion"),
    ("Cant", "The sideways tilt of each motor's thrust line (17 degrees) that gives yaw authority.", "Propulsion"),
    ("ESC", "Electronic speed controller: the box that drives a motor from the battery. One per motor. Rated in amps.", "Propulsion"),
    ("4S, mAh, Wh", "4S: four lithium cells in series (14.8 V nominal, 16.8 V full). mAh or Ah: charge capacity. Wh: energy (Ah x volts).", "Propulsion"),
    ("X2216, KV880, APC 9x4.5MR", "The motor (SunnySky X2216, 880 rpm per volt) and the propeller (APC, 9 in diameter, 4.5 in pitch) used on all four positions.", "Propulsion"),
    ("Gate", "A limit a design number must pass before the team may order or fly.", "Process"),
    ("EST / ESTIMATE", "A number the team estimated rather than measured or took from a vendor page. EST inputs are the reason many claims are UNVERIFIED.", "Process"),
    ("UNVERIFIED / CHECKED / VERIFIED / PROPOSED", "The status words. See the status list at the top of this page.", "Process"),
    ("Assumption (ASM-)", "A guess the team has written down on purpose, with the reasoning, so it can be replaced by a measurement later.", "Process"),
    ("Margin", "How much room a result has to its limit, as a percent of the limit. Positive passes. Negative fails.", "Process"),
    ("MS (margin of safety)", "For structures: MS = allowable stress / design stress - 1. MS = 0 means the part is exactly at its allowable under the design load; MS = +0.5 means it can take 1.5 times that load. It is >= 0 to pass.", "Structures"),
    ("Utilisation", "Design stress divided by allowable stress. Utilisation = 1 / (1 + MS). Utilisation 0.5 means the part uses half of what it can carry.", "Structures"),
    ("Factor of safety", "A multiplier on the expected load so that the part still has margin if the load is bigger than predicted. Here the design load is 1.5 x limit load x 1.15 (= 1.725) for carbon and metal parts and 2.156 for printed and bonded parts.", "Structures"),
    ("Limit load / ultimate load", "Limit load: the largest load expected in service. Ultimate: limit x the factor of safety; the part must carry ultimate without breaking.", "Structures"),
    ("Allowable", "The stress a material or joint is allowed to carry. Many allowables here are EST until a coupon (a small test piece) is broken on a test stand.", "Structures"),
    ("Prop strike", "The propeller hitting the ground or an object. The team treats a 30 N strike on one prop as a design load case (a damage case, factor 1.0).", "Structures"),
    ("CFRP, PETG, XPS", "Carbon-fibre tube; PETG printed plastic (the printed parts); XPS the pink extruded foam of the wing core (FOAMULAR 150).", "Structures"),
    ("MPa, kPa", "Units of stress. 1 MPa = 1 N per square millimetre; 1 kPa = 1/1000 of that.", "Structures"),
    ("Fatigue", "Failure from many repeated small loads rather than one big one. Checked against the propeller's once-per-turn shake over the flight life.", "Structures"),
    ("n, g-load, VD", "n is load factor (3.4 means 3.4 times weight). VD is the design dive speed, 24 m/s: the fastest speed the structure is designed for.", "Flight"),
    ("Vs, CLmax", "Vs is stall speed (the lowest speed the wing can still fly). It depends on CLmax, the wing's peak lift coefficient, which is an assumption (0.75) until a flight measures it.", "Flight"),
    ("Flutter / divergence / reversal", "Three aeroelastic failures. Flutter: the wing or control surface oscillates and grows. Divergence: the wing twists more as it gets more lift until it breaks. Reversal: the elevon works backwards. The team requires all of them to be at least 1.2 x VD = 28.8 m/s.", "Flight"),
    ("Yaw authority", "The twisting force about the vertical axis the motors can produce for steering in hover (N m). Needs at least 0.35 N m.", "Flight"),
    ("SITL", "Software-in-the-loop: the real autopilot software flying a simulated aircraft on a computer. Simulation results are marked CHECKED at best, never VERIFIED.", "Flight"),
    ("BATT_LOW", "The autopilot's low-battery trigger. After it fires the aircraft must land with the energy left.", "Mission"),
    ("FE / FEA", "Finite-element analysis: a computer model that splits a part into small pieces to find its stress. The FEA files are separate from this chain; the chain stores their results.", "Structures"),
    ("Rotor band, 1P, 2P", "The vibration frequencies produced by the spinning propellers: 1P once per turn, 2P twice. Structures must stay 20 % away from them.", "Vibration"),
    ("Gain margin", "How much the control loop's gain could be multiplied before the loop goes unstable. At least 2 is required.", "Vibration"),
    ("BOM", "Bill of materials: the list of everything bought, with price. The file is BOM-A.csv.", "Cost"),
    ("G7", "The cost gate: total at most $1,800 and at least $100 left under $2,000 even if the unverified prices run 30 % higher.", "Cost"),
    ("D-xxx (D-206, D-182 ...)", "Design decision numbers from the team log (redesign/params/CHANGE-LOG.md). 'D-206' is decision 206. A number in a card's source name tells you which decision changed the design.", "Ids"),
    ("QP-n, FIXES, FIXES2", "QP-1 to QP-5 are the design review rounds (boards). FIXES and FIXES2 are the fix lists the boards produced.", "Ids"),
    ("A-P3, A-U1, A-D2 ...", "Requirement ids in REQUIREMENTS-A.md. U = user constraint, P = performance, D = design target. Each claim lists the requirement it verifies.", "Ids"),
    ("CL-A-..., CALC-A-..., P:..., ASM-A-..., SRC-A-..., T-A-...", "Ids used by the proof chain. CL = claim, CALC = the calculation behind it, P = a parameter (input number), ASM = assumption, SRC = source document, T = planned test. The Guide shows the readable name; the id is for searching.", "Ids"),
    ("Part ids (WNG, FIN, CGE, PRP, PWR, GER, MEC, AVN, HWC)", "Prefixes of parts in the CAD model: WNG wing, FIN fins and ribs, CGE cage (hub, arms, tray), PRP propulsion (motors, props), PWR battery and power, GER landing gear (foot shoes), MEC mechanics (servos, linkages), AVN avionics, HWC hardware (screws, nuts).", "Ids"),
    ("M1 ... M12", "Planned measurements in the team's test plan (for example M1 thrust stand, M5 CG on a knife edge). The 'How to check' text names the test.", "Process"),
]

# ------------------------------------------------------------------ shared symbol wording
S_MASSG = {"over": "build overrun: extra mass allowed for glue, wire and things not drawn, as a fraction of the predicted mass (AM-230, D-286)",
           "gf": "growth factor: multiplier on the CAD mass for parts that are heavier in real life than drawn", "basic": "total mass of every part as drawn in the CAD model"}
S_PROP = {"m": "aircraft mass used", "g": "gravitational acceleration", "kv": "motor speed constant (rpm per volt)", "rm_ohm": "motor winding resistance",
          "i0_a": "motor no-load current", "rp_ohm": "battery pack internal resistance", "derate": "knock-down on the published thrust table",
          "cant_deg": "tilt of each thrust line", "download": "fraction of thrust left after the propeller wash hits the wing", "hot_sag": "extra knock-down on thrust for a hot, nearly empty pack",
          "spin_cap": "highest throttle the software allows (duty)", "v_limit": "pack voltage at which full throttle reaches the propeller rpm limit (D-277 schedule: cap = V_limit / pack voltage)", "v_fresh": "full pack voltage", "v_sag_rest": "worn pack voltage at rest", "apc_table": "vendor static thrust and power at each rpm",
          "lo": "lowest entry thrust the transition needs, in multiples of weight", "hi_frac": "highest entry thrust allowed, as a fraction of the sagged thrust", "duty": "throttle of the one motor"}
PROP_TAB = {"apc_table": (["rpm", "static thrust (N)", "shaft power (W)"], None)}
TW_FORMULA = ("T/W = (4 x T x cos(cant) x derate x hot) / (m x g)  where T is the thrust of one APC 9x4.5MR propeller at the rpm that the "
              "SunnySky X2216 motor reaches on the duty-capped bus voltage. Entry window = (0.80 x T/W_sag - 1.33) / (0.80 x T/W_sag + 1.33).")
TW_METHOD = ["The motor speed is found by balancing motor torque against propeller torque (prop_a.py, bisection over the vendor table above); "
             "that iteration is not hand-friendly, so this card shows the last step by calculator and gives the command to rerun the whole model:",
             "python -I redesign/qp/A/prop_a.py   (prints the same thrusts in gf)"]
TW_REAL = ("Thrust stand test TP-1 (T-A-BENCH-THRUST): one X2216 motor with one APC 9x4.5MR, sagged pack up to 94 %, full pack up to 93 %; log thrust, volts, amps and rpm, also at the hover thrust 533 gf and 549 gf. "
           "Pass: measured thrust is at least 0.889 of the vendor table at the same rpm.")
MS_SYM = {"stress": "design stress in the part under the design load (load x factor of safety)", "allow": "allowable stress: what the material or joint may carry",
          "MS": "margin of safety"}

# ------------------------------------------------------------------ the claims
E = {}


def C(cid, g, why, **kw):
    E[cid] = dict(g=g, why=why, **kw)


# ---- mass
C("CL-A-MASS-PRED", "mass",
  "Adds up what the aircraft will really weigh (CAD mass plus growth plus build overrun) so the thrust, stall and energy numbers all use a mass we can defend.",
  formula="m = basic x gf / (1 - over)", sym={**S_MASSG, "m": "predicted take-off mass"},
  steps=[("m", "basic*gf/(1 - over)", "kg", "predicted take-off mass")],
  limit_why="Mass is not a design target (AM-103, D-273): the aircraft only has to fly at its real mass, which the flight checks test. This check keeps it under the about 20 kg the team can carry.",
  real="Weigh-in test T-A-WEIGH: weigh the foam block, printed parts, epoxy joint and servo as they are built, then the whole aircraft with battery; the flight checks are re-run at the weighed mass. Use a kitchen scale good to 1 g.")
C("CL-A-MASS-GATE-ROOM", "mass",
  "Checks the predicted mass against the heaviest mass the motors can still fly through a transition with the required +-5 % throttle window. Above that mass the aircraft cannot be flown safely.",
  formula="m = basic x gf / (1 - over)  (same as the mass prediction), compared with the window mass", sym={**S_MASSG, "m": "predicted take-off mass"},
  steps=[("m", "basic*gf/(1 - over)", "kg", "predicted take-off mass")], limit_why="The limit is CL-A-WINDOW-MASS, the heaviest simulated aircraft that keeps every limit over the +-5 % throttle window at the wind limit of the flight card (D-297; the old 1.47 kg gate is retired).",
  real="Weigh-in (T-A-WEIGH), then the bench thrust test (M1) replaces the 0.93 derate in the window mass. The margin is the room the team has for anything added later.")
C("CL-A-MASS-USER", "mass",
  "Checks the mass against the project's hard cap of 25 kg for a four-person-portable aircraft. This is a sanity check: the aircraft is about 13 times under it.",
  formula="m = basic x gf / (1 - over), compared with 25 kg", sym={**S_MASSG, "m": "predicted take-off mass"},
  steps=[("m", "basic*gf/(1 - over)", "kg", "predicted take-off mass")], limit_why="25 kg (55 lb) is the user's portability cap in CLAUDE.md.", real="Any scale. The aircraft fits a bathroom scale.")
C("CL-A-STRUCT-MASS", "mass",
  "Adds the structure groups (wing, fins, feet, hardware, cage) and checks the total against the 494 g ceiling set by the design board, so the structure does not eat the payload budget.",
  formula="structure = wing + fins + feet + hardware + cage", sym={"g": "list of group masses in grams: wing, fins, feet, hardware, cage"},
  steps=[("g_total", "sum(g)", "g", "structure mass")], tab={"g": (["mass (g)"], ["wing", "fins", "feet", "hardware", "cage"])},
  limit_why="494 g is the structure ceiling from the QP-4 board.", real="Weigh each assembly as built (T-A-WEIGH) and add them.")

# ---- balance
C("CL-A-CG", "cg",
  "The aircraft must balance at least 19 mm aft of the wing leading edge or it will be nose-heavy and the elevons cannot pitch it over in transition.",
  via="the CAD model: every part's mass and centroid (sitl/cad_mass.json); CG = sum(mass x position) / sum(mass)", formula="CG = sum(m_i x x_i) / sum(m_i)  over every part",
  sym={"v": "CG position aft of the leading edge"}, limit_why="19 mm is the forward end of the design CG band.",
  real="CG breadboard (T-A-CG-BREADBOARD): balance the built aircraft on a knife edge under the wing and measure the distance from the leading edge.")
C("CL-A-CG-HI", "cg", "The same CG must not be further aft than 30.35 mm, or the aircraft is too close to unstable in pitch.",
  via="the CAD mass file (same value as the previous card)", formula="CG as above, compared with the aft limit", sym={"v": "CG position aft of the leading edge"},
  limit_why="30.35 mm is the aft end of the design band (hard aft limit 30.75 mm = lowest NP estimate 43.0 mm less 5 % of the chord, D-280; was 31.35 / 31.75 mm at D-265).", real="Knife-edge balance (T-A-CG-BREADBOARD).")
C("CL-A-CG-TRIM-AFT", "cg", "The battery can slide in the tray to correct the CG after the first weigh-in. The slide is 37 mm long (the pack is fixed where the balance reads 24 to 30.35 mm). This checks that, at the aft end of that slide, the CG is still inside the hard aft limit.",
  formula="CG_aft = CG + m_pack x trim / m_basic", sym={"cg": "CG from CAD", "pack": "battery mass that slides (its power plug stays taped to the wing)", "trim": "pack slide aft of the CAD position", "basic": "CAD mass", "trim_fwd": "pack slide forward of the CAD position"},
  steps=[("shift", "pack*trim/(basic*1000)", "mm", "CG shift per trim"), ("aft_mm", "cg + shift", "mm", "CG with the pack at the aft end")],
  limit_why="30.75 mm is the hard aft CG limit: beyond it the static margin falls to the minimum (5 % of the chord at the lowest NP estimate).", real="Move the real pack in the tray slots (T-A-CG-BREADBOARD) and measure the CG at each end.")
C("CL-A-CG-TRIM-FWD", "cg", "The same slide at the forward end must keep the CG at least 19 mm aft of the leading edge.",
  formula="CG_fwd = CG - m_pack x trim_fwd / m_basic", sym={"cg": "CG from CAD", "pack": "battery mass that slides (its power plug stays taped to the wing)", "trim": "pack slide aft (not used in this step)", "trim_fwd": "pack slide forward of the CAD position", "basic": "CAD mass"},
  steps=[("fwd", "pack*trim_fwd/(basic*1000)", "mm", "CG shift forward"), ("fwd_mm", "cg - fwd", "mm", "CG with the pack at the forward end")],
  limit_why="19 mm is the forward end of the design band.", real="Same as the aft end (T-A-CG-BREADBOARD).")
C("CL-A-CG-FLY", "cg", "With the battery where it is flown, the aircraft must balance at least 24.0 mm aft of the leading edge. Further forward, the elevons run out of travel in the transition.",
  formula="CG_fly = CG + m_pack x fly / m_basic", sym={"cg": "CG from CAD, battery at the forward stop", "pack": "battery mass that slides (its power plug stays taped to the wing)", "fly": "battery position aft of the forward stop", "basic": "CAD mass", "trim": "full slide (not used in this step)", "trim_fwd": "forward slide (not used in this step)"},
  steps=[("shift", "pack*fly/(basic*1000)", "mm", "CG shift from the battery position"), ("fly_mm", "cg + shift", "mm", "flying CG")],
  limit_why="24.0 mm is the most forward CG at which every simulated flight limit was met (D-293).", real="Balance the finished aircraft on a knife edge (T-A-CG-BREADBOARD) and move the battery until it reads 24 to 30.35 mm.")
C("CL-A-SM", "cg", "Static margin is the aircraft's built-in pitch stability, here with the battery where it is flown. Below 5 % of the chord it gets twitchy and the autopilot has less margin.",
  formula="SM = (NP - CG_fly) / chord x 100", sym={"np": "neutral point: how far aft of the leading edge the aircraft is neutrally stable (assumed)", "cg": "flying CG", "c": "wing chord"},
  steps=[("sm_pct", "(np - cg)/c*100", "% chord", "static margin")], limit_why="At least 5 % chord is the requirement A-P4.",
  real="Measure NP and CG on the built aircraft (T-A-CG-BREADBOARD); the neutral point input is an assumption until then.")
for cid, why, out, form, steps in [
    ("CL-A-CG-ADDED-LO", "The real aircraft will weigh more than the CAD model (glue, wire, paint). This is the furthest forward the centre of that extra mass may sit, with the battery already at its aft stop, before the aircraft balances ahead of 24.0 mm.",
     "lo_mm", "x = (24.0 mm x m_pred - m_basic x CG_aft) / (m_pred - m_basic)", [("lo_mm", "(lo*m - basic*cg_aft)/(m - basic)", "mm", "forward edge")]),
    ("CL-A-CG-ADDED-HI", "The furthest aft the centre of the extra mass may sit if the battery is slid all the way forward to correct for it. Extra mass further aft than this cannot be corrected with the battery.",
     "hi_moved_mm", "x = (30.75 mm x m_pred - m_basic x CG_fwd) / (m_pred - m_basic)", [("hi_moved_mm", "(hi*m - basic*cg_fwd)/(m - basic)", "mm", "aft edge, battery forward")])]:
    C(cid, "cg", why, formula=form, sym={"basic": "CAD mass", "m": "predicted mass", "cg_fly": "flying CG (not used in this step)", "cg_aft": "CG with the battery at the aft stop", "cg_fwd": "CG with the battery at the forward stop", "lo": "forward flying limit", "hi": "hard aft limit"},
      steps=steps, limit_why="No limit: information. The balance check after each build stage is the test.", real="Weigh and balance after every build stage that adds mass (T-A-CG-BREADBOARD).")
C("CL-A-CG-LATERAL", "cg", "The CG must not be more than 5 mm off the centreline sideways, or the aircraft rolls to one side in hover.",
  via="the CAD mass file (cg_y)", formula="cg_y = sum(m_i x y_i) / sum(m_i)", sym={"v": "sideways CG offset"}, limit_why="5 mm is requirement A-P4.",
  real="Hang the built aircraft from its centre and check it hangs level (T-A-CG-BREADBOARD).")

# ---- hover thrust
for cid, key, what, lim_why in [
    ("CL-A-TW-FRESH-PRED", "fresh_cap", "With a full battery and at the predicted mass, can the four motors lift at least 2.0 times the aircraft's weight at the throttle cap?", "2.0 is the requirement A-P2 for a fresh pack."),
    ("CL-A-TW-SAG-PRED", "sag_cap", "With a nearly empty battery (voltage sagging), can the motors still lift at least 1.6 times the weight? This is the worst state for hover and landing.", "1.6 is the requirement A-P2 for the worst pack state.")]:
    sag = key == "sag_cap"
    C(cid, "hover", what, formula=TW_FORMULA, sym={**S_PROP, "T/W": "thrust-to-weight ratio"}, tab=PROP_TAB, method=TW_METHOD,
      steps=([("tw", "sag_cap_gf/(m*1000)", "-", "T/W = total sagged thrust (gf) / weight (gf)")] if sag else None),
      limit_why=lim_why, real=TW_REAL)
C("CL-A-WINDOW-PRED", "hover",
  "At the start of the transition from hover to cruise the aircraft needs a minimum entry thrust and has a maximum it can safely reach. The window between them must be at least 5 % wide on each side; this is the predicted-mass case.",
  formula="window = (0.80 x TW_sag - 1.33) / (0.80 x TW_sag + 1.33) x 100", sym={**S_PROP, "window": "half-width of the usable entry-thrust window"},
  tab=PROP_TAB, method=TW_METHOD, steps=[("w", "(hi_frac*sag_cap - lo)/(hi_frac*sag_cap + lo)*100", "%", "window")],
  limit_why="At least 5 % (requirement A-P3): below it the pilot or autopilot cannot reliably time the pitch-over.",
  real="C3 time-domain pitch-over run at the as-weighed mass (T-A-C3-PITCHOVER), and the thrust stand (T-A-BENCH-THRUST).")
C("CL-A-WINDOW-MASS", "hover", "The heaviest aircraft that flew the change to forward flight in the simulator with every limit met, over the whole throttle range and at the wind limit of the flight card. It shows how much extra mass the design can absorb.",
  formula="m_max = heaviest simulated aircraft that passes", sym={"m": "built mass"},
  limit_why="Must be at least the predicted mass; the gap is the spare mass.", real="Weigh the real aircraft (T-A-WEIGH) and compare with this number.")
C("CL-A-WINDOW-MASS-THRUST", "hover", "Information only: the heaviest the aircraft could be if total thrust were the only question. It was the flying limit until D-297. It is too kind: it leaves out the off-centre balance point, side wind and the extra work of one motor while the nose goes down.",
  formula="m_max = sagged thrust x 0.80 / (1.33 x (1 + w) / (1 - w))", sym={**S_PROP, "w": "required window half-width (percent)"}, tab=PROP_TAB, method=TW_METHOD,
  limit_why="No limit: information line.", real="Bench thrust test (M1).")
C("CL-A-WINDOW-MASS-STATIC", "hover", "Information only (D-277, D-297): the heaviest aircraft that flew within every limit if the spin-cap script is NOT running, so the fixed throttle cap 0.94 applies on every battery state. If the script is absent this number applies, not the one above.",
  formula="m_max = heaviest simulated aircraft that passes with the fixed cap", sym={"m": "built mass"},
  limit_why="No limit: information line; compare with the predicted mass.", real="Check at the pre-flight that the script text appears on the ground station; weigh the real aircraft.")
C("CL-A-MOTOR-I", "hover", "A single motor can be asked for the throttle cap while the other three hold hover. This checks that its winding current stays under the motor's 24.9 A line so it does not overheat.",
  formula="I = phase current of one motor at the throttle cap (prop_a.py one_motor), three motors at hover, 1.50 kg, worst battery voltage",
  sym={**S_PROP, "i_a": "winding current of the loaded motor"}, tab=PROP_TAB, method=TW_METHOD, limit_why="24.94 A comes from the maker's 450 W continuous rating at 16.8 V, less a margin (requirement A-P16, an estimate).",
  real="TP-1 (T-A-BENCH-MOTOR): one motor alone should draw about 15.7 A at 10,520 rpm on the sagged pack and 18.8 A at 11,577 rpm on the full pack (model), at most 24.9 A; stop if the motor base reaches 55 C.")
for cid, why, lim, steps in [
    ("CL-A-WIRE-BATT-HOVER", "All the battery current runs through one pair of 12-gauge wires. This checks the steady current in hover, on a nearly empty battery, stays under what that wire may carry all the time.", "37.5 A is a wire maker's table value for 12 AWG (60 degree rise, one wire in free air at 40 C). The bought wire's seller gives no rating, so this is an estimate.", None),
    ("CL-A-WIRE-BATT-PEAK", "The highest current in the same wires, with all four motors at the throttle cap. It lasts a moment, so it is information: the wire warms by about 19 degrees in 10 s and loses about 0.2 V.", "No limit: information.", [("rise_k", "(peak_a/(area*1e-6))**2*rho*t_s/(dens*cp)", "K", "temperature rise with no heat loss"), ("drop_v", "peak_a*rho*loop/(area*1e-6)", "V", "voltage drop"), ("peak_a", "peak_a", "A", "peak current (from the prop model)")])]:
    C(cid, "hover", why, formula="hover: I = hover power / loaded battery voltage;  peak: I = 4 x duty x motor current / 0.98", tab=PROP_TAB, method=TW_METHOD, steps=steps, limit_why=lim,
      sym={**S_PROP, "eff": "ESC efficiency", "cm": "control margin on hover power", "area": "copper area of the wire", "loop": "wire length, both conductors", "rho": "copper resistivity", "dens": "copper density", "cp": "copper heat capacity", "t_s": "stated peak time"},
      real="TP-2: compare the logged battery current with a watt meter at 10, 30 and 60 A and in the 72 A run.")
C("CL-A-ESC-I", "hover", "ESCs and connectors must handle more than the worst current, with a 25 % cushion. This finds the current they must be rated for.",
  formula="I_required = 1.25 x peak current of one motor with no throttle cap (full duty, three motors at hover, 1.50 kg, fresh pack)",
  sym={**S_PROP, "factor": "safety factor on current", "i_a": "current the ESC channel and connector must carry"}, tab=PROP_TAB, method=TW_METHOD,
  limit_why="35 A is the rating of the chosen ESC channel (requirement A-P16).", real="Read the rating on the ESC and connector data sheets and compare; confirm with the motor bench test (T-A-BENCH-MOTOR).")

# ---- structures (margin of safety)
def ms(cid, why, ms_, **kw):
    C(cid, "struct", why, ms=ms_, **kw)


MS_REAL = "Break a small test piece (coupon) on a test stand and use the measured strength instead of the estimated allowable; or load the built part with weights to the design load and check nothing yields."
ms("CL-A-MS-SPAR", "The carbon spar is the beam that carries the lift of the whole wing to the fuselage. This checks it does not break at the highest expected load (3.4 g).", (129.5, 350.0, "MPa", "root bending 11.4 N m ult x fitting (6.61 N m limit unrelieved at 1.9625 kg, span 0.95 m, 3.4 g; D-280 T-145E)"), real=MS_REAL + " For the spar a three-point bend test of an off-cut tube is the cheapest check.")
ms("CL-A-MS-BOND", "The fin node (carbon plates, bonds and straps) joins the fin rib to the wing centre. It is the weakest bonded joint in the landing load path (AM-071: the old printed rib saddle no longer exists).", (0.901, 1.0, "x capacity", "landing loads at pad zeta 0.05, x2.23; min RF 1.11 (N1-N6)"), real="Pull-test a glued sleeve on a spare tube (coupon) to find the real glue shear strength; the 2.0 MPa allowable is an estimate.")
ms("CL-A-MS-ARM", "If a propeller strikes the ground the motor arm takes a sideways bend. This checks the arm tube survives a 30 N strike at its root.", (291.06, 350.0, "MPa", "arm 10x8 (T-115), 9.8 N m root bending, 30 N strike at the blade (lever 0.326 m)"), real=MS_REAL + " Drop-test an arm at its root-to-motor lever; the 30 N strike force is an estimate.")
ms("CL-A-MS-CUP-HEADPULL", "Each motor is held on a printed cup by four M3 screws with lock nuts. In a 30 N sideways prop strike the nuts press into the plastic; this checks they do not pull through.", (1.294, 20.0, "MPa", "30 N strike, 22 N per screw on about 17 mm2 under the nut"), real="Pull a screw and nut through a printed PETG coupon with a spring scale; the 20 MPa bearing allowable is an estimate.")
ms("CL-A-MS-CUP-STRIKE", "The printed cup bends in a 30 N sideways prop strike. This checks it neither splits between print layers nor breaks along them; the number shown is the weaker of the two, between the layers.", (7.125, 9.5, "MPa", "30 N strike, stress across the print layers (EST, scaled from the finite-element run); along the layers 13.3 of 20 MPa"), real="Load a printed cup sideways (TP-7).")
ms("CL-A-MS-CUP-HOLE", "If a prop blade jams, the motor torque loads the screw holes in the cup. This checks the plastic around the holes is not crushed.", (2.4, 20.0, "MPa", "2.4 N m blade-stop torque on four M3 screws, 35 N per screw"), real="Torque test a printed cup coupon.")
ms("CL-A-MS-CUP-BOND", "The cup is glued to the arm tube. This checks that glue under a strike torque plus motor torque.", (0.94, 2.0, "MPa", "10 mm tube (T-115), 1.41 N m strike torsion + 2.4 N m torque couple over 25 mm"), real="Pull and twist a bonded cup coupon.")
ms("CL-A-MS-ARM-BLADE", "A worse version of the prop-strike case: the force acts at the blade, 80 mm further out, so the arm root bends more.", (291.06, 350.0, "MPa", "arm 10x8 (T-115), strike force 30 N x 0.326 m = 9.8 N m"), real=MS_REAL)
ms("CL-A-MS-FATIGUE-HUBWALL", "Every spin-up pushes the arm sockets in the aluminium hub. This checks the wall survives 2000 spin-ups. The allowable is one for printed plastic, which is on the safe side for aluminium.", (6.11, 10.0, "MPa", "0 to cap thrust cycles, 2000 cycles, 115 N couple on a 6 mm patch"), real="Inspect the hub sockets for cracks after the tethered hovers.")
ms("CL-A-MS-FATIGUE-ARM", "The propeller shakes the arm once per turn, millions of times. This checks the carbon tube survives those cycles.", (14.18, 140.0, "MPa", "arm 10x8 (T-115), bending amplitude 0.82 N m at 4.1e6 cycles"), real="Fatigue allowable 140 MPa is 0.40 x 350 MPa (estimated); a tap test and IMU vibration log in the first tethered hover (T-A-TETHER-VIBE) show the real shake.")
ms("CL-A-MS-RIB", "The fin rib carries the fin and foot loads into the wing centre. In a hard landing it bends and twists; this checks it.", (0.9728, 1.0, "x capacity", "25x23 rib, landing loads at every pad zeta, x2.23; min RF 1.010 EST (R1, R2 rows, T-337 landing runs, 1.9810 kg)"), real=MS_REAL)
ms("CL-A-MS-FIN", "The aircraft stands on its fin tubes. This checks the fin tube against bending when landing or standing on one foot.", (120.5, 350.0, "MPa", "foot load 60 N x 0.1937 m = 11.6 N m (scaled from iteration 2, EST; D-280 T-145E)"), real="Stand a built fin on a scale and press on it with the landing weight.")
ms("CL-A-MS-PACK-CRASH", "In a hard landing at 12 g the battery (273 g) is the heaviest loose item. This checks the bridge tube and tray hold it so it cannot fly into the electronics.", (56.0, 350.0, "MPa", "16x14 bridge under pack + hub + tray at 12 g, 5.4 N m"), real="Drop test the built bridge and pack from a height giving 12 g on a foam pad.")


def tau(cid, why, **kw):
    C(cid, "struct", why, formula="tau = k x M x (OD / 2) / J,  J = pi / 32 x (OD^4 - ID^4)",
      sym={"od": "outer diameter of the bridge tube", "idd": "inner diameter", "m": "roll moment the tube must carry", "k": "factor on the load (1.725 carbon design factor, or 1.0 for a damage case)", "tau": "shear stress in the tube wall"},
      steps=[("j", "3.141592653589793/32*(od**4 - idd**4)", "mm^4", "J, torsion constant of the tube"), ("tau_mpa", "k*m*1000*(od/2)/j", "MPa", "shear stress in the tube")], **kw)


tau("CL-A-BRIDGE-TORSION-F2", "If one motor goes to full power (an ESC cap failure) the hub tries to roll about the bridge tube. This checks the 16 x 14 carbon bridge tube does not fail in twist with the carbon design factor.",
    limit_why="30 MPa is the estimated carbon shear allowable (no coupon test yet).", via_note="Roll moment 2.94 N m is from the X2216 load set with the corrected motor cant (T-346 s3).", real="Twist a spare 16 x 14 tube on a lever arm with a known weight; the 30 MPa allowable is an estimate.")
tau("CL-A-BRIDGE-TORSION-S2", "The same tube in a worse load: a 30 N prop strike in the disc plane. This is a damage case, so the factor is 1.0.",
    limit_why="30 MPa estimated carbon shear allowable.", via_note="Roll moment 7.93 N m is from the hub FEA load set.", real="Same twist test.")
C("CL-A-LANDING-STROKE", "struct", "On landing, the fin-tip feet crush and absorb the touchdown. This checks that the crush stays within the usable stroke: since D-277 the foot pad is 33 mm and 22 mm of it is usable (the 2/3 crush convention of D-243, which TP-3 must confirm on the 33 mm pad; it was 30 mm and 20 mm). The value is the worst accepted foam corner at 1.9810 kg with 0.70 m/s of side drift and the CG at the forward flying limit. The foam is unmeasured (TP-3).", via="docs/audits/2026-12-24-T337-landing.md, 33 mm pad, T351_trim/land_cg240_v0.70.txt", formula="stroke = kinetic energy at touchdown / crush force of the foot",
  sym={"v": "crush stroke of the foot"}, limit_why="22 mm of the 33 mm foot pad is usable (A-P13).", real="Drop the built aircraft from the height that gives 1.2 m/s onto a hard floor and measure the foot crush.")
C("CL-A-TIPOVER", "struct", "Standing on its fin tips, the aircraft must not tip over if the ground slopes or a gust leans it. This is the tilt at which it starts to tip about the outer pad edge toward the CG, with the battery at its forward stop, the worst place for it. As flown it is 31.18 deg.", via="mechanism/out/T351_trim/tip_2704.txt (landing_a.static formula)", formula="tip-over angle = arctan( (pad edge height - CG height) / (ground plane x - CG x) )",
  sym={"v": "static tip-over angle"}, limit_why="At least 30 degrees (requirement A-P9).", real="Tilt the built aircraft on a board until it tips, read the board angle on a phone.")
for cid, why in [
    ("CL-A-FOAM-FIN-SLOT", "The fin is plugged into a slot in the foam wing. This checks the foam bearing under the fin's side load."),
    ("CL-A-FOAM-TRAY", "In a crash the battery tray presses on the foam slot floor. This worst case assumes only a quarter of the floor carries it."),
    ("CL-A-FOAM-SERVO", "If a servo is driven against its stop it pulls on its foam pocket. This checks the foam shear with epoxy on all four walls."),
    ("CL-A-FOAM-CAP-PEEL", "A stop reaction can pull a lens cap off the wing. This checks the foam under it in tension, with the load spread over the whole bond. If one stop boss carries it alone the foam would tear, so a pull coupon decides (TP-18b).")]:
    E[cid] = dict(g="struct", why=why, ms={"CL-A-FOAM-FIN-SLOT": (57.0, 103.0, "kPa", "2 x 20 N side load on 65 x 23 mm"),
                  "CL-A-FOAM-TRAY": (76.0, 103.0, "kPa", "12 g crash, quarter of the slot floor"), "CL-A-FOAM-SERVO": (57.0, 86.0, "kPa", "servo stall 0.440 N m, 4 walls"),
                  "CL-A-FOAM-CAP-PEEL": (94.0, 129.0, "kPa", "2 x 22.7 N stop force x 1.4375 on 698 mm2")}[cid],
                  real="Cut a small block of the real foam (FOAMULAR 150) and load it in compression, shear and tension with weights or on a test stand; the shear and tension allowables are estimates.")

# ---- T-123c (audit m6, 2026-12-04): plain-English cards for the claims that had none (presentation only)
_HORN_VIA = "elevon horn load-path check (D-271, T-114), values from the claims file; superseded by the coupon and bench test claims"
for cid, g, why, formula, lim, real in [
    ("CL-A-PROP-RPM", "hover", "With one motor at the throttle cap on a fresh battery, the propeller must turn slower than the maker's rpm limit, or it could fly apart.", "rpm = from the motor and propeller table at duty 0.94", "At most 11,667 rpm (the APC rating of 105,000 divided by the 9 inch diameter).", "TP-1: record the sound of the spinning motor on a phone and read the rpm from its frequency."),
    ("CL-A-HORN-RIB-FOAM-HOLD", "struct", "The elevon is moved by a horn bonded in a rib. This checks the foam beside the rib is not sheared when the elevon is held at the highest flight load.", "shear stress = load x factor / bonded foam area", "At most the foam shear allowable, 85.8 kPa (an estimate).", "Horn-rib coupon test (TP-15 to TP-18): load a bonded horn and look for cracks."),
    ("CL-A-HORN-RIB-FOAM-STALL", "struct", "Same foam, now loaded by a stalled elevon servo pushing against its stop.", "shear stress = servo stall force x factor / bonded foam area", "At most 85.8 kPa (an estimate).", "Bench stall test on the built aircraft (BUILD D5b), TP-18."),
    ("CL-A-ELEVON-TORSION-FOAM", "struct", "The elevon twists when the servo pushes the horn. This checks the foam inside the closed glass skin carries its share of that twist.", "shear stress = torque share / foam shear area", "At most 85.8 kPa (an estimate).", "Elevon torsion coupon (TP-17): twist a built elevon section and look for debonds."),
    ("CL-A-HORN-BLADE-HOLD", "struct", "The printed horn is a small beam. This checks it does not bend past the plastic strength at the highest flight load.", "bending stress = moment / section modulus", "At most 20 MPa (an estimate for printed plastic).", "Print a spare horn and load it with a spring scale to failure."),
    ("CL-A-HORN-BLADE-STALL", "struct", "The same printed horn when the servo is stalled against its stop.", "bending stress = moment / section modulus", "At most 20 MPa (an estimate).", "Bench stall test (BUILD D5b)."),
    ("CL-A-HORN-BEARING-HOLD", "struct", "The clevis pin presses on the thin carbon cheeks of the horn. This checks the pressure on the carbon stays below its crush strength at the highest flight load.", "bearing stress = force / (pin diameter x cheek thickness)", "At most 220 MPa (an estimate).", "Horn-rib coupon (TP-15, TP-16): load the pin hole and measure any elongation."),
    ("CL-A-HORN-BEARING-STALL", "struct", "The same pin pressure when the servo stalls against its stop.", "bearing stress = force / (pin diameter x cheek thickness)", "At most 220 MPa (an estimate).", "Horn stall step (TP-16) and bench stall test."),
    ("CL-A-ROD-LEG-STALL", "struct", "The steel pushrod has a small bend (Z-bend) at the horn. This checks the bent leg does not take a permanent set when the servo stalls.", "bending stress at the bend = 1.5 x stall force x offset / section modulus", "At most 1,580 MPa (music wire yield).", "Receipt test of a formed rod loaded along its axis, then look for permanent bend."),
    ("CL-A-ROD-COLUMN-STALL", "struct", "The pushrod is also a slender column in compression. This checks it does not buckle when the servo stalls.", "stress = axial load / area + bending from the off-axis entry", "At most 1,580 MPa.", "Same receipt test: a rod that bows or takes a set fails."),
    ("CL-A-HORN-SHEAROUT-STALL", "struct", "The pin hole in the horn could tear out toward the edge. This checks the strip of carbon beside the hole holds at the servo stall force.", "shear stress = force / (2 x cheek thickness x ligament)", "At most 30 MPa (an estimate).", "Horn stall step on the coupon (TP-16): measure hole elongation with a pin gauge."),
    ("CL-A-KEEPER-BRIDGE-STALL", "struct", "A small printed bridge keeps the pushrod from lifting off the horn. This checks the bridge does not bend too far at the servo stall force.", "bending stress = moment / section modulus", "At most 20 MPa (an estimate; thin margin).", "Bench stall test; retorque and inspect the keeper screw before every flight."),
    ("CL-A-SERVO-SPEED", "flight", "The elevon servo must move fast enough to follow a fast roll motion under load. The value is loaded servo speed divided by the speed the roll needs.", "ratio = loaded servo rate / required rate (152 deg/s)", "At least 1.0.", "Bench ramp of the built servo rail (BUILD D5b): time a full travel under load."),
    ("CL-A-HORN-RIB-COUPON", "struct", "A test, not a calculation: a short elevon piece with the horn bonded in is loaded to 36.8 N for 30 s. Not run yet, so no value.", "value = load held / 36.8 N", "At least 1.0 with no crack or slip.", "TP-16: pull the coupon with a spring scale or hanging weights."),
    ("CL-A-HORN-STALL-STEP", "struct", "A test: the same coupon loaded to the servo stall force (56.9 N) for 5 s, then the pin hole is measured. Not run yet.", "value = hole elongation in mm", "At most 0.1 mm.", "TP-16: a 1.17 mm pin must not enter the 1.07 mm hole."),
    ("CL-A-ELEVON-TORSION-COUPON", "struct", "A test: an elevon section is twisted to 0.166 N m for 30 s, then 0.521 N m for 5 s. Not run yet.", "value = torque held / 0.166 N m", "At least 1.0 with no debond or crack.", "TP-17: twist the section through the horn hole with a known weight on a lever."),
    ("CL-A-HORN-STALL-BENCH", "struct", "A test on the built aircraft: stall each elevon servo for 5 s against a fixture that holds the horn, never against the balance tab, and measure the hole. Not run yet.", "value = hole elongation in mm", "At most 0.1 mm.", "TP-18 at BUILD D5b."),
    ("CL-A-LINKAGE-FREEPLAY", "aeroelastic", "Slack in the elevon linkage can let the elevon flutter. This adds up the clearances in the pin holes and the Z-bend.", "free play = sum of clearances / horn lever, in degrees", "At most 1.0 degree (the flutter guide in SERVO.md).", "Measure the trailing edge free play of the built elevon with the servo powered at neutral (dial gauge)."),
]:
    if cid not in E:
        C(cid, g, why, via=_HORN_VIA if cid.startswith(("CL-A-HORN", "CL-A-ELEVON", "CL-A-ROD", "CL-A-KEEPER")) else "the claims file and the cited analysis", formula=formula, sym={"v": "the value stated in the claim"}, limit_why=lim, real=real)

# ---- cost
COSTSYM = {"rows": "BOM lines: id, group, vendor, quantity, unit price (USD), unverified flag", "tax": "sales tax on goods", "faa": "FAA registration fee", "ship": "shipping per vendor", "bump": "price uplift for unverified lines (30 %)",
           "tubes": "BOM ids counted in the crash reserve", "budget": "the budget cap"}
COSTSTEP = [("goods", "sum(r[3]*r[4] for r in rows)", "USD", "goods = sum of quantity x unit price over every BOM line"), ("goods_tax", "goods*(1+tax)", "USD", "goods with tax")]
C("CL-A-COST-TOTAL", "cost", "Adds up everything we must buy (parts, tax, shipping, FAA registration and a reserve for crash damage) and checks it is under the $2,000 hard budget. The stricter design-gate line G7 (still $100 left if every unverified price rises 30 %, total under $1,800) is NOT met: see the next card.",
  formula="total = goods x (1 + tax) + shipping + FAA + crash reserve", sym=COSTSYM, tab={"rows": (["BOM id", "group", "vendor", "qty", "unit price (USD)", "unverified?"], None)},
  steps=COSTSTEP + [("total", "goods_tax + shipping_usd + faa + reserve_usd", "USD", "total")], limit_why="$2,000 is the user's hard budget (CLAUDE.md). The G7 gate in bom_a.py (total <= $1,800 and +30 % margin >= $100) is a stricter team line that currently FAILS; it is reported, not this claim's limit.",
  real="Compare each BOM line with the live vendor page on the day of ordering (BOM-A.csv has the date checked). Add the real shipping at checkout.")
C("CL-A-COST-MARGIN30", "cost", "If every unverified price turns out 30 % higher, how much of the $2,000 is still left? At least $100 must remain.",
  formula="margin = budget - total with +30 % on unverified lines", sym=COSTSYM, tab={"rows": (["BOM id", "group", "vendor", "qty", "unit price (USD)", "unverified?"], None)},
  steps=[("margin_30", "budget - total_30_usd", "USD", "margin")], limit_why="At least $100 left under $2,000 (gate G7).",
  real="Re-check each line flagged unverified before ordering; the margin shrinks $1 per $1 of price rise (plus tax).")
C("CL-A-COST-BUDGET", "cost", "The total with every unverified line 30 % higher must still be under the $2,000 hard budget.",
  formula="total_30 = goods with unverified lines x 1.30, then tax, shipping, FAA and reserve as above", sym=COSTSYM, tab={"rows": (["BOM id", "group", "vendor", "qty", "unit price (USD)", "unverified?"], None)},
  steps=[("unv", "sum(r[3]*r[4] for r in rows if r[5])", "USD", "goods on the unverified lines"), ("extra", "unv*bump*(1+tax)", "USD", "uplift of those lines at +30 %, with tax (the crash reserve also rises a little)"), ("t30", "total_30_usd", "USD", "total with the uplift (the BOM calculation's own output)")], limit_why="$2,000 is the user's hard total (CLAUDE.md).",
  real="Run python -I redesign/qp/A/bom_a.py (reads BOM-A.csv) and compare the totals.")

# ---- mission
C("CL-A-CRUISE-NEED", "mission", "How long must the aircraft cruise to fly the required racetrack laps, including a go-around and run-in? This is the time the battery must support.",
  formula="R = V^2 / (g x tan(bank));  lap time = (2 x L + 2 x pi x R) / V;  need = settle + (laps + go-around + run-in) x lap time",
  sym={"v": "cruise speed", "g": "gravity", "bank": "bank angle in turns", "leg": "straight leg length", "settle": "time to settle in cruise", "laps": "required laps", "ga": "go-around laps", "runin": "run-in laps"},
  steps=[("radius", "v**2/(g*math.tan(math.radians(bank)))", "m", "turn radius"), ("lap_s", "(2*leg + 2*math.pi*radius)/v", "s", "time for one lap"), ("need", "settle + (laps + ga + runin)*lap_s", "s", "cruise time needed")],
  limit_why="At most 210 s (3.5 min, requirement A-D2).", real="Fly the racetrack on a tethered or open-field test and time the cruise portion on the flight log.")
C("CL-A-CRUISE-RADIUS", "mission", "The turn radius at cruise speed and the bank limit of 25 degrees. It sets the size of the racetrack and so the fence distance.", formula="R = V^2 / (g x tan(bank))",
  sym={"v": "cruise speed", "g": "gravity", "bank": "bank angle in turns"}, steps=[("radius", "v**2/(g*math.tan(math.radians(bank)))", "m", "turn radius")], real="Log GPS during a coordinated turn.")
C("CL-A-HOVER-BUDGET", "mission", "How many seconds of hovering we take out of the battery before counting any cruise: climb, hold, descent, landing and one go-around.",
  formula="t = H / v_climb + hold + (H_laps + gain - H_final) / v_down + H_final / v_final + detection + go-around",
  sym={"start_alt_m": "height at which the transition starts", "lap_alt_m": "height of the laps", "climb_ms": "climb speed", "hold_s": "longest hold before the transition", "back_gain_m": "height gained while pitching back to hover (simulation)", "desc_ms": "descent speed",
       "final_alt_m": "height at which the slow final descent starts", "final_ms": "final descent speed", "detect_s": "time to detect the landing", "goaround_s": "one hover go-around"},
  steps=[("up", "start_alt_m/climb_ms", "s", "climb"), ("down", "(lap_alt_m + back_gain_m - final_alt_m)/desc_ms", "s", "descent"), ("last", "final_alt_m/final_ms", "s", "final descent"), ("t", "up + hold_s + down + last + detect_s + goaround_s", "s", "hover time")],
  real="Read the times of each phase from the log of the first full-mission flight (TP-19).")
_CSYM = {"items": "drag build-up: part, frontal area (m2), drag coefficient low / middle / high", "e": "span efficiency of the wing", "a0": "zero-lift angle of the wing section", "fwd": "vendor propeller table at forward speed (rpm, then advance ratio, thrust and power coefficient)",
         "avi": "power of the electronics", "dia": "propeller diameter", "eff": "speed-controller efficiency", "kv": "motor speed constant", "rm": "motor and lead resistance", "i0": "no-load current", "der": "thrust factor against the vendor table",
         "cant": "motor tilt", "g": "gravity", "rho": "air density", "s": "wing area", "b": "wing span", "v": "cruise speed", "m": "predicted mass", "apc_table": "vendor propeller table standing still (rpm, thrust, shaft power)", "dl": "thrust left after the propeller wash hits the wing",
         "cm": "control margin on the hover power", "hover_s": "hover time (hover budget claim)", "bank": "bank angle in turns", "leg": "straight leg length", "r_turn": "turn radius", "pack_ah": "pack capacity", "pack_v": "pack nominal voltage", "floor_frac": "usable fraction of capacity of a worn pack",
         "reserve_frac": "fraction left for use after the 20 % reserve", "trans_wh_ref": "energy of both transitions at the reference mass", "climb_wh_ref": "climb energy at the reference mass", "ref_mass_kg": "reference mass for those two", "trans_exp": "how transition energy grows with mass",
         "hw": "hover power measured on another motor with the same propeller", "hm": "mass that power belongs to", "thr": "throttle ceiling (THR_MAX)", "vb": "voltage the ceiling is referred to"}
_CTAB = {"items": (["part", "frontal area (m2)", "Cd low", "Cd middle", "Cd high"], None)}
C("CL-A-DRAG-AREA", "mission", "How much air resistance do the bare tubes, motors, pack and wing make in cruise? We add it up part by part: frontal area times a drag coefficient.",
  formula="drag area = sum of (area x Cd middle)", sym=_CSYM, tab=_CTAB, steps=[("cda_m2", "sum(r[1]*r[3] for r in items)", "m2", "drag area, middle coefficients")],
  real="Fly level at 18.5 m/s and read throttle, volts and amps from the log. The power gives the drag.")
C("CL-A-CRUISE-AVAIL", "mission", "How long can the battery actually power cruise, after hover, transition and climb take their share? Must exceed the time the mission needs.",
  formula="t = (E_usable - E_hover - E_transition - E_climb) / P_cruise x 3600", sym=_CSYM, tab=_CTAB,
  steps=[("usable", "pack_ah*pack_v*floor_frac*reserve_frac", "Wh", "usable battery energy"), ("hover_wh", "hover_w*hover_s/3600", "Wh", "energy for hover (hover power from the propeller model)"), ("trans", "trans_wh_ref*(m/ref_mass_kg)**trans_exp", "Wh", "transition energy"), ("climb", "climb_wh_ref*(m/ref_mass_kg)", "Wh", "climb energy"), ("cruise_s", "(usable - hover_wh - trans - climb)/cruise_w*3600", "s", "cruise time available (cruise power from the drag build-up and the propeller table)")],
  limit_why="At least the time the mission needs (first claim of this group).", real="TP-1 measures the hover watts on one motor. The first full-mission flight measures the cruise watts.")
C("CL-A-CRUISE-AVAIL-HIGH", "mission", "The same check on a bad day: the highest drag estimate and an aircraft 3 % heavier than predicted.",
  formula="as the cruise time claim, with the high drag column and mass x 1.03", sym=_CSYM, tab=_CTAB, via="the calculation in claims_a1_flight.py (endurance_high)",
  limit_why="At least the time the mission needs.", real="Same tests as the cruise time claim.")
C("CL-A-LEVEL-SPEED", "mission", "If the airspeed sensor reads low, the autopilot adds throttle until it reaches its limit. How fast does the aircraft then go on the first level flight, if the drag is at our lowest estimate?",
  formula="speed at which the motor voltage for level flight equals THR_MAX x 16.8 V, less the voltage lost inside the pack; pack as it is when cruise starts", sym=_CSYM, tab=_CTAB, via="the calculation in claims_a1_flight.py (level_speed)",
  limit_why="At most the never-exceed speed, 0.9 times the design dive speed.", real="First cruise log: hold full cruise throttle in level flight and read the airspeed.")
C("CL-A-VH-MAX", "mission", "The highest level speed the structure allows.", formula="VD / 1.25", sym={"vd": "design dive speed", "k": "required ratio of dive speed to level speed"}, steps=[("v", "vd/k", "m/s", "highest level speed")], real="Keep the airspeed below this value on every flight.")
C("CL-A-LEVEL-SPEED-RULE", "mission", "The first level flight shows how much throttle the aircraft needs. The limit is then set 4 points above that reading. This is the highest speed that limit allows if the airspeed sensor reads low.",
  formula="the same speed calculation, each drag estimate with its own throttle limit", sym=_CSYM, tab=_CTAB, via="the calculation in claims_a1_flight.py (level_speed_rule)", limit_why="At most the never-exceed speed, 0.9 times the design dive speed.", real="Read the throttle at 18.5 m/s on the first level flight.")
C("CL-A-SPEED-HELD", "mission", "The speed the aircraft holds in cruise when the sensor is as wrong as the calibration line allows.", formula="V_held = V_asked + error", sym={"v": "cruise speed asked for", "err": "allowed error"}, steps=[("held", "v + err", "m/s", "speed held")],
  limit_why="19.2 m/s, the design dive speed divided by 1.25.", real="Fly circles and compare the airspeed with the GPS speed around the circle.")
C("CL-A-SPEED-SLOWEST", "mission", "The slowest true speed in cruise when the sensor is as wrong as the calibration line allows. The stall margin is judged at this speed.", formula="V_slowest = V_asked - error", sym={"v": "cruise speed asked for", "err": "allowed error"}, steps=[("held", "v - err", "m/s", "slowest true speed")],
  real="Fly circles and compare the airspeed with the GPS speed around the circle.")
C("CL-A-VNE", "mission", "The speed that is never exceeded, also in a fault.", formula="V_NE = 0.9 x VD", sym={"vd": "design dive speed", "k": "factor of 14 CFR 23.1505"}, steps=[("v", "k*vd", "m/s", "never-exceed speed")], real="Throttle back above it.")
C("CL-A-LEVEL-SPEED-HIGH-DRAG", "mission", "If the drag is as high as our worst estimate, can the aircraft still hold its cruise speed late in the flight, with the throttle limit the flight card then gives?",
  formula="the same, with the high drag column, a pack with 20 % left and hot motors", sym=_CSYM, tab=_CTAB, via="the calculation in claims_a1_flight.py (level_speed_rule)",
  limit_why="At least the 18.5 m/s cruise speed.", real="First cruise log: the throttle at 18.5 m/s must stay below THR_MAX.")
C("CL-A-FENCE", "mission", "The aircraft drifts and turns wide, and after a battery warning it keeps travelling for a while before it lands. This takes the farthest point of all simulated flights inside the flight card, up to the moment a fault is answered, and checks that it stays inside the flying fence.",
  formula="bound = farthest simulated point", sym={"far": "farthest point from home over all flights"}, steps=[("bound_m", "far", "m", "worst-case distance from the field centre")],
  limit_why="The fence radius set in the autopilot (requirement A-P24).", real="First laps: read the farthest point of the GPS track.")
C("CL-A-CLEAR-CIRCLE", "mission", "The worst fault near the fence: battery and radio fail together while the aircraft flies outward. How far does it get before it turns round and lands? Every other fault in flight is in this number too.",
  formula="bound = farthest simulated point", sym={"far": "farthest point from home over those flights"}, steps=[("clear_m", "far", "m", "distance from home")], limit_why="350 m, the circle without people or buildings that the flight card asks for.", real="Not tested on purpose. The circle is checked on the map and on foot before the first flight.")
for cid, why, out in [("CL-A-TURN-MEDIAN", "In a turn the wing must carry more, so the stall speed goes up. How far above the stall does the aircraft fly in its turns, as the middle value of the worst flight?", "median"),
                      ("CL-A-TURN-LOWEST", "The same at the worst moment of any flight, in gusts at the wind limit. Below 1.13 the largest upward gust we expect could stall the wing.", "lowest")]:
    C(cid, "mission", why, formula="ratio = V / (Vs / sqrt(cos(bank)))", sym={"k": "ratio from the simulated flights"}, steps=[("ratio", "k", "x stall", "stall margin")], limit_why="Set from the bank and from the largest upward gust at the wind limit (D-300).", real="Airspeed and bank from the log of the first laps, with the stall speed measured in TP-11.")

# ---- flight
C("CL-A-STALL-PRED", "flight", "The slowest speed at which the wing still lifts the aircraft, at the predicted take-off mass. The slowest true speed in cruise (18.0 m/s: 18.5 m/s on the display less 0.5 m/s of sensor error) must be at least 1.3 times this, or a small gust drops the wing. It passes by less than 0.1 m/s on the 0.75 estimate of the wing's peak lift: very thin.",
  formula="Vs = sqrt(2 x m x g / (rho x S x CLmax));  claim = 1.3 x Vs", sym={"m": "predicted mass", "g": "gravity", "rho": "air density 1.20", "s": "wing area", "cl": "wing's peak lift coefficient (an assumption)", "k": "safety ratio of cruise to stall"},
  steps=[("vs", "(2*m*g/(rho*s*cl))**0.5", "m/s", "stall speed"), ("k_vs", "k*vs", "m/s", "1.3 x stall speed")], limit_why="At most the slowest true cruise speed, 18.0 m/s (requirement A-P6).",
  real="First-cruise test (T-A-FIRST-CRUISE, TP-11): measure the stall at the as-weighed mass; the pass line is CLmax 0.747 or more at 1.981 kg (0.762 at 2.02 kg).")
yawsym = {"cant_term_ref_nm": "yaw authority from cant at the reference cant angle", "arm_factor": "factor for the longer arm design", "cant_deg": "actual cant", "cant_ref_deg": "reference cant", "q_model_nmm": "rotor reaction torque from the model", "q_gain": "arm-factor scaling on Q"}
for cid, why, lw in [("CL-A-YAW-MODEL", "In hover the aircraft steers in yaw by slightly speeding two motors and slowing two. This checks it can make at least 0.35 N m of twist.", "0.35 N m is the pass level (requirement A-P7)."),
                     ("CL-A-YAW-R2", "The same yaw authority against the lower R2 floor: below 0.30 N m the design must be changed.", "0.30 N m is the R2 fail level.")]:
    C(cid, "flight", why, formula="authority = cant_term x arm_factor x sin(cant) / sin(cant_ref) + q_gain x Q", sym=yawsym,
      steps=[("n_m", "cant_term_ref_nm*arm_factor*math.sin(math.radians(cant_deg))/math.sin(math.radians(cant_ref_deg)) + q_gain*q_model_nmm/1000", "N m", "yaw authority")], limit_why=lw,
      real="Hanging yaw test (TP-21, T-A-BENCH-YAW): the built aircraft on a pivot, apply +-0.10 throttle and measure the twisting force on a scale.")
C("CL-A-CANT-YAW-SUM", "flight", "The four motors lean 17 degrees sideways. The leans must cancel, or the aircraft spins in hover. Each motor must also lean so that it helps the twist its own propeller makes; if all four leaned the other way, heading control would be lost. This shows the larger of the two errors.",
  via="the CAD model: motor directions in cad/amodel/common.py and propeller spin in cad/amodel/propulsion.py, read at every run", formula="larger of: |sum of the four yaw moments per newton|, and the total of the leans that work against their own propeller", sym={"x": "the two errors, per newton of thrust"}, steps=[("err_m", "max(x)", "m", "larger error")],
  limit_why="About zero (0.002 m per N). With all four leaning the same way, or all four reversed, it would be 0.323 and fail.", real="Props off: seen from above in hover, the motor tops at upper right and lower left lean counter-clockwise, the other two clockwise. Then the hanging yaw test TP-21.")
C("CL-A-YAW-Q", "flight", "The reaction torque of a spinning propeller is half of the yaw authority. This checks the modelled torque value on its own.", via="D184.md model of the rotor reaction", formula="Q = motor shaft torque at +-0.10 throttle",
  sym={"v": "rotor reaction torque"}, limit_why="At least 55 N mm (bench analysis).", real="Measure shaft torque on the thrust stand with a torque cell.")
C("CL-A-WIND-LEAN", "flight", "In a 5 m/s wind the aircraft leans into it in hover. If it leans more than 40 degrees, the thrust that holds it up falls short.", via="simulator run FN7_belly5 (1.9810 kg)", formula="lean angle = angle the aircraft tilts to hold position in wind",
  sym={"v": "maximum belly-on hover lean"}, limit_why="At most 40 degrees (45 degrees is the autopilot's own limit, with margin).", real="Tethered hover in light wind (T-A-WIND-HEADING): log the pitch angle.")
C("CL-A-WINDOW-WIND", "flight", "At the start of the transition the pilot sets a fixed throttle. Too little and the aircraft sinks or lets go of hover too slowly; too much and a gust pushes a motor against its limit. The simulator was flown at many settings in the strongest wind the flight card allows (2 m/s read at 2 m, stronger higher up); this is the half-width of the range in which every flight limit was met.",
  via="simulated transitions, docs/audits/2026-12-24-T354-phase-limits.md", formula="window = (hi - lo) / (hi + lo) x 100", sym={"lo": "lowest entry thrust that passes, in weights", "hi": "highest entry thrust that passes, in weights"},
  steps=[("pct", "(hi - lo)/(hi + lo)*100", "%", "half-width of the window")], limit_why="At least 5 % to each side, and at least twice the error of the script that sets the thrust (2.3 %, EST).", real="First transitions flown by the script in still air, then up to the wind limit of the card; read the climb speed after one second and the motor logs.")
C("CL-A-TIP-LEAN-MAX", "struct", "How far the aircraft may lean on its feet after a landing: the angle at which it tips over, divided by 1.5.", via="CL-A-TIPOVER", formula="allowed lean = tip-over angle / 1.5", sym={"a": "static tip-over angle", "k": "safety factor"},
  steps=[("deg", "a/k", "deg", "allowed lean")], limit_why="Information.", real="Tilt test (TP-3).")
C("CL-A-LAND-UPRIGHT", "struct", "After an automatic landing in wind the autopilot used to lean the standing aircraft over until it fell. A small script now turns the wing edge into the wind and, on the ground, allows only a very small lean, so the autopilot stops pushing and switches the motors off itself. This is the largest lean seen after the feet touch.", via="every automatic landing of the final simulator round (1.9810 kg)", formula="largest lean from contact to the end of the log",
  sym={"v": "largest lean after contact"}, limit_why="The static tip-over angle divided by 1.5 (requirement A-P9).", real="Tethered automatic landings, calm first, then 2 to 3 m/s (test plan 2.0b).")
C("CL-A-WIND-OUTPUT", "flight", "In turbulence, motors briefly go near full output. This checks no motor stays above 85 % for more than half a second in any part of the flight: hover, both mode changes, cruise and the return after a failsafe.", via="every run of the final simulator round (1.9810 kg)", formula="longest time a motor is at or above 0.85 output",
  sym={"v": "longest time at or above 0.85"}, limit_why="At most 0.5 s.", real="Log motor outputs during a tethered hover in gusty wind (T-A-WIND-HEADING).")
C("CL-A-WIND-CAP", "flight", "No motor may run at its highest allowed output in any part of a simulated flight, because there the autopilot cannot steer with it any more. The highest allowed output follows the pack voltage (0.93 on a full pack, 1.00 on a used one).", via="every simulated flight inside the flight card and the hover runs", formula="total time at the throttle cap",
  sym={"v": "time at the cap"}, limit_why="Zero seconds.", real="Same tethered hover log.")
for cid, why, via, sym in [("CL-A-ROLL-141", "Can the aircraft roll fast enough in cruise (at least about 45 degrees per second, the derived requirement of D-254) to steer through a gust? Value: the lowest of three simulator runs at 1.9810 kg and 18 m/s, roll-rate cap 45 deg/s in the autopilot.", "runs FN7_roll100, FN7_roll125, FN7_roll100_high", {"v": "peak roll rate"}),
                           ("CL-A-ROLL-GATE", "How long a 60 degree change of bank takes in cruise (the Category B requirement, 1.7 s). Value: the longest of three simulator runs, measured from the bank at the commanded reversal. Measured from command to command an earlier run took 1.81 s, which would miss 1.7 s.", "runs FN7_roll100, FN7_roll125, FN7_roll100_high", {"v": "time for the 60 degree bank change"})]:
    C(cid, "flight", why, via=via, formula="peak roll rate, or the time for a 60 degree bank change, from the roll command in the simulator", sym=sym, limit_why=("At least 44.8 degrees per second" if cid == "CL-A-ROLL-141" else "At most 1.7 s") + ": a 60 degree bank change in 1.7 s (MIL-F-8785C Class I Level 1 Category B, A-P11 as re-derived in D-254; the old 90 was never derived).", real="First cruise test (T-A-FIRST-CRUISE): full-aileron roll and read the gyro.")
C("CL-A-CNBETA", "flight", "Does the aircraft point into the wind like a weathervane when it slips sideways in cruise? Cn_beta is that turning-back tendency per radian of sideslip; the big wingtip fins give a lot of it, and the four propellers ahead of the centre of gravity take a little away. The other half of A-P15 does not pass: with no dihedral the bare airframe has a spiral mode that diverges (doubling in about 2.8 s, EST), so the aircraft is only flown in modes where the autopilot holds the bank angle (no MANUAL or ACRO on the mode switch, D-260).",
  via="sitl/latdir_a.py on the SITL aero model (D-260)", formula="Cn_beta = (dN/dv) V / (q S b), fins + wing from the model, minus a propeller estimate", sym={"v": "Cn_beta, per radian"},
  limit_why="At least 0.03 per radian (A-P15).", real="First cruise sorties: the yaw wobble after a roll doublet (TP-19) shows the Dutch-roll period and damping.")
C("CL-A-PITCH-USE", "flight", "In every flight phase the elevons use part of their travel to hold or change the pitch angle. This checks the use stays under 60 % of a 15 degree basis (9 degrees), leaving travel for roll and gusts. Runs scatter by about 0.03 and the neutral point is an estimate, so first-flight logs decide it (TP-11).",
  via="every flight of the final simulator round (1.9810 kg)", formula="use = elevon pitch deflection / 15 degree basis (read from the simulation summary)", sym={"v": "elevon pitch use on the 15 degree basis"},
  limit_why="At most 0.60 (SITL-FLIGHT.md line 25; D-245 supersedes the QP-4 board 20 degree basis).", real="Log elevon commands during the first transition.")
C("CL-A-SERVO-FACTOR", "flight", "The elevon servo must be strong enough to hold the elevon against the airflow at top speed with a safety factor of 1.5 on top. This is the 25 C case.",
  formula="factor = servo torque / (load factor x (hinge moment + preload + damper at slew))", sym={"stall_72_nm": "servo stall torque at 8 V", "hinge_vd_nm": "aerodynamic hinge moment at VD", "preload_nm": "hinge friction preload", "damper_slew_nm": "damper drag while moving", "load_factor": "safety factor on load", "damper_slew_cold_nm": "damper drag when cold", "arm_mm": "servo arm length", "horn_mm": "elevon horn length"},
  steps=[("factor_25c", "stall_72_nm/(load_factor*(hinge_vd_nm + preload_nm + damper_slew_nm))", "-", "torque factor")], limit_why="At least 1.5 (requirement A-P11).", real="Servo rail voltage test (T-A-SERVO-RAIL) and TP-22 (T-A-ELEVON-E1): measure the rail voltage and the damper torque.")
C("CL-A-SERVO-COLD", "flight", "The same servo check on a cold day (0 C), when the damper fluid is thicker and drags more, with the real horn-to-arm ratio.",
  formula="factor = servo torque / (load factor x (hinge + preload + cold damper)) x horn / arm", sym={"stall_72_nm": "servo stall torque", "hinge_vd_nm": "hinge moment at VD", "preload_nm": "preload", "damper_slew_cold_nm": "damper drag when cold", "load_factor": "safety factor", "arm_mm": "servo arm length", "horn_mm": "elevon horn length"},
  steps=[("f", "stall_72_nm/(load_factor*(hinge_vd_nm + preload_nm + damper_slew_cold_nm))*horn_mm/arm_mm", "-", "torque factor at 0 C")], limit_why="At least 1.5.", real="TP-22 with the elevon and damper after a night at about 0 C (T-A-ELEVON-E1): torque at the servo slew rate at most 0.0536 N m.")
C("CL-A-SERVO-RATIO", "flight", "A looser reading of the same requirement: servo stall torque compared with the hinge moment alone.", formula="ratio = servo torque / hinge moment", sym={"stall_72_nm": "servo stall torque", "hinge_vd_nm": "hinge moment at VD"},
  steps=[("r", "stall_72_nm/hinge_vd_nm", "-", "ratio")], limit_why="At least 1.5 (A-P11 wording).", real="As the previous two.")
# ---- elevon glass skin and horn strap (D-271, T-114)
LSYM = {"stress": "design stress in the part under the design load (load x factor of safety)", "allow": "allowable stress, an estimate (no sourced value)"}
C("CL-A-ELEVON-SKIN-HOLD", "struct", "Each elevon is wrapped in two layers of thin glass cloth, so it is a closed tube that carries the twist from the control horn. This checks the shear stress in that glass skin when the elevon holds the hinge moment at the dive speed, with a 2.156 safety factor on top.",
  formula="shear stress = factor x T / (2 x A x t)", sym={"T": "twist torque on the elevon (the outboard share of the hinge moment)", "A": "enclosed area of the elevon section", "t": "skin thickness (2 layers x 0.05 mm)", "f": "load factor 2.156"} | {"allow": LSYM["allow"]},
  limit_why="The glass-cloth shear strength of 25 MPa is an estimate: no source was found for this layup, so the horn coupon and the elevon torsion coupon decide it.",
  real="E1 horn-rib coupon and elevon torsion coupon on the glass-skinned elevon (T-A-HORN-RIB).")
C("CL-A-ELEVON-SKIN-STALL", "struct", "The same glass-skin shear check if the servo stalls against the stop: the whole stall torque goes into the outboard end of the elevon, with a 1.4375 factor.",
  formula="shear stress = factor x (F_stall x horn radius) / (2 x A x t)", sym={"F": "servo stall force on the rod, 56.9 N", "R": "horn hole height above the hinge, 9.155 mm", "A": "enclosed area of the elevon section", "t": "skin thickness (2 layers x 0.05 mm)", "f": "load factor 1.4375"},
  limit_why="Same estimated 25 MPa glass shear allowable as the hold case.", real="Coupon stall step (CL-A-HORN-STALL-STEP) and the bench stall test at BUILD D5b.")
C("CL-A-HORN-STRAP-STALL", "struct", "The horn rib is held in the elevon by glass straps over its top and bottom edges. This checks the bond shear in those straps when the servo stalls, including the twisting effect of the horn hole sitting above the rib.",
  formula="bond shear = factor x (F + F x h / L) / lap area", sym={"F": "servo stall force, 56.9 N", "h": "hole height above the rib mid-depth", "L": "rib length, 52.5 mm", "lap area": "2 laps x 8 mm x rib length x 2 edges", "f": "load factor 1.4375"},
  limit_why="The epoxy-to-glass lap shear allowable of 5 MPa is an estimate; the coupon stall step decides it.", real="Coupon stall step and bench stall test; look for a white line along the straps afterwards.")

# ---- aeroelastic
C("CL-A-FLUTTER-LINE", "aeroelastic", "The speed every flutter, divergence and reversal result must beat: 1.2 times the design dive speed.", formula="line = factor x VD", sym={"k": "safety factor 1.2", "vd": "design dive speed"},
  steps=[("v_ms", "k*vd", "m/s", "flutter line")], real="Flight envelope: never exceed VD (24 m/s); an airspeed alarm at VD.")
for cid, why, via, t in [
    ("CL-A-FLUTTER-ELEVON-NOM", "Elevon flutter is the shaking of the control surface on its hinge. At 25 C this is the lowest speed at which it begins, with the hinge damper fitted.", "T346_sims/flutter_t346b.log", "nominal 25 C"),
    ("CL-A-FLUTTER-ELEVON-HOT", "The same, hot (50 C), when the damper fluid is thinner.", "T346_sims/flutter_t346b.log", "hot 50 C"),
    ("CL-A-FLUTTER-ELEVON-COLD", "The same, cold (0 C).", "T346_sims/flutter_t346b.log", "cold 0 C")]:
    C(cid, "aeroelastic", why, via="the p-method flutter analysis in " + via + " (a table over wing stiffness corners kd / nominal / hi), lowest onset speed", formula="onset = lowest speed over the three corners", sym={"x": "onset speed in each corner (kd, nominal, hi)"},
      steps=[("v_ms", "min(x)", "m/s", "lowest onset")], limit_why="At least 1.2 x VD = 28.8 m/s.", real="TP-22 (T-A-ELEVON-E1): measure the damping of each elevon, warm and cold.")
C("CL-A-FLUTTER-HALF", "aeroelastic", "What if the damper leaks and is half empty? This shows how much the safety falls (no limit set).", via="the half-fill case of T-346 (s8), without the skin stiffness", formula="lowest onset speed with half the damper fluid", sym={"v": "onset speed"},
  real="Preflight fill check of the damper every flight; silicone seal strips.")
C("CL-A-FLUTTER-WING", "aeroelastic", "Wing bending-torsion flutter: the wing twisting and bending together at speed. The lowest case has the fin on the tip. The result counts on the calculated stiffness of the glass skin; without it the fins-off case would be 25.9 m/s, under the line.", via="Ritz + strip Theodorsen model with the CAD wing mass, double-check V4 of the 2026-12-22 audit (S1-3)", formula="lowest of the base and fins-off cases over the stiffness corners (100 means no flutter up to 100 m/s)",
  sym={"base": "base-case speeds per corner", "nofin": "fins-off speeds per corner"}, steps=[("v_ms", "min(min(base), min(nofin))", "m/s", "lowest speed")], limit_why="At least 28.8 m/s.", real="Wing twist test of the finished wing (TEST-PLAN-O4B.md): 0.36 deg or less at 1.96 N m.")
C("CL-A-DIVERGENCE", "aeroelastic", "Torsional divergence: above this speed the lift twists the wing more and more until it breaks.", via="the wing flutter script at span 0.95 m (T143_data/flutter_wing_t143.md)", formula="divergence speed from wing torsion stiffness and the aerodynamic centre offset",
  sym={"v": "divergence speed"}, limit_why="At least 28.8 m/s.", real="Wing twist test of the finished wing (TEST-PLAN-O4B.md): 0.36 deg or less at 1.96 N m.")
C("CL-A-REVERSAL", "aeroelastic", "Control reversal: above this speed the elevon flexes the wing the wrong way and works backwards.", via="the wing flutter script, 3-D lift basis (T143_data/flutter_wing_t143.md)", formula="reversal speed from wing torsion stiffness and elevon effectiveness",
  sym={"x": "speed per case"}, steps=[("v_ms", "min(x)", "m/s", "lowest reversal speed")], limit_why="At least 28.8 m/s.", real="First flight envelope expansion: step up speed with elevon pulses.")
C("CL-A-GUST-N", "aeroelastic", "A 4 m/s gust at the dive speed multiplies the load on the wing. This checks the multiplier stays under the 3.4 g limit.", via="structures_run.md s2 C1 load table", formula="n = 1 + (gust lift change) / weight", sym={"v": "gust load factor"},
  limit_why="At most 3.4 g.", real="Accelerometer log in the first fast passes.")

# ---- vibration
C("CL-A-VIB-LOW-LIMIT", "vib", "Structure modes below the rotor bands must be below this frequency, so they stay 20 % clear of the lowest spin frequency.", formula="limit = low 1P edge (rpm / 60) / 1.2", sym={"rpm": "lowest hover rpm", "sep": "required 20 % separation"},
  steps=[("f_hz", "rpm/60/sep", "Hz", "upper edge of the allowed low zone")], real="Tap test on the built cage (T-A-TAP).")
C("CL-A-VIB-HIGH-LIMIT", "vib", "Modes above the rotor bands must be above this frequency.", formula="limit = high 2P edge x 1.2", sym={"f": "highest cruise 2P frequency", "sep": "required 20 % separation"},
  steps=[("f_hz", "f*sep", "Hz", "lower edge of the allowed high zone")], real="Tap test (T-A-TAP).")
C("CL-A-VIB-LOW", "vib", "The highest strongly coupled mode below the rotor bands must be under the allowed low limit.", via="the finite-element run in structures_run.md s4 (three stiffness corners)", formula="highest mode over the corners",
  sym={"x": "mode frequency per corner"}, steps=[("f_hz", "max(x)", "Hz", "highest mode")], limit_why="At most the low limit (previous card).", real="Tap test: strike the built cage and read the frequency from a phone app (T-A-TAP).")
C("CL-A-VIB-HIGH", "vib", "The lowest strongly coupled mode above the rotor bands must be over the allowed high limit.", via="structures_run.md s4", formula="lowest mode over the corners", sym={"x": "mode frequency per corner"},
  steps=[("f_hz", "min(x)", "Hz", "lowest mode")], limit_why="At least the high limit.", real="Tap test (T-A-TAP).")
C("CL-A-VIB-IN-BAND", "vib", "No strongly coupled structure mode may sit inside the rotor bands (D-185 (a)). This counts the stiffness corners that have one.", via="structures_run.md s4 and T085_report.md s3.1", formula="count of corners with a strong mode in the band", sym={"v": "corners with a mode in the band"},
  limit_why="None allowed (D-185 (a)); not relaxed.", real="Tap test with pack and motors installed (T-A-TAP, TP-10b).")
C("CL-A-VIB-FC", "vib", "The flight computer must not feel more than 30 m/s2 of vibration or its sensors degrade.", via="forced-response sweep of the beam FE with the D-274 FC mount (silicone 30A pads, 32.5 Hz EST) over the bench-band rows and both pack positions (T-347, 432 cases; the bench tap test TP-10b 7b is the gate)", formula="worst acceleration over the sweep cases", sym={"x": "acceleration per case"},
  steps=[("a_ms2", "max(x)", "m/s^2", "worst vibration")], limit_why="At most 30 m/s2 (requirement A-P10 (d)).", real="Read IMU VIBE in the first tethered hover (T-A-TETHER-VIBE).")
C("CL-A-VIB-GM", "vib", "The control loop needs at least a factor of 2 of gain margin before the structure's flex modes could make it unstable.", via="fu_cage.py on the T-085 frame model with the torque of the leaning motors (T-347, T-369)", formula="smallest gain margin over axes and corners", sym={"x": "gain margin per axis and corner"},
  steps=[("gm", "min(x)", "-", "smallest gain margin")], limit_why="At least 2.", real="Increase the rate gain in tethered hover until oscillation starts and compare.")
C("CL-A-VIB-GM-SHIFT", "vib", "The same gain margin if the real flex modes are 20 % off the model, which is the expected tolerance.", via="fu_cage.py on the T-085 frame model with the torque of the leaning motors (T-347, T-369)", formula="smallest gain margin with modes shifted -20 % and +20 %", sym={"lo": "margins with modes -20 %", "hi": "margins with modes +20 %"},
  steps=[("gm", "min(min(lo), min(hi))", "-", "smallest gain margin")], limit_why="At least 2.", real="Tap test then repeat the margin calculation with measured frequencies.")

# ---- packaging
C("CL-A-SEDAN-FIT", "pack", "Does the packed aircraft go into the trunk of an ordinary sedan? We compare its three sizes with the trunk and the lid opening (less 5 %) of three mid-size cars and keep the tightest one.", formula="ratio = biggest of size / space over the three mid-size cars", sym={"box": "packed dimensions", "cars": "trunk width, floor length, height, opening width, opening height (inches)", "cut": "allowance on the lid opening", "n_mid": "how many cars of the list are mid-size"}, tab={"cars": (["car", "inside width", "floor length", "height", "opening width", "opening height"], None)}, via="the calculation in claims_a3_program.py (sedan_fit)", limit_why="1.0 means the aircraft just touches.", real="Try a cardboard box of the same size in the car you will use.")
C("CL-A-SEDAN-COUNT", "pack", "The same comparison for seven common sedans, compact ones included: how many of them take the aircraft?", formula="count of cars whose tightest ratio is 1.0 or less", sym={"box": "packed dimensions", "cars": "trunk width, floor length, height, opening width, opening height (inches)", "cut": "allowance on the lid opening", "n_mid": "not used in this step"}, via="the calculation in claims_a3_program.py (sedan_fit)", real="Try a cardboard box of the same size in the car you will use.")
C("CL-A-BOX-FIT", "pack", "The packed aircraft must fit in a car trunk. The test is the biggest ratio of packed size to the 1.2 x 0.5 x 0.4 m box limit.", formula="ratio = max over the three sorted dimensions of packed / limit", sym={"box": "packed dimensions", "lim": "box limit"},
  steps=[("ratio", "max(a/b for a, b in zip(sorted(box, reverse=True), sorted(lim, reverse=True)))", "-", "worst ratio")], limit_why="At most 1.0 (fits).", real="Measure the real trunk and the packed aircraft with props on (published trunk sizes: CL-A-SEDAN-FIT).")
for cid, why, via in [("CL-A-COLL-COUNT", "The CAD model must not have two parts overlapping. This counts overlaps deeper than the 0.05 mm tolerance across the control-surface poses.", "the collision check collide_a.py (Blender), stored reports"),
                      ("CL-A-COLL-DEPTH", "The deepest overlap of any two parts, at any pose. A designed contact (horn on its stop) is allowed to touch.", "collide_a.py stored reports"),
                      ("CL-A-WIRE-ENDS", "Every wire in the CAD must end seated in a part; an open end would be an unconnected wire in the real build.", "collide_a.py wire check"),
                      ("CL-A-WIRE-FOLDS", "No wire in the model may fold sharply (a kink the real wire could not make).", "collide_a.py kink check"),
                      ("CL-A-ASSY-STEPS", "The build sequence has numbered steps; each must be possible without parts colliding on the way in.", "a_assembly.py stored output"),
                      ("CL-A-ASSY-PARTS", "Every part in the model must appear in some build step so nothing is left out of the instructions.", "a_assembly.py stored output")]:
    C(cid, "pack", why, via=via, formula="count taken from the stored report", sym={"v": "count or depth reported"}, real="Do a dry fit of the real parts in build order; try inserting every part before gluing.")

# ---- schedule
SSYM = {"gates": "days per gate F01 to F06 (booked mornings)", "start": "planned F01 start", "deadline": "last day", "repair": "days for a crash repair loop", "redo": "mornings to redo F04", "recess": "spring recess start and end", "booked": "booked mornings a week",
        "p": "fraction of booked mornings that are flyable (estimate)", "p_sens": "pessimistic flyable fraction", "req_f01": "latest safe F01 start", "closed": "days on which Jacobs is closed"}
for cid, why, out in [("CL-A-SCHED-SLACK", "How many days of spare time are there between finishing the last test gate and 30 April 2027 on the baseline plan?", "slack_days"),
                      ("CL-A-SCHED-F01", "How much later could the first tethered hover start and still end by 30 April?", "f01_slack_days"),
                      ("CL-A-SCHED-F01-DATE", "Days from the planned first-hover start to the 18 February trigger that marks the latest safe date.", "f01_to_req_days"),
                      ("CL-A-SCHED-SENS", "The same slack if only 45 % of the booked mornings are calm enough for a transition instead of 58 % (a sensitivity, not the plan).", "slack_sens_days"),
                      ("CL-A-SCHED-REPAIR-WAITS", "The same slack if the crash repair has to wait until Jacobs opens again after the spring closure.", "slack_wait_days")]:
    C(cid, "sched", why, formula="Gates F01 to F06 take (days per gate) at booked x p mornings a week (p per gate, from the wind limit), with one crash loop after F04. slack = deadline - end of F06.", sym=SSYM,
      method=["The schedule is a day-by-day simulation that a calculator cannot redo.", "The start date comes from python -I redesign/qp/A/schedule_a.py: 40 team hours a week, 48 h EST of coupon tests, main order after TP-1 on 22 Jan, Jacobs closed 13 to 15 Feb and 20 to 28 Mar."],
      real="Compare the real gate dates against the plan every week; re-plan when the main order slips past 22 January.")

# ------------------------------------------------------------------ typeset equations (LaTeX; shown with KaTeX in the Explorer, as $$ blocks in READABLE.md)
# Only the formula is typeset here; the plain-text `formula` above stays as the fallback.
TEX = {
    "CL-A-ELEVON-SKIN-HOLD": r"\tau = k\,\frac{T}{2\,A\,t}",
    "CL-A-ELEVON-SKIN-STALL": r"\tau = k\,\frac{F_{\mathrm{stall}}\,R_{\mathrm{horn}}}{2\,A\,t}",
    "CL-A-HORN-STRAP-STALL": r"\tau = k\,\frac{F\,(1 + h/L)}{2\cdot 2\cdot l_{\mathrm{lap}}\,L}",
    "CL-A-MASS-PRED": r"m = \frac{m_{\mathrm{basic}}\,g_f}{1 - f_{\mathrm{over}}}",
    "CL-A-MASS-GATE-ROOM": r"m = \frac{m_{\mathrm{basic}}\,g_f}{1 - f_{\mathrm{over}}}",
    "CL-A-MASS-USER": r"m = \frac{m_{\mathrm{basic}}\,g_f}{1 - f_{\mathrm{over}}}",
    "CL-A-STRUCT-MASS": r"m_{\mathrm{struct}} = m_{\mathrm{wing}} + m_{\mathrm{fins}} + m_{\mathrm{feet}} + m_{\mathrm{hw}} + m_{\mathrm{cage}}",
    "CL-A-CG": r"x_{CG} = \frac{\sum_i m_i\,x_i}{\sum_i m_i}",
    "CL-A-CG-HI": r"x_{CG} = \frac{\sum_i m_i\,x_i}{\sum_i m_i}",
    "CL-A-CG-LATERAL": r"y_{CG} = \frac{\sum_i m_i\,y_i}{\sum_i m_i}",
    "CL-A-CG-TRIM-AFT": r"x_{CG,\mathrm{aft}} = x_{CG} + \frac{m_{\mathrm{pack}}\,\Delta x_{\mathrm{aft}}}{m_{\mathrm{basic}}}",
    "CL-A-CG-TRIM-FWD": r"x_{CG,\mathrm{fwd}} = x_{CG} - \frac{m_{\mathrm{pack}}\,\Delta x_{\mathrm{fwd}}}{m_{\mathrm{basic}}}",
    "CL-A-SM": r"\mathrm{SM} = \frac{x_{NP} - x_{CG,\mathrm{fly}}}{c}\times 100\ \%",
    "CL-A-CG-FLY": r"x_{CG,\mathrm{fly}} = x_{CG} + \frac{m_{\mathrm{pack}}\,\Delta x_{\mathrm{fly}}}{m_{\mathrm{basic}}}",
    "CL-A-TW-FRESH-PRED": r"\frac{T}{W} = \frac{4\,T_1\cos\theta\;k_{\mathrm{derate}}\,k_{\mathrm{hot}}}{m\,g}",
    "CL-A-TW-SAG-PRED": r"\frac{T}{W} = \frac{4\,T_1\cos\theta\;k_{\mathrm{derate}}\,k_{\mathrm{hot}}}{m\,g}",
    "CL-A-WINDOW-PRED": r"w = \frac{0.80\,(T/W)_{\mathrm{sag}} - 1.33}{0.80\,(T/W)_{\mathrm{sag}} + 1.33}\times 100\ \%",
    "CL-A-ESC-I": r"I_{\mathrm{req}} = 1.25\; I_{\mathrm{peak}}",
    "CL-A-BRIDGE-TORSION-F2": r"\tau = \frac{k\,M\,(d_o/2)}{J},\qquad J = \frac{\pi}{32}\left(d_o^{4} - d_i^{4}\right)",
    "CL-A-BRIDGE-TORSION-S2": r"\tau = \frac{k\,M\,(d_o/2)}{J},\qquad J = \frac{\pi}{32}\left(d_o^{4} - d_i^{4}\right)",
    "CL-A-COST-TOTAL": r"C = G\,(1+t) + S + F + R",
    "CL-A-COST-MARGIN30": r"\text{margin} = B - C_{+30\%}",
    "CL-A-CRUISE-NEED": r"R=\frac{V^{2}}{g\tan\phi},\quad t_{\mathrm{lap}}=\frac{2L+2\pi R}{V},\quad t_{\mathrm{need}} = t_{\mathrm{settle}} + (n_{\mathrm{laps}}+n_{\mathrm{ga}}+n_{\mathrm{run}})\,t_{\mathrm{lap}}",
    "CL-A-CRUISE-RADIUS": r"R = \frac{V^{2}}{g\tan\phi}",
    "CL-A-CRUISE-AVAIL": r"t_{\mathrm{cruise}} = \frac{E_{\mathrm{usable}} - E_{\mathrm{hover}} - E_{\mathrm{trans}} - E_{\mathrm{climb}}}{P_{\mathrm{cruise}}}\times 3600",
    "CL-A-WINDOW-WIND": r"w = \frac{hi - lo}{hi + lo}\times 100\ \%",
    "CL-A-TIP-LEAN-MAX": r"\theta_{\mathrm{max}} = \theta_{\mathrm{tip}} / 1.5",
    "CL-A-FENCE": r"d = \max_{\mathrm{flights}} d_{\mathrm{home}}",
    "CL-A-STALL-PRED": r"V_s = \sqrt{\frac{2\,m\,g}{\rho\,S\,C_{L\max}}},\qquad \text{claim} = 1.3\,V_s",
    "CL-A-YAW-MODEL": r"N = N_{\mathrm{ref}}\,k_{\mathrm{arm}}\,\frac{\sin\theta}{\sin\theta_{\mathrm{ref}}} + k_Q\,Q",
    "CL-A-YAW-R2": r"N = N_{\mathrm{ref}}\,k_{\mathrm{arm}}\,\frac{\sin\theta}{\sin\theta_{\mathrm{ref}}} + k_Q\,Q",
    "CL-A-SERVO-FACTOR": r"F = \frac{M_{\mathrm{servo}}}{k\,\left(M_{\mathrm{hinge}} + M_{\mathrm{preload}} + M_{\mathrm{damper}}\right)}",
    "CL-A-SERVO-COLD": r"F = \frac{M_{\mathrm{servo}}}{k\,\left(M_{\mathrm{hinge}} + M_{\mathrm{preload}} + M_{\mathrm{damper,cold}}\right)}\cdot\frac{\ell_{\mathrm{horn}}}{\ell_{\mathrm{arm}}}",
    "CL-A-SERVO-RATIO": r"r = \frac{M_{\mathrm{servo}}}{M_{\mathrm{hinge}}}",
    "CL-A-FLUTTER-LINE": r"V_{\mathrm{line}} = 1.2\,V_D",
    "CL-A-VIB-LOW-LIMIT": r"f_{\mathrm{low}} = \frac{n_{\min}/60}{1.2}",
    "CL-A-VIB-HIGH-LIMIT": r"f_{\mathrm{high}} = 1.2\, f_{2P,\max}",
    "CL-A-BOX-FIT": r"\rho = \max_i \frac{a_i}{b_i}",
}
# Typeset forms for the claims that state a formula in words only (X3, 2026-12-02). Presentation only: the
# calculation itself is the one named on the card; where the repo does not write the closed form the equation
# says so (f(...) = "computed in the named script"), so no formula is invented here.
TEX.update({
    "CL-A-WINDOW-MASS": r"m_{\max} = \max_{\mathrm{flights\ inside\ every\ limit}} m",
    "CL-A-WINDOW-MASS-THRUST": r"m_{\max} = \frac{0.80\,T_{\mathrm{sag}}}{1.33\,\frac{1+w}{1-w}},\quad w = 5\,\%",
    "CL-A-MOTOR-I": r"I_{\mathrm{ph}} = I(d = 0.90)",
    "CL-A-YAW-Q": r"Q = Q_{\mathrm{motor}}(\pm 0.10\ \text{throttle})",
    "CL-A-WIND-LEAN": r"\theta_{\mathrm{lean}} = \text{tilt angle held in a 5 m/s wind}",
    "CL-A-WIND-OUTPUT": r"t_{\max} = \max_{\text{run}}\ \mathrm{duration}(\omega \ge 0.85)",
    "CL-A-WIND-CAP": r"t_{\mathrm{cap}} = \sum_{\text{runs}} \mathrm{duration}(u \ge u_{\mathrm{cap}})",
    "CL-A-CNBETA": r"C_{n\beta} = \frac{(\mathrm{d}N/\mathrm{d}v)\,V}{q\,S\,b} - C_{n\beta,\mathrm{prop}}",
    "CL-A-TIPOVER": r"\theta_{\mathrm{tip}} = \arctan\frac{z_{\mathrm{edge}}-z_{\mathrm{CG}}}{x_{\mathrm{ground}}-x_{\mathrm{CG}}}",
    "CL-A-ROLL-141": r"p_{\max} = \max_t\,|p(t)|",
    "CL-A-ROLL-GATE": r"p_{\max} = \max_t\,|p(t)|",
    "CL-A-PITCH-USE": r"\mathrm{use} = \frac{\max\,\delta_e}{15\ \mathrm{deg}}",
    "CL-A-FLUTTER-ELEVON-NOM": r"V_{\mathrm{flutter}} = \min_{\text{corners}}\ \min_{K}\ V_{\mathrm{onset}}(K)",
    "CL-A-FLUTTER-ELEVON-HOT": r"V_{\mathrm{flutter}} = \min_{\text{corners}}\ \min_{K}\ V_{\mathrm{onset}}(K)",
    "CL-A-FLUTTER-ELEVON-COLD": r"V_{\mathrm{flutter}} = \min_{\text{corners}}\ \min_{K}\ V_{\mathrm{onset}}(K)",
    "CL-A-FLUTTER-HALF": r"V_{\mathrm{flutter}}(c/2) = \min_{K}\ V_{\mathrm{onset}}(K)",
    "CL-A-FLUTTER-WING": r"V_{\mathrm{flutter}} = \min\left(V_{\mathrm{base}},\ V_{\mathrm{fins off}}\right)",
    "CL-A-DIVERGENCE": r"V_{\mathrm{div}} = f(GJ,\ e_{\mathrm{ac}})",
    "CL-A-REVERSAL": r"V_{\mathrm{rev}} = f(GJ,\ \eta_{\delta})",
    "CL-A-GUST-N": r"n = 1 + \frac{\Delta L_{\mathrm{gust}}}{W}",
    "CL-A-LANDING-STROKE": r"s = \frac{E_{k}}{F_{\mathrm{crush}}},\quad E_{k} = \frac{m\,v^{2}}{2}",
    "CL-A-VIB-LOW": r"f_{\mathrm{low}} = \max\{\,f_i : \kappa_i \ge 0.5,\ f_i < f_{\mathrm{band}}\,\}",
    "CL-A-VIB-HIGH": r"f_{\mathrm{high}} = \min\{\,f_i : \kappa_i \ge 0.5,\ f_i > f_{\mathrm{band}}\,\}",
    "CL-A-VIB-IN-BAND": r"N_{\mathrm{band}} = \#\{\text{corners with a strong mode in the band}\}",
    "CL-A-VIB-FC": r"a_{\max} = \max_{\text{cases}}\ \sum_{\text{axes}} |a|",
    "CL-A-VIB-GM": r"\mathrm{GM} = \min_{\text{axis, corner}}\ \mathrm{GM}",
    "CL-A-VIB-GM-SHIFT": r"\mathrm{GM} = \min_{f_i \to f_i(1 \pm 0.20)}\ \mathrm{GM}",
    "CL-A-COST-BUDGET": r"C_{+30\%} = \left(1.30\,G_{\mathrm{unv}} + G_{\mathrm{rest}}\right)(1+t) + S + F + R",
    "CL-A-SCHED-SLACK": r"\mathrm{slack} = t_{\mathrm{deadline}} - t_{\mathrm{end}}(F06)",
    "CL-A-SCHED-F01": r"\mathrm{slack} = t_{\mathrm{deadline}} - t_{\mathrm{end}}(F06)",
    "CL-A-SCHED-F01-DATE": r"\mathrm{slack} = t_{\mathrm{deadline}} - t_{\mathrm{end}}(F06)",
    "CL-A-SCHED-REPAIR-WAITS": r"\mathrm{slack} = t_{\mathrm{deadline}} - t_{\mathrm{end}}(F06)",
    "CL-A-SCHED-SENS": r"\mathrm{slack} = t_{\mathrm{deadline}} - t_{\mathrm{end}}(F06)",
    "CL-A-PROP-RPM": r"\mathrm{rpm} = \mathrm{rpm}_{\mathrm{motor}}(d = 0.90)\text{with the other three at hover}",
    "CL-A-ROD-COLUMN-STALL": r"\sigma = \frac{F}{A} + \frac{M_{\max}\,c}{I},\quad M_{\max} = \max_x \frac{F\,e\,\sin(k(L-x))}{\sin(kL)},\quad k = \sqrt{\frac{F}{E\,I}}",
})
_MS_TEX = r"\mathrm{MS} = \frac{\sigma_{\mathrm{allow}}}{\sigma_{\mathrm{design}}} - 1"
for _k, _v in E.items():
    if "ms" in _v:
        TEX.setdefault(_k, _MS_TEX)

# ------------------------------------------------------------------ requirements in plain words (shown in the Requirements and Overview tabs)
REQ_PLAIN = {
    "A-U1": "Everything we buy, including tax, shipping, battery, radio and a crash-repair reserve, must stay under $2,000.",
    "A-U2": "The aircraft must be built and flown by 30 April 2027. The schedule is a plan of test gates; this checks the plan leaves spare days.",
    "A-U3": "The packed aircraft has to fit in a normal car trunk so four students can move it. The trunk has not been measured yet, so a standard box size stands in for it.",
    "A-U4": "The 3-D model must be physically possible: no two parts overlapping, no loose wire ends, and every assembly step can be carried out.",
    "A-U5": "A hard cap from the project brief: under 25 kg. The aircraft is about 2.0 kg, so this is a sanity check.",
    "A-D2": "The battery must power the whole mission: about 2.4 minutes of hover plus about 3.4 minutes of cruise, with a 20 % reserve.",
    "A-P1": "The aircraft must be light enough to switch from hover to forward flight on a nearly empty battery, and at the predicted mass the motors must lift 2.0 times the weight with a fresh battery and 1.6 times with a nearly empty one.",
    "A-D3": "The mass we predict from the CAD, with growth and overrun allowances, must be easy to carry (about 20 kg at most), with the structure itself at most 494 g.",
    "A-P2": "Hover needs spare thrust: at least 2.0 times the weight with a full battery, and at least 1.6 times with a nearly empty one.",
    "A-P3": "Switching from hover to forward flight needs the thrust to land inside a window; the window must be at least 5 % wide on each side so timing errors do not cause a drop.",
    "A-P4": "The centre of gravity must sit in a band 19 to 30.35 mm behind the wing's front edge, keep at least 5 % of the chord stability margin, and stay within 5 mm of the centreline.",
    "A-P15": "The aircraft must weathercock into the wind in cruise (Cn_beta at least 0.03 per radian, 0.177 estimated). It has no dihedral, so the bare airframe slowly diverges in bank (doubling in about 2.8 s); it is therefore flown only in autopilot modes that hold the bank angle, never in MANUAL or ACRO.",
    "A-P5": "In a 12 g crash the battery must stay in its tray and not fly into the electronics.",
    "A-P6": "Cruise speed must be at least 1.3 times the stall speed, so a gust cannot stall the wing.",
    "A-P7": "In hover the aircraft must be able to twist about its vertical axis with at least 0.35 N m, otherwise it cannot hold its heading. The sideways lean of the four motors must also cancel out.",
    "A-P8": "The aircraft must handle wind: lean no more than 40 degrees in 5 m/s wind, and no motor may sit near full throttle for more than half a second at the wind limit of the flight card.",
    "A-P9": "Standing on its fin tips, the aircraft must not tip over until the ground is tilted at least 30 degrees.",
    "A-P10": "The structure's shaking frequencies must stay 20 % away from the propeller frequencies, the flight computer must feel at most 30 m/s² of vibration, and the control loop needs a gain margin of at least 2.",
    "A-P11": "In forward flight the aircraft must change bank by 60 degrees in 1.7 s (about 45 degrees per second; the old 90 was never derived), use at most 60 % of the elevon travel in transition, and the elevon servos must be 1.5 times stronger than the load.",
    "A-P13": "The structure must survive 1.5 times the highest expected loads (3.4 g, a 30 N propeller strike, a 12 g crash), and the wing and control surfaces must not flutter below 28.8 m/s.",
    "A-P16": "The motors, speed controllers, battery wire and connectors must each stay within their current rating, and the propellers below 11,667 rpm.",
    "A-P24": "A normal flight must stay inside the flying fence. If battery and radio both fail while the aircraft flies outward, it must still come down inside the 350 m circle that is kept clear.",
    "A-D8": "The first tethered hover must start by 18 February 2027, the latest date that still finishes everything by 30 April.",
}
