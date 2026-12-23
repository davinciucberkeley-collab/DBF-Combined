"""Concept A proof chain, part 1: mass, CG, thrust-to-weight, transition window, mission, stall, wind, yaw, roll.

Calculations re-compute from params-A.json (prop_a.py / mission_gate_a.py arithmetic, parameterised). Results that only a heavy
simulation produces (SITL roll rate, wind lean, motor peak) are read from the stored report through a `read_value` calculation:
the value is a parameter whose source is that report; nothing is re-run.
Run via run_all.py (or: python -I claims_a1_flight.py).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "proofs"))     # redesign/proofs
import proofkit as pk  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from claimhelp_a import make_stored, pin, read_value  # noqa: E402,F401

kit = pk.Kit(__file__, params=["../params-A.json"], out="claims.a1_flight.json")


stored = make_stored(kit)


# ================================================================ propulsion model (prop_a.py, parameterised)
def _prop(tab, n):
    ks = sorted(tab, key=lambda r: r[0])
    n = max(ks[0][0], min(ks[-1][0], n))
    for a, b in zip(ks, ks[1:]):
        if a[0] <= n <= b[0]:
            f = (n - a[0]) / (b[0] - a[0])
            return a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])


def _run(tab, kv, rm, i0, vm):
    """motor terminal voltage -> (rpm, I, thrust N, shaft W)"""
    kt = 60 / (2 * math.pi * kv)
    lo, hi = 3000.0, 14000.0                 # the vendor table runs to 14,000 rpm
    for _ in range(60):
        n = (lo + hi) / 2
        th, pw = _prop(tab, n)
        q = pw / (n * 2 * math.pi / 60)
        v = n / kv + (q / kt + i0) * rm
        lo, hi = (n, hi) if v < vm else (lo, n)
    n = (lo + hi) / 2
    th, pw = _prop(tab, n)
    q = pw / (n * 2 * math.pi / 60)
    return n, q / kt + i0, th, pw


def _full(tab, kv, rm, i0, rp, vrest, duty):
    """four motors saturated at `duty`, pack drop through rp"""
    lo, hi = 3.0, vrest
    for _ in range(50):
        vb = (lo + hi) / 2
        i = _run(tab, kv, rm, i0, vb * duty)[1]
        lo, hi = (vb, hi) if vrest - 4 * i * rp > vb else (lo, vb)
    return _run(tab, kv, rm, i0, vb * duty) + (vb,)


def _hover(tab, kv, rm, i0, m, der, cant, dl, eff, cm, g):
    """(gf per motor, rpm, A per motor, motor W, pack W incl. margins, pack A, motor volts)"""
    t = m * g / (4 * math.cos(math.radians(cant)) * dl) / der
    lo, hi = 3.0, 16.0
    for _ in range(60):
        vm = (lo + hi) / 2
        lo, hi = (vm, hi) if _run(tab, kv, rm, i0, vm)[2] < t else (lo, vm)
    n, i, th, pw = _run(tab, kv, rm, i0, vm)
    pin_ = vm * i / eff * cm
    return t * der / g * 1000, n, i, vm * i, 4 * pin_, 4 * pin_ / 14.8, vm


PROP = pin("prop", "apc_table", "kv", "rm_ohm", "i0_a", "rp_ohm", "derate", "cant_deg", "download", "hot_sag", "spin_cap", "v_limit", "v_fresh", "v_sag_rest")


# ================================================================ mass
@kit.calc("CALC-A-MASS-PRED", equation="m = basic_CAD x growth_factor / (1 - overrun_frac)   (overrun = overrun_frac x predicted mass; AM-230, D-286)",
          inputs={"basic": "P:mass.basic_cad_kg", "gf": "P:mass.growth_factor", "over": "P:mass.overrun_frac"},
          units={"basic": "kg"}, output="m_kg")
def mass_pred(basic, gf, over):
    # AM-230 / D-286: the build-overrun allowance is a fraction of the PREDICTED mass (self-consistent: m = m_base + over x m).
    return basic * gf / (1 - over)


# AM-071 (AM-070 audit M-9): CALC-A-MASS-ITEM / CL-A-MASS-ITEM retired: the itemised roll-up (mission_gate_a.py items, 2026-11-19, Tattu 2300) read 1.447 kg against the
# 1.881 kg CAD prediction, so it no longer checked anything; CL-A-MASS-PRED (CAD part table x growth) is the one mass prediction (A-D6).


@kit.calc("CALC-A-CUTS", equation="X = cuts - (target - m_pred) / growth_factor   (grams of the EST cuts that must be real)",
          inputs={"cuts": "P:mass.est_cuts_g", "target": "P:req.mass_target_kg", "m": "CL-A-MASS-PRED", "gf": "P:mass.growth_factor"},
          units={"target": "kg", "m": "kg"}, assumes=["ASM-A-CUTS"], output="x_g")
def cuts_required(cuts, target, m, gf):
    return cuts - (target - m) * 1000 / gf


@kit.calc("CALC-A-STRUCT", equation="structure = wing + fins + feet + hardware + cage (CAD groups, with the EST cuts)",
          inputs={"g": "P:mass.structure_groups_g"}, output="g")
def structure_mass(g):
    return sum(g)


kit.claim("CL-A-MASS-PRED", "Predicted take-off mass against the 20 kg team carry figure (AM-103)", calc="CALC-A-MASS-PRED", output="m_kg", unit="kg",
          limit=("<=", "P:req.mass_carry_kg"), verifies=["A-D3"], parts=["WNG-001", "WNG-002", "PWR-001", "CGE-001", "FIN-001-R", "FIN-001-L"],
          how="Weigh-in (T-A-WEIGH): weigh foam, printed parts and epoxy first, then the aircraft with pack. AM-103 / D-273: mass is not a design target; the aircraft must fly at its real mass (CL-A-MASS-GATE-ROOM, CL-A-TW-*-PRED, CL-A-STALL-PRED, CL-A-CRUISE-AVAIL) and stay carryable (team figure about 20 kg, user cap 25 kg).",
          note="INFORMATIONAL: the 20 kg limit is far away; the mass checks that bind are CL-A-MASS-GATE-ROOM (flyable mass), CL-A-STALL-PRED and CL-A-CRUISE-AVAIL. Kept because other claims reference the predicted mass.")
kit.claim("CL-A-MASS-GATE-ROOM", "Predicted mass against the flyable mass (largest mass with a +-5 % transition window, spin cap)", calc="CALC-A-MASS-PRED", output="m_kg", unit="kg",
          limit=("<=", "CL-A-WINDOW-MASS"), verifies=["A-P1"],
          how="As-built weigh-in against the window mass, then the C3 pitch-over at the as-weighed mass (T-A-C3-PITCHOVER); bench TP-1 thrust replaces the 0.93 derate.",
          note="The limit is physical: the largest mass that keeps the +-5 % transition entry window (A-P3; D-273, AM-103).")
kit.claim("CL-A-MASS-USER", "Predicted mass against the 25 kg user cap", calc="CALC-A-MASS-PRED", output="m_kg", unit="kg",
          limit=("<=", "P:req.mass_user_max_kg"), verifies=["A-U5"], how="Weigh-in.")
# D-273 (AM-103): CL-A-CUTS-REQUIRED retired: it counted the EST cuts needed to reach the 1.470 kg target, which no longer exists. CALC-A-CUTS kept for the record.
kit.claim("CL-A-STRUCT-MASS", "Structure mass (CAD groups, with the EST cuts)", calc="CALC-A-STRUCT", output="g", unit="g",
          limit=("<=", "P:req.structure_ceiling_g"), verifies=["A-D3"], assumes=["ASM-A-CUTS"],
          how="Weigh the airframe groups (wing, fins, feet, hardware, cage); ceiling 494 g, about 521 g without the cuts (FIXES2 s4).")


# ================================================================ CG, static margin
@kit.calc("CALC-A-CG-TRIM", equation="ends = CG - m_pack x trim_fwd / m_basic, CG + m_pack x trim / m_basic", inputs={"cg": "P:mass.cg_x_mm", "pack": "P:mass.pack_g", "trim": "P:mass.pack_trim_mm", "trim_fwd": "P:mass.pack_trim_fwd_mm",
                                                                                                "basic": "P:mass.basic_cad_kg"}, units={"cg": "mm", "basic": "kg"})
def cg_trim(cg, pack, trim, trim_fwd, basic):
    s = pack * trim / (basic * 1000)
    sf = pack * trim_fwd / (basic * 1000)
    return {"shift_mm": s, "fwd_mm": cg - sf, "aft_mm": cg + s}


@kit.calc("CALC-A-SM", equation="SM = (NP - CG_aft) / chord x 100, CG_aft = CG with the pack at the aft end of its travel", inputs={"np": "ASM-A-NP", "cg": "CL-A-CG-TRIM-AFT", "c": "P:cg.chord_mm"}, units={"cg": "mm", "c": "mm"},
          assumes=["ASM-A-NP"], output="sm_pct")
def static_margin(np, cg, c):
    return (np - cg) / c * 100


@kit.calc("CALC-A-CG-ADDED", equation="added mass = m_pred - m_basic (growth + build overrun). Its centre x puts the CG on a limit when x = (limit x m_pred - m_basic x CG_basic) / (m_pred - m_basic); "
          "CG_basic with the pack at its aft stop (lo_mm, hi_mm) or at its forward stop (hi_moved_mm)",
          inputs={"basic": "P:mass.basic_cad_kg", "m": "CL-A-MASS-PRED", "cg_aft": "CL-A-CG-TRIM-AFT", "cg_fwd": "CL-A-CG-TRIM-FWD", "lo": "P:req.cg_fly_fwd_mm", "hi": "P:req.cg_hard_aft_mm"},
          units={"basic": "kg", "m": "kg", "cg_aft": "mm", "cg_fwd": "mm"})
def cg_added_mass(basic, m, cg_aft, cg_fwd, lo, hi):
    add = m - basic
    x = lambda limit, cg: (limit * m - basic * cg) / add
    return {"added_kg": add, "lo_mm": x(lo, cg_aft), "hi_mm": x(hi, cg_aft), "hi_moved_mm": x(hi, cg_fwd)}


stored("CL-A-CG", "CG aft of the leading edge, CAD as drawn", "P:mass.cg_x_mm", "mm", limit=(">=", "P:req.cg_lo_mm"), verifies=["A-P4"],
       parts=["PWR-001", "CGE-008", "WNG-001", "WNG-002"], how="Weigh and balance after every build stage that adds mass; pack where the balance reads 26 to 30.35 mm (TEST-PLAN-O4B.md Flight settings).",
       equation="CG from sitl/cad_mass.json (CAD centroids of every part); read, not recomputed")
stored("CL-A-CG-HI", "CG aft limit of the design band", "P:mass.cg_x_mm", "mm", limit=("<=", "P:req.cg_hi_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"],
       how="Balance of the built aircraft. Band 19 to 30.35 mm; hard aft limit 30.75 mm = lowest neutral-point estimate 43.0 mm less 5 % of the 245 mm chord (D-280). The neutral point is unmeasured: TP-11 trim gradient.", equation="CG from sitl/cad_mass.json; read, not recomputed")
kit.claim("CL-A-CG-TRIM-AFT", "CG at the aft end of the pack trim travel", calc="CALC-A-CG-TRIM", output="aft_mm", unit="mm",
          limit=("<=", "P:req.cg_hard_aft_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"], how="Slide the pack to the aft slot stop and re-measure CG (M5).")
kit.claim("CL-A-CG-TRIM-FWD", "CG at the forward end of the pack trim travel", calc="CALC-A-CG-TRIM", output="fwd_mm", unit="mm",
          limit=(">=", "P:req.cg_lo_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"], how="Slide the pack to the forward slot stop and re-measure CG (M5).")
kit.claim("CL-A-SM", "Static margin at the flying CG (pack at the aft end of its travel)", calc="CALC-A-SM", output="sm_pct", unit="% chord", limit=(">=", "P:req.sm_min_pct"), verifies=["A-P4"],
          assumes=["ASM-A-NP"], parts=["WNG-001", "PWR-001"], how="At the lowest neutral-point estimate, 43.0 mm, the same CG gives (43.0 - 27.51) / 245 = 6.3 %. The neutral point is measured by the trim gradient (TP-11).")
kit.claim("CL-A-CG-ADDED-LO", "Added mass (growth and build overrun): forward edge for its centre, pack at the aft stop", calc="CALC-A-CG-ADDED", output="lo_mm", unit="mm",
          parts=["PWR-001", "CGE-008"], how="Weigh and balance after every build stage that adds mass; pack where the balance reads 26 to 30.35 mm (TEST-PLAN-O4B.md Flight settings). Added mass centred ahead of this edge puts the CG forward of 26 mm with no pack travel left: ballast in the fin tubes. The shop rule in TEST-PLAN-O4B.md is tighter: it is rounded inward and uses the 30.35 mm operating limit.",
          note="Information, no limit: where the added mass will sit is not known, the weigh-and-balance gate is the test.")
kit.claim("CL-A-CG-ADDED-HI", "Added mass (growth and build overrun): aft edge for its centre, pack moved to the forward stop", calc="CALC-A-CG-ADDED", output="hi_moved_mm", unit="mm",
          parts=["PWR-001", "CGE-008"], how="Weigh and balance after every build stage that adds mass; pack where the balance reads 26 to 30.35 mm (TEST-PLAN-O4B.md Flight settings). This edge uses the 30.75 mm hard limit. The shop rule in TEST-PLAN-O4B.md is tighter: it is rounded inward and uses the 30.35 mm operating limit. With the pack left at the aft stop the aft edge is hi_mm of the same calculation, about 51 mm. Growth on the made wing, fin and foot parts alone sits at about 149 mm (double-check V1, E1-5): the pack cannot correct that.",
          note="Information, no limit: where the added mass will sit is not known, the weigh-and-balance gate is the test.")
stored("CL-A-CG-LATERAL", "Lateral CG offset (CAD)", "P:mass.cg_y_mm", "mm", limit=("<=", "P:req.cg_lateral_max_mm"), verifies=["A-P4"],
       how="Hang the built aircraft on its spar centre; lateral CG <= 5 mm.", equation="cg_y from sitl/cad_mass.json; read, not recomputed")


# ================================================================ thrust-to-weight and the transition window (mission_gate_a.py)
CAP_FLOOR = 0.90   # Q_M_SPIN_MAX documented range 0.9-1.0 (spin_cap.lua CAP_FLOOR)

def sched_cap(v_limit, v_rest):
    """D-277: duty cap written by sitl/lua/spin_cap.lua = clamp(V_limit / V_rest, CAP_FLOOR, 1.0), V_rest the resting pack voltage."""
    return max(CAP_FLOOR, min(1.0, v_limit / v_rest))


def _tw(tab, kv, rm, i0, rp, der, cant, hot, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, m, static=False):
    th = {}
    for tag, vr in (("fresh", v_fresh), ("sag", v_sag_rest)):
        for duty in (1.0, spin_cap if static else sched_cap(v_limit, vr)):   # D-277: the Lua schedule per pack state (the static spin_cap is only the script-stopped fallback)
            t_ = _full(tab, kv, rm, i0, rp, vr, duty)[2]
            th[(tag, duty)] = 4 * t_ / g * 1000 * (hot if tag == "sag" else 1.0) * der * math.cos(math.radians(cant))
    cf, cs = sched_cap(v_limit, v_fresh), sched_cap(v_limit, v_sag_rest)
    if static: cf = cs = spin_cap   # script not running: the static A.param cap at both states
    r = {k: v / (m * 1000) for k, v in th.items()}
    win = lambda tw: 100 * (hi_frac * tw - lo) / (hi_frac * tw + lo)
    return {"fresh_cap": r[("fresh", cf)], "sag_cap": r[("sag", cs)], "fresh_unc": r[("fresh", 1.0)], "sag_unc": r[("sag", 1.0)],
            "window_cap_pct": win(r[("sag", cs)]), "window_unc_pct": win(r[("sag", 1.0)]), "sag_cap_gf": th[("sag", cs)]}


TW_IN = dict(**PROP, g="P:env.g_ms2", lo="P:req.entry_low_w", hi_frac="P:req.entry_high_frac")
def tw_at(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, m):
    return _tw(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, m)


kit.calc("CALC-A-TW-PRED", equation="T/W = 4 T(duty) cos(cant) x derate x hot / (m g), prop_a.py model, at the predicted mass; window = (0.80 TWsag - 1.33)/(0.80 TWsag + 1.33)", inputs=dict(TW_IN, m="CL-A-MASS-PRED"), units={"m": "kg"})(tw_at)

TW_HOW = "Bench thrust stand (M1): per-motor thrust at the 0.94 spin cap on a fresh and a sagged pack (bench_analysis.py); model uses APC static data x 0.93 derate (a guess until M1)."
kit.claim("CL-A-TW-FRESH-PRED", "Hover T/W fresh at the predicted mass (spin cap)", calc="CALC-A-TW-PRED", output="fresh_cap", unit="-",
          limit=(">=", "P:req.tw_fresh_min"), verifies=["A-P1", "A-P2"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"], how=TW_HOW)
kit.claim("CL-A-TW-SAG-PRED", "Hover T/W sagged pack at the predicted mass (spin cap)", calc="CALC-A-TW-PRED", output="sag_cap", unit="-",
          limit=(">=", "P:req.tw_sag_min"), verifies=["A-P1", "A-P2"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL", "PWR-001"], how=TW_HOW)
kit.claim("CL-A-WINDOW-PRED", "Transition entry window at the predicted mass (spin cap)", calc="CALC-A-TW-PRED", output="window_cap_pct", unit="%",
          limit=(">=", "P:req.window_min_pct"), verifies=["A-P3"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
          how="Thrust limits only (1.33 W low, 0.80 x T/W sag high). Under the 110 m altitude fence only about +-2.8 % is usable from a 50 m start, which FAILS 5 % (V4 M1); waits for decisions D8 / D9. C3 time-domain pitch-over run at the as-weighed mass (T-A-C3-PITCHOVER).")
@kit.calc("CALC-A-WINDOW-MASS", equation="D-277: duty cap per pack state = clamp(V_limit / V_rest, 0.90, 1.0) (Lua spin_cap.lua), 1.0 at the sagged state; m_max = 0.93-derated sag thrust (spin cap) x 0.80 / (1.33 (1+w)/(1-w)), w = 5 %",
          inputs=dict(PROP, g="P:env.g_ms2", lo="P:req.entry_low_w", hi_frac="P:req.entry_high_frac", w="P:req.window_min_pct"), output="m_kg")
def window_mass(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, w):
    th = _tw(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, 1.0)["sag_cap_gf"]
    w = w / 100
    return th * hi_frac / (lo * (1 + w) / (1 - w)) / 1000


@kit.calc("CALC-A-WINDOW-MASS-STATIC", equation="same as CALC-A-WINDOW-MASS with the static A.param cap (Q_M_SPIN_MAX 0.94) at both pack states: the state if spin_cap.lua is not running (information)",
          inputs=dict(PROP, g="P:env.g_ms2", lo="P:req.entry_low_w", hi_frac="P:req.entry_high_frac", w="P:req.window_min_pct"), output="m_kg")
def window_mass_static(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, w):
    th = _tw(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, g, lo, hi_frac, 1.0, static=True)["sag_cap_gf"]
    w = w / 100
    return th * hi_frac / (lo * (1 + w) / (1 - w)) / 1000


kit.claim("CL-A-WINDOW-MASS-STATIC", "Largest mass with a +-5 % window with the STATIC cap 0.94 (script not running; information, D-277)", calc="CALC-A-WINDOW-MASS-STATIC", output="m_kg", unit="kg",
          how="If spin_cap.lua is not running (GCS text absent) the thrust-window numbers of the schedule do not apply and this static-cap window does (1.971 kg nominal; since D-286 the predicted mass is 1.979 kg, 0.4 % above it): fly only with the script confirmed loaded, or accept this smaller window.",
          note="INFORMATIONAL, no limit stated (T-141 review M-4): the fallback state of the Lua schedule; compare CL-A-MASS-PRED.")

kit.claim("CL-A-WINDOW-MASS", "Largest mass with a +-5 % window (spin cap)", calc="CALC-A-WINDOW-MASS", output="m_kg", unit="kg",
          limit=(">=", "CL-A-MASS-PRED"), verifies=["A-P3"], how="Bench TP-1 thrust replaces the 0.93 derate; the weighed mass is compared with this number.")


# ================================================================ motor current, ESC
def _one_motor(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_fresh, g, m, duty):   # spin_cap unused (kept for the signature); v_fresh = the resting voltage of the state
    ih = _hover(apc_table, kv, rm_ohm, i0_a, m, 1.0, cant_deg, download, 0.98, 1.10, g)
    vb = v_fresh
    for _ in range(30):
        n, i = _run(apc_table, kv, rm_ohm, i0_a, vb * duty)[:2]
        ipack = i * duty + 3 * ih[2] * ih[6] / vb
        vb = v_fresh - rp_ohm * ipack
    return i, n


MOT_IN = dict(**pin("prop", "apc_table", "kv", "rm_ohm", "i0_a", "rp_ohm", "derate", "cant_deg", "download", "spin_cap", "v_limit", "v_fresh", "v_sag_rest"), g="P:env.g_ms2",
              m="P:prop.hover_mass_ref_kg")
@kit.calc("CALC-A-MOTOR-I", equation="D-277: phase current and rpm of one motor at the scheduled duty cap clamp(V_limit / V_rest, 0.90, 1.0) with the other three at hover, 1.50 kg, MAXIMUM over resting pack voltages 12.0 V to v_fresh in 0.1 V steps (prop_a.py one_motor model)",
          inputs=dict(MOT_IN), units={"m": "kg"})
def motor_current_capped(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_limit, v_fresh, v_sag_rest, g, m):
    vs = [v_fresh] + [round(12.0 + 0.1 * k, 1) for k in range(int(round((v_fresh - 12.0) / 0.1)) + 1)]
    best_i, best_n, at_i, at_n = 0.0, 0.0, None, None
    ist, nst = _one_motor(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_fresh, g, m, spin_cap)   # fallback: script not running, static cap on a fresh pack
    best_i, best_n, at_i, at_n = ist, nst, v_fresh, v_fresh   # the static-cap case is on a fresh pack; outputs stay numeric (hangar claims schema, T-147); static_cap_governs_* says whether that case set the maximum
    st_i = st_n = 1.0
    for v in vs:
        i, n = _one_motor(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v, g, m, sched_cap(v_limit, v))
        if i > best_i: best_i, at_i, st_i = i, v, 0.0
        if n > best_n: best_n, at_n, st_n = n, v, 0.0
    return {"i_a": best_i, "rpm": best_n, "v_at_max_i": at_i, "v_at_max_rpm": at_n, "static_cap_governs_i": st_i, "static_cap_governs_rpm": st_n}


@kit.calc("CALC-A-ESC-REQ", equation="I_req = 1.25 x peak one-motor current with no cap (full duty, three at hover, 1.50 kg, fresh)",
          inputs=dict(MOT_IN, factor="P:req.connector_factor"), units={"m": "kg"}, output="i_a")
def esc_required(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_limit, v_fresh, v_sag_rest, g, m, factor):
    return factor * _one_motor(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_fresh, g, m, 1.0)[0]


kit.claim("CL-A-MOTOR-I", "One motor at the scheduled spin cap (Lua, D-277; 1.0 on a sagged pack), winding current, worst resting voltage", calc="CALC-A-MOTOR-I", output="i_a", unit="A",
          limit=("<=", "P:req.motor_rating_a"), verifies=["A-P16"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL", "PRP-003"],
          how="TP-1: one motor alone draws about 15.7 A on the sagged pack at 94 % and 18.8 A on the fresh pack at 93 % (model, EST); limit 24.94 A, motor base stop at 55 C. The value here has the other three motors at hover.")
kit.claim("CL-A-PROP-RPM", "One motor at the scheduled spin cap (D-277), worst resting pack voltage: prop rpm", calc="CALC-A-MOTOR-I", output="rpm", unit="rpm",
          limit=("<=", "P:req.prop_rpm_max"), verifies=["A-P16"], parts=["PRP-002-UR", "PRP-002-UL", "PRP-002-LR", "PRP-002-LL"],
          how="TP-1 / TP-2: rpm by audio FFT at a fresh pack (duty 0.94) and at a sagged pack (scheduled duty 1.0) <= 11,667 (APC MR limit 105,000 / 9 in); the claim is the maximum over resting voltages 12.0-16.8 V in the model (D-277: script 11,433 at 16.8 V with the 2 % margin, static fallback 11,524, judged at the worst of the two).",
          note="Without a cap the case is about 12,290 rpm (EST), over the APC limit.")
kit.claim("CL-A-ESC-I", "ESC channel and connector current required (1.25 x uncapped peak)", calc="CALC-A-ESC-REQ", output="i_a", unit="A",
          limit=("<=", "P:req.esc_rating_a"), verifies=["A-P16"], parts=["PRP-003"], how="Compare the SpeedyBee BLS 35A Mini V2 page (35 A continuous per channel) with 1.25 x the one-motor current at full duty.")


@kit.calc("CALC-A-WIRE-BATT", equation="hover: I = P_hover / (V_rest - R_pack I) at the sagged pack, P_hover incl. x 1.10 control margin and ESC 0.98; peak: I = max over the resting voltage of 4 x duty x I_motor / 0.98, all four motors at the cap "
          "(Lua schedule, or static 0.94 on a fresh pack); drop = I rho L / A; adiabatic rise = (I / A)^2 rho t / (density x c)",
          inputs=dict(**PROP, eff="P:prop.esc_eff", cm="P:prop.ctrl_margin", g="P:env.g_ms2", m="CL-A-MASS-PRED", area="P:prop.wire12_area_mm2", loop="P:prop.wire12_loop_m", rho="P:prop.cu_rho_ohm_m",
                      dens="P:prop.cu_dens_kgm3", cp="P:prop.cu_cp_jkgk", t_s="P:prop.wire_peak_s"), units={"m": "kg"})
def battery_wire(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, hot_sag, spin_cap, v_limit, v_fresh, v_sag_rest, eff, cm, g, m, area, loop, rho, dens, cp, t_s):
    w = _hover(apc_table, kv, rm_ohm, i0_a, m, derate, cant_deg, download, eff, cm, g)[4]
    i_h = w / v_sag_rest
    for _ in range(40):
        i_h = w / (v_sag_rest - rp_ohm * i_h)
    states = [(v_fresh, spin_cap), (v_limit, 1.0)] + [(v, sched_cap(v_limit, v)) for v in [v_fresh] + [round(12.0 + 0.2 * k, 1) for k in range(int(round((v_fresh - 12.0) / 0.2)))]]
    peak, v_pk = max((4 * d * _full(apc_table, kv, rm_ohm, i0_a, rp_ohm, v, d)[1] / eff, v) for v, d in states)
    a = area * 1e-6
    return {"hover_a": i_h, "peak_a": peak, "v_at_peak": v_pk, "drop_v": peak * rho * loop / a, "rise_k": (peak / a) ** 2 * rho * t_s / (dens * cp)}


WIRE_PARTS = ["PWR-001", "HRN-002", "AVN-002", "PRP-003"]
kit.claim("CL-A-WIRE-BATT-HOVER", "Main battery wire (12 AWG, E-HRN-12 / E-HRN-15), steady hover current on the sagged pack", calc="CALC-A-WIRE-BATT", output="hover_a", unit="A",
          limit=("<=", "P:req.wire12_steady_a"), verifies=["A-P16"], parts=WIRE_PARTS,
          how="TP-2: battery current logged against the WM150 at 10, 30 and 60 A; the hover current is read from the tethered-hover log.")
kit.claim("CL-A-WIRE-BATT-PEAK", "Main battery wire (12 AWG, E-HRN-12 / E-HRN-15), highest current with all four motors at the spin cap", calc="CALC-A-WIRE-BATT", output="peak_a", unit="A",
          parts=WIRE_PARTS, how="TP-2: the 72 A run (Q_M_BAT_CURR_MAX 72).",
          note="Information, no limit. This peak is above the 44 A steady rating of the wire, and no short-time rating was found. The same calculation gives the voltage drop (drop_v, about 0.2 V) and the temperature rise with no heat loss over a stated 10 s (rise_k, about 19 K).")


# ================================================================ mission: cruise time, energy to BATT_LOW, fence
@kit.calc("CALC-A-CRUISE-NEED", equation="R = V^2 / (g tan(bank)); lap = 2 L_ref + 2 pi R; need = settle + (laps + go-around + run-in) x lap / V",
          inputs={"v": "P:mission.cruise_ms", "g": "P:env.g_ms2", "bank": "P:mission.bank_deg", "leg": "P:mission.leg_ref_m", "settle": "P:mission.settle_s",
                  "laps": "P:mission.laps", "ga": "P:mission.goaround_laps", "runin": "P:mission.runin_laps"})
def cruise_need(v, g, bank, leg, settle, laps, ga, runin):
    r = v * v / (g * math.tan(math.radians(bank)))
    tl = (2 * leg + 2 * math.pi * r) / v
    return {"need_s": settle + (laps + ga + runin) * tl, "radius_m": r, "lap_s": tl}


@kit.calc("CALC-A-ENDURANCE", equation="t = (E_usable - E_hover - E_trans - E_climb) / P_cruise; E_usable = Ah x V x 0.90 x 0.80; hover and cruise power from the prop model and the (m / 1.37) scalings",
          inputs=dict(**pin("prop", "apc_table", "kv", "rm_ohm", "i0_a", "derate", "cant_deg", "download", "esc_eff", "ctrl_margin"), g="P:env.g_ms2", m="CL-A-MASS-PRED",
                      **pin("mission", "pack_ah", "pack_v", "floor_frac", "reserve_frac", "hover_s", "trans_wh_ref", "climb_wh_ref", "cruise_w_ref", "ref_mass_kg", "trans_exp", "cruise_exp")),
          units={"m": "kg"})
def endurance(apc_table, kv, rm_ohm, i0_a, derate, cant_deg, download, esc_eff, ctrl_margin, g, m, pack_ah, pack_v, floor_frac, reserve_frac, hover_s,
              trans_wh_ref, climb_wh_ref, cruise_w_ref, ref_mass_kg, trans_exp, cruise_exp):
    usable = pack_ah * pack_v * floor_frac * reserve_frac
    ph = _hover(apc_table, kv, rm_ohm, i0_a, m, derate, cant_deg, download, esc_eff, ctrl_margin, g)[4]
    eh, etr, ecl = ph * hover_s / 3600, trans_wh_ref * (m / ref_mass_kg) ** trans_exp, climb_wh_ref * (m / ref_mass_kg)
    pc = cruise_w_ref * (m / ref_mass_kg) ** cruise_exp
    return {"cruise_s": (usable - eh - etr - ecl) / pc * 3600, "usable_wh": usable, "hover_w": ph, "cruise_w": pc}


@kit.calc("CALC-A-FENCE", equation="bound = L/2 + R + run-out (any direction after cruise BATT_LOW)",
          inputs={"leg": "P:mission.leg_m", "r": "CL-A-CRUISE-RADIUS", "runout": "P:mission.runout_m"}, units={"r": "m"}, output="bound_m")
def fence_bound(leg, r, runout):
    return leg / 2 + r + runout


kit.claim("CL-A-CRUISE-NEED", "Cruise time the mission needs (300 m reference lap)", calc="CALC-A-CRUISE-NEED", output="need_s", unit="s",
          limit=("<=", 210.0), verifies=["A-D2"], how="Flight card 4b: settle 15 s, 2 laps, 1 go-around, run-in <= 1/2 lap at the cruise speed (18 m/s, D-255); requirement 3.5 min = 210 s (A-D2).",
          note="limit 210 s = the 3.5 min requirement of A-D2 / MISSION s2")
kit.claim("CL-A-CRUISE-RADIUS", "Turn radius at the cruise speed (18 m/s, D-255), 30 deg bank", calc="CALC-A-CRUISE-NEED", output="radius_m", unit="m", how="R = V^2 / (g tan 30) = 57.2 m at 18 m/s.")
kit.claim("CL-A-CRUISE-AVAIL", "Cruise time to BATT_LOW at the predicted mass", calc="CALC-A-ENDURANCE", output="cruise_s", unit="s",
          limit=(">=", "CL-A-CRUISE-NEED"), verifies=["A-D2"], parts=["PWR-001", "PRP-003"],
          how="Hover budget 141.7 s with a 15 s hold at 50 m (D-288, a flight-procedure limit, EST until flown). TP-1 replaces the 0.93 derate, then TP-20: cruise from the end of the climb to BATT_LOW >= 201.6 s on the 300 m reference lap (the flown 150 m course needs about 143 s), BATT_LOW at 790 mAh left of 2800. Power constants are EST (eta_p 0.26 x 0.76); the cruise drag waits for decision D1. With the double-check's middle drag the time is about 180 s and this claim FAILS (V1, E1-1).")
kit.claim("CL-A-FENCE", "Any-direction bound after a cruise BATT_LOW", calc="CALC-A-FENCE", output="bound_m", unit="m",
          limit=("<=", "P:req.fence_bound_m"), verifies=["A-P24"], how="Racetrack leg 150 m, FENCE_RADIUS 240. Run-out 94 m is EST. With the 110.2 m seen in one 4 m/s wind run the bound is 242.4 m and this claim FAILS; waits for decision D8.")


# ================================================================ stall
def stall(m, g, rho, s, cl, k):
    vs = math.sqrt(2 * m * g / (rho * s * cl))
    return {"vs_ms": vs, "k_vs_ms": k * vs}


# AM-147 (2026-12-09): registered on `stall` (same formula, same six inputs; only the mass input differs) so the exported
# calc names a function the hangar calc table has (`stall`); as a separate `stall_pred` function the hangar skipped the claim
# ("not registered", docs/audits/2026-12-08-hangar-reimport.md). No number changes.
stall_pred = kit.calc("CALC-A-STALL-PRED", title="stall pred", equation="1.3 Vs = 1.3 sqrt(2 m g / (rho S CLmax)) at the predicted mass; rho 1.20 (MISSION s1), g 9.807, S = P:mission.s_m2, the drawn planform with the fixed trailing-edge strips (0.2262 m2 at 0.95 m, D-278 / D-279), CLmax 0.75 EST", assumes=["ASM-A-CLMAX"],
          inputs={"m": "CL-A-MASS-PRED", "g": "P:env.g_ms2", "rho": "P:env.rho_kgm3", "s": "P:mission.s_m2", "cl": "ASM-A-CLMAX", "k": "P:req.cruise_ratio"},
          units={"m": "kg", "rho": "kg/m3", "s": "m2"})(stall)


kit.claim("CL-A-STALL-PRED", "1.3 x clean stall speed at the predicted take-off mass", calc="CALC-A-STALL-PRED", output="k_vs_ms", unit="m/s",
          limit=("<=", "P:mission.cruise_ms"), verifies=["A-P6"], assumes=["ASM-A-CLMAX"], parts=["WNG-001"],
          how="Thin: it fails from about +1 % mass. TP-11: the measured CLmax must be 0.746 or more at 1.9788 kg (0.768 at mass +3 %) to keep 1.3 Vs <= 18 m/s. UIUC section data suggest 0.75 to 0.91 for the wing (ASM-A-CLMAX).")


# ================================================================ hover yaw authority
@kit.calc("CALC-A-YAW", equation="authority = 0.201 x 1.2 x sin(17)/sin(14) + 1.2 Q   (cant term + 1.2 x rotor reaction), D184.md / bench_analysis.py",
          inputs=pin("yaw", "cant_term_ref_nm", "arm_factor", "cant_deg", "cant_ref_deg", "q_model_nmm", "q_gain"), units={"q_model_nmm": "N mm"}, output="n_m")
def yaw_authority(cant_term_ref_nm, arm_factor, cant_deg, cant_ref_deg, q_model_nmm, q_gain):
    return (cant_term_ref_nm * arm_factor * math.sin(math.radians(cant_deg)) / math.sin(math.radians(cant_ref_deg))
            + q_gain * q_model_nmm / 1000)


kit.claim("CL-A-YAW-MODEL", "Hover yaw authority (model) at +-0.10 throttle", calc="CALC-A-YAW", output="n_m", unit="N m",
          limit=(">=", "P:req.yaw_pass_nm"), verifies=["A-P7"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL", "CGE-002-A", "CGE-002-B"],
          how="TP-21: >= 0.35 N m passes; 0.30 to 0.35 lowers the wind limit; below 0.30 no free hover.",
          note="A size formula: it cannot see which way each motor leans. CL-A-CANT-YAW-SUM checks that.")
kit.claim("CL-A-YAW-R2", "Hover yaw authority (model) against the R2 floor", calc="CALC-A-YAW", output="n_m", unit="N m",
          limit=(">=", "P:req.yaw_r2_nm"), verifies=["A-P7"], how="TP-21; below 0.30 N m no free hover.")
stored("CL-A-YAW-Q", "Rotor reaction Q (model)", "P:yaw.q_model_nmm", "N mm", limit=(">=", "P:req.yaw_q_min_nmm"), verifies=["A-P7"],
       how="TP-21 measures the whole yaw authority; Q alone needs a torque cell on the thrust stand.", equation="Q from D184.md (model); read, not recomputed")


def highest(x):
    return max(x)


kit.calc("CALC-A-CANT-YAW-SUM", inputs={"x": "P:yaw.cant_yaw_err_m"}, output="err_m",
         equation="larger of two errors per newton of thrust: |sum over UR, UL, LR, LL of the yaw moment of the cant|, and the summed size of the cants that work against the reaction torque of their own propeller; from cad/amodel at every run of gen_params_a.py")(highest)
kit.claim("CL-A-CANT-YAW-SUM", "Motor cant: the four yaw moments cancel at equal thrust, and each motor leans with the reaction torque of its propeller (larger of the two errors, per newton)", calc="CALC-A-CANT-YAW-SUM", output="err_m", unit="m",
          limit=("<=", "P:req.cant_yaw_sum_max_m"), verifies=["A-P7"], parts=["CGE-003-UR", "CGE-003-UL", "CGE-003-LR", "CGE-003-LL"],
          how="Build steps of the four motor cups, props off: seen from above in hover the motor top leans counter-clockwise at UR and LL (clockwise propellers) and clockwise at UL and LR. TP-21 before the first hover.",
          note="With all four leaning the same way, or with all four reversed together, the error is 0.323 m per N and this claim FAILS (audit H1-1). It checks the CAD: a cup or propeller fitted wrong on the real aircraft is only seen by the build-step direction check and TP-21.")


# ================================================================ wind, SITL results read from the stored reports
stored("CL-A-WIND-LEAN", "Belly-on hover lean at 5 m/s (SITL max)", "P:sim.lean_belly_5ms_deg", "deg", limit=("<=", "P:req.lean_max_deg"), verifies=["A-P8"], parts=["WNG-001"],
       how="Tethered hover with the wing edge into the wind; the heading rule keeps the belly out of the wind above 3 m/s.",
       equation="D-286 round (mechanism/out/D286_sims/REPORT.md, 1.9788 kg, flying CG 27.53 mm): run D286_belly5, 5 m/s belly-on, 1 m/s turbulence; read, not re-run")
stored("CL-A-WIND-OUTPUT", "Longest time any motor is at or above 0.85 output, 4 m/s turbulence hover (SITL, 1.9788 kg)", "P:sim.wind_ge85_s", "s",
       limit=("<=", "P:req.motor_ge85_s_max"), verifies=["A-P8"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
       how="Log motor outputs in the tethered turbulence hover at <= 4 m/s mean: no motor above 0.85 for more than 0.5 s, none at full output.",
       note="Highest output in the 8 runs 0.802 (P:sim.wind_peak): reported, not a limit.",
       equation="D-286 round (mechanism/out/D286_sims/REPORT.md, 1.9788 kg, flying CG 27.53 mm): 8 hover-wind runs, 4 m/s + 1 m/s turbulence; read, not re-run")
stored("CL-A-WIND-CAP", "Time any motor is at the spin cap, 4 m/s turbulence hover (SITL, 1.9788 kg)", "P:sim.wind_cap_s", "s",
       limit=("<=", "P:req.motor_cap_s_max"), verifies=["A-P8"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
       how="Log motor outputs in the tethered turbulence hover: no sample at the cap.", equation="same 8 SITL runs; read, not re-run")
stored("CL-A-CNBETA", "Directional stability Cn_beta in cruise (18 m/s, CG 27.53 mm, 1.9788 kg; fins + wing + propeller estimate)", "P:sim.cn_beta", "1/rad", limit=(">=", "P:req.cn_beta_min"), verifies=["A-P15"], parts=["FIN-001-R", "FIN-001-L", "WNG-001"],
       how="First cruise sorties: read the yaw response to the TP-19 roll doublets (Dutch roll period about 0.76 s, damping 0.15 EST) from the IMU log.",
       equation="python -I sitl/latdir_a.py 18 27.53 0.3 1.9788: N_v from a_aero.airframe central differences, Cn_beta = N_v V / (q S b), plus -4 kp A_disc x_p / (S b) for the propellers, x_p from the propeller plane; read, not re-run")
stored("CL-A-TIPOVER", "Static tip-over angle on the fin tips", "P:sim.tipover_deg", "deg", limit=(">=", "P:req.tipover_min_deg"), verifies=["A-P9"],
       parts=["GER-001-UR", "GER-001-UL", "GER-001-LR", "GER-001-LL", "FIN-001-R", "FIN-001-L"], how="Tilt test of the built aircraft on its feet (CG 20-26 mm): tips over at >= 30 deg.",
       equation="SIZING-A s4 geometry (feet 0.36 m apart, CG 0.275 m above); read, not recomputed")


# ================================================================ roll, pitch use
stored("CL-A-ROLL-141", "Peak roll rate in SITL at cruise speed (RLL2SRV_RMAX 45, 1.9788 kg, EST)", "P:sim.roll_a1_peak_degs", "deg/s", limit=(">=", "P:req.roll_min_degs"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="Measure the roll rate on the first cruise (T-A-FIRST-CRUISE).",
       equation="D-286 round (mechanism/out/D286_sims/REPORT.md, 1.9788 kg, flying CG 27.53 mm): run D286_TU09_T074, peak roll rate after the gust start (roll_metric_d286.txt); read, not re-run")
stored("CL-A-ROLL-GATE", "Category B: time for a 60 deg bank change in SITL at cruise speed (D-255 definition, 1.9788 kg, EST)", "P:sim.roll_a1_bank_change_s", "s", limit=("<=", "P:req.roll_change_max_s"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="The pass rests on the D-255 definition (bank at the commanded reversal). Command to command the D-255 run gave 1.81 s, above 1.7 s (docs/audits/2026-11-24-review-D255.md). One sample. Measure on the first cruise (T-A-FIRST-CRUISE).", equation="D-286 round (mechanism/out/D286_sims/REPORT.md, 1.9788 kg, flying CG 27.53 mm): run D286_TU09_T074, time for the bank to fall 60 deg from its value at the commanded reversal; read, not re-run")


stored("CL-A-PITCH-USE", "Elevon pitch use in transition (share of the 15 deg basis; the 0.60 line is 9 deg)", "P:sim.pitch_use_15_worst", "-", limit=("<=", "P:req.pitch_use_max"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="First transition flight logs the elevon commands (TP-19: peak mean elevon <= 9 deg). The runs scatter by about 0.03 and the neutral point is an estimate; TP-11 measures the trim gradient. With the pack at the forward stop (not a flight position) RQ4 reaches 0.82.",
       equation="D-286 round (mechanism/out/D286_sims/REPORT.md, 1.9788 kg, flying CG 27.53 mm): transition runs Z5, Z5b, T074 / b / c, largest mean elevon / 15 deg (fwd_sum.py pitch_use_15); read, not re-run")


if __name__ == "__main__":
    kit.write()
