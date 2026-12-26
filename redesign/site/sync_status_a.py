"""Rebuild the Explorer Status tab (#status in app.html) for concept A. Edit the lists below, then:
python -I redesign/site/sync_status_a.py && python -I redesign/site/make_index.py
Sources are named on each row (qp/README.md, review/QP-4/BOARD.md, review/QP-5/*, params/CHANGE-LOG.md)."""
import contextlib, importlib.util, io, os

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "app.html")
GH = "https://github.com/davinciucberkeley-collab/DBF-Combined/blob/redesign/v1/redesign/"

# BOM figures come from bom_a.py (T-125c), never typed here
_spec = importlib.util.spec_from_file_location("bom_a", os.path.join(HERE, "..", "qp", "A", "bom_a.py"))
bom = importlib.util.module_from_spec(_spec)
with contextlib.redirect_stdout(io.StringIO()):
    _spec.loader.exec_module(bom)
BT, BT30 = bom.totals(), bom.totals(0.30)
BN, BNU = len(bom.rows), sum(1 for r in bom.rows if bom.U(r))


def L(path, txt):
    return f'<a class="ds-link" href="{GH}{path}" target="_blank" rel="noopener">{txt}</a>'


def B(st, t=None):
    return f'<span class="ds-badge" data-status="{st}">{t or st}</span>'


PHASES = [
    ("DONE", "Re-study and selection", "RESTUDY 2026-11-14, QP-1 sizing of A, B, T, D2; J6 board picks A (D-182)"),
    ("DONE", "Sizing and SITL", "QP-2: wind, bench plan, baseline (D-183, D-184)"),
    ("DONE", "Pre-order validation", "QP-3: SITL flight, structures, cost and schedule, CAD through the 3-D gates (D-185, D-186)"),
    ("DONE", "Fixes and board re-sit", "QP-4: elevon balance and hinge damper, caps and stops (D-187, D-188); Order 1 YES, main order NOT YET"),
    ("DONE", "Claims and real-shape CAD", "QP-5: claims cleared (D-189 to D-192), CAD to vendor geometry (D-193, D-194), analyses on it (D-195), hub walls (D-196), arms and motor cups (D-197)"),
    ("DONE", "O4b re-sit and X2216 redesign", "D-217 to D-241: O4b (9x4.5 props, Kakute H743-Wing, 4S 2,800 mAh), SunnySky X2216 880KV (D-227), wing torsion cell (D-226), FC 75 mm left of centre (D-239, D-240), Order 1 rebuilt (D-238), bench tests TP-15 to TP-18 (T-094, D-241); 0 of 114 strict proof claims fail (run_all 2026-12-09, D-286; CL-A-STALL-PRED, 18.06 against 18 m/s at D-275, was cleared by the 0.95 m wing, D-278 / D-279; was 13 on 2026-12-01 at D-267 and 14 on 2026-11-23, D-245)"),
    ("PARTIAL", "Enclosed wiring", "C8 (D-199): phase leads enclosed from motor to ESC (arm tubes, hub conduits, raceway under the tray, foam ditch, bay cover), servo leads in foam grooves; exposed wire 0.520 strand-m (D-292 CAD) (per-wire table: qp/A/cad/out/EXPOSED-WIRING.md, from wire_inventory.json); pitot lines AVN-009-T / S drawn (E3d, 39 mm each)"),
    ("NOT STARTED", "Order 1 and bench", "Order 1 (bench kit) 1-4 Dec; no fabrication before Jacobs reopens (AM-037): stand build, prints, soldering and bench tests TP-1 / TP-2 run 19-28 Jan 2027; weigh-in, SITL and wind measuring run over the break"),
    ("NOT STARTED", "Main order", "split (D-248): config-independent lines and the R15 rib tube in Dec ($1,478.94 with Order 1), the size-sensitive lines ($113.29) after the 29 Jan 2027 go / no-go"),
    ("NOT STARTED", "Build and tethered hover", "January to February; lifeboat trigger (ZOHD Altus; withdrawn by AM-008, earlier design (record))"),
    ("NOT STARTED", "Flight test", "transition round trip and the mission profile, by 30 April 2027"),
]

ISSUES = [
    ("<b>Exposed wiring</b> (hard constraint C8): 0.520 strand-m exposed in the CAD (D-292; XT90, 12 AWG battery path through the FC; wire_inventory.json). Per wire: 0.166 vendor pack power leads (E-HRN-13), 0.116 phase-lead joint samples, 0.084 battery tail (XT90 field disconnect), 0.072 servo-lead last runs, 0.064 pack balance lead, 0.019 GPS, 0.001 connector; the FC-to-ESC power pair is enclosed; RX and airspeed leads have none. The pitot lines AVN-009-T / S are drawn (E3d, 39 mm each). Table with reasons: qp/A/cad/out/EXPOSED-WIRING.md. Open: the length is listed and minimised, not zero.",
     "harness, CAD", "CLAUDE.md C8; qp/A/cad/out/EXPOSED-WIRING.md (exposed_wire_table.py); " + L("review/QP-5/HARNESS-ENCLOSED.md", "HARNESS-ENCLOSED.md") + " D-199.2 reasons", B("UNVERIFIED")),
    ("<b>Hub and arm tube under the landing load</b>: the hub is machined 6061-T6 since D-220 (the printed PETG hub was sized on the wrong load). In the aluminium-hub FEA (T-076c, run H-A1) the hub passes; the CF arm-tube shear and the arm-tube / sleeve bond rows fail for the landing demand (they also fail with a PETG hub), so they are routed to D-226 (landing load through the wing torsion cell) and to the tests TP-4 and TP-5. The 2026-11-17 PETG hub map is an earlier design (record).",
     "structures, bench", "D-220, D-226, " + L("qp/A/mechanism/out/T076c_hub_al.md", "T076c_hub_al.md") + " s0", B("FAIL")),
    ("<b>Mass is not a gate</b> (AM-103, D-273; the 1.47 kg weigh-in gate of D-190 is retired): predicted 1,981 g EST (D-292; 1,978.8 g at D-286; 1,962.5 g at D-279; 1,949 g at D-275) against the 2.02 kg flying limit (CL-A-WINDOW-MASS, D-297: flown in the simulator, 39 g over the prediction, fresh pack for the transition; the old 2.163 kg was a calculation and does not hold). Over 1.99 kg no level flight before the airspeed sensor is calibrated, then still air only until TP-11 has measured the lift (D-308). The script spin_cap.lua must be confirmed loaded before flight; the aircraft must fly at its real mass, so the weigh-in (T-A-WEIGH) is the check. Earlier design (record): 1,455.6 g against 1.46 kg after D-198.",
     "mass (A3)", "params-A.json, CL-A-MASS-PRED, CL-A-WINDOW-MASS, CL-A-CUTS-REQUIRED, " + L("qp/A/MASS-GATE.md", "MASS-GATE.md") + " s11", B("UNVERIFIED")),
    ("<b>Elevon flutter</b> is cleared only with the silicone-fluid hinge damper (lowest onset 34.5 m/s hot, 38.5 m/s nominal, against the 28.8 m/s line; 27.0 m/s with a half-filled damper); TP-15 must show free play &le; 1.0&deg; (the claim CL-A-LINKAGE-FREEPLAY passes on the model: 0.86&deg; against 1&deg;, EST inputs), damping &ge; 1 %.",
     "structures (C1, C2)", "CL-A-FLUTTER-ELEVON-HOT / -NOM, CL-A-LINKAGE-FREEPLAY, D-188, " + L("qp/A/structures/flutter_d205.md", "flutter_d205.md"), B("UNVERIFIED")),
    ("<b>4 of 134 claims fail in the strict proof build</b> (run_all, 2026-12-25, D-290 to D-312). Thin margins on estimated inputs: stall margin in the turns 1.132 against 1.13, elevon pitch use 0.573 of 0.60 at the forward CG limit, transition throttle window +-5.1 against 5 %, landing stroke 21.45 of 22 mm, gain margin 2.16 against 2.0, budget margin $0.46. Cruise time 170.8 s against 132.3 s at the audited drag, 139.1 s at the high drag estimate with 3 % more mass. FC vibration 25.36 of 30 m/s&sup2; (pads estimated, bench test TP-10b 7b). The simulator has no structural vibration; the gain-margin model covers it.",
     "all", "qp/A/proofs/out/graph.js, D-274, D-275, D-286, " + L("qp/A/mechanism/out/T133_report.md", "T133_report.md"), B("UNVERIFIED")),
    ("<b>Elevon pitch use</b>: 0.573 of the 15&deg; basis against the 0.60 line, worst of every flight phase and CG from 24.0 to 30.75 mm (final round, 2026-12-25); 0.53 at the flying CG 27.06 mm. The older 0.50 left out the return to hover, where the old settings reached 0.79; two parameters cured it (D-295). The neutral point is not measured: calm-air transitions only until the first logs show less (TP-11).",
     "flight controls", "D-245, D-293, D-295, docs/audits/2026-12-24-T354-phase-limits.md, CL-A-PITCH-USE", B("UNVERIFIED")),
    ("<b>Stall at the predicted mass (A-P6)</b>: 1.3 Vs = 17.96 m/s at 1.981 kg EST (CL-A-STALL-PRED) (rho 1.20, S 0.2262 m&sup2; as drawn, CLmax 0.75 EST) against the 18 m/s cruise (D-255): passes by 0.5 m/s (+3 %) at the cruise speed of 18.5 m/s (D-300; about 18.23 m/s at mass +3 %); it failed at D-275 (18.06 m/s at 1.949 kg on S 0.22 m&sup2;) and the drawn 0.95 m wing area cleared it (D-278 / D-279); TP-11 measures CLmax (0.747 needed at the predicted mass, 0.769 at mass +3 %). A.param AIRSPEED_STALL 14.0, Q_ASSIST_SPEED 16, AIRSPEED_MIN 17 (D-262).",
     "aero", "CL-A-STALL-PRED, A-P6, D-228, D-275, D-286, AR-015", B("UNVERIFIED")),
    ("<b>Landing stroke</b> 21.45 of 22 mm usable at 1.981 kg with 0.65 m/s of side drift and the CG at the forward flying limit (thin; T-337, CL-A-LANDING-STROKE); 21.08 mm at the flying CG. It passes only for a foam plateau of 37.5 to 39.0 N and a pad damping of 0.02 to 0.05; both are unmeasured and TP-3 decides. The 22 mm of the 33 mm pad is a convention, not a measurement.",
     "structures", "D-243, D-277, D-293, CL-A-LANDING-STROKE, TP-3, docs/audits/2026-12-24-T337-landing.md", B("UNVERIFIED")),
    ("<b>Standing up after an automatic landing in wind</b>: the autopilot keeps holding its position after the touchdown and leans the standing aircraft over; 13 of 40 simulated landings in 4 m/s ended on the back. The script landing.lua turns the wing edge into the wind and stops the motors on the ground: none of 756 fell with it. It is not tested on hardware (TEST-PLAN-O4B 2.0b); without it no flight.",
     "flight controls", "D-294, CL-A-LAND-UPRIGHT, docs/audits/2026-12-24-T352-tip-over.md", B("UNVERIFIED")),
    ("<b>Gusty hover heading</b> (marginal): excursion 25.4&deg; in one of seven turbulence seeds (8.5-14.0&deg; in the rest); flown with the pilot holding heading.",
     "flight controls", "A-P8a, " + L("review/QP-5/ANALYSES.md", "QP-5/ANALYSES.md"), B("UNVERIFIED")),
    (f"<b>Budget room</b>: spend ${BT['spend']:,.2f} plus crash reserve ${BT['reserve']:,.2f} = ${BT['total']:,.2f} of $2,000 (margin ${BT['margin']:,.2f}; bom_a.py, 2026-12-21; {BNU} of {BN} lines unverified); the +30 % line on unverified prices reads ${BT30['total']:,.2f}, information only (AM-013) and over $2,000. The prop adapter is part of BOM line P01 (X-mount, screws, adapter).",
     "procurement", "bom_a.py (2026-12-21), BOM-A.csv P01, D-235", B("UNVERIFIED")),
    ("<b>S5010 CLmax and the neutral point</b> are estimates (EST). Independent check (D-265 / D-266, aero_am084.json): NeuralFoil gives a trimmed 3-D CLmax of 0.96-1.02 against the 0.75 used (so the stall margin is conservative); the NP is 45.9 mm EST (D-280, drawn 0.95 m planform, band 45.2-49.7 mm; was 47 at D-265; static margin 7.7 % at the flying CG), not measured.",
     "aero", "ASM-A-NP, aero_am084.json, SCOUT-PROP-NORMAL-FORCE*.md, D-265", B("UNVERIFIED")),
    ("<b>Elevon linkage sweep</b> is checked by the arm-angle table only; the collision poses move the elevon but leave the pushrod and servo arm at neutral.",
     "CAD", "review/QP-5/CAD-INTEGRATION.md s1", B("UNVERIFIED")),
    ("<b>D-195 sign-off</b> (earlier design, record): design target 1.44 to 1.46 kg and CG band forward edge 20 to 19 mm need the aero lead's (A1) sign-off.",
     "A1", "params/CHANGE-LOG.md D-195", B("PROPOSED")),
]

TESTS = [
    ("Elevon free play, horn / rib / foam hold, elevon torsion, stall load on the built elevon", "model; 1 strict proof FAIL at D-275 (CL-A-STALL-PRED), on EST inputs", "TP-15 free play, TP-16 horn-rib coupon, TP-17 elevon torsion, TP-18 bench stall (T-094, TEST-PLAN-O4B)"),
    ("Motor thrust, hover power, one-motor current and can temperature, yaw torque", "model only (APC data, mission_gate_a.py)", "bench M1-M4 on Order 1 (G1-G4), 28 Jan 2027 (after Jacobs reopens, AM-037)"),
    ("Elevon stiffness, free play, damping, lead-bond pull", "model only (D-188 damper)", "elevon coupon E1 (G8), after 19 Jan 2027 (AM-037)"),
    ("Foam density, printed parts, epoxy, lead strip, servo mass", "CAD and estimates", "weigh-in (G6): at least 27.2 g of the 41.6 g estimated cuts real (CL-A-CUTS-REQUIRED, T-A-WEIGH)"),
    ("Hub socket wall and motor cup", "analysis (D-196, D-197)", "coupons: hub pull 1.5 x 332 N; cup axial 65 N, transverse 65 N at 35 mm, torque 5.2 / 3.0 N&middot;m; pull one screw from a real motor"),
    ("Motor and cup heat", "not analysed", "30 min thrust-stand soak per motor with a tap test before and after; cup plate &le; 55 &deg;C (EST)"),
    ("Cage and fin vibration modes", "FE (structures/iter3_run.md)", "tap test within &plusmn;20 % of FE (T-A-TAP)"),
    ("CG and neutral point", "flying CG 27.06 mm EST with the pack 35 mm aft of its forward stop, 21.59 mm at the forward stop (CL-A-CG-FLY, D-292); allowed in flight 24.0 to 30.35 mm (D-293), hard aft 30.75 mm; NP 45.9 mm EST (D-280), static margin 7.7 % as flown", "knife-edge CG breadboard (T-A-CG-BREADBOARD)"),
    ("IMU vibration in hover", "model (D-274, T-135; re-run on the 0.95 m wing, T-145D / T-151D: worst now 25.36 against 30 m/s&sup2;, T-347, pad properties EST)", "first tethered hover, VIBE &lt; 30 m/s&sup2; (T-A-TETHER-VIBE)"),
]

DECISIONS = [
    ("SunnySky X2216 V3 short-shaft stock (RMRC backorder, D-228)", "check stock before the order; the bench order holds one X2216 for TP-1, the main order the rest (D-291). Earlier design (record): T-Motor MN2212 stock, buy all 5 motors ($1,123.02)", "team member", "4 Dec"),
    ("First order (bench set) go", "$699.76 incl. tax and shipping EST (ORDER-TP1.csv, D-291): motor bench test, flight controller, radio, cells. The main order ($995.50, ORDER-1.csv) waits until TP-1 has passed. Prices of the Amazon, Zoro, Harbor Freight and eBay lines need a hand read first", "team lead", "by 8 Jan 2027"),
    ("Decide the flight plan: fewer flights on 4 booked mornings a week, or 5 mornings and more than 40 team hours (T-411)", "at least 4 mornings a week (G9); 5 suggested after the 4 m/s wind limit (D-192) and needed for slack at p 0.60 (SCHEDULE-A, AM-037 re-plan)", "team", "29 Jan 2027"),
    ("ANSWERED: go / no-go date (F-6, T-099 round 12)", "Go / no-go and bench decision: Fri 29 Jan 2027, one date (D-248; replaces 15 Dec, 18 Dec and 28 Dec). Basis: user constraint AM-037 (no fabrication until after winter break, orders from early December); spring instruction begins 19 Jan 2027 (Registrar calendar), Jacobs reopening date assumed 19 Jan (not published). The flight plan as written closes only with 5 booked mornings a week, 51 to 55 team hours (EST) against the 40 of D16; with 4 it ends 11 days late (open, T-411); see SCHEDULE-A", "team (AM-037, user)", "decided 2026-11-23"),
    ("Main order go / no-go", "Main order after TP-1 passes (plan 22 Jan 2027); go / no-go Fri 29 Jan 2027; a failed bench reopens the configuration (AM-016)", "team lead and board", "22 / 29 Jan 2027"),
    ("Lifeboat trigger", "earlier design (record): buy the ZOHD Altus VTOL if there is no tethered hover by 15 Feb 2027; the kit airframe is withdrawn (AM-008, D-218 reversed)", "team lead", "15 Feb"),
    ("Declare the design final", "the Simulations tab is already published (T-097 / T-098, 2026-11-23); the declaration is the team's call", "team lead", "&mdash;"),
]

nd = sum(p[0] == "DONE" for p in PHASES)
npart = sum(p[0] == "PARTIAL" for p in PHASES)
nn = len(PHASES) - nd - npart
track = "".join('<i class="d"></i>' if p[0] == "DONE" else '<i class="p"></i>' if p[0] == "PARTIAL" else "<i></i>" for p in PHASES)
phases = "".join(f'<div class="phase" data-phase="{s}"><span class="n">{i + 1:02d}</span><b>{n}</b><span>{d}</span><span class="ds-badge" data-phase="{s}">{s}</span></div>'
                 for i, (s, n, d) in enumerate(PHASES))
rows = "".join(f'<tr><td class="id">{i + 1}</td><td class="what">{w}</td><td class="who">{o}</td><td class="src">{s}</td><td>{b}</td></tr>' for i, (w, o, s, b) in enumerate(ISSUES))
trows = "".join(f'<tr><td class="first">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in TESTS)
drows = "".join(f'<tr><td class="first"><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in DECISIONS)

NEW = f'''<section class="c" id="ov-status">
  <header>
    <h1 class="sh-t">Status</h1>
    <p class="sh-meta">Concept A (D-182) &middot; 2026-12-25 (D-312)</p>
    <p class="summary">Designed and checked on paper, in SITL and the 3-D gates; 4 of 134 strict proof claims fail (run_all 2026-12-25, D-312); several pass only by thin margins on EST inputs (stall margin in the turns 1.132 vs 1.13, gain margin 2.16 vs 2.0, elevon use 0.573 vs 0.60); cruise 170.8 vs 132.3 s at the audited drag. Nothing bought, built or flown.</p>
    <p class="use">Phases follow the concept A rounds ({L("qp/README.md", "qp/README.md")}).</p>
    <ul class="pts">
      <li>Done means the round delivered and its decisions are logged in CHANGE-LOG; it does <b>not</b> mean verified.</li>
      <li>Claims: strict build, <b>4 FAIL</b> of 134 as of 2026-12-25 (D-312) (run_all; 2 FAIL at D-275, 2026-12-05; 13 FAIL at D-267, 2026-12-01) ({L("qp/A/proofs/out/CHAIN.md", "qp/A/proofs")}).</li>
      <li>The K09-L programme status stays in redesign/STATUS.md as the record.</li>
    </ul>
    <details class="hist"><summary>History</summary><ul class="pts"><li>Earlier design, record: 0 failing.</li><li>D-267 (2026-12-01): 13 failing; audit of 2026-12-04: 1 failing (CL-A-VIB-FC), cleared by D-274; the T-135 solid motor cups (D-275) then made CL-A-STALL-PRED fail (18.06 against 18 m/s); the D-275 sim round (2026-12-05) made CL-A-LANDING-STROKE fail (20.08 against 20 mm); the 33 mm foot pad with 22 mm usable stroke (D-277) cleared the landing claim and the 0.95 m wing (D-278 / D-279) cleared the stall claim: 0 failing at D-286 (run_all 2026-12-09).</li></ul></details>
  </header>
  <div class="progress"><span>Programme progress</span><span class="ds-num">{nd} done &middot; {npart} partial &middot; {nn} not started</span><div class="track">{track}</div></div>
  <div class="phases">{phases}</div>

  <h3 class="ds-h2">Top open issues</h3>
  <div class="scroll">
    <table class="ds-table" id="issues">
      <thead><tr><th>#</th><th>Issue</th><th>Owner</th><th>Claim / source</th><th>Status</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>

  <h3 class="ds-h2" id="tests">What needs physical tests</h3>
  <p class="use">Nothing is VERIFIED: no part has been bought, weighed or flown. Each row names the test that closes it.</p>
  <div class="scroll"><table class="ds-table"><thead><tr><th>Item</th><th>State</th><th>Closes with</th></tr></thead><tbody>{trows}</tbody></table></div>
  <span class="ds-source">review/QP-4/BOARD.md s4, s6.2 &middot; review/QP-5/ARMS.md s7 &middot; qp/A/proofs/claims_a0_base.py (T-A-* tests)</span>
  <h3 class="ds-h2" id="next">Next steps: decisions only humans can make</h3>
  <div class="scroll wide"><table class="ds-table"><thead><tr><th>Decision</th><th>What and why</th><th>Who</th><th>By</th></tr></thead><tbody>{drows}</tbody></table></div>
  <span class="ds-source">qp/README.md "Before the main order" &middot; review/QP-4/BOARD.md &middot; params/CHANGE-LOG.md D-182 to D-312 &middot; regenerated by site/sync_status_a.py</span>

  <h3 class="ds-h2" id="status-key">Status key</h3>
  <p class="use">The words used on every page and in the 3-D explorer. A word always accompanies its colour. Wording follows redesign/design-system/README.md (rule 3).</p>
  <dl class="key">
    <div><dt><span class="ds-badge" data-status="PROPOSED">PROPOSED</span></dt><dd>Chosen by the team, not yet modelled. Shown as plain grey text, since most items are here.</dd></div>
    <div><dt><span class="ds-badge" data-status="MODELLED">MODELLED</span></dt><dd>Computed in CAD, a calculation or a simulation. Not measured.</dd></div>
    <div><dt><span class="ds-badge" data-status="CHECKED">CHECKED</span></dt><dd>Passed a stated check or gate (collision, assembly, SITL, reviewer). Not measured on hardware.</dd></div>
    <div><dt><span class="ds-badge" data-status="UNVERIFIED">UNVERIFIED</span></dt><dd>Stated but not yet checked against a source or test.</dd></div>
    <div><dt><span class="ds-badge" data-status="VERIFIED">VERIFIED</span></dt><dd>Measured on built hardware. Nothing is verified yet.</dd></div>
    <div><dt><span class="ds-badge" data-status="FAIL">FAIL</span></dt><dd>A negative margin against its limit.</dd></div>
    <div><dt><span class="ds-tag">EST</span></dt><dd>An estimate, not a measurement or a vendor figure.</dd></div>
    <div><dt><span class="ds-tag">V / U</span></dt><dd>In the BOM: V = price read on the vendor page; U = unverified price.</dd></div>
    <div><dt><span class="ds-tag">DONE / PARTIAL / NOT STARTED</span></dt><dd>Programme phase: the round delivered, delivered in part, or not begun. Done does not mean verified.</dd></div>
  </dl>
</section>'''

s = open(APP, encoding="utf-8").read()
a = s.index('<section class="view" id="status" hidden>')
i = s.index('<section class="c" id="ov-status">', a)
j = s.index('</section>\n\n  </div>\n</section>', i) + len('</section>')
assert j < s.index('<section class="view" id="bom" hidden>')
open(APP, "w", encoding="utf-8").write(s[:i] + NEW + s[j:])
print(f"Status tab: {nd} done, {npart} partial, {nn} not started; {len(ISSUES)} issues, {len(TESTS)} tests, {len(DECISIONS)} decisions")
