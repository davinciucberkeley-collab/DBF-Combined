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


def _root(f, lo, hi, tol):
    """x with f(x) = 0 for a rising f: false position with the Illinois step; the root stays bracketed. Outside the bracket: the nearer end."""
    flo, fhi = f(lo), f(hi)
    if flo >= 0 or fhi <= 0:
        return lo if flo >= 0 else hi
    side = 0
    for _ in range(100):
        x = (lo * fhi - hi * flo) / (fhi - flo)
        y = f(x)
        if abs(y) < tol: break
        if y < 0:
            lo, flo = x, y
            if side < 0: fhi /= 2
            side = -1
        else:
            hi, fhi = x, y
            if side > 0: flo /= 2
            side = 1
    return x


def _run(tab, kv, rm, i0, vm):
    """motor terminal voltage -> (rpm, I, thrust N, shaft W)"""
    kt = 60 / (2 * math.pi * kv)

    def amps(n):
        return _prop(tab, n)[1] / (n * 2 * math.pi / 60) / kt + i0
    n = _root(lambda n: n / kv + amps(n) * rm - vm, 3000.0, 14000.0, 1e-10)      # the vendor table runs to 14,000 rpm
    th, pw = _prop(tab, n)
    return n, amps(n), th, pw


def _full(tab, kv, rm, i0, rp, vrest, duty):
    """four motors saturated at `duty`, pack drop through rp"""
    vb = _root(lambda vb: vb - vrest + 4 * _run(tab, kv, rm, i0, vb * duty)[1] * rp, 3.0, vrest, 1e-9)
    return _run(tab, kv, rm, i0, vb * duty) + (vb,)


def _hover(tab, kv, rm, i0, m, der, cant, dl, eff, cm, g):
    """(gf per motor, rpm, A per motor, motor W, pack W incl. margins, pack A, motor volts)"""
    t = m * g / (4 * math.cos(math.radians(cant)) * dl) / der
    vm = _root(lambda vm: _run(tab, kv, rm, i0, vm)[2] - t, 3.0, 16.0, 1e-9)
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
kit.claim("CL-A-MASS-GATE-ROOM", "Predicted mass against the heaviest aircraft that flies the transition within every limit", calc="CALC-A-MASS-PRED", output="m_kg", unit="kg",
          limit=("<=", "CL-A-WINDOW-MASS"), verifies=["A-P1"],
          how="As-built weigh-in against the window mass, then the C3 pitch-over at the as-weighed mass (T-A-C3-PITCHOVER); bench TP-1 thrust replaces the 0.93 derate.",
          note="The limit is physical: the heaviest simulated aircraft that keeps every limit over the +-5 % entry window (A-P3; D-273, D-297). The predicted mass already holds 11.7 % growth and the 3.2 % build overrun.")
kit.claim("CL-A-MASS-USER", "Predicted mass against the 25 kg user cap", calc="CALC-A-MASS-PRED", output="m_kg", unit="kg",
          limit=("<=", "P:req.mass_user_max_kg"), verifies=["A-U5"], how="Weigh-in.")
# D-273 (AM-103): CL-A-CUTS-REQUIRED retired: it counted the EST cuts needed to reach the 1.470 kg target, which no longer exists. CALC-A-CUTS kept for the record.
kit.claim("CL-A-STRUCT-MASS", "Structure mass (CAD groups, with the EST cuts)", calc="CALC-A-STRUCT", output="g", unit="g",
          limit=("<=", "P:req.structure_ceiling_g"), verifies=["A-D3"], assumes=["ASM-A-CUTS"],
          how="Weigh the airframe groups (wing, fins, feet, hardware, cage); ceiling 494 g, about 521 g without the cuts (FIXES2 s4).")


# ================================================================ CG, static margin
@kit.calc("CALC-A-CG-TRIM", equation="ends = CG - m_pack x trim_fwd / m_basic, CG + m_pack x trim / m_basic; flying CG = CG + m_pack x fly / m_basic", inputs={"cg": "P:mass.cg_x_mm", "pack": "P:mass.pack_slide_g", "trim": "P:mass.pack_trim_mm", "fly": "P:mass.pack_trim_fly_mm", "trim_fwd": "P:mass.pack_trim_fwd_mm",
                                                                                                "basic": "P:mass.basic_cad_kg"}, units={"cg": "mm", "basic": "kg"})
def cg_trim(cg, pack, trim, fly, trim_fwd, basic):
    s = pack * trim / (basic * 1000)
    sf = pack * trim_fwd / (basic * 1000)
    return {"shift_mm": s, "fwd_mm": cg - sf, "aft_mm": cg + s, "fly_mm": cg + pack * fly / (basic * 1000)}


@kit.calc("CALC-A-SM", equation="SM = (NP - CG_fly) / chord x 100, CG_fly = CG with the pack where it is flown", inputs={"np": "ASM-A-NP", "cg": "CL-A-CG-FLY", "c": "P:cg.chord_mm"}, units={"cg": "mm", "c": "mm"},
          assumes=["ASM-A-NP"], output="sm_pct")
def static_margin(np, cg, c):
    return (np - cg) / c * 100


@kit.calc("CALC-A-CG-ADDED", equation="added mass = m_pred - m_basic (growth + build overrun). Its centre x puts the CG on a limit when x = (limit x m_pred - m_basic x CG_basic) / (m_pred - m_basic); "
          "CG_basic with the pack where it is flown (lo_fixed_mm, hi_fixed_mm), at its aft stop (lo_mm) or at its forward stop (hi_moved_mm)",
          inputs={"basic": "P:mass.basic_cad_kg", "m": "CL-A-MASS-PRED", "cg_fly": "CL-A-CG-FLY", "cg_aft": "CL-A-CG-TRIM-AFT", "cg_fwd": "CL-A-CG-TRIM-FWD", "lo": "P:req.cg_fly_fwd_mm", "hi": "P:req.cg_hard_aft_mm"},
          units={"basic": "kg", "m": "kg", "cg_fly": "mm", "cg_aft": "mm", "cg_fwd": "mm"})
def cg_added_mass(basic, m, cg_fly, cg_aft, cg_fwd, lo, hi):
    add = m - basic
    x = lambda limit, cg: (limit * m - basic * cg) / add
    return {"added_kg": add, "lo_mm": x(lo, cg_aft), "lo_fixed_mm": x(lo, cg_fly), "hi_fixed_mm": x(hi, cg_fly), "hi_moved_mm": x(hi, cg_fwd)}


stored("CL-A-CG", "CG aft of the leading edge, CAD as drawn", "P:mass.cg_x_mm", "mm", limit=(">=", "P:req.cg_lo_mm"), verifies=["A-P4"],
       parts=["PWR-001", "CGE-008", "WNG-001", "WNG-002"], how="Weigh and balance after every build stage that adds mass; pack where the balance reads 24 to 30.35 mm (TEST-PLAN-O4B.md Flight settings).",
       equation="CG from sitl/cad_mass.json (CAD centroids of every part); read, not recomputed")
stored("CL-A-CG-HI", "CG aft limit of the design band", "P:mass.cg_x_mm", "mm", limit=("<=", "P:req.cg_hi_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"],
       how="Balance of the built aircraft. Band 19 to 30.35 mm; hard aft limit 30.75 mm = lowest neutral-point estimate 43.0 mm less 5 % of the 245 mm chord (D-280). The neutral point is unmeasured: TP-11 trim gradient.", equation="CG from sitl/cad_mass.json; read, not recomputed")
kit.claim("CL-A-CG-TRIM-AFT", "CG at the aft end of the pack trim travel", calc="CALC-A-CG-TRIM", output="aft_mm", unit="mm",
          limit=("<=", "P:req.cg_hard_aft_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"], how="Slide the pack to the aft slot stop and re-measure CG (M5).")
kit.claim("CL-A-CG-TRIM-FWD", "CG at the forward end of the pack trim travel", calc="CALC-A-CG-TRIM", output="fwd_mm", unit="mm",
          limit=(">=", "P:req.cg_lo_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"], how="Slide the pack to the forward slot stop and re-measure CG (M5).")
kit.claim("CL-A-CG-FLY", "Flying CG (pack where it is flown), forward flying limit", calc="CALC-A-CG-TRIM", output="fly_mm", unit="mm",
          limit=(">=", "P:req.cg_fly_fwd_mm"), verifies=["A-P4"], parts=["PWR-001", "PWR-004", "CGE-008", "HRN-001"], how="Balance the finished aircraft and set the pack where it reads 24 to 30.35 mm; then cut the foam block to length (TEST-PLAN-O4B.md Flight settings).",
          note="New in D-292: until then no claim tested the forward limit, and the wire harness was one lump in the wrong place, which hid 1.9 mm (docs/audits/2026-12-24-harness-cg-check.md).")
kit.claim("CL-A-SM", "Static margin at the flying CG", calc="CALC-A-SM", output="sm_pct", unit="% chord", limit=(">=", "P:req.sm_min_pct"), verifies=["A-P4"],
          assumes=["ASM-A-NP"], parts=["WNG-001", "PWR-001"], how="At the lowest neutral-point estimate, 43.0 mm, the same CG gives about 6.3 % ((43.0 - flying CG) / 245). The neutral point is measured by the trim gradient (TP-11).")
kit.claim("CL-A-CG-ADDED-LO", "Added mass (growth and build overrun): forward edge for its centre, pack at the aft stop", calc="CALC-A-CG-ADDED", output="lo_mm", unit="mm",
          parts=["PWR-001", "CGE-008"], how="Weigh and balance after every build stage that adds mass; pack where the balance reads 24 to 30.35 mm (TEST-PLAN-O4B.md Flight settings). Added mass centred ahead of this edge puts the CG forward of 24.0 mm with no pack travel left: ballast in the fin tubes. The shop rule in TEST-PLAN-O4B.md is tighter: it is rounded inward and uses the 30.35 mm operating limit.",
          note="Information, no limit: where the added mass will sit is not known, the weigh-and-balance gate is the test.")
kit.claim("CL-A-CG-ADDED-HI", "Added mass (growth and build overrun): aft edge for its centre, pack moved to the forward stop", calc="CALC-A-CG-ADDED", output="hi_moved_mm", unit="mm",
          parts=["PWR-001", "CGE-008"], how="Weigh and balance after every build stage that adds mass; pack where the balance reads 24 to 30.35 mm (TEST-PLAN-O4B.md Flight settings). This edge uses the 30.75 mm hard limit. The shop rule in TEST-PLAN-O4B.md is tighter: it is rounded inward and uses the 30.35 mm operating limit. With the pack left where it is flown the aft edge is hi_fixed_mm of the same calculation. Growth on the made wing, fin and foot parts alone sits at about 149 mm (double-check V1, E1-5): the pack cannot correct that.",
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
          how="Thrust limits only (1.33 W low, 0.80 x T/W sag high): this sizing sets the flying mass limit. The throttle to fly comes from the simulated window, CL-A-WINDOW-WIND. C3 time-domain pitch-over run at the as-weighed mass (T-A-C3-PITCHOVER).")
@kit.calc("CALC-A-WINDOW-WIND", equation="half width of the simulated entry window = (hi - lo) / (hi + lo) x 100", inputs={"lo": "P:sim.entry_wind_lo_w", "hi": "P:sim.entry_wind_hi_w"}, output="pct")
def window_wind(lo, hi):
    return (hi - lo) / (hi + lo) * 100

kit.claim("CL-A-WINDOW-WIND", "Transition entry window at the wind limit of the flight card (2.0 m/s read at 2 m, growing with height), simulated with every flight limit met", calc="CALC-A-WINDOW-WIND", output="pct", unit="%",
          limit=(">=", "P:req.window_min_pct"), verifies=["A-P3"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
          how="The script sitl/lua/entry.lua sets the thrust at 1.37 x weight from the hover throttle it has just measured (D-307) and refuses a pack under 15.6 V at rest. Thrust stand: its factor to 1 % (entry_factor.py). First three transitions in still air: climb speed one second after the switch 2.5 to 3.0 m/s; the logs show the motor time at 0.85 output or more before the hand-over.",
          note="D-300, D-304, D-307. Lower end 1.30 x weight: below it the wing comes down stalled. Upper end 1.44, flown; at 1.46 one flight in ten has 0.75 s: above it motor 2 stays at 0.85 or more for longer than 0.5 s. Both flown in the last round at 1.981 and 2.02 kg with the wind from ahead and 20 deg to each side.")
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


# D-297 (T-370 to T-384, 2026-12-24): the two mass limits are flown figures. The thrust calculation above is kept as information: it was too kind (2.163 kg), because it puts the balance point in the centre, has no side wind,
#   and leaves out the steering share of one motor while the nose goes down.
@kit.calc("CALC-A-MASS-FLOWN", equation="heaviest simulated aircraft that keeps every limit in the whole entry window at the wind limit of the flight card", inputs={"m": "P:sim.mass_limit_fly_kg"}, output="m_kg")
def mass_flown(m):
    return m

@kit.calc("CALC-A-MASS-FLOWN-STATIC", equation="the same with the fixed motor cap 0.94", inputs={"m": "P:sim.mass_limit_static_kg"}, output="m_kg")
def mass_flown_static(m):
    return m

kit.claim("CL-A-WINDOW-MASS-THRUST", "Largest mass by total thrust alone (superseded by CL-A-WINDOW-MASS; information)", calc="CALC-A-WINDOW-MASS", output="m_kg", unit="kg",
          how="Not a flying limit. Bench TP-1 thrust replaces the 0.93 derate.", note="INFORMATIONAL (D-297): compares total thrust with weight only; no off-centre balance point, no side wind, no steering share.")
kit.claim("CL-A-WINDOW-MASS-STATIC", "Heaviest aircraft that flies the transition with the STATIC cap 0.94 (script not running; information, D-277, D-297)", calc="CALC-A-MASS-FLOWN-STATIC", output="m_kg", unit="kg",
          how="If spin_cap.lua is not running (GCS text absent) the thrust-window numbers of the schedule do not apply and this static-cap window does (flown in the simulator at 14.9 V at rest). Fly only with the script confirmed loaded.",
          note="INFORMATIONAL, no limit stated (T-141 review M-4): the fallback state of the Lua schedule; compare CL-A-MASS-PRED.")

kit.claim("CL-A-WINDOW-MASS", "Heaviest aircraft that flies the transition within every limit, at the wind limit of the flight card", calc="CALC-A-MASS-FLOWN", output="m_kg", unit="kg",
          limit=(">=", "CL-A-MASS-PRED"), verifies=["A-P3"], how="Weigh-in: the built mass is compared with this number (go / no-go table of the flight card). Bench TP-1 thrust replaces the 0.93 derate, then the flights are repeated.")


# ================================================================ motor current, ESC
def _one_motor(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_fresh, g, m, duty, ih=None):   # spin_cap unused (kept for the signature); v_fresh = the resting voltage of the state
    ih = ih or _hover(apc_table, kv, rm_ohm, i0_a, m, 1.0, cant_deg, download, 0.98, 1.10, g)      # the three hovering motors do not depend on the pack state
    vb = v_fresh
    for _ in range(30):
        n, i = _run(apc_table, kv, rm_ohm, i0_a, vb * duty)[:2]
        ipack = i * duty + 3 * ih[2] * ih[6] / vb
        last, vb = vb, v_fresh - rp_ohm * ipack
        if abs(vb - last) < 1e-10: break
    return i, n


MOT_IN = dict(**pin("prop", "apc_table", "kv", "rm_ohm", "i0_a", "rp_ohm", "derate", "cant_deg", "download", "spin_cap", "v_limit", "v_fresh", "v_sag_rest"), g="P:env.g_ms2",
              m="P:prop.hover_mass_ref_kg")
@kit.calc("CALC-A-MOTOR-I", equation="D-277: phase current and rpm of one motor at the scheduled duty cap clamp(V_limit / V_rest, 0.90, 1.0) with the other three at hover, 1.50 kg, MAXIMUM over resting pack voltages 12.0 V to v_fresh in 0.1 V steps (prop_a.py one_motor model)",
          inputs=dict(MOT_IN), units={"m": "kg"})
def motor_current_capped(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_limit, v_fresh, v_sag_rest, g, m):
    vs = [v_fresh] + [round(12.0 + 0.1 * k, 1) for k in range(int(round((v_fresh - 12.0) / 0.1)) + 1)]
    best_i, best_n, at_i, at_n = 0.0, 0.0, None, None
    ih = _hover(apc_table, kv, rm_ohm, i0_a, m, 1.0, cant_deg, download, 0.98, 1.10, g)
    ist, nst = _one_motor(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v_fresh, g, m, spin_cap, ih)   # fallback: script not running, static cap on a fresh pack
    best_i, best_n, at_i, at_n = ist, nst, v_fresh, v_fresh   # the static-cap case is on a fresh pack; outputs stay numeric (hangar claims schema, T-147); static_cap_governs_* says whether that case set the maximum
    st_i = st_n = 1.0
    for v in vs:
        i, n = _one_motor(apc_table, kv, rm_ohm, i0_a, rp_ohm, derate, cant_deg, download, spin_cap, v, g, m, sched_cap(v_limit, v), ih)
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
          note="Information, no limit. This peak is above the 37.5 A steady rating of the wire, and no short-time rating was found. The same calculation gives the voltage drop (drop_v, about 0.2 V) and the temperature rise with no heat loss over a stated 10 s (rise_k, about 19 K).")


# ================================================================ mission: cruise time, energy to BATT_LOW, fence
@kit.calc("CALC-A-CRUISE-NEED", equation="R = V^2 / (g tan(bank)); lap = 2 L + 2 pi R; need = settle + (laps + go-around + run-in) x lap / V",
          inputs={"v": "P:mission.cruise_ms", "g": "P:env.g_ms2", "bank": "P:mission.bank_deg", "leg": "P:mission.leg_m", "settle": "P:mission.settle_s",
                  "laps": "P:mission.laps", "ga": "P:mission.goaround_laps", "runin": "P:mission.runin_laps"})
def cruise_need(v, g, bank, leg, settle, laps, ga, runin):
    r = v * v / (g * math.tan(math.radians(bank)))
    tl = (2 * leg + 2 * math.pi * r) / v
    return {"need_s": settle + (laps + ga + runin) * tl, "radius_m": r, "lap_s": tl}


@kit.calc("CALC-A-HOVER-BUDGET", equation="t = H / v_climb + hold + (H_laps + gain - H_final) / v_down + H_final / v_final + detection + go-around",
          inputs=pin("mission", "start_alt_m", "lap_alt_m", "climb_ms", "hold_s", "back_gain_m", "desc_ms", "final_alt_m", "final_ms", "detect_s", "goaround_s"))
def hover_budget(start_alt_m, lap_alt_m, climb_ms, hold_s, back_gain_m, desc_ms, final_alt_m, final_ms, detect_s, goaround_s):
    return start_alt_m / climb_ms + hold_s + (lap_alt_m + back_gain_m - final_alt_m) / desc_ms + final_alt_m / final_ms + detect_s + goaround_s


# ---- cruise drag and power (D-290, audit E1-1): drag build-up by part, vendor propeller table at forward speed
LOW, MID, HIGH = 2, 3, 4                                     # columns of P:drag.items


def _cda(items, col):
    return sum(r[1] * r[col] for r in items)


def _tab(rows, x, k):
    x = max(rows[0][0], min(rows[-1][0], x))
    for a, b in zip(rows, rows[1:]):
        if x <= b[0]:
            return a[k] + (x - a[0]) / (b[0] - a[0]) * (b[k] - a[k])
    return rows[-1][k]


def _ct_cp(fwd, j, rpm):
    r = max(fwd[0][0], min(fwd[-1][0], rpm))
    for a, b in zip(fwd, fwd[1:]):
        if r <= b[0]:
            f = (r - a[0]) / (b[0] - a[0])
            return tuple(_tab(a[1], j, k) + f * (_tab(b[1], j, k) - _tab(a[1], j, k)) for k in (1, 2))


def _level(fwd, items, col, kv, rm, i0, der, cant, eff, avi, dia, g, rho, s, b, e, a0, m, v, n=1.0):
    """Steady flight at airspeed v and load factor n -> (pack power W, rpm, motor volts, drag N)."""
    q, w = 0.5 * rho * v * v, m * g * n
    ar = b * b / s
    al = w / (q * s) / (2 * math.pi * ar / (2 + math.sqrt(4 + ar * ar))) + math.radians(a0)
    d = q * _cda(items, col) + w * w / (q * math.pi * b * b * e)
    ax = math.cos(math.radians(cant)) * math.cos(al)
    need, va, kt = d / (4 * ax), v * ax, 60 / (2 * math.pi * kv)
    r = _root(lambda r: der * _ct_cp(fwd, va / (r / 60 * dia), r)[0] * rho * (r / 60) ** 2 * dia ** 4 - need, 3000.0, 14000.0, 1e-8)
    k = r / 60
    pw = _ct_cp(fwd, va / (k * dia), r)[1] * rho * k ** 3 * dia ** 5
    i = pw / (r * 2 * math.pi / 60) / kt + i0
    vm = r / kv + i * rm
    return 4 * vm * i / eff + avi, r, vm, d


CRUISE = dict(items="P:drag.items", e="P:drag.e_oswald", a0="P:drag.alpha0_deg", fwd="P:prop.apc_fwd", avi="P:prop.avionics_w", dia="P:prop.dia_m", eff="P:prop.esc_eff",
              kv="P:prop.kv", rm="P:prop.rm_ohm", i0="P:prop.i0_a", der="P:prop.derate", cant="P:prop.cant_deg", g="P:env.g_ms2", rho="P:env.rho_kgm3", s="P:mission.s_m2", b="P:mission.span_m",
              v="P:mission.cruise_ms", m="CL-A-MASS-PRED")


@kit.calc("CALC-A-DRAG", equation="drag area = sum of area x Cd over the parts; D = q x drag area + W^2 / (q pi b^2 e)",
          inputs={k: CRUISE[k] for k in ("items", "e", "g", "rho", "s", "b", "v", "m")}, units={"m": "kg"})
def drag_area(items, e, g, rho, s, b, v, m):
    q, w = 0.5 * rho * v * v, m * g
    lo, mid, hi = (_cda(items, k) for k in (LOW, MID, HIGH))
    return {"cda_m2": mid, "cda_low_m2": lo, "cda_high_m2": hi, "cd0": mid / s, "drag_n": q * mid + w * w / (q * math.pi * b * b * e)}


ENERGY = dict(apc_table="P:prop.apc_table", dl="P:prop.download", cm="P:prop.ctrl_margin", hover_s="CL-A-HOVER-BUDGET", bank="P:mission.bank_deg", leg="P:mission.leg_m", r_turn="CL-A-CRUISE-RADIUS",
              **pin("mission", "pack_ah", "pack_v", "floor_frac", "reserve_frac", "trans_wh_ref", "climb_wh_ref", "ref_mass_kg", "trans_exp"))


def _endurance(col, mf, ph, c, e):
    """(cruise s, usable Wh, hover W, cruise W averaged over a lap): drag column col, mass factor mf, hover power ph in W or None for the propeller model."""
    m = c["m"] * mf
    lvl = lambda n: _level(c["fwd"], c["items"], col, c["kv"], c["rm"], c["i0"], c["der"], c["cant"], c["eff"], c["avi"], c["dia"], c["g"], c["rho"], c["s"], c["b"], c["e"], c["a0"], m, c["v"], n)[0]
    straight = e["leg"] / (e["leg"] + math.pi * e["r_turn"])
    pc = straight * lvl(1.0) + (1 - straight) * lvl(1 / math.cos(math.radians(e["bank"])))
    if ph is None:
        ph = _hover(e["apc_table"], c["kv"], c["rm"], c["i0"], m, c["der"], c["cant"], e["dl"], c["eff"], e["cm"], c["g"])[4]
    usable = e["pack_ah"] * e["pack_v"] * e["floor_frac"] * e["reserve_frac"]
    spent = ph * e["hover_s"] / 3600 + e["trans_wh_ref"] * (m / e["ref_mass_kg"]) ** e["trans_exp"] + e["climb_wh_ref"] * m / e["ref_mass_kg"]
    return (usable - spent) / pc * 3600, usable, ph, pc


@kit.calc("CALC-A-ENDURANCE", equation="t = (E_usable - E_hover - E_trans - E_climb) / P_cruise; E_usable = Ah x V x 0.90 x 0.80; hover power from the static propeller table; cruise power from the drag build-up and the propeller table at forward speed, averaged over the straight legs and the turns",
          inputs=dict(**CRUISE, **ENERGY), units={"m": "kg", "hover_s": "s", "r_turn": "m"})
def endurance(items, e, a0, fwd, avi, dia, eff, kv, rm, i0, der, cant, g, rho, s, b, v, m, apc_table, dl, cm, hover_s, bank, leg, r_turn, pack_ah, pack_v, floor_frac, reserve_frac,
              trans_wh_ref, climb_wh_ref, ref_mass_kg, trans_exp):
    k = dict(locals())
    t, usable, ph, pc = _endurance(MID, 1.0, None, k, k)
    return {"cruise_s": t, "usable_wh": usable, "hover_w": ph, "cruise_w": pc}


@kit.calc("CALC-A-ENDURANCE-HIGH", equation="the same energy sum with the high drag column and mass + 3 %; worst: also the hover power measured by the University of Alabama in Huntsville, x (m / m_ref)^1.5",
          inputs=dict(**CRUISE, **ENERGY, hw="P:mission.hover_w_measured", hm="P:mission.hover_w_measured_kg"), units={"m": "kg", "hover_s": "s", "r_turn": "m"})
def endurance_high(items, e, a0, fwd, avi, dia, eff, kv, rm, i0, der, cant, g, rho, s, b, v, m, apc_table, dl, cm, hover_s, bank, leg, r_turn, pack_ah, pack_v, floor_frac, reserve_frac,
                   trans_wh_ref, climb_wh_ref, ref_mass_kg, trans_exp, hw, hm):
    k = dict(locals())
    ph = hw * (1.03 * m / hm) ** 1.5
    return {"cruise_s": _endurance(HIGH, 1.03, None, k, k)[0], "measured_hover_s": _endurance(MID, 1.03, ph, k, k)[0], "worst_s": _endurance(HIGH, 1.03, ph, k, k)[0]}


@kit.calc("CALC-A-LEVEL-SPEED", equation="speed at which the motor voltage for level flight equals THR_MAX x FWD_BAT_VOLT_MAX x (1 - R_pack x I_pack / V_rest); pack at the start of cruise for the highest speed, sagged pack and hot motors for the lowest",
          inputs=dict(**{k: r for k, r in CRUISE.items() if k != "v"}, thr="P:prop.thr_max", vb="P:prop.fwd_bat_v", rp="P:prop.rp_ohm", v_fresh="P:prop.v_cruise_start", v_sag="P:prop.v_sag_rest", hot="P:prop.hot_sag"), units={"m": "kg"})
def level_speed(items, e, a0, fwd, avi, dia, eff, kv, rm, i0, der, cant, g, rho, s, b, m, thr, vb, rp, v_fresh, v_sag, hot):
    def solve(col, d, vr):
        def f(v):
            w, _, vm, _ = _level(fwd, items, col, kv, rm, i0, d, cant, eff, avi, dia, g, rho, s, b, e, a0, m, v)
            i = 2 * w / (vr + math.sqrt(vr * vr - 4 * rp * w))          # pack current from w = I (V_rest - R_pack I)
            return vm - thr / 100 * vb * (1 - rp * i / vr)
        return _root(f, 10.0, 32.0, 1e-8)
    return {"v_ms": solve(MID, der, v_fresh), "v_low_drag_ms": solve(LOW, der, v_fresh), "v_high_drag_ms": solve(HIGH, der * hot, v_sag), "v_mid_sag_ms": solve(MID, der * hot, v_sag), "v_full_thrust_ms": solve(MID, 1.0, v_fresh)}


@kit.calc("CALC-A-LEVEL-SPEED-RULE", equation="as CALC-A-LEVEL-SPEED, each drag estimate with the THR_MAX the flight card gives for it (reading + 4)",
         inputs=dict(**{k: r for k, r in CRUISE.items() if k != "v"}, thr="P:prop.thr_rule", vb="P:prop.fwd_bat_v", rp="P:prop.rp_ohm", v_fresh="P:prop.v_cruise_start", v_sag="P:prop.v_sag_rest", hot="P:prop.hot_sag"), units={"m": "kg"})
def level_speed_rule(items, e, a0, fwd, avi, dia, eff, kv, rm, i0, der, cant, g, rho, s, b, m, thr, vb, rp, v_fresh, v_sag, hot):
    lo, mid, hi = (level_speed(items, e, a0, fwd, avi, dia, eff, kv, rm, i0, der, cant, g, rho, s, b, m, t, vb, rp, v_fresh, v_sag, hot) for t in thr)
    return {"v_highest_ms": max(lo["v_low_drag_ms"], mid["v_ms"]), "v_high_drag_ms": hi["v_high_drag_ms"], "v_mid_sag_ms": mid["v_mid_sag_ms"]}


@kit.calc("CALC-A-SPEED-HELD", equation="speed asked for + error of the speed that is held", inputs={"v": "P:mission.cruise_ms", "err": "P:prop.speed_err_ms"})
def speed_held(v, err):
    return v + err


@kit.calc("CALC-A-SPEED-SLOWEST", equation="speed asked for - error of the speed that is held", inputs={"v": "P:mission.cruise_ms", "err": "P:prop.speed_err_ms"})
def speed_slowest(v, err):
    return v - err


@kit.calc("CALC-A-VNE", equation="never-exceed speed = 0.9 x VD (14 CFR 23.1505)", inputs={"vd": "P:req.vd_ms", "k": "P:req.vne_over_vd"})
def vne(vd, k):
    return k * vd


@kit.calc("CALC-A-VH-MAX", equation="highest level speed allowed = VD / 1.25", inputs={"vd": "P:req.vd_ms", "k": "P:req.vd_over_vh"})
def vh_max(vd, k):
    return vd / k


@kit.calc("CALC-A-FENCE", equation="bound = farthest point from home in the simulated flights inside the flight card, without the three cases of the clear circle", inputs={"far": "P:mission.far_m"}, output="bound_m")
def fence_bound(far):
    return far


_EST_NOTE = "Provisional until TP-1 measures the hover watts and the first level flight measures the cruise power."
kit.claim("CL-A-CRUISE-NEED", "Cruise time the mission needs (75 m racetrack leg, 25 deg of bank)", calc="CALC-A-CRUISE-NEED", output="need_s", unit="s",
          limit=("<=", 210.0), verifies=["A-D2"], how="Flight card 4b: settle 15 s, 2 laps, 1 go-around lap, run-in of half a lap at 18.5 m/s; requirement 3.5 min = 210 s (A-D2).",
          note="D-290 (AM-458, D1 and D8): the need is worked out on the lap that is flown: 620 m, 33.5 s (D-300: 75 m legs with 25 deg of bank take the same time as 120 m legs with 30 deg). It was 201.6 s on a 300 m reference lap that nobody was going to fly.")
kit.claim("CL-A-CRUISE-RADIUS", "Turn radius at the cruise speed (18.5 m/s) with 25 deg of bank (D-300)", calc="CALC-A-CRUISE-NEED", output="radius_m", unit="m", how="R = V^2 / (g tan 25) = 74.8 m at 18.5 m/s. First laps: read the circle from the GPS track.")
kit.claim("CL-A-HOVER-BUDGET", "Hover time taken from the pack before cruise is counted", calc="CALC-A-HOVER-BUDGET", output="value", unit="s", parts=["PWR-001"],
          how="Climb to 35 m 17.5 s, hold 15 s, descent from 53 m to 6 m 39.2 s, last 6 m 20 s, landing detection 5 s, one go-around 40 s. TP-19: read the times from the first full-mission log.",
          note="Information, no limit: a derived budget (AM-105). The descent starts 8 m above the lap height of 45 m (D-300), kept from the first simulator runs, where the back-transition gained about 8 m; in the final runs it gains under 2 m, so 5 s of this budget are spare.")
kit.claim("CL-A-DRAG-AREA", "Cruise drag area of the aircraft without the wing's induced drag (middle estimate)", calc="CALC-A-DRAG", output="cda_m2", unit="m2",
          how="First level flight (TP-11): throttle, volts and amps at 18.5 m/s give the drag.", parts=["CGE-002-A", "FIN-001-L"],
          note="Information, no limit. Range 0.0239 to 0.0419 m2 (D-290). The bare arm tubes and fin tubes make up about half of it. The old figure was 0.0081 m2 and no claim uses it any more.")
kit.claim("CL-A-CRUISE-AVAIL", "Cruise time to BATT_LOW at the predicted mass", calc="CALC-A-ENDURANCE", output="cruise_s", unit="s",
          limit=(">=", "CL-A-CRUISE-NEED"), verifies=["A-D2"], parts=["PWR-001", "PRP-003"],
          how="TP-1 replaces the 0.93 thrust factor, then TP-20: fly 132.3 s of cruise on the 75 m racetrack and have 1,360 mAh left when back in hover (790 mAh for BATT_LOW, the rest for one go-around, the descent and the landing).", note=_EST_NOTE)
kit.claim("CL-A-CRUISE-AVAIL-HIGH", "Cruise time to BATT_LOW with the high drag estimate and 3 % more mass", calc="CALC-A-ENDURANCE-HIGH", output="cruise_s", unit="s",
          limit=(">=", "CL-A-CRUISE-NEED"), verifies=["A-D2"], parts=["PWR-001", "PRP-003"], how="As CL-A-CRUISE-AVAIL.",
          note=_EST_NOTE + " With the hover power measured in Alabama (384 W at 1.979 kg) in place of the propeller table the time is 140 s at middle drag (+6 % on the need) and 120 s at high drag (9 % short); with 3 % more mass 130 s (2 % short) and 112 s (16 % short). So the bench test TP-1 decides: 79 W per motor or less passes at high drag, 90 W at middle drag; the measured Alabama power is 87 W.")
kit.claim("CL-A-LEVEL-SPEED", "First level flight (THR_MAX 70): highest level speed if the airspeed sensor reads low and the drag is at the low estimate", calc="CALC-A-LEVEL-SPEED", output="v_low_drag_ms", unit="m/s", limit=("<=", "CL-A-VNE"), verifies=["A-P13"],
          how="First cruise log: throttle, volts and airspeed in level flight. The throttle reading sets THR_MAX for the next flight (flight card).",
          note="D-300. This is the fault case: with a sensor that reads right the autopilot holds 18.5 m/s and the ceiling is not reached. THR_MAX 66 for the first flight is withdrawn: at high drag the aircraft could not hold its speed with it.")
kit.claim("CL-A-LEVEL-SPEED-RULE", "Later flights (THR_MAX = first reading + 4): highest level speed if the airspeed sensor reads low, worst of the low and middle drag estimates", calc="CALC-A-LEVEL-SPEED-RULE", output="v_highest_ms", unit="m/s", limit=("<=", "CL-A-VNE"), verifies=["A-P13"],
          how="First level flight: read the throttle at 18.5 m/s, add 4, round down, 75 at most; no wing-borne flight above a reading of 71.", note="D-300, docs/audits/2026-12-24-T390-cruise-rule.md. Pack at the start of cruise.")
kit.claim("CL-A-SPEED-HELD", "Speed held in cruise with the allowed error of the airspeed", calc="CALC-A-SPEED-HELD", output="value", unit="m/s", limit=("<=", "CL-A-VH-MAX"), verifies=["A-P13"], how="Airspeed calibration on the first circles, then the airspeed trace of the first cruise log.")
kit.claim("CL-A-SPEED-SLOWEST", "Slowest true speed in cruise with the allowed error of the airspeed", calc="CALC-A-SPEED-SLOWEST", output="value", unit="m/s", how="Airspeed calibration on the first circles (flight card): the reading is right to 0.5 m/s.", note="The stall margin is judged at this speed, not at the 18.5 m/s on the display (review T-400, M13).")
kit.claim("CL-A-VNE", "Never-exceed speed", calc="CALC-A-VNE", output="value", unit="m/s", how="0.9 x VD 24 m/s = 21.6 m/s (14 CFR 23.1505). Flight card: throttle back above it.")
kit.claim("CL-A-VH-MAX", "Highest level speed allowed by the design dive speed", calc="CALC-A-VH-MAX", output="value", unit="m/s", how="VD 24 m/s / 1.25 = 19.2 m/s (D-186).")
kit.claim("CL-A-LEVEL-SPEED-HIGH-DRAG", "Level speed late in the flight at the high drag estimate, THR_MAX by the rule (74)", calc="CALC-A-LEVEL-SPEED-RULE", output="v_high_drag_ms", unit="m/s", limit=(">=", "P:mission.cruise_ms"), verifies=["A-D2"],
          how="First cruise log: the aircraft holds 18.5 m/s with the throttle below the ceiling.", note="Pack with 20 % left, hot motors. On the first level flight (THR_MAX 70) the high drag estimate gives about 18.1 m/s at that point, so that flight is one circle and back.")
kit.claim("CL-A-FENCE", "Farthest point from home in every simulated flight inside the flight card (without the circle down after a low battery, a fence crossed on purpose and a failed airspeed sensor)", calc="CALC-A-FENCE", output="bound_m", unit="m",
          limit=("<=", "P:req.fence_bound_m"), verifies=["A-P24"], how="Flight card: transition into the wind, laps kept centred on home. First turn into the wind, laps with 75 m legs and 25 deg of bank (D-300), FENCE_RADIUS from A.param; the number is the worst flight of the final round.",
          note="Every flight inside the flight card; a lost radio alone is held to this line too (206 m flown). The 350 m circle (CL-A-CLEAR-CIRCLE) counts instead only in the circle down after a low battery (D-303; 26 simulated flights cross the fence there), for a fence crossed on purpose and for an airspeed sensor that fails. A transition with the wind behind is forbidden by the flight card and is not in this number.")
@kit.calc("CALC-A-CLEAR", equation="farthest simulated point of the three cases of the clear circle", inputs={"far": "P:mission.far_breach_m"}, output="clear_m")
def clear_circle(far):
    return far

kit.claim("CL-A-CLEAR-CIRCLE", "Farthest point from home after any fault: battery, radio, GPS or airspeed sensor lost", calc="CALC-A-CLEAR", output="clear_m", unit="m", limit=("<=", "P:req.clear_circle_m"), verifies=["A-P24"],
          how="Flight card: a circle of 350 m around home without people or buildings. The field is not chosen yet.", note="D-300. Battery and radio fail 18 m inside the fence with the aircraft flying outward; the autopilot turns it round and lands it.")
@kit.calc("CALC-A-TURN-MED", equation="lowest median of (airspeed / stall speed at the flown bank and mass) in the level turns, all flights", inputs={"k": "P:sim.turn_med"}, output="ratio")
def turn_median(k):
    return k

@kit.calc("CALC-A-TURN-LOW", equation="lowest moment of (airspeed / stall speed at the flown bank and mass) in the level turns, all flights", inputs={"k": "P:sim.turn_low"}, output="ratio")
def turn_lowest(k):
    return k

kit.claim("CL-A-TURN-MEDIAN", "Stall margin in the turns, median of the worst flight", calc="CALC-A-TURN-MED", output="ratio", unit="x stall", limit=(">=", "P:req.turn_med_min"), verifies=["A-P6"], assumes=["ASM-A-CLMAX"], parts=["WNG-001"],
          how="Airspeed and bank in the first laps, after TP-11 has measured the stall speed.", note="D-300: ROLL_LIMIT_DEG 25, 18.5 m/s.")
kit.claim("CL-A-TURN-LOWEST", "Stall margin in the turns, lowest moment of every flight", calc="CALC-A-TURN-LOW", output="ratio", unit="x stall", limit=(">=", "P:req.turn_low_min"), verifies=["A-P6"], assumes=["ASM-A-CLMAX"], parts=["WNG-001"],
          how="As the median. This claim sets the wind limit for flights with a transition (2.0 m/s read at 2 m); a higher measured CLmax raises it.", note="D-300, docs/audits/2026-12-24-T390-cruise-rule.md.")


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
          limit=("<=", "CL-A-SPEED-SLOWEST"), verifies=["A-P6"], assumes=["ASM-A-CLMAX"], parts=["WNG-001"],
          how="TP-11: the measured CLmax must be 0.747 or more at 1.981 kg, 0.750 at 1.99 kg and 0.762 at 2.02 kg to keep 1.3 Vs <= 18.0 m/s. UIUC section data suggest 0.75 to 0.91 for the wing (ASM-A-CLMAX).",
          note="THIN: 0.2 % on an estimated CLmax. Judged at the slowest true speed the calibration allows, 18.0 m/s; at the 18.5 m/s on the display the margin would be 2.9 %. Over 1.99 kg it does not pass on the estimate: until TP-11 has measured CLmax such an aircraft makes the transition in still air only (D-297). The flight simulation is no evidence for 0.75: its wing carries 0.726 with straight elevons and 0.54 trimmed (T-435).")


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
stored("CL-A-WIND-LEAN", "Belly-on hover lean at 5 m/s (largest simulated)", "P:sim.lean_belly_5ms_deg", "deg", limit=("<=", "P:req.lean_max_deg"), verifies=["A-P8"], parts=["WNG-001"],
       how="Tethered hover with the wing edge into the wind; the heading rule keeps the belly out of the wind above 3 m/s.",
       equation="final round of 2026-12-24 and 25 (docs/audits/2026-12-24-decision-fixes.md, results table; mechanism/out/T353_table/final_FN7b.json), 1.9810 kg, flying CG 27.06 mm: run FN7_belly5, 5 m/s belly-on, 1 m/s turbulence; read, not re-run")
stored("CL-A-WIND-OUTPUT", "Longest time any motor is at or above 0.85 output, any flight phase, up to the wind limits of the flight card", "P:sim.wind_ge85_s", "s",
       limit=("<=", "P:req.motor_ge85_s_max"), verifies=["A-P8"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
       how="Log motor outputs in the tethered hover at the wind limit (2.5 m/s, read at 2 m): no motor above 0.85 for more than 0.5 s, none at full output.",
       note="D-295: until then this claim read the pure hover runs only and left out the mode changes. The same 0.5 s holds after the forward hand-over, because the hover assist steers with the motors there too (review T-355 B1). Highest output in the pure hover runs: P:sim.wind_peak, reported, not a limit.",
       equation="final round of 2026-12-24 and 25 (docs/audits/2026-12-24-decision-fixes.md, results table; mechanism/out/T353_table/final_FN7b.json), 1.9810 kg, flying CG 27.06 mm: worst of all runs and phases, the heaviest aircraft of the card (D-297) included; read, not re-run")
stored("CL-A-WIND-CAP", "Time any motor is at full output (the spin cap), any flight phase, up to the wind limits of the flight card", "P:sim.wind_cap_s", "s",
       limit=("<=", "P:req.motor_cap_s_max"), verifies=["A-P8"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
       how="Log motor outputs in the tethered turbulence hover and in the first transitions: no sample at the cap.", equation="final round of 2026-12-24 and 25 (docs/audits/2026-12-24-decision-fixes.md, results table; mechanism/out/T353_table/final_FN7b.json), 1.9810 kg, flying CG 27.06 mm: worst of all runs and phases, the heaviest aircraft of the card (D-297) included; read, not re-run")
stored("CL-A-CNBETA", "Directional stability Cn_beta in cruise (18 m/s, CG 27.06 mm, 1.9810 kg; fins + wing + propeller estimate)", "P:sim.cn_beta", "1/rad", limit=(">=", "P:req.cn_beta_min"), verifies=["A-P15"], parts=["FIN-001-R", "FIN-001-L", "WNG-001"],
       how="First cruise sorties: read the yaw response to the TP-19 roll doublets (Dutch roll period about 0.76 s, damping 0.15 EST) from the IMU log.",
       equation="python -I sitl/latdir_a.py 18 27.06 0.3 1.9810: N_v from a_aero.airframe central differences, Cn_beta = N_v V / (q S b), plus -4 kp A_disc x_p / (S b) for the propellers, x_p from the propeller plane; read, not re-run")
stored("CL-A-TIPOVER", "Static tip-over angle on the fin tips", "P:sim.tipover_deg", "deg", limit=(">=", "P:req.tipover_min_deg"), verifies=["A-P9"],
       parts=["GER-001-UR", "GER-001-UL", "GER-001-LR", "GER-001-LL", "FIN-001-R", "FIN-001-L"], how="Tilt test of the built aircraft on its feet with the pack at the forward stop: tips over at >= 30 deg.",
       note="Pack at the forward stop, the worst place for the pack; as flown 31.18 deg.",
       equation="tip about the outer pad edge toward the CG, drawn pads and CG (mechanism/out/T351_trim/tip_2704.txt, 2026-12-24); read, not recomputed")
@kit.calc("CALC-A-TIP-LEAN", equation="allowed lean after contact = static tip-over angle / 1.5", inputs={"a": "P:sim.tipover_deg", "k": "P:req.tip_lean_factor"}, output="deg")
def tip_lean(a, k):
    return a / k

kit.claim("CL-A-TIP-LEAN-MAX", "Largest lean allowed on the ground after a landing", calc="CALC-A-TIP-LEAN", output="deg", unit="deg", how="Tilt test as CL-A-TIPOVER.")
stored("CL-A-LAND-UPRIGHT", "Automatic landing in wind up to the limit of the flight card: largest lean after the feet touch (90 = on its back)", "P:sim.land_after_deg", "deg", limit=("<=", "CL-A-TIP-LEAN-MAX"), verifies=["A-P9"],
       parts=["GER-001-UR", "GER-001-UL", "GER-001-LR", "GER-001-LL", "FIN-001-R", "FIN-001-L"], how="TEST-PLAN-O4B.md 2.0b steps 4 to 7: tethered, then free automatic landings with landing.lua, calm first, then 2 to 3 m/s.",
       note="D-294. Rests on the script sitl/lua/landing.lua (wing edge into the wind; lean cap of 3 deg when the ground carries the aircraft, so the autopilot stops pushing and switches the motors off itself). Landings are flown at 2.5 m/s read at 2 m, the limit of a hover-only flight, with the wind growing with height; landings after a transition at 2.0 m/s. Without the script 13 of 40 simulated landings in 4 m/s ended on the back (docs/audits/2026-12-24-T352-tip-over.md) and the flight card allows 2 m/s only.",
       equation="final round of 2026-12-24 and 25 (docs/audits/2026-12-24-decision-fixes.md, results table; mechanism/out/T353_table/final_FN7b.json), 1.9810 kg, flying CG 27.06 mm: largest lean from contact to the end of the log over every automatic landing in up to 3 m/s of wind read at 2 m, the heaviest aircraft of the card included; read, not re-run")


# ================================================================ roll, pitch use
stored("CL-A-ROLL-141", "Lowest peak roll rate in the simulated bank reversals at cruise speed (RLL2SRV_RMAX 45, 1.9810 kg, EST)", "P:sim.roll_a1_peak_degs", "deg/s", limit=(">=", "P:req.roll_min_degs"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="Measure the roll rate on the first cruise (T-A-FIRST-CRUISE).",
       equation="final round of 2026-12-24 and 25 (docs/audits/2026-12-24-decision-fixes.md, results table; mechanism/out/T353_table/final_FN7b.json), 1.9810 kg, flying CG 27.06 mm: runs FN7_roll100, FN7_roll125, FN7_roll100_high; read, not re-run")
stored("CL-A-ROLL-GATE", "Category B: time for a 60 deg bank change in the simulation at cruise speed (D-255 definition, 1.9810 kg, EST)", "P:sim.roll_a1_bank_change_s", "s", limit=("<=", "P:req.roll_change_max_s"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="The pass rests on the D-255 definition (bank at the commanded reversal). Command to command the D-255 run gave 1.81 s, above 1.7 s (docs/audits/2026-11-24-review-D255.md). Worst of three runs. Measure on the first cruise (T-A-FIRST-CRUISE).", equation="final round of 2026-12-24 and 25 (docs/audits/2026-12-24-decision-fixes.md, results table; mechanism/out/T353_table/final_FN7b.json), 1.9810 kg, flying CG 27.06 mm: runs FN7_roll100, FN7_roll125, FN7_roll100_high, time for the bank to change 60 deg from its value at the commanded reversal; read, not re-run")


stored("CL-A-PITCH-USE", "Elevon pitch use, worst of all flight phases (mean of the two elevons, share of the 15 deg basis; the 0.60 line is 9 deg)", "P:sim.pitch_use_15_worst", "-", limit=("<=", "P:req.pitch_use_max"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="First transition flight logs the elevon commands (TP-19: peak mean elevon <= 9 deg). Repeats scatter by about 0.03 and the neutral point is an estimate, so a repeat can fail when the value is within 0.03 of the line; TP-11 measures the trim gradient.",
       note="D-295: the older value 0.50 came from five runs of the forward transition and left out the same round's 0.72 and the return, up to 0.87. This value is the worst of every run, phase and flying CG from 24.0 to 30.75 mm.",
       equation="final round of 2026-12-24 and 25 (docs/audits/2026-12-24-decision-fixes.md, results table; mechanism/out/T353_table/final_FN7b.json), 1.9810 kg, flying CG 27.06 mm, 24.0 to 30.75 mm, the heaviest aircraft of the card included; read, not re-run")


if __name__ == "__main__":
    kit.write()
