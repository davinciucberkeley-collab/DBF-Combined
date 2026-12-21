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
    lo, hi = 3000.0, 14000.0                 # AM-071: was 12,000 (the table edge clamped the one-motor case); the table now runs to 14,000 (EST extension)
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
@kit.calc("CALC-A-MASS-PRED", equation="m = basic_CAD x growth_factor / (1 - overrun_frac)   (overrun = overrun_frac x predicted mass; AM-230, D-286; was basic x gf + overrun_frac x 1.47 kg gate, MASS-GATE s7)",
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
          note="D-273 (AM-103): limit was the 1.470 kg design target (A-D3, D-208), retired with the mass gate. INFORMATIONAL (T-123c, audit m6, 2026-12-04): the 20 kg limit is vacuous (margin +90 %); the mass checks that bind are CL-A-MASS-GATE-ROOM (flyable mass), CL-A-STALL-PRED and CL-A-CRUISE-AVAIL. Kept, not merged, so the predicted mass stays a claim other claims reference.")
kit.claim("CL-A-MASS-GATE-ROOM", "Predicted mass against the flyable mass (largest mass with a +-5 % transition window, spin cap)", calc="CALC-A-MASS-PRED", output="m_kg", unit="kg",
          limit=("<=", "CL-A-WINDOW-MASS"), verifies=["A-P1"],
          how="As-built weigh-in against the window mass, then the C3 pitch-over at the as-weighed mass (T-A-C3-PITCHOVER); bench M1 thrust replaces the 0.93 derate.",
          note="D-273 (AM-103): the 1.47 kg weigh-in gate (D-190) is retired; the gate is now the physical limit, the largest mass that keeps the +-5 % transition entry window (A-P3).")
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


@kit.calc("CALC-A-SM", equation="SM = (NP - CG) / chord x 100", inputs={"np": "ASM-A-NP", "cg": "P:mass.cg_x_mm", "c": "P:cg.chord_mm"}, units={"cg": "mm", "c": "mm"},
          assumes=["ASM-A-NP"], output="sm_pct")
def static_margin(np, cg, c):
    return (np - cg) / c * 100


stored("CL-A-CG", "CG aft of the leading edge, CAD as drawn", "P:mass.cg_x_mm", "mm", limit=(">=", "P:req.cg_lo_mm"), verifies=["A-P4"],
       parts=["PWR-001", "CGE-008", "WNG-001", "WNG-002"], how="CG breadboard (M5): hang the built aircraft, weigh on two knife edges; trim the pack between the forward stop and 29 mm aft (D-272; fly at the aft stop).",
       equation="CG from sitl/cad_mass.json (CAD centroids of every part); read, not recomputed")
stored("CL-A-CG-HI", "CG aft limit of the design band", "P:mass.cg_x_mm", "mm", limit=("<=", "P:req.cg_hi_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"],
       how="CG breadboard (M5); band 19-30.35 mm, hard aft limit 30.75 mm = NP 43.0 - 5 % chord (D-280, T-145: 43.0 = the lowest cited NP estimate on the drawn 0.95 m planform, 45.2, less the same EST 2.2 mm allowance as D-265 (44 vs 46.2); was 31.75 mm at NP 44 for the arms, pods and hub ahead, not modelled; was 19-25.5 / 25.9 with NP 38.2). The NP is unmeasured: TP-11 trim gradient.", equation="CG from sitl/cad_mass.json; read, not recomputed")
kit.claim("CL-A-CG-TRIM-AFT", "CG at the aft end of the pack trim travel", calc="CALC-A-CG-TRIM", output="aft_mm", unit="mm",
          limit=("<=", "P:req.cg_hard_aft_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"], how="Slide the pack to the aft slot stop and re-measure CG (M5).")
kit.claim("CL-A-CG-TRIM-FWD", "CG at the forward end of the pack trim travel", calc="CALC-A-CG-TRIM", output="fwd_mm", unit="mm",
          limit=(">=", "P:req.cg_lo_mm"), verifies=["A-P4"], parts=["PWR-001", "CGE-008"], how="Slide the pack to the forward slot stop and re-measure CG (M5).")
kit.claim("CL-A-SM", "Static margin at the CAD CG", calc="CALC-A-SM", output="sm_pct", unit="% chord", limit=(">=", "P:req.sm_min_pct"), verifies=["A-P4"],
          assumes=["ASM-A-NP"], parts=["WNG-001"], how="Measure NP on the built aircraft (M5, M6); SM >= 5 % chord.")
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


kit.calc("CALC-A-TW-GATE", equation="T/W = 4 T(duty) cos(cant) x derate x hot / (m g), prop_a.py model; window = (0.80 TWsag - 1.33)/(0.80 TWsag + 1.33)",
         inputs=dict(TW_IN, m="P:req.mass_gate_kg"), units={"m": "kg"})(tw_at)
kit.calc("CALC-A-TW-PRED", equation="same, at the predicted mass", inputs=dict(TW_IN, m="CL-A-MASS-PRED"), units={"m": "kg"})(tw_at)

TW_HOW = "Bench thrust stand (M1): per-motor thrust at the 0.94 spin cap on a fresh and a sagged pack (bench_analysis.py); model uses APC static data x 0.93 derate (a guess until M1)."
kit.claim("CL-A-TW-FRESH-GATE", "Hover T/W fresh at the 1.47 kg reference mass (former gate, D-273) (spin cap)", calc="CALC-A-TW-GATE", output="fresh_cap", unit="-",
          limit=(">=", "P:req.tw_fresh_min"), verifies=["A-P1", "A-P2"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL", "PRP-002-UR", "PRP-002-UL", "PRP-002-LR", "PRP-002-LL"], how=TW_HOW)
kit.claim("CL-A-TW-SAG-GATE", "Hover T/W sagged pack at the 1.47 kg reference mass (former gate, D-273) (spin cap)", calc="CALC-A-TW-GATE", output="sag_cap", unit="-",
          limit=(">=", "P:req.tw_sag_min"), verifies=["A-P1", "A-P2"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL", "PWR-001"], how=TW_HOW)
kit.claim("CL-A-TW-FRESH-PRED", "Hover T/W fresh at the predicted mass (spin cap)", calc="CALC-A-TW-PRED", output="fresh_cap", unit="-",
          limit=(">=", "P:req.tw_fresh_min"), verifies=["A-P2"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"], how=TW_HOW)
kit.claim("CL-A-TW-SAG-PRED", "Hover T/W sagged pack at the predicted mass (spin cap)", calc="CALC-A-TW-PRED", output="sag_cap", unit="-",
          limit=(">=", "P:req.tw_sag_min"), verifies=["A-P2"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL", "PWR-001"], how=TW_HOW)
kit.claim("CL-A-WINDOW-PRED", "Transition entry window at the predicted mass (spin cap)", calc="CALC-A-TW-PRED", output="window_cap_pct", unit="%",
          limit=(">=", "P:req.window_min_pct"), verifies=["A-P3"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
          how="C3 time-domain pitch-over run at the as-weighed mass (T-A-C3-PITCHOVER); the window uses 1.33 W low and 0.80 x T/W sag high.")
kit.claim("CL-A-WINDOW-GATE", "Transition entry window at the 1.47 kg reference mass (former gate, D-273) (spin cap)", calc="CALC-A-TW-GATE", output="window_cap_pct", unit="%",
          limit=(">=", "P:req.window_min_pct"), verifies=["A-P3"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
          how="C3 run at the as-weighed mass; MASS-GATE s8: +-5 % holds to 1.478 kg at cant 17, gate 1.47 kg.",
          note="D-190 (CLAIMS-FIX s1): the gate was 1.50 kg (window +-4.3 % at cant 17); lowered to 1.47 kg so the window floor holds at the gate. Heavier analyses at 1.50 kg stay conservative.")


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
          limit=(">=", "CL-A-MASS-PRED"), verifies=["A-P3"], how="MASS-GATE s8: 1.478 kg capped at cant 17; bench M1 thrust replaces the 0.93 derate.")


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
          how="TP-1: one motor at the scheduled duty (0.94 fresh, 1.0 on a sagged pack, D-277) for 30 s, phase current <= 24.94 A, can <= 80 C (AM-071; the old 0.90 / 13 A MN2212 lines are history). The script-stopped fallback is the static 0.94 (lower current).")
kit.claim("CL-A-PROP-RPM", "One motor at the scheduled spin cap (D-277), worst resting pack voltage: prop rpm", calc="CALC-A-MOTOR-I", output="rpm", unit="rpm",
          limit=("<=", "P:req.prop_rpm_max"), verifies=["A-P16"], parts=["PRP-002-UR", "PRP-002-UL", "PRP-002-LR", "PRP-002-LL"],
          how="TP-1 / TP-2: rpm by audio FFT at a fresh pack (duty 0.94) and at a sagged pack (scheduled duty 1.0) <= 11,667 (APC MR limit 105,000 / 9 in); the claim is the maximum over resting voltages 12.0-16.8 V in the model (D-277: script 11,433 at 16.8 V with the 2 % margin, static fallback 11,524, judged at the worst of the two).",
          note="AM-071 (AM-070 audit M-3): before the 14,000 rpm table extension the solver clamped at 12,000 and hid the over-speed; uncapped the case is about 12,290 rpm (EST)")
kit.claim("CL-A-ESC-I", "ESC channel and connector current required (1.25 x uncapped peak)", calc="CALC-A-ESC-REQ", output="i_a", unit="A",
          limit=("<=", "P:req.esc_rating_a"), verifies=["A-P16"], parts=["PRP-003"], how="Compare the SpeedyBee BLS 35A Mini V2 page (35 A continuous per channel) with 1.25 x 14.3 A.")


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
kit.claim("CL-A-CRUISE-RADIUS", "Turn radius at the cruise speed (18 m/s, D-255), 30 deg bank", calc="CALC-A-CRUISE-NEED", output="radius_m", unit="m", how="R = V^2 / (g tan 30) = 57.2 m at 18 m/s (51.0 m at 17 m/s, MISSION s2).")
kit.claim("CL-A-CRUISE-AVAIL", "Cruise time to BATT_LOW at the predicted mass", calc="CALC-A-ENDURANCE", output="cruise_s", unit="s",
          limit=(">=", "CL-A-CRUISE-NEED"), verifies=["A-D2"], parts=["PWR-001", "PRP-003"],
          how="D-288 (AM-404, 2026-12-21): hover budget 141.7 s (hold at 50 m before the forward transition 35 s -> 15 s, a flight-procedure limit, EST until flown; a derived budget, not a requirement, AM-105; was 161.7 s with a 35 s hold, D-273). D-273 (AM-102 / AM-105): hover budget re-derived from the A.param QLAND descent (161.7 s, was 180 s). Then TP-1 bench derate (the model uses 0.93 EST), then a logged full-mission flight (FC current sensor, D-262): cruise to BATT_LOW >= 201.6 s on the 300 m reference lap (the flown 150 m course needs about 143 s); BATT_LOW at 790 mAh left of 2800; MISSION.md s4 (energy table there is the Tattu 2300 record; current basis 41.4 Wh, usable 29.84 Wh, 2026-12-04 note); power constants are EST (eta_p 0.26 x 0.76).")
kit.claim("CL-A-FENCE", "Any-direction bound after a cruise BATT_LOW", calc="CALC-A-FENCE", output="bound_m", unit="m",
          limit=("<=", "P:req.fence_bound_m"), verifies=["A-P24"], how="Flight card: racetrack leg 150 m, fence 250 m with FENCE_MARGIN 10 m; run-out 94 m is EST (MISSION s2).")


# ================================================================ stall
@kit.calc("CALC-A-STALL", equation="1.3 Vs = 1.3 sqrt(2 m g / (rho S CLmax)) at the gate mass", assumes=["ASM-A-CLMAX"],
          inputs={"m": "P:req.mass_gate_kg", "g": "P:env.g_ms2", "rho": "P:env.rho_kgm3", "s": "P:mission.s_m2", "cl": "ASM-A-CLMAX", "k": "P:req.cruise_ratio"},
          units={"m": "kg", "rho": "kg/m3", "s": "m2"})
def stall(m, g, rho, s, cl, k):
    vs = math.sqrt(2 * m * g / (rho * s * cl))
    return {"vs_ms": vs, "k_vs_ms": k * vs}


kit.claim("CL-A-STALL", "1.3 x clean stall speed at the 1.47 kg reference mass (former gate, D-273)", calc="CALC-A-STALL", output="k_vs_ms", unit="m/s",
          limit=("<=", "P:mission.cruise_ms"), verifies=["A-P6"], assumes=["ASM-A-CLMAX"], parts=["WNG-001"],
          how="Measured stall on the first cruise sorties (T-A-FIRST-CRUISE) replaces CLmax 0.75; 12.07 m/s stall, 15.69 m/s at 1.3 Vs at 1.47 kg (12.19 / 15.85 at 1.50 kg, MISSION s1).")


# AM-147 (2026-12-09): registered on `stall` (same formula, same six inputs; only the mass input differs) so the exported
# calc names a function the hangar calc table has (`stall`); as a separate `stall_pred` function the hangar skipped the claim
# ("not registered", docs/audits/2026-12-08-hangar-reimport.md). No number changes.
stall_pred = kit.calc("CALC-A-STALL-PRED", title="stall pred", equation="1.3 Vs = 1.3 sqrt(2 m g / (rho S CLmax)) at the predicted mass; rho 1.20 (MISSION s1), g 9.807, S = P:mission.s_m2, the drawn planform with the fixed trailing-edge strips (0.2262 m2 at 0.95 m, D-278 / D-279; 0.2214 m2 before the strips, which gave 18.07; was the typed 0.22), CLmax 0.75 EST (ISA rho 1.225 gives 17.56 m/s at 1.881 kg, T-084; the project basis is 1.20)", assumes=["ASM-A-CLMAX"],
          inputs={"m": "CL-A-MASS-PRED", "g": "P:env.g_ms2", "rho": "P:env.rho_kgm3", "s": "P:mission.s_m2", "cl": "ASM-A-CLMAX", "k": "P:req.cruise_ratio"},
          units={"m": "kg", "rho": "kg/m3", "s": "m2"})(stall)


kit.claim("CL-A-STALL-PRED", "1.3 x clean stall speed at the predicted take-off mass", calc="CALC-A-STALL-PRED", output="k_vs_ms", unit="m/s",
          limit=("<=", "P:mission.cruise_ms"), verifies=["A-P6"], assumes=["ASM-A-CLMAX"], parts=["WNG-001"],
          how="Passes on the estimate since D-279 (D-286: 17.95 m/s at the predicted 1.979 kg, margin 0.28 %; was 17.88 m/s at 1.9625 kg and S 0.2262 m2, 0.7 %; review 2026-12-09 m-4 corrected this text). History: it FAILED on the estimate from T-135 (2026-12-05): 1.3 Vs 18.06 m/s at the predicted 1.949 kg (D-278, T-143c: 18.06 m/s at 1.961 kg and the drawn S 0.2214 m2, 0.95 m span: the +0.6 % mass cancels the +0.6 % area against the old typed 0.22) with CLmax 0.75 EST and solid motor cups (D-275), against the 18 m/s cruise (D-255); it was 17.99 m/s at 1.934 kg (T-123c). Left failing then, not tuned; the D-279 area change is what moved it. Gated by TP-11 (TEST-PLAN-O4B): the measured stall (T-A-FIRST-CRUISE) must give CLmax >= 0.75 at this mass to keep 1.3 Vs <= 18 m/s (an independent VLM estimate is 0.96-1.02, D-266); cruise was raised from 17 to 18 m/s for the elevon trim (T-101), not as a stall re-derivation (A-P6).")


# ================================================================ hover yaw authority
@kit.calc("CALC-A-YAW", equation="authority = 0.201 x 1.2 x sin(17)/sin(14) + 1.2 Q   (cant term + 1.2 x rotor reaction), D184.md / bench_analysis.py",
          inputs=pin("yaw", "cant_term_ref_nm", "arm_factor", "cant_deg", "cant_ref_deg", "q_model_nmm", "q_gain"), units={"q_model_nmm": "N mm"}, output="n_m")
def yaw_authority(cant_term_ref_nm, arm_factor, cant_deg, cant_ref_deg, q_model_nmm, q_gain):
    return (cant_term_ref_nm * arm_factor * math.sin(math.radians(cant_deg)) / math.sin(math.radians(cant_ref_deg))
            + q_gain * q_model_nmm / 1000)


kit.claim("CL-A-YAW-MODEL", "Hover yaw authority (model) at +-0.10 throttle", calc="CALC-A-YAW", output="n_m", unit="N m",
          limit=(">=", "P:req.yaw_pass_nm"), verifies=["A-P7"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL", "CGE-002-A", "CGE-002-B"],
          how="Hanging yaw test (M3) on the bench: >= 0.35 N m go; 0.30-0.35 go with the 4 m/s card; < 0.30 R2.",
          note="D-189 (CLAIMS-FIX s2): at cant 16 the model gave 0.3465 (marginally under 0.35); cant 17 gives 0.363. The bench (M3) is still the test.")
kit.claim("CL-A-YAW-R2", "Hover yaw authority (model) against the R2 floor", calc="CALC-A-YAW", output="n_m", unit="N m",
          limit=(">=", "P:req.yaw_r2_nm"), verifies=["A-P7"], how="Hanging yaw test (M3); below 0.30 N m the 5 m/s card is reopened (R2).")
stored("CL-A-YAW-Q", "Rotor reaction Q (model)", "P:yaw.q_model_nmm", "N mm", limit=(">=", "P:req.yaw_q_min_nmm"), verifies=["A-P7"],
       how="Measure Q on the bench thrust stand with torque (M1): >= 55 N mm.", equation="Q from D184.md (model); read, not recomputed")


# ================================================================ wind, SITL results read from the stored reports
stored("CL-A-WIND-LEAN", "Belly-on hover lean at 5 m/s (SITL max)", "P:sim.lean_belly_5ms_deg", "deg", limit=("<=", "P:req.lean_max_deg"), verifies=["A-P8"], parts=["WNG-001"],
       how="D-279 (T-144, 2026-12-06): D279_belly5 at 1.9625 kg, CG 27.53 mm, S 0.2262, current A.param gives lean 28.6 deg (D279_sims/hover_d279_wsum.txt, REPORT.md s4). Before: D-277 (T-142, 2026-12-05): D277_belly5 at 1.949 kg, CG 26.92 mm, current A.param gives lean 28.2 deg (D277_sims/hover_d277_wsum.txt, REPORT.md). Before: D-275 (T-136): D275_belly5 28.1 deg (D275_sims/hover_d275_wsum.txt). Before: D-274 T133_belly5 28.1 deg, as D272_belly5 (T133_sitl.md). Tethered hover with the wing edge into the wind (M9); the heading rule keeps the belly out of the wind above 3 m/s.",
       equation="SITL case D277_belly5 (D-277 run_case.py x2216_hover=1, 1.949 kg, CG 26.92 mm; mechanism/out/D277_sims/hover_d277_wsum.txt); earlier D275_belly5 (D-275 run_case.py x2216_hover=1, 1.949 kg, CG 26.87 mm, 5 m/s belly-on, 1 m/s turbulence; mechanism/out/D275_sims/hover_d275_wsum.txt); earlier AP8_belly5 (D-258: 5 m/s belly-on, 1 m/s turbulence, 1.881 kg, X2216 hover model, ArduPlane 4.7.3-beta1 JSON backend; mechanism/out/T101_data/sitl_batch_AP8.txt); read, not re-run (was QP-2 SITL.md s70)")
stored("CL-A-WIND-OUTPUT", "Longest time any motor is at or above 0.85 output, 4 m/s turbulence hover (SITL, 1.881 kg predicted, X2216, worst pack; D-258)", "P:sim.wind_ge85_s", "s",
       limit=("<=", "P:req.motor_ge85_s_max"), verifies=["A-P8"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
       how="D-279 (T-144, 2026-12-06): the eight D279 hover-wind runs (1.9625 kg, CG 27.53 mm, current A.param) give 0 s >= 0.85, peak 0.800 (D279_sims/hover_d279_wsum.txt). Before: D-277 (T-142, 2026-12-05): the eight D277 hover-wind runs (1.949 kg, CG 26.92 mm, current A.param) give 0 s >= 0.85, peak 0.791 (D277_sims/hover_d277_wsum.txt). Before: D-275 (T-136): peak 0.792 (D275_sims/hover_d275_wsum.txt). Before: D-274 T133 runs, peak 0.787 (T133_sitl.md). Log motor outputs in the tethered turbulence hover (M9) at <= 4 m/s mean: no motor above 0.85 for more than 0.5 s, none at the 0.90 cap.",
       note="D-258 (2026-11-24): re-run at 1.881 kg with the X2216 hover model: 0 s >= 0.85 in all seven, peak 0.738-0.761. History: D-192 (CLAIMS-FIX s3): the old claim read the 0.87 peak of the BASE airframe at 1.23 kg; at the 1.47 kg reference mass (former gate, D-273) on the worst pack the 5 m/s peak is 0.89-0.90 (0.5-1.9 s above 0.85, cap touched), so the hover limit is 4 m/s (peak 0.83-0.873, <= 0.20 s above 0.85) and the line is stated as a duration. Peak 0.873 is reported, not a limit.",
       equation="SITL turbulence cases D277_h* (D-277: run_case.py x2216_hover=1, 1.949 kg, CG 26.92 mm, A.param; mechanism/out/D277_sims/hover_d277_wsum.txt); earlier D275_h* (D-275: run_case.py x2216_hover=1, 1.949 kg, CG 26.87 mm, A.param, arm 1.2, cant 17; mechanism/out/D275_sims/hover_d275_wsum.txt); earlier AP8_h* (D-258: run_case.py x2216_hover=1, 1.881 kg, CG 23.49 mm, A.param, arm 1.2, cant 17; mechanism/out/T101_data/sitl_batch_AP8.txt); read, not re-run (was N4_* / R5_h*)")
stored("CL-A-WIND-CAP", "Time any motor is at full output (the 0.90 cap line), 4 m/s turbulence hover (SITL, 1.881 kg, X2216, worst pack; D-258)", "P:sim.wind_cap_s", "s",
       limit=("<=", "P:req.motor_cap_s_max"), verifies=["A-P8"], parts=["PRP-001-UR", "PRP-001-UL", "PRP-001-LR", "PRP-001-LL"],
       how="Log motor outputs in the tethered turbulence hover (M9): no sample at the cap.", equation="same seven SITL runs; read, not re-run")
stored("CL-A-CNBETA", "Directional stability Cn_beta in cruise (18 m/s, flying CG 27.53 mm, 1.9625 kg, D-279; fins + wing + propeller estimate)", "P:sim.cn_beta", "1/rad", limit=(">=", "P:req.cn_beta_min"), verifies=["A-P15"], parts=["FIN-001-R", "FIN-001-L", "WNG-001"],
       how="First cruise sorties: rudderless sideslip is not commanded on a flying wing; read the yaw response to the TP-19 roll doublets (Dutch roll period about 0.67 s, damping 0.15 EST) from the IMU log.",
       equation="D-279 run (mechanism/out/D279_sims/latdir_d279.txt, T-144: latdir_a.py 18 27.53 0.3 1.9625, Cn_beta 0.1876); earlier D-277 run (mechanism/out/D277_sims/latdir_d277.txt, T-142: latdir_a.py 18 26.92 0.3 1.949, Cn_beta 0.2042; D-275 record D275_sims/latdir_d275.txt, T-136; D-272 record D272_sims/latdir_d272.txt): sitl/latdir_a.py (D-260): N_v from a_aero.airframe central differences, Cn_beta = N_v V / (q S b), plus -4 kp A_disc x_p / (S b) for the propellers; read, not re-run")
stored("CL-A-TIPOVER", "Static tip-over angle on the fin tips", "P:sim.tipover_deg", "deg", limit=(">=", "P:req.tipover_min_deg"), verifies=["A-P9"],
       parts=["GER-001-UR", "GER-001-UL", "GER-001-LR", "GER-001-LL", "FIN-001-R", "FIN-001-L"], how="Tilt test of the built aircraft on its feet (CG 20-26 mm): tips over at >= 30 deg.",
       equation="SIZING-A s4 geometry (feet 0.36 m apart, CG 0.275 m above); read, not recomputed")


# ================================================================ roll, pitch use
stored("CL-A-ROLL-141", "Peak roll rate in SITL at cruise speed, D-255 configuration A1 (RLL2SRV_RMAX 45, 1.881 kg, EST; D-195 106.9 deg/s at 1.455 kg kept as a record)", "P:sim.roll_a1_peak_degs", "deg/s", limit=(">=", "P:req.roll_min_degs"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="D-279 (T-144, 2026-12-06): D279_TU09_T074 at 1.9625 kg, CG 27.53 mm: peak 61.8 deg/s (D279_sims/roll_d279.txt); below the 62.4 record, so the claimed value becomes 61.8 (lower record kept). Before: D-277 (T-142, 2026-12-05): D277_TU09_T074 at 1.949 kg, CG 26.92 mm: peak 65.3 deg/s (D277_sims/roll_d277.txt); the claimed value stays the lower record 62.4. Before: D-275 (T-136, 2026-12-05): D275_TU09_T074 at 1.949 kg, CG 26.87 mm, current A.param: peak 65.4 deg/s (D275_sims/roll_d275.txt); the claimed value stays the lower record 62.4. Before: D-274 (T-133 review fixes M4, 2026-12-05): the D-255 A1 run re-run with the D-274 A.param (T133_TU09_T074, same arguments): peak roll rate 65.5 deg/s (record 62.4, kept as the claimed value, the lower; T133_sitl.md). T-123c (audit M3, 2026-12-04): re-pointed from the D-195 run (R5_rt65, 106.9 deg/s at 1.455 kg, RLL2SRV_RMAX 150, kept as a record in P:sim.roll_141_degs) to the D-255 A1 evidence: 62.4 deg/s peak after the gust start, 1.881 kg, CG 23.49 mm, RLL2SRV_RMAX 45 (the flight file value). Not re-run at 1.934 kg / CG 27.76 mm (needs a sim round). Measure the roll rate on the first cruise (T-A-FIRST-CRUISE).",
       equation="SITL run T101TU09_T074 (D-255 A1), peak roll rate after the gust start from case.fwd.csv, docs/audits/2026-11-24-review-D255.md; read, not re-run")
stored("CL-A-ROLL-GATE", "Category B: time for a 60 deg bank change in SITL at cruise speed, D-255 configuration A1 (D-255 definition, 1.881 kg, EST; D-195 106.4 deg/s at 1.47 kg kept as a record)", "P:sim.roll_a1_bank_change_s", "s", limit=("<=", "P:req.roll_change_max_s"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="D-279 (T-144, 2026-12-06): D279_TU09_T074 at 1.9625 kg, CG 27.53 mm: 60 deg change 1.42 s (D279_sims/roll_d279.txt); the claimed slower 1.50 s record stays. Before: D-277 (T-142, 2026-12-05): D277_TU09_T074 at 1.949 kg, CG 26.92 mm: 60 deg change 1.37 s (D277_sims/roll_d277.txt); the claimed 1.50 s record stays. Before: D-275 (T-136, 2026-12-05): D275_TU09_T074 at 1.949 kg, CG 26.87 mm: 60 deg change 1.37 s by roll_metric.py (D275_sims/roll_d275.txt); the claimed 1.50 s record stays. Before: D-274 (T-133 review fixes M4, 2026-12-05): the D-255 A1 run re-run with the D-274 A.param (T133_TU09_T074): 60 deg change 1.37 s by T133_sitl/roll_metric.py, which gives 1.47 s on the record run (the review-D255 reading 1.50 s is kept as the claimed value, the slower; T133_sitl.md). T-123c (audit M3, 2026-12-04): re-pointed from the D-195 gate run (R5_rt65g, 106.4 deg/s at 1.47 kg, RMAX 150, kept in P:sim.roll_150_degs) to the D-255 A1 bank-change time, 1.50 s against the 1.7 s Category B line (60 deg change measured from the bank at the commanded reversal, the D-255 definition). Command to command the same run gives 1.81 s, above 1.7 s (review-D255.md): stated here, so the pass rests on the D-255 definition. EST, one sample, not re-run at 1.934 kg. Measure on the first cruise (T-A-FIRST-CRUISE).", equation="SITL run T101TU09_T074 (D-255 A1), time for the bank to fall 60 deg from its value at the commanded reversal, docs/audits/2026-11-24-review-D255.md; read, not re-run")


stored("CL-A-PITCH-USE", "Elevon pitch use in transition (share of the 15 deg basis; the 0.60 line is 9 deg)", "P:sim.pitch_use_15_worst", "-", limit=("<=", "P:req.pitch_use_max"), verifies=["A-P11"], parts=["WNG-006-R", "WNG-006-L"],
       how="D-279 (T-144, 2026-12-06): transition runs re-run at 1.9625 kg, flying CG 27.53 mm, S 0.2262, current A.param (D279_sims/REPORT.md s4, d279_results.json): T074 / T074b / T074c 0.53 / 0.53 / 0.53, Z5 / Z5b 0.48 / 0.51, so the claimed worst is 0.53 (was 0.59); RQ4 elevon 18.6 deg, no saturation; forward-CG (22.96 mm) T074 0.69, RQ4 0.85 at the stop, informational FAIL; NP 47 mm EST. Before: D-277 (T-142, 2026-12-05): transition runs re-run at 1.949 kg, flying CG 26.92 mm, current A.param (D277_sims/REPORT.md s4, d277_results.json): T074 / T074b / T074c 0.57 / 0.59 / 0.57, Z5 / Z5b 0.53 / 0.51, so the claimed worst is 0.59 (was 0.57; limit 0.60, margin 0.01); RQ4 / RQ4b elevon 19.7 / 19.7 deg, 0.05 / 0.05 s saturation; RQ5 15.3 / 15.5 deg; forward-CG (22.32 mm) T074 0.73 and RQ4 0.87 at the stop FAIL, informational; with the script cap 1.0 at the sag T074_lua 0.48 and Z5_lua 0.52. Before: D-275 (T-136, 2026-12-05): transition runs re-run at 1.949 kg, flying CG 26.87 mm, current A.param (D275_sims/REPORT.md s4, d275_results.json): T074 / T074b / T074c 0.57 / 0.57 / 0.57, Z5 / Z5b 0.51 / 0.53, so the claimed worst is 0.57 (was 0.55); RQ4 elevon 19.7 / 19.6 deg, 0.1 / 0.05 s saturation; forward-CG (22.26 mm) T074 0.72, RQ4 0.87 at the stop, informational FAIL. Before: D-274 (T-133 review fixes M4, 2026-12-05): the transition runs re-run with the D-274 A.param (INS_HNTC2 notch 120 / 40 / 30, Q_A_RAT_RLL_FLTD 20; T133_sitl.md): T074 / T074b / T074c 0.55 / 0.55 / 0.54, Z5 / Z5b 0.51 / 0.52 (D272 0.52 / 0.54 / 0.54, 0.49 / 0.51), so the claimed worst is 0.55 (was 0.54, inside the 0.03 repeat scatter); forward-CG cases 0.68 / 0.86 informational as before. D-272 (T-115) re-run of D-267 (T-109): at NP 47 mm EST the pack flies at its 29 mm aft stop (flying CG 27.76 mm, 1.934 kg per CL-A-CG-TRIM-AFT / CL-A-MASS-PRED, the D272_sims run; the T-115 note said 28.15 mm / 1.935 kg, corrected 2026-12-04, T-123c; T-109 26.87 mm: 0.58) with A.param PTCH2SRV_RMAX_UP 26, PTCH2SRV_TCONST 0.8, PTCH2SRV_RLL 0.6 and Q_TAILSIT_RAT_FW 10; worst transition 0.54 (T074 x3, Z5 x2), cruise gust RQ4 0 s at the 20 deg stop. Margin 0.06 is about two SITL repeat-scatter bands (about 0.03) and the NP is an estimate (band 44-51): TP-11 measures the trim gradient on the first cruise and the D-267 NP plan sets ballast or a flight restriction if the NP is aft of 47. First transition flight logs the elevon commands.",
       equation="SITL (ArduPlane, 6-DOF plant) transition runs D277_* (D-277: CG 26.92 mm at 1.949 kg; mechanism/out/D277_sims/d277_results.json); earlier D275_* (D-275: CG 26.87 mm at 1.949 kg; mechanism/out/D275_sims/d275_results.json); earlier t115_* (D-272: CG 27.76 mm at 1.934 kg, corrected from 28.15 / 1.935; fwd_sum.py pitch_use_15 = max mean elevon / 15 deg over t_fbwa..t_cruise_end), mechanism/out/T115_data/sitl_t115/t115_results.json (T-109 runs T109W10_*: 0.58); read, not re-run")


if __name__ == "__main__":
    kit.write()
